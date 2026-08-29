# Canonical Debian bookworm-slim runtime for offline bash coordination-stack repair.
FROM public.ecr.aws/docker/library/debian:bookworm-slim@sha256:4724b8cc51e33e398f0e2e15e18d5ec2851ff0c2280647e1310bc1642182655d

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
  python3=3.11.2-1+b1 \
  python3-venv=3.11.2-1+b1 \
  tmux=3.3a-3 \
  asciinema=2.2.0-1 \
  patch=2.7.6-7 \
  ca-certificates=20230311+deb12u1 \
  && rm -rf /var/lib/apt/lists/*

RUN groupadd -r -g 999 sandbox \
  && useradd -r -u 999 -g 999 -s /usr/sbin/nologin sandbox

RUN mkdir -p /app/output

COPY . /app/environment

RUN chmod +x /app/environment/tools/run_check \
  /app/environment/tools/hash_report.sh \
  /app/environment/stage_d/harness/run_sequence.sh \
  /app/environment/stage_o/coord/phase_merge.sh \
  /app/environment/stage_o/coord/legacy_merge.sh \
  /app/environment/stage_c/link/resolve_target.sh \
  /app/environment/stage_c/link/probe_link.sh \
  /app/environment/stage_j/filter/select_records.sh \
  /app/environment/stage_j/filter/archive_scan.sh \
  /app/environment/stage_u/graph/build_edges.sh
