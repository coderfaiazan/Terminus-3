# Canonical GCC 13 bookworm runtime for offline C numeric lab repair.
FROM public.ecr.aws/docker/library/gcc:13-bookworm@sha256:930f2ebe239275fa67226654cb79273ea34eee672ae61c8a39f689c37fb7ac5c

WORKDIR /app
# rebuild-token: pytest-symlink-v2

RUN apt-get update && apt-get install -y --no-install-recommends \
  python3=3.11.2-1+b1 \
  python3-venv=3.11.2-1+b1 \
  tmux=3.3a-3 \
  asciinema=2.2.0-1 \
  ca-certificates=20230311+deb12u1 \
  make=4.3-4.1 \
  && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /opt/verifier \
  && /opt/verifier/bin/pip install --no-cache-dir \
      pytest==8.4.1 \
      pytest-json-ctrf==0.3.5 \
      pytest-randomly==3.16.0

ENV PATH=/opt/verifier/bin:${PATH}
RUN ln -sf /opt/verifier/bin/pytest /usr/local/bin/pytest && ln -sf /opt/verifier/bin/pytest /usr/bin/pytest

RUN groupadd -r -g 999 sandbox \
  && useradd -r -u 999 -g 999 -s /usr/sbin/nologin sandbox

RUN mkdir -p /app/output /app/output/.state \
  && chown -R sandbox:sandbox /app/output

COPY . /app/environment

RUN chmod +x /app/environment/tools/run_check \
  && make -C /app/environment bin/exec \
  && chown -R sandbox:sandbox /app/environment
