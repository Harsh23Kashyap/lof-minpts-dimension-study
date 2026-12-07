"""Sealed extension run: LOF upper-tail noise against dimension on homogeneous data (PROTOCOL.md).

Refuses to start unless results/freeze.json exists and every sealed file is unchanged, and refuses to
overwrite results/extension/. Run from the package folder:
  PYTHONPATH=../../toolkit environment/.venv/bin/python scripts/run_extension.py
"""
import json
import os
import statistics
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))
sys.path.insert(0, os.path.join(PKG, "src"))
from prt import integrity  # noqa: E402
import analysis  # noqa: E402

EVAL_SEEDS = list(range(1000, 1009))
DIMS = [2, 4, 8]
GEOMETRIES = ["torus", "cube"]
MINPTS = [2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30]
PRIMARY_MINPTS = 10
N = 2000
WORKER = os.path.join(PKG, "scripts", "lof_worker.py")
INPUTS = (WORKER, os.path.join(PKG, "src", "lofkit.py"), os.path.join(PKG, "src", "analysis.py"))


def preflight(pkg=PKG, out_dir=None):
    out_dir = out_dir or os.path.join(pkg, "results", "extension")
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal: results/freeze.json is missing"]
    problems = integrity.check_seal(pkg)
    if os.path.exists(out_dir):
        problems.append(f"refusing to overwrite {out_dir}")
    return problems


def series(raw, key, k):
    return [next(p[key] for p in r["per_minpts"] if p["minpts"] == k) for r in raw["records"]]


def summarise(raw):
    out = {"eval_seeds": EVAL_SEEDS, "n_points": N, "primary_minpts": PRIMARY_MINPTS}
    torus = {d: raw[("torus", d)] for d in DIMS}
    e = {d: series(torus[d], "q99_excess", PRIMARY_MINPTS) for d in DIMS}
    out["primary"] = analysis.decide(e[8], e[2])
    kd = {d: [r["mechanism"]["sd_log_kdist"] for r in torus[d]["records"]] for d in DIMS}
    out["mechanism_check"] = analysis.mechanism_check(kd[8], kd[2], out["primary"]["R"])
    ref = statistics.median(e[2])
    secondary = {"R_d4_over_d2": analysis.ratio_with_ci(e[4], e[2]), "matching_minpts": {}, "border_share": {},
                 "sd_ratio_d8_over_d2": statistics.mean(series(torus[8], "sd", PRIMARY_MINPTS)) / statistics.mean(series(torus[2], "sd", PRIMARY_MINPTS)),
                 "in_degree": {}}
    for geo in GEOMETRIES:
        for d in DIMS:
            medians = {k: statistics.median(series(raw[(geo, d)], "q99_excess", k)) for k in MINPTS}
            secondary["matching_minpts"][f"{geo}-d{d}"] = analysis.matching_minpts(medians, ref)
    for d in DIMS:
        cube = statistics.median(series(raw[("cube", d)], "q99_excess", PRIMARY_MINPTS))
        secondary["border_share"][f"d{d}"] = {"cube_over_torus": cube / statistics.median(e[d])}
        recs = torus[d]["records"]
        secondary["in_degree"][f"d{d}"] = {"median_in_degree": statistics.median(r["mechanism"]["median_in_degree"] for r in recs),
                                           "median_in_degree_top1pct": statistics.median(r["mechanism"]["median_in_degree_top1pct"] for r in recs)}
    out["secondary"] = secondary
    return out


def main():
    problems = preflight()
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    out = os.path.join(PKG, "results", "extension")
    os.makedirs(out, exist_ok=False)
    progress = os.path.join(out, "progress.jsonl")
    raw, outputs, exit_code = {}, [], 0
    for geo in GEOMETRIES:
        for d in DIMS:
            target = os.path.join(out, f"raw-{geo}-d{d}.json")
            cmd = [sys.executable, WORKER, "homogeneous", "--geometry", geo, "--d", str(d), "--n", str(N),
                   "--minpts", *map(str, MINPTS), "--seeds", *map(str, EVAL_SEEDS), "--out", target]
            integrity.append_progress(progress, {"t": time.time(), "event": "start", "geometry": geo, "d": d})
            rec = integrity.run_with_receipt(cmd, os.path.join(out, f"receipt-{geo}-d{d}.json.gz"), cwd=PKG, timeout=1800, inputs=INPUTS)
            integrity.append_progress(progress, {"t": time.time(), "event": "end", "geometry": geo, "d": d,
                                                 "returncode": rec["returncode"], "seconds": rec["seconds"]})
            if rec["returncode"] != 0:
                exit_code = rec["returncode"] if rec["returncode"] is not None else 124
                break
            with open(target) as f:
                raw[(geo, d)] = json.load(f)
            outputs.append(os.path.relpath(target, PKG))
        if exit_code:
            break
    if not exit_code:
        with integrity.open_new(os.path.join(out, "summary.json")) as f:
            json.dump(summarise(raw), f, indent=1)
            f.write("\n")
        outputs.append("results/extension/summary.json")
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": exit_code, "failure_kept": bool(exit_code), "outputs": outputs,
                   "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}, f, indent=1)
        f.write("\n")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
