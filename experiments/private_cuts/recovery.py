"""Weak-order conditional recovery. Synthetic audits only."""
from itertools import combinations, permutations
from collections import Counter
from math import exp, log
import numpy as np
from scipy.optimize import brentq


def weak_order(k):
    """Lexicographic permutations, inversion indicators, undirected covers."""
    if not 2 <= k <= 8:
        raise ValueError("audit instances support 2..8 candidates")
    words = list(permutations(range(k)))
    loc = {p: i for i, p in enumerate(words)}
    pos = np.argsort(np.array(words), axis=1)
    inv = np.stack([pos[:, i] > pos[:, j]
                    for i, j in combinations(range(k), 2)], axis=1)
    graph = [tuple(loc[p[:i] + (p[i+1], p[i]) + p[i+2:]]
                   for i in range(k-1)) for p in words]
    return words, inv, graph


def components(graph, active):
    """Partition of active vertices, retaining isolated vertices."""
    unseen = set(np.flatnonzero(active).tolist())
    parts = []
    while unseen:
        part = [unseen.pop()]
        for v in part:
            for w in graph[v]:
                if w in unseen:
                    unseen.remove(w)
                    part.append(w)
        parts.append(tuple(sorted(part)))
    return tuple(sorted(parts))


def all_small(inv, graph):
    """Enumerate nontrivial ideals in a topological order for k <= 4."""
    if len(inv) > 24:
        raise ValueError("use the transfer program on S5")
    r = inv.sum(1)
    order = np.argsort(r, kind="stable")
    lower = [[w for w in graph[v] if r[w] < r[v]] for v in range(len(r))]
    x = np.zeros(len(r), dtype=bool)
    out = []

    def visit(i):
        if i == len(order):
            if x.any() and not x.all():
                out.append(x.copy())
            return
        v = order[i]
        visit(i+1)
        if all(x[w] for w in lower[v]):
            x[v] = True
            visit(i+1)
            x[v] = False
    visit(0)
    return np.array(out)


def projected(inv):
    """Distinct proper nonempty cuts for rank and one-heavy projections."""
    d = inv.shape[1]
    r = inv.sum(1, dtype=int)
    seen = {}
    for j in range(-1, d):
        h = r if j < 0 else r + d * inv[:, j]
        for t in np.unique(h)[:-1]:
            seen.setdefault(np.packbits(h <= t).tobytes(), (j, int(t)))
    packed = np.frombuffer(b''.join(seen), np.uint8).reshape(len(seen), -1)
    return np.unpackbits(packed, axis=1, count=len(r)).view(bool)


def fixture(k):
    """Histogram, public count level, inversion matrix and graph on S_k."""
    words, inv, graph = weak_order(k)
    if k == 3:
        # Lexicographic order ABC ACB BAC BCA CAB CBA.
        return np.array([100,120,80,300,280,120]), 200., inv, graph
    d = inv.shape[1]
    r = inv.sum(1)
    cap = np.minimum(r, d-r) <= d//4
    rng = np.random.default_rng(20261231 + k)
    counts = 10 + rng.integers(0, 31, len(words)) + 80 * cap
    return counts, 65., inv, graph


def error_spectrum(hist, masks):
    """Group nontrivial ideals by absolute imbalance."""
    hist = np.asarray(hist, dtype=np.int64)
    losses = np.abs(2 * np.asarray(masks, dtype=bool).dot(hist) - hist.sum())
    return Counter(map(int, losses))


def from_volumes(volumes):
    n = max(volumes)
    out = Counter()
    for v, count in volumes.items():
        if 0 < v < n and count:
            out[abs(2*v-n)] += count
    return out


def _rate_law(spectrum):
    best = min(spectrum)
    gaps = np.array(sorted(spectrum), dtype=float) - best
    mult = np.array([spectrum[s] for s in sorted(spectrum)], dtype=float)
    return gaps, mult


def histogram_logp(hist, level, eps):
    """Entire component family at one level, including zero-budget limit."""
    if eps < 0:
        raise ValueError("negative budget")
    return float(np.log1p(-.5 * np.exp(-eps*np.abs(np.asarray(hist)-level))).sum())


def grid_logp(hist, levels, eps):
    """All component families simultaneously with the same noise."""
    levels = np.unique(levels)
    if not levels.size or eps <= 0 or not np.all(np.isfinite(levels)):
        raise ValueError("require finite thresholds and positive epsilon")
    a = np.r_[-np.inf, levels, np.inf]
    x = np.asarray(hist, float)
    j = np.searchsorted(a, x, side='right')
    mass = -.5 * (np.expm1(-eps*(x-a[j-1])) + np.expm1(-eps*(a[j]-x)))
    return float(np.log(mass).sum())


def cut_logp(spectrum, eps):
    if eps < 0:
        raise ValueError("negative budget")
    gaps, mult = _rate_law(spectrum)
    return -float(np.log1p(np.dot(mult[1:] / mult[0],
                                  np.exp(-.5*eps*gaps[1:]))))


def best_split(hist, level, spectrum, total):
    """Oracle histogram budget for conditional joint recovery, endpoints as limits."""
    if total <= 0:
        raise ValueError("nonpositive total")
    dist, count = np.unique(np.abs(np.asarray(hist)-level), return_counts=True)
    gaps, mult = _rate_law(spectrum)

    def derivative(a):
        q = .5 * np.exp(-a*dist)
        z = mult * np.exp(-.5*(total-a)*gaps)
        return np.dot(count*dist, q/(1-q)) - .5 * np.dot(gaps,z)/z.sum()

    if derivative(0.) <= 0:
        return 0.
    if derivative(total) >= 0:
        return total
    return brentq(derivative, 0., total, xtol=1e-14)


def success(hist, level, spectrum, eps, fraction=.5):
    a = eps*fraction if fraction is not None else best_split(hist, level, spectrum, eps)
    if not 0 <= a <= eps:
        raise ValueError("invalid split")
    return exp(histogram_logp(hist, level, a) + cut_logp(spectrum, eps-a))


def budget_for(hist, level, spectrum, target=.95, fraction=.5):
    """Invert the exact law for strict margins."""
    if np.any(np.asarray(hist) == level) or not 0 < target < 1:
        raise ValueError("require strict margins and target in (0,1)")
    if fraction is not None and not 0 < fraction < 1:
        raise ValueError("require interior split or oracle")
    f = lambda e: success(hist, level, spectrum, e, fraction) - target
    hi = 1.
    while f(hi) < 0:
        hi *= 2
    if f(1e-12) >= 0:
        return 0.
    return brentq(f, 1e-12, hi)


def gap_lower(hist, level, spectrum, a, b):
    """Product bound from the two margins and multiplicities."""
    d = np.min(np.abs(np.asarray(hist)-level))
    gaps, mult = _rate_law(spectrum)
    ratio = 0 if len(gaps) == 1 else (mult.sum()/mult[0]-1)*exp(-.5*b*gaps[1])
    return exp(len(hist)*log(1-.5*exp(-a*d)))/(1+ratio)
