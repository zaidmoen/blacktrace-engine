"""Training-only, family-aware inverse document frequency."""

from collections import Counter
from dataclasses import dataclass
from math import log
from types import MappingProxyType
from typing import Mapping, Iterable
from .model import Observation


@dataclass(frozen=True)
class RarityIndex:
    family_counts: Mapping[str, int]
    feature_counts: Mapping[tuple[str, str], int]

    @classmethod
    def fit(cls, observations: Iterable[Observation]) -> "RarityIndex":
        n: Counter = Counter()
        df: Counter = Counter()
        seen = set()
        for obs in observations:
            if obs.artifact_id in seen:
                raise ValueError("duplicate training artifact")
            seen.add(obs.artifact_id)
            for family, tokens in obs.families:
                n[family] += 1
                df.update((family, token) for token in tokens)
        if not seen:
            raise ValueError("empty training corpus")
        return cls(MappingProxyType(dict(n)), MappingProxyType(dict(df)))

    def weight(self, family: str, token: str) -> float:
        n = self.family_counts.get(family, 0)
        df = self.feature_counts.get((family, token), 0)
        # Unseen tokens receive no rarity bonus: unknown is not proof of rarity.
        if not n or not df:
            return 0.0
        return log((n + 1) / (df + 1))
