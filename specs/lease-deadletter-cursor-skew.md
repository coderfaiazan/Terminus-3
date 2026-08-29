### Decision
GO — Attempt 1. JavaScript job-runner repair with lease-epoch write, claim-cursor advance, and dead-letter append coupled under crash replay.

### Metadata
- version: 2
- Task name: lease-deadletter-cursor-skew
- Title: Runner Lineage Align
- Category: debugging
- Task shape: repair_existing_system
- Languages: ["javascript"]
- Difficulty: hard
- Codebase size: small
- Subcategories: []
- Tags: ["javascript", "debugging", "leases", "dead-letter", "crash-replay", "claim-cursor"]
- Milestones: 0

## Authoring Brief
Repair the bundled JavaScript job runner under `/app/environment` so lease renew, claim cursor advance, and dead-letter append agree after crash replay. Symptoms: the runner marks work done then bounces it back from the dead-letter path; leases renew clean on one worker while another still holds an older cursor into the same claim stream; after crash replay the dead-letter journal and the lease table disagree on which claim is still live.

### Public contract
Fix JavaScript sources under `/app/environment` so the normal verify pipeline regenerates `/app/output/work_report.json`.

Run:

```bash
/app/environment/tools/run_check --scenario case-q1 --replay 2
```

Report shape:

```json
{
  "scenario": "case-q1",
  "cycles": [
    {
      "cycle_index": 1,
      "live_ids": ["<string>", "..."],
      "lineage_digest": "<64-char lowercase hex>"
    }
  ],
  "grace_width": <integer>
}
```

Rules tested inline:
- Exactly two cycles must appear (`cycle_index` 1 and 2).
- `grace_width` is 3 for case-q1 (inclusive late-renew band in cursor units).
- `live_ids` for cycle 2 must equal `live_ids` for cycle 1 (same sorted set).
- No id that is live may appear in the dead-letter requeue rows after either cycle.
- `lineage_digest` must match across cycles.
- `lineage_digest` is lowercase hex SHA-256 of sorted `id:epoch:pos` triples joined by `;` for all live rows.
- Clearing the requeue file alone is not sufficient; digests must agree after two replay cycles.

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
  role: eight neutral pytest cases; expectations embedded in tests
- path: solution/solve.sh
  role: oracle patching three JS fix roots
- path: environment/Dockerfile
  role: pinned node base, tmux, asciinema, pytest baked in image
- path: construction_manifest.json
  role: local authoring artifact

### task_files

- path: environment/stage_l/coord/phase_roll.js
  role: renew epoch write on fix path
- path: environment/stage_l/coord/legacy_roll.js
  role: decoy renew helper
- path: environment/stage_k/link/order_pass.js
  role: position advance on fix path
- path: environment/stage_k/link/probe_order.js
  role: decoy position probe
- path: environment/stage_d/filter/pair_tie.js
  role: requeue append on fix path
- path: environment/stage_d/filter/archive_scan.js
  role: decoy archive scanner
- path: environment/stage_l/tables/side_map.tsv
  role: epoch mapping fixtures
- path: environment/stage_d/tables/late_map.tsv
  role: late renew band fixtures
- path: environment/stage_k/harness/run_sequence.js
  role: crash replay driver
- path: environment/stage_k/scenarios/case_q1.env
  role: bundled scenario constants
- path: environment/tools/run_check
  role: public CLI wrapper
- path: environment/tools/hash_rows.js
  role: digest helper
- path: environment/contracts/work_report.json
  role: public JSON contract reference
- path: environment/docs/operator_readme.md
  role: stale policy wording decoy
- path: environment/lib/common.js
  role: shared helpers
- path: environment/fixtures/case_q1/arm_a.state
  role: multi-worker crash fixtures
- path: environment/fixtures/case_q1/late_rows.tsv
  role: contested claim rows
- path: environment/stage_l/config/coord.env
  role: renew path knobs
- path: environment/stage_k/config/link.env
  role: cursor path knobs
- path: environment/stage_d/config/filter.env
  role: requeue path knobs
- path: environment/cmd/exec/main.js
  role: verify entrypoint
- path: environment/stage_u/templates/base.unit
  role: sample unit template for build graph realism
- path: environment/stage_a/index/node_pairs.tsv
  role: cross-worker pair index
- path: environment/package.json
  role: node package manifest

### fix_frontier

- count: 3
- distribution: stage_l/coord, stage_k/link, stage_d/filter
- naming_policy: opaque symbols from construction manifest only
- forbidden_stems: lease, renew, worker, cursor, claim, stream, crash, replay, dead, letter, journal, table, resume, append, bouncing, done, expiry, grace
- helpers_policy: decoy JS helpers may rhyme but stay off fix path
- symbol_thin_preferred: true

### contract_surface

- boolean_fields_max: 0
- direct_boolean_assertions_max: 0
- preferred_assertion_styles: lineage digests, live_ids set equality, schema field checks
- forbidden_assertion_styles: boolean answer keys, scenario truth tables

### task_shape

