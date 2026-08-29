import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path("/app/environment")
REPORT = Path("/app/output/play_report.json")


def run_report():
    subprocess.run(
        [str(ROOT / "tools" / "run_check"), "--scenario", "case-q1", "--modes", "live,pause,restore"],
        check=True,
    )
    return json.loads(REPORT.read_text())


def digest_for(lanes):
    rows = sorted(f"{lane['lane_id']}:{lane['turn_seal']}:{lane['clock_token']}" for lane in lanes)
    return hashlib.sha256(";".join(rows).encode("utf-8")).hexdigest()


def test_inv_q01():
    """The pause lane retains the digest for the complete pause-entry snapshot."""
    lanes = run_report()["lanes"]
    assert lanes[1]["spectator_digest"] == digest_for(lanes)
    assert lanes[1]["epoch_id"] == lanes[0]["epoch_id"]


def test_inv_q02():
    """Live and restored execution agree on both state pair and digest."""
    lanes = run_report()["lanes"]
    assert lanes[0]["spectator_digest"] == lanes[2]["spectator_digest"]
    assert (lanes[0]["turn_seal"], lanes[0]["clock_token"]) == (lanes[2]["turn_seal"], lanes[2]["clock_token"])


def test_inv_q03():
    """Every lane exposes string state fields bound to one shared epoch."""
    lanes = run_report()["lanes"]
    assert all(isinstance(lane[key], str) for lane in lanes for key in ("clock_token", "turn_seal", "spectator_digest", "epoch_id"))
    assert len({lane["epoch_id"] for lane in lanes}) == 1


def test_inv_q04():
    """Restoring from a mid-pause save retains the original clock token."""
    lanes = run_report()["lanes"]
    assert lanes[2]["clock_token"] == lanes[0]["clock_token"]


def test_inv_q05():
    """An open pause prevents a new turn seal from being committed."""
    lanes = run_report()["lanes"]
    assert lanes[1]["turn_seal"] == lanes[0]["turn_seal"]


def test_inv_q06():
    """Repeated paused reads are stable even when wall time would advance."""
    first = run_report()["lanes"][1]["spectator_digest"]
    second = run_report()["lanes"][1]["spectator_digest"]
    assert first == second


def test_inv_q07():
    """The generated report has three named lanes and a lowercase SHA-256 digest."""
    report = run_report()
    assert report["scenario"] == "case-q1"
    assert isinstance(report["lanes"], list) and len(report["lanes"]) == 3
    assert {lane["lane_id"] for lane in report["lanes"]} == {"live", "pause", "restore"}
    for lane in report["lanes"]:
        assert len(lane["spectator_digest"]) == 64
        assert all(char in "0123456789abcdef" for char in lane["spectator_digest"])


def test_inv_q08():
    """Unchanged source and inputs produce byte-identical reports."""
    first = REPORT.read_bytes() if REPORT.exists() else b""
    run_report()
    second = REPORT.read_bytes()
    run_report()
    third = REPORT.read_bytes()
    assert second == third
    assert first == second or first == b""
