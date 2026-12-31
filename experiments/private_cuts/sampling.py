"""Population guarantees for two independent DP mechanisms on the same ballots.

See docs/sampling.md. All input weights and all diagnostics are public synthetic
or model quantities. This is an analysis routine, not a private release API.
"""
from fractions import Fraction
from typing import NamedTuple

import numpy as np
from scipy.special import expit
from scipy.stats import poisson


class Result(NamedTuple):
    cluster: float
    cut_lower: float
    cut_upper: float
    joint_lower: float
    joint_upper: float


def _product(rows, n):
    """Truncated convolution of nonnegative coefficient vectors."""
    if len(rows) == 0:
        unit = np.zeros(n + 1)
        unit[0] = 1.
        return unit
    out = rows[0]
    for row in rows[1:]:
        out = np.convolve(out, row)[:n + 1]
    return out


def _signed_mass(pos, neg, k):
    """Two arrays for nonnegative and negative differences at fixed total k."""
    mass = pos[:k + 1] * neg[k::-1]
    plus = np.zeros(k + 2)
    minus = np.zeros(k + 2)
    plus[k % 2:k + 1:2] = mass[(k + 1) // 2:]
    minus[k % 2:k + 1:2] = mass[:k // 2 + 1][::-1]
    minus[0] = 0.  # assign ties once
    return plus, minus, plus[::-1].cumsum()[::-1], minus[::-1].cumsum()[::-1]


def _gap_law(rows, ref, alt, denom):
    """Mass of (loss_alt - loss_ref)/2, possibly weighted by cluster success."""
    n = rows.shape[1] - 1
    pp, mm, mp, pm = (_product(rows[sel], n) for sel in
                      (ref & alt, ~ref & ~alt, ~ref & alt, ref & ~alt))
    width = n // 2
    same, opposite = np.zeros(width + 1), np.zeros(width + 1)
    for k in range(n + 1):
        a, b, A, B = _signed_mass(pp, mm, k)
        c, d, C, D = _signed_mass(mp, pm, n - k)
        # Disjoint events |X| = s <= |Y| and |Y| = s < |X|.
        stop = min(k, n - k) + 1
        r, r1 = slice(0, stop), slice(1, stop + 1)
        same[r] += a[r]*C[r] + b[r]*D[r] + A[r1]*c[r] + B[r1]*d[r]
        opposite[r] += a[r]*D[r] + b[r]*C[r] + A[r1]*d[r] + B[r1]*c[r]
    same[0] += opposite[0]
    return np.r_[opposite[:0:-1], same] / denom


def _bounds(rows, masks, losses, n, eps, denom, total):
    """Sandwich P(select any population optimum AND weighting event)."""
    best = min(losses)
    good = [i for i, v in enumerate(losses) if v == best]
    bad = [j for j, v in enumerate(losses) if v != best]
    if not bad or total == 0.:
        return total, total
    x = eps * np.arange(-(n // 2), n // 2 + 1, dtype=float)
    p_ref = expit(x)
    p_alt = expit(-x)
    lo, hi = 0., 0.
    # A public population plug-in anchor sharpens the union lower bound.
    anchors = np.exp(-eps * np.array([losses[j] - best for j in bad]) / 2)
    base = 1. + anchors.sum()
    for i in good:
        union = above_cost = below_gain = 0.
        up = total
        for j, anchor in zip(bad, anchors):
            law = _gap_law(rows, masks[i], masks[j], denom)
            union += law @ p_alt
            up = min(up, law @ p_ref)
            # (r-anchor)_+ / (base + (r-anchor)_+) with r=exp(-x).
            # Multiplying numerator and denominator by 1/(1+r) avoids overflow.
            above = np.maximum(0., p_alt - anchor * p_ref)
            above_cost += law @ (above / (base * p_ref + above))
            below_gain += law @ np.maximum(0., anchor * p_ref - p_alt)
        lo = max(lo, total - union, (total - above_cost) / base)
        hi += min(up, (total + below_gain) / base)
    # A second lower bound follows from the worst possible loss range.
    lo = max(lo, total * expit(np.log(len(good) / len(bad)) - eps * n / 2))
    hi = min(total, hi)
    if lo > hi + 1e-9:
        raise ArithmeticError("Bounds crossed beyond numerical tolerance")
    return float(min(lo, hi)), float(hi)


def analyze(weights, masks, n, tau, eps_h, eps_c):
    """Exact cluster probability and brackets for cut and joint probabilities.

    weights: one nonnegative integer per public profile, normalized internally.
    masks: distinct Boolean rows for a fixed finite family of candidate ideals.
    n: positive design sample size. tau: public probability threshold in [0,1].
    eps_h and eps_c: strictly positive histogram and cut budgets.
    """
    vals = list(weights)
    if not vals or any(not isinstance(w, (int, np.integer)) or w < 0 for w in vals):
        raise ValueError("weights must be nonnegative integers")
    vals = [int(v) for v in vals]
    W = sum(vals)
    masks = np.asarray(masks)
    if (W == 0 or masks.ndim != 2 or masks.dtype != bool or masks.shape[1] != len(vals)
            or not len(masks) or len(np.unique(masks, axis=0)) != len(masks)):
        raise ValueError("need positive total weight and distinct Boolean masks")
    tau = Fraction(str(tau))
    if (not isinstance(n, (int, np.integer)) or n < 1 or not 0 <= tau <= 1
            or not np.isfinite([eps_h, eps_c]).all() or min(eps_h, eps_c) <= 0):
        raise ValueError("invalid n, tau or privacy budgets")
    n = int(n)
    target = np.array([w * tau.denominator >= W * tau.numerator for w in vals])
    k = np.arange(n + 1)
    dist = (k - float(n * tau)) * np.where(target[:, None], 1., -1.)
    tail = .5 * np.exp(-eps_h * np.abs(dist))
    correct = np.where(dist >= 0., 1. - tail, tail)
    rows = poisson.pmf(k, np.array([n * w / W for w in vals])[:, None])
    denom = poisson.pmf(n, n)
    weighted = rows * correct
    cluster = float(np.clip(_product(weighted, n)[n] / denom, 0., 1.))
    # Preserve exact target ties before converting the anchor gaps to float.
    integer_losses = [abs(2 * sum(w for w, hit in zip(vals, row) if hit) - W)
                      for row in masks]
    minimum = min(integer_losses)
    losses = [n * (v - minimum) / W for v in integer_losses]
    cut = _bounds(rows, masks, losses, n, eps_c, denom, 1.)
    joint = _bounds(weighted, masks, losses, n, eps_c, denom, cluster)
    # Intersect with elementary event inclusions.
    hi = min(joint[1], cut[1])
    lo = min(hi, max(joint[0], cluster + cut[0] - 1.))
    return Result(cluster, *cut, lo, hi)
