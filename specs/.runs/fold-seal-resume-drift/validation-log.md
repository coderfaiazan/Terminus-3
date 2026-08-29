# Validation Log: fold-seal-resume-drift

## Attempt 1
- Derived score: 10 FAILs, 0 WARNs
- Evidence: specs/.runs/fold-seal-resume-drift/attempt-1-evidence.json
- Evidence errors:
  - platform_files is missing required platform path(s): construction_manifest.json, solution/solve.sh, tests/test_outputs.py
  - hardness_axes is missing required ids: discover, synthesize, diagnose_or_design, navigate_coupling, reason_beyond_training.
  - hardness_axes contains unexpected ids: H1, H2, H3, H4, H5.
  - anti_trivialization_checks is missing required ids: disclosure_collapse, hidden_instance, single_artifact_repair, generalization, prompt_honesty, cheating_vs_difficulty, mechanical_fix_filter, localized_fix, oracle_locality, small_declarative_cluster, grep_collapse, pre_factored_helper, recipe_discount, security_aura_discount, orthogonal_checklist, harness_discount, one_pass_solvability, hard_only_gate, discovery_budget_test, instruction_specificity_test, topology_distribution_test.
  - anti_trivialization_checks contains unexpected ids: AT1, AT2, AT3, AT4, AT5, AT6, AT7, AT8, AT9, AT10, AT11, AT12, AT13, AT14, AT15, AT16, AT17, AT18, AT19, AT20, AT21.
  - rubric_axes is missing required ids: verifiable, well_specified, solvable, difficult, interesting, outcome_verified.
  - rubric_axes contains unexpected ids: R1, R2, R3, R4, R5, R6.
  - naming_pass.instruction_nouns_extracted disagrees with construction_manifest.code_forbidden_tokens (extra in nouns: ['checkpoint resume', 'embedding cache', 'fold seal', 'holdout pin', 'metric aggregator', 'offline trainer', 'training fold']; extra in tokens: ['cache_epoch', 'embedding_cache', 'fold_seal', 'holdout_pin', 'metric_aggregator', 'resume_state']).
  - naming_pass.concentration_math disagrees with computed values: total_tests supplied=3 computed=6; location 'resume_state' test_count supplied=1 computed=2; location 'resume_state' ratio supplied=0.3333 computed=0.333333; location 'embedding_cache' test_count supplied=1 computed=2; location 'embedding_cache' ratio supplied=0.3333 computed=0.333333; location 'metric_aggregation' test_count supplied=1 computed=2; location 'metric_aggregation' ratio supplied=0.3333 computed=0.333333
  - calibration_plan.shortcut_audit must be a non-empty string.
- Blocking evidence failures:
  - platform_files is missing required platform path(s): construction_manifest.json, solution/solve.sh, tests/test_outputs.py
  - hardness_axes is missing required ids: discover, synthesize, diagnose_or_design, navigate_coupling, reason_beyond_training.
  - hardness_axes contains unexpected ids: H1, H2, H3, H4, H5.
  - anti_trivialization_checks is missing required ids: disclosure_collapse, hidden_instance, single_artifact_repair, generalization, prompt_honesty, cheating_vs_difficulty, mechanical_fix_filter, localized_fix, oracle_locality, small_declarative_cluster, grep_collapse, pre_factored_helper, recipe_discount, security_aura_discount, orthogonal_checklist, harness_discount, one_pass_solvability, hard_only_gate, discovery_budget_test, instruction_specificity_test, topology_distribution_test.
  - anti_trivialization_checks contains unexpected ids: AT1, AT2, AT3, AT4, AT5, AT6, AT7, AT8, AT9, AT10, AT11, AT12, AT13, AT14, AT15, AT16, AT17, AT18, AT19, AT20, AT21.
  - rubric_axes is missing required ids: verifiable, well_specified, solvable, difficult, interesting, outcome_verified.
  - rubric_axes contains unexpected ids: R1, R2, R3, R4, R5, R6.
  - naming_pass.instruction_nouns_extracted disagrees with construction_manifest.code_forbidden_tokens (extra in nouns: ['checkpoint resume', 'embedding cache', 'fold seal', 'holdout pin', 'metric aggregator', 'offline trainer', 'training fold']; extra in tokens: ['cache_epoch', 'embedding_cache', 'fold_seal', 'holdout_pin', 'metric_aggregator', 'resume_state']).
  - naming_pass.concentration_math disagrees with computed values: total_tests supplied=3 computed=6; location 'resume_state' test_count supplied=1 computed=2; location 'resume_state' ratio supplied=0.3333 computed=0.333333; location 'embedding_cache' test_count supplied=1 computed=2; location 'embedding_cache' ratio supplied=0.3333 computed=0.333333; location 'metric_aggregation' test_count supplied=1 computed=2; location 'metric_aggregation' ratio supplied=0.3333 computed=0.333333
  - calibration_plan.shortcut_audit must be a non-empty string.

