# Substance

## What an expert learns

On uniform data with no border, LOF's upper-tail noise at MinPts 10 falls with dimension at the rate of the k-distance noise (8-d over 2-d ratio 0.233, 95 percent interval 0.217 to 0.250, against 0.25 from a Gamma model), so Guideline 1 is conservative there, but with the border kept the excess at 8 dimensions is 4.51 times the torus value.

## Strongest objection

The torus removes the border. In the unit cube at 8 dimensions the excess at MinPts 10 is 4.51 times the torus value, and the MinPts that matches the 2-d noise level is 30, at the top of the grid. Real 8-d data has borders, clusters and uneven density, and none of those were tested, so the result covers only the sampling-noise part of Guideline 1 and gives no license to lower MinPts on real data. A smaller point: with 2,000 points per sample the expected 8-d k-nn radius is 0.43 at MinPts 10, close to the torus limit of 0.5.

## Auditor verdict

Accept. The claim is narrow and stated with its limit: on boundary-free uniform data the 8-d over 2-d ratio is 0.233 (0.217 to 0.250, 9 samples per dimension, 0 of 9 pairs discordant), the protocol was sealed before the run, a separately written validator passed 10 of 10 checks and rejected 13 of 13 planted corruptions, and a clean rerun matched bit for bit. The border result (4.51 times the torus value at 8 dimensions) sits next to it on the page and in the email. Not checked at quick depth: novelty (no search was run), real or clustered data, and the paper's Section 3 and Section 7.1 examples.
