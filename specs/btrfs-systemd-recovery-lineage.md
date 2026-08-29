### Decision
GO — Attempt 1. Fleet snapshot rollback recovery shaped as a userspace crash-replay repair with journal-trim coupling, bind-generation drift, and three-root fix frontier.

### Metadata
- version: 2
- Task name: btrfs-systemd-recovery-lineage
- Title: Node Rollback Sync
- Category: system-administration
- Task shape: repair_existing_system
- Languages: ["bash"]
- Difficulty: hard
- Codebase size: small
- Subcategories: []
- Tags: ["bash", "systemd", "btrfs", "mount-recovery", "journal-retention", "service-restore"]
- Milestones: 0

## Authoring Brief
Repair the bundled node coordination stack under `/app/environment` so double crash-replay converges. The agent sees symptoms about divergent mount trees after the second replay, stale bind generations, and journal rows removed by retention that the restore planner still needs for want ordering before backing volumes are online. Public contract centers on `/app/environment/tools/run_check` writing `/app/output/cycle_report.json`.

### Public contract
Run `/app/environment/tools/run_check --scenario case-q1 --cycles 2` after fixing sources under `/app/environment`. The command must regenerate `/app/output/cycle_report.json` with this shape:

```json
{
  "scenario": "case-q1",
  "cycles": [
    {
      "cycle_index": 1,
      "active_generation": "<string>",
      "bind_rows": [{"alias": "<string>", "generation": "<string>"}],
      "want_order": ["<unit-id>", "..."],
      "mount_tree_digest": "<64-char lowercase hex>"
    }
  ]
}
```

Both cycles must expose the same `mount_tree_digest`. Every `bind_rows[].generation` must equal `active_generation`. `want_order` must list backing-volume units only after their dependency units.

Digest rule (tested): `mount_tree_digest` is the lowercase hex SHA-256 of the canonical JSON array formed by sorting `bind_rows` by `alias` and serializing with compact separators (`,` between objects, no extra whitespace).

Fix source under `/app/environment` so the normal pipeline produces the report at `/app/output/cycle_report.json`. Do not hand-write the JSON.

### platform_files

- path: task.toml
  role: metadata; `[environment] allow_internet = false`
- path: instruction.md
  role: natural symptoms-only public prompt with inline schema and digest rule
- path: output_contract.toml
  role: local structured output declaration
- path: tests/test.sh
  role: offline verifier entrypoint; preinstalled pytest only
- path: tests/test_outputs.py
  role: domain verifier with eight neutral test names
- path: solution/solve.sh
  role: oracle touching three fix roots
- path: environment/Dockerfile
  role: pinned debian base, tmux, asciinema, pytest baked in image
- path: construction_manifest.json
  role: local authoring artifact mirroring symbol table

### task_files

- path: environment/stage_o/coord/phase_merge.sh
  role: planner reconciliation and want emission
- path: environment/stage_o/coord/legacy_merge.sh
  role: decoy deprecated merge helper
- path: environment/stage_c/link/resolve_target.sh
  role: bind generation resolver on fix path
- path: environment/stage_c/link/probe_link.sh
  role: decoy read-only alias inspector
- path: environment/stage_j/filter/select_records.sh
  role: journal retention selector on fix path
- path: environment/stage_j/filter/archive_scan.sh
  role: decoy archive scanner
- path: environment/stage_j/index/catalog.tsv
  role: journal index fixtures
- path: environment/stage_c/tables/tag_table.tsv
  role: root generation marker table
- path: environment/stage_c/tables/link_rows.tsv
  role: bind alias fixture table
- path: environment/stage_u/graph/build_edges.sh
  role: want graph builder consumed by planner
- path: environment/stage_u/templates/base.mount
  role: sample mount unit template
- path: environment/stage_d/harness/run_sequence.sh
  role: deterministic crash replay driver
- path: environment/stage_d/scenarios/case_q1.env
  role: bundled scenario constants
- path: environment/tools/run_check
  role: public CLI wrapper
- path: environment/tools/hash_report.sh
  role: digest helper invoked by CLI
- path: environment/schemas/cycle_report.schema.json
  role: public JSON schema reference
