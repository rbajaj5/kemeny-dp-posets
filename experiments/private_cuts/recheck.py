"""Independent follow-ups for both pointwise 95% interval misses."""
import numpy as np
from scipy.stats import binomtest

from benchmark import write, trial
from recovery import fixture, projected, error_spectrum, all_small, success
from reuse import bounds


def main():
    h,t,inv,g = fixture(3)
    all_masks = all_small(inv,g)
    law = error_spectrum(h,all_masks)
    exact = success(h,t,law,.3)
    rerun = trial(h,t,all_masks,law,.3,500_000,618364)
    write("recheck_split.csv",[dict(instance="S3_full",epsilon=.3,joint_exact=exact,**rerun)])
    h, t, inv, _ = fixture(6)
    masks = projected(inv)
    eps, reps, seed = 10., 500_000, 618365
    lo, hi = bounds(h,masks,eps)
    out = trial(h,t,masks,error_spectrum(h,masks),eps,reps,seed,True)
    # Separate check of the closest competitor via gamma differences.
    s = 2*masks.astype(int)-1
    margins = s @ h
    i,j = np.argsort(abs(margins))[:2]
    k = np.count_nonzero(s[i] != s[j])
    a,b = margins[i],margins[j]
    rng = np.random.default_rng(seed+1)
    u = (b-a)/2 + np.diff(rng.gamma(k,1/eps,size=(reps,2)),axis=1).ravel()
    v = (b+a)/2 + np.diff(rng.gamma(len(h)-k,1/eps,size=(reps,2)),axis=1).ravel()
    pair_hits = int((u*v>0).sum())
    ci = binomtest(pair_hits,reps).proportion_ci(.95, method="exact")
    row = dict(instance="S6_proj", epsilon=eps, cut_lo=lo,cut_hi=hi,
               cut_mc=out['cut_hits']/reps,**out, pair_seed=seed+1,
               pair_hits=pair_hits, pair_mc=pair_hits/reps, pair_lo=ci.low,pair_hi=ci.high)
    print(row)
    write("recheck.csv",[row])


if __name__ == "__main__":
    main()
