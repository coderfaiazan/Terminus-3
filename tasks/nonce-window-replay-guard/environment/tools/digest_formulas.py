"""Digest payloads mirrored in auth_report.json stamp and pair fields."""

import hashlib


def stamp_digest(shard_id: str, decrypt_verdict: str, audit_verdict: str) -> str:
    payload = f"{shard_id}:{decrypt_verdict}:{audit_verdict}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def pair_digest(stamp_digests: list[str]) -> str:
    payload = ";".join(sorted(stamp_digests))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
