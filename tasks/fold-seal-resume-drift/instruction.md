Fix the Rust source code under /app/environment so a resumed evaluation agrees with a fresh evaluation. The bug is in the source; it must be patched and the binary rebuilt for the tests to pass. The current behavior looks healthy during a fresh run, but restoring a checkpoint can change the reported holdout membership and score digest due to stale state recovery. 

The verifier tests will rebuild the Rust sources and run:

```bash
/app/environment/tools/run_check --scenario fold_case --modes fresh,resume
```

This command regenerates a report that documents the fold case execution state. The report must include separate entries for each mode (fresh and resume), proving that both execution paths produce aligned metrics. The case_id field identifies the scenario label; for this task, it is the string `fold_case`. The modes array contains one object per execution mode, where `mode_id` is `fresh` for the initial run and `resume` for the reloaded checkpoint run.

The output is written to `/app/output/run_report.json` with this shape:

```json
{
  "case_id": "fold_case",
  "modes": [
    {"mode_id": "fresh", "fold_id": "<string>", "holdout_count": 0, "embedding_epoch": 0, "score_digest": "<64-char lowercase hex>"},
    {"mode_id": "resume", "fold_id": "<string>", "holdout_count": 0, "embedding_epoch": 0, "score_digest": "<64-char lowercase hex>"}
  ],
  "pair_digest": "<64-char lowercase hex>"
}
```

Both entries are required. `mode_id` identifies which execution produced an entry and must be exactly `fresh` or `resume`, with one entry for each. Their `fold_id` values must equal the active training fold and match each other; their `holdout_count` values must match; each `embedding_epoch` must equal the active fold epoch; and the two `score_digest` values must match. Each digest is lowercase hexadecimal SHA-256 text, meaning the SHA-256 bytes are encoded with a hexadecimal `hexdigest` representation using lowercase characters. `pair_digest` is SHA-256 of the UTF-8 encoded exact string `fresh_score_digest + ";" + resume_score_digest`, encoded as lowercase hexadecimal. Keep the fix in the trainer source and let the command rebuild and regenerate the output.

Here, `hexdigest` means the 64-character lowercase hexadecimal rendering of a SHA-256 byte sequence. The only permitted hexadecimal characters are `0123456789abcdef`. `pair_digest` must be calculated from the two reported score strings, rather than copied from a fixture or supplied independently.

The equivalent Rust module behavior must remain correct when exercised through the normal library path, not only when a precomputed JSON file happens to look right. All digest calculations use the `sha256` algorithm.
