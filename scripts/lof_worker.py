"""One compute call for the LOF MinPts study. Writes one JSON file that must not exist yet.

  lof_worker.py fig8 --seeds 0 1 2 --out <file>
  lof_worker.py fig7 --seeds 0 1 2 --out <file>
  lof_worker.py homogeneous --geometry torus --d 8 --n 2000 --minpts 10 --seeds 0 1 2 --out <file>
"""
import argparse
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import lofkit  # noqa: E402

FIG8_MINPTS = list(range(10, 51))
FIG7_MINPTS = list(range(2, 51))


def run_fig8(seed):
    x, labels = lofkit.fig8_data(seed)
    medians = {name: [] for name, *_ in lofkit.FIG8_CLUSTERS}
    reps = {}
    for name, _, centre, _ in lofkit.FIG8_CLUSTERS:
        idx = np.nonzero(labels == name)[0]
        reps[name] = int(idx[np.argmin(np.linalg.norm(x[idx] - np.array(centre), axis=1))])
    rep_curves = {name: [] for name in reps}
    for k in FIG8_MINPTS:
        s = lofkit.lof_scores(x, k)
        for name in medians:
            medians[name].append(float(np.median(s[labels == name])))
            rep_curves[name].append(float(s[reps[name]]))
    _, ind = lofkit.neighbour_table(x, max(FIG8_MINPTS))
    s1 = np.nonzero(labels == "S1")[0]
    s2 = np.nonzero(labels == "S2")[0]
    s12 = np.concatenate([s1, s2])
    return {
        "seed": seed,
        "minpts": FIG8_MINPTS,
        "median_lof": medians,
        "representative_index": reps,
        "representative_lof": rep_curves,
        "first_minpts_s2_reaches_s1": lofkit.first_minpts_reaching(ind, labels, s2, "S1"),
        "first_minpts_s12_reaches_s3": lofkit.first_minpts_reaching(ind, labels, s12, "S3"),
    }


def run_fig7(seed):
    x = lofkit.gaussian_data(seed)
    out = {"seed": seed, "n": int(x.shape[0]), "minpts": FIG7_MINPTS, "min": [], "max": [], "mean": [], "sd": []}
    for k in FIG7_MINPTS:
        s = lofkit.lof_scores(x, k)
        out["min"].append(float(s.min()))
        out["max"].append(float(s.max()))
        out["mean"].append(float(s.mean()))
        out["sd"].append(float(s.std()))
    return out


def run_homogeneous(seed, geometry, d, n, minpts_grid, mech_k=10):
    x = lofkit.homogeneous_data(seed, n, d)
    dist = lofkit.torus_distances(x) if geometry == "torus" else lofkit.cube_distances(x)
    rec = {"seed": seed, "geometry": geometry, "d": d, "n": n, "per_minpts": []}
    for k in minpts_grid:
        s = lofkit.lof_scores(dist, k, precomputed=True)
        rec["per_minpts"].append({
            "minpts": k,
            "q99_excess": lofkit.tail_excess(s, 0.99),
            "q95_excess": lofkit.tail_excess(s, 0.95),
            "sd": float(s.std()),
            "mean": float(s.mean()),
            "share_above_1_5": float(np.mean(s > 1.5)),
        })
        if k == mech_k:
            kd, ind = lofkit.neighbour_table(dist, k, precomputed=True)
            indeg = lofkit.reverse_counts(ind)
            top = s >= np.quantile(s, 0.99)
            rec["mechanism"] = {
                "minpts": k,
                "sd_log_kdist": float(np.std(np.log(kd[:, -1]))),
                "sd_log_kdist_predicted": lofkit.log_kdist_spread_predicted(k, d),
                "median_in_degree": float(np.median(indeg)),
                "median_in_degree_top1pct": float(np.median(indeg[top])),
                "share_in_degree_le_2": float(np.mean(indeg <= 2)),
            }
    return rec


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("task", choices=["fig8", "fig7", "homogeneous"])
    p.add_argument("--seeds", type=int, nargs="+", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--geometry", choices=["torus", "cube"], default="torus")
    p.add_argument("--d", type=int, default=2)
    p.add_argument("--n", type=int, default=2000)
    p.add_argument("--minpts", type=int, nargs="+", default=[10])
    a = p.parse_args(argv)
    if os.path.exists(a.out):
        sys.exit(f"refusing to overwrite {a.out}")
    started = time.time()
    if a.task == "fig8":
        records = [run_fig8(s) for s in a.seeds]
    elif a.task == "fig7":
        records = [run_fig7(s) for s in a.seeds]
    else:
        records = [run_homogeneous(s, a.geometry, a.d, a.n, a.minpts) for s in a.seeds]
    args = {**vars(a), "out": os.path.relpath(os.path.abspath(a.out), PKG)}
    payload = {"task": a.task, "args": args, "seconds": round(time.time() - started, 3), "records": records}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "x") as f:
        json.dump(payload, f, indent=1)
        f.write("\n")
    print(json.dumps({"out": a.out, "seconds": payload["seconds"], "records": len(records)}))


if __name__ == "__main__":
    main()
