import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import lofkit  # noqa: E402


def reference_lof(x, k):
    """Definitions 3 to 7 of the paper, written out directly (continuous data, so no ties)."""
    d = np.linalg.norm(x[:, None, :] - x[None, :, :], axis=2)
    np.fill_diagonal(d, np.inf)
    order = np.argsort(d, axis=1)[:, :k]
    kdist = d[np.arange(len(x)), order[:, -1]]
    lrd = np.empty(len(x))
    for p in range(len(x)):
        reach = np.maximum(kdist[order[p]], d[p, order[p]])
        lrd[p] = 1.0 / reach.mean()
    return np.array([lrd[order[p]].mean() / lrd[p] for p in range(len(x))])


def test_torus_distance_wraps():
    x = np.array([[0.05, 0.1], [0.95, 0.9]])
    dist = lofkit.torus_distances(x)
    assert dist[0, 1] == pytest.approx(np.hypot(0.1, 0.2))
    assert dist[1, 0] == dist[0, 1]
    assert np.all(np.diag(dist) == 0)


def test_cube_distance_matches_norm():
    x = lofkit.homogeneous_data(5, 40, 3)
    expected = np.linalg.norm(x[:, None, :] - x[None, :, :], axis=2)
    assert np.allclose(lofkit.cube_distances(x), expected, atol=1e-12)


@pytest.mark.parametrize("k", [3, 6, 10])
def test_lof_matches_paper_definitions(k):
    x = lofkit.gaussian_data(11, n=80)
    ref = reference_lof(x, k)
    assert np.allclose(lofkit.lof_scores(x, k), ref, rtol=1e-6)
    assert np.allclose(lofkit.lof_scores(lofkit.cube_distances(x), k, precomputed=True), ref, rtol=1e-6)


def test_fig8_sizes_and_discs():
    x, labels = lofkit.fig8_data(0)
    for name, n, centre, radius in lofkit.FIG8_CLUSTERS:
        pts = x[labels == name]
        assert len(pts) == n
        assert np.all(np.linalg.norm(pts - np.array(centre), axis=1) <= radius)


def test_first_minpts_reaching():
    x = np.array([[0.0], [0.1], [0.2], [5.0]])
    labels = np.array(["A", "A", "A", "B"])
    _, ind = lofkit.neighbour_table(x, 3)
    assert lofkit.first_minpts_reaching(ind, labels, [0, 1, 2], "B") == [3, 3, 3]


def test_seeds_give_independent_streams():
    assert not np.allclose(lofkit.homogeneous_data(1000, 50, 2), lofkit.homogeneous_data(1001, 50, 2))
    assert np.array_equal(lofkit.homogeneous_data(3, 50, 2), lofkit.homogeneous_data(3, 50, 2))


def test_predicted_kdist_spread():
    assert lofkit.log_kdist_spread_predicted(10, 2) == pytest.approx(0.1621, abs=1e-4)
    assert lofkit.log_kdist_spread_predicted(10, 8) == pytest.approx(0.1621 / 4, abs=1e-4)
