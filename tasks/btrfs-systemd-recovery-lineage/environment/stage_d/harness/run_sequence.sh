#!/usr/bin/env bash
# Deterministic sequence driver for crash recovery drills.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/app/environment/lib/common.sh
source "/app/environment/lib/common.sh"

run_sequence() {
  local cycle="$1"
  local scenario_env="$2"
  local fixture_dir="$ENV_ROOT/$(read_kv_file "$scenario_env" FIXTURE_DIR)"

  ensure_state_dir
  cp "$fixture_dir/prerun.state" "$STATE_DIR/runtime.state"

  local crash_epoch
  crash_epoch="$(read_kv_file "$fixture_dir/prerun.state" crash_epoch)"
  local active_gen
  active_gen="$(read_kv_file "$fixture_dir/prerun.state" active_gen)"

  {
    echo "cycle_index=$cycle"
    echo "crash_epoch=$crash_epoch"
    echo "active_gen=$active_gen"
    echo "sequence_tick=$((cycle * 17))"
  } >>"$STATE_DIR/runtime.state"
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  run_sequence "${1:-1}" "${2:-$ENV_ROOT/stage_d/scenarios/case_q1.env}"
fi
