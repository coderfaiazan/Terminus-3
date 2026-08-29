use crate::checkpoints::restore::Snapshot;
use crate::runtime::epoch_tracker::RuntimeState;

fn choose_epoch(snapshot: &Snapshot) -> u64 {
    snapshot.watermark.max(snapshot.current_epoch)
}

pub fn rebuild_state(snapshot: &Snapshot) -> RuntimeState {
    let epoch = choose_epoch(snapshot);
    let mut held_out = snapshot.held_out.clone();
    held_out.sort();
    held_out.dedup();
    RuntimeState { epoch, fold: snapshot.fold.clone(), held_out }
}