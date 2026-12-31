"""Separate two fixed peaks even when some other membership labels change."""
from math import exp
import numpy as np

from benchmark import write
from recovery import fixture, histogram_logp


def separation(hist, t, inv, eps, neighbors=None):
    """P(both specified vertices active and disconnected), single-release eps."""
    prob = .5*np.exp(-eps*abs(hist-t))
    p = np.where(hist >= t, 1-prob, prob)
    if len(hist) == 6:
        # Lex order ABC ACB BAC BCA CAB CBA. Two internally disjoint paths.
        if not np.array_equal(np.flatnonzero(hist >= t),[3,4]):
            raise ValueError("expected the two specified S3 peaks")
        v = p[3]*p[4]*(1-p[5])*(1-p[2]*p[0]*p[1])
        return v,v
    rank = inv.sum(1)
    d = inv.shape[1]
    if not np.array_equal(hist >= t, np.minimum(rank,d-rank) <= d//4):
        raise ValueError("expected the two specified caps")
    # At least one completely vacant intermediate rank suffices.
    miss = 1.
    for r in range(d//4 + 1, d - d//4):
        miss *= 1 - np.prod(1-p[rank==r])
    # Every crossing has a simple prefix of L gap vertices. Sum products
    # over all walks of that length as a nonnegative upper bound.
    if neighbors is not None:
        gap = (rank > d//4) & (rank < d-d//4)
        q = p * gap
        mass = q * (rank == d//4+1)
        for _ in range(d-2*(d//4)-2):
            mass = q * mass[neighbors].sum(axis=1)
        miss = min(miss, float(mass.sum()))
    ends = p[0]*p[-1]
    return max(exp(histogram_logp(hist,t,eps)), ends*(1-miss)), ends


def observed(graph, active, source, target):
    if not (active[source] and active[target]):
        return False
    seen = {source}
    todo = [source]
    for v in todo:
        for w in graph[v]:
            if active[w] and w not in seen:
                if w == target:
                    return False
                todo.append(w)
                seen.add(w)
    return True


def main():
    rows = []
    for k in range(3,9):
        h,t,inv,graph = fixture(k)
        a,b = (3,4) if k==3 else (0,len(h)-1)
        for eps in (.025,.05,.1,.2,.4):
            lo, hi = separation(h,t,inv,eps,np.asarray(graph))
            seed = 4800+1000*k+int(eps*1000)
            rng = np.random.default_rng(seed)
            reps = 5000 if k <= 6 else (1500 if k==7 else 500)
            count = 0
            for i in range(reps):
                active = h+rng.laplace(scale=1/eps,size=len(h)) >= t
                count += observed(graph,active,a,b)
            rows.append(dict(k=k,epsilon_hist=eps,source=a,target=b,
                             exact_membership=exp(histogram_logp(h,t,eps)),
                             separate_lo=lo,separate_hi=hi,seed=seed,
                             trials=reps,hits=count,separate_mc=count/reps))
    write('landmarks.csv',rows)


if __name__ == '__main__':
    main()
