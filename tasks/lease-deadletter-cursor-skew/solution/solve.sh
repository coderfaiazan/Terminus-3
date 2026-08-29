#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

install -m 0644 "${ROOT_DIR}/fix/phase_roll.js" /app/environment/stage_l/coord/phase_roll.js
install -m 0644 "${ROOT_DIR}/fix/order_pass.js" /app/environment/stage_k/link/order_pass.js
install -m 0644 "${ROOT_DIR}/fix/pair_tie.js" /app/environment/stage_d/filter/pair_tie.js
