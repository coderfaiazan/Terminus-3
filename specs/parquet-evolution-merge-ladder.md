### Decision
GO — Attempt 1. Java parquet schema-evolution repair with typed cache roll, normalization order, and per-partition promo binding across a two-arm ladder.

### Metadata
- version: 2
- Task name: parquet-evolution-merge-ladder
- Title: Nested Schema Ladder
- Category: data-processing
- Task shape: repair_existing_system
- Languages: ["java"]
- Difficulty: hard
- Codebase size: small
- Subcategories: []
- Tags: ["java", "data-processing", "parquet", "schema-evolution", "partition-merge", "etl-correctness"]
- Milestones: 0

## Authoring Brief
Repair the bundled Java batch pipeline under `/app/environment` so nested schema evolution stays consistent across the partition ladder. Symptoms: some partitions add optional struct fields under a new group id; the pipeline keeps an old flat column cache for rows that already passed validation so late shards get typed wrong while smoke counts stay green. Normalization order, per-file evolution tables, and merge key binding must agree on every partition in the ladder.

### Public contract
Fix Java sources under `/app/environment` so the normal verify pipeline regenerates `/app/output/lane_report.json`.

Run:

```bash
/app/environment/tools/run_check --scenario case-q1 --orders ab,ba
```

Report shape:

```json
{
  "scenario": "case-q1",
  "orders": [
    {
      "order_id": "ab",
      "lanes": [
        {
          "lane_id": "<string>",
          "row_count": <integer>,
          "shape_digest": "<64-char lowercase hex>"
        }
      ],
      "ladder_digest": "<64-char lowercase hex>"
    }
  ]
}
```

Rules tested inline:
- Both `order_id` values `ab` and `ba` must appear.
- For every lane shared across orders, `shape_digest` must match between `ab` and `ba`.
- `ladder_digest` for `ab` must equal `ladder_digest` for `ba`.
- `shape_digest` is lowercase hex SHA-256 of the canonical JSON object for that lane's emitted row shape (sorted keys, compact separators).
- `ladder_digest` is lowercase hex SHA-256 of sorted `lane_id:shape_digest` pairs joined by `;`.
- Smoke `row_count` equality alone is not sufficient; digests must agree.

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
  role: oracle patching three Java fix roots
- path: environment/Dockerfile
  role: pinned temurin/java base, tmux, asciinema, pytest baked in image
- path: construction_manifest.json
  role: local authoring artifact

### task_files

- path: environment/stage_e/coord/phase_roll.java
  role: typed store roll on fix path
- path: environment/stage_e/coord/legacy_roll.java
  role: decoy roll helper
- path: environment/stage_n/link/order_pass.java
  role: stage order pass on fix path
- path: environment/stage_n/link/probe_order.java
  role: decoy order probe
- path: environment/stage_k/filter/pair_tie.java
  role: identity binder on fix path
- path: environment/stage_k/filter/archive_scan.java
  role: decoy archive scanner
- path: environment/stage_e/tables/side_map.tsv
  role: side mapping fixtures
- path: environment/stage_k/tables/promo_map.tsv
  role: promo mapping fixtures
- path: environment/stage_n/harness/run_sequence.java
  role: deterministic ladder driver
- path: environment/stage_n/scenarios/case_q1.env
  role: bundled scenario constants
- path: environment/tools/run_check
  role: public CLI wrapper
- path: environment/tools/hash_rows.java
  role: digest helper
- path: environment/contracts/lane_report.json
  role: public JSON schema reference
- path: environment/docs/operator_readme.md
  role: stale policy wording decoy
- path: environment/lib/Common.java
  role: shared helpers
- path: environment/fixtures/case_q1/arm_a.state
  role: ladder arm a fixtures
- path: environment/fixtures/case_q1/arm_b.state
  role: ladder arm b fixtures
- path: environment/fixtures/case_q1/late_rows.tsv
  role: late-arrival row fixtures
- path: environment/stage_e/config/coord.env
  role: roll runtime knobs
- path: environment/stage_n/config/link.env
  role: order path knobs
- path: environment/stage_k/config/filter.env
  role: binder knobs
- path: environment/cmd/exec/Main.java
  role: verify binary entrypoint
- path: environment/stage_u/templates/base.unit
  role: sample unit template for build graph realism
- path: environment/stage_a/index/node_pairs.tsv
  role: cross-arm pair index

### fix_frontier

- count: 3
- distribution: stage_e/coord, stage_n/link, stage_k/filter
- naming_policy: opaque symbols from construction manifest only
- forbidden_stems: parquet, shards, nested, schema, evolution, partitions, fields, group, merge, flat, column, cache, validation, smoke, typed, normalization, rules, binding, ladder, batch
- helpers_policy: decoy Java helpers may rhyme but stay off fix path
- symbol_thin_preferred: true

### contract_surface

- boolean_fields_max: 0
- direct_boolean_assertions_max: 0
- preferred_assertion_styles: shape digests, lane equality across orders, schema field checks
- forbidden_assertion_styles: boolean answer keys, scenario truth tables

