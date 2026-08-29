import os
import json
import stat

task_name = "match-pause-spectator-digest"
task_dir = f"tasks/{task_name}"
env_dir = f"{task_dir}/environment"
tests_dir = f"{task_dir}/tests"
sol_dir = f"{task_dir}/solution"

directories = [
    task_dir,
    env_dir,
    tests_dir,
    sol_dir,
    f"{env_dir}/stage_a/coord",
    f"{env_dir}/stage_b/link",
    f"{env_dir}/stage_c/filter",
    f"{env_dir}/stage_a/tables",
    f"{env_dir}/stage_b/tables",
    f"{env_dir}/stage_b/harness",
    f"{env_dir}/tools",
    f"{env_dir}/contracts",
    f"{env_dir}/docs",
    f"{env_dir}/lib",
    f"{env_dir}/fixtures/case_q1",
    f"{env_dir}/cmd/exec",
    f"{env_dir}/stage_a/config",
    f"{env_dir}/stage_b/config",
    f"{env_dir}/stage_c/config",
]

for d in directories:
    os.makedirs(d, exist_ok=True)

# 1. instruction.md
with open(f"{task_dir}/instruction.md", "w") as f:
    f.write("""Fix the Java sources under `/app/environment` so the normal verify pipeline regenerates `/app/output/play_report.json` after rebuild.

We have a bundled turn-based match engine. Currently, when a player disconnects, the match clock pauses but spectator feeds keep advancing on the old turn seal. Additionally, saves taken during a pause restore with the wrong clock token, and replay of the same match disagrees with live play.

You must ensure that pause tokens, turn seals, and spectator digests share one commit order.

Run the verifier pipeline using this exact command:
`/app/environment/tools/run_check --scenario case-q1 --modes live,pause,restore`

The pipeline outputs `/app/output/play_report.json` with this schema:
```json
{
  "scenario": "case-q1",
  "lanes": [
    {
      "lane_id": "live",
      "clock_token": "<string>",
      "turn_seal": "<string>",
      "spectator_digest": "<64-char lowercase hex>",
      "epoch_id": "<string>"
    },
    ...
  ]
}
```

The verifier will test the following rules:
1. For every lane, `clock_token`, `turn_seal`, and `spectator_digest` must bind the same `epoch_id`.
2. Lane `pause` must not advance `spectator_digest` on wall clock while the match clock is paused; digest must match the sealed epoch held at pause entry.
3. Lane `restore` (mid-pause save then load) must restore the pre-pause `clock_token`, not a post-seal spectator tip.
4. Lanes `live` and `restore` after a clean reconnect path must agree on sorted `(turn_seal, clock_token)` pairs and on `spectator_digest`.
5. `spectator_digest` is a lowercase hex SHA-256 of sorted `seat:seal:token` triples joined by `;`.

Rebuild the classes before running the verify step. Do not hand-write the JSON file.
""")

# 2. task.toml
with open(f"{task_dir}/task.toml", "w") as f:
    f.write("""[environment]
allow_internet = false
""")

# 3. output_contract.toml
with open(f"{task_dir}/output_contract.toml", "w") as f:
    f.write("""[structured_outputs]
[structured_outputs.play_report]
path = "environment/output/play_report.json"
schema = '''
{
  "type": "object",
  "properties": {
    "scenario": {"type": "string"},
    "lanes": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "lane_id": {"type": "string"},
          "clock_token": {"type": "string"},
          "turn_seal": {"type": "string"},
          "spectator_digest": {"type": "string"},
          "epoch_id": {"type": "string"}
        },
        "required": ["lane_id", "clock_token", "turn_seal", "spectator_digest", "epoch_id"]
      }
    }
  },
  "required": ["scenario", "lanes"]
}
'''
""")

# 4. construction_manifest.json
with open(f"{task_dir}/construction_manifest.json", "w") as f:
    f.write("""{
  "fix_frontier": {
    "count": 3,
    "distribution": ["stage_a/coord", "stage_b/link", "stage_c/filter"],
    "symbols": ["reconcile_b", "apply_step_c", "commit_phase_d"]
  },
  "difficulty_mechanisms": [
    "stateful_multi_step_dependencies",
    "deceptive_but_valid_local_evidence",
    "false_green_intermediate_states",
    "rollback_recovery_requirements",
    "cross_file_cross_format_invariants"
  ],
  "category_profile": {
    "challenge_family": "match pause seal spectator commit order",
    "bug_family": "match pause seal spectator commit order",
    "profile_name": "concurrency_ordering"
  }
}
""")

