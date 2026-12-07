"""Independent check of the sealed extension outputs against PROTOCOL.md.

Reads results/extension/raw-*.json, summary.json, the receipts, the seal and the run records. Recomputes
the primary endpoint, its interval, the discordant counts, the label, the mechanism check and every
secondary measure from the raw per-sample values, then plants corruptions in memory and confirms each
one is rejected. With --spot it also regenerates three samples and recomputes LOF from Definitions 3 to 7
of the paper (numpy needed); without it the script uses the standard library only.

  environment/.venv/bin/python validate/validate_extension.py [--spot] [--out results/extension-validation.json]
  validate/validate_extension.py --check-dir results/rerun   (same checks on another run directory, no record)
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = list(range(1000, 1009))
DEV_SEEDS = {0, 1, 2}
DIMS = [2, 4, 8]
GEOMETRIES = ["torus", "cube"]
GRID = [2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30]
K = 10
N = 2000
TOL = 1e-9
PRODUCER_FILES = ["scripts/lof_worker.py", "src/lofkit.py", "src/analysis.py"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def t_quantile_975(df):
    """Upper 0.975 point of Student's t, by Simpson integration of the density and bisection."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)

    def mass(x, m=4000):
        h = x / m
        s = c + c * (1 + x * x / df) ** (-(df + 1) / 2)
        for i in range(1, m):
            s += (4 if i % 2 else 2) * c * (1 + (i * h) ** 2 / df) ** (-(df + 1) / 2)
        return s * h / 3

    lo, hi = 0.0, 10.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mass(mid) < 0.475 else (lo, mid)
    return (lo + hi) / 2


T16 = t_quantile_975(16)


def ratio_ci(num, den):
    """Ratio of geometric means with the pooled two-sample t interval on log E (PROTOCOL.md, Analysis plan)."""
    a, b = [math.log(v) for v in num], [math.log(v) for v in den]
    df = len(a) + len(b) - 2
    pooled = ((len(a) - 1) * statistics.variance(a) + (len(b) - 1) * statistics.variance(b)) / df
    half = (T16 if df == 16 else t_quantile_975(df)) * math.sqrt(pooled * (1 / len(a) + 1 / len(b)))
    log_r = statistics.fmean(a) - statistics.fmean(b)
    return {"R": math.exp(log_r), "ci": [math.exp(log_r - half), math.exp(log_r + half)], "log_R": log_r,
            "half_width_log": half, "df": df}


def label_for(ci, down, up):
    if ci[1] < 0.8 and down <= 1:
        return "concentration supported"
    if ci[0] > 1.25 and up <= 1:
        return "competing mechanism supported"
    if ci[0] >= 0.8 and ci[1] <= 1.25:
        return "tie"
    return "inconclusive"


def column(raw, key, k):
    return [next(p[key] for p in r["per_minpts"] if p["minpts"] == k) for r in raw["records"]]


def trigamma_int(k):
    return math.pi ** 2 / 6 - sum(1 / j ** 2 for j in range(1, k))


