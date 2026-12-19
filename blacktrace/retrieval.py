"""Deterministic, auditable exhaustive retrieval baseline."""

from .model import Observation
from .rarity import RarityIndex
from .race import correlate, Certificate


def rank(query: Observation, candidates: list[Observation], rarity: RarityIndex,
         *, k: int = 10) -> list[Certificate]:
    if type(k) is not int or k < 1:
        raise ValueError("k must be positive")
    results = [correlate(query, item, rarity) for item in candidates
               if item.artifact_id != query.artifact_id and item.observed_at < query.observed_at]
    # Stable ordering with explicit abstention preference.
    return sorted(results, key=lambda r: (
        r.decision == "insufficient_evidence", -r.robust, -r.nominal, r.right
    ))[:k]
