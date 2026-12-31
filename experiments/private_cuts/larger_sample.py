"""Multinomial recovery for public inversion-rank thresholds on S4 and S5."""
from fractions import Fraction
import numpy as np

from benchmark import write
from recovery import fixture
from sampling import analyze


def main():
    rows = []
    reps = 20_000
    for k, n in [(4,300), (4,1200), (5,1200)]:
        h, t, inv, graph = fixture(k)
        d = inv.shape[1]
        masks = inv.sum(1) < np.arange(1,d+1)[:,None]
        signs = 2 * masks.astype(int) - 1
        loss = abs(signs @ h)
        for eps in (.1,.5,2.):
            seed = 180000 + 10000*k + n + int(100*eps)
            p = h / h.sum()
            level = Fraction(int(t), int(h.sum()))
            law = analyze(h,masks,n,level,eps/2,eps/2)
            rng = np.random.default_rng(seed)
            hits = np.zeros(3, int)
            for _ in range(reps//500):
                sample = rng.multinomial(n,p,500)
                y = sample + rng.laplace(scale=2/eps,size=sample.shape)
                a = ((y >= float(n*level)) == (h >= t)).all(axis=1)
                scores = -eps/4 * abs(sample @ signs.T)
                choice = np.argmax(scores + rng.gumbel(size=scores.shape), axis=1)
                b = loss[choice] == loss.min()
                hits += [a.sum(), b.sum(), (a & b).sum()]
            rows.append(dict(k=k, n=n, cuts=d, tau=str(level), epsilon=eps, seed=seed,
                             trials=reps, **law._asdict(), cluster_mc=hits[0]/reps,
                             cut_mc=hits[1]/reps, joint_mc=hits[2]/reps))
            print(k,n,eps,law,hits/reps,flush=True)
    write("larger_sampling.csv",rows)


if __name__ == "__main__":
    main()
