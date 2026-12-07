# src

Library code for the study, imported by scripts/ and tests/. Both files are sealed in results/freeze.json; do not edit them.

- lofkit.py: data generators (the Figure 8 clusters, the Figure 7 Gaussian cluster, uniform points for the torus and the cube), torus and cube distances, LOF from scikit-learn 1.9.1, neighbour tables, the upper-tail excess and the predicted spread of log k-distance.
- analysis.py: the analysis fixed in PROTOCOL.md: the ratio R of upper-tail excess between two dimensions with its 95 percent interval, the discordant-pair counts, the decision rule, the mechanism check and the matching MinPts.

There is nothing to run here directly. `environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests` from the package folder tests both files.
