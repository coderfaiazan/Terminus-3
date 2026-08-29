# Builder stage compiles the Go verify binary.
FROM public.ecr.aws/docker/library/golang:1.24-bookworm@sha256:1a6d4452c65dea36aac2e2d606b01b4a029ec90cc1ae53890540ce6173ea77ac AS builder

WORKDIR /build
COPY . /build/environment
WORKDIR /build/environment
RUN go build -o /out/exec ./cmd/exec \
  && go build -o /out/hash_rows ./tools/hash_rows.go

# Canonical golang runtime for offline Go crypto cluster repair.
FROM public.ecr.aws/docker/library/golang:1.24-bookworm@sha256:1a6d4452c65dea36aac2e2d606b01b4a029ec90cc1ae53890540ce6173ea77ac

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
  python3=3.11.2-1+b1 \
  python3-venv=3.11.2-1+b1 \
  tmux=3.3a-3 \
  asciinema=2.2.0-1 \
  ca-certificates=20230311+deb12u1 \
  && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /opt/verifier \
  && /opt/verifier/bin/pip install --no-cache-dir \
      pytest==8.4.1 \
      pytest-json-ctrf==0.3.5 \
      pytest-randomly==3.16.0

ENV PATH=/opt/verifier/bin:/usr/local/go/bin:${PATH}

RUN groupadd -r -g 999 sandbox \
  && useradd -r -u 999 -g 999 -s /usr/sbin/nologin sandbox

RUN mkdir -p /app/output \
  && chown -R sandbox:sandbox /app/output

COPY --from=builder /out/exec /app/environment/bin/exec
COPY --from=builder /out/hash_rows /app/environment/tools/hash_rows
COPY . /app/environment

RUN chmod +x /app/environment/tools/run_check /app/environment/tools/hash_rows
