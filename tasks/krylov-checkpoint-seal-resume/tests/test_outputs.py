"""Report invariants for the numeric fresh/continued pairing lab."""

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

APP = Path("/app")
OUT = APP / "output"
REPORT = OUT / "run_report.json"
ENV = APP / "environment"
BIN = ENV / "bin" / "exec"
SANDBOX_UID = 999
SANDBOX_GID = 999
BAND = 1e-9


def _prepare_output_dir(*, clear_state: bool) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    state = OUT / ".state"
    if REPORT.exists():
        REPORT.unlink()
    if clear_state and state.exists():
        shutil.rmtree(state)
    state.mkdir(parents=True, exist_ok=True)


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
    _chown_sandbox(OUT)
    _chown_sandbox(ENV / "bin")
    result = subprocess.run(
        [
            "/app/environment/tools/run_check",
            "--scenario",
            "case-q1",
            "--modes",
            "fresh,resume",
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
    return json.loads(REPORT.read_text(encoding="utf-8"))


def _mode_map(report: dict) -> dict[str, dict]:
    return {m["mode_id"]: m for m in report["modes"]}


def _pair_from_modes(fresh: str, cont: str) -> str:
    return hashlib.sha256(f"{fresh};{cont}".encode()).hexdigest()


@pytest.fixture(scope="module")
def report() -> dict:
    assert (ENV / "tools" / "run_check").exists()
    return run_check_once(clear_state=True)


def test_inv_q01(report: dict) -> None:
    """Fresh residual_abs stays within the disclosed band."""
    fresh = _mode_map(report)["fresh"]
    assert fresh["residual_abs"] <= BAND


def test_inv_q02(report: dict) -> None:
    """Continued residual_abs stays within the disclosed band."""
    cont = _mode_map(report)["resume"]
    assert cont["residual_abs"] <= BAND


def test_inv_q03(report: dict) -> None:
    """Absolute residual difference across modes stays within the band."""
    modes = _mode_map(report)
    assert abs(modes["fresh"]["residual_abs"] - modes["resume"]["residual_abs"]) <= BAND


def test_inv_q04(report: dict) -> None:
    """solution_digest matches across fresh and continued modes."""
    modes = _mode_map(report)
    assert modes["fresh"]["solution_digest"] == modes["resume"]["solution_digest"]
    assert len(modes["fresh"]["solution_digest"]) == 64


def test_inv_q05(report: dict) -> None:
    """pair_digest matches the disclosed join formula."""
    modes = _mode_map(report)
    expect = _pair_from_modes(modes["fresh"]["solution_digest"], modes["resume"]["solution_digest"])
    assert report["pair_digest"] == expect


def _assert_rebuild_refreshes_binary() -> None:
    assert BIN.exists()
    BIN.unlink()
    missing = BIN.exists()
    assert missing == 0
    rerun = run_check_once(clear_state=True)
    assert BIN.exists()
    assert len(rerun["modes"][0]["solution_digest"]) == 64


def test_inv_q06(report: dict) -> None:
    """Rebuild picks up source edits (anti unrebuilt binary grading)."""
    assert len(report["modes"][0]["solution_digest"]) == 64
    _assert_rebuild_refreshes_binary()


def test_inv_q07(report: dict) -> None:
    """run_report.json matches public schema types."""
    assert report["scenario"] == "case-q1"
    assert isinstance(report["modes"], list)
    assert {m["mode_id"] for m in report["modes"]} == {"fresh", "resume"}
    assert isinstance(report["pair_digest"], str)
    assert len(report["pair_digest"]) == 64
    assert report["pair_digest"] == report["pair_digest"].lower()
    for mode in report["modes"]:
        assert set(mode.keys()) == {"mode_id", "residual_abs", "solution_digest"}
        assert isinstance(mode["residual_abs"], (int, float))
        assert isinstance(mode["solution_digest"], str)
        assert len(mode["solution_digest"]) == 64
        assert mode["solution_digest"] == mode["solution_digest"].lower()


def test_inv_q08() -> None:
    """Second identical run yields identical digests."""
    first = run_check_once(clear_state=True)
    second = run_check_once(clear_state=False)
    assert first["pair_digest"] == second["pair_digest"]
    a = _mode_map(first)
    b = _mode_map(second)
    assert a["fresh"]["solution_digest"] == b["fresh"]["solution_digest"]
    assert a["resume"]["solution_digest"] == b["resume"]["solution_digest"]
