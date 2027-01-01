"""Finite, paired, single-host experiments with hard owner cutoffs."""
from dataclasses import dataclass
from math import ceil
from random import Random
from statistics import mean

from check_sources import ANCHORS
from policies import HORIZON, SECOND, Request, Slot, choose

TIMES = ANCHORS["durations_us"]
GAP = ANCHORS["intervening_request_us"]
SIZES = ("calculation", "followup", "cold", "research")
N_JOBS = 64


@dataclass(frozen=True)
class Scenario:
    name: str
    resume: bool
    load: float = .85
    noisy: bool = True
    tail: bool = False


SCENARIOS = (
    Scenario("resume", True), Scenario("restart", False),
    Scenario("sparse-resume", True, .25), Scenario("sparse-restart", False, .25),
    Scenario("light-resume", True, .50), Scenario("light-restart", False, .50),
    Scenario("heavy-resume", True, 1.15), Scenario("heavy-restart", False, 1.15),
    Scenario("exact-resume", True, noisy=False), Scenario("exact-restart", False, noisy=False),
    Scenario("long-resume", True, tail=True), Scenario("long-restart", False, tail=True),
)


@dataclass(frozen=True)
class Job:
    key: int
    arrival: int
    kind: str
    work: int
    forecast: int


@dataclass(frozen=True)
class Window:
    start: int
    planned: int            # absolute planned end
    cutoff: int             # absolute realized end, never disclosed before interruption


@dataclass(frozen=True)
class Trace:
    jobs: tuple[Job, ...]
    windows: tuple[Window, ...]


def generate(scenario, seed):
    """All exogenous draws precede scheduling. No policy consumes random numbers."""
    mix = SIZES if not scenario.tail else SIZES * 4 + ("delegation",)
    lengths = (60, 150, 300, 600)
    if scenario.tail:
        lengths = lengths * 3 + (3600,)
    avg = mean(lengths) * SECOND
    # 1/4 of openings are shortened to 50-90% of their planned length.
    capacity = avg * .925 / (avg + GAP)
    interarrival = mean(TIMES[k] for k in mix) / (scenario.load * capacity)
    types, arrival, errors, sizes, cuts, gaps = [Random(100*seed+i) for i in range(6)]
    jobs = []
    t = 0
    for key in range(N_JOBS):
        if key:
            t += max(1, round(arrival.expovariate(1 / interarrival)))
        kind = types.choice(mix)
        work = TIMES[kind]
        estimate = round(work * errors.uniform(.75, 1.25)) if scenario.noisy else work
        jobs.append(Job(key, t, kind, work, estimate))
    windows = []
    t = 0
    # Pre-generate a long tail for draining. Exhaustion is an error, never censoring.
    for _ in range(1024):
        span = sizes.choice(lengths) * SECOND
        actual = span
        if cuts.random() < .25:
            actual = round(span * cuts.uniform(.5, .9))
        planned = span if scenario.noisy else actual
        windows.append(Window(t, t + planned, t + actual))
        t += span + round(GAP * gaps.uniform(.5, 1.5))
    return Trace(tuple(jobs), tuple(windows))


@dataclass(frozen=True)
class Segment:
    window: int
    key: int
    start: int
    end: int
    completed: bool


def simulate(trace, policy, resume):
    """Dispatch on release, completion or reopening. Public arrivals never preempt."""
    jobs, windows = trace.jobs, trace.windows
    pending, log = {}, []
    left = {j.key: j.work for j in jobs}
    estimate = {j.key: j.forecast for j in jobs}
    nxt = 0
    for w, window in enumerate(windows):
        t = window.start
        while t < window.cutoff:
            while nxt < len(jobs) and jobs[nxt].arrival <= t:
                job = jobs[nxt]
                pending[job.key] = job
                nxt += 1
            slots = [Slot(0, window.planned - t)]
            slots.extend(Slot(f.start-t, f.planned-f.start)
                         for f in windows[w+1:w+HORIZON])
            views = [Request(j.key, t-j.arrival, estimate[j.key]) for j in pending.values()]
            key = choose(policy, views, slots, resume)
            if key is None:
                if nxt == len(jobs):
                    break
                t = jobs[nxt].arrival
                continue
            spent = min(left[key], window.cutoff - t)
            done = spent == left[key]
            log.append(Segment(w, key, t, t+spent, done))
            t += spent
            if done:
                del pending[key]
                if not pending and nxt == len(jobs):
                    return log
            elif resume:
                left[key] -= spent
                estimate[key] -= spent
                if estimate[key] <= 0:   # estimate exhausted before completion
                    estimate[key] = SECOND
            else:
                # Even without a checkpoint, a failed attempt reveals a lower bound.
                estimate[key] = max(estimate[key], spent + 1)
    raise RuntimeError(f"{policy} did not drain, {len(pending)+len(jobs)-nxt} jobs left")


def audit(trace, log, resume):
    """Validate a schedule using only its execution intervals and the input."""
    jobs = {j.key: j for j in trace.jobs}
    progress = {k: 0 for k in jobs}
    first, finish = {}, {}
    wasted = 0
    end = 0
    for s in log:
        w = trace.windows[s.window]
        j = jobs[s.key]
        if not (max(end, w.start, j.arrival) <= s.start < s.end <= w.cutoff):
            raise ValueError("overlap, early arrival or owner violation")
        if s.key in finish:
            raise ValueError("duplicate completion")
        first.setdefault(s.key, s.start)
        end = s.end
        progress[s.key] += s.end - s.start
        if s.completed:
            if progress[s.key] != j.work:
                raise ValueError("incorrect work credited")
            finish[s.key] = end
        else:
            if end != w.cutoff or progress[s.key] >= j.work:
                raise ValueError("invalid interruption")
            if not resume:
                wasted += progress[s.key]
                progress[s.key] = 0
    if finish.keys() != jobs.keys():
        raise ValueError("missing completions")
    used = sum(s.end-s.start for s in log)
    if used != sum(j.work for j in jobs.values()) + wasted:
        raise ValueError("work conservation")
    offered = sum(min(end,w.cutoff)-w.start for w in trace.windows if w.start < end)
    values = [(finish[k]-j.arrival)/SECOND for k, j in jobs.items()]
    waits = [(first[k]-j.arrival)/SECOND for k, j in jobs.items()]
    research = [v for v,j in zip(values, jobs.values()) if j.kind == "research"]
    return {
        "mean_s": mean(values), "p95_s": sorted(values)[ceil(.95*len(values))-1],
        "wait_s": mean(waits), "max_wait_s": max(waits),
        "research_s": mean(research) if research else None,
        "over_15m_pct": 100*sum(v > 900 for v in values)/len(values),
        "restart_loss_s": wasted/SECOND, "idle_pct": 100*(offered-used)/offered,
        "drain_s": (end-trace.jobs[-1].arrival)/SECOND,
        "completed": len(values), "interruptions": len(log)-len(values),
    }
