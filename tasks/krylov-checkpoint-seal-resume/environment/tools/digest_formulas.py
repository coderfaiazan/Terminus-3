"""Local digest helper matching the public join formula."""

import hashlib


def pair_digest(fresh: str, cont: str) -> str:
    return hashlib.sha256(f"{fresh};{cont}".encode()).hexdigest()
