# Baseline fidelity

Written on 2026-12-02 before the baseline ran. Reported, Ours and Tolerance were not edited after the run; the run's results are in Verdict.

The authors release no code, outputs, logs or coordinates, so this is the smallest run that can show the reported ordering, on a development slice only (seeds 0, 1 and 2). No evaluation-cohort seed is generated here.

## Reported

Figure 8 and the Section 6 text (pages 8 and 9). Three 2-d clusters: S1 of 10 objects, S2 of 35, S3 of 500; LOF for one object of each over MinPts 10 to 50.

- S3 objects are never outliers: LOF close to 1 over the whole range.
- S1 objects are strong outliers for MinPts 10 to 35, and their LOF drops after that.
- S2 objects are not outliers until MinPts 45 and are outliers from 45.
- Counting statements: S2 neighbourhoods start to include S1 objects from MinPts 36, and at MinPts 45 the 45 objects of S1 and S2 together start to include S3 objects.

Figure 7 and the text beside it (page 8), secondary. One 2-d Gaussian cluster of unstated size, MinPts 2 to 50: the maximum LOF drops at first and then levels off (read from plot: about 2.9 at the smallest MinPts, about 2.0 near MinPts 6, then near 2.4); the mean stays near 1; the standard deviation of LOF stabilises once MinPts is at least 10.

## Ours

- Code: scikit-learn 1.9.1 `LocalOutlierFactor(n_neighbors=MinPts)`, one fit per MinPts; LOF is minus `negative_outlier_factor_`. It keeps exactly MinPts neighbours, excludes the object itself and adds 1e-10 to the mean reachability distance. The data is continuous, so ties and duplicates have probability zero.
- Figure 8 data, regenerated: each cluster uniform in a disc. Centres and radii read from plot (the Figure 8 inset, in unit-square coordinates): S1 centre (0.26, 0.88), radius 0.02; S2 centre (0.535, 0.88), radius 0.04; S3 centre (0.44, 0.29), radius 0.10. Sizes 10, 35 and 500 from the text.
- Statistic: for each cluster and MinPts, the median LOF over the cluster's members, so no single object is hand-picked. Per-object curves are saved too.
- Counting statistic: for each S2 object, the first MinPts at which its MinPts-neighbourhood holds an S1 object; for each S1 or S2 object, the first MinPts at which it holds an S3 object. The median over objects is reported.
- Figure 7 data, regenerated: 500 points from a 2-d standard normal; the size is my choice. MinPts 2 to 50.
- Development slice: seeds 0, 1 and 2, one dataset per seed for each figure.

## Tolerance

Stated before the run. The Figure 8 checks must hold on all 3 development seeds:

- T1: S3 median LOF within 0.9 to 1.1 at every MinPts from 10 to 50.
- T2: S1 median LOF at least 1.5, and above both the S2 and S3 medians, at every MinPts from 10 to 34.
- T3: S2 median LOF at most 1.2 at every MinPts from 10 to 44.
- T4: S2 median LOF at MinPts 50 at least 1.5, and the first MinPts from 35 upward at which the S2 median exceeds 1.2 lies in 44 to 47.
- T5: the S1 drop (first MinPts from 10 upward at which the S1 median falls below 1.5) lies in 35 to 37; the median first MinPts at which an S2 neighbourhood holds an S1 object lies in 35 to 37 (paper 36); the median first MinPts at which an S1 or S2 neighbourhood holds an S3 object lies in 44 to 46 (paper 45). Under Definition 4 counting I expect 35, 35 and 45; the window of one either side covers the paper's counting.

The Figure 7 checks must hold on at least 2 of the 3 seeds, because the cluster size is unknown:

- F1: the maximum LOF at MinPts 2 exceeds the smallest maximum over MinPts 3 to 10.
- F2: the largest step-to-step change of the standard deviation of LOF over MinPts 11 to 50 is smaller than the largest over MinPts 3 to 10.
- F3: the mean LOF lies within 0.95 to 1.15 at every MinPts from 2 to 50.

If a check fails, the geometry is not retuned to pass it. The failure is recorded here with its numbers, and the extension's link to the paper is weakened in PROTOCOL.md.

## Verdict

Filled on 2026-12-02 from results/baseline/checks.json (sha256 0882cec1e76751d043220a4aaf99299a093c910b87750e2a8e49db537b67e52b), produced by scripts/run_baseline.py with one gzip receipt per worker call. Label: actual local execution, development slice only.

Figure 8: within tolerance. T1 to T5 hold on 3 of 3 seeds.

- S3 median LOF stays within 1.002 to 1.013 over MinPts 10 to 50 (all seeds).
- S1 median LOF over MinPts 10 to 34 ranges from 1.73 to 4.47 and is above the S2 and S3 medians at every one of those 25 MinPts values; it falls below 1.5 at MinPts 35 on 3 of 3 seeds.
- S2 median LOF is at most 1.035 over MinPts 10 to 44, first exceeds 1.2 at MinPts 45 on 3 of 3 seeds, and reaches 2.34 to 2.49 at MinPts 50.
- Counting: the median S2 object first holds an S1 object at MinPts 35 (paper: 36), and the median S1 or S2 object first holds an S3 object at MinPts 45 (paper: 45), on 3 of 3 seeds. Definition 4 counting predicts both numbers, so the paper's 36 is the off-by-one; counting the object as its own neighbour would give 36 but then 46 for the second transition.

Figure 7: outside tolerance on one check. F1 to F3 all hold on 1 of 3 seeds; the rule needed 2.

- F1 holds on 3 of 3: the maximum LOF at MinPts 2 is 5.08, 4.75 and 3.86 against a smallest maximum over MinPts 3 to 10 of 2.46, 2.95 and 2.15. The plotted heights in the paper (about 2.9 at the smallest MinPts) differ, as expected with an unknown cluster size.
- F2 holds on 3 of 3: the largest step of the standard deviation is 0.132, 0.126 and 0.087 over MinPts 3 to 10, against 0.0038, 0.0037 and 0.0018 over MinPts 11 to 50.
- F3 fails on 2 of 3: the mean LOF at MinPts 2 is 1.157 and 1.177 (seed 2: 1.133). From MinPts 3 upward the mean is at most 1.124 on every seed.
- Decision: not retuned. The miss sits at MinPts 2 only, below the range Guideline 1 recommends, against a "near 1" read from a plot of a cluster whose size is unstated. Figure 7 is recorded as partly reproduced. The extension does not use the mean LOF; it relies on the Figure 8 ordering and on LOF noise falling with MinPts, which F2 and the power check support.
