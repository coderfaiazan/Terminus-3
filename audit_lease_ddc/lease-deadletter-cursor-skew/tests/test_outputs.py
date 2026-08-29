"""Work report invariants for the runner lineage alignment task."""

import json
import os
import subprocess
from pathlib import Path

import pytest

APP = Path("/app")
OUT = APP / "output"
REPORT = OUT / "work_report.json"

# Sealed case-q1 expectations (do not derive from agent-writable tables).
SEALED_GRACE_WIDTH = 3
SEALED_JOB_B_OWNER_EPOCH = 7


def _is_hex64(value: str) -> bool:
    if not isinstance(value, str) or len(value) != 64 or value != value.lower():
        return False
    try:
        int(value, 16)
    except ValueError:
        return False
    return True

def _drop_to_sandbox() -> None:
    os.setgid(999)
    os.setuid(999)


def _seal_tests_dir():
    if Path("/tests").exists():
        try:
            os.chmod("/tests", 0o700)
        except OSError:
            pass


def _prepare_output_dir():
    if REPORT.exists():
        REPORT.unlink()
    state_dir = OUT / ".state"
    state_dir.mkdir(parents=True, exist_ok=True)
    if state_dir.exists():
        for child in state_dir.iterdir():
            if child.is_file():
                child.unlink()
    try:
        os.chown(OUT, 999, 999)
        os.chown(state_dir, 999, 999)
    except (PermissionError, OSError):
        pass


def _load_report() -> dict:
    return json.loads(REPORT.read_text(encoding="utf-8"))


def run_check_once():
    _seal_tests_dir()
    _prepare_output_dir()
    result = subprocess.run(
        [
            "/app/environment/tools/run_check",
            "--scenario",
            "case-q1",
            "--replay",
            "2",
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
def report():
    assert Path("/app/environment/tools/run_check").is_file()
    return run_check_once()


def test_inv_q01(report):
    """grace_width equals 3 for case-q1."""
    assert report["grace_width"] == SEALED_GRACE_WIDTH
    assert isinstance(report["grace_width"], int)


def test_inv_q02(report):
    """live_ids identical across two replay cycles."""
    assert len(report["cycles"]) == 2
    c1 = report["cycles"][0]["live_ids"]
    c2 = report["cycles"][1]["live_ids"]
    assert sorted(c1) == sorted(c2)


def test_inv_q03(report):
    """lineage_digest identical across cycles."""
    assert len(report["cycles"]) == 2
    assert (
        report["cycles"][0]["lineage_digest"]
        == report["cycles"][1]["lineage_digest"]
    )
    digest = report["cycles"][0]["lineage_digest"]
    assert _is_hex64(digest)


def test_inv_q04(report):
    """No live id appears in requeue rows after cycle 2."""
    live = set(report["cycles"][1]["live_ids"])
    requeue = set(report.get("requeue_tail") or [])
    overlap = live & requeue
    assert overlap == set()


def test_inv_q05(report):
    """Contested multi-worker rows keep sealed owner epoch for job-b."""
    contested = report.get("contested_epochs") or {}
    assert "job-b" in contested
    assert contested["job-b"] == SEALED_JOB_B_OWNER_EPOCH
    assert isinstance(contested["job-b"], int)


def test_inv_q06(report):
    """Tip-only journal replay fails until body reconstruction is fixed."""
    assert report.get("body_ok") is True


def test_inv_q07(report):
    """work_report field types and cycle_index values."""
    assert report["scenario"] == "case-q1"
    assert isinstance(report["grace_width"], int)
    assert isinstance(report["body_ok"], bool)
    assert isinstance(report["requeue_tail"], list)
    assert isinstance(report["contested_epochs"], dict)
    assert isinstance(report["cycles"], list)
    assert len(report["cycles"]) == 2
    for cycle in report["cycles"]:
        assert set(cycle.keys()) >= {
            "cycle_index",
            "live_ids",
            "lineage_digest",
        }
        assert isinstance(cycle["cycle_index"], int)
        assert isinstance(cycle["live_ids"], list)
        assert all(isinstance(x, str) for x in cycle["live_ids"])
        assert isinstance(cycle["lineage_digest"], str)
        assert _is_hex64(cycle["lineage_digest"])
    assert [c["cycle_index"] for c in report["cycles"]] == [1, 2]


def test_inv_q08():
    """Second identical verify run yields identical digests."""
    first = run_check_once()
    second = run_check_once()
    assert (
        first["cycles"][0]["lineage_digest"]
        == second["cycles"][0]["lineage_digest"]
    )
    assert (
        first["cycles"][1]["lineage_digest"]
        == second["cycles"][1]["lineage_digest"]
    )
    assert first["cycles"][0]["lineage_digest"] == first["cycles"][1][
        "lineage_digest"
    ]
