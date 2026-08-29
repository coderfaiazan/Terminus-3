# Audit report — `intent-journal-snapshot-barrier`

Skill: `AirdawgxSnorkelTerminus3Audit-Skill`  
Zip: `Task_Ready_To_Submit/intent-journal-snapshot-barrier.zip`  
Working extract: `audit_ijsb_work/intent-journal-snapshot-barrier/`  
Outputs: `audit_ijsb_out/`

## Final outcome (after Stage 6 + fixes)

**ACCEPT WITH NOTES** for TB3 Edition 2 submission.

Quality Check report (post-overrides):
`audit_ijsb_out/reports/quality_checks/audit_ijsb_work__intent-journal-snapshot-barrier__QUALITY_CHECK.md`

---

## Issues found (dependency order)

### 1. Schema false positives from audit skill TOML checks (not fixed in task.toml)

Script `quality.py` (Python 3.12) flagged:

| Code | Severity | Claim | Disposition |
|------|----------|--------|-------------|
| TOML-01 | HIGH | missing `name`, `subcategory`, `expert_time_estimate_hours`, `relevant_experience` | **Discarded** — TB3 Ed2 uses `[metadata]` with `*_min` times; `run_static_checks` PASS |
| TOML-02 | HIGH | missing top-level `artifacts` | **Discarded** — Ed2 forbids Harbor `artifacts` (`task-creation.mdc`) |
| TOML-06 | HIGH | `difficulty = "hard"` retired | **Discarded** — Ed2 requires `hard` |
| TOML-07 | MEDIUM | `software-engineering` not in skill taxonomy | **Discarded** — accepted Ed2 portal category; overridden in QC |
| TOML-14 | MEDIUM | `allow_internet`, `*_min`, etc. | **Discarded** — correct Ed2 keys |

Skill itself says confirm against CI/static checks before treating TOML-01 as real. Changing the task to frontier/`artifacts` would break this repo’s gates.

### 2. TRUST / RC5 — expected values derived from agent-writable fixtures (FIXED)

**Problem:** `tests/test_outputs.py` derived expected held ids from `/app/environment/fixtures/case_q1/late_rows.tsv` and wall-clock winners from `arm_a.state` / `late_map.tsv`. An agent could empty held fixtures and satisfy body_rows / visible_ids checks without a real resume rule.

**Dependency:** Must fix before re-harbor / re-zip (grading integrity).

**Fix:** Seal oracle constants in the verifier-owned test module:

- `HELD_ROW_IDS = ["n44", "n55"]`
- `RANK_WINNER_MARK = "k7"`
- `WALL_CLOCK_WINNER_MARK = "k3"`

Keep fixture path references only for presence / anti-deletion checks (do not use fixture contents as the expected oracle).

**Files:** `tasks/.../tests/test_outputs.py`

### 3. GX5 collapse FAIL when paths were removed (FIXED without weakening TRUST)

**Problem:** First TRUST-only edit dropped env path tokens and pushed GX5 Instruction-Test Overlap to FAIL (43%).

**Dependency:** After TRUST edit; must restore collapse to WARN-only before checksum / Step 2b.

**Fix:** Re-introduce `LATE_MAP` / `ARM` / `LATE_ROWS` path asserts and fixture presence checks while keeping sealed expected constants.

**Result:** collapse back to **0 FAIL, 5 WARN** (justified as before).

### 4. test.sh `chmod 700 /tests` before pytest (ATTEMPTED, REVERTED)

**Problem:** Wanted belt-and-suspenders SEAL in `test.sh`.

**Dependency:** Conflicts with Ed2 static check: “unexpected extra command(s) before the verifier command”.

**Fix:** Reverted. SEAL remains in `test_outputs.py` via `os.chmod("/tests", 0o700)` before `preexec_fn` uid 999 `run_check`.

### 5. Extraneous env files (no code change)

Gemfile, `node_pairs.tsv`, `probe_order.rb`, `archive_scan.rb` flagged by mechanical scan — intentional packaging / decoys. Stage 6: **pass**.

---

## Re-verification after fixes

| Gate | Result |
|------|--------|
| `collapse_check` | WARN-only (0 FAIL) |
| `check-task.sh` | PASS (checksum rewritten) |
| Harbor oracle / NOP / stress 3+3 | PASS @ 1.0 / 0.0 (`jobs/2026-08-25__18-52-38` … `__18-54-15`) |
| `package_task --validate` | PASS |
| Zip | `Task_Ready_To_Submit/intent-journal-snapshot-barrier.zip` |

Note: Step 4 oracle-10 / test-20 evidence from before this edit is stale relative to the new checksum. Re-run those if you need a fresh strict `approve_task` after this audit fix.

---

## Stage 6 judgement summary

All judgement criteria recorded in `audit_ijsb_out/quality_overrides.json` as **pass**, including anti-cheat after the sealed-constant fix.

Script findings discarded as wrong-schema: TOML-01/02/06/07/14.

Real finding fixed: TRUST-style expected-value derivation from agent fixtures.
