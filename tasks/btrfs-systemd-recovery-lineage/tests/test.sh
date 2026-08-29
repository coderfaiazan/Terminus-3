#!/bin/bash

if [ "$PWD" = "/" ]; then
    echo "Error: No working directory set. Please set a WORKDIR in your Dockerfile."
    exit 1
fi

mkdir -p /logs/verifier /app/output/.state
chmod 700 /logs/verifier
echo 0 > /logs/verifier/reward.txt
chown -R 999:999 /app/output

PYTEST=/opt/verifier/bin/pytest
if [ ! -x "$PYTEST" ]; then
    # Harbor runs test.sh in the agent image; the Terminus 3 platform uses tests/Dockerfile.
    . /tests/bootstrap_pytest.sh
    PYTEST=/tmp/tb3-verifier/bin/pytest
fi

# Don't change anything below this line except for adding additional Python dependencies
"$PYTEST" --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA

# Produce reward file (REQUIRED)
if [ $? -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
