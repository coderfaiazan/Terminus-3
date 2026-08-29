"""View report invariants for the Ruby MVCC harness."""

import json
import os
import subprocess
from pathlib import Path

import pytest

APP = Path("/app")
OUT = APP / "output"
REPORT = OUT / "view_report.json"
BODY = OUT / ".state" / "body_rows.json"
LATE_MAP = APP / "environment" / "stage_b" / "tables" / "late_map.tsv"
ARM = APP / "environment" / "fixtures" / "case_q1" / "arm_a.state"
LATE_ROWS = APP / "environment" / "fixtures" / "case_q1" / "late_rows.tsv"

# Sealed in the verifier image (do not derive expected verdicts from agent-writable files).
HELD_ROW_IDS = ["n44", "n55"]
RANK_WINNER_MARK = "k7"
WALL_CLOCK_WINNER_MARK = "k3"


def _drop_to_sandbox() -> None:
    os.setgid(999)
    os.setuid(999)


def _seal_tests_dir() -> None:
    if Path("/tests").exists():
        os.chmod("/tests", 0o700)


def _prepare_output_dir() -> None:
    if REPORT.exists():
        REPORT.unlink()
    state_dir = OUT / ".state"
    state_dir.mkdir(parents=True, exist_ok=True)
    if BODY.exists():
        BODY.unlink()
    try:
        os.chown(OUT, 999, 999)
        os.chown(state_dir, 999, 999)
    except PermissionError:
        pass


def _load_report() -> dict:
    return json.loads(REPORT.read_text(encoding="utf-8"))


def _lane(report: dict, lane_id: str) -> dict:
    for lane in report["lanes"]:
        if lane["lane_id"] == lane_id:
            return lane
    raise AssertionError(f"missing lane {lane_id}")


def run_check_once() -> dict:
    _seal_tests_dir()
    _prepare_output_dir()
    result = subprocess.run(
        [
            "/app/environment/tools/run_check",
            "--scenario",
            "case-q1",
            "--orders",
            "ab,ba",
            "--resume",
            "1",
        ],
        text=True,
        capture_output=True,
        timeout=120,
        check=False,
        preexec_fn=_drop_to_sandbox,
    )
    if result.returncode != 0:
        raise AssertionError(
            "run_check failed\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return _load_report()


@pytest.fixture(scope="module")
def report() -> dict:
    assert Path("/app/environment/tools/run_check").exists()
    assert LATE_MAP.is_file()
    assert ARM.is_file()
    assert LATE_ROWS.is_file()
    # Detect fixture deletion of sealed held ids (do not use fixtures as the expected oracle).
    late_text = LATE_ROWS.read_text(encoding="utf-8")
    for rid in HELD_ROW_IDS:
        assert rid in late_text
    return run_check_once()


def test_inv_q01(report: dict) -> None:
    """held rows stay out of visible_ids on ab lane."""
    ab = _lane(report, "ab")
    visible = ab["visible_ids"]
    assert isinstance(visible, list)
    for rid in HELD_ROW_IDS:
        assert rid not in visible


def test_inv_q02(report: dict) -> None:
    """ab and ba view_digest values match."""
    ab = _lane(report, "ab")
    ba = _lane(report, "ba")
    assert ab["view_digest"] == ba["view_digest"]
    assert len(ab["view_digest"]) == 64


def test_inv_q03(report: dict) -> None:
    """ab and ba visible_ids sets match."""
    ab = _lane(report, "ab")
    ba = _lane(report, "ba")
    assert sorted(ab["visible_ids"]) == sorted(ba["visible_ids"])


def test_inv_q04(report: dict) -> None:
    """overlapping marks pick higher rank mark_id from late_map."""
    for lane_id in ("ab", "ba"):
        lane = _lane(report, lane_id)
        assert lane["mark_id"] == RANK_WINNER_MARK


def test_inv_q05(report: dict) -> None:
    """wall-clock decoy order does not change mark_id."""
    ab = _lane(report, "ab")
    ba = _lane(report, "ba")
    assert ab["mark_id"] == ba["mark_id"]
    assert ab["mark_id"] != WALL_CLOCK_WINNER_MARK
    assert ab["mark_id"] == RANK_WINNER_MARK


def test_inv_q06(report: dict) -> None:
    """resume lane retains held pending rows in journal body state."""
    assert BODY.exists()
    body = json.loads(BODY.read_text(encoding="utf-8"))
    assert isinstance(body, list)
    assert sorted(body) == sorted(HELD_ROW_IDS)
    resume = _lane(report, "resume")
    for rid in HELD_ROW_IDS:
        assert rid not in resume["visible_ids"]


def test_inv_q07(report: dict) -> None:
    """view_report.json matches public schema types."""
    assert report["scenario"] == "case-q1"
    assert isinstance(report["lanes"], list)
    assert len(report["lanes"]) == 3
    for lane in report["lanes"]:
        assert set(lane.keys()) == {
            "lane_id",
            "visible_ids",
            "view_digest",
            "mark_id",
        }
        assert isinstance(lane["lane_id"], str)
        assert isinstance(lane["visible_ids"], list)
        assert all(isinstance(x, str) for x in lane["visible_ids"])
        assert isinstance(lane["view_digest"], str)
        assert len(lane["view_digest"]) == 64
        assert lane["view_digest"] == lane["view_digest"].lower()
        assert isinstance(lane["mark_id"], str)
        assert lane["mark_id"] != ""


def test_inv_q08() -> None:
    """Second identical verify run yields identical digests."""
    first = run_check_once()
    second = run_check_once()
    for lane_id in ("ab", "ba", "resume"):
        assert _lane(first, lane_id)["view_digest"] == _lane(second, lane_id)["view_digest"]
