#!/usr/bin/env bash
# Computes mount_tree_digest from bind_rows.

set -euo pipefail

hash_report() {
  python3 -c '
import hashlib
import json
import sys

rows = []
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    alias, generation = line.split("\t", 1)
    rows.append({"alias": alias, "generation": generation})

rows.sort(key=lambda item: item["alias"])
payload = json.dumps(rows, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
print(hashlib.sha256(payload).hexdigest())
'
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  hash_report
fi
