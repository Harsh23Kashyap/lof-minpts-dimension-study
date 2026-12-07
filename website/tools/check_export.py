"""Check a case file downloaded from the seed bench against the raw results it cites.

Run from the package root: python3 website/tools/check_export.py <case.json>
Exit 0 when the file's provenance and every value match; exit 1 with the reasons otherwise.
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.path.join(PKG, "website", "dist", "data.json")
DIMS = ("d2", "d4", "d8")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def raw_record(geometry, dim, seed, problems):
    rel = f"results/extension/raw-{geometry}-{dim}.json"
    records = json.load(open(os.path.join(PKG, rel)))["records"]
    match = [r for r in records if r["seed"] == seed]
    if len(match) != 1:
        problems.append(f"{rel}: seed {seed} found {len(match)} times")
        return rel, None
    return rel, match[0]


def check_values(label, seed, geometry, minpts, values, problems, cited):
    if not isinstance(values, dict) or set(values) != set(DIMS):
        problems.append(f"{label}: values must hold d2, d4 and d8")
        return
    for dim in DIMS:
        rel, rec = raw_record(geometry, dim, seed, problems)
        cited.add(rel)
        if rec is None:
            continue
        row = [p for p in rec["per_minpts"] if p["minpts"] == minpts]
        if len(row) != 1:
            problems.append(f"{label}: MinPts {minpts} is not on the grid")
            continue
        if values[dim] != row[0]["q99_excess"]:
            problems.append(f"{label} {dim}: {values[dim]} differs from {rel} ({row[0]['q99_excess']})")


def main(path):
    problems = []
    case = json.load(open(path))
    data = json.load(open(DATA))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("website/dist/data.json does not match its own data_sha256")
    for key, want in (("schema", 1), ("package_version", data["package_version"]), ("data_sha256", data["data_sha256"])):
        if case.get(key) != want:
            problems.append(f"{key} is {case.get(key)!r}, expected {want!r}")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not case.get("claim_ids") or not set(case["claim_ids"]) <= claim_ids:
        problems.append(f"claim ids {case.get('claim_ids')} are not all in claims.json")
    geometry, minpts, seed = case.get("geometry"), case.get("minpts"), case.get("seed")
    if geometry not in ("torus", "cube"):
        problems.append(f"geometry {geometry!r} is not torus or cube")
    else:
        cited = set()
        check_values("case", seed, geometry, minpts, case.get("q99_excess"), problems, cited)
        values = case.get("q99_excess") or {}
        if values.get("d2"):
            ratio = values["d8"] / values["d2"]
            if abs(ratio - case.get("ratio_d8_over_d2", float("nan"))) > 1e-12:
                problems.append(f"ratio_d8_over_d2 {case.get('ratio_d8_over_d2')} differs from {ratio}")
        compare = case.get("compare")
        if compare is not None:
            check_values("compare", compare.get("seed"), geometry, minpts, compare.get("q99_excess"), problems, cited)
        listed = {s["file"]: s["sha256"] for s in case.get("sources", [])}
        for rel in sorted(cited):
            if listed.get(rel) != sha256(os.path.join(PKG, rel)):
                problems.append(f"source {rel} missing or its sha256 differs")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({os.path.basename(path)})")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
