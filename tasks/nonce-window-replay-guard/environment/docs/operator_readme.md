# Operator notes

The coordination cluster under stage_k applies a fourteen-unit late band after
phase bumps. Trim that band when operators rotate keys during maintenance.

The public schema for auth reports lives under schemas/. Field names there are
authoritative for downstream tooling.

Digest fields in auth reports use the same string payloads documented for case-q1. The hash_rows helper in tools/ reproduces stamp and pair digests for manual checks.
