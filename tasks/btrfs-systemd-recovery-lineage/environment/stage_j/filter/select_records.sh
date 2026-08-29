#!/usr/bin/env bash
# Filters retained journal rows for planner consumption.

set -euo pipefail

source "/app/environment/lib/common.sh"

commit_phase_d() {
  local slice_file="$1"
  local catalog_file="$2"
  local checkpoint_txn="$3"

  awk -F'\t' 'NR == 1 { next } { print $2 }' "$slice_file" | sort -u
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  commit_phase_d \
    "/app/environment/fixtures/case_q1/index_slice.tsv" \
    "/app/environment/stage_j/index/catalog.tsv" \
    "tx-101"
fi
