"""LOF helpers for the MinPts study: data generators, torus distances and per-MinPts statistics."""
import numpy as np
from scipy.special import polygamma
from sklearn.neighbors import LocalOutlierFactor, NearestNeighbors

# Sizes from the paper's text; centres and radii read from the Figure 8 inset (unit-square coordinates).
FIG8_CLUSTERS = (
    ("S1", 10, (0.26, 0.88), 0.02),
    ("S2", 35, (0.535, 0.88), 0.04),
    ("S3", 500, (0.44, 0.29), 0.10),
)


def rng_for(seed, *stream):
    return np.random.default_rng([seed, *stream])


def uniform_disc(rng, n, centre, radius):
    r = radius * np.sqrt(rng.random(n))
    t = 2.0 * np.pi * rng.random(n)
    return np.column_stack([centre[0] + r * np.cos(t), centre[1] + r * np.sin(t)])


def fig8_data(seed):
    rng = rng_for(seed, 8)
    parts, labels = [], []
    for name, n, centre, radius in FIG8_CLUSTERS:
        parts.append(uniform_disc(rng, n, centre, radius))
        labels += [name] * n
    return np.vstack(parts), np.array(labels)


def gaussian_data(seed, n=500, d=2):
    return rng_for(seed, 7, d).standard_normal((n, d))


def homogeneous_data(seed, n, d):
    return rng_for(seed, 1, d).random((n, d))


def torus_distances(x):
    """Euclidean distance on the unit torus: a coordinate difference above 0.5 wraps around."""
    n, d = x.shape
    d2 = np.zeros((n, n))
    for j in range(d):
        diff = np.abs(x[:, j, None] - x[None, :, j])
        np.minimum(diff, 1.0 - diff, out=diff)
        d2 += diff * diff
    return np.sqrt(d2)


def cube_distances(x):
    sq = np.einsum("ij,ij->i", x, x)
    d2 = sq[:, None] + sq[None, :] - 2.0 * x @ x.T
    np.maximum(d2, 0.0, out=d2)
    np.fill_diagonal(d2, 0.0)
    return np.sqrt(d2)


def lof_scores(x, min_pts, precomputed=False):
    """The paper's LOF (Definition 7) from scikit-learn, which stores its negative."""
    model = LocalOutlierFactor(n_neighbors=min_pts, metric="precomputed" if precomputed else "minkowski")
    model.fit(x)
    return -model.negative_outlier_factor_


def neighbour_table(x, k, precomputed=False):
    """Indices and distances of the k nearest neighbours of every object, the object itself excluded."""
    nn = NearestNeighbors(n_neighbors=k, metric="precomputed" if precomputed else "minkowski").fit(x)
    dist, ind = nn.kneighbors()
    return dist, ind


def first_minpts_reaching(ind, labels, members, target):
    """For each object in `members`, the first MinPts whose MinPts-neighbourhood holds an object labelled `target`.
    Returns None for an object whose table never reaches the target."""
    out = []
    for i in members:
        hits = np.nonzero(labels[ind[i]] == target)[0]
        out.append(int(hits[0]) + 1 if hits.size else None)
    return out


def reverse_counts(ind):
    """How many other objects list each object among their nearest neighbours (the in-degree of the k-nn graph)."""
    return np.bincount(ind.ravel(), minlength=ind.shape[0])


def tail_excess(scores, q=0.99):
    return float(np.quantile(scores, q) - 1.0)


def log_kdist_spread_predicted(k, d):
    """Spread of log k-distance under a Poisson process: the k-nn ball volume is Gamma(k), the radius its d-th root."""
    return float(np.sqrt(polygamma(1, k)) / d)
