FROM public.ecr.aws/docker/library/rust:1.85-slim@sha256:9f841bbe9e7d8e37ceb96ed907265a3a0df7f44e3737d0b100e7907a679acb36

RUN apt-get update && apt-get install -y --no-install-recommends tmux=3.3a-3 asciinema=2.2.0-1 python3=3.11.2-1+b1 python3-pip=23.0.1+dfsg-1 && rm -rf /var/lib/apt/lists/*
RUN python3 -m pip install --no-cache-dir --break-system-packages pytest==8.4.1 pytest-json-ctrf==0.3.5

WORKDIR /app/environment
COPY . /app/environment/
RUN cargo build --release
RUN chmod +x /app/environment/tools/run_check
ENV PATH="/app/environment/target/release:${PATH}"
