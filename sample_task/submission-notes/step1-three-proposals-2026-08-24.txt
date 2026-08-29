# Step 1 Task Idea Proposals

Three proposals for platform paste. Paste each block separately. Internal footers are not for the platform form.

Portal note: live Changelog/Docs could not be opened this session (Browser DevTools CDP Chrome was closed). Ideas follow in-repo portal mirror (`docs/PORTAL_ACCEPTANCE_GUIDE.md`, Jun 2026 sync): all 9 categories accepted, milestones blocked for net-new, Hard target, category integrity required.

---

# Task Idea Proposal 1

## Task Idea Summary
I left a sparse Krylov solver half finished in an offline C lab. Restarts after a partial iteration dump show a residual that drifted from the live run even when the matrix never changed. The preconditioner cache still holds the old stencil seal while the reduction tree walks columns in a different order on resume. I need the seal writer, reduction order policy and checkpoint loader to agree so a resumed solve matches a fresh run within the stated numeric band.

## Idea Category
Scientific Computing

## Associated Skills
- sparse Krylov iterative solvers
- floating point reduction order policy
- preconditioner cache invalidation
- checkpoint resume for iterative methods
- residual and solution digests
- stencil seal versioning
- C numeric systems work
- offline reproducible scientific runs

## Task Tags
- c
- scientific-computing
- krylov
- sparse-matrix
- checkpoint-resume
- numeric-policy

<!-- internal footer (not for platform paste)
- seed_id: sparse-krylov-seal-resume
- task.toml category: scientific-computing
- Topology: krylov seal reduction resume
- construction_approach: Create a C sparse Krylov lab with planted coupling bugs across stencil seal writer, reduction-order policy table and checkpoint loader; solve by aligning seal invalidation, documented reduction order and resume hydrate so resumed residuals match fresh runs under disclosed tolerance without trusting stale preconditioner cache rows.
- language_family: C / C++
- task_shape: repair_existing_system
- advanced_hardness: State recovery; Cache invalidation; Multi-component interaction; Formal correctness under numeric constraints
- difficulty_mechanism_plan:
  1. stateful_multi_step_dependencies — checkpoint hydrate must wait for stencil seal before residual restart
  2. buried_local_constraints — reduction tree walk order lives in a small policy table agents often skip
  3. deceptive_but_valid_local_evidence — first iteration after resume prints a plausible residual
  4. false_green_intermediate_states — single vector norm check passes while full solve digest still drifts
  5. cross_file_cross_format_invariants — seal JSON, checkpoint binary and residual digest must name one stencil epoch
- predicted failure modes:
  1. Resume from dump without invalidating preconditioner rows when stencil seal rolled
  2. Walk reduction tree in storage order instead of documented column priority
  3. Compare residuals with absolute epsilon while the contract requires relative band against fresh run
  4. Fix live iteration path only and leave checkpoint loader still hydrating stale seals
-->

---

# Task Idea Proposal 2

## Task Idea Summary
Our job runner keeps marking work done then bouncing it back from teh dead letter path. Leases renew clean on one worker while another worker still holds an older cursor into the same claim stream. After a crash replay the dead letter journal and the lease table disagree on which claim is still live. I need lease renew, claim cursor advance and dead letter append to land on one story after resume.

## Idea Category
Debugging

## Associated Skills
- lease renewal and expiry diagnosis
- claim cursor advancement
- dead letter journal reconstruction
- crash replay of worker state
- multi worker claim races
- JavaScript service repair
- symptoms only root cause hunting
- idempotent resume checks

## Task Tags
- javascript
- debugging
- leases
- dead-letter
- crash-replay
- claim-cursor

<!-- internal footer (not for platform paste)
- seed_id: lease-deadletter-cursor-skew
- task.toml category: debugging
- Topology: lease deadletter cursor skew
- construction_approach: Create a broken JavaScript job runner with planted skew across lease renewer, claim cursor store and dead letter journal; solve from symptoms by reconstructing one claim lineage so crash replay, renew and dead letter append agree without greenwashing a single worker restart.
- language_family: JavaScript
- task_shape: repair_existing_system
- advanced_hardness: Journal reconstruction; State recovery; Distributed consistency; Multi-component interaction
- difficulty_mechanism_plan:
  1. stateful_multi_step_dependencies — dead letter append must see lease expiry before cursor rewind
  2. buried_local_constraints — late renew grace rows live in a small table agents often skip
  3. deceptive_but_valid_local_evidence — one worker renew path looks healthy in isolation
  4. false_green_intermediate_states — clearing dead letter queue once looks fixed until crash replay
  5. partial_observability_experiment_design — logs omit which authority won on contested claims
- predicted failure modes:
  1. Advance claim cursor on renew without writing matching lease epoch
  2. Replay dead letter journal from tip and skip mid crash claim decisions
  3. Treat multi worker contested claims as last writer wins instead of documented lease owner
  4. Patch renew only and leave dead letter still requeueing live claims
-->

---

# Task Idea Proposal 3

## Task Idea Summary
I am wiring a Ruby store that must honor snapshot reads against a write intent journal. Readers keep seeing commits that should still sit behind the snapshot barrier and some resumes lose intents that were sealed but not applied. Seperate writers look fine until two barriers overlap and the visibility set flips. Intent seal, barrier watermark and snapshot reader need one visibility rule across resume.

## Idea Category
Software Engineering

## Associated Skills
- MVCC snapshot isolation design
- write intent journaling
- snapshot barrier watermarks
- resume after partial commit
- visibility rule formalization
- Ruby service implmentation
- concurrent reader writer contracts
- idempotent journal apply

## Task Tags
- ruby
- software-engineering
- mvcc
- write-intents
- snapshot-isolation
- journal-resume

<!-- internal footer (not for platform paste)
- seed_id: intent-journal-snapshot-barrier
- task.toml category: software-engineering
- Topology: intent journal snapshot barrier
- construction_approach: Create a constrained Ruby MVCC store harness where write intent seal, barrier watermark and snapshot reader must be designed to satisfy disclosed visibility rules across overlapping barriers and resume; solve by coordinating those three surfaces so snapshot digests stay stable under the variant ladder without a one function visibility cheat.
- language_family: Ruby
- task_shape: constrained_build
- advanced_hardness: Formal correctness under constraints; State recovery; Journal reconstruction; Multi-component interaction
- difficulty_mechanism_plan:
  1. stateful_multi_step_dependencies — snapshot open must pin barrier watermark before intent apply catches up
  2. buried_local_constraints — overlapping barrier precedence lives in a small rule table agents often skip
  3. deceptive_but_valid_local_evidence — single writer commit paths pass unit checks
  4. false_green_intermediate_states — resume reports sealed intents while snapshot still sees them early
  5. cross_file_cross_format_invariants — intent journal records and snapshot digest JSON must bind one barrier id
- predicted failure modes:
  1. Apply sealed intents into snapshot view before barrier watermark advances
  2. Resume journal from last byte offset and drop sealed but unapplied intents
  3. Break overlapping barriers by wall clock instead of documented barrier precedence
  4. Fix reader path only and leave intent seal still publishing early visibility
-->
