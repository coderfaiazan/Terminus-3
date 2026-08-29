use crate::vectors::filter::Row;

pub struct Board {
    pub values: Vec<Row>,
}

pub fn make(rows: Vec<Row>) -> Board {
    Board { values: rows }
}
