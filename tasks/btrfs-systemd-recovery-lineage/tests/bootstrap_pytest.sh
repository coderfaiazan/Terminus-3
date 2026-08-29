#!/bin/bash
python3 -m venv /tmp/tb3-verifier >&2
/tmp/tb3-verifier/bin/pip install /tests/wheels/*.whl >&2
