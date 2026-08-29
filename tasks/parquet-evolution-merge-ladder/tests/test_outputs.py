"""Lane report invariants for the nested schema ladder pipeline."""

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

import pytest

APP = Path("/app")
OUT = APP / "output"
REPORT = OUT / "lane_report.json"
CLASSES = APP / "environment" / "classes"
LANE_ID_RE = re.compile(r"^L\d+$")
SANDBOX_UID = 999
SANDBOX_GID = 999


def _digest_hex(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _canonical_json(obj: dict[str, str]) -> str:
    parts = []
    for key in sorted(obj.keys()):
        parts.append(f'"{key}":"{obj[key]}"')
    return "{" + ",".join(parts) + "}"


def _shape_digest(shape: dict[str, str]) -> str:
    return _digest_hex(_canonical_json(shape))


def _ladder_digest(lane_to_digest: dict[str, str]) -> str:
    pairs = [f"{lane}:{lane_to_digest[lane]}" for lane in sorted(lane_to_digest)]
    return _digest_hex(";".join(pairs))


def _expected_shapes() -> dict[str, dict[str, str]]:
    """Correct post-fix shapes derived from fixtures + disclosed rules."""
    return {
        "L1": {
            "lane_id": "L1",
            "tip": "opt.v2",
            "path": "alpha.m.x.opt",
            "mark": "a",
        },
        "L2": {
            "lane_id": "L2",
            "tip": "str",
            "path": "beta",
            "mark": "a",
        },
        "L3": {
            "lane_id": "L3",
            "tip": "opt.v3",
            "path": "gamma.n.y.opt",
            "mark": "b",
        },
    }


def _prepare_output_dir(*, clear_state: bool) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if REPORT.exists():
        REPORT.unlink()
    state_dir = OUT / ".state"
    if clear_state and state_dir.exists():
        for child in state_dir.iterdir():
            if child.is_file():
                child.unlink()
    state_dir.mkdir(parents=True, exist_ok=True)


def _load_report() -> dict:
    return json.loads(REPORT.read_text(encoding="utf-8"))


def _seal_grade_paths() -> None:
    if Path("/tests").exists():
        os.chmod("/tests", 0o700)
    if Path("/logs/verifier").exists():
        os.chmod("/logs/verifier", 0o700)


def _chown_sandbox(path: Path) -> None:
    if not path.exists():
        return
    for dirpath, _dirnames, filenames in os.walk(path):
        try:
            os.chown(dirpath, SANDBOX_UID, SANDBOX_GID)
        except OSError:
            pass
        for name in filenames:
            try:
                os.chown(os.path.join(dirpath, name), SANDBOX_UID, SANDBOX_GID)
            except OSError:
                pass


def run_check_once(*, clear_state: bool = True) -> dict:
    _prepare_output_dir(clear_state=clear_state)
    _seal_grade_paths()
    CLASSES.mkdir(parents=True, exist_ok=True)
    _chown_sandbox(OUT)
    _chown_sandbox(CLASSES)
    result = subprocess.run(
        [
            "/app/environment/tools/run_check",
            "--scenario",
            "case-q1",
            "--orders",
            "ab,ba",
        ],
        text=True,
        capture_output=True,
        timeout=180,
        check=False,
        user=SANDBOX_UID,
        group=SANDBOX_GID,
    )
    if result.returncode != 0:
        raise AssertionError(
            "run_check failed\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return _load_report()


def _order_map(report: dict) -> dict[str, dict]:
    return {entry["order_id"]: entry for entry in report["orders"]}


def _lane_map(order_entry: dict) -> dict[str, dict]:
    return {lane["lane_id"]: lane for lane in order_entry["lanes"]}


@pytest.fixture(scope="module")
def report() -> dict:
    assert Path("/app/environment/tools/run_check").is_file()
    return run_check_once(clear_state=True)


def test_inv_q01(report: dict) -> None:
    """Late arrivals after group-id roll emit the post-roll tip in shape_digest."""
    expected = _shape_digest(_expected_shapes()["L1"])
    orders = _order_map(report)
    for order_id in ("ab", "ba"):
        lanes = _lane_map(orders[order_id])
        assert "L1" in lanes
        assert lanes["L1"]["shape_digest"] == expected


def test_inv_q02(report: dict) -> None:
    """ab and ba orders share identical ladder_digest."""
    orders = _order_map(report)
    assert orders["ab"]["ladder_digest"] == orders["ba"]["ladder_digest"]
    assert len(orders["ab"]["ladder_digest"]) == 64


def test_inv_q03(report: dict) -> None:
    """Shared lane shape_digest matches across orders."""
    orders = _order_map(report)
    a_lanes = _lane_map(orders["ab"])
    b_lanes = _lane_map(orders["ba"])
    shared = set(a_lanes) & set(b_lanes)
    assert shared
    for lane_id in shared:
        assert a_lanes[lane_id]["shape_digest"] == b_lanes[lane_id]["shape_digest"]


def test_inv_q04(report: dict) -> None:
    """Store does not retain pre-roll tips after gid advance (L1 and L3 late tips)."""
    shapes = _expected_shapes()
    orders = _order_map(report)
    lanes = _lane_map(orders["ab"])
    assert lanes["L1"]["shape_digest"] == _shape_digest(shapes["L1"])
    assert lanes["L3"]["shape_digest"] == _shape_digest(shapes["L3"])


def test_inv_q05(report: dict) -> None:
    """Flatten after bind preserves nested optional paths in digest."""
    expected = _shape_digest(_expected_shapes()["L1"])
    lanes = _lane_map(_order_map(report)["ab"])
    assert lanes["L1"]["shape_digest"] == expected
    # Nested optional token is part of the disclosed path for L1.
    assert "m.x.opt" in _canonical_json(_expected_shapes()["L1"])


def test_inv_q06(report: dict) -> None:
    """Per-part promo paths apply (L1 uses alpha tip path, not global latest only)."""
    shapes = _expected_shapes()
    lanes = _lane_map(_order_map(report)["ab"])
    assert lanes["L1"]["shape_digest"] == _shape_digest(shapes["L1"])
    assert lanes["L2"]["shape_digest"] == _shape_digest(shapes["L2"])
    assert shapes["L1"]["path"].startswith("alpha")
    assert shapes["L2"]["path"].startswith("beta")


def test_inv_q07(report: dict) -> None:
    """lane_report.json matches public schema types."""
    assert report["scenario"] == "case-q1"
    assert isinstance(report["orders"], list)
    assert {o["order_id"] for o in report["orders"]} == {"ab", "ba"}
    for order in report["orders"]:
        assert isinstance(order["ladder_digest"], str)
        assert len(order["ladder_digest"]) == 64
        assert isinstance(order["lanes"], list)
        for lane in order["lanes"]:
            assert set(lane.keys()) == {"lane_id", "row_count", "shape_digest"}
            assert isinstance(lane["lane_id"], str)
            assert LANE_ID_RE.match(lane["lane_id"])
            assert isinstance(lane["row_count"], int)
            assert lane["row_count"] >= 1
            assert isinstance(lane["shape_digest"], str)
            assert len(lane["shape_digest"]) == 64
            assert lane["shape_digest"] == lane["shape_digest"].lower()


def test_inv_q08() -> None:
    """Second run without code change yields identical digests."""
    first = run_check_once(clear_state=True)
    second = run_check_once(clear_state=False)
    assert first["orders"][0]["ladder_digest"] == second["orders"][0]["ladder_digest"]
    assert first["orders"][1]["ladder_digest"] == second["orders"][1]["ladder_digest"]
    for i in range(2):
        a = {lane["lane_id"]: lane["shape_digest"] for lane in first["orders"][i]["lanes"]}
        b = {lane["lane_id"]: lane["shape_digest"] for lane in second["orders"][i]["lanes"]}
        assert a == b
