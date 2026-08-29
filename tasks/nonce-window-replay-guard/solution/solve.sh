#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

install -m 0644 "${ROOT_DIR}/fix/phase_merge.go" /app/environment/stage_k/coord/phase_merge.go
install -m 0644 "${ROOT_DIR}/fix/continue_lane.go" /app/environment/stage_k/coord/continue_lane.go
install -m 0644 "${ROOT_DIR}/fix/check_bounds.go" /app/environment/stage_d/link/check_bounds.go
install -m 0644 "${ROOT_DIR}/fix/stamp_match.go" /app/environment/stage_a/filter/stamp_match.go

cd /app/environment
/usr/local/go/bin/go build -o /app/environment/bin/exec ./cmd/exec
