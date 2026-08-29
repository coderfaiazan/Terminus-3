### Decision
GO — Attempt 1. Ruby MVCC constrained-build coordinating intent seal, barrier watermark selection, and snapshot view pin under overlap and resume ladders.

### Metadata
- version: 2
- Task name: intent-journal-snapshot-barrier
- Title: Visibility Rule Wire
- Category: software-engineering
- Task shape: constrained_build
- Languages: ["ruby"]
- Difficulty: hard
- Codebase size: small
- Subcategories: []
- Tags: ["ruby", "software-engineering", "mvcc", "write-intents", "snapshot-isolation", "journal-resume"]
- Milestones: 0

## Authoring Brief
Implement a Ruby store harness under `/app/environment` that honors snapshot reads against a write-intent journal. Public requirements: readers must not see commits that still sit behind the active snapshot barrier; resumes must not lose intents that were sealed but not yet applied; overlapping barriers must follow documented rank precedence (not wall clock). Intent seal, barrier watermark, and snapshot reader must share one visibility rule across resume. Harness stubs and fixtures are present; the agent designs the three coordinating surfaces.

### Public contract
Implement Ruby sources under `/app/environment` so the normal verify pipeline regenerates `/app/output/view_report.json`.

Run:

```bash
/app/environment/tools/run_check --scenario case-q1 --orders ab,ba --resume 1
```

Report shape:

```json
{
  "scenario": "case-q1",
  "lanes": [
    {
      "lane_id": "ab",
      "visible_ids": ["<string>", "..."],
      "view_digest": "<64-char lowercase hex>",
      "mark_id": "<string>"
    },
    {
      "lane_id": "ba",
      "visible_ids": ["<string>", "..."],
      "view_digest": "<64-char lowercase hex>",
      "mark_id": "<string>"
    },
    {
      "lane_id": "resume",
      "visible_ids": ["<string>", "..."],
      "view_digest": "<64-char lowercase hex>",
      "mark_id": "<string>"
    }
  ]
}
```

Visibility rules (tested):
- A row is visible in a lane only if its seal mark is at or behind the lane's active `mark_id` and the row is applied.
- Sealed-but-unapplied rows must not appear in `visible_ids`.
- When two barriers overlap, active `mark_id` is the higher rank from `late_map` (integer rank ascending; ties broken by lexicographic mark id). Wall clock must not decide.
- For lanes `ab` and `ba`, `view_digest` must match and `visible_ids` must be the same sorted set.
- Lane `resume` must include every sealed-unapplied row that the fresh overlap path would still treat as pending-not-visible, and must not drop those rows from journal body state.
- `view_digest` is lowercase hex SHA-256 of sorted `id:mark` pairs for visible rows joined by `;`.

Do not hand-write the JSON.

### platform_files

- path: task.toml
  role: metadata; `[environment] allow_internet = false`
- path: instruction.md
  role: constraint-complete public design brief
- path: output_contract.toml
  role: local structured output declaration
- path: tests/test.sh
  role: offline verifier entrypoint; preinstalled pytest only
- path: tests/test_outputs.py
  role: eight neutral pytest cases; expectations embedded in tests
- path: solution/solve.sh
  role: oracle implementing three Ruby fix roots
- path: environment/Dockerfile
  role: pinned ruby base, tmux, asciinema, pytest baked in image
- path: construction_manifest.json
  role: local authoring artifact

### task_files

- path: environment/stage_w/coord/phase_roll.rb
  role: seal publish on fix path
- path: environment/stage_w/coord/legacy_roll.rb
  role: decoy publish helper
- path: environment/stage_b/link/order_pass.rb
  role: overlap rank select on fix path
- path: environment/stage_b/link/probe_order.rb
  role: decoy overlap probe
- path: environment/stage_v/filter/pair_tie.rb
  role: view pin on fix path
- path: environment/stage_v/filter/archive_scan.rb
  role: decoy archive scanner
- path: environment/stage_w/tables/side_map.tsv
  role: mark mapping fixtures
- path: environment/stage_b/tables/late_map.tsv
  role: overlap rank fixtures
