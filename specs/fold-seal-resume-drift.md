### Decision
GO — Attempt 1. Rust offline trainer drift bug with stale training-cycle reuse, cached-row overlap, and resumed scoring mismatch.

### Metadata
- version: 2
- Task name: cycle-ledger-drift
- Title: Ledger Drift
- Category: machine-learning
- Task shape: repair_existing_system
- Languages: ["rust"]
- Difficulty: hard
- Codebase size: small
- Subcategories: []
- Tags: ["rust", "machine-learning", "cross-validation", "holdout", "embedding-cache", "checkpoint-cycle", "ledger-drift"]
- Milestones: 0

## Authoring Brief
Repair the offline Rust trainer under /app/environment so that a resumed run agrees with a fresh run. The failure appears only after checkpoint restore: the active cycle marker is reused from an older cycle while the embedding cache still contains rows from that stale cycle, and the holdout record continues to reference older sample membership. Fresh execution looks healthy, but resumed scoring leaks stale rows into evaluation and changes the reported metric digest.

### Triviality Ledger
- The public prompt is symptoms-only and does not name the stale training-cycle marker, cache invalidation policy, or holdout record logic.
- The issue is not a one-file or one-table repair; it spans checkpoint save/load, embedding cache validity, and metric aggregation.
- The fix must keep the cycle marker, cache epoch, and holdout membership aligned for both fresh and resumed runs, so there is no single obvious recipe to paste.
- The task stays hard because the correct invariant is distributed across runtime data, not a single constant or literal.

### Per-gate Pitfall Inventory
- Instruction given to the solver must state the public symptom and output contract without revealing the underlying stale-resume logic.
- The verifier must compare fresh and resumed score digests and holdout membership; a one-sided fresh-run test would be too weak.
- The message must not suggest a single obvious patch location such as a named cycle-tracking file or explicit cache helper.
- Multiple move orders are possible, but the holdout record, cache, and checkpoint data must be reconciled together or the verifier fails.

### Initial Draft Commitments
- Use a Rust trainer layout under /app/environment with checkpoint data, embedding cache, and metric evaluation in separate but coupled modules.
- Keep the public instruction realistic and symptoms-only while disclosing the verifier command and output contract.
- Put the stale training-cycle data in a persisted checkpoint path and leave the actual fix frontier at the restore logic, cache invalidation, and metric aggregation layers.
- Ensure the verifier compares fresh and resumed runs with a shared digest or sample-count invariant so the bug cannot be solved by a fresh-only patch.

### Public contract
Fix the Rust trainer under /app/environment and regenerate /app/output/run_report.json.

Run:

```bash
/app/environment/tools/run_check --scenario fold_case --modes fresh,resume
```

Report shape:

```json
{
  "case_id": "fold_case",
  "modes": [
    {
      "mode_id": "fresh",
      "fold_id": "<string>",
      "holdout_count": 0,
      "embedding_epoch": 0,
      "score_digest": "<64-char lowercase hex>"
    },
    {
      "mode_id": "resume",
      "fold_id": "<string>",
      "holdout_count": 0,
      "embedding_epoch": 0,
      "score_digest": "<64-char lowercase hex>"
    }
  ],
  "pair_digest": "<64-char lowercase hex>"
}
```

Rules tested inline:
- Both mode entries must appear as fresh and resume.
- The fresh and resumed fold ids must match the current training fold.
- The holdout count for both runs must be identical.
- The embedding epoch must match the current active fold seal for both runs.
- score_digest must match across fresh and resumed modes.
- pair_digest is the lowercase hex SHA-256 of fresh_score_digest + ";" + resume_score_digest.
- The verifier rebuilds sources before reading the report; a stale build is not accepted.

Do not hand-write the JSON.

### platform_files
- path: task.toml
  role: metadata; allow_internet = false; difficulty = hard; milestone_count = 0
- path: instruction.md
  role: symptoms-only public prompt with inline invariant rules
- path: output_contract.toml
  role: local structured output declaration
- path: tests/test.sh
  role: offline verifier entrypoint with preinstalled Rust toolchain and test runner
- path: tests/test_outputs.py
  role: verification cases covering fresh/resume agreement and stale cache detection
- path: solution/solve.sh
  role: oracle patching the stale resume state and cache invalidation path
- path: environment/Dockerfile
  role: pinned Rust base, tmux, asciinema, and verifier dependencies baked into the image
- path: construction_manifest.json
  role: internal authoring artifact for symbol and patch-frontier tracking

### task_files
- path: environment/src/checkpoints/restore.rs
  role: restore logic for persisted checkpoint data and sample membership
