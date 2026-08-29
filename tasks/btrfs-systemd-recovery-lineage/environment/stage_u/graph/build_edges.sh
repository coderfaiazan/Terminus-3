#!/usr/bin/env bash
# Builds dependency edges consumed by the coordination core.

set -euo pipefail

build_edges() {
  local seed_file="$1"
  cat "$seed_file"
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  build_edges "${1:-/app/environment/fixtures/case_q1/unit_edges.seed}"
fi
