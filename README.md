# BLACKTRACE Engine

**Research prototype for explainable cyber threat campaign correlation.**

BLACKTRACE investigates whether rare, redundant evidence can identify related campaign artifacts even as individual signals change. Its experimental RACE algorithm (Rarity-Aware Counterfactual Evidence correlation) builds a certificate of informative feature matches and stress-tests the relationship by removing one evidence family at a time.

## Quick start (Python 3.10+)

No runtime dependencies are required.

```bash
python -B -m unittest discover -s tests -v
python -B -m blacktrace.cli benchmark --seed 42 --k 5
python -B -m blacktrace.stress
```

Offline retrieval from local JSONL files:
```bash
python -B -m blacktrace.cli search reference.jsonl queries.jsonl --k 5
```

Each line is an observation, for example:
```json
{"artifact_id":"sample-1","observed_at":"2024-01-01T00:00:00Z","families":{"behavior":["modal-transition"],"network":["redirect-category"],"structure":["dom-shape"]}}
```

Tokens must be sanitized categorical evidence, not raw URLs, secrets or victim data. Include only collected families. All reference observations must precede the query set.

## Project layout

- `model`, `io`: bounded observations, provenance
- `rarity`, `race`: training-only weights and counterfactual certificates
- `retrieval`, `baselines`: deterministic ranking and reference scoring
- `synthetic`, `benchmark`, `stress`: reproducible offline experiments

Read [research protocol](docs/RESEARCH.md), [initial results](docs/INITIAL_RESULTS.md), and [security policy](SECURITY.md).

This is not a production detector, malware execution sandbox, or actor-attribution system. The synthetic benchmark does not demonstrate real-world superiority. No remote scanning or form submission is implemented.
