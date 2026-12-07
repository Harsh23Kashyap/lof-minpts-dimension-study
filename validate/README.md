# validate

validate_extension.py recomputes the primary result from the raw extension files without importing anything from src/ or scripts/. It uses the standard library only; numpy is needed only for `--spot`.

From the package folder:

- `python3 -B validate/validate_extension.py` runs 9 checks (10 with `--spot`) and 13 planted corruptions and prints the summary (expect `"passed": true`). Add `--out <new file>` to write the full record; it refuses to overwrite an existing file. The saved record is results/extension-validation.json.
- `--spot` regenerates 3 samples by the protocol's data rule and recomputes LOF from Definitions 3 to 7 of the paper, with ties kept.
- `--check-dir results/rerun` recomputes the result from another run folder and lists any mismatch with its summary.json (expect `"mismatches": []`).
