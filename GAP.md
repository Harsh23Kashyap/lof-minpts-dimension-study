# Gap analysis: LOF and its MinPts guidance

Paper: Breunig, Kriegel, Ng, Sander, "LOF: Identifying Density-Based Local Outliers", Proc. ACM SIGMOD 2000. Read at express depth: 9 of 12 pages read, 3 skimmed (see READ_COVERAGE.json).

## Demonstrated

- LOF (Definitions 3 to 7) gives each object a degree of outlierness from the ratio of its local reachability density to that of its MinPts nearest neighbours. MinPts is the only parameter.
- Lemma 1 and Theorem 1 bound LOF; an object deep in a tight cluster has LOF close to 1.
- Section 6, Figure 7 (page 8): one 2-d Gaussian cluster, MinPts 2 to 50. LOF is not monotone in MinPts; the maximum drops at first and then levels off; "the standard deviation of LOF only stabilizes when MinPtsLB is at least 10". The cluster size and variance are not stated.
- Section 6, Figure 8 (page 9): 2-d clusters S1 (10 objects), S2 (35) and S3 (500), MinPts 10 to 50. S3 objects are never outliers; S1 objects are strong outliers for MinPts 10 to 35; S2 objects are outliers from MinPts 45. Positions and spreads are shown only as an inset sketch.
- Section 6, uniform data: "for MinPts less than 10, there can be objects whose LOF are significant greater than 1". No dataset size and no values are given.
- From these examples the paper sets Guideline 1 (MinPtsLB at least 10; "10 to 20 appears to work well") and ranks objects by the maximum LOF over a MinPts range.
- Assumptions: Euclidean distance, no duplicate objects, and 2-d data for every Section 6 example. The only higher-dimensional evidence is one sentence on a 64-d colour-histogram set (local outliers up to LOF 7, no further numbers).

## Reproducible here

- Figure 8 ordering and its transition points, on clusters regenerated from the stated sizes with centres and radii read from the inset sketch (read from plot), using scikit-learn 1.9.1 `LocalOutlierFactor` at every MinPts from 10 to 50. Seconds of CPU.
- Figure 7's qualitative claims (early drop of the maximum, settling of the standard deviation from MinPts 10) on a regenerated 2-d Gaussian of 500 objects; the size is my choice because the paper does not state it.
- Not reproducible: exact plotted heights (coordinates are not published), Sections 7.2 and 7.3 (player data not distributed), Section 7.4 (wall-clock timing on 2000 hardware, excluded).

## Weakness

- Guideline 1 is drawn from 2-d examples only. Nothing in Section 6 checks whether MinPts 10 also keeps LOF from fluctuating in 4, 8 or 16 dimensions, although Section 7 applies LOF to 64-d data.
- The Gaussian and uniform examples mix two effects: real density gradients (Gaussian tails, cluster borders) and pure sampling noise. Guideline 1 is about the noise, so a test needs data with no density gradient and no border.
- Counting detail: under Definition 4 an S2 object has 34 other S2 objects, so its 35th neighbour already lies outside S2; the text says this happens from MinPts 36. The same counting gives the stated 45 for S1 and S2 together. One of the two numbers is off by one.
- Wording: page 8 says "the LOFs of the objects in S1 and S3 change more wildly" right after calling S3 stable; S2 is probably meant.
- scikit-learn keeps exactly k neighbours (ties broken arbitrarily) and adds 1e-10 to the mean reachability distance; Definition 4 keeps all tied objects. This matters only with ties or duplicates, which the regenerated continuous data does not have.

## Prior work

- Within the paper: no dimension analysis of Guideline 1. Section 8 names high-dimensional data only as a reason to explain outliers per subspace and to speed up k-nn search.
- Later work: not searched (quick depth). The closest work met in the reading is the paper's reference [14], Knorr and Ng, "Finding Intensional Knowledge of Distance-based Outliers", VLDB 1999, which asks in which subsets of dimensions an outlier is outlying, not how LOF's noise depends on dimension. Any later study of LOF noise against dimension is unchecked, so the extension makes no novelty claim.

## Outcomes

- Useful: a measured ratio, with a confidence interval, between the upper-tail LOF noise at MinPts 10 in 8 dimensions and in 2 dimensions on boundary-free homogeneous data, plus the smallest MinPts in each dimension that matches the 2-d noise level at MinPts 10. Either direction is useful: it says whether Guideline 1 is conservative, adequate or too low away from the plane.
- Tie: the ratio falls inside the equivalence margin stated in PROTOCOL.md, so dimension does not change the guideline on this data.
- Failure: the regenerated Figure 8 ordering does not appear (the link between this code and the paper breaks), or the seed-to-seed spread is too wide for the interval to separate the hypotheses, which is reported as inconclusive.
