use serde::Serialize;
use sha2::{Digest, Sha256};
use crate::metrics::aggregate::fold_scores;
use crate::recovery::prepare::prepare;

#[derive(Serialize)]
struct ModeReport { mode_id: String, fold_id: String, holdout_count: usize, embedding_epoch: u64, score_digest: String }
#[derive(Serialize)]
struct Report { case_id: String, modes: Vec<ModeReport>, pair_digest: String }

fn one(resumed: bool) -> ModeReport {
    let prepared = prepare(resumed);
    ModeReport { mode_id: if resumed { "resume".into() } else { "fresh".into() }, fold_id: prepared.fold, holdout_count: prepared.count, embedding_epoch: prepared.epoch, score_digest: fold_scores(&prepared.board, prepared.epoch) }
}

pub fn write_report() {
    let first = one(false);
    let second = one(true);
    let pair = format!("{};{}", first.score_digest, second.score_digest);
    let report = Report { case_id: "fold_case".into(), modes: vec![first, second], pair_digest: format!("{:x}", Sha256::digest(pair.as_bytes())) };
    std::fs::create_dir_all("/app/output").unwrap();
    std::fs::write("/app/output/run_report.json", serde_json::to_string_pretty(&report).unwrap()).unwrap();
}