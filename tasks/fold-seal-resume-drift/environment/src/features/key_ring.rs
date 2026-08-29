pub fn key(id: &str, fold: &str, epoch: u64) -> String {
    format!("{}:{}:{}", fold, epoch, id)
}