- path: environment/docs/operator_readme.md
  role: stale retention wording decoy
- path: environment/lib/common.sh
  role: shared shell helpers
- path: environment/lib/json.sh
  role: JSON formatting helpers
- path: environment/fixtures/case_q1/prerun.state
  role: initial broken state snapshot
- path: environment/fixtures/case_q1/index_slice.tsv
  role: post-vacuum journal excerpt fixture
- path: environment/fixtures/case_q1/row_state.tsv
  role: bind table at rollback generation
- path: environment/fixtures/case_q1/unit_edges.seed
  role: seed want list for scenario
- path: environment/stage_o/config/coord.env
  role: planner runtime knobs
- path: environment/stage_c/config/link.env
  role: bind resolver knobs
- path: environment/stage_j/config/filter.env
  role: retention filter knobs

### fix_frontier

- count: 3
- distribution: stage_o/coord, stage_c/link, stage_j/filter roots
- naming_policy: use construction manifest symbols verbatim on fix path
- forbidden_stems: rollback, snapshot, fleet, mount, subvolume, bind, generations, retention, vacuum, replay, crash, lineage, planner, restore, wants, markers
- helpers_policy: decoy helpers may rhyme with fix symbols but must not be oracle targets
- symbol_thin_preferred: true

### contract_surface

- boolean_fields_max: 0
- direct_boolean_assertions_max: 0
- preferred_assertion_styles: schema field checks, digest equality, ordered list comparisons
- forbidden_assertion_styles: boolean answer keys, scenario truth tables

### task_shape

- type: repair_existing_system
- instruction_framing: symptoms-only
- hardness_source: diagnosis
- collapse_risk: transcribing systemd unit drop-ins or a single retention knob

### category_profile

- challenge_family: crash replay recovery reconciliation
- bug_family: crash replay recovery reconciliation
- profile_name: state_recovery_crash_consistency
- allowed_instruction_disclosures: symptoms, replay command, output path, schema, digest formula, scenario id
- forbidden_instruction_leaks: fix module paths, cursor algorithm, bind resolver internals, patch sequence
- category_specific_hardness_bar: replay idempotence, journal evidence, bind generation, and want ordering must cohere
- category_specific_verifier_risks: flaky timing or single-cycle-only assertions
- coverage_role: adds system-administration crash-consistent fleet recovery coverage

### difficulty_mechanism_plan

- mechanisms: rollback_recovery_requirements, partial_observability_experiment_design, cross_file_cross_format_invariants, false_green_intermediate_states
- adversarial_layers_count: 4
- fairness_guardrails: all invariants are locally inspectable; public digest rule prevents hidden answer keys
- mechanism: rollback_recovery_requirements
  placement: second replay cycle diverges while first boot looks healthy
  why_model_misses_it: agents treat first-cycle output as complete recovery without checking pair stability
  fairness_guardrail: instruction mandates two cycles and matching digests
- mechanism: partial_observability_experiment_design
  placement: operator README retention window disagrees with cursor-backed journal index
  why_model_misses_it: models follow stale README instead of catalog cursor semantics
  fairness_guardrail: journal catalog bundled locally and referenced by replay output
- mechanism: cross_file_cross_format_invariants
  placement: TSV tables, shell planners, and JSON report must agree on generation tags
  why_model_misses_it: shell-only patches update wants while tables keep stale generations
  fairness_guardrail: schema and digest disclosed inline
- mechanism: false_green_intermediate_states
  placement: single-cycle replay passes before pair-cycle test runs
  why_model_misses_it: agents stop after one green cycle
  fairness_guardrail: tests include explicit two-cycle convergence case

### calibration_plan

- oracle_runs: 3
- no_op_runs: 3
- target_agent_runs: 5
- comparator_agent_runs: 5
- human_sanity: experienced sysadmin reconciles fixtures and scripts without network
- shortcut_audit: hardcoded JSON, test mutation, README-only retention tweak
- ablation_plan: drop epoch merge, bind resolver, or journal cursor layer individually and expect easier pass rates
- pass_rate_target: hard_max_pct=20, too_easy_threshold_pct=80, basis=Part E worst-model accuracy
- verifier_offline: pytest baked in Dockerfile; test.sh uses preinstalled pytest only with allow_internet=false
- post_upload_difficulty: empirical difficulty label assigned after platform agent cycles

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
- sidecar_or_protocol_notes: fixtures and scenarios bundled under environment/fixtures; no runtime network