def recompute(raws):
    torus = {d: raws[("torus", d)] for d in DIMS}
    e = {d: column(torus[d], "q99_excess", K) for d in DIMS}
    primary = ratio_ci(e[8], e[2])
    primary["discordant_down"] = sum(1 for hi, lo in zip(e[8], e[2]) if hi >= lo)
    primary["discordant_up"] = sum(1 for hi, lo in zip(e[8], e[2]) if hi <= lo)
    primary["label"] = label_for(primary["ci"], primary["discordant_down"], primary["discordant_up"])
    primary["contains_quarter"] = primary["ci"][0] <= 0.25 <= primary["ci"][1]
    kd = {d: statistics.fmean(r["mechanism"]["sd_log_kdist"] for r in torus[d]["records"]) for d in DIMS}
    spread = kd[8] / kd[2]
    mech = {"kdist_spread_ratio": spread, "R_over_kdist_ratio": primary["R"] / spread}
    mech["passed"] = 0.225 <= spread <= 0.275 and 2 / 3 <= mech["R_over_kdist_ratio"] <= 1.5
    ref = statistics.median(e[2])
    matching = {}
    for geo in GEOMETRIES:
        for d in DIMS:
            hits = [k for k in GRID if statistics.median(column(raws[(geo, d)], "q99_excess", k)) <= ref]
            matching[f"{geo}-d{d}"] = hits[0] if hits else None
    border = {f"d{d}": {"cube_over_torus": statistics.median(column(raws[("cube", d)], "q99_excess", K)) / statistics.median(e[d])} for d in DIMS}
    sd_ratio = statistics.fmean(column(torus[8], "sd", K)) / statistics.fmean(column(torus[2], "sd", K))
    indeg = {f"d{d}": {key: statistics.median(r["mechanism"][key] for r in torus[d]["records"])
                       for key in ("median_in_degree", "median_in_degree_top1pct")} for d in DIMS}
    return {"primary": primary, "mechanism_check": mech,
            "secondary": {"R_d4_over_d2": ratio_ci(e[4], e[2]), "matching_minpts": matching, "border_share": border,
                          "sd_ratio_d8_over_d2": sd_ratio, "in_degree": indeg},
            "e_primary": {f"d{d}": e[d] for d in DIMS}}


def compare(path, got, want, out):
    """Floats within TOL, everything else exact; appends one line per mismatch to out."""
    if isinstance(want, bool) or isinstance(got, bool) or want is None or isinstance(want, str):
        if got != want:
            out.append(f"{path}: recomputed {got!r}, reported {want!r}")
    elif isinstance(want, (int, float)) and isinstance(got, (int, float)):
        if isinstance(want, int) and isinstance(got, int):
            if got != want:
                out.append(f"{path}: recomputed {got}, reported {want}")
        elif not (math.isfinite(got) and math.isfinite(want) and abs(got - want) <= TOL):
            out.append(f"{path}: recomputed {got!r}, reported {want!r}")
    elif isinstance(want, dict) and isinstance(got, dict):
        for key in sorted(set(want) | set(got)):
            if key not in got or key not in want:
                out.append(f"{path}.{key}: present on one side only")
            else:
                compare(f"{path}.{key}", got[key], want[key], out)
    elif isinstance(want, list) and isinstance(got, list) and len(want) == len(got):
        for i, (g, w) in enumerate(zip(got, want)):
            compare(f"{path}[{i}]", g, w, out)
    else:
        out.append(f"{path}: shape differs")


def load_dir(run_dir):
    raws = {}
    for geo in GEOMETRIES:
        for d in DIMS:
            with open(os.path.join(PKG, run_dir, f"raw-{geo}-d{d}.json")) as f:
                raws[(geo, d)] = json.load(f)
    with open(os.path.join(PKG, run_dir, "summary.json")) as f:
        summary = json.load(f)
    receipts = {}
    for geo in GEOMETRIES:
        for d in DIMS:
            p = os.path.join(PKG, run_dir, f"receipt-{geo}-d{d}.json.gz")
            if os.path.exists(p):
                with gzip.open(p, "rt") as f:
                    receipts[(geo, d)] = json.load(f)
    return raws, summary, receipts


def load_bundle(run_dir="results/extension"):
    raws, summary, receipts = load_dir(run_dir)
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)
    with open(os.path.join(PKG, "results", "extension-run.json")) as f:
        run = json.load(f)
    on_disk = {rel: sha256(os.path.join(PKG, rel)) for rel in seal["files"]}
    runner_hash = sha256(os.path.join(PKG, "results", "extension-run.runner.json"))
    return {"run_dir": run_dir, "raws": raws, "summary": summary, "receipts": receipts, "seal": seal, "run": run,
            "on_disk": on_disk, "runner_hash": runner_hash}


