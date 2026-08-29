After key rotation the offline crypto cluster under `/app/environment` still lets stale replays through on some shards. The sequence counter resets on rotate but the bound table keeps the prior epoch edge. Replayed rows verify clean on one shard while the ingest filter blocks them on another. Rotator, decrypt path, and ingest filter need one band policy across rotate and resume.

Fix Go sources under `/app/environment` so the normal verify pipeline regenerates `/app/output/auth_report.json`. Hand-written JSON is not enough.

Run `/app/environment/tools/run_check --scenario case-q1` to regenerate the report at `/app/output/auth_report.json`. A second run without further source edits must yield the same pair_digest value.

The report names the scenario id, active epoch counter as a decimal string, inclusive late-arrival band width in grace_width (8 for case-q1), a shards list with 3 rows, and a top-level pair_digest. The shards field is a list of per-shard objects. The grace_width field counts the inclusive late-arrival band width in sequence units. Each shard row carries shard_id, decrypt verdict, audit verdict, and stamp_digest fields.

Each shard row reports one decrypt_verdict and one audit_verdict. Those tokens already fold lag and fresh for that path: accept only when the bundled lag fixture is blocked and the fresh post-rotate fixture passes; otherwise reject. A correct case-q1 report shows accept on every shard for both paths. For every shard, decrypt and audit verdicts must match.

Stamp digest per shard is lowercase hex sha256 of shard_id + ":" + decrypt_verdict + ":" + audit_verdict. Pair digest is lowercase hex sha256 of sorted shard rows joined by semicolon using each row stamp digest. Digest fields are 64-character lowercase hex strings. The tools hash helper under `/app/environment/tools/` implements the same digest payloads for local checks using the standard library hash.

The operator README under `/app/environment/docs` mentions a fourteen-unit late band. Treat that note as out of date when it disagrees with the bundled grace table used during case-q1.
