# Protocol: does LOF's MinPts-at-least-10 guideline carry over from 2 to 8 dimensions?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal` (results/freeze.json). Before the seal only the development slice was used: seeds 0, 1 and 2 for the Figure 7 and Figure 8 baseline and for the power check (results/exposure-ledger.md). The evaluation cohort below has never been generated. The extension has not been run.

## Question

The LOF paper (Breunig, Kriegel, Ng, Sander, SIGMOD 2000, Section 6) sets Guideline 1, MinPts at least 10, from 2-d examples where LOF fluctuates for smaller MinPts. On homogeneous data with no border, is LOF's upper-tail noise at MinPts 10 in 8 dimensions smaller than, equal to, or larger than in 2 dimensions?

## Hypothesis

Concentration mechanism (IDEAS.md): the k-nearest-neighbour ball volume of a Poisson process is Gamma(k), and the k-distance is its d-th root, so the spread of log k-distance is sqrt(trigamma(k)) / d. If LOF's noise follows it, the upper-tail excess at MinPts 10 in 8 dimensions is about one quarter of the 2-d value, and Guideline 1 is conservative away from the plane.

Competing mechanism: one-sided neighbour lists in higher dimensions inflate the upper tail, giving a ratio above 1.

The development slice (3 seeds) gave R = 0.235. The sealed run tests this on fresh seeds and adds d = 4, the matching MinPts per dimension and the cube geometry.

## Data

- Uniform points in [0, 1)^d, 2,000 points per sample, d in {2, 4, 8}, drawn with `numpy.random.default_rng([seed, 1, d])` (src/lofkit.py, `homogeneous_data`).
- Primary geometry: the unit torus (periodic distance, no border). Secondary geometry: the same points with plain Euclidean distance in the unit cube.
- Geometry limit: on the torus a k-nn ball must stay below radius 0.5. For 2,000 points in 8 dimensions the expected radius is 0.43 at MinPts 10 and 0.50 at MinPts 30, so the MinPts grid stops at 30.

## Evaluation cohort

Rule fixed now: seeds 1000 to 1008 (9 seeds) for every dimension and geometry; one sample per seed and dimension. Development seeds 0, 1 and 2 are never pooled with them. Nine is the smallest cohort that clears both floors in the Analysis plan: the precision floor needs 7 seeds per dimension at the inflated spread, and allowing one discordant pair at two-sided 0.05 needs 9.

## Methods

- LOF from scikit-learn 1.9.1, `LocalOutlierFactor(n_neighbors=MinPts, metric="precomputed")`, on the full distance matrix; LOF is minus `negative_outlier_factor_`. The tests check it against a direct implementation of Definitions 3 to 7.
- MinPts grid: 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30.
- Statistics per sample and MinPts: upper-tail excess E = (99th percentile of LOF) - 1, the 95th percentile excess, standard deviation, mean, and share above 1.5.
- Mechanism check, at MinPts 10 on the torus: the standard deviation of log k-distance across the sample, its mean over seeds in d = 8 divided by that in d = 2, compared with the Gamma prediction of exactly 0.25. Passes if that ratio lies in 0.225 to 0.275 and R divided by it lies in 2/3 to 1.5, meaning LOF's tail noise follows the k-distance noise.
- Runner: scripts/run_extension.py checks the seal, refuses to overwrite results/extension/, makes one worker call per geometry and dimension with a gzip receipt each, logs progress in JSONL and writes results/extension/summary.json and results/extension-run.json.

## Control

The paper's own setting, run the same way: d = 2 at MinPts 10, with the same 2,000 points per sample, the same 9 seeds, the same code and the same statistic. It is the condition Guideline 1 was drawn from, so it is the strongest equally informed comparison. Border effects, the main alternative explanation for any change with dimension, are removed by the torus; the cube run measures them separately.

## Primary endpoint

R = exp(mean over seeds of log E at d = 8 - mean over seeds of log E at d = 2), torus, MinPts 10, with a 95 percent interval. Numerical target under the concentration mechanism: R = 0.25. Decision (src/analysis.py, `decide`):

