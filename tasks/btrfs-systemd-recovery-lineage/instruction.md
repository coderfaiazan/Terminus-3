After rolling back a storage snapshot, the first recovery boot on our coordination stack under `/app/environment` looks fine. Running the same failure sequence twice yields different active mount trees than the restore coordinator expects. Alias rows sometimes still cite older storage tags even though root tables show a newer active tag. A trim pass already removed journal rows the coordinator still needs to order units before backing volumes come online.

Fix the source under `/app/environment` so the normal pipeline regenerates `/app/output/cycle_report.json`. Static or hand-written output files are not enough.

Run `/app/environment/tools/run_check --scenario case-q1 --cycles 2` after your fixes. Idempotence also uses `/app/environment/tools/run_check --scenario case-q1 --cycles 3` with no further source edits. The command writes `/app/output/cycle_report.json`.

The report names the scenario (`case-q1`) and lists replay cycles. The `cycle_index` field counts each cycle starting at 1. Generation tags live in `active_generation` and in each bind row alias entry within `bind_rows`. Unit activation order is given by `want_order`; compare positions by list index there. The tree fingerprint is `mount_tree_digest`, a 64-character lowercase hex string from sorted bind rows serialized as compact JSON without extra whitespace.

For case-q1, unit `data-online` appears after unit `deps-online`, and at least three unit ids remain in `want_order` after trim. Both cycles from the two-cycle run share the same `mount_tree_digest`. Every `bind_rows[].generation` equals `active_generation`. Backing-volume units appear only after their dependency units in `want_order`.

The operator README under `/app/environment/docs` mentions a fourteen-day journal trim window. Treat that note as out of date if it disagrees with the bundled catalog cursor semantics used during recovery.

Schema fields and types match the public contract above. Third replay without code change keeps digest stable.
