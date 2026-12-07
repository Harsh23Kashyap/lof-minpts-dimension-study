"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
GEOMETRIES = ("torus", "cube")
DIMS = (2, 4, 8)
CLAIM_IDS = ("C1", "C2", "C3", "C8", "C10")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def raw_rel(geometry, d):
    return f"results/extension/raw-{geometry}-d{d}.json"


def project_cases(validated_inputs):
    """One entry per seed: E at every MinPts for each geometry and dimension, plus the MinPts 10 mechanism fields."""
    raws = {}
    sources = []
    for g in GEOMETRIES:
        for d in DIMS:
            rel = raw_rel(g, d)
            digest = sha256(os.path.join(PKG, rel))
            assert validated_inputs.get(rel) == digest, f"{rel} is not a validated input"
            raws[(g, d)] = json.load(open(os.path.join(PKG, rel)))["records"]
            sources.append({"file": rel, "sha256": digest})
    seeds = [r["seed"] for r in raws[("torus", 2)]]
    grid = [p["minpts"] for p in raws[("torus", 2)][0]["per_minpts"]]
    cases = []
    for i, seed in enumerate(seeds):
        case = {"seed": seed, "record_index": i}
        for g in GEOMETRIES:
            case[g] = {}
            for d in DIMS:
                rec = raws[(g, d)][i]
                assert rec["seed"] == seed and rec["geometry"] == g and rec["d"] == d
                assert [p["minpts"] for p in rec["per_minpts"]] == grid
                m = rec["mechanism"]
                case[g][f"d{d}"] = {
                    "q99_excess": [p["q99_excess"] for p in rec["per_minpts"]],
                    "sd_log_kdist": m["sd_log_kdist"],
                    "sd_log_kdist_predicted": m["sd_log_kdist_predicted"],
                    "median_in_degree_top1pct": m["median_in_degree_top1pct"],
                }
        cases.append(case)
    return {"seeds": seeds, "minpts_grid": grid, "n_points": raws[("torus", 2)][0]["n"], "cases": cases, "sources": sources}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    validated_inputs = {}
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
        validated_inputs.update(rec["inputs"])
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["bench_claim_ids"] = list(CLAIM_IDS)
    data["bench"] = project_cases(validated_inputs)
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
