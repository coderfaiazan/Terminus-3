#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

install -m 0644 "${ROOT_DIR}/fix/phase_roll.java" /app/environment/stage_e/coord/phase_roll.java
install -m 0644 "${ROOT_DIR}/fix/order_pass.java" /app/environment/stage_n/link/order_pass.java
install -m 0644 "${ROOT_DIR}/fix/pair_tie.java" /app/environment/stage_k/filter/pair_tie.java

mkdir -p /app/environment/classes
find /app/environment -name '*.java' -print0 | sort -z | xargs -0 javac -encoding UTF-8 -d /app/environment/classes
