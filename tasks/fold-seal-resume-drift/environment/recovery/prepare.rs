use crate::checkpoints::archive;
use crate::eval::score_board::{make, Board};
use crate::recovery::replay::rebuild_state;
use crate::vectors::filter::{select_rows, Row};

pub struct Prepared {
    pub board: Board,
    pub epoch: u64,
    pub fold: String,
    pub count: usize,
}

pub fn prepare(resumed: bool) -> Prepared {
    let snapshot = archive::read_snapshot(resumed);
    let state = rebuild_state(&snapshot);
    let rows = vec![
        Row { id: "s2".into(), fold: "fold_case".into(), epoch: 7, value: 13 },
        Row { id: "s4".into(), fold: "fold_case".into(), epoch: 7, value: 29 },
        Row { id: "s2".into(), fold: "fold_case".into(), epoch: 2, value: 99 },
    ];
    let chosen = select_rows(&rows, state.epoch, &state.fold);
    let held: Vec<Row> = chosen.into_iter().filter(|row| state.held_out.contains(&row.id)).collect();
    let count = snapshot.held_out.len();
    Prepared { board: make(held), epoch: state.epoch, fold: state.fold, count }
}