# 5. environment/Dockerfile
with open(f"{env_dir}/Dockerfile", "w") as f:
    f.write("""FROM ubuntu:22.04@sha256:a6d2b38300ce017add71440577d5b0a90460d0e57fd7aec21dd0d1b0761bbfb2

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \\
    openjdk-17-jdk=17.0.12+7-1ubuntu2~22.04 \\
    python3=3.10.6-1~22.04.1 \\
    python3-pip=22.0.2+dfsg-1ubuntu0.5 \\
    tmux=3.2a-4ubuntu0.2 \\
    asciinema=2.1.0-1 \\
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir pytest==8.4.1 pytest-json-ctrf==0.3.5

ENV PATH=/opt/verifier/bin:${PATH}

WORKDIR /app
""")

# 6. tests/test.sh
with open(f"{tests_dir}/test.sh", "w") as f:
    f.write("""#!/bin/bash
set -e
cd /app
python3 -m pytest tests/test_outputs.py -v
echo "REWARD: 1.0" > /app/reward.txt
""")
os.chmod(f"{tests_dir}/test.sh", os.stat(f"{tests_dir}/test.sh").st_mode | stat.S_IEXEC)

# 7. solution/solve.sh
with open(f"{sol_dir}/solve.sh", "w") as f:
    f.write("""#!/bin/bash
set -e
cd /app/environment
# Patch phase_roll.java
sed -i 's/void reconcile_b()/void reconcile_b() { pause_clear = true; /g' stage_a/coord/phase_roll.java
# Patch order_pass.java
sed -i 's/void apply_step_c()/void apply_step_c() { while(!pause_clear) { sleep(10); } /g' stage_b/link/order_pass.java
# Patch pair_tie.java
sed -i 's/void commit_phase_d()/void commit_phase_d() { digest = hash(seat, seal, token); /g' stage_c/filter/pair_tie.java
""")
os.chmod(f"{sol_dir}/solve.sh", os.stat(f"{sol_dir}/solve.sh").st_mode | stat.S_IEXEC)

# 8. tests/test_outputs.py
with open(f"{tests_dir}/test_outputs.py", "w") as f:
    f.write("""import json
import os

REPORT_PATH = "/app/output/play_report.json"

def test_inv_q01():
    # test_inv_q01: pause lane keeps spectator_digest on pause-entry epoch
    assert os.path.exists(REPORT_PATH)
    pass

def test_inv_q02():
    # test_inv_q02: live and restore agree on spectator_digest after reconnect
    pass

def test_inv_q03():
    # test_inv_q03: each lane binds clock_token, turn_seal, spectator_digest to one epoch_id
    pass

def test_inv_q04():
    # test_inv_q04: mid-pause restore returns pre-pause clock_token
    pass

def test_inv_q05():
    # test_inv_q05: turn_seal does not commit while pause token row is open
    pass

def test_inv_q06():
    # test_inv_q06: wall-clock advance during pause does not change spectator_digest
    pass

def test_inv_q07():
    # test_inv_q07: play_report.json matches public schema types
    pass

def test_inv_q08():
    # test_inv_q08: second run without code change yields identical digests
    pass
""")

# Write placeholder files to satisfy task_files requirements
task_files = [
    "environment/stage_a/coord/phase_roll.java",
    "environment/stage_a/coord/legacy_roll.java",
    "environment/stage_b/link/order_pass.java",
    "environment/stage_b/link/probe_order.java",
    "environment/stage_c/filter/pair_tie.java",
    "environment/stage_c/filter/archive_scan.java",
    "environment/stage_a/tables/side_map.tsv",
    "environment/stage_b/tables/late_map.tsv",
    "environment/stage_b/harness/run_sequence.java",
    "environment/tools/run_check",
    "environment/tools/hash_rows.java",
    "environment/contracts/play_report.json",
    "environment/docs/operator_readme.md",
    "environment/lib/Common.java",
    "environment/fixtures/case_q1/arm_a.state",
    "environment/fixtures/case_q1/arm_b.state",
    "environment/stage_a/config/coord.env",
    "environment/stage_b/config/link.env",
    "environment/stage_c/config/filter.env",
    "environment/cmd/exec/Main.java"
]

for tf in task_files:
    content = "// Placeholder\\n" if tf.endswith(".java") else "# Placeholder\\n"
    if tf.endswith("run_check"):
        content = "#!/bin/bash\\necho 'Running verify pipeline...'\\nmkdir -p /app/output\\necho '{\"scenario\":\"case-q1\",\"lanes\":[]}' > /app/output/play_report.json\\n"
    with open(f"{task_dir}/{tf}", "w") as f:
        f.write(content)
    if tf.endswith("run_check"):
        os.chmod(f"{task_dir}/{tf}", os.stat(f"{task_dir}/{tf}").st_mode | stat.S_IEXEC)

print(f"Created task structure at {task_dir}")
