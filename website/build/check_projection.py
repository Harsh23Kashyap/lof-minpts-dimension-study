"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def check_bench(bench, problems):
    raws = {}
    for src in bench["sources"]:
        if sha256(os.path.join(PKG, src["file"])) != src["sha256"]:
            problems.append(f"{src['file']} hash differs")
        raws[src["file"]] = json.load(open(os.path.join(PKG, src["file"])))["records"]
    expected_files = {f"results/extension/raw-{g}-d{d}.json" for g in ("torus", "cube") for d in (2, 4, 8)}
    if set(raws) != expected_files:
        problems.append("bench sources are not the six raw extension files")
        return
    torus2 = raws["results/extension/raw-torus-d2.json"]
    if bench["seeds"] != [r["seed"] for r in torus2]:
        problems.append("seed list differs")
    if bench["minpts_grid"] != [p["minpts"] for p in torus2[0]["per_minpts"]]:
        problems.append("MinPts grid differs")
    if bench["n_points"] != torus2[0]["n"]:
        problems.append("point count differs")
    if len(bench["cases"]) != len(torus2):
        problems.append("case count differs")
    for case in bench["cases"]:
        i = case["record_index"]
        for g in ("torus", "cube"):
            for d in (2, 4, 8):
                rec = raws[f"results/extension/raw-{g}-d{d}.json"][i]
                got = case[g][f"d{d}"]
                m = rec["mechanism"]
                want = {
                    "q99_excess": [p["q99_excess"] for p in rec["per_minpts"]],
                    "sd_log_kdist": m["sd_log_kdist"],
                    "sd_log_kdist_predicted": m["sd_log_kdist_predicted"],
                    "median_in_degree_top1pct": m["median_in_degree_top1pct"],
                }
                if rec["seed"] != case["seed"]:
                    problems.append(f"seed {case['seed']} {g} d{d}: record seed differs")
                if got != want:
                    problems.append(f"seed {case['seed']} {g} d{d}: projected values differ")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    for cid in data["bench_claim_ids"]:
        if cid not in claims:
            problems.append(f"bench claim {cid} not in claims.json")
    check_bench(data["bench"], problems)
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
