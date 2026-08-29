# Canonical GCC bookworm verifier runtime for separate-mode grading.
FROM public.ecr.aws/docker/library/gcc:13-bookworm@sha256:930f2ebe239275fa67226654cb79273ea34eee672ae61c8a39f689c37fb7ac5c

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3=3.11.2-1+b1 \
        python3-venv=3.11.2-1+b1 \
        make=4.3-4.1 \
        ca-certificates=20230311+deb12u1 \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd -r -g 999 sandbox \
    && useradd -r -u 999 -g 999 -s /usr/sbin/nologin sandbox

RUN python3 -m venv /opt/verifier \
  && /opt/verifier/bin/pip install --no-cache-dir \
      pytest==8.4.1 \
      pytest-json-ctrf==0.3.5 \
      pytest-randomly==3.16.0 \
    && ln -sf /opt/verifier/bin/pytest /usr/local/bin/pytest

RUN mkdir -p /app/environment /app/output /logs/verifier

ENV PATH=/opt/verifier/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

# Ensure pytest is discoverable even if PATH is reset by the harness.
RUN ln -sf /opt/verifier/bin/pytest /usr/local/bin/pytest \
  && ln -sf /opt/verifier/bin/pytest /usr/bin/pytest \
  && /usr/bin/pytest --version

COPY . /tests/

WORKDIR /app
# rebuild-token: pytest-symlink-v2
