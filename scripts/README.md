# scripts

Runners, all started from the package folder with the environment in environment/.venv. Each writes its output folder once and refuses to overwrite it.

- run_baseline.py: Figures 7 and 8 on development seeds 0, 1 and 2, into results/baseline/.
- power_check.py: the discriminating-power check on the development seeds, into results/power-check/.
- run_extension.py: the sealed extension (PROTOCOL.md), into results/extension/. It refuses to start unless results/freeze.json matches every sealed file.
- lof_worker.py: one compute call, used by the runners above. It writes one JSON file that must not exist yet.
- rerun_extension.py: the clean rerun into results/rerun/, compared field by field with results/extension/. Start it with `-B` and `PYTHONPYCACHEPREFIX` set to results/rerun/pycache-never-created inside the package folder.

The runners import the toolkit's `prt` package from `../../toolkit`, or from `PRT_TOOLKIT` when that is set. Example: `PYTHONPATH=../../toolkit environment/.venv/bin/python scripts/run_baseline.py`.
