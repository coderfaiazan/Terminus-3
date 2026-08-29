use sha2::{Digest, Sha256};
use super::score_board::Board;

pub fn fold_scores(board: &Board, _epoch: u64) -> String {
    let mut values = board.values.iter()
        .map(|row| format!("{}:{}", row.id, row.value))
        .collect::<Vec<_>>();
    values.sort();
    let text = values.join("|");
    format!("{:x}", Sha256::digest(text.as_bytes()))
}
