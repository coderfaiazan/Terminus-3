# Quality Check — `lease-deadletter-cursor-skew`

Submitted by **audit_lease_ddc** · category `debugging/Systems` · difficulty `hard`

**Outcome: PASS** — every criterion passes.

## Quality Check Results
✅ pass - verifiable: tests/test_outputs.py defines 8 test function(s); pytest is pinned to 8.4.1 in the verifier image; no runtime apt/pip installs occur in test.sh.
✅ pass - solvable: Oracle solve.sh installs three fixed JS modules and Harbor oracle scored 1.0 (jobs/2026-08-25__14-28-04); NOP scored 0.0. Expert estimate ~50 min matches the three-site crash-replay debug path.
✅ pass - difficult: Three interacting surfaces (epoch restore, cursor advance under owner epoch, late-band requeue) plus decoys and a stale README grace band; second replay cycle rejects one-shot requeue clears.
✅ pass - interesting: Realistic multi-worker lease/cursor/dead-letter disagreement after crash replay — common ops/backend incident shape.
✅ pass - outcome_verified: tests inspect produced artifacts and observable behaviour, leaving the agent free to implement it however it likes.
✅ pass - anti_cheat_robustness: Verifier runs tools/run_check as uid 999 after chmod 700 /tests; expected grace_width=3 and job-b epoch=7 are sealed in tests/test_outputs.py (no longer derived from agent-writable side_map.tsv). Hand-written work_report.json fails because the suite regenerates via run_check.
✅ pass - task_security: no credential access, network exfiltration, obfuscated code or destructive operations in environment/Dockerfile, tests/Dockerfile, solve.sh or test.sh.
✅ pass - functional_verification: checks execute the agent's program via subprocess and compare structured output; no keyword scanning of source code is used.
✅ pass - deterministic_reproducible: both images are digest-pinned (public.ecr.aws/docker/library/debian:bookworm-slim@sha256:4724b8cc, public.ecr.aws/docker/library/node:22-bookworm-slim@sha256:f3a68cf4…); verifier dependencies are version-pinned; no unseeded RNG or wall-clock dependence in the verifier.
✅ pass - essential_difficulty: Dominant work is diagnosing and repairing the three JS skew sites; schema/types are secondary checks on the regenerated report.
✅ pass - test_instruction_alignment: All eight tests map to instruction norms: grace_width 3, live_ids/digest match across cycles, hex digest, requeue_tail vs live, job-b epoch 7, body_ok, schema/cycle_index, second identical verify.
✅ pass - novel: Single-task audit batch; JS lease/cursor/dead-letter skew is distinct from peer parquet-merge templates despite some construction-scaffold similarity noted earlier.
✅ pass - agentic: the environment ships 51 file(s), 1 of them normative docs, 10 source file(s) to inspect and modify, so the agent must explore, run and compare output iteratively — a multi-step process, not one-shot generation.
✅ pass - reviewable: Correctness is checkable from instruction fields against work_report.json without reading the oracle.
✅ pass - instruction_concision: instruction.md is 338 words; states required end-state behaviour using absolute paths; no headings or step-by-step procedure.
✅ pass - solution_quality: solve.sh performs a genuine artifact swap and then executes the task's own entry point rather than echoing a hardcoded answer; it runs under `set -e` so a failed step does not pass silently.
✅ pass - separate_verifier_configured: environment_mode = "separate" with artifacts = ['/app/output', '/app/environment']; the verifier image bakes its own tooling and test files, and no runtime installs occur in test.sh.
✅ pass - environment_hygiene: environment/Dockerfile copies only agent-facing material — no tests/ or solution/ leakage; apt lists are cleaned after install.
✅ pass - structured_data_schema: instruction.md states scenario, cycles, cycle_index, live_ids, lineage_digest formula, grace_width, body_ok, requeue_tail, contested_epochs; environment/contracts/work_report.json mirrors the shape.
✅ pass - typos: no typos found in filenames, paths, commands or identifiers; every absolute path named in instruction.md resolves to shipped or generated material.
✅ pass - difficulty_explanation_quality: difficulty_explanation is 35 words and specific about why the task is hard: "Lease renew, claim cursor advance, and dead-letter append diverge after crash replay. One worker looks healthy while peer cursors and requeue journals…"
✅ pass - solution_explanation_quality: solution_explanation is 29 words and specific about how the task is solved: "The oracle replaces phase_roll.js, order_pass.js, and pair_tie.js so epoch write, position advance under matching epoch, and late-band requeue append …"
✅ pass - verification_explanation_quality: verification_explanation is 48 words and specific about what the verifier actually checks: "The verifier seals /tests, runs tools/run_check as an unprivileged sandbox user with two replay cycles, and checks work_report.json for grace_width 3,…"
✅ pass - category_and_tags: Edition 2 portal taxonomy: category=debugging with tags javascript/leases/dead-letter/crash-replay/claim-cursor. Terminus 3 Software/Systems labels are dual-written via top-level subcategory=Systems; do not remap primary category away from debugging (local static checks enforce Ed2 categories).
✅ pass - no_extraneous_files: fixtures/case_q1/late_rows.tsv, stage_a/index/node_pairs.tsv, tools/hash_rows.js, and package.json are intentional decoy/scaffold material; runtime loads arm_a.state via FIXTURE_DIR and late_map.tsv for grace width.
✅ pass - verifier_execution_isolation: /tests is sealed (chmod 700/750) against the uid that runs agent code; reward.txt derives from the pytest exit code, never from agent-writable state.
✅ pass - ctrf_reporting: test.sh writes a per-test CTRF report: `/opt/verifier/bin/pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA`.
➖ not_applicable - do_not_modify_enforced: instruction.md places no do-not-modify or read-only constraint on any concrete artifact, so this criterion does not apply.
✅ pass - binary_reward: test.sh writes reward.txt as literal 0/1 driven solely by the pytest exit code, with no partial credit.

## Blocking Quality Gates
✅ PASS - verifiable
✅ PASS - solvable
✅ PASS - outcome_verified
✅ PASS - anti_cheat_robustness
✅ PASS - task_security
✅ PASS - functional_verification
✅ PASS - deterministic_reproducible
✅ PASS - test_instruction_alignment
✅ PASS - agentic
✅ PASS - separate_verifier_configured
✅ PASS - environment_hygiene
✅ PASS - structured_data_schema
✅ PASS - typos
✅ PASS - category_and_tags
✅ PASS - no_extraneous_files
✅ PASS - verifier_execution_isolation
✅ PASS - ctrf_reporting
➖ PASS - do_not_modify_enforced
✅ PASS - binary_reward

## Static compliance findings

- **TOML-06** (HIGH) — difficulty = "hard" is a retired Terminus 2nd Edition tier  
  _Valid tiers: frontier, advanced, core, base. The measured value itself is re-measured after acceptance and is not a revision trigger — only the retired name is._
- **TOML-07** (MEDIUM) — category "debugging" is not in the taxonomy
- **TOML-14** (MEDIUM) — task.toml sets key(s) removed from the Terminus 3 schema: allow_internet, codebase_size, number_of_milestones, junior_time_estimate_min, expert_time_estimate_min  
  _allow_internet was superseded by [environment].network_mode; the *_min time fields by expert_time_estimate_hours. Their presence means a Terminus 2 skeleton was reused — delete them and re-check the whole manifest against the current schema._

---

_Static review only. Difficulty tier, agent trial pass rates and the oracle/NOP runs are measured by the platform and are not covered here._
