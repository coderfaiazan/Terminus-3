FROM public.ecr.aws/docker/library/eclipse-temurin:21-jdk-jammy@sha256:25d1276565738d3c805e632a4542c3a7598866ef967f4def6544c15de3a74b14
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends tmux=3.2a-4ubuntu0.2 asciinema=2.2.0-1 && rm -rf /var/lib/apt/lists/*
RUN apt-get update && apt-get install -y --no-install-recommends python3=3.10.12-1~22.04.8 python3-pip=22.0.2+dfsg-1 && rm -rf /var/lib/apt/lists/*
RUN python3 -m pip install --no-cache-dir pytest==8.4.1 pytest-json-ctrf==0.3.5
COPY . /app/environment
RUN mkdir -p /app/output /app/build
CMD ["/bin/bash"]
