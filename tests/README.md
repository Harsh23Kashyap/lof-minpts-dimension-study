# tests

Unit tests for src/ and the runners. test_lofkit.py checks torus and cube distances, LOF against the paper's definitions, the Figure 8 cluster sizes, the first MinPts at which a neighbourhood reaches another cluster, independent seed streams and the predicted k-distance spread. test_runner.py checks that the runner refuses to start without the seal, with a changed sealed file or with an existing output, that the worker refuses to overwrite, and the decision labels, discordant counts, mechanism check, matching MinPts and summary. Both files are sealed in results/freeze.json.

Run from the package folder:

```
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

Expected: 18 passed.
