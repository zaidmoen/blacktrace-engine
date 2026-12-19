"""Offline-only command line interface."""

import argparse
import json
from .benchmark import evaluate
from .io import load_jsonl
from .rarity import RarityIndex
from .retrieval import rank


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    bench = commands.add_parser("benchmark")
    bench.add_argument("--seed", type=int, default=42)
    bench.add_argument("--k", type=int, default=5)
    search = commands.add_parser("search")
    search.add_argument("reference")
    search.add_argument("query")
    search.add_argument("--k", type=int, default=10)
    args = parser.parse_args()
    if args.command == "benchmark":
        result = evaluate(args.seed, args.k)
    else:
        refs, ref_hash = load_jsonl(args.reference)
        queries, query_hash = load_jsonl(args.query)
        if max(r.observed_at for r in refs) >= min(q.observed_at for q in queries):
            parser.error("all reference observations must precede the query collection")
        if {r.artifact_id for r in refs} & {q.artifact_id for q in queries}:
            parser.error("reference and query artifact IDs must be disjoint")
        rarity = RarityIndex.fit(refs)
        result = {"reference_sha256": ref_hash, "query_sha256": query_hash,
                  "matches": {q.artifact_id: [c.to_dict() for c in rank(q, refs, rarity, k=args.k)]
                              for q in queries}}
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
