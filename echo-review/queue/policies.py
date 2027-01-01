"""Online dispatch rules. Only forecasts and information available now enter here."""
from collections import deque
from dataclasses import dataclass
from math import isqrt

SECOND = 1_000_000
AGING = 1800 * SECOND
HORIZON = 4
POLICIES = ("FIFO", "SJF", "GS", "Delay", "FIFO-fit", "Greedy", "No-age")


@dataclass(frozen=True)
class Request:
    key: int
    age: int
    need: int


@dataclass(frozen=True)
class Slot:
    start: int                    # offset from now, zero for the current opening
    span: int                     # forecast time available


def stable(jobs, slots):
    """Job-proposing deferred acceptance with incomplete strict lists."""
    free = deque(jobs)
    cursor = {j.key: 0 for j in jobs}
    held = {}

    def for_window(j):
        return j.need, j.age, -j.key

    while free:
        job = free.popleft()
        for k in range(cursor[job.key], len(slots)):
            cursor[job.key] = k + 1
            if job.need > slots[k].span:
                continue
            if k not in held or for_window(job) > for_window(held[k]):
                if k in held:
                    free.append(held[k])
                held[k] = job
                break
    return {k: j.key for k, j in held.items()}


def gain(job, slot, horizon, *, aging=True):
    """Weighted start delay avoided versus deferral to the forecast horizon.

    Time is in microseconds. Integer square root and division fix all rounding.
    Age doubles priority after 30 minutes at the same estimated job size.
    """
    weight = AGING + (job.age if aging else 0)
    return (horizon - slot.start) * weight // max(1, isqrt(job.need))


def optimal(jobs, slots, *, aging=True):
    """Exact optional bipartite assignment by DP on the occupied window mask.

    Each job is scanned once. A state retains the best total utility and the
    lexicographically smallest sorted (slot, key) pairs at that value. Separate
    old and new layers prevent multiple assignments of the current job.
    """
    end = slots[-1].start + slots[-1].span
    dp = {0: (0, ())}
    for j in jobs:
        nxt = dp.copy()
        choices = [(k, 1 << k, gain(j, s, end, aging=aging))
                   for k, s in enumerate(slots) if j.need <= s.span]
        for mask, (score, pairs) in dp.items():
            for k, bit, value in choices:
                if mask & bit:
                    continue
                target = mask | bit
                best, tie = nxt.get(target, (-1, ()))
                if score + value < best:
                    continue
                plan = tuple(sorted((*pairs, (k, j.key))))
                if score + value > best or plan < tie:
                    nxt[target] = score + value, plan
        dp = nxt
    return dict(min(dp.values(), key=lambda p: (-p[0], p[1]))[1])


def choose(policy, jobs, slots, resume):
    """Return one key or None. Only the first assignment is executed."""
    if policy not in POLICIES:
        raise ValueError(policy)
    if not jobs:
        return None

    def oldest(j):
        return (-j.age, j.key)

    def shortest(j):
        return (j.need, *oldest(j))

    if policy == "FIFO":
        first = min(jobs, key=oldest)
        return first.key if resume or first.need <= slots[0].span else None
    fitting = [j for j in jobs if j.need <= slots[0].span]
    if policy == "FIFO-fit":
        eligible = jobs if resume else fitting
        return min(eligible, key=oldest).key if eligible else None
    if policy == "SJF" or not fitting:
        return min(jobs, key=shortest).key if resume or fitting else None
    if policy == "GS":
        return stable(jobs, slots)[0]
    if policy == "Greedy":
        end = slots[-1].start + slots[-1].span
        return min(fitting, key=lambda j: (-gain(j, slots[0], end), j.key)).key
    return optimal(jobs, slots, aging=policy != "No-age")[0]
