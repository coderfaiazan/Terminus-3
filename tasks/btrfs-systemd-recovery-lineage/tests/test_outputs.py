"""Cycle report invariants for the coordination stack."""

import json
import os
import subprocess
from pathlib import Path

import pytest

APP = Path("/app")
OUT = APP / "output"
REPORT = OUT / "cycle_report.json"
RUN_CHECK = "/app/environment/tools/run_check"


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
    if state_dir.exists():
        for child in state_dir.iterdir():
            child.unlink()


def _load_report() -> dict:
    return json.loads(REPORT.read_text(encoding="utf-8"))


def run_two_cycles() -> dict:
    _seal_tests_dir()
    _prepare_output_dir()
    result = subprocess.run(
        ["/app/environment/tools/run_check", "--scenario", "case-q1", "--cycles", "2"],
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


def run_three_cycles() -> dict:
    _seal_tests_dir()
    _prepare_output_dir()
    result = subprocess.run(
        ["/app/environment/tools/run_check", "--scenario", "case-q1", "--cycles", "3"],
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
def report_two_cycles() -> dict:
    assert Path(RUN_CHECK).is_file(), "run_check entrypoint missing"
    return run_two_cycles()


def test_inv_q01(report_two_cycles: dict) -> None:
    """Second cycle mount_tree_digest equals the first."""
    first = report_two_cycles["cycles"][0]["mount_tree_digest"]
    second = report_two_cycles["cycles"][1]["mount_tree_digest"]
    assert first == second


def test_inv_q02(report_two_cycles: dict) -> None:
    """Journal-backed want hints remain after the trim window."""
    for cycle in report_two_cycles["cycles"]:
        assert len(cycle["want_order"]) >= 3


def test_inv_q03(report_two_cycles: dict) -> None:
    """Every bind row generation matches active_generation."""
    for cycle in report_two_cycles["cycles"]:
        active = cycle["active_generation"]
        for row in cycle["bind_rows"]:
            assert row["generation"] == active


def test_inv_q04(report_two_cycles: dict) -> None:
    """Cycle 1 report is internally consistent."""
    cycle = report_two_cycles["cycles"][0]
    assert cycle["cycle_index"] == 1
    assert len(cycle["mount_tree_digest"]) == 64
    assert len(cycle["bind_rows"]) >= 2
    assert len(cycle["want_order"]) >= 3


def test_inv_q05(report_two_cycles: dict) -> None:
    """Bind rows stay identical across cycles when generations are stable."""
    assert report_two_cycles["cycles"][0]["bind_rows"] == report_two_cycles["cycles"][1]["bind_rows"]


def test_inv_q06(report_two_cycles: dict) -> None:
    """Backing units appear after dependencies in want_order."""
    for cycle in report_two_cycles["cycles"]:
        order = cycle["want_order"]
        assert "data-online" in order
        assert "deps-online" in order
        assert order.index("data-online") > order.index("deps-online")


def test_inv_q07(report_two_cycles: dict) -> None:
    """Schema fields and types match the public contract."""
    report = report_two_cycles
    assert report["scenario"] == "case-q1"
    assert isinstance(report["cycles"], list)
    assert len(report["cycles"]) == 2
    for cycle in report["cycles"]:
        assert isinstance(cycle["cycle_index"], int)
        assert isinstance(cycle["active_generation"], str)
        assert isinstance(cycle["want_order"], list)
        assert isinstance(cycle["mount_tree_digest"], str)
        assert len(cycle["mount_tree_digest"]) == 64
        for row in cycle["bind_rows"]:
            assert set(row.keys()) == {"alias", "generation"}
            assert isinstance(row["alias"], str)
            assert isinstance(row["generation"], str)


def test_inv_q08() -> None:
    """Third replay without code change keeps digest stable."""
    first = run_three_cycles()
    digests = [cycle["mount_tree_digest"] for cycle in first["cycles"]]
    assert len(set(digests)) == 1