### task_shape

- type: repair_existing_system
- instruction_framing: symptoms-only
- hardness_source: diagnosis
- collapse_risk: clearing one store map or reordering one literal stage list

### category_profile

- challenge_family: schema evolution merge coupling
- bug_family: schema evolution merge coupling
- profile_name: file_format_serialization
- allowed_instruction_disclosures: symptoms, verify command, lane report schema, digest formulas, order ids, scenario id
- forbidden_instruction_leaks: broken package paths, store invalidation recipe, stage order patch site, promo algorithm
- category_specific_hardness_bar: parsing, normalization, serialization, and compatibility state interact across ladder arms
- category_specific_verifier_risks: spec transcription, golden full-tree leak, one decoder helper
- coverage_role: adds data-processing coverage for nested schema evolution under partition ladders

### difficulty_mechanism_plan

- mechanisms: stateful_multi_step_dependencies, buried_local_constraints, false_green_intermediate_states, cross_file_cross_format_invariants
- adversarial_layers_count: 4
- fairness_guardrails: digests and schema disclosed inline; fixtures locally inspectable
- mechanism: stateful_multi_step_dependencies
  placement: typed store must invalidate when gid rolls before late shards ingest
  why_model_misses_it: models clear store on partition rename only
  fairness_guardrail: side_map.tsv and fixtures show gid advances locally
- mechanism: buried_local_constraints
  placement: optional struct promotion rows live in promo_map.tsv
  why_model_misses_it: agents apply latest shard rules globally
  fairness_guardrail: promo_map.tsv is local and inspectable
- mechanism: false_green_intermediate_states
  placement: smoke partition counts stay green on unevolved shards
  why_model_misses_it: agents stop when row counts match
  fairness_guardrail: tests assert shape digests not counts alone
- mechanism: cross_file_cross_format_invariants
  placement: promo TSV, Java binders, and lane JSON must agree on identities
  why_model_misses_it: narrow Java patch leaves stale side_map rows
  fairness_guardrail: public schema names compared fields

### calibration_plan

- oracle_runs: 3
- no_op_runs: 3
- target_agent_runs: 5
- comparator_agent_runs: 5
- human_sanity: ETL engineer reconciles tables and Java modules without network
- shortcut_audit: hardcoded lane_report.json, test mutation, one-arm-only fix
- ablation_plan: remove store roll, order pass, or pair tie and expect easier passes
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
- sidecar_or_protocol_notes: parquet fixtures and promo tables bundled locally; no runtime network

### satisfiability_risk

- rc2_planned_name_risk: low; opaque stage paths and test_inv_q names
- gx9_contract_risk: low; digests derived from disclosed formula
- cr1_symbol_frontier_risk: low; preassigned opaque Java symbols
- hidden_contract_risk: low; schema and digests inline in instruction plan

### actionability_plan

- verifier_command_visible: /app/environment/tools/run_check --scenario case-q1 --orders ab,ba
- source_fix_intent_visible: fix Java sources under /app/environment so pipeline regenerates /app/output/lane_report.json
- generated_output_rule_visible: lane_report.json with orders and shape_digest per lane
- exact_formula_home: instruction.md inline SHA-256 digest rules
- schema_home: instruction.md and output_contract.toml structured_outputs.lane_report

### waiver_plan

- waivers_expected: false
- waiver_rationale: domain vocabulary in symptoms only; fix symbols opaque

### reference_pattern

- justification_if_none: No promoted reference covers nested parquet schema evolution with typed cache invalidation across partition ladders.

### realism_source

- source_type: real_bug
- evidence_basis: Batch ETL postmortem pattern where typed column caches survived optional struct rollouts and late shards mistyped under green smoke counts
- upstream_or_synthetic_rationale: Minimized from internal parquet merge incident notes without proprietary table names
- minimization_preserves: cache survival across group roll, norm-order trap, per-partition promo vs global latest
- synthetic_exception_review: not required for real-bug source

### Failure topology
A Java batch job merges parquet shards under nested schema evolution. Some partitions add optional struct fields under a new group id. The merge stage keeps the old flat column cache for rows that already passed validation, so late shards get typed wrong without failing the smoke count. Normalization order, per-file evolution rules, and merge key binding need to agree on every partition in the ladder.

The defect spans three surfaces: store roll on group-id advance, stage order before flatten, and per-partition promo binding. Each can look locally correct while ab vs ba ingest orders emit different shape digests.

### Environment shape
Userspace Java ETL simulation. `stage_e/` hosts store roll and side maps. `stage_n/` hosts order pass and ladder harness. `stage_k/` hosts identity binder and promo tables. `tools/` exposes public CLI and digest helper. `fixtures/case_q1/` bundles two ladder arms and late rows. `contracts/` and `docs/` carry public report contract and stale operator README decoy.

### Required artifacts
Step 2b creates instruction.md, task.toml, output_contract.toml, Dockerfile with tmux/asciinema/pytest/java, test.sh, test_outputs.py (8 tests), solve.sh, construction_manifest.json, and 24+ environment files. Milestone layout forbidden. allow_internet=false.

