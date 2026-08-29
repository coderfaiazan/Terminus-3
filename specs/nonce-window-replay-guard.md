### Decision
GO — Attempt 1. Go AEAD authority-split repair with epoch window skew across rotator, decrypt bounds, and audit stamp matcher.

### Metadata
- version: 2
- Task name: nonce-window-replay-guard
- Title: Crypto Authority Align
- Category: security
- Task shape: repair_existing_system
- Languages: ["go"]
- Difficulty: hard
- Codebase size: small
- Subcategories: []
- Tags: ["go", "security", "aead", "nonce-window", "key-rotation", "replay-guard"]
- Milestones: 0

## Authoring Brief
Repair the bundled offline crypto cluster under `/app/environment` so stale replays are rejected consistently after key rotation. Symptoms: nonce counter resets on rotate but the sliding window table keeps the old epoch boundary; replayed ciphertext decrypts on one shard while audit rejects it on another. Public contract runs `/app/environment/tools/run_check --scenario case-q1` and writes `/app/output/auth_report.json`.

### Public contract
Fix Go sources under `/app/environment` so the normal verify pipeline regenerates `/app/output/auth_report.json`.

Run:

```bash
/app/environment/tools/run_check --scenario case-q1
```

Report shape:

```json
{
  "scenario": "case-q1",
  "epoch": "<uint64 as string>",
  "grace_width": <integer>,
  "shards": [
    {
      "shard_id": "<string>",
      "decrypt_verdict": "accept|reject",
      "audit_verdict": "accept|reject",
      "stamp_digest": "<64-char lowercase hex>"
    }
  ],
  "pair_digest": "<64-char lowercase hex>"
}
```

Rules tested inline:
- `grace_width` is the inclusive late-arrival band width in nonce units (value: 8 for case-q1).
- For every shard, `decrypt_verdict` and `audit_verdict` must match.
- Stale replay rows from bundled fixtures must yield `reject` for both verdicts on every shard.
- Fresh post-rotate rows must yield `accept` for both verdicts on every shard.
- `stamp_digest` per shard is lowercase hex SHA-256 of `shard_id + ":" + decrypt_verdict + ":" + audit_verdict`.
- `pair_digest` is lowercase hex SHA-256 of sorted shard rows joined by `;` using each row's `stamp_digest`.

Do not hand-write the JSON.

### platform_files

- path: task.toml
  role: metadata; `[environment] allow_internet = false`
- path: instruction.md
  role: symptoms-only public prompt with inline schema and digest rules
- path: output_contract.toml
  role: local structured output declaration
- path: tests/test.sh
  role: offline verifier entrypoint; preinstalled pytest only
- path: tests/test_outputs.py
  role: eight neutral pytest cases
- path: solution/solve.sh
  role: oracle patching three Go fix roots
- path: environment/Dockerfile
  role: pinned golang base, tmux, asciinema, pytest baked in image
- path: construction_manifest.json
  role: local authoring artifact

### task_files

- path: environment/stage_k/coord/phase_merge.go
  role: rotator epoch merge on fix path
- path: environment/stage_k/coord/continue_lane.go
  role: grace handling after partial phase bump
- path: environment/stage_k/coord/legacy_merge.go
  role: decoy deprecated merge helper
- path: environment/stage_d/link/check_bounds.go
  role: decrypt bound check on fix path
- path: environment/stage_d/link/probe_bounds.go
  role: decoy bound probe helper
- path: environment/stage_a/filter/stamp_match.go
  role: audit stamp matcher on fix path
- path: environment/stage_a/filter/archive_scan.go
  role: decoy archive scanner
- path: environment/stage_k/tables/bound_rows.tsv
  role: bound table fixtures
- path: environment/stage_k/tables/phase_map.tsv
  role: phase mapping fixtures
- path: environment/stage_k/tables/grace_rows.tsv
  role: grace band policy rows
- path: environment/stage_a/index/node_pairs.tsv
  role: cross-node pair fixtures
