"""Discriminating-power check on the development slice (seeds 0, 1, 2). Writes results/power-check/ once.

Run from the package folder: PYTHONPATH=../../toolkit environment/.venv/bin/python scripts/power_check.py
"""
import json
import math
import os
import statistics
import sys
import time

from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

DEV_SEEDS = [0, 1, 2]
DIMS = [2, 8]
MINPTS = [2, 5, 10]
N = 2000
HALF_WIDTH = 0.10  # precision floor on log R, the 95 percent interval half-width
WORKER = os.path.join(PKG, "scripts", "lof_worker.py")
LOFKIT = os.path.join(PKG, "src", "lofkit.py")


def seeds_needed(s2, s8, h=HALF_WIDTH, floor=10):
    n = floor
    while stats.t.ppf(0.975, 2 * n - 2) * math.sqrt((s2 ** 2 + s8 ** 2) / n) > h:
        n += 1
    return n


def main():
    out = os.path.join(PKG, "results", "power-check")
    os.makedirs(out, exist_ok=False)
    progress = os.path.join(out, "progress.jsonl")
    raw = {}
    for d in DIMS:
        target = os.path.join(out, f"torus-d{d}-dev.json")
        cmd = [sys.executable, WORKER, "homogeneous", "--geometry", "torus", "--d", str(d), "--n", str(N),
               "--minpts", *map(str, MINPTS), "--seeds", *map(str, DEV_SEEDS), "--out", target]
        integrity.append_progress(progress, {"t": time.time(), "event": "start", "d": d})
        rec = integrity.run_with_receipt(cmd, os.path.join(out, f"receipt-torus-d{d}.json.gz"), cwd=PKG, inputs=(WORKER, LOFKIT))
        integrity.append_progress(progress, {"t": time.time(), "event": "end", "d": d, "returncode": rec["returncode"], "seconds": rec["seconds"]})
        if rec["returncode"] != 0:
            sys.exit(f"d={d} failed; see receipt-torus-d{d}.json.gz")
        with open(target) as f:
            raw[d] = json.load(f)
    excess = {d: {k: [next(p["q99_excess"] for p in r["per_minpts"] if p["minpts"] == k) for r in raw[d]["records"]]
                  for k in MINPTS} for d in DIMS}
    log10 = {d: [math.log(v) for v in excess[d][10]] for d in DIMS}
    sd = {d: statistics.stdev(log10[d]) for d in DIMS}
    # small-sample guard: inflate each spread to its one-sided 80 percent upper bound (chi-square, 2 df)
    inflate = math.sqrt((len(DEV_SEEDS) - 1) / stats.chi2.ppf(0.20, len(DEV_SEEDS) - 1))
    log_r = statistics.mean(log10[8]) - statistics.mean(log10[2])
    summary = {
        "dev_seeds": DEV_SEEDS, "n_points": N, "dims": DIMS, "minpts": MINPTS,
        "q99_excess": {str(d): {str(k): v for k, v in excess[d].items()} for d in DIMS},
        "paper_ordering_d2": all(a > b for a, b in zip(excess[2][2], excess[2][10])) and all(a > b for a, b in zip(excess[2][5], excess[2][10])),
        "dev_log_R_minpts10": log_r, "dev_R_minpts10": math.exp(log_r),
        "sd_log_excess": {str(d): sd[d] for d in DIMS}, "sd_inflation_factor": inflate,
        "precision_floor_half_width_log_R": HALF_WIDTH,
        "seeds_needed_observed_sd": seeds_needed(sd[2], sd[8]),
        "seeds_needed_inflated_sd": seeds_needed(sd[2] * inflate, sd[8] * inflate),
        "seconds_per_seed": {str(d): raw[d]["seconds"] / len(DEV_SEEDS) for d in DIMS},
        "mechanism": {str(d): [r["mechanism"] for r in raw[d]["records"]] for d in DIMS},
    }
    with integrity.open_new(os.path.join(out, "power-check.json")) as f:
        json.dump(summary, f, indent=1)
        f.write("\n")
    print(json.dumps({k: summary[k] for k in ("paper_ordering_d2", "dev_R_minpts10", "sd_log_excess", "seeds_needed_observed_sd",
                                             "seeds_needed_inflated_sd", "seconds_per_seed")}))


if __name__ == "__main__":
    main()
