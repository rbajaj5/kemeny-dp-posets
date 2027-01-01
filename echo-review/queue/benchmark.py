"""Reproduce every table from the timing anchors using only the Python stdlib."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

from policies import POLICIES
from simulator import SCENARIOS, generate, simulate, audit

ROOT = Path(__file__).resolve().parent
SEEDS = 128


def trial(scenario, seed):
    trace = generate(scenario, seed)
    rows = []
    for name in POLICIES:
        log = simulate(trace, name, scenario.resume)
        scores = audit(trace, log, scenario.resume)
        rows.append(dict(seed=seed, policy=name, **scores))
    return rows


def save(path, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: f"{v:.6f}" if isinstance(v, float) else v
                        for k, v in row.items()})


def summarize(name, trials):
    summary, pairs = [], []
    for i, policy in enumerate(POLICIES):
        rows = [trial[i] for trial in trials]
        metrics = [k for k in rows[0] if k not in ("policy", "seed")]
        averages = {k: mean(r[k] for r in rows if r[k] is not None) for k in metrics}
        summary.append(dict(scenario=name, policy=policy, seeds=len(rows), **averages))
        if policy == "Delay":
            continue
        for metric in ("mean_s", "p95_s", "wait_s", "max_wait_s", "research_s",
                       "over_15m_pct", "restart_loss_s"):
            paired = [(trial[POLICIES.index("Delay")][metric], trial[i][metric])
                      for trial in trials if trial[i][metric] is not None]
            diff = [a-b for a, b in paired]
            delta = mean(diff)
            half = 1.96 * stdev(diff) / sqrt(len(diff))
            base = mean(b for _, b in paired)
            pairs.append(dict(scenario=name, baseline=policy, metric=metric,
                              n=len(diff), delta=delta, low=delta-half, high=delta+half,
                              pct=100*delta/base if base else None,
                              wins=sum(d<0 for d in diff), ties=diff.count(0),
                              losses=sum(d>0 for d in diff)))
    return summary, pairs


def run(folder, seeds, workers):
    folder.mkdir(exist_ok=True, parents=True)
    all_rows, comparisons = [], []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for sc in SCENARIOS:
            trials = list(pool.map(partial(trial, sc), range(seeds), chunksize=4))
            save(folder / (sc.name+".csv"), [row for trial in trials for row in trial])
            rows, pairs = summarize(sc.name, trials)
            all_rows.extend(rows)
            comparisons.extend(pairs)
            print(sc.name, " ".join(f"{r['policy']} {r['mean_s']:.1f}s" for r in rows),
                  flush=True)
    save(folder / "summary.csv", all_rows)
    save(folder / "paired.csv", comparisons)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "results")
    p.add_argument("--seeds", type=int, default=SEEDS)
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    if a.seeds < 2 or a.workers < 1:
        p.error("need at least two seeds and one worker")
    run(a.out, a.seeds, a.workers)
