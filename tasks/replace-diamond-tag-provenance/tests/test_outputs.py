"""Domain checks for offline packctl seal trios."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ENV = Path("/app/environment")
BIN = Path("/app/bin/packctl")
OUT = Path("/app/out")


def rebuild() -> None:
    subprocess.run(["bash", "/app/environment/scripts/mk_packctl.sh"], check=True)


def seal(lane: str, tag_order: list[str] | None = None) -> None:
    if tag_order is None:
        subprocess.run(["/app/bin/packctl", "seal", "--lane", lane], check=True)
    else:
        subprocess.run(
            ["/app/bin/packctl", "seal", "--lane", lane, "--tag-order", ",".join(tag_order)],
            check=True,
        )


def read_trio(lane: str) -> tuple[str, bytes, dict]:
    base = OUT / "pkg" / lane
    lock = (base / "lock.digest").read_text().strip()
    bundle = (base / "bundle.bin").read_bytes()
    prov = json.loads((base / "provenance.json").read_text())
    return lock, bundle, prov


def mix_sha(bundle: bytes, leaf_id: str) -> str:
    return hashlib.sha256(bundle + b"\x1e" + leaf_id.encode()).hexdigest()


def lock_sha(leaf_id: str, tags: list[str]) -> str:
    text = f"leaf={leaf_id}\ntags={','.join(tags)}\n"
    return hashlib.sha256(text.encode()).hexdigest()


def load_perms() -> dict[str, list[list[str]]]:
    perms: dict[str, list[list[str]]] = {}
    lane = None
    for line in (ENV / "data" / "perm_list.toml").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("lane="):
            lane = line.split("=", 1)[1]
            perms.setdefault(lane, [])
        elif line.startswith("perm=") and lane:
            perms[lane].append(line.split("=", 1)[1].split(","))
    return perms


def load_lane_prios() -> dict[str, dict]:
    lanes: dict[str, dict] = {}
    cur = None
    for line in (ENV / "data" / "qmap.toml").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line == "[[lane]]":
            cur = {}
            continue
        if cur is None:
            continue
        if line.startswith("id="):
            cur["id"] = line[3:]
            lanes[cur["id"]] = cur
            cur.setdefault("tags", [])
            cur.setdefault("prio", {})
            cur.setdefault("exclude", [])
        elif line.startswith("tags="):
            cur["tags"] = [t for t in line[5:].split(",") if t]
        elif line.startswith("exclude="):
            cur["exclude"] = [t for t in line[8:].split(",") if t]
        elif line.startswith("prio."):
            name, rank = line[5:].split("=", 1)
            cur["prio"][name] = int(rank)
    return lanes


def expected_ordered(tags: list[str], ranks: dict) -> list[str]:
    return sorted(tags, key=lambda t: (ranks.get(t, 10**9), t))


def expected_leaf(exclude: list[str]) -> str:
    tips = ["tip_a", "tip_b"]
    kept = [t for t in tips if t not in exclude]
    out: list[str] = []
    for tip in kept:
        if tip == "tip_b" and "tip_a" not in exclude:
            out.append("tip_a")
        else:
            out.append(tip)
    seen: list[str] = []
    for tip in out:
        if tip not in seen:
            seen.append(tip)
    return seen[0] if seen else "none"


def tip_payload(leaf: str) -> bytes:
    return (ENV / "graph" / leaf / "payload.bin").read_bytes()


def test_matrix_stable_across_perms() -> None:
    """Seal trios stay identical across documented expansion orders."""
    rebuild()
    perms = load_perms()
    for lane, orders in perms.items():
        trios = []
        for order in orders:
            seal(lane, order)
            trios.append(read_trio(lane))
        assert len(trios) >= 2
        assert all(item == trios[0] for item in trios)


def test_walker_independence() -> None:
    """Filesystem-style tag walk order must not change sealed outcomes."""
    rebuild()
    lanes = load_lane_prios()
    for lane_id, cfg in lanes.items():
        tags = list(cfg["tags"])
        seal(lane_id, list(reversed(tags)))
        lock_a, bundle_a, prov_a = read_trio(lane_id)
        seal(lane_id, tags)
        lock_b, bundle_b, prov_b = read_trio(lane_id)
        assert prov_a["leaf_id"] == prov_b["leaf_id"]
        assert bundle_a == bundle_b
        assert lock_a == lock_b


def test_partial_revert_frontier_a() -> None:
    """Leaf selection must honor lane excludes after diamond resolution."""
    rebuild()
    lanes = load_lane_prios()
    seal("L1")
    _, _, p1 = read_trio("L1")
    seal("L2")
    _, _, p2 = read_trio("L2")
    assert p1["leaf_id"] == expected_leaf(lanes["L1"]["exclude"])
    assert p2["leaf_id"] == expected_leaf(lanes["L2"]["exclude"])
    assert p1["leaf_id"] != p2["leaf_id"]


def test_dual_cohort_agreement() -> None:
    """Each lane leaf, bundle bytes, and lock digest follow ranking rules."""
    rebuild()
    lanes = load_lane_prios()
    for lane_id, cfg in lanes.items():
        ordered = expected_ordered(cfg["tags"], cfg["prio"])
        seal(lane_id, list(reversed(cfg["tags"])))
        lock, bundle, prov = read_trio(lane_id)
        leaf = expected_leaf(cfg["exclude"])
        assert prov["leaf_id"] == leaf
        assert bundle == tip_payload(leaf)
        assert lock == lock_sha(leaf, ordered)


def test_alternate_cohort_not_stale() -> None:
    """Sealing one lane must not leave the other lane with a stale tip."""
    rebuild()
    seal("L1")
    leaf1 = read_trio("L1")[2]["leaf_id"]
    seal("L2")
    leaf2 = read_trio("L2")[2]["leaf_id"]
    seal("L1")
    leaf1b = read_trio("L1")[2]["leaf_id"]
    assert leaf1 == leaf1b
    assert leaf1 != leaf2


def test_partial_revert_frontier_b() -> None:
    """Tag ranking must drive lock digest tags field, not input order."""
    rebuild()
    lanes = load_lane_prios()
    cfg = lanes["L2"]
    ordered = expected_ordered(cfg["tags"], cfg["prio"])
    seal("L2", list(reversed(cfg["tags"])))
    lock, _, prov = read_trio("L2")
    assert lock == lock_sha(prov["leaf_id"], ordered)


def test_identity_bound_in_report() -> None:
    """provenance leaf_id must match the bytes packed into bundle.bin."""
    rebuild()
    for lane in ("L1", "L2"):
        seal(lane)
        _, bundle, prov = read_trio(lane)
        assert bundle == tip_payload(prov["leaf_id"])


def test_sidecar_matches_bin() -> None:
    """artifact_sha256 must equal the public mix formula over bundle and leaf."""
    rebuild()
    for lane in ("L1", "L2"):
        seal(lane)
        _, bundle, prov = read_trio(lane)
        assert prov["artifact_sha256"] == mix_sha(bundle, prov["leaf_id"])


def test_clean_then_rebuild_converges() -> None:
    """Deleting outputs and rebuilding packctl still reseals to the same trio."""
    rebuild()
    seal("L1")
    before = read_trio("L1")
    for lane in ("L1", "L2"):
        base = OUT / "pkg" / lane
        for name in ("lock.digest", "bundle.bin", "provenance.json"):
            path = base / name
            if path.exists():
                path.unlink()
    rebuild()
    seal("L1")
    after = read_trio("L1")
    assert before == after
