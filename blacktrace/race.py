"""Rarity-aware leave-one-evidence-family-out similarity certificates."""

from dataclasses import dataclass, asdict
from math import fsum, isfinite
from .model import Observation, FAMILIES
from .rarity import RarityIndex


@dataclass(frozen=True)
class FamilyEvidence:
    family: str
    similarity: float
    weight_mass: float
    matched: tuple[tuple[str, float], ...]


@dataclass(frozen=True)
class Certificate:
    left: str
    right: str
    nominal: float
    robust: float
    coverage: int
    supporting_families: int
    leave_one_out: tuple[tuple[str, float], ...]
    evidence: tuple[FamilyEvidence, ...]
    missing_families: tuple[str, ...]
    decision: str

    def to_dict(self) -> dict:
        return asdict(self)


def correlate(left: Observation, right: Observation, rarity: RarityIndex,
              *, threshold: float = 0.55, min_families: int = 3) -> Certificate:
    """Score each observed family; require redundancy and permit abstention."""
    if not isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("threshold must be between zero and one")
    if type(min_families) is not int or not 2 <= min_families <= len(FAMILIES):
        raise ValueError("min_families outside supported range")

    a, b = left.as_dict(), right.as_dict()
    evidence = []
    for family in FAMILIES:
        if family not in a or family not in b:
            continue
        union = a[family] | b[family]
        weights = {token: rarity.weight(family, token) for token in sorted(union)}
        mass = fsum(weights.values())
        if mass <= 0:
            continue
        matched = tuple((t, weights[t]) for t in sorted(a[family] & b[family])
                        if weights[t] > 0)
        evidence.append(FamilyEvidence(family, fsum(w for _, w in matched) / mass,
                                       mass, matched))

    k = len(evidence)
    nominal = fsum(e.similarity for e in evidence) / k if k else 0.0
    leave = tuple((e.family, fsum(o.similarity for o in evidence if o != e) / (k-1))
                  for e in evidence) if k >= 2 else ()
    robust = min((s for _, s in leave), default=0.0)
    supporting = sum(e.similarity > 0 for e in evidence)
    if k < min_families:
        decision = "insufficient_evidence"
    elif robust >= threshold and supporting >= min_families:
        decision = "candidate_related"
    else:
        decision = "not_supported"
    missing = tuple(f for f in FAMILIES if f not in a or f not in b)
    return Certificate(left.artifact_id, right.artifact_id, nominal, robust, k,
                       supporting, leave, tuple(evidence), missing, decision)
