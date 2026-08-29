#!/usr/bin/env bash
# Epoch merge and want emission for the coordination core.

set -euo pipefail

source "/app/environment/lib/common.sh"

prep_merge_epoch() {
  local cycle="$1"
  local crash_epoch
  crash_epoch="$(read_kv_file "$STATE_DIR/runtime.state" crash_epoch)"

  local merge_epoch="$crash_epoch"
  if [[ "$cycle" -gt 1 ]]; then
    merge_epoch=$((crash_epoch - 1))
  fi

  {
    echo "merge_epoch=$merge_epoch"
  } >>"$STATE_DIR/runtime.state"

  if [[ "$merge_epoch" != "$crash_epoch" ]]; then
    printf 'vol-shadow\tgen-6\n' >"$STATE_DIR/extra_bind.tsv"
  else
    : >"$STATE_DIR/extra_bind.tsv"
  fi
}

reconcile_b() {
  local cycle="$1"
  local journal_units="$2"
  local edges_file="$3"

  prep_merge_epoch "$cycle"

  local hinted
  hinted="$(printf '%s\n' "$journal_units" | awk 'NF' | sort -u)"

  python3 - <<PY
import json
from collections import defaultdict, deque

edges_file = "$edges_file"
hints = [line.strip() for line in """$hinted""".splitlines() if line.strip()]

deps = defaultdict(list)
vertices = set(hints)
with open(edges_file, encoding="utf-8") as fh:
    next(fh, None)
    for line in fh:
        unit, dep = line.rstrip("\n").split("\t")
        deps[unit].append(dep)
        vertices.add(unit)
        vertices.add(dep)

indeg = {vertex: 0 for vertex in vertices}
for unit, dep_list in deps.items():
    indeg[unit] = len(dep_list)

queue = deque(sorted([vertex for vertex in vertices if indeg[vertex] == 0]))
order = []
while queue:
    vertex = queue.popleft()
    order.append(vertex)
    for unit, dep_list in deps.items():
        if vertex in dep_list:
            indeg[unit] -= 1
            if indeg[unit] == 0:
                queue.append(unit)
    queue = deque(sorted(queue))

hint_set = set(hints)
order = [unit for unit in order if unit in hint_set]
print(json.dumps(order))
PY
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  reconcile_b "${1:-1}" "${2:-}" "${3:-/app/environment/fixtures/case_q1/unit_edges.seed}"
fi
