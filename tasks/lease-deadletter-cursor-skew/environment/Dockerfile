# Offline Node job-runner lineage alignment environment.
FROM public.ecr.aws/docker/library/node:22-bookworm-slim@sha256:f3a68cf41a855d227d1b0ab832bed9749469ef38cf4f58182fb8c893bc462383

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

ENV PATH=/opt/verifier/bin:${PATH}

RUN groupadd -r -g 999 sandbox \
  && useradd -r -u 999 -g 999 -s /usr/sbin/nologin sandbox

RUN mkdir -p /app/output \
  && chown -R sandbox:sandbox /app/output

COPY . /app/environment

RUN chmod +x /app/environment/tools/run_check
