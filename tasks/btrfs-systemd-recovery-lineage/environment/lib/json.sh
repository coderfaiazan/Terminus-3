#!/usr/bin/env bash
# JSON assembly helpers for cycle reports.

json_escape() {
  python3 -c 'import json,sys; print(json.dumps(sys.stdin.read()))' <<<"$1" | sed 's/^"//;s/"$//'
}

json_array_from_lines() {
  python3 -c '
import json, sys
items = [line.strip() for line in sys.stdin if line.strip()]
print(json.dumps(items, separators=(",", ":")))
'
}

json_bind_rows() {
  python3 -c '
import json, sys
rows = []
for line in sys.stdin:
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    alias, generation = line.split("\t", 1)
    rows.append({"alias": alias, "generation": generation})
rows.sort(key=lambda r: r["alias"])
print(json.dumps(rows, separators=(",", ":")))
'
}
