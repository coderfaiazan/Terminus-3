# Step 1 Task Idea Proposals

Three proposals for platform paste. Paste each block separately. Internal footers are not for the platform form.

---

# Task Idea Proposal 1

## Task Idea Summary
I rolled back a btrfs snapshot on a small fleet box and systemd came up half wrong. Mount units fired before the backing subvolume was online so bind targets pointed at stale generations. A journal vacuum pass had already dropped entries the restore planner still needed to pick mount order. Live boots look fine until you replay the same crash sequence twice and thier mount lineage diverges. I need unit wants, mount generation tags and journal retention to agree after recovery.

## Idea Category
System Administration

## Associated Skills
- systemd unit ordering and wants
- btrfs snapshot rollback recovery
- mount namespace and bind target lineage
- journal vacuum retention policy
- crash replay diagnosis
- service restore sequencing
- bash init and recovery scripts
- filesystem generation tagging

## Task Tags
- bash
- systemd
- btrfs
- mount-recovery
- journal-retention
- service-restore

<!-- internal footer (not for platform paste)
- seed_id: journal-vacuum-lineage-restore
- task.toml category: system-administration
- Topology: journal vacuum lineage restore
- construction_approach: Create a multi unit systemd plus btrfs rollback enviroment with planted coupling bugs across mount unit activation, subvolume generation tags and journal vacuum cutoff; solve by aligning restore planner reads, mount wants order and retained journal cursors so crash replay and live recovery pick the same lineage twice.
- language_family: Bash / Shell
- task_shape: repair_existing_system
- advanced_hardness: Sysadmin restore / service lineage / environment recovery under coupling; Journal reconstruction; State recovery
- difficulty_mechanism_plan:
  1. stateful_multi_step_dependencies — mount units must wait on subvolume generation seal before bind activation
  2. buried_local_constraints — journal vacuum cutoff lives in a small retention table agents often skip
  3. deceptive_but_valid_local_evidence — first boot after rollback looks clean with no failed units
  4. false_green_intermediate_states — manual systemctl restart clears symptoms until full crash replay
  5. cross_file_cross_format_invariants — unit dropins, generation tag JSON and journal cursor ledger must name the same epoch
- predicted failure modes:
  1. Restore mount units in lexical unit name order instead of documented generation priority
  2. Replay journal from post vacuum cursor and miss pre rollback mount decisions
  3. Fix bind targets without updating subvolume generation tags on the restore planner path
  4. Clear failed units manually and leave crash replay lineage still divergent
-->

---

# Task Idea Proposal 2

## Task Idea Summary
Our offline decrypt service started accepting stale replays after key rotation. The nonce counter reset on rotate but teh sliding window table kept the old epoch boundry. Replayed ciphertext still decrypts clean on one shard while audit rejects it on another. Key rotator, decrypt path and audit ledger need one window policy across rotate and resume.

## Idea Category
Security

## Associated Skills
- AEAD nonce window enforcement
- key rotation epoch handling
- replay attack detection
- audit ledger cross shard checks
- Go crypto service repair
- offline decrypt path hardening
- trust boundary between rotator and verifier
- resume after partial rotation

## Task Tags
- go
- security
- aead
- nonce-window
- key-rotation
- replay-guard

<!-- internal footer (not for platform paste)
- seed_id: nonce-window-replay-guard
- task.toml category: security
- Topology: nonce window replay guard
- construction_approach: Create a Go offline decrypt cluster with planted epoch skew between key rotator nonce reset, shard window tables and audit ledger stamps; solve by aligning window carryover, rotate resume rules and cross shard audit checks so replays fail consistently after rotation without breaking valid late arrivals.
- language_family: Go
- task_shape: repair_existing_system
- advanced_hardness: Distributed consistency; Multi-component interaction; Adversarial generalization / variant ladders
- difficulty_mechanism_plan:
  1. stateful_multi_step_dependencies — window table must inherit last accepted nonce before rotator bumps epoch
  2. buried_local_constraints — late arrival grace rows live in a small policy table agents often skip
  3. deceptive_but_valid_local_evidence — fresh ciphertext decrypts fine on every shard after rotate
  4. false_green_intermediate_states — single shard replay test passes while audit ledger still accepts stale ids
  5. cross_file_cross_format_invariants — rotator epoch JSON, window table snapshots and audit stamps must agree on boundry
- predicted failure modes:
  1. Reset nonce counter on rotate without seeding window table from prior epoch high water
  2. Apply window checks on decrypt shard but skip them on audit ingest path
  3. Treat rotate resume as cold start and drop in flight nonces inside disclosed grace band
  4. Patch one shard window table and leave cross shard audit comparison accepting replays
-->

---

# Task Idea Proposal 3

## Task Idea Summary
I run a Java batch job that merges parquet shards with nested schema evolution. Some partitions added optional struct fields under a new group id. The merge stage keeps the old flat column cache for rows that already passed validation so late shards get typed wrong without failing the smoke count. Normalization order, per file evolution rules and merge key binding need to agree on every partition in teh ladder.

## Idea Category
Data Processing

## Associated Skills
- parquet nested schema evolution
- partition merge key binding
- typed column cache invalidation
- per file evolution rule tables
- Java batch ETL repair
- adversarial schema variant ladders
- cross partition row validation
- merge stage ordering diagnosis

## Task Tags
- java
- data-processing
- parquet
- schema-evolution
- partition-merge
- etl-correctness

<!-- internal footer (not for platform paste)
- seed_id: parquet-evolution-merge-ladder
- task.toml category: data-processing
- Topology: parquet evolution merge ladder
- construction_approach: Create a Java parquet merge pipeline with planted cache and ordering bugs across per file evolution tables, normalization stage order and merge key binders; solve by invalidating typed caches on group roll, enforcing documented normalization order and binding merge keys so every partition in the variant ladder emits the same merged row shape.
- language_family: Java
- task_shape: repair_existing_system
- advanced_hardness: Cache invalidation; Adversarial generalization / variant ladders; Multi-component interaction
- difficulty_mechanism_plan:
  1. stateful_multi_step_dependencies — typed column cache must invalidate when evolution group id rolls
  2. buried_local_constraints — optional struct promotion rules live in a small per partition table agents often skip
  3. deceptive_but_valid_local_evidence — smoke partition counts stay green on unevolved shards
  4. false_green_intermediate_states — rerunning merge on one bad partition alone looks fixed until full ladder rerun
  5. cross_file_cross_format_invariants — evolution metadata sidecars and merged row JSON must bind the same merge keys
- predicted failure modes:
  1. Reuse typed column cache entries after optional struct fields appear in later shards
  2. Run flatten normalization before group id bind and drop nested paths silently
  3. Apply evolution rules from latest shard globally instead of per partition table
  4. Fix one ladder arm locally and leave alternate partition order still emitting wrong types
-->
