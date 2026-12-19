# Initial reproducible experiment

Run: `python -B -m blacktrace.cli benchmark --seed 42 --k 5`

Synthetic fixture only: 72 earlier reference artifacts, 72 later queries, 5,184 pairs per method. All three methods achieved precision@5 = 1.0000, recall@5 = 0.8333, MRR = 1.0000.

| Method | MAP |
|---|---:|
| Binary Jaccard | 0.997906 |
| Nominal rarity | 0.999091 |
| RACE robust | 0.998611 |

RACE did not improve on nominal rarity MAP. At the prechosen 0.55 threshold it returned TP=113, FP=0, TN=4752, FN=319, no abstention (positive pair recall 26.16%). High ranking metrics do not imply reliable threshold classification. This fixture is intentionally simple and not evidence of field performance or novelty.

Constructed counterfactual stress illustration (`python -B -m blacktrace.stress`): a related candidate has 4/5 matching families (nominal .8, robust .75); a distractor has 3/5 (.6, .5). At .55, nominal similarity accepts both while RACE rejects the distractor. This example is designed to illustrate the property, NOT an independent evaluation or superiority claim.

Next: collect independently labeled hard negatives, report threshold/coverage trade-offs, freeze development/test splits, compare all methods' operating points, evaluate across seeds and campaigns, and assess uncertainty.
