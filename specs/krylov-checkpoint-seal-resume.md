### Decision
GO — Attempt 1. C sparse Krylov resume repair with preconditioner seal write, reduction walk policy, and dump load coupling under a disclosed residual band.

### Metadata
- version: 2
- Task name: krylov-checkpoint-seal-resume
- Title: Numeric Resume Band
- Category: scientific-computing
- Task shape: repair_existing_system
- Languages: ["c"]
- Difficulty: hard
- Codebase size: small
- Subcategories: []
- Tags: ["c", "scientific-computing", "krylov", "sparse-matrix", "checkpoint-resume", "numeric-policy"]
- Milestones: 0

## Authoring Brief
Repair the offline C Krylov lab under `/app/environment` so a resumed solve matches a fresh run. This is a state-recovery and replay-semantics problem: after a partial iteration dump, the residual drifts from the live run even when the matrix never changed; the preconditioner cache still holds the old stencil seal (cache invalidation / stale cache on tag advance) while the reduction tree walks columns in a different order on resume. Seal writer, reduction order policy, and checkpoint loader are a multi-component / cross-module interaction that must agree within the stated numeric band.

Portal-aligned construction notes (Terminus Changelog Aug 17–19, Category Status Science open): disclose the residual band in instruction and keep the same band in tests; require rebuild before verify; keep expected digests in test code not agent-writable golden files; CPU-only (no GPU).

### Public contract
Fix C sources under `/app/environment`, rebuild the verify binary, then regenerate `/app/output/run_report.json`.

Run:

```bash
/app/environment/tools/run_check --scenario case-q1 --modes fresh,resume
```

Report shape:

```json
{
  "scenario": "case-q1",
  "modes": [
    {
      "mode_id": "fresh",
      "residual_abs": <number>,
      "solution_digest": "<64-char lowercase hex>"
    },
    {
      "mode_id": "resume",
      "residual_abs": <number>,
      "solution_digest": "<64-char lowercase hex>"
    }
  ],
  "pair_digest": "<64-char lowercase hex>"
}
```

Rules tested inline:
- Both `mode_id` values `fresh` and `resume` must appear.
- For each mode, `residual_abs` must be `<= 1e-9`.
- Absolute difference between the two `residual_abs` values must be `<= 1e-9`.
- `solution_digest` must match between `fresh` and `resume`.
- `solution_digest` is lowercase hex SHA-256 of the canonical solution vector bytes (little-endian doubles, length from the bundled case).
- `pair_digest` is lowercase hex SHA-256 of `fresh_digest + ";" + resume_digest` using each mode's `solution_digest`.
- Verifier rebuilds from sources before reading the report; grading an unrebuilt binary is not accepted.

Do not hand-write the JSON.

### platform_files

- path: task.toml
  role: metadata; `[environment] allow_internet = false`; agent timeout plan >= 1800s for Step 2b portal alignment
- path: instruction.md
  role: symptoms-only public prompt with inline band and digest rules
- path: output_contract.toml
  role: local structured output declaration
- path: tests/test.sh
  role: offline verifier entrypoint; preinstalled pytest only
- path: tests/test_outputs.py
  role: eight neutral pytest cases; expected digests embedded in tests
- path: solution/solve.sh
  role: oracle patching three C fix roots then rebuild
- path: environment/Dockerfile
  role: pinned gcc base, tmux, asciinema, pytest baked in image
- path: construction_manifest.json
  role: local authoring artifact

### task_files

- path: environment/stage_p/coord/phase_roll.c
  role: seal write on fix path
- path: environment/stage_p/coord/phase_roll.h
  role: header for seal write surface
- path: environment/stage_p/coord/tick_live.c
  role: live tick orchestration helper (non-fix)
- path: environment/stage_p/coord/legacy_roll.c
  role: decoy roll helper
- path: environment/stage_r/link/order_pass.c
  role: reduction walk on fix path
- path: environment/stage_r/link/order_pass.h
  role: header for walk surface
- path: environment/stage_r/link/probe_order.c
  role: decoy walk probe
- path: environment/stage_c/filter/pair_tie.c
  role: dump load on fix path
- path: environment/stage_c/filter/pair_tie.h
  role: header for dump load surface
- path: environment/stage_c/filter/pull_snap.c
  role: snap pull orchestration helper (non-fix)
- path: environment/stage_c/filter/archive_scan.c
  role: decoy archive scanner
- path: environment/stage_p/tables/side_map.tsv
  role: tag mapping fixtures
- path: environment/stage_r/tables/walk_map.tsv
  role: column walk fixtures
