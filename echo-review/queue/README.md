# Which research question should Echo run next?

**The first thing to check is whether a job can resume after an interruption.** In this simulation, shortest-job-first gave the lowest average turnaround in all six settings with free resumption. When interrupted work had to start over, delay-aware matching saved **1 minute 56 seconds per job** against shortest-job-first in the main experiment.

[How the scheduler works](METHODS.md) · [Python implementation](policies.py) · [Results](results/summary.csv) · [Paired comparisons](results/paired.csv) · [Historical timing sources](METHODS.md#timing-sources)

This is a scheduling experiment for a proposed public research queue. It uses [published Echo measurements](anchors.json) to set the time scale. Arrivals, availability and prediction errors are simulated. We had no access to a live queue and made no changes to Echo. These times describe the experiment only.

## A decision you can check by hand

Two jobs arrive together. One needs 3 seconds, the other 6. The host has three openings, from seconds 0–6, 10–13 and 20–26.

| First job | When each job finishes if interrupted work is lost | Mean turnaround | Mean with free resumption |
|---|---|---:|---:|
| Short, selected by SJF | Short at 3, long at 26 | 14.5 s | **8 s** |
| Long, selected by matching | Long at 6, short at 13 | **9.5 s** | 9.5 s |

The short job fits the second opening. The long job would have to wait until second 20 for another uninterrupted run. If progress can be saved, the long job can use seconds 3–6 and 10–13 instead. [This example runs as a test.](test_simulator.py)

## Four rules on the same jobs

The table shows **minutes from submission to completion** at 85% nominal load. Each policy saw the same 128 workloads of 64 jobs. The last two columns average each workload's 95th percentile. Lower is better.

| Scheduling rule | Mean, resume | Mean, restart | P95, resume | P95, restart |
|---|---:|---:|---:|---:|
| Strict FIFO | 12.13 | 109.56 | **26.85** | 207.41 |
| Shortest-job-first | **7.23** | 34.55 | 28.32 | 216.40 |
| Gale–Shapley | 9.97 | 33.83 | 32.39 | 200.41 |
| Delay-aware matching | 7.50 | **32.62** | 27.68 | **168.23** |

**Why are the restart times so large?** Only one in four planned openings can fit the 346-second research job. About 44 such jobs arrive per 100 openings at this load, and at most about 24 can finish per 100 openings on average, even before competing with shorter work. The simulation stops arrivals after 64 jobs and runs until every job finishes. The table measures a finite backlog under stress. [See the capacity calculation.](METHODS.md#why-a-queue-can-grow-below-100-load)

## Where matching helps and where it costs time

![Differences in mean turnaround. Matching is slower with free resumption in every setting. When jobs must restart, matching is faster at 50%, 85% and 115% load and with perfect forecasts.](results/turnaround.svg)

The last two rows use 85% nominal load. All intervals describe simulation uncertainty under the selected assumptions. Each paired difference uses the same jobs and interruptions for both policies.

- **Resume.** Matching took 15.9 seconds longer on average than SJF (approximate 95% interval +13.4 to +18.5). It cut the average longest wait for a first start from 48.35 to 37.45 minutes.
- **Restart.** Matching lowered mean turnaround by 5.6% against SJF, 3.6% against Gale–Shapley and 70.2% against strict FIFO. Against SJF the paired difference was −115.9 seconds (−156.4 to −75.3). It won 65 workloads, tied one and lost 62. The magnitude of the wins matters.
- **Short deadlines.** In that same restart test, 27.9% of jobs took over 15 minutes with matching, compared with 21.5% with SJF. A lower mean can come at the expense of more missed deadlines.
- **Sparse demand and long audits.** Both restart intervals cross zero. Those runs leave the direction of the advantage over SJF uncertain.

## Is the extra machinery worth it?

Two simpler controls are particularly informative. Allowing FIFO to skip a job that cannot fit brings its restart mean down to **33.25 minutes** and its P95 to **164.74 minutes**, slightly better on P95 than matching. Using the same age and size priorities without matching future openings gives a mean of **32.85 minutes**. The estimated gain from matching over that greedy rule is just 13.8 seconds, with a paired interval ranging from 31.0 seconds saved to 3.5 seconds lost.

**Practical recommendation.** Start with SJF if checkpoints are cheap. If work must restart, test the simple rules alongside matching before adopting a four-window forecast. Measure the actual cost of an interruption, the proportion of requests exceeding a target wait and how often a long job can fit. Only anonymized timing and status fields are needed for that comparison.

## Run it locally

From the root of this repository, with Python 3.10 or later and no third-party packages, run

```sh
cd echo-review/queue
python3 -m unittest -v
python3 benchmark.py --out replay
python3 plot.py replay
diff -ru results replay
```

The [methods and reproduction notes](METHODS.md) describe all seven rules, timing provenance, fixed seeds and individual results. [Return to the Echo review](../README.md) or [try the seven-candidate Kemeny problem](../Kemeny-S7-Task.md).

*Ravi Andrew Bajaj · 1 January 2027. Implementation and benchmarking assisted by OpenAI Codex. Independent simulation using public records. Ernos Labs has not reviewed these results as part of this work.*
