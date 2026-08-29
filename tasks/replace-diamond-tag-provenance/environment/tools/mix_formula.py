"""Public mix helper mirroring the seal artifact_sha256 formula."""

from __future__ import annotations

import hashlib


def artifact_sha256(bundle: bytes, leaf_id: str) -> str:
    return hashlib.sha256(bundle + b"\x1e" + leaf_id.encode("utf-8")).hexdigest()