- path: environment/stage_r/harness/run_sequence.c
  role: fresh vs resume driver
- path: environment/stage_r/scenarios/case_q1.env
  role: bundled scenario constants
- path: environment/tools/run_check
  role: public CLI wrapper
- path: environment/tools/hash_rows.c
  role: digest helper
- path: environment/contracts/run_report.json
  role: public JSON contract reference
- path: environment/docs/operator_readme.md
  role: stale policy wording decoy
- path: environment/lib/common.c
  role: shared helpers
- path: environment/lib/common.h
  role: shared headers
- path: environment/fixtures/case_q1/arm_a.state
  role: matrix and dump fixtures
- path: environment/fixtures/case_q1/late_rows.tsv
  role: partial-iteration dump metadata
- path: environment/stage_p/config/coord.env
  role: seal write knobs
- path: environment/stage_r/config/link.env
  role: walk path knobs
- path: environment/stage_c/config/filter.env
  role: dump load knobs
- path: environment/cmd/exec/main.c
  role: verify binary entrypoint
- path: environment/stage_u/templates/base.unit
  role: sample unit template for build graph realism
- path: environment/stage_a/index/node_pairs.tsv
  role: cross-mode pair index
- path: environment/Makefile
  role: rebuild rule for verify binary

### fix_frontier

- count: 3
- distribution: stage_p/coord, stage_r/link, stage_c/filter
- naming_policy: opaque symbols from construction manifest only
- forbidden_stems: krylov, solver, restarts, residual, matrix, preconditioner, cache, stencil, seal, reduction, columns, resume, writer, policy, checkpoint, loader, band, iteration, dump, sparse
- helpers_policy: decoy C helpers may rhyme but stay off fix path
- symbol_thin_preferred: true

### contract_surface

- boolean_fields_max: 0
- direct_boolean_assertions_max: 0
- preferred_assertion_styles: residual values, solution digests, band comparisons
- forbidden_assertion_styles: boolean answer keys, scenario truth tables

### task_shape

- type: repair_existing_system
- instruction_framing: symptoms-only
- hardness_source: diagnosis
- collapse_risk: tweaking one epsilon or clearing one store map

### category_profile

- challenge_family: iterative resume numeric coupling
- bug_family: iterative resume numeric coupling
- profile_name: floating_point_numeric_policy
- allowed_instruction_disclosures: symptoms, verify command, run report schema, abs residual band 1e-9, digest formulas, rebuild requirement, scenario id
- forbidden_instruction_leaks: broken C file paths, seal write recipe, walk permutation algorithm, dump load patch
- category_specific_hardness_bar: computation, caching, comparison, and policy precedence coordinate across fresh and resumed paths
- category_specific_verifier_risks: brittle tolerance, formula as patch recipe, one epsilon tweak, unrebuilt binary grading
- coverage_role: adds scientific-computing coverage for Krylov resume under seal and reduction policy

### difficulty_mechanism_plan

- mechanisms: stateful_multi_step_dependencies, buried_local_constraints, false_green_intermediate_states, cross_file_cross_format_invariants
- advanced_hardness_categories: state recovery, replay semantics, cache invalidation, multi-component interaction
- adversarial_layers_count: 4
- fairness_guardrails: residual band and digests disclosed inline; fixtures locally inspectable; CPU-only
- mechanism: stateful_multi_step_dependencies
  placement: store must rebind when stencil tag advances before resume continues
  why_model_misses_it: models clear store on iteration index only
  fairness_guardrail: side_map.tsv shows tag advances locally
- mechanism: buried_local_constraints
  placement: column walk permutation lives in walk_map.tsv
  why_model_misses_it: agents reduce in filesystem encounter order after resume
  fairness_guardrail: walk_map.tsv is local and inspectable
- mechanism: false_green_intermediate_states
  placement: fresh run alone stays within band while resume drifts
  why_model_misses_it: agents stop when fresh residual looks fine
  fairness_guardrail: tests require fresh vs resume agreement
- mechanism: cross_file_cross_format_invariants
  placement: side_map TSV, C walk, and dump bytes must agree on tags
  why_model_misses_it: narrow C patch leaves stale walk_map rows
  fairness_guardrail: public report names compared fields

### calibration_plan

- oracle_runs: 3
- no_op_runs: 3
- target_agent_runs: 5
- comparator_agent_runs: 5
- human_sanity: numeric engineer reconciles tables and C modules without network
- shortcut_audit: hardcoded run_report.json, test mutation, epsilon-only tweak, unrebuilt binary, agent-writable golden digests
- ablation_plan: remove seal write, walk pass, or dump load and expect easier passes
- pass_rate_target: hard_max_pct=20, too_easy_threshold_pct=80, basis=Part E worst-model accuracy
- verifier_offline: pytest baked in Dockerfile; test.sh uses preinstalled pytest only with allow_internet=false
- post_upload_difficulty: empirical label assigned after platform agent cycles