- type: repair_existing_system
- instruction_framing: symptoms-only
- hardness_source: diagnosis
- collapse_risk: clearing one requeue file or advancing one cursor integer

### category_profile

- challenge_family: lease journal cursor skew
- bug_family: lease journal cursor skew
- profile_name: state_recovery_crash_consistency
- allowed_instruction_disclosures: symptoms, verify command, work report schema, digest formula, grace_width=3, scenario id
- forbidden_instruction_leaks: broken JS module paths, epoch-before-advance recipe, tip-vs-body algorithm, owner authority patch site
- category_specific_hardness_bar: partial writes, replay, cleanup, and rerun safety must coordinate across renew, cursor, and journal
- category_specific_verifier_risks: nondeterministic crash timing, single hidden snapshot, verifier reading private internals
- coverage_role: adds debugging coverage for multi-worker claim lineage after crash replay

### difficulty_mechanism_plan

- mechanisms: stateful_multi_step_dependencies, buried_local_constraints, false_green_intermediate_states, partial_observability_experiment_design
- adversarial_layers_count: 4
- fairness_guardrails: grace_width and digests disclosed inline; fixtures locally inspectable
- mechanism: stateful_multi_step_dependencies
  placement: requeue append must see expiry before cursor rewind on contested ids
  why_model_misses_it: models advance cursor on renew without matching epoch write
  fairness_guardrail: side_map.tsv shows epoch rows locally
- mechanism: buried_local_constraints
  placement: late renew band rows live in late_map.tsv
  why_model_misses_it: agents expire immediately and requeue live claims
  fairness_guardrail: grace_width=3 disclosed inline
- mechanism: false_green_intermediate_states
  placement: clearing requeue once looks fixed until second crash replay
  why_model_misses_it: agents stop after empty requeue file
  fairness_guardrail: tests require two-cycle replay digests
- mechanism: partial_observability_experiment_design
  placement: operator logs omit which authority won on contested claims
  why_model_misses_it: agents trust single-worker renew logs
  fairness_guardrail: fixtures and tables remain locally inspectable

### calibration_plan

- oracle_runs: 3
- no_op_runs: 3
- target_agent_runs: 5
- comparator_agent_runs: 5
- human_sanity: queue engineer reconciles tables and JS modules without network
- shortcut_audit: hardcoded work_report.json, test mutation, clear-requeue-only, tip-only replay
- ablation_plan: remove epoch write, cursor gate, or grace append and expect easier passes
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
- sidecar_or_protocol_notes: worker crash fixtures and late_map bundled locally; no runtime network

### satisfiability_risk

- rc2_planned_name_risk: low; opaque stage paths and test_inv_q names
- gx9_contract_risk: low; digests derived from disclosed formula
- cr1_symbol_frontier_risk: low; preassigned opaque JS symbols
- hidden_contract_risk: low; schema and digests inline in instruction plan

### actionability_plan

- verifier_command_visible: /app/environment/tools/run_check --scenario case-q1 --replay 2
- source_fix_intent_visible: fix JS sources under /app/environment so pipeline regenerates /app/output/work_report.json
- generated_output_rule_visible: work_report.json with live_ids and lineage_digest per cycle
- exact_formula_home: instruction.md inline SHA-256 lineage digest and grace_width=3
- schema_home: instruction.md and output_contract.toml structured_outputs.work_report

### waiver_plan

- waivers_expected: false
- waiver_rationale: domain vocabulary in symptoms only; fix symbols opaque

### reference_pattern

- justification_if_none: No promoted reference covers lease renew skew with claim cursor and dead-letter journal after crash replay.

### realism_source

- source_type: real_bug
- evidence_basis: Job-runner postmortem pattern where renew looked healthy on one worker while older cursors and dead-letter requeues disagreed after crash replay
- upstream_or_synthetic_rationale: Minimized from internal queue incident notes without proprietary worker ids
- minimization_preserves: epoch-before-advance, grace-before-append, mid-crash journal body vs tip
- synthetic_exception_review: not required for real-bug source

### Failure topology
The job runner marks work done then bounces it back from the dead-letter path. Leases renew clean on one worker while another still holds an older cursor into the same claim stream. After crash replay the dead-letter journal and the lease table disagree on which claim is still live. Lease renew, claim cursor advance, and dead-letter append need one story after resume.

The defect spans three surfaces: epoch write on renew, cursor advance under matching epoch, and requeue append only after expiry including late-renew grace. Each can look healthy on a single worker while two-cycle replay digests diverge.

### Environment shape
Userspace Node job-runner simulation. `stage_l/` hosts renew epoch write and side maps. `stage_k/` hosts cursor advance and crash-replay harness. `stage_d/` hosts requeue append and late renew band tables. `tools/` exposes public CLI and digest helper. `fixtures/case_q1/` bundles multi-worker crash state. `contracts/` and `docs/` carry public report contract and stale operator README decoy.

### Required artifacts
Step 2b creates instruction.md, task.toml, output_contract.toml, Dockerfile with tmux/asciinema/pytest/node, test.sh, test_outputs.py (8 tests), solve.sh, construction_manifest.json, and 24+ environment files. Milestone layout forbidden. allow_internet=false.

