#[derive(Clone)]
pub struct RuntimeState {
    pub epoch: u64,
    pub fold: String,
    pub held_out: Vec<String>,
}
