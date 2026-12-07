# Extension ideas

## Candidates

1. Dimension transfer of Guideline 1. Measure LOF's noise on homogeneous data with no border (uniform points on a periodic unit torus) in 2, 4, 8 and 16 dimensions, and find the MinPts each dimension needs to match the 2-d noise level at MinPts 10. Cost: under a minute per dimension at 2,000 points. Chosen.
2. Integer window law for Figure 8. Over random cluster sizes m < n and random separations, check that the small cluster's LOF drops at MinPts n and that both clusters rise at m + n under Definition 4 counting. This settles the 36 versus 35 discrepancy but adds little beyond it.
3. Maximum over a range against one MinPts. Plant micro-clusters of 2 to 45 objects near a large cluster and compare how many of their objects reach the top of the ranking under max LOF over MinPts 10 to 50 and under LOF at MinPts 20 (the scikit-learn default). Mostly predictable from the cluster-size argument the paper already makes.
4. Ties and duplicates. On integer-valued data, compare Definition 4 (keep every tied neighbour) with scikit-learn's exact-k neighbours, and measure how much LOF changes when the input rows are permuted.
5. Border share. In a unit cube the share of points within 0.05 of a face is 1 - 0.9^d (19 percent at d = 2, 57 percent at d = 8). Compare LOF's upper tail on the cube and on the torus to see how much of it comes from the border rather than sampling noise. Kept as a secondary measure of candidate 1.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is reference [14] of the LOF paper: Knorr and Ng, "Finding Intensional Knowledge of Distance-based Outliers", Proc. VLDB 1999, pages 211 to 222, cited in Section 8 for outliers that are outlying in some dimensions only. It studies explanation over subsets of dimensions, not the noise of a density ratio against dimension. Inside the LOF paper itself the only higher-dimensional evidence is the one-sentence 64-d colour-histogram experiment in Section 7. Because no search was run, the extension claims no novelty, only a measurement.

## Chosen hypothesis

Candidate 1.

Mechanism. On homogeneous data LOF departs from 1 only through sampling noise in the k-distances it averages. For a Poisson process the volume of the k-nearest-neighbour ball follows a Gamma(k) law, and the k-distance is the d-th root of that volume, so the relative spread of log k-distance is sqrt(trigamma(k)) / d: 0.162 at k = 10 in 2 dimensions and 0.041 in 8 dimensions. If LOF's noise follows the k-distance noise, its excess over 1 shrinks roughly as 1/d at fixed MinPts.

Competing mechanism. As dimension grows the nearest-neighbour relation becomes more one-sided: some points appear in few other points' neighbour lists, and their own neighbours' densities are taken from a different region of the sample. That would inflate the upper tail of LOF even as the typical k-distance noise shrinks.

Predictions that can be told apart, at MinPts 10 on the torus, comparing 8 dimensions with 2:

- Concentration holds: the upper-tail excess ratio R (defined in PROTOCOL.md) is well below 1, near 0.25 if the 1/d scaling is exact, and the MinPts needed in 8 dimensions to match the 2-d noise at MinPts 10 is below 10. Guideline 1 is then conservative away from the plane.
- One-sided neighbour lists dominate: R is above 1 and the matching MinPts is above 10. Guideline 1 is then too low away from the plane.
- Neither dominates: R lies inside the equivalence margin around 1 and the guideline transfers unchanged.
