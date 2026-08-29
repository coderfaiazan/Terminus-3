#!/usr/bin/env bash
# Maps alias rows to active generation tags.

set -euo pipefail

source "/app/environment/lib/common.sh"

apply_step_c() {
  local rows_file="$1"
  local tag_file="$2"
  local root_tag="$3"

  local active_gen
  active_gen="$(tsv_lookup "$tag_file" node_tag "$root_tag" active_gen)"
  local merge_epoch
  merge_epoch="$(read_kv_file "$STATE_DIR/runtime.state" merge_epoch)"
  local crash_epoch
  crash_epoch="$(read_kv_file "$STATE_DIR/runtime.state" crash_epoch)"

  awk -F'\t' -v active="$active_gen" -v merge="$merge_epoch" -v crash="$crash_epoch" '
    NR == 1 { next }
    {
      gen = $2
      if (merge == crash) {
        gen = active
      }
      printf "%s\t%s\n", $1, gen
    }
  ' "$rows_file"

  if [[ -s "$STATE_DIR/extra_bind.tsv" ]]; then
    cat "$STATE_DIR/extra_bind.tsv"
  fi
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  apply_step_c \
    "/app/environment/stage_c/tables/link_rows.tsv" \
    "/app/environment/stage_c/tables/tag_table.tsv" \
    "root-a"
fi
