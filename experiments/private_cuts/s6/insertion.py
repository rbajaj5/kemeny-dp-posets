"""Exact weighted weak-order ideal counting by insertion chains.

A full S6 *plan* is cheap. Its dense contraction is impractical at present.
The same recurrence contracts smaller orders and rank-restricted instances.
"""
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from itertools import permutations, product
from math import prod
from numbers import Integral


@dataclass
class Problem:
    # Vertex labels are indices of lexicographic (k-1)-letter permutations.
    # States are literal prefix lengths. Costs omit the forced lower ranks.
    states: list
    cost: list
    edges: list
    forced: int
    degree: int


def build(k, weights, low=0, high=None):
    """Free ranks low..high inclusive. Force all ranks below, exclude above."""
    maximum = k*(k-1)//2
    if high is None:
        high = maximum
    if not (2 <= k <= 6 and 0 <= low <= high <= maximum):
        raise ValueError("expected k in 2..6 and a nonempty rank window")
    words = list(permutations(range(k)))
    if len(weights) != len(words) or any(not isinstance(x, Integral) or x < 1 for x in weights):
        raise ValueError("supply one positive integer per lexicographic permutation")
    weight = dict(zip(words, map(int, weights)))
    base = list(permutations(range(k-1)))
    index = {w: i for i, w in enumerate(base)}
    states, cost, edges = [], [], []
    forced = degree = 0
    for w in base:
        rank = sum(x > y for i, x in enumerate(w) for y in w[i+1:])
        lo = min(k, max(0, low-rank))
        hi = min(k, max(0, high-rank+1))
        prefixes = [0]
        for position in range(k-1, -1, -1):
            v = w[:position]+(k-1,)+w[position:]
            prefixes.append(prefixes[-1]+weight[v])
        forced += prefixes[lo]
        degree += prefixes[hi]-prefixes[lo]
        states.append(range(lo, hi+1))
        cost.append([x-prefixes[lo] for x in prefixes[lo:hi+1]])
    for i, w in enumerate(base):
        for r in range(k-2):
            if w[r] > w[r+1]:
                continue
            j = index[w[:r]+(w[r+1], w[r])+w[r+2:]]
            # Count insertion levels zero-based from the right. At k-2-r,
            # the inserted letter blocks precisely this adjacent swap.
            levels = tuple(t for t in range(k) if t != k-2-r and
                           all(states[v].start <= t < states[v].stop-1 for v in (i, j)))
            if levels:
                edges.append({i: levels, j: levels})
    return Problem(states, cost, edges, forced, degree)


def _scope(v, scopes):
    # The new factor inspects only threshold bits present in its children.
    union = defaultdict(set)
    for factor in scopes:
        if v in factor:
            for w, levels in factor.items():
                if w != v:
                    union[w].update(levels)
    return {w: tuple(sorted(union[w])) for w in sorted(union)}


def _size(scope):
    return prod(len(levels)+1 for levels in scope.values())


def plan(problem):
    """Deterministic greedy order. Report peak *output* entries before allocation."""
    scopes = problem.edges.copy()
    remaining = set(range(len(problem.states)))
    order = []
    while remaining:
        links = {v: set() for v in remaining}
        incident = defaultdict(list)
        for scope in scopes:
            for v in scope:
                incident[v].append(scope)
                links[v].update(scope)
        def score(v):
            bag = _scope(v, incident[v])
            fill = sum(len(bag.keys()-links[w]) for w in bag)
            cells = _size(bag)
            return (cells*(1+fill), fill, v)
        v = min(remaining, key=score)
        bag = _scope(v, incident[v])
        order.append((v, len(bag), _size(bag)))
        remaining.remove(v)
        scopes = [s for s in scopes if v not in s] + [bag]
    return order


def _reduce(v, factors, out, states, shifts, modulus):
    # Each child has a lexicographic table. Precompute its strided row index
    # as an additive function of the independent boundary prefix choices.
    strides = []
    for scope, _ in factors:
        stride = 1
        step = {}
        for w in reversed(scope):
            step[w] = stride
            stride *= len(scope[w])+1
        strides.append(step)
    def offsets(w, a):
        return tuple(step[w]*bisect_left(scope[w], a) if w in scope else 0
                     for (scope, _), step in zip(factors, strides))
    choices = [[offsets(w, 0)] + [offsets(w, t+1) for t in levels]
               for w, levels in out.items()]
    self_rows = [(offsets(v, a), shift) for a, shift in zip(states, shifts)]
    tables = [table for _, table in factors]
    result = []
    for boundary in product(*choices):
        base = tuple(map(sum, zip(*boundary))) if boundary else (0,)*len(tables)
        total = 0
        for row, shift in self_rows:
            term = 1
            for table, x, y in zip(tables, base, row):
                term *= table[x+y]
                if not term:
                    break
            total += term << shift
        result.append(total if modulus is None else total % modulus)
    return result


def contract(problem, order, bits=0, max_cells=500_000, modulus=None):
    """Evaluate the free-volume polynomial at 2**bits, or at 1 for a count.

    If requested, reduce each table entry modulo a positive integer.
    The guard limits the largest table's number of cells, not its bytes.
    Set max_cells=None to remove this guard. Inspect plan() first.
    """
    if bits < 0 or (modulus is not None and modulus < 2):
        raise ValueError("expected bits >= 0 and optional modulus >= 2")
    if sorted(x[0] for x in order) != list(range(len(problem.states))):
        raise ValueError("eliminate each chain exactly once")
    if max_cells is not None and max(x[2] for x in order) > max_cells:
        raise MemoryError("planned factor exceeds max_cells")
    factors = []
    for edge in problem.edges:
        d = len(next(iter(edge.values())))+1
        factors.append((edge, [int(a >= b) for a in range(d) for b in range(d)]))
    for v, _, _ in order:
        incident = [(s, x) for s, x in factors if v in s]
        factors = [(s, x) for s, x in factors if v not in s]
        out = _scope(v, [s for s, _ in incident])
        if max_cells is not None and _size(out) > max_cells:
            raise MemoryError("factor exceeds max_cells")
        table = _reduce(v, incident, out, problem.states[v],
                        [bits*x for x in problem.cost[v]], modulus)
        factors.append((out, table))
    result = prod(table[0] for _, table in factors)
    return result if modulus is None else result % modulus


def polynomial(problem, max_cells=10_000):
    """Exact coefficients from volume zero through the largest allowed volume."""
    order = plan(problem)
    count = contract(problem, order, max_cells=max_cells)
    width = (count.bit_length()+7)//8
    packed = contract(problem, order, 8*width, max_cells=max_cells)
    data = packed.to_bytes(width*(problem.degree+1), 'little')
    coefficients = [0]*problem.forced + [int.from_bytes(data[i:i+width], 'little')
                                          for i in range(0, len(data), width)]
    if sum(coefficients) != count:
        raise ArithmeticError("coefficient checksum failed")
    return coefficients
