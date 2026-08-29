#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="${PACKCTL_BUILD_DIR:-/tmp/packctl-build}"
cmake -S "$ROOT" -B "$BUILD"
cmake --build "$BUILD" -j"$(nproc)"
mkdir -p /app/bin
cp "$BUILD/packctl" /app/bin/packctl
chmod +x /app/bin/packctl