- path: environment/src/checkpoints/mod.rs
  role: checkpoint module declarations and non-fix scaffold wiring
- path: environment/src/runtime/epoch_tracker.rs
  role: active cycle tracker for the live run
- path: environment/src/runtime/partition_tracker.rs
  role: holdout membership bookkeeping
- path: environment/src/features/embed_cache.rs
  role: cache invalidation and epoch validity checks
- path: environment/src/features/mod.rs
  role: feature module declarations and non-fix scaffold wiring
- path: environment/src/eval/finalizer.rs
  role: metric aggregation and score digest generation
- path: environment/src/eval/mod.rs
  role: evaluation module declarations and non-fix scaffold wiring
- path: environment/src/features/key_ring.rs
  role: cache key generation for embedding rows
- path: environment/src/eval/score_board.rs
  role: score path and digest calculation
- path: environment/src/checkpoints/archive.rs
  role: checkpoint persistence path with stale transport writes
- path: environment/src/runtime/legacy_epoch.rs
  role: decoy tracker helper that is not on the fix frontier
- path: environment/src/features/embed_probe.rs
  role: probe scaffold for stale embedding rows
- path: environment/tools/run_check
  role: public verifier entrypoint
- path: environment/tools/hash_rows.rs
  role: digest helper for final output
- path: environment/contracts/run_report.json
  role: public JSON contract reference
- path: environment/fixtures/case_case/baseline_snapshot.json
  role: baseline snapshot fixture
- path: environment/fixtures/case_case/recovery_snapshot.json
  role: replayed checkpoint fixture
- path: environment/fixtures/case_case/vector_rows.json
  role: stale embedding rows from an older cycle
- path: environment/fixtures/case_case/sample_membership.json
  role: holdout membership reference for score agreement
- path: environment/GitHubActions.md
  role: decoy documentation for CI workflow realism

### fix_frontier
- count: 3
- distribution: resume state, embedding cache, metric aggregation
- naming_policy: opaque internal names only; no direct bug labels in public prompt
- forbidden_stems: ["fold_seal", "holdout_pin", "embedding_cache", "resume_state", "metric_aggregator", "cache_epoch"]
- helpers_policy: decoy helpers and registry modules may exist only as neighboring scaffolds; all required repair work remains in the declared frontier and any supporting modules are explicitly enumerated as non-fix scaffolds
- symbol_thin_preferred: true

### symbol_table
- path: environment/src/checkpoints/restore.rs
  symbol: rebuild_state
  kind: function
- path: environment/src/features/embed_cache.rs
  symbol: select_rows
  kind: function
- path: environment/src/eval/finalizer.rs
  symbol: fold_scores
  kind: function

### flipping_point_contract
- locations:
  - id: A
    path: environment/src/checkpoints/restore.rs
    controls_tests: [case_a_contract, case_b_replay]
  - id: B
    path: environment/src/features/embed_cache.rs
    controls_tests: [case_c_agreement, case_d_exclusion]
  - id: C
    path: environment/src/eval/finalizer.rs
    controls_tests: [case_e_agreement, case_f_derivation]
- no_single_location_flips_majority: true
- concentration_cap: 0.5

### contract_surface
- boolean_fields_max: 0
- direct_boolean_assertions_max: 0
- preferred_assertion_styles: ["digest equality", "holdout_count agreement", "epoch consistency checks"]
- forbidden_assertion_styles: ["boolean answer keys", "scenario truth table assertions"]

### task_shape
- type: repair_existing_system
- instruction_framing: symptoms-only
- hardness_source: checkpoint resume bug with stale fold state, cache invalidation, and holdout metric mismatch
- collapse_risk: a single stale cache or one fold-field change appears plausible but fails the end-to-end resume invariant

### category_profile
- challenge_family: ml_state_resume_integrity
- bug_family: checkpoint resume and fold cache drift
- profile_name: ml_adversarial_robustness
- allowed_instruction_disclosures: ["symptoms", "verify command", "fresh vs resume agreement rule", "score and digest requirements", "output schema"]
- forbidden_instruction_leaks: ["stale fold seal logic", "embedding cache invalidation algorithm", "holdout pin reconciliation path", "exact metric aggregator file names"]
- category_specific_hardness_bar: The model must reconcile checkpoint state, embedding cache validity, and holdout membership under resumed training.
- category_specific_verifier_risks: ["hardcoded golden digest", "single-stage cache fix", "fresh-run-only pass"]
- coverage_role: adds machine-learning coverage for resumed fold auditing and state alignment

### satisfiability_risk
- rc2_planned_name_risk: low
- gx9_contract_risk: low
- cr1_symbol_frontier_risk: low
- hidden_contract_risk: low