- path: environment/stage_b/harness/run_sequence.rb
  role: overlap and resume driver
- path: environment/stage_b/scenarios/case_q1.env
  role: bundled scenario constants
- path: environment/tools/run_check
  role: public CLI wrapper
- path: environment/tools/hash_rows.rb
  role: digest helper
- path: environment/contracts/view_report.json
  role: public JSON contract reference
- path: environment/docs/operator_readme.md
  role: stale wall-clock wording decoy
- path: environment/lib/common.rb
  role: shared helpers
- path: environment/fixtures/case_q1/arm_a.state
  role: overlap ladder fixtures
- path: environment/fixtures/case_q1/late_rows.tsv
  role: sealed-unapplied pending rows
- path: environment/stage_w/config/coord.env
  role: seal path knobs
- path: environment/stage_b/config/link.env
  role: overlap path knobs
- path: environment/stage_v/config/filter.env
  role: view path knobs
- path: environment/cmd/exec/main.rb
  role: verify entrypoint
- path: environment/stage_u/templates/base.unit
  role: sample unit template for build graph realism
- path: environment/stage_a/index/node_pairs.tsv
  role: cross-lane pair index
- path: environment/Gemfile
  role: ruby dependency manifest

### fix_frontier

- count: 3
- distribution: stage_w/coord, stage_b/link, stage_v/filter
- naming_policy: opaque symbols from construction manifest only
- forbidden_stems: snapshot, reads, intent, journal, readers, commits, barrier, resumes, intents, sealed, applied, writers, visibility, seal, watermark, reader, store, overlap, resume
- helpers_policy: decoy Ruby helpers may rhyme but stay off fix path
- symbol_thin_preferred: true

### contract_surface

- boolean_fields_max: 0
- direct_boolean_assertions_max: 0
- preferred_assertion_styles: view digests, visible_ids set equality, schema field checks
- forbidden_assertion_styles: boolean answer keys, scenario truth tables

### task_shape

- type: constrained_build
- instruction_framing: constraint-complete
- hardness_source: design search
- collapse_risk: one-function visibility filter or wall-clock barrier pick

### category_profile

- challenge_family: mvcc visibility barrier design
- profile_name: concurrency_ordering
- allowed_instruction_disclosures: visibility rules, overlap cases, resume requirements, verify command, view report schema, digest formulas
- forbidden_instruction_leaks: exact module layout, pin-before-apply call recipe, rank lookup algorithm location, tip-vs-body patch site
- category_specific_hardness_bar: seal publish, watermark selection, and view pin must coordinate with durable resume state
- category_specific_verifier_risks: flaky sleeps, single-trace assertions, serialization shortcuts
- coverage_role: adds software-engineering constrained-build coverage for MVCC visibility under overlap

### difficulty_mechanism_plan

- mechanisms: stateful_multi_step_dependencies, buried_local_constraints, false_green_intermediate_states, cross_file_cross_format_invariants
- adversarial_layers_count: 4
- fairness_guardrails: visibility rules and digests disclosed inline; fixtures locally inspectable
- mechanism: stateful_multi_step_dependencies
  placement: view open must pin watermark before sealed rows apply
  why_model_misses_it: models apply sealed rows as soon as seal completes
  fairness_guardrail: instruction states pin-before-apply outcome without naming modules
- mechanism: buried_local_constraints
  placement: overlapping barrier ranks live in late_map.tsv
  why_model_misses_it: agents break ties by wall clock
  fairness_guardrail: late_map.tsv is local; precedence rule disclosed
- mechanism: false_green_intermediate_states
  placement: single-writer paths pass while overlap ladder digests flip
  why_model_misses_it: agents stop after single-writer checks
  fairness_guardrail: tests require ab/ba overlap lanes
- mechanism: cross_file_cross_format_invariants
  placement: journal rows, mark tables, and view JSON must bind one mark id
  why_model_misses_it: narrow view filter leaves seal publishing early
  fairness_guardrail: public schema names compared fields

### calibration_plan

