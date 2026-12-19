"""Transparent reference ranking scores."""

from .model import Observation
from .rarity import RarityIndex
from .race import correlate


def jaccard(left: Observation, right: Observation) -> float:
    a, b = left.as_dict(), right.as_dict()
    common = a.keys() & b.keys()
    x = {(f, t) for f in common for t in a[f]}
    y = {(f, t) for f in common for t in b[f]}
    return len(x & y) / len(x | y) if x | y else 0.0


def rarity_nominal(left: Observation, right: Observation, index: RarityIndex) -> float:
    return correlate(left, right, index).nominal
