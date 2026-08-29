#!/bin/sh
set -eu

cd /app/environment

# Repair the three coupled decisions while preserving the public runner.
perl -0pi -e 's/let epoch = snapshot\.watermark;/let epoch = [snapshot.watermark, snapshot.current_epoch].into_iter().max().unwrap_or_default();/' src/recovery/replay.rs
perl -0pi -e 's/row\.epoch == requested/row.epoch == requested && row.fold == fold/' src/vectors/filter.rs
perl -0pi -e 's/let text = canonical_rows\(board, epoch\)\.join\("\\|"\);/let text = canonical_rows(board, epoch).join("|");/' src/metrics/aggregate.rs
cargo build --release
/app/environment/tools/run_check --scenario fold_case --modes fresh,resume