- path: environment/stage_u/templates/base.unit
  role: sample unit template for build graph realism
- path: environment/stage_d/harness/run_sequence.go
  role: deterministic replay driver
- path: environment/stage_d/scenarios/case_q1.env
  role: bundled scenario constants
- path: environment/tools/run_check
  role: public CLI wrapper
- path: environment/tools/hash_rows.go
  role: digest helper for report
- path: environment/schemas/auth_report.schema.json
  role: public JSON schema reference
- path: environment/docs/operator_readme.md
  role: stale policy wording decoy
- path: environment/lib/common.go
  role: shared helpers
- path: environment/fixtures/case_q1/lag_rows.tsv
  role: lag ciphertext replay fixtures
- path: environment/fixtures/case_q1/partial_state.json
  role: partial rotation state snapshot
- path: environment/stage_k/config/coord.env
  role: rotator runtime knobs
- path: environment/stage_d/config/link.env
  role: decrypt path knobs
- path: environment/stage_a/config/filter.env
  role: audit filter knobs
- path: environment/cmd/exec/main.go
  role: verify binary entrypoint built from env

### fix_frontier

- count: 3
- distribution: stage_k/coord, stage_d/link, stage_a/filter
- naming_policy: opaque symbols from construction manifest only
- forbidden_stems: rotation, nonce, counter, sliding, window, epoch, boundary, ciphertext, shard, audit, rotator, ledger, policy, resume, replays, decrypt, stale
- helpers_policy: decoy Go helpers may rhyme but stay off fix path
- symbol_thin_preferred: true

### contract_surface

- boolean_fields_max: 0
- direct_boolean_assertions_max: 0
- preferred_assertion_styles: verdict token equality, derived digests, grace width integer check
- forbidden_assertion_styles: boolean answer keys, scenario truth tables

### task_shape

- type: repair_existing_system
- instruction_framing: symptoms-only
- hardness_source: diagnosis
- collapse_risk: transcribing grace_width or one window table row only

### category_profile

- challenge_family: authority split window enforcement
- bug_family: authority split window enforcement
- profile_name: security_authority_split
- allowed_instruction_disclosures: symptoms, verify command, report schema, grace_width, digest formulas, accept/reject verdict tokens
- forbidden_instruction_leaks: broken package paths, guard branch conditions, patch ordering
- category_specific_hardness_bar: encode/decode/enforce authorities reconcile under rotation and resume
- category_specific_verifier_risks: toy checklist or single exploit-string test
- coverage_role: adds security authority-split coverage for AEAD replay after rotation

### difficulty_mechanism_plan

- mechanisms: stateful_multi_step_dependencies, buried_local_constraints, false_green_intermediate_states, cross_file_cross_format_invariants
- adversarial_layers_count: 4
- fairness_guardrails: grace band and schema disclosed inline; fixtures locally inspectable
- mechanism: stateful_multi_step_dependencies
  placement: window seed must precede epoch bump and decrypt bound check
  why_model_misses_it: models bump epoch without seeding high-water from prior epoch
  fairness_guardrail: bound_rows.tsv shows pre-rotate state locally
- mechanism: buried_local_constraints
  placement: grace band rows in grace_rows.tsv
  why_model_misses_it: agents patch rotator only and miss continue lane
  fairness_guardrail: grace_width=8 stated inline for case-q1
- mechanism: false_green_intermediate_states
  placement: fresh ciphertext decrypts on every shard after rotate
  why_model_misses_it: agents stop when new traffic passes without stale replay cases
  fairness_guardrail: lag_rows.tsv bundled for replay negatives
- mechanism: cross_file_cross_format_invariants
  placement: phase_map.tsv, Go bounds, and audit stamps must agree
  why_model_misses_it: patching one representation leaves sibling stale
  fairness_guardrail: public schema names all compared fields

### calibration_plan