### Test plan
- test_inv_q01: late rows after group roll emit correct shape_digest
- test_inv_q02: ab and ba orders share identical ladder_digest
- test_inv_q03: shared lane shape_digest matches across orders
- test_inv_q04: store does not retain pre-roll typed entries after gid advance
- test_inv_q05: flatten after bind preserves nested optional paths in digest
- test_inv_q06: promo_map per-lane rules apply (not latest-global)
- test_inv_q07: lane_report.json matches public schema types
- test_inv_q08: second run without code change yields identical digests

### Drafting guardrails
Instruction stays symptoms-only about causes. Do not name reconcile_b, apply_step_c, commit_phase_d, or fix paths. Tests use test_inv_q01..q08 only. Decoys compile and run diagnostics but are not oracle targets. Oracle must patch three Java files with 30+ LOC substantive logic. Disclose digest formulas and schema inline.

### Triviality Ledger
- Naive store clear on partition rename passes smoke counts but fails q01 because gid-stable hits survive in phase_roll.
- Reordering one literal stage list without pair_tie still fails q02 when promo_map is applied globally.
- Fixing one ladder arm locally passes a single-order smoke but fails q03 when ba ingest order is exercised.

### Per-gate Pitfall Inventory
- RC6: symptoms-only instruction; inline digests and schema without patch sites
- RC2: opaque stage_e/stage_n/stage_k paths; no forbidden env/bin paths
- RC7/GX3: oracle substantive Java edits across three roots
- CR1/CR7: manifest symbols only; grep instruction nouns against fix-path tokens
- CR2: flipping-point revert of one root must not flip majority of tests
- GX9: derive pass/fail from disclosed digests not per-row answer recital
- GX10: separate accept/reject polarity sentences if any binary fields appear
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
- environment/lib/Common.java
- environment/tools/run_check
- environment/tools/hash_rows.java
- environment/contracts/lane_report.json
- environment/docs/operator_readme.md
- environment/stage_e/config/coord.env
- environment/stage_e/coord/phase_roll.java
- environment/stage_e/coord/legacy_roll.java
- environment/stage_e/tables/side_map.tsv
- environment/stage_n/config/link.env
- environment/stage_n/link/order_pass.java
- environment/stage_n/link/probe_order.java
- environment/stage_n/harness/run_sequence.java
- environment/stage_n/scenarios/case_q1.env
- environment/stage_k/config/filter.env
- environment/stage_k/filter/pair_tie.java
- environment/stage_k/filter/archive_scan.java
- environment/stage_k/tables/promo_map.tsv
- environment/stage_a/index/node_pairs.tsv
- environment/stage_u/templates/base.unit
- environment/cmd/exec/Main.java
- environment/fixtures/case_q1/arm_a.state
- environment/fixtures/case_q1/arm_b.state
- environment/fixtures/case_q1/late_rows.tsv

### Construction manifest (BLOCKING — Step 2b must follow this verbatim)

#### symbol_table

```
- path: environment/stage_e/coord/phase_roll.java
  symbol: reconcile_b
  kind: function
  signature: static void reconcile_b(long gid, Map<String, Object> store)
  purpose: Drops stale typed store entries when gid advances.

- path: environment/stage_n/link/order_pass.java
  symbol: apply_step_c
  kind: function
  signature: static List<Map<String, Object>> apply_step_c(List<Map<String, Object>> rows, long gid)
  purpose: Applies documented stage order before flatten.

- path: environment/stage_k/filter/pair_tie.java
  symbol: commit_phase_d
  kind: function
  signature: static String commit_phase_d(String part, Map<String, Object> row)
  purpose: Binds row identity using per-part promo rows.
```

#### flipping_point_contract

```
locations:
  - id: A
    path: environment/stage_e/coord/phase_roll.java
    controls_tests: [test_inv_q01, test_inv_q04, test_inv_q06]
  - id: B
    path: environment/stage_n/link/order_pass.java
    controls_tests: [test_inv_q03, test_inv_q05]
  - id: C
    path: environment/stage_k/filter/pair_tie.java
    controls_tests: [test_inv_q02, test_inv_q07, test_inv_q08]
no_single_location_flips_majority: true
concentration_cap: 0.5
```

#### decoy_manifest

```
- path: environment/stage_e/coord/legacy_roll.java
  kind: helper
  rhymes_with: reconcile_b
  non_fix_purpose: Deprecated store clear that ignores gid advances.

- path: environment/stage_n/link/probe_order.java
  kind: helper
  rhymes_with: apply_step_c
  non_fix_purpose: Read-only stage order inspector for diagnostics.

- path: environment/stage_k/filter/archive_scan.java
  kind: helper
  rhymes_with: commit_phase_d
  non_fix_purpose: Scans archived promo rows without binding.
```

#### code_forbidden_tokens

```
code_forbidden_tokens: [parquet, shards, nested, schema, evolution, partitions, fields, group, merge, flat, column, cache, validation, smoke, typed, normalization, rules, binding, ladder, batch]
```
