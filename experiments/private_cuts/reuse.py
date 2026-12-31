"""Accuracy of minimum-imbalance cuts chosen from a single noisy histogram.

The routines evaluate probabilities at a given *true* histogram. Their outputs
are not DP releases. Noise on each original bin is independent Laplace(0, 1/eps).
See docs/reuse.md for the proof, adjacency convention, and tie handling.
"""

from functools import lru_cache
from math import fsum, isfinite

import numpy as np
from scipy.special import gammaincc


@lru_cache(maxsize=1024)
def _mixture(k):
    """Shapes k-i and masses C(k+i-1,i)/2**(k+i), for 0 <= i < k."""
    shapes = np.arange(k, 0, -1, dtype=float)
    # Start at the largest i. All backward weight ratios are <= 1.
    i = shapes[1:]
    weights = np.ones(k)
    weights[:-1] = np.cumprod(2 * i / (k + i - 1))[::-1]
    weights *= 0.5 / weights.sum()
    return shapes, weights


def _tail(k, x):
    """P(sum of k standard Laplace variables > x), k >= 1 and x >= 0."""
    if x == 0:
        return 0.5
    shapes, weights = _mixture(k)
    return min(0.5, float(weights @ gammaincc(shapes, x)))


def _prepare(hist, masks, eps):
    eps = float(eps)
    if not isfinite(eps) or eps <= 0:
        raise ValueError("eps must be finite and strictly positive")
    h = np.asarray(hist)
    cuts = np.asarray(masks)
    if (h.ndim != 1 or h.dtype.kind not in "iuf"
            or not np.isfinite(h).all() or np.any(h < 0)):
        raise ValueError("hist must be a finite, nonnegative vector")
    if (cuts.ndim != 2 or cuts.dtype.kind != "b" or cuts.shape[0] == 0
            or cuts.shape[1] != h.size):
        raise ValueError("masks must be a nonempty boolean matrix of width len(hist)")
    if not cuts.any(axis=1).all() or cuts.all(axis=1).any():
        raise ValueError("each cut must have two nonempty sides")
    # Canonicalize each unordered split by forcing its first bit to zero.
    keys = np.packbits(cuts ^ cuts[:, :1], axis=1)
    if len({row.tobytes() for row in keys}) != len(cuts):
        raise ValueError("remove duplicate or complementary masks")
    if h.dtype.kind in "iu":
        # Preserve small differences between large integer counts.
        dtype = np.int64 if sum(map(int, h)) <= np.iinfo(np.int64).max else object
        h = h.astype(dtype)
        margins = np.where(cuts, h, -h).sum(axis=1).tolist()
    else:
        margins = [fsum(row) for row in np.where(cuts, h, -h)]
    return cuts, margins, eps


def _pair(a, b, k, d, eps):
    """Probability that noisy |b| < noisy |a|, given signed raw margins."""
    delta, shared = b - a, b + a
    if delta == 0 or shared == 0:
        return 0.5
    u = _tail(k, eps * (abs(delta) / 2))
    v = _tail(d - k, eps * (abs(shared) / 2))
    flip_one = u * (1 - v) + v * (1 - u)
    return flip_one if abs(a) < abs(b) else 1 - flip_one


def challenger_probability(hist, reference, challenger, eps):
    """Probability the challenger strictly beats the reference after noise."""
    cuts, (a, b), eps = _prepare(hist, [reference, challenger], eps)
    return _pair(a, b, np.count_nonzero(cuts[0] ^ cuts[1]), cuts.shape[1], eps)


def _bounds(hist, masks, eps, require_unique):
    cuts, margins, eps = _prepare(hist, masks, eps)
    best = min(map(abs, margins))
    winners = [i for i, a in enumerate(margins) if abs(a) == best]
    if require_unique and len(winners) != 1:
        raise ValueError("true optimum is tied, use optimal_set_bounds")
    # Losing to j requires that j beat every true winner if j is selected.
    errors = []
    for j, b in enumerate(margins):
        if abs(b) == best:
            continue
        errors.append(min(
            _pair(margins[i], b, np.count_nonzero(cuts[i] ^ cuts[j]),
                  cuts.shape[1], eps)
            for i in winners
        ))
    lower = max(0.0, 1 - fsum(errors))
    upper = 1 - max(errors, default=0.0) if len(winners) == 1 else 1.0
    return lower, upper


def bounds(hist, masks, eps):
    """Lower and upper probabilities of retaining a UNIQUE optimal cut."""
    return _bounds(hist, masks, eps, require_unique=True)


def optimal_set_bounds(hist, masks, eps):
    """Bounds for selecting any true minimizer, allowing tied true scores."""
    return _bounds(hist, masks, eps, require_unique=False)
