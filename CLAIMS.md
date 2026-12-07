# Claims

Every sentence and number that may appear on the site or in the email. The machine-readable copy, with display values, is claims.json. Labels follow the package standard.

E is the upper-tail excess: the 99th percentile of LOF in one sample, minus 1. R is the ratio of geometric means of E over the 9 evaluation seeds (1000 to 1008), 8 dimensions over 2, on the unit torus at MinPts 10.

- C1 (clean rerun). On uniform data with no border, LOF's upper-tail excess at MinPts 10 in 8 dimensions is 0.233 times its 2-d value (95 percent interval 0.217 to 0.250, 9 samples of 2,000 points per dimension). Evidence: results/extension/summary.json#/primary/R and #/primary/ci, recomputed in results/extension-validation.json, matched in results/rerun.json.
- C2 (clean rerun). In 0 of 9 seed pairs was the 8-d excess at or above the 2-d excess. Evidence: results/extension/summary.json#/primary/discordant_down.
- C3 (clean rerun). In the control, the paper's own 2-d setting at MinPts 10, the median excess is 0.152 (range 0.146 to 0.192); at 8 dimensions it is 0.037 (range 0.034 to 0.039). Evidence: the 9 values of q99_excess at minpts 10 in results/extension/raw-torus-d2.json and raw-torus-d8.json, which the clean rerun matched bit for bit. The median and range were taken from those 9 values in the writing stage with the Python statistics module; summary.json does not store them.
- C4 (clean rerun). The sealed decision rule labels the result concentration supported, and the predicted ratio of 0.25 lies inside the interval, at its upper edge. Evidence: results/extension/summary.json#/primary/label and #/primary/contains_quarter; the rule is in PROTOCOL.md.
- C5 (clean rerun). The spread of log k-distance in 8 dimensions is 0.255 times its 2-d value, against 0.25 from a Gamma model, and the LOF ratio is 0.913 times that, inside the sealed window of 2/3 to 1.5. Evidence: results/extension/summary.json#/mechanism_check.
- C6 (clean rerun). From 2 to 4 dimensions the ratio is 0.472 (95 percent interval 0.439 to 0.507), against a predicted 0.5. Evidence: results/extension/summary.json#/secondary/R_d4_over_d2.
- C7 (clean rerun). On the torus, MinPts 6 at 4 dimensions and MinPts 3 at 8 dimensions match the 2-d noise level at MinPts 10. Evidence: results/extension/summary.json#/secondary/matching_minpts.
- C8 (clean rerun). With the border kept, in the unit cube, the excess at MinPts 10 is 1.31, 2.19 and 4.51 times the torus value at 2, 4 and 8 dimensions. Evidence: results/extension/summary.json#/secondary/border_share.
- C9 (clean rerun). In the cube the matching MinPts is 25, 15 and 30, and these values are fragile: from MinPts 20 on, every cube median lies within 0.01 of the 2-d torus reference. Evidence: results/extension/summary.json#/secondary/matching_minpts; the 9 cube medians at MinPts 20, 25 and 30 from raw-cube-d2.json, raw-cube-d4.json and raw-cube-d8.json lie between 0.142 and 0.155 against the 0.152 reference, the farthest 0.0097 away (d = 4, MinPts 20), checked in the writing stage.
- C10 (clean rerun). The competing explanation predicted a ratio above 1; the median k-nn in-degree among the top 1 percent of LOF is 5 at 2 dimensions and 4 at 8. Evidence: results/extension/summary.json#/secondary/in_degree; the prediction is in PROTOCOL.md.
- C11 (actual local execution). Figure 8 of the paper reproduced within the preregistered tolerance on 3 of 3 development seeds; Definition 4 counting puts the S2 transition at MinPts 35 where the paper reports 36. Evidence: results/baseline/checks.json, BASELINE_FIDELITY.md.
- C12 (actual local execution). Figure 7 reproduced in part: the check that mean LOF stays within 0.95 to 1.15 failed on 2 of 3 seeds, only at MinPts 2 (1.157 and 1.177). Evidence: results/baseline/checks.json, BASELINE_FIDELITY.md.
- C13 (separately implemented local validation). A separately written validator recomputed the result from the raw files and passed 10 of 10 checks, rejecting 13 of 13 planted corruptions. Evidence: results/extension-validation.json.
- C14 (clean rerun). A clean rerun of all 6 worker calls matched bit for bit: 3,532 floats and 1,098 exact fields. Evidence: results/rerun.json.
- C15 (unrun). Not tested: non-uniform or real data, more than 8 dimensions, MinPts above 30 in 8 dimensions, the paper's Section 3 and Section 7.1 examples, and a novelty search. Evidence: PROTOCOL.md, Validation scope and Unrun.

The clean rerun used the same locked environment, not one rebuilt from environment/uv.lock, so no claim carries the label fresh reproduced.