- oracle_runs: 3
- no_op_runs: 3
- target_agent_runs: 5
- comparator_agent_runs: 5
- human_sanity: systems engineer designs three modules against local fixtures
- shortcut_audit: hardcoded view_report.json, wall-clock overlap, tip-only resume, one-function visibility cheat
- ablation_plan: remove pin, rank, or rehydrate layer and expect easier passes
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
- sidecar_or_protocol_notes: overlap and resume fixtures bundled locally; no runtime network

### satisfiability_risk

- rc2_planned_name_risk: low; opaque stage paths and test_inv_q names
- gx9_contract_risk: low; digests derived from disclosed formula
- cr1_symbol_frontier_risk: low; preassigned opaque Ruby symbols
- hidden_contract_risk: low; visibility rules and digests inline

### actionability_plan

- verifier_command_visible: /app/environment/tools/run_check --scenario case-q1 --orders ab,ba --resume 1
- source_fix_intent_visible: implement Ruby sources under /app/environment so pipeline regenerates /app/output/view_report.json
- generated_output_rule_visible: view_report.json with visible_ids and view_digest per lane
- exact_formula_home: instruction.md inline SHA-256 view digest and overlap rank rule
- schema_home: instruction.md and output_contract.toml structured_outputs.view_report

### waiver_plan

- waivers_expected: false
- waiver_rationale: domain vocabulary in instruction only; fix symbols opaque

### reference_pattern

- justification_if_none: No promoted reference covers Ruby MVCC intent seal with overlapping barrier watermarks and resume.

### realism_source

- source_type: real_system
- evidence_basis: MVCC store design pattern requiring sealed write intents behind barrier watermarks for snapshot isolation
- upstream_or_synthetic_rationale: Minimized from realistic internal KV visibility workflows without proprietary schema names
- minimization_preserves: pin-before-apply, rank-based overlap, sealed-unapplied resume
- synthetic_exception_review: not required for real-system source

### Failure topology
A Ruby store must honor snapshot reads against a write-intent journal. Readers keep seeing commits that should still sit behind the snapshot barrier, and some resumes lose intents that were sealed but not applied. Separate writers look fine until two barriers overlap and the visibility set flips. Intent seal, barrier watermark, and snapshot reader need one visibility rule across resume.

Hardness is design search across three surfaces under disclosed constraints: seal publish bound to marks, overlap rank selection, and view pin that excludes sealed-unapplied rows. Resume performs journal recovery of sealed-unapplied body rows and state recovery across the barrier ladder; the three surfaces are a cross-module coordination problem, not a single-file filter.

### Environment shape
Userspace Ruby MVCC harness. `stage_w/` hosts seal publish and mark maps. `stage_b/` hosts overlap rank selection, harness, and rank tables. `stage_v/` hosts view pin helpers. `tools/` exposes public CLI and digest helper. `fixtures/case_q1/` bundles overlap and sealed-unapplied rows. `contracts/` and `docs/` carry public report contract and a stale wall-clock decoy README.

### Required artifacts
Step 2b creates instruction.md (constraint-complete), task.toml, output_contract.toml, Dockerfile with tmux/asciinema/pytest/ruby, test.sh, test_outputs.py (8 tests), solve.sh, construction_manifest.json, and 24+ environment files including stubs the agent must flesh out. Milestone layout forbidden. allow_internet=false.

### Test plan
- test_inv_q01: sealed-unapplied rows absent from visible_ids on ab lane
- test_inv_q02: ab and ba view_digest match
- test_inv_q03: ab and ba visible_ids sets match
- test_inv_q04: overlapping barriers pick higher rank mark_id from late_map
- test_inv_q05: wall-clock decoy order does not change mark_id
- test_inv_q06: resume lane retains sealed-unapplied pending rows from journal body
- test_inv_q07: view_report.json matches public schema types
- test_inv_q08: second identical verify run yields identical digests

### Drafting guardrails
Instruction is constraint-complete on rules and digests, not a module recipe. Do not name reconcile_b, apply_step_c, commit_phase_d, or fix paths. Tests use test_inv_q01..q08 only. Decoys exist for diagnostics but are not oracle targets. Oracle must implement three Ruby files with 30+ LOC substantive logic. Keep expectations in test code, not environment goldens.

