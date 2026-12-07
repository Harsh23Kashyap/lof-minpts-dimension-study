"""Clean rerun of the sealed extension into results/rerun/, compared with results/extension/ by PROTOCOL.md.

Same locked venv, no new environment build. Bytecode caches are off: the workers and this driver run with
-B, PYTHONDONTWRITEBYTECODE=1 and PYTHONPYCACHEPREFIX pointing at a folder that is never created, so no
existing __pycache__ file is read. Refuses to start if the seal is broken or results/rerun/ exists.
  environment/.venv/bin/python -B scripts/rerun_extension.py
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_extension as rx  # noqa: E402
from prt import integrity  # noqa: E402

OUT = os.path.join(PKG, "results", "rerun")
REF = os.path.join(PKG, "results", "extension")
PREFIX = os.path.join(OUT, "pycache-never-created")
TOL = 1e-9


def diff(path, got, want, out, stats):
    if isinstance(want, dict):
        for key in sorted(set(want) | set(got)):
            if key == "seconds" or (path.endswith(".args") and key == "out"):
                continue
            if key not in got or key not in want:
                out.append(f"{path}.{key}: present on one side only")
            else:
                diff(f"{path}.{key}", got[key], want[key], out, stats)
    elif isinstance(want, list):
        if not isinstance(got, list) or len(got) != len(want):
            out.append(f"{path}: length differs")
            return
        for i, (g, w) in enumerate(zip(got, want)):
            diff(f"{path}[{i}]", g, w, out, stats)
    elif isinstance(want, float) or isinstance(got, float):
        stats["floats"] += 1
        gap = abs(got - want)
        stats["max_abs_diff"] = max(stats["max_abs_diff"], gap)
        if not gap <= TOL:
            out.append(f"{path}: {got!r} against {want!r}")
    else:
        stats["exact"] += 1
        if got != want:
            out.append(f"{path}: {got!r} against {want!r}")


def main():
    problems = integrity.check_seal(PKG)
    if os.path.exists(OUT):
        problems.append(f"refusing to overwrite {OUT}")
    if not sys.flags.dont_write_bytecode or os.environ.get("PYTHONPYCACHEPREFIX") != PREFIX:
        problems.append(f"run with -B and PYTHONPYCACHEPREFIX={PREFIX}")
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    os.makedirs(OUT)
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": PREFIX}
    progress = os.path.join(OUT, "progress.jsonl")
    raw, commands, differences = {}, [], []
    stats = {"floats": 0, "exact": 0, "max_abs_diff": 0.0}
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    for geo in rx.GEOMETRIES:
        for d in rx.DIMS:
            target = os.path.join(OUT, f"raw-{geo}-d{d}.json")
            cmd = [sys.executable, "-B", rx.WORKER, "homogeneous", "--geometry", geo, "--d", str(d), "--n", str(rx.N),
                   "--minpts", *map(str, rx.MINPTS), "--seeds", *map(str, rx.EVAL_SEEDS), "--out", target]
            commands.append(" ".join(os.path.relpath(c, PKG) if os.path.isabs(c) and c.startswith(PKG) else c for c in cmd))
            integrity.append_progress(progress, {"t": time.time(), "event": "start", "geometry": geo, "d": d})
            rec = integrity.run_with_receipt(cmd, os.path.join(OUT, f"receipt-{geo}-d{d}.json.gz"), cwd=PKG, timeout=1800, env=env, inputs=rx.INPUTS)
            integrity.append_progress(progress, {"t": time.time(), "event": "end", "geometry": geo, "d": d, "returncode": rec["returncode"], "seconds": rec["seconds"]})
            if rec["returncode"] != 0:
                differences.append(f"worker {geo}-d{d} exited {rec['returncode']}")
                break
            with open(target) as f:
                raw[(geo, d)] = json.load(f)
            with open(os.path.join(REF, f"raw-{geo}-d{d}.json")) as f:
                diff(f"raw-{geo}-d{d}", raw[(geo, d)], json.load(f), differences, stats)
        if len(raw) < len(rx.DIMS) * (rx.GEOMETRIES.index(geo) + 1):
            break
    compared = [f"results/extension/raw-{g}-d{d}.json: every record field" for g in rx.GEOMETRIES for d in rx.DIMS]
    if len(raw) == 6:
        summary = rx.summarise(raw)
        with integrity.open_new(os.path.join(OUT, "summary.json")) as f:
            json.dump(summary, f, indent=1)
            f.write("\n")
        with open(os.path.join(REF, "summary.json")) as f:
            diff("summary", summary, json.load(f), differences, stats)
        compared.append("results/extension/summary.json: every field")
    record = {"label": "clean rerun",
              "environment": "same locked venv (environment/.venv from environment/uv.lock, not rebuilt); -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX at a folder never created, so no bytecode cache was read or written",
              "started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
              "commands": commands, "output_dir": "results/rerun",
              "compared": compared, "excluded_fields": ["seconds (worker timing)", "args.out (output path)", "receipt durations"],
              "tolerances": {"float fields (R, interval bounds, mechanism ratios, every E and every other float)": TOL,
                             "integers, seeds, labels and strings": "exact"},
              "counts": {"floats_compared": stats["floats"], "exact_fields_compared": stats["exact"], "max_abs_float_diff": stats["max_abs_diff"]},
              "pycache_prefix_created": os.path.exists(PREFIX),
              "matched": not differences and len(raw) == 6, "differences": differences[:50]}
    with integrity.open_new(os.path.join(PKG, "results", "rerun.json")) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({k: record[k] for k in ("matched", "counts", "pycache_prefix_created")}))
    sys.exit(0 if record["matched"] else 1)


if __name__ == "__main__":
    main()
