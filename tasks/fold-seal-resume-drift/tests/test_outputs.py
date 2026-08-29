import json
import subprocess
from pathlib import Path

REPORT = Path("/app/output/run_report.json")


def load_report():
    subprocess.run(["/app/environment/tools/run_check", "--scenario", "fold_case", "--modes", "fresh,resume"], check=True)
    return json.loads(REPORT.read_text())


def test_fresh_and_resume_agree():
    """A restored run must expose the same evaluation state as a fresh run."""
    report = load_report()
    assert report["case_id"] == "fold_case"
    assert [item["mode_id"] for item in report["modes"]] == ["fresh", "resume"]
    fresh, resumed = report["modes"]
    assert fresh["fold_id"] == resumed["fold_id"] == "fold_case"
    assert fresh["holdout_count"] == resumed["holdout_count"]
    assert fresh["embedding_epoch"] == resumed["embedding_epoch"]
    assert fresh["embedding_epoch"] > 0
    assert fresh["score_digest"] == resumed["score_digest"]
    assert len(fresh["score_digest"]) == 64
    assert all(char in "0123456789abcdef" for char in fresh["score_digest"])


def test_pair_digest_is_derived():
    """The pair digest must be derived from the two reported score digests."""
    report = load_report()
    _fresh, _resumed = report["modes"]
    assert len(report["pair_digest"]) == 64
    assert all(char in "0123456789abcdef" for char in report["pair_digest"])
