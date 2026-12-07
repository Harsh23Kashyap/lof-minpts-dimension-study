# LOF's MinPts guideline on boundary-free data in 2, 4 and 8 dimensions

An independent study of "LOF: Identifying Density-Based Local Outliers" (Breunig, Kriegel, Ng, Sander, Proc. ACM SIGMOD 2000, https://doi.org/10.1145/342009.335388); not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

## What this is

The paper defines the local outlier factor (LOF) and, in Section 6, gives Guideline 1: use MinPts of at least 10, because with fewer neighbours some objects in a uniform cluster can get LOF values well above 1. The examples behind the guideline are 2-dimensional. This package reproduces two of the paper's Section 6 figures, then measures how LOF's noise at MinPts 10 changes with dimension on uniform data, and ships a small website with a seed bench for the measured samples.

## Question

On uniform data with no border, is LOF's upper-tail noise at MinPts 10 in 8 dimensions smaller than, equal to or larger than in 2 dimensions?

E is the upper-tail excess: the 99th percentile of LOF in one sample, minus 1. R is the ratio of the geometric means of E over 9 seeds, 8 dimensions over 2, on the unit torus (periodic distance, so no point sits near a border) at MinPts 10.

## Finding

- R = 0.233, 95 percent interval 0.217 to 0.250. Each dimension has 9 samples of 2,000 points (seeds 1000 to 1008). In 0 of 9 seed pairs was the 8-d excess at or above the 2-d excess. The rule sealed before the run labels this "concentration supported".
- Control, the paper's own setting (2 dimensions, MinPts 10, same seeds and code): median E 0.152 (range 0.146 to 0.192), against 0.037 (range 0.034 to 0.039) at 8 dimensions.
- Mechanism check: the spread of log k-distance at 8 dimensions is 0.255 times its 2-d value, against 0.25 from a Gamma model of the k-nearest-neighbour ball, and R is 0.913 times that ratio, inside the sealed window of 2/3 to 1.5. The competing explanation, one-sided neighbour lists, predicted R above 1.
- With the border kept (unit cube, plain distance), E at MinPts 10 is 1.31, 2.19 and 4.51 times the torus value at 2, 4 and 8 dimensions. The shrinkage on the torus does not carry over to data with a border.

FINDINGS.md has every number. CLAIMS.md and claims.json list the 15 claims with their evidence files.

## What was reproduced, extended and built

- Reproduced (development seeds 0, 1 and 2): Figure 8, clusters of 10, 35 and 500 objects, within tolerance on 3 of 3 seeds. Counting neighbours by Definition 4 puts the S2 transition at MinPts 35 where the paper reports 36. Figure 7, one Gaussian cluster, in part: the check that mean LOF stays within 0.95 to 1.15 failed on 2 of 3 seeds, only at MinPts 2 (1.157 and 1.177). The paper does not state that cluster's size; 500 points were used.
- Extended and measured: the torus and cube study above, 2 geometries by 3 dimensions by 9 seeds, 12 MinPts values from 2 to 30, design sealed in PROTOCOL.md before the run.
- Built: a one-page website (website/) with a seed bench: pick a seed, a geometry and a MinPts value, compare two seeds, open an evidence sheet, and export a case file that website/tools/check_export.py checks against the raw results.

## How to run

All commands run from this folder. The scripts expect the research toolkit's `prt` package at `../../toolkit`; set `PRT_TOOLKIT` to its folder if it lives elsewhere.

Install (Python 3.14 and uv, CPU only):

```
cd environment && uv sync --frozen && cd ..
```

Tests (expect 18 passed):

```
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

Validator on the saved outputs (standard library only; prints `"passed": true` and 13 of 13 planted corruptions rejected; `--out` writes a new record and refuses to overwrite one):

```
python3 -B validate/validate_extension.py --out "$(mktemp -d)/validation.json"
python3 -B validate/validate_extension.py --check-dir results/rerun
```

Clean rerun: `scripts/rerun_extension.py` reruns all 6 worker calls into results/rerun/ and compares them with results/extension/. It refuses to start if the seal in results/freeze.json is broken or if results/rerun/ exists, and must be started with `-B` and `PYTHONPYCACHEPREFIX` set to `results/rerun/pycache-never-created` inside this folder (its docstring has the command). To repeat it, work in a copy of this folder without results/rerun/.

Website (Node and npm; the build reads the raw results and writes website/public/data.json, then website/dist/):

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

`npm run preview` serves on 127.0.0.1 only. `SITE_BASE` sets the path the site is served under (default `./`).

## Evidence labels

- clean rerun: the extension numbers. A second run of all 6 worker calls in the same locked environment matched bit for bit (3,532 floats and 1,098 exact fields).
- actual local execution: the Figure 7 and Figure 8 reproductions.
- separately implemented local validation: validate/validate_extension.py, written from PROTOCOL.md and Definitions 3 to 7 of the paper, which recomputed the result (10 of 10 checks passed).
- locally QA checked: the website (41 of 41 checks, Lighthouse lab scores on localhost).
- unrun: everything under Limits that says not tested.

No number carries the label fresh reproduced, because the environment was not rebuilt for the rerun.

## Limits

- Uniform data only, 2,000 points per sample, 2, 4 and 8 dimensions, MinPts 2 to 30. Nothing here covers non-uniform or real data, more than 8 dimensions or MinPts above 30 in 8 dimensions.
- The torus isolates sampling noise, the part of Guideline 1 this design tests. Guideline 2 and ranking by the maximum LOF over a MinPts range were not tested. Real data has borders, and in the cube the 8-d excess is 4.51 times the torus value, so the result gives no reason to lower MinPts on real data.
- In the cube the matching MinPts values (25, 15 and 30) are fragile: from MinPts 20 on, every cube median lies within 0.01 of the 2-d torus reference.
- In 8 dimensions the expected k-nn radius is 0.43 at MinPts 10, against the torus limit of 0.5.
- Not run: the paper's Section 3 DS1 example and Section 7.1 examples, a search for prior work on LOF noise and dimension, and a reproduction in a rebuilt environment.

## Licenses and credits

- Our code: MIT (LICENSE).
- scikit-learn 1.9.1 (BSD 3-Clause) computes LOF; Vite (MIT) and TypeScript (Apache 2.0) build the site; the design review used Unslop by Damir Sokolovsky (CC BY 4.0). See THIRD_PARTY_NOTICES.md.
- The paper is under ACM copyright and is not included; the data is synthetic and generated by the scripts. See DATA_AND_LICENSES.md.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
