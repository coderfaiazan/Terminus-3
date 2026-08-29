### Decision
GO — Attempt 2. Java turn-based match engine repair with pause token, turn seal, and spectator digest commit-order coupling under disconnect and mid-pause restore.

### Metadata
- version: 2
- Task name: match-pause-spectator-digest
- Title: Pause Seal Align
- Category: games
- Task shape: repair_existing_system
- Languages: ["java"]
- Difficulty: hard
- Codebase size: small
- Subcategories: []
- Tags: ["java", "games", "match-clock", "pause-resume", "spectator-replay", "turn-seal"]
- Milestones: 0

## Authoring Brief
Repair the bundled turn-based match engine under `/app/environment` so live play, disconnect pause, and spectator replay agree. Symptoms: when a player disconnects the match clock pauses but spectator feeds keep advancing on the old turn seal; saves taken during a pause restore with the wrong clock token; replay of the same match disagrees with live play. Pause tokens, turn seals, and spectator digests need one commit order. Domain anchors: game engine simulation state, gameplay turn rules, save/load mid-turn, scoring/replay consistency, spectator feed contracts.

### Public contract
Fix Java sources under `/app/environment` so the normal verify pipeline regenerates `/app/output/play_report.json` after rebuild.

Run:

```bash
/app/environment/tools/run_check --scenario case-q1 --modes live,pause,restore
```

