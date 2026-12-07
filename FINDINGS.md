# Findings: LOF's MinPts guideline on boundary-free data in 2, 4 and 8 dimensions

Paper: Breunig, Kriegel, Ng, Sander, "LOF: Identifying Density-Based Local Outliers", SIGMOD 2000. Question: Guideline 1 in Section 6 sets MinPts at 10 or more, from 2-d examples. On uniform data with no border, is LOF's upper-tail noise at MinPts 10 in 8 dimensions smaller than, equal to or larger than in 2 dimensions?

## Primary result

On the unit torus (uniform points, periodic distance, so no border), at MinPts 10, the upper-tail excess E (99th percentile of LOF minus 1) in 8 dimensions is 0.233 times its 2-d value: R = 0.233, 95 percent interval 0.217 to 0.250. Each dimension has 9 samples of 2,000 points (seeds 1000 to 1008, never used before the seal). In 0 of 9 seed pairs was E at d = 8 at or above E at d = 2.

The sealed decision rule labels this "concentration supported": the upper bound is below 0.8 and no more than 1 of the 9 pairs is discordant. The half-width on log R is 0.071, within the 0.10 precision floor fixed before the run. The predicted value of 0.25 lies inside the interval at its upper edge (0.2503), and the point estimate is 7 percent below it.

Evidence: actual local execution, checked by a separately implemented validator (10 of 10 checks passed, 13 of 13 planted corruptions rejected) and matched by a clean rerun of all 6 worker calls (3,532 floats equal bit for bit, 1,098 exact fields equal).

## Control

The control is the paper's own setting for Guideline 1: d = 2 at MinPts 10, with the same 9 seeds, 2,000 points per sample, code and statistic. There the median E over 9 samples is 0.152 (range 0.146 to 0.192). At d = 8 the median is 0.037 (range 0.034 to 0.039). The largest of the 9 values at d = 8 is below the smallest of the 9 at d = 2.

## Mechanism check

The spread of log k-distance at MinPts 10 in 8 dimensions is 0.255 times its 2-d value. A Gamma model of the k-nearest-neighbour ball predicts exactly 0.25, and the sealed pass window was 0.225 to 0.275. R divided by that ratio is 0.913, inside the sealed window of 2/3 to 1.5. Both parts passed, so on this data LOF's tail noise falls with dimension at about the rate of the k-distance noise.

The competing explanation, one-sided neighbour lists that inflate the tail in higher dimensions, predicted R above 1. The whole interval lies below 1, so that prediction does not hold on this data. The median k-nn in-degree at MinPts 10 is 10 in every dimension. Among the top 1 percent of LOF it is 5, 5 and 4 at d = 2, 4 and 8, so low in-degree at the top of the ranking is already there in 2 dimensions and changes little.

## Secondary measures

- R for d = 4 over d = 2 is 0.472 (95 percent interval 0.439 to 0.507). The mechanism predicts 0.5.
- Matching MinPts, the smallest grid value whose median E is at or below the 2-d torus median at MinPts 10: on the torus 10 at d = 2 (the reference itself), 6 at d = 4 and 3 at d = 8.
- In the unit cube, the same points with plain distance so the border stays: matching MinPts is 25, 15 and 30 at d = 2, 4 and 8, the last at the top of the grid. These values are fragile. From MinPts 20 on, the 9 cube medians (3 dimensions, 3 MinPts values) lie between 0.142 and 0.155, within 0.01 of the 0.152 reference. At d = 8 the median is 0.1522 at MinPts 25 and 0.1513 at MinPts 30.
- Cube E over torus E at MinPts 10 is 1.31, 2.19 and 4.51 at d = 2, 4 and 8. With a border, the shrinkage measured on the torus does not carry over.
- The ratio of the LOF standard deviation, d = 8 over d = 2, at MinPts 10 is 0.288.

## Reproduction of the paper's figures

Development seeds 0, 1 and 2 only, actual local execution, checked against tolerances written before the run.

- Figure 8 (clusters of 10, 35 and 500 objects): within tolerance on 3 of 3 seeds. The S1 median LOF falls below 1.5 at MinPts 35. The median S2 object first holds an S1 object in its neighbourhood at MinPts 35, where the paper reports 36. The median S1 or S2 object first holds an S3 object at MinPts 45, as in the paper. Counting by Definition 4 gives 35 and 45. Counting each object as its own neighbour gives 36 but then 46, so the one-step difference comes from the counting convention.
- Figure 7 (one Gaussian cluster): reproduced in part. The paper does not state the cluster size, so 500 points were used. F1 (the maximum LOF at MinPts 2 is above the lowest maximum over MinPts 3 to 10) and F2 (the standard deviation of LOF moves less from step to step over MinPts 11 to 50 than over 3 to 10) hold on 3 of 3 seeds.

## What failed

- Figure 7 check F3, mean LOF within 0.95 to 1.15 at every MinPts from 2 to 50, failed on 2 of 3 seeds, only at MinPts 2 (1.157 and 1.177; seed 2 gave 1.133). From MinPts 3 up the mean is at most 1.124 on every seed. The geometry was not retuned. The extension does not use the mean LOF.
- In the extension nothing failed: 6 of 6 worker calls exited 0 and the mechanism check passed. The first clean-rerun attempt never started, because it was cancelled while waiting for a compute slot. The second attempt ran once and matched.

## Limits

- Uniform data only, 2,000 points per sample, d of 2, 4 and 8, MinPts from 2 to 30. Nothing here covers non-uniform data, real datasets, d above 8 or MinPts above 30 in 8 dimensions.
- The torus isolates sampling noise, the part of Guideline 1 this design tests. It does not test Guideline 2 or ranking by the maximum LOF over a MinPts range. Real data has borders, and in the cube the 8-d excess at MinPts 10 is 4.51 times the torus value, so the result is no reason to lower MinPts on real data.
- In 8 dimensions the expected k-nn radius is 0.43 at MinPts 10 and 0.50 at MinPts 30, against the torus limit of 0.5, which is why the grid stops at 30.
- The unit of analysis is one sample (seed and dimension). Objects inside a sample are not treated as independent.
- The clean rerun used the same locked environment, not a rebuilt one, so this is a clean rerun and not a fresh reproduction.
- Novelty was not searched at this depth.

## Unrun

- The paper's Section 3 DS1 example and Section 7.1 examples, kept as secondary checks. No script was written for them.
- A novelty search for prior work on LOF noise and dimension.
- A fresh reproduction in an environment rebuilt from environment/uv.lock.

## Evidence

- Primary and secondary numbers: results/extension/summary.json, per-sample values in results/extension/raw-torus-d2.json, raw-torus-d4.json, raw-torus-d8.json and the three cube files.
- Validation: results/extension-validation.json (validate/validate_extension.py).
- Clean rerun: results/rerun.json.
- Baseline: results/baseline/checks.json and BASELINE_FIDELITY.md.
- Sealed design: PROTOCOL.md, sealed in results/freeze.json.