### satisfiability_risk

- rc2_planned_name_risk: low; symptoms name subsystems not fix symbols
- gx9_contract_risk: low; tests use disclosed digest not answer recital
- cr1_symbol_frontier_risk: low; symbol table preassigns opaque names
- hidden_contract_risk: low; digest and schema inline in instruction plan

### actionability_plan

- verifier_command_visible: /app/environment/tools/run_check --scenario case-q1 --cycles 2
- source_fix_intent_visible: fix /app/environment sources so pipeline regenerates /app/output/cycle_report.json
- generated_output_rule_visible: cycle_report.json cycles array with mount_tree_digest
- exact_formula_home: instruction.md inline SHA-256 rule
- schema_home: instruction.md and output_contract.toml structured_outputs.cycle_report

### waiver_plan

- waivers_expected: false
- waiver_rationale: no expected waiver pressure; realistic subsystem words appear only in symptoms

### reference_pattern

- justification_if_none: No promoted reference task covers generation-tagged bind reconciliation with journal-trimmed ordering evidence.

### realism_source

- source_type: real_bug
- evidence_basis: Fleet postmortem pattern after snapshot rollback and journal vacuum left mount ordering divergent on replay
- upstream_or_synthetic_rationale: Minimized from internal incident notes without proprietary unit names
- minimization_preserves: dual replay divergence, stale bind generation, missing journal ordering rows
- synthetic_exception_review: not required for real-bug source

### Failure topology
After rolling back a storage snapshot, the first recovery boot looks coherent. Replaying the same crash sequence twice yields different active mount trees relative to what the restore planner expects. Bind alias rows sometimes reference older storage generations even though root markers show a newer active tag. A retention sweep already removed journal rows that the planner still consults to order units before backing volumes come online. Wants, generation markers, and retention evidence must agree again after recovery.

The failure spans three coupled surfaces: journal index selection after vacuum, bind alias generation resolution against root markers, and planner epoch merging before want emission. Each surface can look locally reasonable while the public two-cycle replay report still diverges.

### Environment shape
Userspace simulation of a small node coordination stack. `stage_o/` hosts the restore coordination core and decoy legacy helper. `stage_c/` holds tag tables and link resolver helpers. `stage_j/` stores index fixtures and filter scripts. `stage_u/` provides graph building and sample unit templates. `stage_d/` drives deterministic crash sequences. `tools/` exposes the public CLI and digest helper. `fixtures/case_q1/` bundles the broken starting state. `schemas/` and `docs/` carry public schema and a stale operator README decoy.

### Required artifacts
Step 2b creates instruction.md, task.toml, output_contract.toml, Dockerfile with tmux/asciinema/pytest, test.sh, test_outputs.py (8 tests), solve.sh, construction_manifest.json, and 24+ environment files across the roots above. Milestone layout forbidden. allow_internet=false.

### Test plan
- test_inv_q01: second cycle mount_tree_digest equals first
- test_inv_q02: journal-backed want hints present after retention window
- test_inv_q03: every bind row generation matches active_generation
- test_inv_q04: cycle 1 report internally consistent
- test_inv_q05: bind_rows identical across cycles when generations stable
- test_inv_q06: backing units appear after dependencies in want_order
- test_inv_q07: schema fields and types match public contract
- test_inv_q08: third replay without code change keeps digest stable

### Drafting guardrails
Keep instruction symptoms-only about causes. Do not name reconcile_b, apply_step_c, commit_phase_d, or fix paths. Tests use neutral inv_q prefixes and must not embed instruction nouns. Decoys do real non-fix work. Oracle must touch all three manifest locations with substantive bash logic (30+ LOC). Disclose digest formula and schema inline; never offload to environment-only policy docs.

