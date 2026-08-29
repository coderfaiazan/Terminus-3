"""Auth report invariants for the crypto coordination cluster."""

import hashlib
import json
import os
import subprocess
from pathlib import Path

import pytest

APP = Path("/app")
OUT = APP / "output"
REPORT = OUT / "auth_report.json"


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
    if state_dir.exists():
        for child in state_dir.iterdir():
            if child.is_file():
                child.unlink()
    try:
        os.chown(OUT, 999, 999)
        os.chown(state_dir, 999, 999)
    except PermissionError:
        pass


def _load_report() -> dict:
    return json.loads(REPORT.read_text(encoding="utf-8"))


def _digest_hex(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _stamp_digest(shard_id: str, decrypt_tok: str, audit_tok: str) -> str:
    return _digest_hex(f"{shard_id}:{decrypt_tok}:{audit_tok}")


def _pair_digest(digests: list[str]) -> str:
    return _digest_hex(";".join(sorted(digests)))


def run_check_once() -> dict:
    _seal_tests_dir()
    _prepare_output_dir()
    result = subprocess.run(
        ["/app/environment/tools/run_check", "--scenario", "case-q1"],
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
    assert Path("/app/environment/tools/run_check").is_file()
    return run_check_once()


def test_inv_q01(report: dict) -> None:
    """Combined lag-block and fresh-pass yields a non-reject token on every shard."""
    for shard in report["shards"]:
        assert shard["decrypt_verdict"] == shard["audit_verdict"]
    assert {shard["decrypt_verdict"] for shard in report["shards"]} != {"reject"}


def test_inv_q02(report: dict) -> None:
    """All three shards share one unanimous decrypt token with matching audit."""
    for shard in report["shards"]:
        assert shard["decrypt_verdict"] == shard["audit_verdict"]
    assert len(report["shards"]) == 3
    assert len({shard["decrypt_verdict"] for shard in report["shards"]}) == 1


def test_inv_q03(report: dict) -> None:
    """Decrypt and audit verdicts match per shard."""
    for shard in report["shards"]:
        assert shard["decrypt_verdict"] == shard["audit_verdict"]


def test_inv_q04(report: dict) -> None:
    """grace_width equals 8 for case-q1."""
    assert report["grace_width"] == 8


def test_inv_q05(report: dict) -> None:
    """stamp_digest matches disclosed per-shard formula."""
    for shard in report["shards"]:
        expected = _stamp_digest(
            shard["shard_id"],
            shard["decrypt_verdict"],
            shard["audit_verdict"],
        )
        assert shard["stamp_digest"] == expected
        assert len(shard["stamp_digest"]) == 64


def test_inv_q06(report: dict) -> None:
    """pair_digest matches disclosed sorted join formula."""
    digests = [shard["stamp_digest"] for shard in report["shards"]]
    assert report["pair_digest"] == _pair_digest(digests)
    assert len(report["pair_digest"]) == 64


def test_inv_q07(report: dict) -> None:
    """auth_report.json matches public schema types."""
    assert report["scenario"] == "case-q1"
    assert isinstance(report["epoch"], str)
    assert report["epoch"] != ""
    int(report["epoch"])
    assert isinstance(report["grace_width"], int)
    assert isinstance(report["shards"], list)
    for shard in report["shards"]:
        assert set(shard.keys()) == {
            "shard_id",
            "decrypt_verdict",
            "audit_verdict",
            "stamp_digest",
        }
        assert shard["decrypt_verdict"] in {"accept", "reject"}
        assert shard["audit_verdict"] in {"accept", "reject"}
        assert len(shard["stamp_digest"]) == 64


def test_inv_q08() -> None:
    """Second run without code change yields identical pair_digest."""
    first = run_check_once()
    second = run_check_once()
    assert first["pair_digest"] == second["pair_digest"]
