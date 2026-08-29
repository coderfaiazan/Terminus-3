# Canonical Temurin JDK verifier runtime for separate-mode grading.
FROM public.ecr.aws/docker/library/eclipse-temurin:21-jdk-jammy@sha256:25d1276565738d3c805e632a4542c3a7598866ef967f4def6544c15de3a74b14

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3=3.10.6-1~22.04.1 \
        python3-venv=3.10.6-1~22.04.1 \
        ca-certificates=20260601~22.04.1 \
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

COPY . /tests/

WORKDIR /app
