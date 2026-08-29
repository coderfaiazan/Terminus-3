#!/bin/bash
set -euo pipefail
cd /solution
bash ./apply_edge.sh
bash ./apply_rank.sh
bash ./apply_bond.sh
echo "rebuilding packctl"
bash /app/environment/scripts/mk_packctl.sh
echo "done"
