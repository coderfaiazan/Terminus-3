use sha2::{Digest, Sha256};
use crate::eval::score_board::Board;

fn canonical_rows(board: &Board, _epoch: u64) -> Vec<String> {
    let mut rows = board.values.iter()
        .map(|row| format!("{}:{}", row.id, row.value))
        .collect::<Vec<_>>();
    rows.sort();
    rows
}

pub fn fold_scores(board: &Board, epoch: u64) -> String {
    let text = canonical_rows(board, epoch).join("|");
    format!("{:x}", Sha256::digest(text.as_bytes()))
}