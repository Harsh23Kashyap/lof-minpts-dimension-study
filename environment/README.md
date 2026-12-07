# Environment setup on a fresh machine

Needs Python 3.14 and uv (any recent release; 0.11.31 was used). CPU only; no GPU, no Docker, no credentials.

```
cd environment
uv sync --frozen
cd ..
```

`uv sync --frozen` installs exactly the versions in `uv.lock` into `environment/.venv` and refuses to re-resolve. If Python 3.14 is not on the PATH, pass it with `--python /path/to/python3.14`.

Check the install:

```
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

Expect 18 passed. The scripts import the research toolkit's `prt` package from `../../toolkit`; set `PRT_TOOLKIT` to its folder if the layout differs.

Runs, from the package folder:

- `environment/.venv/bin/python scripts/run_baseline.py`: development-slice baseline (writes results/baseline/ once).
- `environment/.venv/bin/python scripts/power_check.py`: development-slice power check (writes results/power-check/ once).
- `environment/.venv/bin/python scripts/run_extension.py`: the sealed extension. It refuses to start unless results/freeze.json matches every sealed file, and refuses to overwrite results/extension/.
