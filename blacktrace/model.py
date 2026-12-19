"""Validated immutable observations; absent families are not negative evidence."""

from dataclasses import dataclass
from datetime import datetime, timezone
import re

FAMILIES = ("structure", "behavior", "network", "infrastructure", "interaction")
TOKEN = re.compile(r"[a-z0-9][a-z0-9_.:-]{0,95}\Z")
MAX_FEATURES = 2048


def validate_token(value: str) -> str:
    if not isinstance(value, str) or not TOKEN.fullmatch(value):
        raise ValueError("expected a bounded lowercase categorical token")
    return value


@dataclass(frozen=True)
class Observation:
    artifact_id: str
    observed_at: datetime
    families: tuple[tuple[str, frozenset[str]], ...]

    def __post_init__(self) -> None:
        validate_token(self.artifact_id)
        if not isinstance(self.observed_at, datetime) or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must include a timezone")
        names = [name for name, _ in self.families]
        if len(names) != len(set(names)) or any(n not in FAMILIES for n in names):
            raise ValueError("invalid or duplicate evidence family")
        total = 0
        for _, tokens in self.families:
            if not isinstance(tokens, frozenset):
                raise ValueError("feature sets must be immutable")
            total += len(tokens)
            for token in tokens:
                validate_token(token)
        if total > MAX_FEATURES:
            raise ValueError("feature budget exceeded")

    @classmethod
    def from_dict(cls, obj: dict) -> "Observation":
        if not isinstance(obj, dict) or set(obj) != {"artifact_id", "observed_at", "families"}:
            raise ValueError("invalid observation keys")
        families = obj["families"]
        if not isinstance(families, dict):
            raise ValueError("families must be an object")
        entries = []
        for name, tokens in sorted(families.items()):
            if not isinstance(tokens, list) or len(tokens) > MAX_FEATURES:
                raise ValueError("expected a bounded token list")
            entries.append((name, frozenset(validate_token(t) for t in tokens)))
        if not isinstance(obj["observed_at"], str):
            raise ValueError("expected ISO timestamp")
        t = datetime.fromisoformat(obj["observed_at"].replace("Z", "+00:00"))
        return cls(obj["artifact_id"], t, tuple(entries))

    def as_dict(self) -> dict[str, frozenset[str]]:
        return dict(self.families)

    def to_dict(self) -> dict:
        return {"artifact_id": self.artifact_id,
                "observed_at": self.observed_at.astimezone(timezone.utc).isoformat(),
                "families": {n: sorted(v) for n, v in self.families}}
