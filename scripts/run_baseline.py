"""Development-slice baseline for Figures 7 and 8. Writes results/baseline/ once; refuses to run if it exists.

Run from the package folder: PYTHONPATH=../../toolkit environment/.venv/bin/python scripts/run_baseline.py
"""
import json
import os
import statistics
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

DEV_SEEDS = [0, 1, 2]
WORKER = os.path.join(PKG, "scripts", "lof_worker.py")
LOFKIT = os.path.join(PKG, "src", "lofkit.py")


def at(record_minpts, series, k):
    return series[record_minpts.index(k)]


def first_k(ks, pred):
    return next((k for k in ks if pred(k)), None)


def median_first(values):
    return statistics.median(51 if v is None else v for v in values)


def fig8_checks(rec):
    ks, m = rec["minpts"], rec["median_lof"]
    s1, s2, s3 = (lambda k, c=c: at(ks, m[c], k) for c in ("S1", "S2", "S3"))
    s2_rise = first_k(range(35, 51), lambda k: s2(k) > 1.2)
    s1_drop = first_k(range(10, 51), lambda k: s1(k) < 1.5)
    reach_s1 = median_first(rec["first_minpts_s2_reaches_s1"])
    reach_s3 = median_first(rec["first_minpts_s12_reaches_s3"])
    return {
        "T1": all(0.9 <= s3(k) <= 1.1 for k in range(10, 51)),
        "T2": all(s1(k) >= 1.5 and s1(k) > s2(k) and s1(k) > s3(k) for k in range(10, 35)),
        "T3": all(s2(k) <= 1.2 for k in range(10, 45)),
        "T4": s2(50) >= 1.5 and s2_rise is not None and 44 <= s2_rise <= 47,
        "T5": s1_drop is not None and 35 <= s1_drop <= 37 and 35 <= reach_s1 <= 37 and 44 <= reach_s3 <= 46,
        "values": {
            "s1_drop_minpts": s1_drop, "s2_first_above_1_2_from_35": s2_rise,
            "median_first_minpts_s2_reaches_s1": reach_s1, "median_first_minpts_s12_reaches_s3": reach_s3,
            "s1_median_range_10_34": [min(s1(k) for k in range(10, 35)), max(s1(k) for k in range(10, 35))],
            "s2_median_max_10_44": max(s2(k) for k in range(10, 45)), "s2_median_at_50": s2(50),
            "s3_median_range_10_50": [min(s3(k) for k in range(10, 51)), max(s3(k) for k in range(10, 51))],
        },
    }


def fig7_checks(rec):
    ks = rec["minpts"]
    mx = lambda k: at(ks, rec["max"], k)  # noqa: E731
    sd = lambda k: at(ks, rec["sd"], k)  # noqa: E731
    early_step = max(abs(sd(k) - sd(k - 1)) for k in range(3, 11))
    late_step = max(abs(sd(k) - sd(k - 1)) for k in range(11, 51))
    return {
        "F1": mx(2) > min(mx(k) for k in range(3, 11)),
        "F2": late_step < early_step,
        "F3": all(0.95 <= v <= 1.15 for v in rec["mean"]),
        "values": {"max_at_2": mx(2), "min_of_max_3_10": min(mx(k) for k in range(3, 11)),
                   "max_at_50": mx(50), "largest_sd_step_3_10": early_step, "largest_sd_step_11_50": late_step,
                   "mean_range": [min(rec["mean"]), max(rec["mean"])]},
    }


def main():
    out = os.path.join(PKG, "results", "baseline")
    os.makedirs(out, exist_ok=False)
    progress = os.path.join(out, "progress.jsonl")
    results = {}
    for task in ("fig8", "fig7"):
        target = os.path.join(out, f"{task}-dev.json")
        cmd = [sys.executable, WORKER, task, "--seeds", *map(str, DEV_SEEDS), "--out", target]
        integrity.append_progress(progress, {"t": time.time(), "event": "start", "task": task})
        rec = integrity.run_with_receipt(cmd, os.path.join(out, f"receipt-{task}.json.gz"), cwd=PKG, inputs=(WORKER, LOFKIT))
        integrity.append_progress(progress, {"t": time.time(), "event": "end", "task": task,
                                             "returncode": rec["returncode"], "seconds": rec["seconds"]})
        if rec["returncode"] != 0:
            sys.exit(f"{task} failed; see receipt-{task}.json.gz")
        with open(target) as f:
            results[task] = json.load(f)
    fig8 = {str(r["seed"]): fig8_checks(r) for r in results["fig8"]["records"]}
    fig7 = {str(r["seed"]): fig7_checks(r) for r in results["fig7"]["records"]}
    verdict = {
        "fig8_all_seeds_pass": all(all(c[t] for t in ("T1", "T2", "T3", "T4", "T5")) for c in fig8.values()),
        "fig7_seeds_passing": sum(all(c[t] for t in ("F1", "F2", "F3")) for c in fig7.values()),
    }
    verdict["fig7_pass"] = verdict["fig7_seeds_passing"] >= 2
    with integrity.open_new(os.path.join(out, "checks.json")) as f:
        json.dump({"dev_seeds": DEV_SEEDS, "fig8": fig8, "fig7": fig7, "verdict": verdict}, f, indent=1)
        f.write("\n")
    print(json.dumps(verdict))


if __name__ == "__main__":
    main()
