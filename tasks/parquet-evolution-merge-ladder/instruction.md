The offline ETL job under `/app/environment` merges two ladder arms with nested schema evolution. Some parts roll a new group id and add optional struct tips. Late arrivals still pick up old flat tips while smoke row counts stay green. Ingest order ab versus ba must keep matching lane shapes.

Fix Java sources under `/app/environment` so the normal verify pipeline regenerates `/app/output/lane_report.json`. The lane_report artifact means the JSON report at that path. Hand-written JSON is not enough; static or manual output writes are insufficient.

Run `/app/environment/tools/run_check --scenario case-q1 --orders ab,ba` to regenerate the report. A second run without further source edits must yield the same digests.

The scenario field must equal case-q1. Case-q1 uses lane ids L1, L2, and L3. The report carries scenario, an orders list, and per-order order_id, lanes, and ladder_digest. Each lanes entry has lane_id, integer row_count, and shape_digest. Both order_id values ab and ba must appear. For every lane_id shared across orders, shape_digest must match. ladder_digest for ab must equal ladder_digest for ba. Smoke row_count equality alone is not enough.

Emitted row shape for each lane is a JSON object with keys lane_id, tip, path, and mark.
tip is the type tip string after the active group id for that lane's part is applied; tips recorded under an earlier group id must not appear on late arrivals for that part.
path is the promo path token from the promo table row whose part column equals the lane's part id, not the highest version across all parts.
mark is the side letter of the arm that owns the lane in the pair index.

shape_digest is lowercase hex sha256 of that JSON object with sorted keys and compact separators. ladder_digest is lowercase hex sha256 of sorted lane_id:shape_digest pairs joined by semicolon. Digest fields are 64-character lowercase hex strings. The tools hash helper under `/app/environment/tools/` implements the same digest payloads for local checks using the standard library hash.

For case-q1, promo path tokens are alpha for part p1, beta for part p2, and gamma for part p3. Late arrivals on L1 use tip opt.v2 with optional path m.x.opt. Late arrivals on L3 use tip opt.v3 with optional path n.y.opt.

The operator README under `/app/environment/docs` mentions a global latest promo shortcut. Treat that note as out of date when it disagrees with the per-part promo table used during case-q1.
