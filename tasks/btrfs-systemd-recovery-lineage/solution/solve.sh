#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cd /app/environment

install -m 0755 "${ROOT_DIR}/fix/phase_merge.sh" stage_o/coord/phase_merge.sh
install -m 0755 "${ROOT_DIR}/fix/resolve_target.sh" stage_c/link/resolve_target.sh
install -m 0755 "${ROOT_DIR}/fix/select_records.sh" stage_j/filter/select_records.sh

mkdir -p /app/output
rm -rf /app/output/.state
bash /app/environment/tools/run_check --scenario case-q1 --cycles 2