### Triviality Ledger
- Naive README retention tweak passes q02 in isolation but fails q01 because cursor selection ignores planner checkpoint transaction ids.
- Alias table hand-edit passes q03 once but fails q05 because symlink target slots still resolve to stale generations without apply_step_c.
- Sync-only want reorder passes q06 on first cycle but fails q01 on second replay because crash_epoch merge in reconcile_b stays broken.

### Per-gate Pitfall Inventory
- RC6: keep instruction symptoms-only; inline digest and schema without naming patch sites
- RC2: avoid fix_me or broken_* path tokens; use neutral stage_o/stage_c/stage_j layout
- RC7/GX3: oracle must exceed 30 LOC substantive bash across three roots
- CR1/CR7: use manifest symbols only; grep instruction nouns against fix-path tokens
- CR2: flipping-point revert of any one root must not flip majority of tests
- GX9: derive pass/fail from disclosed digest, not per-row answer recital in instruction
- GX10: separate allow/deny polarity sentences per scenario scope
- spec_satisfiability: code_forbidden_tokens must avoid stdlib/generic stems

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
- environment/lib/common.sh
- environment/lib/json.sh
- environment/tools/run_check
- environment/tools/hash_report.sh
- environment/schemas/cycle_report.schema.json
- environment/docs/operator_readme.md
- environment/stage_o/config/coord.env
- environment/stage_o/coord/phase_merge.sh
- environment/stage_o/coord/legacy_merge.sh
- environment/stage_c/config/link.env
- environment/stage_c/link/resolve_target.sh
- environment/stage_c/link/probe_link.sh
- environment/stage_c/tables/tag_table.tsv
- environment/stage_c/tables/link_rows.tsv
- environment/stage_j/config/filter.env
- environment/stage_j/filter/select_records.sh
- environment/stage_j/filter/archive_scan.sh
- environment/stage_j/index/catalog.tsv
- environment/stage_u/graph/build_edges.sh
- environment/stage_u/templates/base.mount
- environment/stage_d/harness/run_sequence.sh
- environment/stage_d/scenarios/case_q1.env
- environment/fixtures/case_q1/prerun.state
- environment/fixtures/case_q1/index_slice.tsv
- environment/fixtures/case_q1/row_state.tsv
- environment/fixtures/case_q1/unit_edges.seed

### Construction manifest (BLOCKING — Step 2b must follow this verbatim)

#### symbol_table

```
- path: environment/stage_o/coord/phase_merge.sh
  symbol: reconcile_b
  kind: function
  signature: reconcile_b() {
  purpose: Merges epoch counters and emits ordered want rows.

- path: environment/stage_c/link/resolve_target.sh
  symbol: apply_step_c
  kind: function
  signature: apply_step_c() {
  purpose: Maps alias rows to active generation tags.

- path: environment/stage_j/filter/select_records.sh
  symbol: commit_phase_d
  kind: function
  signature: commit_phase_d() {
  purpose: Filters retained journal rows for planner consumption.
```

#### flipping_point_contract

```
locations:
  - id: A
    path: environment/stage_o/coord/phase_merge.sh
    controls_tests: [test_inv_q01, test_inv_q04, test_inv_q06]
  - id: B
    path: environment/stage_c/link/resolve_target.sh
    controls_tests: [test_inv_q03, test_inv_q05]
  - id: C
    path: environment/stage_j/filter/select_records.sh
    controls_tests: [test_inv_q02, test_inv_q07, test_inv_q08]
no_single_location_flips_majority: true
concentration_cap: 0.5
```

#### decoy_manifest

```
- path: environment/stage_o/coord/legacy_merge.sh
  kind: helper
  rhymes_with: reconcile_b
  non_fix_purpose: Deprecated single-pass merge for smoke tooling.

- path: environment/stage_c/link/probe_link.sh
  kind: helper
  rhymes_with: apply_step_c
  non_fix_purpose: Read-only alias inspector for support scripts.

- path: environment/stage_j/filter/archive_scan.sh
  kind: helper
  rhymes_with: commit_phase_d
  non_fix_purpose: Scans archived chunks without feeding planner.
```

#### code_forbidden_tokens

```
code_forbidden_tokens: [rollback, snapshot, fleet, mount, subvolume, bind, generations, retention, vacuum, replay, crash, lineage, planner, restore, wants, markers]
```