def structure_problems(geo, d, raw):
    p = []
    a = raw.get("args", {})
    if raw.get("task") != "homogeneous" or a.get("geometry") != geo or a.get("d") != d or a.get("n") != N:
        p.append("task or args do not match the file name and protocol")
    if a.get("seeds") != SEEDS or a.get("minpts") != GRID:
        p.append("args seeds or MinPts grid differ from the protocol")
    recs = raw.get("records", [])
    seeds = [r.get("seed") for r in recs]
    if seeds != SEEDS:
        p.append(f"record seeds {seeds} are not 1000 to 1008 in order")
    if DEV_SEEDS & set(seeds):
        p.append("a development seed is pooled with the evaluation cohort")
    for r in recs:
        if r.get("geometry") != geo or r.get("d") != d or r.get("n") != N:
            p.append(f"seed {r.get('seed')}: geometry, d or n differs from the file")
        if [q.get("minpts") for q in r.get("per_minpts", [])] != GRID:
            p.append(f"seed {r.get('seed')}: MinPts entries are not the protocol grid in order")
        for q in r.get("per_minpts", []):
            vals = [q.get(key) for key in ("q99_excess", "q95_excess", "sd", "mean", "share_above_1_5")]
            if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in vals):
                p.append(f"seed {r.get('seed')} MinPts {q.get('minpts')}: missing or non-finite value")
                continue
            if not (q["q99_excess"] >= q["q95_excess"] and q["q99_excess"] > 0 and q["sd"] >= 0):
                p.append(f"seed {r.get('seed')} MinPts {q.get('minpts')}: 99th below 95th percentile or E not positive")
            if not (0 <= q["share_above_1_5"] <= 1 and abs(q["share_above_1_5"] * N - round(q["share_above_1_5"] * N)) < 1e-6):
                p.append(f"seed {r.get('seed')} MinPts {q.get('minpts')}: share above 1.5 is not a count over {N}")
        m = r.get("mechanism", {})
        if m.get("minpts") != K:
            p.append(f"seed {r.get('seed')}: mechanism block not at MinPts {K}")
        elif abs(m["sd_log_kdist_predicted"] - math.sqrt(trigamma_int(K)) / d) > 1e-12:
            p.append(f"seed {r.get('seed')}: predicted spread is not sqrt(trigamma(10)) / d")
    return p


