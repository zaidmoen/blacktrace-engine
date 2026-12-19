"""Time-separated synthetic evaluation. Results are not real-world performance."""

from .synthetic import corpus
from .rarity import RarityIndex
from .race import correlate
from .baselines import jaccard
from statistics import mean
from time import perf_counter


def evaluate(seed: int = 42, k: int = 5) -> dict:
    if k < 1:
        raise ValueError("k must be positive")
    rows = corpus(seed)
    split = len(rows) // 2
    train, queries = rows[:split], rows[split:]
    index = RarityIndex.fit([x for x, _ in train])
    assert max(x.observed_at for x, _ in train) < min(x.observed_at for x, _ in queries)
    results = {}
    for method in ("jaccard", "rarity_nominal", "race"):
        ap, rr, pr, rec = [], [], [], []
        tp = fp = tn = fn = abstain = 0
        start = perf_counter()
        for query, label in queries:
            scored = []
            for candidate, target in train:
                cert = None if method == "jaccard" else correlate(query, candidate, index)
                score = (jaccard(query, candidate) if cert is None else
                         cert.nominal if method == "rarity_nominal" else cert.robust)
                unknown = method == "race" and cert.decision == "insufficient_evidence"
                truth = target == label
                scored.append((score, candidate.artifact_id, truth, unknown))
                if method == "race":
                    if unknown:
                        abstain += 1
                        continue
                    pred = cert.decision == "candidate_related"
                    if pred and truth: tp += 1
                    elif pred: fp += 1
                    elif truth: fn += 1
                    else: tn += 1
            scored.sort(key=lambda x: (x[3], -x[0], x[1]))
            positives = sum(r[2] for r in scored)
            hits, precision_sum, first = 0, 0.0, 0.0
            top_hits = sum(r[2] and not r[3] for r in scored[:k])
            for pos, (_, _, rel, unknown) in enumerate(scored, 1):
                if rel and not unknown:
                    hits += 1
                    precision_sum += hits / pos
                    if not first:
                        first = 1 / pos
            ap.append(precision_sum / positives)
            rr.append(first)
            pr.append(top_hits / min(k, len(scored)))
            rec.append(top_hits / positives)
        row = {"map": mean(ap), "mrr": mean(rr), "precision_at_k": mean(pr),
               "recall_at_k": mean(rec), "seconds": perf_counter() - start}
        if method == "race":
            row.update({"tp": tp, "fp": fp, "tn": tn, "fn": fn, "abstained": abstain,
                        "non_abstained_fraction": (tp+fp+tn+fn)/(len(train)*len(queries)),
                        "false_positive_rate_non_abstained": fp/(fp+tn) if fp+tn else None})
        results[method] = row
    return {"dataset": "synthetic_fixture_v1", "seed": seed, "k": k,
            "training_artifacts": len(train), "query_artifacts": len(queries),
            "pairs_per_method": len(train)*len(queries), "results": results,
            "limitations": "Synthetic known-campaign retrieval; no real-world claims."}