### actionability_plan
- verifier_command_visible: /app/environment/tools/run_check --scenario fold_case --modes fresh,resume
- source_fix_intent_visible: repair the Rust trainer under /app/environment so fresh and resumed evaluation agree on fold seal, cache epoch, and holdout pin state
- generated_output_rule_visible: run_report.json must include fresh and resume mode digests and a pair digest computed from those values
- exact_formula_home: instruction.md inline digest and count formulas
- schema_home: instruction.md and output_contract.toml

### waiver_plan
- waivers_expected: false
- waiver_rationale: the prompt is honest, symptoms-only, and avoids naming the repair recipe

### reference_pattern
- justification_if_none: No promoted reference covers stale fold-seal state and embedding-cache epoch drift during checkpoint resume in a Rust ML trainer.

### realism_source
- source_type: real_bug
- evidence_basis: Common offline-training issue where stale fold seals and embedding cache epochs survive checkpoint resume and contaminate holdout metrics.
- upstream_or_synthetic_rationale: Minimized from a realistic machine-learning state bug without using proprietary code or model names.
- minimization_preserves: ["stale fold watermark", "embedding cache epoch mismatch", "holdout pin skew after resume"]
- synthetic_exception_review: not required for real-bug source

### difficulty_mechanism_plan
- mechanisms: ["stateful_multi_step_dependencies", "buried_local_constraints", "false_green_intermediate_states", "cross_file_cross_format_invariants"]
- adversarial_layers_count: 4
- fairness_guardrails: The public prompt states the observed symptoms and the digest rules, but not the resume-state fix; fixtures remain inspectable locally.
- mechanism: stateful_multi_step_dependencies
  placement: checkpoint resume must refresh the active fold watermark before scoring resumed holdout rows
  why_model_misses_it: the stale fold seal survives resume and reappears in scoring, so a single-path patch looks green
  fairness_guardrail: the verifier compares fresh and resumed score digests and holdout counts
- mechanism: buried_local_constraints
  placement: embedded cache rows are keyed by fold epoch and stay valid when the loader replays stale state
  why_model_misses_it: the real problem is hidden in cache lifetime logic, not in the scoring routine itself
  fairness_guardrail: the public prompt names the requirement that epoch and count agree across both modes
- mechanism: false_green_intermediate_states
  placement: the live trainer appears healthy until resumed holdout scoring is compared with a fresh run
  why_model_misses_it: a fix that only corrects the live path still leaves resumed state stale
  fairness_guardrail: tests require both fresh and resume modes and compare their digests
- mechanism: cross_file_cross_format_invariants
  placement: checkpoint state, cache validity, and holdout membership must agree on the active fold state
  why_model_misses_it: changing one layer alone produces a model that looks valid in isolation but fails the end-to-end contract
  fairness_guardrail: the report schema records epoch, fold id, holdout count, and digest values for both modes

### calibration_plan
- oracle_runs: 3
- no_op_runs: 3
- target_agent_runs: 5
- comparator_agent_runs: 5
- human_sanity: an ML engineer traces resume state, cache invalidation, and metric logic with local fixtures only
- shortcut_audit: hardcoded report file, stale cache-only toggle, fresh-run-only verifier
- ablation_plan: remove the fold seal reset or cache invalidation and expect the resumed mode to fail; remove the holdout pin sync and expect mismatched counts
- pass_rate_target:
  hard_max_pct: 20
  too_easy_threshold_pct: 80
  basis: Part E worst-model accuracy
- verifier_offline: true
- post_upload_difficulty: empirical label assigned after platform agent cycles

### verifier_scoring_plan
- metrics:
  - metric: functional_correctness
    weight: 0.45
    criterion: fresh and resumed runs satisfy the fold, embed epoch, and holdout consistency contract
  - metric: hidden_invariants
    weight: 0.25
    criterion: stale resume state and cache rows do not survive into the final metrics
  - metric: state_hygiene
    weight: 0.15
    criterion: checkpoint and cache state remain consistent across recovery and scoring
  - metric: interface_correctness
    weight: 0.10
    criterion: the output report shape and digests match the public schema
  - metric: deliverable_completeness
    weight: 0.05
    criterion: the report is rebuilt and regenerated by the verifier
- overall_threshold: 0.999
- reward_output: reward.txt
- binary_threshold_rule: reward.txt is 1 only when all verifier cases pass

### subtype_milestone_plan
- subcategories: []
- milestone_count: 0
- sequential_dependency: n/a for single-step layout
- local_only_data: true
- sidecar_or_protocol_notes: resume state, cache fixtures, and metric inputs remain local to the offline trainer scenario
