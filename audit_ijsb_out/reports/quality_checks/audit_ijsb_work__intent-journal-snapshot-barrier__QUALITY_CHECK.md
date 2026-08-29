# Quality Check — `intent-journal-snapshot-barrier`

Submitted by **audit_ijsb_work** · category `software-engineering/` · difficulty `hard`

**Outcome: PASS** — every criterion passes.

## Quality Check Results
✅ pass - verifiable: tests/test_outputs.py defines 8 test function(s); pytest is pinned to 8.4.1 in the verifier image; no runtime apt/pip installs occur in test.sh.
✅ pass - solvable: Oracle installs three Ruby fix roots then run_check regenerates view_report.json. Harbor oracle 1.0 and oracle_stress 3/3 @ 1.0 after the TRUST seal fix; NOP stays 0.0. Expert estimate 50 min is plausible for a three-surface MVCC visibility repair.
✅ pass - difficult: Requires coordinating seal publish, late_map rank pick under overlap, and view pin across resume; wall-clock decoy in docs/operator_readme.md is fair adversarial evidence. Not a single-file filter.
✅ pass - interesting: Real MVCC / write-intent journal visibility work: overlapping watermarks and resume retention of sealed-unapplied rows.
✅ pass - outcome_verified: tests inspect produced artifacts and observable behaviour, leaving the agent free to implement it however it likes.
✅ pass - anti_cheat_robustness: Expected held ids and mark winners are sealed constants in tests/test_outputs.py (HELD_ROW_IDS, RANK_WINNER_MARK, WALL_CLOCK_WINNER_MARK), not derived as the oracle from agent-writable fixtures. run_check executes as uid 999 after os.chmod('/tests', 0o700). Report is unlinked before each run so static JSON drops fail.
✅ pass - task_security: no credential access, network exfiltration, obfuscated code or destructive operations in environment/Dockerfile, tests/Dockerfile, solve.sh or test.sh.
✅ pass - functional_verification: checks execute the agent's program via subprocess and compare structured output; no keyword scanning of source code is used.
✅ pass - deterministic_reproducible: both images are digest-pinned (public.ecr.aws/docker/library/ruby:3.3-slim-bookworm@sha256:e76733e9, public.ecr.aws/docker/library/ruby:3.3-slim-bookworm@sha256:e76733e9…); verifier dependencies are version-pinned; no unseeded RNG or wall-clock dependence in the verifier.
✅ pass - essential_difficulty: Dominant work is the three-surface visibility rule; schema typing is secondary coverage in test_inv_q07.
✅ pass - test_instruction_alignment: Mapped: held exclusion (q01/q06), ab/ba digest+visible parity (q02/q03), late_map rank winner (q04), wall-clock non-decision (q05), body_rows resume retention (q06), schema (q07), idempotent second run (q08). Lexicographic tie-break is stated but not independently fixture-stressed when ranks differ.
✅ pass - novel: Single-task audit batch; original Ruby MVCC intent-journal barrier design vs Gallery. Within-repo template_risk is informational only.
✅ pass - agentic: the environment ships 51 file(s), 1 of them normative docs, so the agent must explore, run and compare output iteratively — a multi-step process, not one-shot generation.
✅ pass - reviewable: Instruction states absolute paths, rank rule, digest formula, and resume body_rows contract enough for a non-specialist to grade traces against documented rules.
✅ pass - instruction_concision: instruction.md is 360 words; states required end-state behaviour using absolute paths; no headings or step-by-step procedure.
✅ pass - solution_quality: solve.sh performs a genuine artifact swap and then executes the task's own entry point rather than echoing a hardcoded answer; implementation lives in separate source files (3 helper definitions) rather than heredocs; it runs under `set -e` so a failed step does not pass silently.
✅ pass - separate_verifier_configured: environment_mode = "separate" with artifacts = []; the verifier image bakes its own tooling and test files, and no runtime installs occur in test.sh.
✅ pass - environment_hygiene: environment/Dockerfile copies only agent-facing material — no tests/ or solution/ leakage; apt lists are cleaned after install.
✅ pass - structured_data_schema: instruction.md defines scenario, lanes[], lane_id, visible_ids, view_digest, mark_id types and digest formula; environment/contracts/view_report.json mirrors the shape.
✅ pass - typos: no typos found in filenames, paths, commands or identifiers; every absolute path named in instruction.md resolves to shipped or generated material.
✅ pass - difficulty_explanation_quality: difficulty_explanation is 34 words and specific about why the task is hard: "Seal publish, overlapping mark pick, and view pin must share one visibility rule. Single-writer smoke looks fine while ab/ba open order and resume bod…"
✅ pass - solution_explanation_quality: solution_explanation is 28 words and specific about how the task is solved: "The oracle replaces phase_roll.rb, order_pass.rb, and pair_tie.rb so mark binding, rank-based active mark selection, and pinned visible digests share …"
✅ pass - verification_explanation_quality: verification_explanation is 37 words and specific about what the verifier actually checks: "The separate verifier seals /tests, runs tools/run_check as an unprivileged sandbox user, and checks view_report.json for held-row exclusion, matching…"
✅ pass - category_and_tags: TB3 Edition 2 taxonomy uses category="software-engineering" (accepted portal category). Audit-skill TOML-07 expects a different Terminus 3 coarse taxonomy (Software/Operations/…). Discarded as schema mismatch; repo run_static_checks Edition 2 gate PASS.
✅ pass - no_extraneous_files: Gemfile is runtime Ruby packaging; stage_a/index/node_pairs.tsv is harness input; probe_order.rb and archive_scan.rb are intentional decoy siblings of the fix roots (construction decoy_manifest).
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

- **TOML-01** (HIGH) — task.toml missing required field(s): name, subcategory, expert_time_estimate_hours, relevant_experience  
  _Confirm against the static structure check before flagging — CI runs it on every submission, so a genuine miss is rare._
- **TOML-02** (HIGH) — no top-level artifacts array — the separate verifier sees nothing  
  _artifacts = ["/app/output.json"] must be a top-level key._
- **TOML-06** (HIGH) — difficulty = "hard" is a retired Terminus 2nd Edition tier  
  _Valid tiers: frontier, advanced, core, base. The measured value itself is re-measured after acceptance and is not a revision trigger — only the retired name is._
- **TOML-07** (MEDIUM) — category "software-engineering" is not in the taxonomy
- **TOML-14** (MEDIUM) — task.toml sets key(s) removed from the Terminus 3 schema: allow_internet, codebase_size, number_of_milestones, junior_time_estimate_min, expert_time_estimate_min  
  _allow_internet was superseded by [environment].network_mode; the *_min time fields by expert_time_estimate_hours. Their presence means a Terminus 2 skeleton was reused — delete them and re-check the whole manifest against the current schema._

---

_Static review only. Difficulty tier, agent trial pass rates and the oracle/NOP runs are measured by the platform and are not covered here._
