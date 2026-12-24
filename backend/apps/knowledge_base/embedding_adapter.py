"""Provider-agnostic Embedding Adapter (integrates with Addendum A API Manager).

Honest behavior:
- When no live embedding provider credentials/adapter are enabled, uses a deterministic
  local hashed n-gram vector encoder explicitly flagged `is_simulated=True`.
- Supports Hindi (Devanagari) + English Unicode tokenization so hybrid/semantic tests
  produce meaningful cosine similarity locally without external network calls.
"""
from __future__ import annotations

import hashlib
import math
import re
from typing import Sequence

TOKEN_PATTERN = re.compile(r"[\w\u0900-\u097F]+", flags=re.UNICODE)


def tokenize_bilingual(text: str) -> list[str]:
    return [tok.lower() for tok in TOKEN_PATTERN.findall(text or "") if len(tok) > 1]


def compute_local_embedding(text: str, dimensions: int = 64, *, model_salt: str = "v1") -> tuple[list[float], float]:
    """Deterministic unit-normalized feature-hashing vector for offline dev/testing."""
    vec = [0.0] * dimensions
    tokens = tokenize_bilingual(text)
    if not tokens:
        return vec, 0.0

    # Combine unigrams + character trigrams for robust HI/EN morphological overlap
    features: list[tuple[str, float]] = []
    for tok in tokens:
        features.append((f"w:{tok}", 2.0))
        if len(tok) >= 3:
            for i in range(len(tok) - 2):
                features.append((f"c:{tok[i:i+3]}", 0.5))

    for feat, weight in features:
        digest = hashlib.sha256(f"{model_salt}:{feat}".encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "big") % dimensions
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vec[idx] += sign * weight

    norm = math.sqrt(sum(x * x for x in vec))
    if norm > 0:
        vec = [round(x / norm, 6) for x in vec]
        norm = 1.0
    return vec, norm


def cosine_similarity(vec_a: Sequence[float], vec_b: Sequence[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    na = math.sqrt(sum(a * a for a in vec_a))
    nb = math.sqrt(sum(b * b for b in vec_b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)