### Triviality Ledger
- One-function visible-set filter passes single-writer checks but fails q04 when overlap ranks are ignored.
- Wall-clock barrier pick passes local smoke but fails q05 against late_map ranks.
- Tip-only resume offset passes empty pending cases but fails q06 when sealed-unapplied body rows exist.

### Per-gate Pitfall Inventory
- RC6: constraint-complete (not symptoms-only); no algorithm/module recipe leakage
- RC2: opaque stage_w/stage_b/stage_v paths; no intent/journal/snapshot/barrier path tokens
- RC7/GX3: oracle substantive Ruby across three roots
- CR1/CR7: manifest symbols only; grep instruction nouns against fix-path tokens
- CR2: flipping-point revert of one root must not flip majority of tests
- GX9: derive pass/fail from disclosed digests not per-row answer recital
- spec_satisfiability: omit stdlib stems like write from code_forbidden_tokens
- Portal-aligned: no agent-writable ground truth; deterministic overlap fixtures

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
- environment/Gemfile
- environment/lib/common.rb
- environment/tools/run_check
- environment/tools/hash_rows.rb
- environment/contracts/view_report.json
- environment/docs/operator_readme.md
- environment/stage_w/config/coord.env
- environment/stage_w/coord/phase_roll.rb
- environment/stage_w/coord/legacy_roll.rb
- environment/stage_w/tables/side_map.tsv
- environment/stage_b/config/link.env
- environment/stage_b/link/order_pass.rb
- environment/stage_b/link/probe_order.rb
- environment/stage_b/harness/run_sequence.rb
- environment/stage_b/scenarios/case_q1.env
- environment/stage_b/tables/late_map.tsv
- environment/stage_v/config/filter.env
- environment/stage_v/filter/pair_tie.rb
- environment/stage_v/filter/archive_scan.rb
- environment/stage_a/index/node_pairs.tsv
- environment/stage_u/templates/base.unit
- environment/cmd/exec/main.rb
- environment/fixtures/case_q1/arm_a.state
- environment/fixtures/case_q1/late_rows.tsv

### Construction manifest (BLOCKING — Step 2b must follow this verbatim)

#### symbol_table

```
- path: environment/stage_w/coord/phase_roll.rb
  symbol: reconcile_b
  kind: function
  signature: def reconcile_b(row, mark_id)
  purpose: Publishes sealed rows bound to mark_id.

- path: environment/stage_b/link/order_pass.rb
  symbol: apply_step_c
  kind: function
  signature: def apply_step_c(open_ids, ranks)
  purpose: Selects active mark under overlap ranks.

- path: environment/stage_v/filter/pair_tie.rb
  symbol: commit_phase_d
  kind: function
  signature: def commit_phase_d(view, mark_id, pending)
  purpose: Builds visible set pinned to mark_id.
```

#### flipping_point_contract

```
locations:
  - id: A
    path: environment/stage_w/coord/phase_roll.rb
    controls_tests: [test_inv_q01, test_inv_q04, test_inv_q06]
  - id: B
    path: environment/stage_b/link/order_pass.rb
    controls_tests: [test_inv_q03, test_inv_q05]
  - id: C
    path: environment/stage_v/filter/pair_tie.rb
    controls_tests: [test_inv_q02, test_inv_q07, test_inv_q08]
no_single_location_flips_majority: true
concentration_cap: 0.5
```

#### decoy_manifest

```
- path: environment/stage_w/coord/legacy_roll.rb
  kind: helper
  rhymes_with: reconcile_b
  non_fix_purpose: Deprecated publish that ignores mark binding.

- path: environment/stage_b/link/probe_order.rb
  kind: helper
  rhymes_with: apply_step_c
  non_fix_purpose: Read-only overlap inspector for diagnostics.

- path: environment/stage_v/filter/archive_scan.rb
  kind: helper
  rhymes_with: commit_phase_d
  non_fix_purpose: Scans archived views without pin logic.
```

#### code_forbidden_tokens

```
code_forbidden_tokens: [snapshot, reads, intent, journal, readers, commits, barrier, resumes, intents, sealed, applied, writers, visibility, seal, watermark, reader, store, overlap, resume]
```
