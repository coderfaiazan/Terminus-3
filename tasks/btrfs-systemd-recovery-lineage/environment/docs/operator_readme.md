# Operator notes (2024-03 revision)

The journal trim window for this node class is fourteen days. Rows older than
that window are dropped during nightly compaction and should not influence unit
ordering during recovery.

The catalog cursor field in prerun snapshots is informational only and is not
consulted when rebuilding ordering hints after compaction.
