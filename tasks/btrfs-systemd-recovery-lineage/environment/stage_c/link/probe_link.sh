#!/usr/bin/env bash
# Read-only alias inspector for support tooling.

set -euo pipefail

source "/app/environment/lib/common.sh"

probe_link() {
  local alias="$1"
  tsv_lookup "$ENV_ROOT/stage_c/tables/link_rows.tsv" alias "$alias" slot_gen
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  probe_link "${1:-vol-deps}"
fi
