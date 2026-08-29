#!/usr/bin/env bash
# Maps alias rows to active generation tags.

set -euo pipefail

source "/app/environment/lib/common.sh"

apply_step_c() {
  local rows_file="$1"
  local tag_file="$2"
  local root_tag="$3"

  awk -F'\t' '
    NR == 1 { next }
    {
      printf "%s\t%s\n", $1, $2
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
