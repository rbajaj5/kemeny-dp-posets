"""Synthetic iid S3 benchmark. Run from this directory with python sample_demo.py."""
import csv
from itertools import product
from pathlib import Path

import numpy as np

from sampling import analyze


RANKINGS = ("ABC", "BAC", "BCA", "CBA", "CAB", "ACB")
WEIGHTS = np.array([100, 80, 300, 120, 280, 120])
# Two chains ABC < BAC < BCA < CBA and ABC < ACB < CAB < CBA.
MASKS = np.array([[True, a >= 1, a == 2, False, b == 2, b >= 1]
                  for a, b in product(range(3), repeat=2)], dtype=bool)
BUDGETS = (.02, .05, .1, .2, .5, 1.)
TRIALS = 50_000
TAU = .2


def simulate(n, eps, seed):
    rng = np.random.default_rng(seed)
    probs = WEIGHTS / WEIGHTS.sum()
    hist = rng.multinomial(n, probs, size=TRIALS)
    active = hist + rng.laplace(scale=2. / eps, size=hist.shape) >= n * TAU
    clusters = np.all(active == (probs >= TAU), axis=1)
    signs = 2 * MASKS.astype(int) - 1
    exact = abs(signs @ WEIGHTS)
    losses = abs(hist @ signs.T)
    # Independent Gumbels implement the exponential mechanism on each sample.
    winners = np.argmax(-eps / 4 * losses + rng.gumbel(size=losses.shape), axis=1)
    cuts = exact[winners] == exact.min()
    return tuple(event.mean() for event in (clusters, cuts, clusters & cuts))


def main():
    out = Path(__file__).parent / "results" / "sampling.csv"
    with out.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("n", "epsilon_total", "trials", "seed", "cluster_exact", "cut_lo",
                         "cut_hi", "joint_lo", "joint_hi", "cluster_mc", "cut_mc", "joint_mc"))
        for n, eps in product((100, 400, 1000), BUDGETS):
            seed = 90210 + n * 1000 + round(eps * 100)
            theory = analyze(WEIGHTS, MASKS, n, TAU, eps / 2, eps / 2)
            simulated = simulate(n, eps, seed)
            writer.writerow((n, eps, TRIALS, seed, *(f"{p:.9f}" for p in (*theory, *simulated))))
    print(f"Wrote {out.name}.")


if __name__ == "__main__":
    main()
