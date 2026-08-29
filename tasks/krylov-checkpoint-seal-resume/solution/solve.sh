#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

install -m 0644 "${ROOT_DIR}/fix/phase_roll.c" /app/environment/stage_p/coord/phase_roll.c
install -m 0644 "${ROOT_DIR}/fix/order_pass.c" /app/environment/stage_r/link/order_pass.c
install -m 0644 "${ROOT_DIR}/fix/pair_tie.c" /app/environment/stage_c/filter/pair_tie.c

make -C /app/environment bin/exec

mkdir -p /app/output /app/output/.state
/app/environment/tools/run_check --scenario case-q1 --modes fresh,resume
