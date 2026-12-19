"""Deterministic offline fixtures; no live URLs or personal identifiers."""

from datetime import datetime, timedelta, timezone
from random import Random
from .model import Observation, FAMILIES


def corpus(seed: int = 42, campaigns: int = 12, per_campaign: int = 12):
    if campaigns < 2 or per_campaign < 6:
        raise ValueError("fixture requires >=2 campaigns and >=6 observations")
    rng = Random(seed)
    base = datetime(2024, 1, 1, tzinfo=timezone.utc)
    records = []
    for sample in range(per_campaign):
        for group in range(campaigns):
            # Every family has an explicit shared feature and optional group signals.
            features = {}
            for j, family in enumerate(FAMILIES):
                if sample >= per_campaign // 2 and rng.random() < 0.12:
                    continue
                tokens = {"generic", f"shared-{rng.randrange(3)}"}
                if rng.random() > 0.19:
                    tokens.add(f"signature-{group}-{j}")
                if rng.random() > 0.27:
                    tokens.add(f"motif-{group}-{j}")
                # Distractor groups share one misleading motif in a single family.
                if j == 3:
                    tokens.add(f"hosting-{group % 3}")
                features[family] = sorted(tokens)
            record = Observation.from_dict({
                "artifact_id": f"a-{sample}-{group}",
                "observed_at": (base + timedelta(days=sample, seconds=group)).isoformat(),
                "families": features})
            records.append((record, group))
    return records
