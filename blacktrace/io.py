"""Bounded local JSONL ingestion with byte-level provenance."""

import hashlib
import json
from pathlib import Path
from .model import Observation

MAX_BYTES = 8 * 1024 * 1024
MAX_RECORDS = 10000


def load_jsonl(path: str | Path) -> tuple[list[Observation], str]:
    # This loader accepts local evidence files only, never URL fetches.
    with Path(path).open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("input file too large")
    observations = []
    seen = set()
    for number, line in enumerate(data.splitlines(), 1):
        if not line.strip():
            continue
        if len(observations) >= MAX_RECORDS:
            raise ValueError("record budget exceeded")
        try:
            obs = Observation.from_dict(json.loads(line))
            if obs.artifact_id in seen:
                raise ValueError("duplicate artifact ID")
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            raise ValueError(f"invalid observation at line {number}") from exc
        seen.add(obs.artifact_id)
        observations.append(obs)
    if not observations:
        raise ValueError("empty input")
    return observations, hashlib.sha256(data).hexdigest()
