pub fn members(rows: &[String]) -> Vec<String> {
    let mut copy = rows.to_vec();
    copy.sort();
    copy
}
