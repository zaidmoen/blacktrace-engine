# Research protocol: RACE v0.1

**Question:** Does rarity-discounted, leave-one-family-out correlation reduce brittle cross-campaign associations at acceptable recall compared with Jaccard and nominal weighted similarity?

For evidence family f, compute training-only IDF w_f(t) = log((N_f+1)/(df_f(t)+1)). Unseen tokens receive zero weight; ubiquitous tokens also receive zero weight. N_f counts observations where f was collected. Compare only jointly observed families with positive union weight using weighted Jaccard. Denote their scores s_f.

Nominal score S = mean(s_f). Robust score R = min over each single-family omission of the mean of the remaining s_f. For k >= 2, R = (k*S - max(s_f))/(k-1), and 0 <= R <= S <= 1. This is exact for the specified one-family omission, not a probability or proof of common ownership. The prototype uses a fixed threshold 0.55 and requires at least three informative/supporting families for a candidate relation; insufficient common evidence causes abstention. The family partition is an experimental design choice, not evidence of statistical independence.

## Evaluation
- Frozen training-only rarity index; queries strictly later than reference artifacts.
- Synthetic known-campaign benchmark first, followed by independently labeled, permissioned/public research snapshots and campaign-disjoint generalization studies.
- Compare Jaccard, nominal IDF and RACE. Report MAP, MRR, precision/recall@k, false-positive rate with abstentions, coverage and runtime. Evaluate genuine unrelated hard negatives, single-family artifacts, incomplete captures, ablations and temporal drift.
- Tune thresholds only on separate development data; keep final test frozen. Report confidence intervals across campaigns and compare to published methods. Synthetic results cannot establish real-world detection efficacy.
- Current retrieval is exhaustive. Exact top-k pruning and compact evidence certificates are future research targets.

## Prior art (initial reading, not a novelty claim)
- Britt et al., Clustering Potential Phishing Websites Using DeepMD5 (USENIX LEET 2012): https://www.usenix.org/conference/leet12/workshop-program/presentation/britt
- Lin et al., Phishpedia (USENIX Security 2021): https://www.usenix.org/conference/usenixsecurity21/presentation/lin
- Karapiperis et al., PhishCluster (2026): https://doi.org/10.3390/info17010064

The proposed contribution is the combination of rarity-aware comparison, explicit family-removal stress testing and reproducible evidence output. Priority/novelty remains unverified pending a systematic literature review.
