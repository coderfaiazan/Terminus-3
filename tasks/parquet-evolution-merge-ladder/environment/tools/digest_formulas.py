"""Digest payloads mirrored in lane_report.json shape and ladder fields."""

import hashlib


def shape_digest(shape: dict[str, str]) -> str:
    parts = [f'"{key}":"{shape[key]}"' for key in sorted(shape)]
    payload = "{" + ",".join(parts) + "}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def ladder_digest(lane_to_digest: dict[str, str]) -> str:
    pairs = [f"{lane}:{lane_to_digest[lane]}" for lane in sorted(lane_to_digest)]
    return hashlib.sha256(";".join(pairs).encode("utf-8")).hexdigest()
