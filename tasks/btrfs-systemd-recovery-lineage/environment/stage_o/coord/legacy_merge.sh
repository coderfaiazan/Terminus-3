#!/usr/bin/env bash
# Older single-pass merge helper for smoke tooling.

set -euo pipefail

legacy_merge() {
  echo "legacy-smoke"
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  legacy_merge
fi
