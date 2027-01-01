# How the queue benchmark works

[Results for readers](README.md) · [Dispatch rules](policies.py) · [Simulator](simulator.py) · [Runner](benchmark.py) · [All scenario means](results/summary.csv) · [Paired differences](results/paired.csv)

The experiment asks which waiting job should use an opening before owner work returns. A public job can never run beyond an actual cutoff. This models a hard interruption mechanism with zero switching cost. Owner delay is therefore zero by construction. It would need to be measured in a deployment.

## Timing sources

The [six values](anchors.json) come from four files at [Echo revision ef5d179](https://github.com/MettaMazza/Echo/tree/ef5d179cdb1b6a1b1c976f5c05114ce05fa5d527). Times are seconds.

| Observed workflow | Wall time | Use in the experiment |
|---|---:|---|
| [Calculation](https://github.com/MettaMazza/Echo/blob/ef5d179cdb1b6a1b1c976f5c05114ce05fa5d527/docs/releases/1.9/retained-verification.json#L15-L17) | 12.155 | Short job |
| [Ordinary arithmetic follow-up](https://github.com/MettaMazza/Echo/blob/ef5d179cdb1b6a1b1c976f5c05114ce05fa5d527/docs/latency-verification-20261101.md#L9-L13) | 28.013 | Short job |
| [Brief test with a cold cache](https://github.com/MettaMazza/Echo/blob/ef5d179cdb1b6a1b1c976f5c05114ce05fa5d527/docs/latency-verification-20261101.md#L9-L13) | 105.304 | Medium job |
| [Research workflow](https://github.com/MettaMazza/Echo/blob/ef5d179cdb1b6a1b1c976f5c05114ce05fa5d527/docs/releases/1.9/retained-verification.json#L15-L17) | 345.950 | Research job |
| [Three-agent workflow under concurrent load](https://github.com/MettaMazza/Echo/blob/ef5d179cdb1b6a1b1c976f5c05114ce05fa5d527/docs/phase2/DELEGATION-BROWSER-20261018.json#L96-L97) | 2,795.441 | Long audit sensitivity test only |
| [Intervening request on one execution slot](https://github.com/MettaMazza/Echo/blob/ef5d179cdb1b6a1b1c976f5c05114ce05fa5d527/docs/phase2/FOUNDATION-VERIFICATION.json#L257-L265) | 75.780590 | Mean duration of a planned busy period |

These are individual measurements from different contexts. A single-slot host read in the last record lasted 105.069 seconds, including 28.066 seconds of its own inference and 75.781 seconds for an intervening request. Treating wall time as uninterrupted compute demand is a **modeling assumption** that can overstate work. The mix, variability and scheduling rules below are experimental choices. The [Lean revision timestamps](../Echo-Progress-Addendum.md) describe milestones. We excluded those gaps because they do not identify occupied or free time.

The source check compares Git blob IDs and parses the decimal values at the cited lines. With an existing Echo clone containing the pinned revision, run `python3 check_sources.py /path/to/Echo`. The simulation itself needs only the bundled JSON and Python.

## Generating paired workloads

Each setting uses seeds 0–127. Each seed generates 64 public jobs, the first at time zero and the others after independent exponential gaps. The standard workload chooses uniformly among the first four durations above. The service times themselves stay fixed within each class. Forecasts multiply the true duration by an independent uniform factor from 0.75 to 1.25.

A single host initially opens for public work. Planned openings have length 60, 150, 300 or 600 seconds with equal probability. Each is followed by a planned busy period uniformly distributed from 0.5 to 1.5 times the historical interruption. Independently, a quarter of openings are cut to a uniform fraction between 0.5 and 0.9 of their planned duration. In that case owner time begins early and the next opening starts on its original schedule.

For planned length $L$, planned gap $G$ and service $P$, the mean available fraction is $c=0.925 E[L]/(E[L]+E[G])$. The mean time between arrivals is $E[P]/(\rho c)$. Thus $\rho$ is offered work divided by raw available time **before** restart losses, packing constraints or forecast errors. It is not measured host utilization.

| Pair of settings | Nominal load | What changes |
|---|---:|---|
| [Resume](results/resume.csv) / [restart](results/restart.csv) | 85% | Main comparison |
| [Sparse resume](results/sparse-resume.csv) / [restart](results/sparse-restart.csv) | 25% | Lower arrival rate, below the research capacity bound |
| [Light resume](results/light-resume.csv) / [restart](results/light-restart.csv) | 50% | Lower arrival rate |
| [Heavy resume](results/heavy-resume.csv) / [restart](results/heavy-restart.csv) | 115% | Finite overload |
| [Exact resume](results/exact-resume.csv) / [restart](results/exact-restart.csv) | 85% | Reveal exact sizes and actual ends for visible openings, keeping main arrivals and cutoffs identical |
| [Long resume](results/long-resume.csv) / [restart](results/long-restart.csv) | 85% | Each ordinary class has probability 4/17, delegation 1/17. Each ordinary opening has probability 3/13, a 3,600-second opening 1/13. Recompute the arrival rate. |

The long pair changes both work and supply. It tests a combined scenario. All policies receive the same inputs within a setting. Across settings, seeds deliberately reuse random streams. Each run uses independent pseudorandom streams seeded at $100s+i$ for job type, arrival, forecast error, planned span, cutoff and busy period, in that order for $i=0$ through $5$. The simulator rounds durations to integer microseconds.

## How a decision works

At each opening, completion or arrival to an idle host, a rule sees only released jobs and up to four forecast openings, starting with the unused portion of the current one. Job fields are ID, age since submission and estimated remaining work. A busy public job continues until completion or cutoff. Other public arrivals wait. At a cutoff every policy either saves all progress for free (**resume**) or loses the interrupted attempt (**restart**).

After a resumed attempt, subtract elapsed service from the forecast. If the estimate has run out and the job is unfinished, give it a one-second residual estimate. After a failed restart attempt, raise the job estimate to at least the time spent plus one microsecond. Every rule uses these same updates.

| Code | Rule |
|---|---|
| FIFO | Oldest first. Under restart, wait if the head cannot fit. |
| SJF | Smallest estimated remaining work, then oldest, then smallest ID. Under restart, wait when even the shortest cannot fit. |
| GS | Job-proposing Gale–Shapley with only feasible pairs. Jobs prefer earlier openings. Openings prefer least unused time, then older jobs, then smaller IDs. |
| Delay | Maximize the weighted start delay avoided across up to four forecast openings, as defined below. |
| FIFO-fit | Oldest eligible job, allowing a blocked head to be skipped under restart. With resume this is identical to FIFO. |
| Greedy | Maximize the same score in the current opening alone. This removes joint assignment while keeping the age and size priorities. |
| No-age | Use the joint assignment with every age set to zero in the score. |

For matching, a feasible pair requires the job's estimate to fit inside the opening. Each plan allows one job per opening and at most one opening per job. Only the current choice is executed. A fresh plan can reuse any leftover time immediately. If nothing fits, the matching rules and Greedy wait in restart mode or start the shortest remaining job in resume mode. Future assignments never reserve capacity.

**What stability means.** In GS, no job and feasible opening both prefer each other over their current partners in that snapshot. Because every job ranks its feasible windows chronologically, the current choice is exactly the longest estimated job that fits, with the stated tie breaks. Other preferences would define a different baseline. Stability does not persist across replanning, and it does not imply a minimum total wait.

## Delay-aware matching

For job $i$ let $a_i$ be age and $p_i$ estimated service remaining. Let $s_j$ be a window's start offset from now, $H$ the last forecast end offset and $A$ 30 minutes. All variables are in microseconds. Assign each feasible edge this integer score.

$$
g_{ij}=\left\lfloor\frac{(H-s_j)(A+a_i)}{\lfloor\sqrt{p_i}\rfloor}\right\rfloor.
$$

Here $H-s_j$ measures how much earlier the job can start compared with waiting until the end of the planning horizon. The age term doubles the weight at 30 minutes. The square root rewards short jobs less aggressively than inverse duration. These are explicit design choices. The rule carries forward pending work and opening constraints before dispatch, adapting the delay-aware reasoning used in control. It makes no safety or starvation guarantee.

The solver scans the waiting jobs once. For each subset of occupied openings it stores the highest total score and its sorted list of (window, job) pairs. For each new job, either omit it or add it to one unoccupied feasible window. Every matching of the first $i$ jobs has one of those forms, so induction proves exact maximization of the stated snapshot score. Ties use the lexicographically first list. With $n$ jobs and $k$ openings there are at most $n k 2^k$ transition attempts, with small extra costs for the pair lists. Here $k$ is at most four. The objective is a heuristic for the evolving queue.

## Why a queue can grow below 100% load

The four standard sizes sum to 491.422 seconds. A 345.95-second job that must restart can only finish inside a 600-second opening, and two such jobs cannot fit. At the main load, the arrival rate of research jobs per planned opening for a continuing stream is approximately

$$
0.85\,(0.925)\,(277.5)/491.422 = 0.444.
$$

Even if the host devoted every suitable opening to research, the mean upper bound per opening is

$$
\frac14\left(0.75+0.25\frac{0.9-345.95/600}{0.4}\right)\approx0.238.
$$

The calculation ignores sub-microsecond rounding. This necessary capacity condition already fails above about 45.6% nominal load. Passing the bound alone cannot establish stability. The 25% control probes a less congested setting. In the long mix, similarly, only a 3,600-second opening can finish the delegation job without checkpoints. Interpreting a finite average as a steady-state wait would be misleading.

## Reading and checking the output

Each policy processes all 64 jobs, including those left when arrivals stop. The simulator raises an error if 1,024 openings are exhausted. All 10,752 runs drained, comprising 688,128 job completions counting the seven policies and both interruption modes. These counts share workloads and do not represent independent historical observations.

- Each scenario CSV has one row per seed and rule. `mean_s` and `p95_s` measure arrival through completion, including pauses and failed attempts. The nearest-rank P95 is the 61st sorted time of 64. `wait_s` and `max_wait_s` measure time until the first start. `research_s` is the mean turnaround of jobs in the 345.95-second class. `over_15m_pct` counts turnaround times strictly above 900 seconds as a percentage.
- `restart_loss_s` totals discarded work. `idle_pct` is the unused share of actual openings up to the last completion, including times without demand. `drain_s` runs from the last arrival to the last completion. `completed` and `interruptions` count jobs and unfinished attempts, respectively.
- [Summary](results/summary.csv) averages seed-level metrics, including P95 and maximum wait. [Paired comparisons](results/paired.csv) use delay-aware minus baseline for each seed. A win is a lower value. Intervals are the mean difference plus or minus 1.96 sample standard errors across paired seeds. `pct` divides the mean difference by the baseline mean, leaving it blank for a zero denominator. Missing research classes are excluded only from that metric. Intervals are descriptive, unadjusted for multiple comparisons and conditional on the simulation assumptions.
- [Matching tests](test_matching.py) enumerate assignments independently on 240 small markets and check for blocking pairs. [Simulation tests](test_simulator.py) cover order reversals, early cutoffs, hidden information, age, subsecond residuals, paired forecasts and accounting. Every run audits release times, non-overlap, owner cutoffs, unique completions and executed work.

The [reproduction commands](README.md#run-it-locally) were checked on CPython 3.12.16. Single-worker and parallel runs yielded identical CSV and SVG bytes. For one trace, from this directory run

```python
from simulator import SCENARIOS, generate, simulate, audit

scenario = SCENARIOS[1]  # restart at 85%
trace = generate(scenario, seed=0)
for rule in ("FIFO", "SJF", "GS", "Delay"):
    log = simulate(trace, rule, scenario.resume)
    print(rule, log[:2], audit(trace, log, scenario.resume)["mean_s"])
```

For a deployment study, separate submission, admission, actual compute, suspension, resumption and completion timestamps. Include cancellations, unfinished work, checkpoint cost and any delay to the owner's jobs. A set of completed workflows alone cannot supply those measurements.
