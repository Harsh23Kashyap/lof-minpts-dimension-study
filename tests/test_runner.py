import json
import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "src"))
import analysis  # noqa: E402
import lof_worker  # noqa: E402
import run_extension  # noqa: E402
from prt import integrity  # noqa: E402


def make_pkg(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("protocol\n")
    return str(tmp_path)


def test_preflight_refuses_without_seal(tmp_path):
    problems = run_extension.preflight(make_pkg(tmp_path))
    assert problems and "no seal" in problems[0]


def test_preflight_refuses_changed_sealed_file(tmp_path):
    pkg = make_pkg(tmp_path)
    integrity.seal(pkg, ["PROTOCOL.md"])
    (tmp_path / "PROTOCOL.md").write_text("edited\n")
    assert any(p.startswith("changed: PROTOCOL.md") for p in run_extension.preflight(pkg))


def test_preflight_refuses_existing_output(tmp_path):
    pkg = make_pkg(tmp_path)
    integrity.seal(pkg, ["PROTOCOL.md"])
    assert run_extension.preflight(pkg) == []
    (tmp_path / "results" / "extension").mkdir()
    assert any("refusing to overwrite" in p for p in run_extension.preflight(pkg))


def test_worker_refuses_overwrite(tmp_path):
    out = tmp_path / "done.json"
    out.write_text(json.dumps({"kept": True}))
    with pytest.raises(SystemExit):
        lof_worker.main(["fig7", "--seeds", "0", "--out", str(out)])
    assert json.loads(out.read_text()) == {"kept": True}


def test_decide_labels():
    low = [0.150, 0.152, 0.148, 0.151, 0.149, 0.153, 0.147, 0.150, 0.152, 0.148]
    shrink = [v / 4 for v in reversed(low)]
    grow = [v * 2 for v in reversed(low)]
    same = list(reversed(low))
    assert analysis.decide(shrink, low)["label"] == "concentration supported"
    assert analysis.decide(grow, low)["label"] == "competing mechanism supported"
    assert analysis.decide(same, low)["label"] == "tie"
    noisy = [0.05, 0.4, 0.1, 0.3, 0.02, 0.5, 0.15, 0.2, 0.08, 0.35]
    assert analysis.decide(noisy, low)["label"] == "inconclusive"


def test_decide_counts_discordant_pairs():
    low = [0.15] * 9 + [0.01]
    high = [0.04] * 10
    assert analysis.discordant(high, low, "down") == 1


def test_mechanism_check():
    assert analysis.mechanism_check([0.04] * 3, [0.16] * 3, 0.24)["passed"]
    assert not analysis.mechanism_check([0.08] * 3, [0.16] * 3, 0.24)["passed"]
    assert not analysis.mechanism_check([0.04] * 3, [0.16] * 3, 0.9)["passed"]


def test_matching_minpts():
    assert analysis.matching_minpts({2: 0.3, 4: 0.12, 10: 0.04}, 0.15) == 4
    assert analysis.matching_minpts({2: 0.3, 10: 0.2}, 0.15) is None


def test_summarise_runs_on_worker_records():
    seeds = [0, 1, 2]  # development seeds only; the evaluation cohort is never generated in tests
    raw = {(geo, d): {"records": [lof_worker.run_homogeneous(s, geo, d, 60, run_extension.MINPTS) for s in seeds]}
           for geo in run_extension.GEOMETRIES for d in run_extension.DIMS}
    out = run_extension.summarise(raw)
    assert out["primary"]["label"] in {"concentration supported", "competing mechanism supported", "tie", "inconclusive"}
    assert set(out["secondary"]["matching_minpts"]) == {f"{g}-d{d}" for g in run_extension.GEOMETRIES for d in run_extension.DIMS}
    assert "passed" in out["mechanism_check"]