def check_bundle(b):
    checks = []

    def add(name, problems, ok_detail):
        checks.append({"name": name, "ok": not problems, "detail": "; ".join(problems[:6]) if problems else ok_detail})

    sealed_bad = [f"{rel} differs from the seal" for rel, h in b["seal"]["files"].items() if b["on_disk"].get(rel) != h]
    add("sealed files unchanged on disk", sealed_bad, f"{len(b['seal']['files'])} of {len(b['seal']['files'])} sealed files match freeze.json")

    rc = []
    if sorted(b["receipts"]) != sorted(b["raws"]):
        rc.append(f"{len(b['receipts'])} receipts for {len(b['raws'])} raw files")
    for (geo, d), r in sorted(b["receipts"].items()):
        if r.get("returncode") != 0 or r.get("timed_out") or r.get("stderr"):
            rc.append(f"{geo}-d{d}: return code {r.get('returncode')}, timed out {r.get('timed_out')}, stderr {bool(r.get('stderr'))}")
        cmd = r.get("cmd", [])
        expect = ["homogeneous", "--geometry", geo, "--d", str(d), "--n", str(N), "--minpts", *map(str, GRID), "--seeds", *map(str, SEEDS), "--out"]
        if cmd[2:-1] != expect or not cmd[-1].endswith(f"raw-{geo}-d{d}.json"):
            rc.append(f"{geo}-d{d}: worker command differs from the protocol")
        hashes = {os.path.relpath(k, PKG) if os.path.isabs(k) else k: v for k, v in r.get("input_sha256", {}).items()}
        for rel in PRODUCER_FILES:
            want = b["seal"]["files"].get(rel)
            got = next((v for k, v in hashes.items() if k.endswith(rel)), None)
            if got != want:
                rc.append(f"{geo}-d{d}: receipt hash of {rel} is not the sealed hash")
    add("receipts: exit 0, protocol command, sealed input hashes", rc, f"{len(b['receipts'])} of 6 receipts: exit 0, empty stderr, command and 3 input hashes equal the seal")

    sp = []
    for (geo, d), raw in sorted(b["raws"].items()):
        sp += [f"{geo}-d{d}: {m}" for m in structure_problems(geo, d, raw)]
    add("splits and per-sample identities", sp, "6 files x 9 records, seeds 1000 to 1008 in order, no development seed, 12 MinPts each, 99th percentile excess at or above the 95th, E above 0, shares are counts over 2000, predicted spread = sqrt(trigamma(10))/d")
    if sp:
        return checks, None

    re = recompute(b["raws"])
    s = b["summary"]
    head = []
    compare("summary.eval_seeds", s.get("eval_seeds"), SEEDS, head)
    compare("summary.n_points", s.get("n_points"), N, head)
    compare("summary.primary_minpts", s.get("primary_minpts"), K, head)
    add("summary header", head, "eval seeds, n and MinPts match the protocol")
    for part in ("primary", "mechanism_check", "secondary"):
        mism = []
        compare(part, re[part], s.get(part), mism)
        add(f"recomputed {part} equals summary.json (floats within {TOL:g}, integers and labels exact)", mism,
            "all fields match" if part != "primary" else
            f"R {re['primary']['R']:.6f}, 95% interval {re['primary']['ci'][0]:.6f} to {re['primary']['ci'][1]:.6f}, discordant {re['primary']['discordant_down']} of 9, label {re['primary']['label']}")

    ident = []
    p = s.get("primary", {})
    if abs(math.log(p.get("R", float("nan"))) - p.get("log_R", float("nan"))) > TOL:
        ident.append("R is not exp(log_R)")
    if abs(p["ci"][0] - math.exp(p["log_R"] - p["half_width_log"])) > TOL or abs(p["ci"][1] - math.exp(p["log_R"] + p["half_width_log"])) > TOL:
        ident.append("interval is not exp(log_R +/- half width)")
    ties = sum(1 for hi, lo in zip(re["e_primary"]["d8"], re["e_primary"]["d2"]) if hi == lo)
    if p.get("discordant_down", 0) + p.get("discordant_up", 0) != 9 + ties:
        ident.append("discordant counts do not sum to 9 pairs plus ties")
    mc = s.get("mechanism_check", {})
    if abs(mc.get("R_over_kdist_ratio", 0) * mc.get("kdist_spread_ratio", 0) - p.get("R", 0)) > TOL:
        ident.append("R_over_kdist_ratio x kdist_spread_ratio is not R")
    add("summary identities", ident, f"exp(log_R) = R, interval = exp(log_R +/- half width), discordant counts sum to 9 with {ties} ties, mechanism ratios multiply back to R")

    rr = []
    pr = b["run"].get("primary_result", {})
    compare("extension-run.primary_result.R", pr.get("R"), p.get("R"), rr)
    compare("extension-run.primary_result.ci95", pr.get("ci95"), p.get("ci"), rr)
    compare("extension-run.primary_result.label", pr.get("label"), p.get("label"), rr)
    compare("extension-run.primary_result.discordant_down", pr.get("discordant_down"), p.get("discordant_down"), rr)
    compare("extension-run.primary_result.ci_contains_target", pr.get("ci_contains_target"), p.get("contains_quarter"), rr)
    compare("extension-run.primary_result.mechanism_check_passed", pr.get("mechanism_check_passed"), mc.get("passed"), rr)
    if b["run"].get("runner_record_sha256") != b["runner_hash"]:
        rr.append("runner record hash differs from extension-run.json")
    add("run record agrees with summary and runner record hash", rr, "6 primary fields and the runner record sha256 match")
    return checks, re