- oracle_runs: 3
- no_op_runs: 3
- target_agent_runs: 5
- comparator_agent_runs: 5
- human_sanity: crypto engineer reconciles tables and Go modules without network
- shortcut_audit: hardcoded auth_report.json, test mutation, grace-only tweak
- ablation_plan: remove grace, bound check, or epoch seed layer and expect easier passes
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
- sidecar_or_protocol_notes: replay and rotation fixtures bundled locally; no runtime network

### satisfiability_risk

- rc2_planned_name_risk: low; opaque stage paths and test_inv_q names
- gx9_contract_risk: low; verdicts derived from disclosed schema
- cr1_symbol_frontier_risk: low; preassigned opaque Go symbols
- hidden_contract_risk: low; grace_width and digests inline in instruction plan

### actionability_plan

- verifier_command_visible: /app/environment/tools/run_check --scenario case-q1
- source_fix_intent_visible: fix Go sources under /app/environment so pipeline regenerates /app/output/auth_report.json
- generated_output_rule_visible: auth_report.json shard rows with matching verdict tokens
- exact_formula_home: instruction.md inline SHA-256 digest rules and grace_width=8
- schema_home: instruction.md and output_contract.toml structured_outputs.auth_report

### waiver_plan

- waivers_expected: false
- waiver_rationale: crypto vocabulary in symptoms only; fix symbols opaque

### reference_pattern

- justification_if_none: No promoted reference covers AEAD window skew across rotator decrypt and audit authorities.

### realism_source

- source_type: real_bug
- evidence_basis: Production pattern where key rotation reset counters but replay windows lagged across services
- upstream_or_synthetic_rationale: Minimized from internal crypto service postmortem without proprietary key ids
- minimization_preserves: epoch skew, shard disagreement, resume grace coupling
- synthetic_exception_review: not required for real-bug source

### Failure topology
After key rotation the offline decrypt cluster accepts stale replays. The nonce counter resets on rotate but the sliding window table keeps the old epoch boundary. Replayed ciphertext still decrypts clean on one shard while audit rejects it on another. Rotator, decrypt path, and audit ledger need one window policy across rotate and resume.

The defect spans three authorities: epoch merge seeds window rows, decrypt path enforces bounds, and audit ingest derives stamps. Each can look locally correct while cross-shard verdicts disagree on the same replay row.

### Environment shape
Userspace Go cluster simulation. `stage_k/` hosts rotator coord logic and policy tables. `stage_d/` hosts decrypt bound checks and replay driver. `stage_a/` hosts audit stamp matching and shard pair index. `tools/` exposes public CLI and digest helper. `fixtures/case_q1/` bundles stale replay rows and partial rotation state. `schemas/` and `docs/` carry public schema and stale operator README decoy.

### Required artifacts
Step 2b creates instruction.md, task.toml, output_contract.toml, Dockerfile with tmux/asciinema/pytest/golang, test.sh, test_outputs.py (8 tests), solve.sh, construction_manifest.json, and 24+ environment files. Milestone layout forbidden. allow_internet=false.

### Test plan
- test_inv_q01: stale replay rows reject on every shard for both verdicts
- test_inv_q02: fresh post-rotate rows accept on every shard for both verdicts
- test_inv_q03: decrypt and audit verdicts match per shard
- test_inv_q04: grace_width equals 8 for case-q1
- test_inv_q05: stamp_digest matches disclosed per-shard formula
- test_inv_q06: pair_digest matches disclosed sorted join formula
- test_inv_q07: auth_report.json matches public schema types
- test_inv_q08: second run without code change yields identical pair_digest

### Drafting guardrails
Instruction stays symptoms-only about causes. Do not name reconcile_b, apply_step_c, commit_phase_d, or fix paths. Tests use test_inv_q01..q08 only. Decoys compile and run diagnostics but are not oracle targets. Oracle must patch three Go files with 30+ LOC substantive logic. Disclose grace_width and digest formulas inline.

### Triviality Ledger
- Naive grace_width tweak in continue_lane passes q04 but fails q01 because phase seed in phase_merge still cold-starts bound rows.
- Decrypt-only bound patch passes q03 on fresh rows but fails q01 because audit stamp_match still accepts stale ids.
- Audit-only stamp fix passes q02 on one shard but fails q03 because decrypt path still accepts stale ciphertext.