## Attempt 2
- Derived score: 10 FAILs, 0 WARNs
- Evidence: specs/.runs/fold-seal-resume-drift/attempt-2-evidence.json
- Evidence errors:
  - platform_files is missing required platform path(s): construction_manifest.json, solution/solve.sh, tests/test_outputs.py
  - hardness_axes is missing required ids: discover, synthesize, diagnose_or_design, navigate_coupling, reason_beyond_training.
  - hardness_axes contains unexpected ids: H1, H2, H3, H4, H5.
  - anti_trivialization_checks is missing required ids: disclosure_collapse, hidden_instance, single_artifact_repair, generalization, prompt_honesty, cheating_vs_difficulty, mechanical_fix_filter, localized_fix, oracle_locality, small_declarative_cluster, grep_collapse, pre_factored_helper, recipe_discount, security_aura_discount, orthogonal_checklist, harness_discount, one_pass_solvability, hard_only_gate, discovery_budget_test, instruction_specificity_test, topology_distribution_test.
  - anti_trivialization_checks contains unexpected ids: AT1, AT2, AT3, AT4, AT5, AT6, AT7, AT8, AT9, AT10, AT11, AT12, AT13, AT14, AT15, AT16, AT17, AT18, AT19, AT20, AT21.
  - rubric_axes is missing required ids: verifiable, well_specified, solvable, difficult, interesting, outcome_verified.
  - rubric_axes contains unexpected ids: R1, R2, R3, R4, R5, R6.
  - naming_pass.instruction_nouns_extracted disagrees with construction_manifest.code_forbidden_tokens (extra in nouns: ['checkpoint resume', 'embedding cache', 'fold seal', 'holdout pin', 'metric aggregator', 'offline trainer', 'training fold']; extra in tokens: ['cache_epoch', 'embedding_cache', 'fold_seal', 'holdout_pin', 'metric_aggregator', 'resume_state']).
  - naming_pass.concentration_math disagrees with computed values: total_tests supplied=3 computed=6; location 'resume_state' test_count supplied=1 computed=2; location 'resume_state' ratio supplied=0.3333 computed=0.333333; location 'embedding_cache' test_count supplied=1 computed=2; location 'embedding_cache' ratio supplied=0.3333 computed=0.333333; location 'metric_aggregation' test_count supplied=1 computed=2; location 'metric_aggregation' ratio supplied=0.3333 computed=0.333333
  - calibration_plan.shortcut_audit must be a non-empty string.
- Blocking evidence failures:
  - platform_files is missing required platform path(s): construction_manifest.json, solution/solve.sh, tests/test_outputs.py
  - hardness_axes is missing required ids: discover, synthesize, diagnose_or_design, navigate_coupling, reason_beyond_training.
  - hardness_axes contains unexpected ids: H1, H2, H3, H4, H5.
  - anti_trivialization_checks is missing required ids: disclosure_collapse, hidden_instance, single_artifact_repair, generalization, prompt_honesty, cheating_vs_difficulty, mechanical_fix_filter, localized_fix, oracle_locality, small_declarative_cluster, grep_collapse, pre_factored_helper, recipe_discount, security_aura_discount, orthogonal_checklist, harness_discount, one_pass_solvability, hard_only_gate, discovery_budget_test, instruction_specificity_test, topology_distribution_test.
  - anti_trivialization_checks contains unexpected ids: AT1, AT2, AT3, AT4, AT5, AT6, AT7, AT8, AT9, AT10, AT11, AT12, AT13, AT14, AT15, AT16, AT17, AT18, AT19, AT20, AT21.
  - rubric_axes is missing required ids: verifiable, well_specified, solvable, difficult, interesting, outcome_verified.
  - rubric_axes contains unexpected ids: R1, R2, R3, R4, R5, R6.
  - naming_pass.instruction_nouns_extracted disagrees with construction_manifest.code_forbidden_tokens (extra in nouns: ['checkpoint resume', 'embedding cache', 'fold seal', 'holdout pin', 'metric aggregator', 'offline trainer', 'training fold']; extra in tokens: ['cache_epoch', 'embedding_cache', 'fold_seal', 'holdout_pin', 'metric_aggregator', 'resume_state']).
  - naming_pass.concentration_math disagrees with computed values: total_tests supplied=3 computed=6; location 'resume_state' test_count supplied=1 computed=2; location 'resume_state' ratio supplied=0.3333 computed=0.333333; location 'embedding_cache' test_count supplied=1 computed=2; location 'embedding_cache' ratio supplied=0.3333 computed=0.333333; location 'metric_aggregation' test_count supplied=1 computed=2; location 'metric_aggregation' ratio supplied=0.3333 computed=0.333333
  - calibration_plan.shortcut_audit must be a non-empty string.

## Attempt 3
- Derived score: 2 FAILs, 0 WARNs
- Evidence: specs/.runs/fold-seal-resume-drift/attempt-3-evidence.json
- Evidence errors:
  - test name 'resume_keeps_current_fold_seal' contains forbidden instruction noun 'fold_seal'.
  - test name 'cache_epoch_invalidates_old_fold_rows' contains forbidden instruction noun 'cache_epoch'.
- Blocking evidence failures:
  - test name 'resume_keeps_current_fold_seal' contains forbidden instruction noun 'fold_seal'.
  - test name 'cache_epoch_invalidates_old_fold_rows' contains forbidden instruction noun 'cache_epoch'.

## Attempt 4
- Derived score: 2 FAILs, 0 WARNs
- Evidence: specs/.runs/fold-seal-resume-drift/attempt-4-evidence.json
- Evidence errors:
  - test name 'resume_keeps_current_fold_seal' contains forbidden instruction noun 'fold_seal'.
  - test name 'cache_epoch_invalidates_old_fold_rows' contains forbidden instruction noun 'cache_epoch'.
- Blocking evidence failures:
  - test name 'resume_keeps_current_fold_seal' contains forbidden instruction noun 'fold_seal'.
  - test name 'cache_epoch_invalidates_old_fold_rows' contains forbidden instruction noun 'cache_epoch'.

## Attempt 5
- Derived score: 0 FAILs, 0 WARNs
- Evidence: specs/.runs/fold-seal-resume-drift/attempt-5-evidence.json