def spot_check(raws, cases=(("torus", 2, 1000), ("torus", 8, 1000), ("cube", 2, 1000))):
    """Regenerate samples by the protocol's data rule and compute LOF from Definitions 3 to 7 (ties kept)."""
    import numpy as np
    out = []
    for geo, d, seed in cases:
        x = np.random.default_rng([seed, 1, d]).random((N, d))
        sq = np.zeros((N, N))
        for j in range(d):
            diff = np.abs(x[:, j][:, None] - x[:, j][None, :])
            if geo == "torus":
                diff = np.minimum(diff, 1.0 - diff)
            sq += diff * diff
        dist = np.sqrt(sq)
        np.fill_diagonal(dist, np.inf)
        kdist = np.partition(dist, K - 1, axis=1)[:, K - 1]
        nbr = dist <= kdist[:, None]
        reach = np.maximum(dist, kdist[None, :])
        size = nbr.sum(axis=1)
        lrd = size / np.where(nbr, reach, 0.0).sum(axis=1)
        lof = (nbr @ lrd) / size / lrd
        srt = np.sort(lof)
        pos = 0.99 * (N - 1)
        lo = int(math.floor(pos))
        q99 = srt[lo] + (pos - lo) * (srt[lo + 1] - srt[lo])
        rec = next(r for r in raws[(geo, d)]["records"] if r["seed"] == seed)
        want = next(q["q99_excess"] for q in rec["per_minpts"] if q["minpts"] == K)
        got = float(q99 - 1.0)
        sd_lk = float(np.std(np.log(kdist)))
        out.append({"sample": f"{geo} d={d} seed {seed}", "E_recomputed": got, "E_reported": want, "abs_diff": abs(got - want),
                    "sd_log_kdist_recomputed": sd_lk, "sd_log_kdist_reported": rec["mechanism"]["sd_log_kdist"] if geo == "torus" else None,
                    "neighbourhoods_larger_than_k": int((size > K).sum())})
    return out


