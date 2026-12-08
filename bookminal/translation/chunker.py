from __future__ import annotations

import re
from collections.abc import Iterator

_SENTENCE = re.compile(r"(?<=[.!?。！？])\s+|\n+")


def split_text(text: str, max_chars: int = 900) -> Iterator[str]:
    """Split on sentence boundaries, then hard-split only oversized sentences."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return
    bucket: list[str] = []
    size = 0
    for sentence in (s.strip() for s in _SENTENCE.split(text) if s.strip()):
        if len(sentence) > max_chars:
            if bucket:
                yield " ".join(bucket)
                bucket, size = [], 0
            for start in range(0, len(sentence), max_chars):
                yield sentence[start:start + max_chars]
            continue
        if bucket and size + len(sentence) + 1 > max_chars:
            yield " ".join(bucket)
            bucket, size = [], 0
        bucket.append(sentence)
        size += len(sentence) + 1
    if bucket:
        yield " ".join(bucket)
