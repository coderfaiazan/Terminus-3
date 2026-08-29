The offline C numeric lab under `/app/environment` left a mid-run snap half finished. After continuing from that snap, the abs gap drifts away from a fresh full run even when the coef grid never changed. The store still holds the old tag binding while the fold walk uses a different slot order on the continued path.

Fix C sources under `/app/environment` so the normal verify pipeline rebuilds `/app/environment/bin/exec` and regenerates `/app/output/run_report.json`. The run_report artifact means the JSON report at that path. Hand-written JSON is not enough.

Run `/app/environment/tools/run_check --scenario case-q1 --modes fresh,resume`.

The report has scenario (string), a modes list, and pair_digest (string). scenario must equal case-q1. Each modes entry has mode_id (string), residual_abs (number), and solution_digest (string). Both mode_id values fresh and resume must appear. residual_abs for each mode, and abs(fresh residual_abs - resume residual_abs), stay within 1e-9. solution_digest must match across modes. solution_digest is lowercase hex sha256 of little-endian doubles for the solution vector (length from the bundled case). pair_digest must equal the lowercase hex sha256 of fresh_digest + ";" + resume_digest. Digests are 64-char lowercase hex strings. The tools hash helper under `/app/environment/tools/` matches those payloads via the standard library hashlib module. Rebuild from sources before trusting the report.

The operator README under `/app/environment/docs` mentions a fourteen-tick shortcut; treat that note as out of date when it disagrees with the bundled case knobs.
