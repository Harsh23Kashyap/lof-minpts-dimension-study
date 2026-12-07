# Data and licenses

## Data

- Every dataset in this package is synthetic. The scripts generate it from fixed seeds: uniform points on the unit torus and in the unit cube (2,000 per sample, 2, 4 and 8 dimensions, seeds 1000 to 1008) for the extension, and the Figure 7 and Figure 8 setups on development seeds 0, 1 and 2 for the baseline. PROTOCOL.md states the generation rule; src/lofkit.py implements it.
- The paper publishes no coordinates, so the baseline data was regenerated from the sizes the paper states (clusters of 10, 35 and 500 objects for Figure 8; 500 points for the Figure 7 cluster, whose size the paper does not state).
- No third-party dataset, no personal data and no downloaded data are used.
- The outputs in results/ were produced by this package's code and are released under the same MIT license as the code.

## Paper

Breunig, Kriegel, Ng, Sander, "LOF: Identifying Density-Based Local Outliers", Proc. ACM SIGMOD 2000, https://doi.org/10.1145/342009.335388. ACM copyright. It was read for study from the authors' PDF (SOURCES.md gives the archived URL and sha256) and is not included in this package. Short quotations in the documentation cite it.

## Code and tools

| Component | Version | License | Use |
|---|---|---|---|
| This package's code | 1.0.0 | MIT (LICENSE) | data generation, analysis, runners, validator, tests, website |
| scikit-learn | 1.9.1 | BSD 3-Clause | LocalOutlierFactor computes LOF |
| numpy | 2.3.5 | BSD 3-Clause | arrays and random numbers |
| scipy | 1.18.1 | BSD 3-Clause | polygamma for the predicted k-distance spread and scipy.stats in src/analysis.py |
| pytest | 9.0.2 | MIT | tests |
| Vite | 7.3.8 | MIT | builds website/dist |
| TypeScript | 5.9.3 | Apache License 2.0 | type-checks website/src |

Python packages are pinned in environment/uv.lock and installed unchanged from their released wheels; npm packages are pinned in website/package-lock.json. None of their code is copied into this package's source files. THIRD_PARTY_NOTICES.md holds the notices.
