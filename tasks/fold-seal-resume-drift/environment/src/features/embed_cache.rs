#[derive(Clone)]
pub struct Row {
    pub id: String,
    pub fold: String,
    pub epoch: u64,
    pub value: i64,
}

pub fn select_rows(rows: &[Row], requested: u64, fold: &str) -> Vec<Row> {
    rows.iter()
        .filter(|row| row.epoch == requested && row.fold == fold)
        .cloned()
        .collect()
}
