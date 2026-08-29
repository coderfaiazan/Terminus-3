#[derive(Clone)]
pub struct Row {
    pub id: String,
    pub fold: String,
    pub epoch: u64,
    pub value: i64,
}

fn belongs(row: &Row, requested: u64, fold: &str) -> bool {
    row.epoch == requested && row.fold == fold
}

pub fn select_rows(rows: &[Row], requested: u64, fold: &str) -> Vec<Row> {
    rows.iter().filter(|row| belongs(row, requested, fold)).cloned().collect()
}