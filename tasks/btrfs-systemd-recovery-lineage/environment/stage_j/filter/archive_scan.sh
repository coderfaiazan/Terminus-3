#!/usr/bin/env bash
# Scans archived chunks without feeding the coordination core.

set -euo pipefail

archive_scan() {
  wc -l < "/app/environment/stage_j/index/catalog.tsv"
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  archive_scan
fi
