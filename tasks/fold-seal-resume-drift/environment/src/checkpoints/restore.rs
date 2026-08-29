use crate::runtime::epoch_tracker::RuntimeState;

pub struct Snapshot {
    pub watermark: u64,
    pub current_epoch: u64,
    pub fold: String,
    pub held_out: Vec<String>,
}

pub fn rebuild_state(snapshot: &Snapshot) -> RuntimeState {
    let active = snapshot.watermark.max(snapshot.current_epoch);
    let mut held_out = snapshot.held_out.clone();
    held_out.sort();
    held_out.dedup();
    RuntimeState {
        epoch: active,
        fold: snapshot.fold.clone(),
        held_out,
    }
}