### Test plan
- test_inv_q01: grace_width equals 3 for case-q1
- test_inv_q02: live_ids identical across two replay cycles
- test_inv_q03: lineage_digest identical across cycles
- test_inv_q04: no live id appears in requeue rows after cycle 2
- test_inv_q05: contested multi-worker rows keep documented owner epoch
- test_inv_q06: tip-only journal replay fails until body reconstruction is fixed
- test_inv_q07: work_report.json matches public schema types
- test_inv_q08: second identical verify run yields identical digests

### Drafting guardrails
Instruction stays symptoms-only about causes. Do not name reconcile_b, apply_step_c, commit_phase_d, or fix paths. Tests use test_inv_q01..q08 only. Decoys run diagnostics but are not oracle targets. Oracle must patch three JS files with 30+ LOC substantive logic. Disclose grace_width and digests inline; keep expectations in test code not environment goldens.

### Triviality Ledger
- Clear-requeue-only passes a one-shot smoke but fails q02 because epoch write still lags cursor advance.
- Cursor-only bump without phase_roll still fails q04 when renew leaves mismatched epochs.
- Renew-only epoch write without pair_tie still fails q03 when late renew grace is ignored and live claims requeue.

### Per-gate Pitfall Inventory
- RC6: symptoms-only instruction; inline grace_width and digests without patch sites
- RC2: opaque stage_l/stage_k/stage_d paths; no forbidden env/bin paths; no lease/cursor path tokens
- RC7/GX3: oracle substantive JS edits across three roots
- CR1/CR7: manifest symbols only; grep instruction nouns against fix-path tokens
- CR2: flipping-point revert of one root must not flip majority of tests
- GX9: derive pass/fail from disclosed digests not per-row answer recital
- Portal-aligned: no agent-writable ground truth; reject wrong solutions; deterministic replay fixtures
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
- environment/package.json
- environment/lib/common.js
- environment/tools/run_check
- environment/tools/hash_rows.js
- environment/contracts/work_report.json
- environment/docs/operator_readme.md
- environment/stage_l/config/coord.env
- environment/stage_l/coord/phase_roll.js
- environment/stage_l/coord/legacy_roll.js
- environment/stage_l/tables/side_map.tsv
- environment/stage_k/config/link.env
- environment/stage_k/link/order_pass.js
- environment/stage_k/link/probe_order.js
- environment/stage_k/harness/run_sequence.js
- environment/stage_k/scenarios/case_q1.env
- environment/stage_d/config/filter.env
- environment/stage_d/filter/pair_tie.js
- environment/stage_d/filter/archive_scan.js
- environment/stage_d/tables/late_map.tsv
- environment/stage_a/index/node_pairs.tsv
- environment/stage_u/templates/base.unit
- environment/cmd/exec/main.js
- environment/fixtures/case_q1/arm_a.state
- environment/fixtures/case_q1/late_rows.tsv

### Construction manifest (BLOCKING — Step 2b must follow this verbatim)

#### symbol_table

```
- path: environment/stage_l/coord/phase_roll.js
  symbol: reconcile_b
  kind: function
  signature: function reconcile_b(id, epoch, store)
  purpose: Writes live-row epoch before allowing advance.

- path: environment/stage_k/link/order_pass.js
  symbol: apply_step_c
  kind: function
  signature: function apply_step_c(id, pos, store)
  purpose: Advances stream position under matching epoch.

- path: environment/stage_d/filter/pair_tie.js
  symbol: commit_phase_d
  kind: function
  signature: function commit_phase_d(id, rows, late)
  purpose: Appends requeue rows only after expiry including late band.
```

#### flipping_point_contract

```
locations:
  - id: A
    path: environment/stage_l/coord/phase_roll.js
    controls_tests: [test_inv_q01, test_inv_q04, test_inv_q06]
  - id: B
    path: environment/stage_k/link/order_pass.js
    controls_tests: [test_inv_q03, test_inv_q05]
  - id: C
    path: environment/stage_d/filter/pair_tie.js
    controls_tests: [test_inv_q02, test_inv_q07, test_inv_q08]
no_single_location_flips_majority: true
concentration_cap: 0.5
```

#### decoy_manifest

```
- path: environment/stage_l/coord/legacy_roll.js
  kind: helper
  rhymes_with: reconcile_b
  non_fix_purpose: Deprecated renew that skips epoch write.

- path: environment/stage_k/link/probe_order.js
  kind: helper
  rhymes_with: apply_step_c
  non_fix_purpose: Read-only position inspector for diagnostics.

- path: environment/stage_d/filter/archive_scan.js
  kind: helper
  rhymes_with: commit_phase_d
  non_fix_purpose: Scans archived requeue rows without append logic.
```

#### code_forbidden_tokens

```
code_forbidden_tokens: [lease, renew, worker, cursor, claim, stream, crash, replay, dead, letter, journal, table, resume, append, bouncing, done, expiry, grace]
```