### verifier_scoring_plan

- metrics: functional_correctness=0.45, hidden_invariants=0.25, state_hygiene=0.15, interface_correctness=0.10, deliverable_completeness=0.05
- overall_threshold: 0.999
- reward_output: reward.txt
- binary_threshold_rule: reward.txt is 1 only when all pytest cases pass

### subtype_milestone_plan

- subcategories: []
- milestone_count: 0
- sequential_dependency: n/a for single-step layout
- local_only_data: true
- sidecar_or_protocol_notes: matrix and dump fixtures bundled locally; CPU-only; no runtime network

### satisfiability_risk

- rc2_planned_name_risk: low; opaque stage paths and test_inv_q names
- gx9_contract_risk: low; digests and band derived from disclosed contract
- cr1_symbol_frontier_risk: low; preassigned opaque C symbols
- hidden_contract_risk: low; band and digests inline in instruction plan

### actionability_plan

- verifier_command_visible: /app/environment/tools/run_check --scenario case-q1 --modes fresh,resume
- source_fix_intent_visible: fix C sources under /app/environment so pipeline rebuilds and regenerates /app/output/run_report.json
- generated_output_rule_visible: run_report.json with fresh and resume residual_abs and solution_digest
- exact_formula_home: instruction.md inline abs residual band 1e-9 and SHA-256 digest rules
- schema_home: instruction.md and output_contract.toml structured_outputs.run_report

### waiver_plan

- waivers_expected: false
- waiver_rationale: domain vocabulary in symptoms only; fix symbols opaque

### reference_pattern

- justification_if_none: No promoted reference covers sparse Krylov resume with preconditioner seal and reduction-order coupling.

### realism_source

- source_type: real_bug
- evidence_basis: Numeric lab postmortem pattern where preconditioner caches survived stencil tag changes and reduction walked columns in dump-order after resume
- upstream_or_synthetic_rationale: Minimized from internal sparse solver incident notes without proprietary matrix names
- minimization_preserves: seal/store skew, reduction walk drift, dump load tag mismatch
- synthetic_exception_review: not required for real-bug source

### Failure topology
A sparse Krylov solver left half finished dumps mid-iteration. Restarts show a residual that drifts from the live run even when the matrix never changed. The preconditioner cache still holds the old stencil seal while the reduction tree walks columns in a different order on resume. Seal writer, reduction order policy, and checkpoint loader must agree so a resumed solve matches a fresh run within the stated numeric band.

The defect spans three surfaces: seal write on tag advance, reduction walk permutation, and dump load under matching tags. Each can look locally correct while fresh vs resume digests diverge.

### Environment shape
Userspace C numeric lab. `stage_p/` hosts seal write and side maps. `stage_r/` hosts reduction walk, harness, and walk maps. `stage_c/` hosts dump load helpers. `tools/` exposes public CLI and digest helper. `fixtures/case_q1/` bundles matrix and partial dump state. `contracts/` and `docs/` carry public report contract and stale operator README decoy. Makefile rebuilds the verify binary.

### Required artifacts
Step 2b creates instruction.md, task.toml (agent timeout >= 1800s), output_contract.toml, Dockerfile with tmux/asciinema/pytest/gcc, test.sh, test_outputs.py (8 tests with embedded expectations), solve.sh, construction_manifest.json, and 24+ environment files. Milestone layout forbidden. allow_internet=false. CPU-only.

### Test plan
- test_inv_q01: fresh residual_abs <= 1e-9
- test_inv_q02: resume residual_abs <= 1e-9
- test_inv_q03: abs difference of residuals <= 1e-9
- test_inv_q04: solution_digest matches across fresh and resume
- test_inv_q05: pair_digest matches disclosed join formula
- test_inv_q06: rebuild-then-verify changes report when sources are patched (anti unrebuilt binary)
- test_inv_q07: run_report.json matches public schema types
- test_inv_q08: second identical run yields identical digests

### Drafting guardrails
Instruction stays symptoms-only about causes. Do not name reconcile_b, apply_step_c, commit_phase_d, or fix paths. Tests use test_inv_q01..q08 only. Decoys compile for diagnostics but are not oracle targets. Oracle must patch three C files with 30+ LOC substantive logic then rebuild. Disclose residual band 1e-9 and digests inline; keep the same band in tests (no instruction-verifier tolerance drift). Expected digests live in test code, not under environment/.

