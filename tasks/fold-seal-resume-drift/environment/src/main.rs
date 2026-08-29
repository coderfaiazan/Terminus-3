use serde::Serialize;
use sha2::{Digest, Sha256};
use cycle_ledger_drift::checkpoints::archive::read_snapshot;
use cycle_ledger_drift::checkpoints::restore::rebuild_state;
use cycle_ledger_drift::eval::finalizer::fold_scores;
use cycle_ledger_drift::eval::score_board::make;
use cycle_ledger_drift::vectors::filter::{Row, select_rows};

#[derive(Serialize)]
struct ModeReport { mode_id: String, fold_id: String, holdout_count: usize, embedding_epoch: u64, score_digest: String }
#[derive(Serialize)]
struct Report { case_id: String, modes: Vec<ModeReport>, pair_digest: String }

fn run_mode(resumed: bool) -> ModeReport {
    let snapshot = read_snapshot(resumed);
    let state = rebuild_state(&snapshot);
    let rows = vec![
        Row { id: "s2".into(), fold: "fold_case".into(), epoch: 7, value: 13 },
        Row { id: "s4".into(), fold: "fold_case".into(), epoch: 7, value: 29 },
        Row { id: "s2".into(), fold: "fold_case".into(), epoch: 2, value: 99 },
    ];
    let chosen = select_rows(&rows, state.epoch, &state.fold);
    let held: Vec<Row> = chosen.into_iter().filter(|row| state.held_out.contains(&row.id)).collect();
    let digest = fold_scores(&make(held), state.epoch);
    ModeReport { mode_id: if resumed { "resume".into() } else { "fresh".into() }, fold_id: state.fold, holdout_count: state.held_out.len(), embedding_epoch: state.epoch, score_digest: digest }
}

fn main() {
    let fresh = run_mode(false);
    let resume = run_mode(true);
    let pair = format!("{};{}", fresh.score_digest, resume.score_digest);
    let report = Report {
        case_id: "fold_case".into(),
        modes: vec![fresh, resume],
        pair_digest: format!("{:x}", Sha256::digest(pair.as_bytes())),
    };
    std::fs::create_dir_all("/app/output").unwrap();
    std::fs::write("/app/output/run_report.json", serde_json::to_string_pretty(&report).unwrap()).unwrap();
}
