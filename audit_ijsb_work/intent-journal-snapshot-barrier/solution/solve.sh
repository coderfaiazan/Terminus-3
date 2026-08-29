#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

install -m 0644 "${ROOT_DIR}/fix/phase_roll.rb" /app/environment/stage_w/coord/phase_roll.rb
install -m 0644 "${ROOT_DIR}/fix/order_pass.rb" /app/environment/stage_b/link/order_pass.rb
install -m 0644 "${ROOT_DIR}/fix/pair_tie.rb" /app/environment/stage_v/filter/pair_tie.rb
