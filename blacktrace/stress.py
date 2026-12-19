"""Small constructed counterfactual test, not an unbiased performance benchmark."""
from .model import Observation, FAMILIES
from .race import correlate
from .rarity import RarityIndex


def stress_fixture() -> dict:
    def obs(name, values):
        return Observation.from_dict({"artifact_id": name,
                                      "observed_at": "2024-01-01T00:00:00Z",
                                      "families": dict(zip(FAMILIES, [[v] for v in values]))})
    source = obs("source", ["a"] * 5)
    related = obs("related", ["a"] * 4 + ["b"])
    distractor = obs("distractor", ["a"] * 3 + ["b"] * 2)
    # Equal background frequencies for the two token types in each family.
    index = RarityIndex.fit([obs("train-a", ["a"] * 5), obs("train-b", ["b"] * 5)])
    return {k: correlate(source, item, index).to_dict()
            for k, item in (("related", related), ("distractor", distractor))}


if __name__ == "__main__":
    import json
    print(json.dumps(stress_fixture(), indent=2))
