# Step 1 Task Idea Proposals

Three proposals for platform paste. Paste each block separately. Internal footers are not for the platform form.

Portal note: Browser DevTools MCP could not open pages this session (`browserContext` closed) even though CDP Chrome is reachable on the host with Changelog and Category Status tabs already loaded. Restart Browser DevTools MCP Server after `~/bin/sync-terminus-mcp-cdp-ip.sh`, then re-check live portal. Ideas follow in-repo portal mirror (`docs/PORTAL_ACCEPTANCE_GUIDE.md`, Jun 2026 sync): all 9 categories accepted, net-new milestones blocked, Hard target, category integrity required.

---

# Task Idea Proposal 1

## Task Idea Summary
I am mid rewrite on a turn based match engine. When a player disconnects the match clock pauses but spectator feeds keep advancing on the old turn seal. Saves taken during a pause restore with the worng clock token and replay of the same match disagrees with live play. Pause tokens, turn seals and spectator digests need one commit order.

## Idea Category
Games

## Associated Skills
- turn based match simulation state
- match clock pause and resume
- spectator feed digest export
- save load mid turn consistency
- deterministic replay of paused matches
- multi player disconnect handling
- engine invariant tracing
- Java systems programming

## Task Tags
- java
- games
- match-clock
- pause-resume
- spectator-replay
- turn-seal

<!-- internal footer (not for platform paste)
- seed_id: match-pause-spectator-digest
- task.toml category: games
- Topology: match pause spectator digest
- construction_approach: Create a multi package Java match engine with planted coupling bugs across pause token writer, turn seal committer and spectator digest exporter; solve by diagnosing clock versus seal skew and restoring one commit order so live play, pause resume and spectator replay agree under disconnect cases.
- language_family: Java
- task_shape: repair_existing_system
- advanced_hardness: Replay semantics; Game engine rule coupling under move budgets; Multi-component interaction; State recovery
- difficulty_mechanism_plan:
  1. stateful_multi_step_dependencies — turn seal must wait for pause token clear before spectator export
  2. deceptive_but_valid_local_evidence — single player turns look correct without a disconnect
  3. false_green_intermediate_states — pause then resume looks clean until spectator digest is compared
  4. rollback_recovery_requirements — save mid pause must restore pre pause clock not post seal spectator state
  5. cross_file_cross_format_invariants — live board JSON and spectator digest must name one pause epoch
- predicted failure modes:
  1. Advance spectator digest on wall clock while match clock is paused
  2. Restore saves without replaying the pause token stack
  3. Commit turn seal before pause token clears after reconnect
  4. Fix live play only and leave spectator digest mismatched
-->

---

# Task Idea Proposal 2

## Task Idea Summary
Our offline trainer looked fine until holdout eval reused an older fold seal after a checkpoint resume. Embedding cache rows from a prior fold still scored in the holdout pass. Fold watermarks and the metric aggregator disagreed on which samples were in train. I need fold seals, embedding cache epochs and holdout pins to move together.

## Idea Category
Machine Learning

## Associated Skills
- cross validation fold sealing
- holdout evaluation pins
- embedding cache invalidation
- train holdout parity checks
- checkpoint resume for offline trainers
- metric aggregation under fold shifts
- Rust numeric pipelines
- offline online skew diagnosis

## Task Tags
- rust
- machine-learning
- cross-validation
- holdout
- embedding-cache
- fold-seal

<!-- internal footer (not for platform paste)
- seed_id: fold-holdout-seal-drift
- task.toml category: machine-learning
- Topology: fold holdout seal drift
- construction_approach: Create a Rust offline trainer plus holdout eval harness with planted seal bugs across fold watermark writer, embedding cache epoch and holdout pin; solve by aligning cache invalidation with fold seals so train batches and holdout digests match under disclosed shift cases.
- language_family: Rust
- task_shape: repair_existing_system
- advanced_hardness: ML training/eval coupling under shift or policy constraints; Cache invalidation; State recovery
- difficulty_mechanism_plan:
  1. stateful_multi_step_dependencies — holdout pin must advance only after fold seal is committed
  2. buried_local_constraints — fold membership rules live in a small policy table agents often skip
  3. deceptive_but_valid_local_evidence — training metrics look healthy on unshifted folds
  4. false_green_intermediate_states — checkpoint resume reports success while holdout still uses stale cache rows
  5. cross_file_cross_format_invariants — fold seal JSON and embedding cache records must name one epoch
- predicted failure modes:
  1. Score holdout with embedding rows from a prior fold seal
  2. Pin holdout for train but let eval float to latest cache epoch
  3. Resume checkpoints without replaying the fold watermark
  4. Drop shifted samples instead of holding them behind the disclosed fold seal rule
-->

---

# Task Idea Proposal 3

## Task Idea Summary
After a cgroup freeze thaw cycle our overlay units come back with teh wrong lowerdir generation. Services claim ready while mounts still point at a stale layer and the freeze journal says the unit never thawed. Overlay generation tags, cgroup freeze ledger and unit ready probes need one recovery story.

## Idea Category
System Administration

## Associated Skills
- overlay filesystem generation tags
- cgroup freeze and thaw ledgers
- unit ready probe sequencing
- service recovery after freeze
- mount lineage reconciliation
- offline hermetic recovery labs
- Bash orchestration for ops tooling
- crash safe enviroment restore

## Task Tags
- bash
- system-administration
- overlayfs
- cgroup-freeze
- unit-recovery
- mount-lineage

<!-- internal footer (not for platform paste)
- seed_id: overlay-freeze-unit-lineage
- task.toml category: system-administration
- Topology: overlay freeze unit lineage
- construction_approach: Create a Bash-driven offline sysadmin lab with planted coupling across overlay lowerdir generation tags, cgroup freeze thaw ledger and unit ready probes; solve by aligning recovery planner reads so thaw, remount and ready share one lineage without internet.
- language_family: Bash / Shell
- task_shape: repair_existing_system
- advanced_hardness: Sysadmin restore / service lineage / enviroment recovery under coupling; State recovery; Multi-component interaction; Journal reconstruction
- difficulty_mechanism_plan:
  1. stateful_multi_step_dependencies — unit ready must wait for thaw ledger before remount generation swap
  2. buried_local_constraints — freeze grace rows live in a small ledger table agents often skip
  3. deceptive_but_valid_local_evidence — single unit restart looks healthy without a freeze cycle
  4. false_green_intermediate_states — ready probe passes once while overlay still names a stale generation
  5. cross_file_cross_format_invariants — freeze journal and mount generation tags must bind one thaw epoch
- predicted failure modes:
  1. Mark unit ready before overlay remount commits the thawed generation
  2. Replay freeze journal from tip and skip mid thaw ledger rows
  3. Swap lowerdir by filesystem walk order instead of documented generation priority
  4. Fix ready probe only and leave freeze ledger still reporting frozen
-->
