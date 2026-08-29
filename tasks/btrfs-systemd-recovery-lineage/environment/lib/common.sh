#!/usr/bin/env bash
# Shared helpers for the node coordination stack.

ENV_ROOT="/app/environment"
STATE_DIR="/app/output/.state"

ensure_state_dir() {
  mkdir -p "$STATE_DIR"
}

read_kv_file() {
  local file="$1"
  local key="$2"
  awk -F= -v k="$key" '$1 == k { print $2; exit }' "$file"
}

read_tsv_column() {
  local file="$1"
  local col="$2"
  local row="$3"
  awk -F'\t' -v r="$row" -v c="$col" 'NR == r { print $c }' "$file"
}

tsv_lookup() {
  local file="$1"
  local key_col="$2"
  local key_val="$3"
  local out_col="$4"
  awk -F'\t' -v kc="$key_col" -v kv="$key_val" -v oc="$out_col" '
    NR == 1 {
      for (i = 1; i <= NF; i++) {
        if ($i == kc) key_idx = i
        if ($i == oc) out_idx = i
      }
      next
    }
    $key_idx == kv { print $out_idx; exit }
  ' "$file"
}

sorted_unique() {
  sort -u
}
