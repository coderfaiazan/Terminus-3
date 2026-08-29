Need a Ruby harness under `/app/environment` that keeps snapshot-style reads honest against a write-intent log. Readers pick up rows that sit behind the active mark, and a resume path drops held rows that were sealed without a live promote. Single-writer smoke looks fine. With two marks open together the visible_ids list can disagree across open orders. Seal publish, mark pick, and view pin have to share one rule across resume.

Wire the Ruby library modules under `/app/environment` so the service verify pipeline regenerates `/app/output/view_report.json`. Hand-written or static JSON drops are insufficient; the pipeline must regenerate the artifact.

Run `/app/environment/tools/run_check` with scenario case-q1, orders ab,ba, and resume 1. Example:

```bash
/app/environment/tools/run_check --scenario case-q1 --orders ab,ba --resume 1
```

The report is JSON. The scenario field must equal case-q1. The lanes field is a list of three objects. Each object has a lane_id field (ab, ba, or resume), a visible_ids field (string list), a view_digest field (64-char lowercase hex), and a mark_id field (string active mark).

Visibility:

Fixture rows use state live (applied) or held (sealed without live promote). A row is visible only with mark at or behind the lane active mark_id and state live. Rank for at-or-behind comes from `/app/environment/stage_b/tables/late_map.tsv` (integer rank ascending). A mark is at or behind the active mark if its rank is less than or equal to the active mark rank. held rows stay out of visible_ids.

For two open marks, active mark_id is the higher rank from late_map. Ties break by lexicographic mark id ascending (smaller id wins). Wall clock fields do not decide. Lanes ab and ba share the same view_digest and the same sorted visible_ids set.

Lane resume keeps every held row the fresh overlap path treats as pending-not-visible. Those ids remain listed in `/app/output/.state/body_rows.json` as a sorted JSON string array. They stay out of visible_ids.

view_digest equals lowercase hex sha256 of sorted id:mark pairs for visible rows joined by semicolon. Example payload: n11:k3;n22:k7.

A second run with the same sources yields the same digests. Bundled fixtures under `/app/environment/fixtures/case_q1/` plus late_map and side_map tables are local truth. The note in `/app/environment/docs/operator_readme.md` about wall-clock order is out of date if it disagrees with late_map.