### Per-gate Pitfall Inventory
- RC6: symptoms-only instruction; inline grace_width and digest rules without patch sites
- RC2: opaque stage_k/stage_d/stage_a paths; no forbidden env/bin paths
- RC7/GX3: oracle substantive Go edits across three roots
- CR1/CR7: manifest symbols only; grep instruction nouns against fix-path tokens
- CR2: flipping-point revert of one root must not flip majority of tests
- GX9: derive pass/fail from disclosed digests not per-row answer recital
- GX10: separate accept/reject polarity per scenario in distinct sentences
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
- environment/lib/common.go
- environment/tools/run_check
- environment/tools/hash_rows.go
- environment/schemas/auth_report.schema.json
- environment/docs/operator_readme.md
- environment/stage_k/config/coord.env
- environment/stage_k/coord/phase_merge.go
- environment/stage_k/coord/continue_lane.go
- environment/stage_k/coord/legacy_merge.go
- environment/stage_k/tables/bound_rows.tsv
- environment/stage_k/tables/phase_map.tsv
- environment/stage_k/tables/grace_rows.tsv
- environment/stage_d/config/link.env
- environment/stage_d/link/check_bounds.go
- environment/stage_d/link/probe_bounds.go
- environment/stage_d/harness/run_sequence.go
- environment/stage_d/scenarios/case_q1.env
- environment/stage_a/config/filter.env
- environment/stage_a/filter/stamp_match.go
- environment/stage_a/filter/archive_scan.go
- environment/stage_a/index/node_pairs.tsv
- environment/stage_u/templates/base.unit
- environment/cmd/exec/main.go
- environment/fixtures/case_q1/lag_rows.tsv
- environment/fixtures/case_q1/partial_state.json

### Construction manifest (BLOCKING — Step 2b must follow this verbatim)

#### symbol_table

```
- path: environment/stage_k/coord/phase_merge.go
  symbol: reconcile_b
  kind: function
  signature: func reconcile_b(phase uint64, hi uint64) error
  purpose: Seeds bound rows after phase transition.

- path: environment/stage_d/link/check_bounds.go
  symbol: apply_step_c
  kind: function
  signature: func apply_step_c(seq uint64, phase uint64) bool
  purpose: Applies sliding bound check on decrypt path.

- path: environment/stage_a/filter/stamp_match.go
  symbol: commit_phase_d
  kind: function
  signature: func commit_phase_d(stamp string, phase uint64) bool
  purpose: Derives audit acceptance from bound tuple.
```

#### flipping_point_contract

```
locations:
  - id: A
    path: environment/stage_k/coord/phase_merge.go
    controls_tests: [test_inv_q01, test_inv_q04, test_inv_q06]
  - id: B
    path: environment/stage_d/link/check_bounds.go
    controls_tests: [test_inv_q03, test_inv_q05]
  - id: C
    path: environment/stage_a/filter/stamp_match.go
    controls_tests: [test_inv_q02, test_inv_q07, test_inv_q08]
no_single_location_flips_majority: true
concentration_cap: 0.5
```

#### decoy_manifest

```
- path: environment/stage_k/coord/legacy_merge.go
  kind: helper
  rhymes_with: reconcile_b
  non_fix_purpose: Deprecated phase bump without bound carryover.

- path: environment/stage_d/link/probe_bounds.go
  kind: helper
  rhymes_with: apply_step_c
  non_fix_purpose: Read-only bound inspector for diagnostics.

- path: environment/stage_a/filter/archive_scan.go
  kind: helper
  rhymes_with: commit_phase_d
  non_fix_purpose: Scans archived stamps without acceptance logic.
```

#### code_forbidden_tokens

```
code_forbidden_tokens: [rotation, nonce, counter, sliding, window, epoch, boundary, ciphertext, shard, audit, rotator, ledger, policy, resume, replays, decrypt, stale]
```