Report shape:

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
    {
      "lane_id": "pause",
      "clock_token": "<string>",
      "turn_seal": "<string>",
      "spectator_digest": "<64-char lowercase hex>",
      "epoch_id": "<string>"
    },
    {
      "lane_id": "restore",
      "clock_token": "<string>",
      "turn_seal": "<string>",
      "spectator_digest": "<64-char lowercase hex>",
      "epoch_id": "<string>"
    }
  ]
}
```

Acceptance (tested):
- For every lane, `clock_token`, `turn_seal`, and `spectator_digest` must bind the same `epoch_id`.
- Lane `pause` must not advance `spectator_digest` on wall clock while the match clock is paused; digest must match the sealed epoch held at pause entry.
- Lane `restore` (mid-pause save then load) must restore the pre-pause `clock_token`, not a post-seal spectator tip.
- Lanes `live` and `restore` after a clean reconnect path must agree on sorted `(turn_seal, clock_token)` pairs and on `spectator_digest`.
- `spectator_digest` is lowercase hex SHA-256 of sorted `seat:seal:token` triples joined by `;`.
- Rebuild classes before verify; do not hand-write the JSON.

Do not name fix packages or patch recipes in the public prompt.

### platform_files

- path: task.toml
  role: metadata; `[environment] allow_internet = false`
- path: instruction.md
  role: symptoms-only public brief
- path: output_contract.toml
  role: local structured output declaration
- path: tests/test.sh
  role: offline verifier entrypoint; preinstalled pytest only
- path: tests/test_outputs.py
  role: eight neutral pytest cases; expectations embedded in tests
- path: solution/solve.sh
  role: oracle implementing three Java fix roots
- path: environment/Dockerfile
  role: JDK toolchain with tmux, asciinema, pytest baked in
- path: construction_manifest.json
  role: local authoring artifact (zip-banned)

### task_files

- path: environment/stage_a/coord/phase_roll.java
  role: pause token writer on fix path
- path: environment/stage_a/coord/legacy_roll.java
  role: decoy wall-clock helper
- path: environment/stage_b/link/order_pass.java
  role: turn seal committer on fix path
- path: environment/stage_b/link/probe_order.java
  role: decoy seal probe
- path: environment/stage_c/filter/pair_tie.java
  role: spectator export on fix path
- path: environment/stage_c/filter/archive_scan.java
  role: decoy archive dump
- path: environment/stage_a/tables/side_map.tsv
  role: epoch mapping fixtures
- path: environment/stage_b/tables/late_map.tsv
  role: disconnect order fixtures
- path: environment/stage_b/harness/run_sequence.java
  role: disconnect and restore driver
- path: environment/tools/run_check
  role: public CLI wrapper
- path: environment/tools/hash_rows.java
  role: digest helper
- path: environment/contracts/play_report.json
  role: public JSON contract
- path: environment/docs/operator_readme.md
  role: stale policy wording decoy
- path: environment/lib/Common.java
  role: shared helpers
- path: environment/fixtures/case_q1/arm_a.state
  role: disconnect ladder fixtures
- path: environment/fixtures/case_q1/arm_b.state
  role: restore ladder fixtures
- path: environment/stage_a/config/coord.env
  role: pause path knobs
- path: environment/stage_b/config/link.env
  role: seal path knobs
- path: environment/stage_c/config/filter.env
  role: export path knobs
- path: environment/cmd/exec/Main.java
  role: verify binary entrypoint

### fix_frontier

- count: 3
- distribution: stage_a/coord, stage_b/link, stage_c/filter
- naming_policy: opaque symbols from construction manifest only
- forbidden_stems: pause, turn, seal, spectator, digest, clock, match, save, replay, disconnect, token, feed, player, board, resume, reconnect, moves, scoring
- helpers_policy: decoy Java helpers may rhyme but stay off fix path
- symbol_thin_preferred: true
- symbols: reconcile_b, apply_step_c, commit_phase_d

### contract_surface

- boolean_fields_max: 0
- direct_boolean_assertions_max: 0
- preferred_assertion_styles: clock token equality, spectator digest equality, schema field checks
- forbidden_assertion_styles: boolean answer keys, scenario truth tables

### task_shape

- type: repair_existing_system
- instruction_framing: symptoms-only
- hardness_source: diagnosis
- collapse_risk: fixing live play only or rewriting one spectator exporter

### category_profile

- challenge_family: match pause seal spectator commit order
- bug_family: match pause seal spectator commit order
- profile_name: concurrency_ordering
- allowed_instruction_disclosures: symptoms, verify command, play report schema, digest formula, disconnect and mid-pause restore cases, scenario id
- forbidden_instruction_leaks: broken package paths, clear-before-export recipe, pause-stack restore patch site, seal wait algorithm location
- category_specific_hardness_bar: at least two concurrent writers plus durable pause restore must coordinate under disclosed ordering invariant
- category_specific_verifier_risks: flaky sleeps, single-trace assertions, serialization shortcuts that hide disconnect skew
- coverage_role: adds games coverage for turn-based match pause, seal, and spectator digest commit-order repair

### difficulty_mechanism_plan

- mechanisms: stateful_multi_step_dependencies, deceptive_but_valid_local_evidence, false_green_intermediate_states, rollback_recovery_requirements, cross_file_cross_format_invariants
- adversarial_layers_count: 5
- fairness_guardrails: digests and schema disclosed inline; fixtures locally inspectable
- mechanism: stateful_multi_step_dependencies
  placement: turn seal and spectator export must wait for pause token clear
  why_model_misses_it: models advance spectator on wall clock while paused
  fairness_guardrail: ordering symptoms disclosed without naming modules
- mechanism: deceptive_but_valid_local_evidence
  placement: single-player turns without disconnect look correct
  why_model_misses_it: agents stop after live-only unit checks
  fairness_guardrail: tests require disconnect pause and restore lanes
- mechanism: false_green_intermediate_states
  placement: pause then resume looks clean until spectator digest is compared
  why_model_misses_it: agents trust resume success logs
  fairness_guardrail: tests compare live vs spectator digests
- mechanism: rollback_recovery_requirements
  placement: mid-pause save must restore pre-pause clock via token stack replay
  why_model_misses_it: agents restore post-seal spectator tip
  fairness_guardrail: restore case named in instruction symptoms
- mechanism: cross_file_cross_format_invariants
  placement: live board JSON and spectator digest must name one pause epoch
  why_model_misses_it: narrow live-play patch leaves digest mismatched
  fairness_guardrail: public schema names compared fields

### calibration_plan

- oracle_runs: 3
- no_op_runs: 3
- target_agent_runs: 5
- comparator_agent_runs: 5
- human_sanity: game-systems engineer reconciles three Java packages against local fixtures
- shortcut_audit: hardcoded play_report.json, live-only fix, wall-clock spectator advance, unrebuilt classes
- ablation_plan: remove pause clear, seal wait, or digest bind and expect easier passes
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
- sidecar_or_protocol_notes: match fixtures bundled locally; no runtime network

### satisfiability_risk

- rc2_planned_name_risk: low; opaque stage paths and test_inv_q names
- gx9_contract_risk: low; digests derived from disclosed formula
- cr1_symbol_frontier_risk: low; preassigned opaque Java symbols
- hidden_contract_risk: low; schema and digests inline in instruction plan

### actionability_plan

- verifier_command_visible: /app/environment/tools/run_check --scenario case-q1 --modes live,pause,restore
- source_fix_intent_visible: fix Java sources under /app/environment so pipeline regenerates /app/output/play_report.json after rebuild
- generated_output_rule_visible: play_report.json with live, pause, restore lanes
- exact_formula_home: instruction.md inline SHA-256 spectator digest and clock-token agreement rules
- schema_home: instruction.md and output_contract.toml structured_outputs.play_report

### waiver_plan

- waivers_expected: false
- waiver_rationale: domain vocabulary in symptoms only; fix symbols opaque

### reference_pattern

- justification_if_none: No promoted reference covers Java turn-based match pause tokens with turn-seal and spectator-digest commit-order coupling under disconnect restore.

### realism_source

- source_type: real_bug
- evidence_basis: Online match-engine postmortem pattern where disconnect pause advanced spectator feeds on a stale turn seal while mid-pause saves restored the wrong clock token
- upstream_or_synthetic_rationale: Minimized from internal turn-based multiplayer incident notes without proprietary title names
- minimization_preserves: pause-before-seal, spectator epoch bind, mid-pause stack restore
- synthetic_exception_review: not required for real-bug source

### Failure topology
A multi-package Java match engine simulates turn-based play with disconnect pause. The pause token writer, turn seal committer, and spectator digest exporter disagree on epoch ordering. During pause the spectator feed advances on the old seal; mid-pause saves restore the wrong clock token; live replay disagrees with spectator digests. The defect spans three surfaces: pause clear, seal wait, and digest bind. Each can look locally correct while disconnect and restore lanes disagree.

### Environment shape
Userspace Java match simulation. `stage_a/` hosts pause token write and side maps. `stage_b/` hosts turn seal pass and disconnect harness. `stage_c/` hosts spectator export and digest helper wiring. `tools/` exposes public CLI. `fixtures/case_q1/` bundles disconnect and restore arms. `contracts/` and `docs/` carry public report contract and stale operator README decoy.

### Required artifacts
Step 2b creates instruction.md, task.toml, output_contract.toml, Dockerfile with tmux/asciinema/pytest/jdk, test.sh, test_outputs.py (8 tests), solve.sh, construction_manifest.json, and 20+ environment files. Milestone layout forbidden. allow_internet=false.

### Test plan
- test_inv_q01: pause lane keeps spectator_digest on pause-entry epoch
- test_inv_q02: live and restore agree on spectator_digest after reconnect
- test_inv_q03: each lane binds clock_token, turn_seal, spectator_digest to one epoch_id
- test_inv_q04: mid-pause restore returns pre-pause clock_token
- test_inv_q05: turn_seal does not commit while pause token row is open
- test_inv_q06: wall-clock advance during pause does not change spectator_digest
- test_inv_q07: play_report.json matches public schema types
- test_inv_q08: second run without code change yields identical digests

### Drafting guardrails
Instruction stays symptoms-only about causes. Do not name reconcile_b, apply_step_c, commit_phase_d, or fix paths. Tests use test_inv_q01..q08 only. Decoys compile and run diagnostics but are not oracle targets. Oracle must patch three Java files with 30+ LOC substantive logic. Disclose digest formulas and schema inline. Voice: casual engineer notes, no em dashes, no emoji.

### Triviality Ledger
- Advancing spectator on wall clock during pause keeps live play green but fails q01 and q06 because digest leaves the pause-entry epoch.
- Fixing live clock only without seal wait passes a single-player smoke but fails q03 and q05 when disconnect leaves an open pause token.
- Restoring from spectator tip after mid-pause save looks like a successful load but fails q04 because clock_token is post-seal.

### Per-gate Pitfall Inventory
- RC6: symptoms-only instruction; inline digests and schema without patch sites
- RC2: opaque stage_a/stage_b/stage_c paths; no forbidden env/bin paths
- RC7/GX3: oracle substantive Java edits across three roots
- CR1/CR7: manifest symbols only; grep instruction nouns against fix-path tokens
- CR2: flipping-point revert of one root must not flip majority of tests
- GX9: derive pass/fail from disclosed digests not per-row answer recital
- GX10: separate accept/reject polarity sentences if any binary fields appear
- spec_satisfiability: code_forbidden_tokens avoid stdlib/generic stems
- Terminus: rebuild-before-verify; no agent-writable ground truth; instruction/verifier tolerance match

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
- environment/contracts/play_report.json
- environment/docs/operator_readme.md
- environment/stage_a/coord/phase_roll.java
- environment/stage_a/coord/legacy_roll.java
- environment/stage_b/link/order_pass.java
- environment/stage_b/link/probe_order.java
- environment/stage_c/filter/pair_tie.java
- environment/stage_c/filter/archive_scan.java
- environment/stage_a/tables/side_map.tsv
- environment/stage_b/tables/late_map.tsv
- environment/stage_b/harness/run_sequence.java
- environment/fixtures/case_q1/arm_a.state
- environment/fixtures/case_q1/arm_b.state
- environment/cmd/exec/Main.java
- environment/stage_a/config/coord.env
- environment/stage_b/config/link.env
- environment/stage_c/config/filter.env
