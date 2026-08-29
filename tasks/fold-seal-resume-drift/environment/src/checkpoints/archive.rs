use super::restore::Snapshot;

pub fn read_snapshot(resumed: bool) -> Snapshot {
    if resumed {
        Snapshot { watermark: 2, current_epoch: 7, fold: "fold_case".into(), held_out: vec!["s2".into(), "s4".into()] }
    } else {
        Snapshot { watermark: 7, current_epoch: 7, fold: "fold_case".into(), held_out: vec!["s2".into(), "s4".into()] }
    }
}
