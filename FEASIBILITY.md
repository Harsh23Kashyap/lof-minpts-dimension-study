# Feasibility

Checked 2026-12-02 on this laptop (Apple silicon, macOS, CPU only). Everything below was run unless marked as an estimate.

## Tools and versions

- Python 3.14.6 (Homebrew), uv 0.11.31.
- Locked by environment/uv.lock: scikit-learn 1.9.1, numpy 2.3.5, scipy 1.18.1, pytest 9.0.2, joblib 1.6.0, threadpoolctl 3.8.0, narwhals 2.30.0, cloudpickle 3.1.3, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pygments 2.21.0. No npm packages and no release binaries.

## Install commands used

```
cd environment
export UV_CACHE_DIR=<research root>/cache/uv
uv lock --python /opt/homebrew/bin/python3
UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen --python /opt/homebrew/bin/python3
```

`uv lock` resolved 14 packages in 0.5 s; `uv sync` downloaded scipy and scikit-learn wheels and installed 12 packages in 4.7 s.

## Pinned inputs

| Input | Pin |
|---|---|
| environment/uv.lock | sha256 55a6b2e8106bed5198dd7e20e0d367d165d1f62a55cb04a4b3429a7364001be6 |
| environment/pyproject.toml | sha256 4ac6838e4574e5628e36c2897602171792a1b42dbf51afdb303fad8826567ab1 |
| sklearn/neighbors/_lof.py as installed | sha256 cbf7b8319b41da4132a40c6d493ec5e732702e97ee66ec8ef1f5e84658b07a95, the same file read at tag 1.9.1 |
| Paper PDF (authors' copy, shared cache) | sha256 d6e378582bf7a0f6f9e34e2b11b0b4e7bc9016b4f20e5bc041760f6bb57cb566 |

Data: none downloaded. Every dataset is synthetic and generated from a seed by src/lofkit.py.

## Preflight results

- Tests: `python -m pytest -q -p no:cacheprovider tests` gave 18 passed in 4.16 s on the final run before the seal (an earlier 17-test run under `prt heavy` passed in 3.80 s), including LOF from scikit-learn matching a direct implementation of the paper's Definitions 3 to 7 at MinPts 3, 6 and 10 (relative tolerance 1e-6).
- Baseline, development slice (scripts/run_baseline.py): the Figure 8 worker took 0.415 s of compute for 3 seeds and 41 MinPts values (receipt 40.6 s, mostly the first import in a new environment); the Figure 7 worker took 0.402 s for 3 seeds and 49 MinPts values.
- Power check, development slice (scripts/power_check.py): 2,000 torus points with 3 MinPts values took 0.26 s per seed at d = 2 and 0.36 s per seed at d = 8.
- Every heavy call went through `python3 -m prt heavy`; the lock waits (up to about 4.5 minutes) are not compute.

## Fit of the sealed extension

Estimate, not measured: 54 worker records (9 seeds, 3 dimensions, 2 geometries) at 12 MinPts values each should take under 5 minutes of CPU, scaled from the power-check timings. Peak memory is one 2,000 by 2,000 distance matrix per worker (32 MB). Disk use for results is under 5 MB.