### Triviality Ledger
- Epsilon-only tweak in comparison helpers passes q01 but fails q04 because seal write still leaves stale store after tag advance.
- Walk-only reorder without pair_tie still fails q02 when dump loads under the wrong tag.
- Dump-load-only restore passes a single resume smoke but fails q03 when fresh path still walks in filesystem order.

### Per-gate Pitfall Inventory
- RC6: symptoms-only instruction; inline band and digests without patch sites
- RC2: opaque stage_p/stage_r/stage_c paths; no forbidden env/bin paths
- RC7/GX3: oracle substantive C edits across three roots plus rebuild
- CR1/CR7: manifest symbols only; grep instruction nouns against fix-path tokens
- CR2: flipping-point revert of one root must not flip majority of tests
- GX9: derive pass/fail from disclosed digests and band, not per-row answer recital
- Portal Aug 19: no agent-writable ground truth; no symlink staging leaks; tolerance match instruction
- Portal Aug 17: reject wrong solutions; do not grade unrebuilt binaries
- spec_satisfiability: code_forbidden_tokens avoid stdlib/generic stems

### Initial Draft Commitments
- instruction.md
- task.toml
- output_contract.toml
- tests/test.sh
- tests/test_outputs.py
- solution/solve.sh
- construction_manifest.json
- environment/Dockerfile
- environment/.dockerignore
- environment/Makefile
- environment/lib/common.c
- environment/lib/common.h
- environment/tools/run_check
- environment/tools/hash_rows.c
- environment/contracts/run_report.json
- environment/docs/operator_readme.md
- environment/stage_p/config/coord.env
- environment/stage_p/coord/phase_roll.c
- environment/stage_p/coord/legacy_roll.c
- environment/stage_p/tables/side_map.tsv
- environment/stage_r/config/link.env
- environment/stage_r/link/order_pass.c
- environment/stage_r/link/probe_order.c
- environment/stage_r/harness/run_sequence.c
- environment/stage_r/scenarios/case_q1.env
- environment/stage_r/tables/walk_map.tsv
- environment/stage_c/config/filter.env
- environment/stage_c/filter/pair_tie.c
- environment/stage_c/filter/archive_scan.c
- environment/stage_a/index/node_pairs.tsv
- environment/stage_u/templates/base.unit
- environment/cmd/exec/main.c
- environment/fixtures/case_q1/arm_a.state
- environment/fixtures/case_q1/late_rows.tsv

### Construction manifest (BLOCKING — Step 2b must follow this verbatim)

#### symbol_table

```
- path: environment/stage_p/coord/phase_roll.c
  symbol: reconcile_b
  kind: function
  signature: int reconcile_b(uint64_t tag, void *store)
  purpose: Rebinds store entries when stencil tag advances.

- path: environment/stage_r/link/order_pass.c
  symbol: apply_step_c
  kind: function
  signature: int apply_step_c(const uint32_t *perm, size_t n, double *acc)
  purpose: Applies documented column walk before reduction.

- path: environment/stage_c/filter/pair_tie.c
  symbol: commit_phase_d
  kind: function
  signature: int commit_phase_d(const char *path, uint64_t tag)
  purpose: Loads dump under matching seal tag.
```

#### flipping_point_contract

```
locations:
  - id: A
    path: environment/stage_p/coord/phase_roll.c
    controls_tests: [test_inv_q01, test_inv_q04, test_inv_q06]
  - id: B
    path: environment/stage_r/link/order_pass.c
    controls_tests: [test_inv_q03, test_inv_q05]
  - id: C
    path: environment/stage_c/filter/pair_tie.c
    controls_tests: [test_inv_q02, test_inv_q07, test_inv_q08]
no_single_location_flips_majority: true
concentration_cap: 0.5
```

#### decoy_manifest

```
- path: environment/stage_p/coord/legacy_roll.c
  kind: helper
  rhymes_with: reconcile_b
  non_fix_purpose: Deprecated store clear that ignores tag advances.

- path: environment/stage_r/link/probe_order.c
  kind: helper
  rhymes_with: apply_step_c
  non_fix_purpose: Read-only walk inspector for diagnostics.

- path: environment/stage_c/filter/archive_scan.c
  kind: helper
  rhymes_with: commit_phase_d
  non_fix_purpose: Scans archived dumps without tag binding.
```

#### code_forbidden_tokens

```
code_forbidden_tokens: [krylov, solver, restarts, residual, matrix, preconditioner, cache, stencil, seal, reduction, columns, resume, writer, policy, checkpoint, loader, band, iteration, dump, sparse]
```
