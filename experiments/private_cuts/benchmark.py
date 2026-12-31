"""Finite-law and direct Monte Carlo checks on synthetic weak-order instances."""
import csv
from math import exp
from pathlib import Path

import numpy as np
from scipy.stats import binomtest
from recovery import (fixture, all_small, projected, components, error_spectrum,
                      from_volumes, histogram_logp, cut_logp, gap_lower,
                      budget_for, best_split, success, grid_logp)
from reuse import optimal_set_bounds

OUT = Path(__file__).parent / "results"
GRID = (.02, .05, .1, .2, .5, 1., 2., 3., 4., 5., 6., 8., 10., 12., 16.)
REPS = 20_000


def write(filename, rows):
    with (OUT / filename).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: format(v, ".12g") if isinstance(v, float) else v
                        for k, v in row.items()})


def instances():
    for k in range(3, 9):
        h, t, inv, g = fixture(k)
        if k <= 4:
            masks = all_small(inv, g)
            yield f"S{k}_full", h, t, g, masks, error_spectrum(h, masks)
        if k == 5:
            with (OUT / "all_ideals_s5_weighted.csv").open() as f:
                vol = {int(r["volume"]): int(r["multiplicity"]) for r in csv.DictReader(f)}
            spectrum = {20*l: v for l, v in from_volumes(vol).items()}
            rank = inv.sum(1)
            cap = np.minimum(rank, 10-rank) <= 2
            yield "S5_full", 20 + 100*cap, 70., g, None, spectrum
        if k >= 4:
            masks = projected(inv)
            yield f"S{k}_proj", h, t, g, masks, error_spectrum(h, masks)
    # Use the same asymmetric S5 histogram as the projected instance.
    h, t, _, g = fixture(5)
    with (OUT / "all_ideals_s5_mixed.csv").open() as f:
        vol = {int(r["volume"]): int(r["multiplicity"]) for r in csv.DictReader(f)}
    yield "S5_mixed_full", h, t, g, None, from_volumes(vol)


def trial(h, t, masks, spectrum, eps, reps, seed, reuse=False):
    # Use independent per-cut Gumbels when materialized. For S5_full sample
    # grouped scores with log multiplicity, without generating individual ideals.
    rng = np.random.default_rng(seed)
    a = eps if reuse else eps/2
    if masks is None:
        loss = np.array(sorted(spectrum))
        logits = np.log([spectrum[l] for l in loss]) - eps*loss/4
    else:
        loss = abs(2 * (masks @ h) - h.sum())
        if reuse:
            signs = 2*masks.astype(float)-1
        logits = -eps*loss/4
    wins, clusters, both = 0, 0, 0
    batch = min(512, 2_000_000//len(h))
    for i in range(0, reps, batch):
        size = min(batch, reps-i)
        y = h + rng.laplace(scale=1/a, size=(size,len(h)))
        ok = ((y >= t) == (h >= t)).all(axis=1)
        if reuse:
            winner = np.argmin(abs(y @ signs.T), axis=1)
        else:
            winner = np.argmax(logits+rng.gumbel(size=(size,len(loss))), axis=1)
        good = loss[winner] == loss.min()
        wins += int(good.sum())
        clusters += int(ok.sum())
        both += int((good & ok).sum())
    ci = binomtest(both, reps).proportion_ci(.95, method="exact")
    return dict(seed=seed, trials=reps, cluster_hits=clusters, cut_hits=wins, joint_hits=both,
                joint_mc=both/reps, ci95_lo=ci.low, ci95_hi=ci.high)


def levels(name, t):
    if name == "S3_full":
        return [90.5,t,290.5]
    if name == "S5_full":
        return [10.5,t,130.5]
    return [25.5,t,105.5]


def main():
    info, curves, mc, shared = [], [], [], []
    for idx, (name, h, t, graph, masks, spec) in enumerate(instances()):
        sizes = [len(c) for c in components(graph,h >= t)]
        assert len(sizes) == 2
        first, second = sorted(spec)[:2]
        e = budget_for(h, t, spec)
        oracle = budget_for(h, t, spec, fraction=None)
        info.append(dict(instance=name, cells=len(h), ballots=int(h.sum()), level=t,
                         cluster_sizes="+".join(map(str,sizes)), cuts=sum(spec.values()),
                         min_loss=first, winners=spec[first], gap=second-first,
                         min_margin=float(min(abs(h-t))), eps95_half=e,
                         eps95_oracle=oracle, oracle_hist_share=best_split(h,t,spec,oracle)/oracle))
        print(name, info[-1], flush=True)
        for eps in GRID:
            a = eps/2
            lh = histogram_logp(h,t,a)
            lc = cut_logp(spec,a)
            curves.append(dict(instance=name, epsilon=eps, cluster=exp(lh), cut=exp(lc),
                               joint=exp(lh+lc), log_joint=lh+lc, gap_bound=gap_lower(h,t,spec,a,a),
                               oracle_joint=success(h,t,spec,eps,None),
                               three_levels=exp(grid_logp(h,levels(name,t),a))))
        grid = {"S3_full": (.05,.1,.2,.3),
                "S8_proj": (.5,1.,3.), "S7_proj": (.5,1.,2.)}.get(name, (.2,.5,1.,3.,6.))
        for j,eps in enumerate(grid):
            reps = {5040: 8000, 40320: 3000}.get(len(h), REPS)
            stats = trial(h,t,masks,spec,eps,reps,84000+idx*100+j)
            mc.append(dict(instance=name,epsilon=eps,joint_exact=success(h,t,spec,eps),**stats))
        if masks is not None and len(h) <= 720:
            for j,eps in enumerate((.1,.5,1.,2.,5.,10.)):
                lo,hi = optimal_set_bounds(h,masks,eps)
                p = exp(histogram_logp(h,t,eps))
                stats = trial(h,t,masks,spec,eps,REPS,95000+idx*100+j,True)
                shared.append(dict(instance=name,epsilon=eps,cut_lo=lo,cut_hi=hi,
                                   cut_mc=stats["cut_hits"]/REPS,cluster=p,
                                   joint_lo=max(0.,lo+p-1),joint_hi=min(hi,p),**stats))
    write("instances.csv",info)
    write("curves.csv",curves)
    write("checks.csv",mc)
    write("reuse.csv",shared)


if __name__ == "__main__":
    main()