def corruptions():
    def raw(b, geo, d):
        return b["raws"][(geo, d)]

    def reorder_records(b):
        raw(b, "torus", 8)["records"].reverse()

    def reorder_minpts(b):
        pm = raw(b, "torus", 2)["records"][3]["per_minpts"]
        pm[6], pm[7] = pm[7], pm[6]

    def score_raw(b):
        rec = raw(b, "torus", 8)["records"][4]
        q = next(q for q in rec["per_minpts"] if q["minpts"] == K)
        q["q99_excess"] *= 1.01

    def score_swap(b):
        e2 = [next(q for q in r["per_minpts"] if q["minpts"] == K) for r in raw(b, "torus", 2)["records"]]
        e8 = [next(q for q in r["per_minpts"] if q["minpts"] == K) for r in raw(b, "torus", 8)["records"]]
        e2[0]["q99_excess"], e8[0]["q99_excess"] = e8[0]["q99_excess"], e2[0]["q99_excess"]

    def score_summary(b):
        b["summary"]["primary"]["R"] += 1e-6

    def member_dev(b):
        raw(b, "torus", 2)["records"][-1]["seed"] = 2

    def member_drop(b):
        raw(b, "torus", 8)["records"].pop()

    def member_cross(b):
        raw(b, "torus", 8)["records"][0] = copy.deepcopy(raw(b, "cube", 8)["records"][0])

    def label_decision(b):
        b["summary"]["primary"]["label"] = "inconclusive"

    def label_geometry(b):
        b["raws"][("torus", 2)], b["raws"][("cube", 2)] = b["raws"][("cube", 2)], b["raws"][("torus", 2)]

    def label_mechanism(b):
        b["summary"]["mechanism_check"]["passed"] = False

    def hash_seal(b):
        b["on_disk"]["src/lofkit.py"] = "0" * 64

    def hash_receipt(b):
        r = b["receipts"][("torus", 8)]
        key = next(k for k in r["input_sha256"] if k.endswith("src/analysis.py"))
        r["input_sha256"][key] = "f" * 64

    return [("reorder: reverse the d=8 torus records (breaks seed pairing)", reorder_records),
            ("reorder: swap MinPts 10 and 12 entries in one d=2 record", reorder_minpts),
            ("score change: one d=8 torus E at MinPts 10 times 1.01", score_raw),
            ("score change: swap the d=2 and d=8 E of seed 1000", score_swap),
            ("score change: summary R plus 1e-6", score_summary),
            ("membership change: seed 1008 replaced by development seed 2", member_dev),
            ("membership change: drop the last d=8 torus record", member_drop),
            ("membership change: a cube d=8 record placed in the torus d=8 file", member_cross),
            ("label flip: decision label to inconclusive", label_decision),
            ("label flip: torus and cube d=2 files swapped", label_geometry),
            ("label flip: mechanism check passed to false", label_mechanism),
            ("hash: sealed src/lofkit.py hash changed on disk", hash_seal),
            ("hash: receipt input hash of src/analysis.py changed", hash_receipt)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    ap.add_argument("--spot", action="store_true")
    ap.add_argument("--check-dir", default=None)
    a = ap.parse_args()
    if a.check_dir:
        raws, summary, _ = load_dir(a.check_dir)
        re = recompute(raws)
        mism = []
        for part in ("primary", "mechanism_check", "secondary"):
            compare(part, re[part], summary.get(part), mism)
        print(json.dumps({"dir": a.check_dir, "mismatches": mism, "R": re["primary"]["R"]}, indent=1))
        sys.exit(1 if mism else 0)
    base = load_bundle()
    checks, re = check_bundle(base)
    tests = []
    for name, plant in corruptions():
        b = copy.deepcopy(base)
        plant(b)
        try:
            bad, _ = check_bundle(b)
            rejected = not all(c["ok"] for c in bad)
            caught = [c["name"] for c in bad if not c["ok"]]
        except Exception as exc:  # a crash on corrupt input counts as rejection only if it is a data error
            rejected, caught = isinstance(exc, (KeyError, ValueError, StopIteration, TypeError, IndexError)), [f"error: {type(exc).__name__}"]
        tests.append({"name": name, "rejected": rejected, "caught_by": caught})
    spot = []
    if a.spot:
        spot = spot_check(base["raws"])
        bad = [s for s in spot if s["abs_diff"] > TOL or (s["sd_log_kdist_reported"] is not None and abs(s["sd_log_kdist_recomputed"] - s["sd_log_kdist_reported"]) > TOL)]
        checks.append({"name": "spot check: 3 samples regenerated, LOF from Definitions 3 to 7 (ties kept), E at MinPts 10 within 1e-9",
                       "ok": not bad, "detail": "; ".join(f"{s['sample']}: |diff| {s['abs_diff']:.2e}" for s in spot)})
    inputs = {}
    for geo in GEOMETRIES:
        for d in DIMS:
            for rel in (f"results/extension/raw-{geo}-d{d}.json", f"results/extension/receipt-{geo}-d{d}.json.gz"):
                inputs[rel] = sha256(os.path.join(PKG, rel))
    for rel in ("results/extension/summary.json", "results/extension-run.json", "results/extension-run.runner.json", "results/freeze.json", "PROTOCOL.md"):
        inputs[rel] = sha256(os.path.join(PKG, rel))
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    record = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
              "inputs": inputs, "passed": passed, "checks": checks, "corruption_tests": tests, "spot_check": spot,
              "t_quantile_975_df16": T16,
              "readings": ["discordant_down counts pairs with E(d=8) at or above E(d=2), as PROTOCOL.md states; discordant_up counts pairs at or below, the mirror reading of 'goes the other way'",
                           "border share is the ratio of cohort medians of E, cube over torus; PROTOCOL.md does not name the average",
                           "in-degree per dimension is the median over the 9 seeds of each sample's median; the per-object values come from the raw files and are not recomputed here",
                           "spot-check differences near 5e-10 match scikit-learn 1.9.1 adding 1e-10 to the mean reachability distance in _local_reachability_density (sklearn/neighbors/_lof.py line 523); Definition 6 has no such term"],
              "recomputed": {"primary_endpoint": re["primary"]["R"] if re else None,
                             "ci95": re["primary"]["ci"] if re else None,
                             "discordant_down": re["primary"]["discordant_down"] if re else None,
                             "label": re["primary"]["label"] if re else None,
                             "mechanism_check": re["mechanism_check"] if re else None,
                             "R_d4_over_d2": re["secondary"]["R_d4_over_d2"]["R"] if re else None,
                             "matching_minpts": re["secondary"]["matching_minpts"] if re else None}}
    if a.out:
        with open(os.path.join(PKG, a.out), "x") as f:
            json.dump(record, f, indent=1)
            f.write("\n")
    print(json.dumps({"passed": passed, "checks": [(c["name"], c["ok"]) for c in checks],
                      "rejected": sum(t["rejected"] for t in tests), "tests": len(tests), "spot": spot}, indent=1))


if __name__ == "__main__":
    main()