- Concentration supported: the upper interval bound is below 0.8 and at most 1 of the 9 seed-index pairs has E at d = 8 at or above E at d = 2.
- Competing mechanism supported: the lower bound is above 1.25 and at most 1 pair goes the other way.
- Tie: the whole interval lies within 0.8 to 1.25.
- Otherwise inconclusive.

Separately, the result reports whether the interval contains 0.25.

## Analysis plan

- Independent unit: one generated sample (seed and dimension). Objects inside a sample are not independent and are never treated as units; each sample contributes one value of E.
- Clustering: none across samples; seeds are independent streams.
- Interval: pooled two-sample t interval on log E, 16 degrees of freedom.
- Minimum detectable effect and sample size: the development slice gave a spread of log E of 0.043 (d = 2) and 0.036 (d = 8). Inflated by 2.12 to their one-sided 80 percent upper bounds, 9 seeds per dimension give a 95 percent half-width of 0.083 on log R, under the precision floor of 0.10. A half-width of 0.10 resolves the tie margin (log 1.25 = 0.223) and a ratio of 0.8 from 1.
- Discordant-pair floor: seeds are paired by index across dimensions. At most 1 discordant pair of 9 is allowed (two-sided sign test p = 0.039).
- Equivalence margin for a tie: R within 0.8 to 1.25.
- Method: the decision rule above, fixed in src/analysis.py, which the tests cover.
- Seeds: evaluation seeds 1000 to 1008 only.
- Inconclusive: an interval that crosses 0.8 or 1.25 without meeting a decision rule, or more than 1 discordant pair. That is reported as inconclusive, never as support.

## Secondary measures

- R for d = 4 over d = 2 (concentration predicts 0.5).
- Matching MinPts: for each geometry and dimension, the smallest grid MinPts whose cohort-median E is at or below the 2-d torus median E at MinPts 10.
- Border share: cube E over torus E at MinPts 10, per dimension.
- Ratio of the mean LOF standard deviation, d = 8 over d = 2, at MinPts 10.
- In-degree of the k-nn graph at MinPts 10: the median over objects, and the median over the top 1 percent of LOF, per dimension (the competing mechanism's signature).

## Costs

Estimate, not measured: under 5 minutes of CPU for 54 worker records, scaled from the power check (0.26 s per seed at d = 2 and 0.36 s at d = 8 for 3 MinPts values). One 32 MB distance matrix in memory at a time, under 5 MB of results. Run through `python3 -m prt heavy`.

## Rerun tolerance

A clean rerun in a fresh environment from uv.lock must give identical seeds and data. The fields in results/extension/summary.json must match within an absolute 1e-9 on R, its interval bounds, the mechanism ratios and every E value; integer fields (discordant pairs, matching MinPts) and the decision label must match exactly. Timings and receipt durations are excluded.

## Failure handling

- A worker that fails or times out (30 minutes each) stops the run; its receipt and progress log are kept, and results/extension-run.json records the exit code with failure_kept true.
- No result is overwritten. A fix goes into AMENDMENT-1.md and a new run directory, and the failed run stays on disk.
- A failed mechanism check is reported beside the primary result, never dropped.
- If the seal check fails, the runner refuses to start; the change is either reverted or documented in an amendment with a new seal.

## Validation scope

- Validated here: LOF from scikit-learn against Definitions 3 to 7 on random 2-d data; torus distances; the decision rule on constructed inputs; seal and overwrite refusal.
- Not validated: any claim about non-uniform data, real datasets, d above 8, or MinPts above 30 in 8 dimensions. The result speaks to sampling noise on boundary-free homogeneous data, which is the part of Guideline 1 this design isolates; it does not test Guideline 2 or the maximum-over-range ranking.
- The baseline matched Figure 8 within tolerance on 3 of 3 development seeds; Figure 7 matched on 2 of 3 checks (BASELINE_FIDELITY.md).

## Unrun

- The extension itself: `cd <package> && PYTHONPATH=../../toolkit environment/.venv/bin/python scripts/run_extension.py`, through `python3 -m prt heavy`.
- Independent validator and clean rerun (later stages).
- Section 3 DS1 and Section 7.1 secondary checks, not run at quick depth.
- Novelty search, not done at quick depth.
