"""Regression tests for online dispatch, interruption, fairness and accounting."""
from dataclasses import replace
import unittest

from policies import AGING, POLICIES, SECOND as S, Request, Slot, choose, gain, optimal
from simulator import Job, SCENARIOS, Segment, Trace, Window, audit, generate, simulate


def fixture(durations, windows):
    return Trace(tuple(Job(i, 0, "test", n*S, n*S) for i, n in enumerate(durations)),
                 tuple(Window(a*S,b*S,c*S) for a,b,c in windows))


class SimulationTests(unittest.TestCase):
    def test_opportunity_cost_and_checkpoint_reversal(self):
        tr = fixture([3, 6], [(0,6,6), (10,13,13), (20,26,26)])
        # A six-second job has no second-window alternative. Short-first
        # leaves 3 seconds to make progress only if the job can resume.
        for resume, best_short, first in [(True, 8, 3), (False, 14.5, 3)]:
            short = simulate(tr, "SJF", resume)
            long = simulate(tr, "Delay", resume)
            self.assertEqual(short[0].end, first*S)
            self.assertEqual(long[0].end, 6*S)
            self.assertEqual(audit(tr, short, resume)["mean_s"], best_short)
            self.assertEqual(audit(tr, long, resume)["mean_s"], 9.5)
        self.assertEqual(simulate(tr, "Greedy", False)[0].key, 0)

    def test_restart_loss_and_owner_cutoff(self):
        tr = fixture([6], [(0,8,3),(10,20,20)])
        for p in POLICIES:
            for resume in (False, True):
                log = simulate(tr, p, resume)
                self.assertEqual(log[0].end, 3*S)
                m = audit(tr, log, resume)
                self.assertEqual(m["mean_s"], 13 if resume else 16)
                self.assertEqual(m["restart_loss_s"], 0 if resume else 3)
                self.assertEqual(m["interruptions"], 1)

    def test_exact_subsecond_residual(self):
        tr = fixture([6], [(0,6,6), (10,11,11), (14,20,20)])
        tr = replace(tr, windows=(Window(0, 5_800_000, 5_800_000),
                                  Window(10*S, 10_300_000, 10_300_000),
                                  tr.windows[2]))
        # A second short job arrives before the next opening. Correct remaining
        # work, 0.2 s, puts job zero ahead of this newly released 0.25 s job.
        tr = replace(tr, jobs=tr.jobs + (Job(1, 8*S, "test", 250000, 250000),))
        self.assertEqual(simulate(tr, "SJF", True)[1].key, 0)

    def test_idle_until_arrival_and_strict_fifo(self):
        tr = fixture([7, 2], [(0,5,5),(10,22,22)])
        tr = replace(tr, jobs=(tr.jobs[0], replace(tr.jobs[1], arrival=S)))
        self.assertEqual(simulate(tr, "FIFO", False)[0].start, 10*S)
        for p in POLICIES[1:]:
            self.assertEqual(simulate(tr, p, False)[0], Segment(0, 1, S, 3*S, True))

    def test_no_hidden_service_or_future_arrival(self):
        tr = fixture([5, 4, 2], [(0,6,6),(10,18,18),(20,40,40)])
        tr = replace(tr, jobs=(*tr.jobs[:2], replace(tr.jobs[2], arrival=S)))
        alt = Trace((replace(tr.jobs[0], work=S), replace(tr.jobs[1], work=7*S),
                     replace(tr.jobs[2], arrival=12*S)), (Window(0,6*S,2*S), *tr.windows[1:]))
        for p in POLICIES:
            for resume in (False, True):
                self.assertEqual(simulate(tr, p, resume)[0].key,
                                 simulate(alt, p, resume)[0].key)

    def test_reject_bad_schedules_and_censoring(self):
        tr = fixture([5], [(0,6,3)])
        with self.assertRaises(RuntimeError):
            simulate(tr, "Delay", True)
        for log in ([], [Segment(0,0,0,5*S,True)], [Segment(0,0,0,S,True)],
                    [Segment(0,0,0,S,False)]):
            with self.assertRaises(ValueError):
                audit(tr, log, True)

    def test_age_and_global_fit(self):
        jobs = [Request(0,0,4*S), Request(1,AGING,9*S)]
        now = Slot(0, 10*S)
        self.assertEqual(gain(jobs[0], now, 10*S), (10*S)*AGING//2000)
        self.assertEqual(optimal(jobs, [now]), {0:1})
        self.assertEqual(optimal(jobs, [now], aging=False), {0:0})
        self.assertEqual(choose("GS", jobs, [now], True), 1)
        self.assertEqual(choose("SJF", jobs, [now], True), 0)

    def test_perfect_forecasts_change_only_information(self):
        noisy = generate(SCENARIOS[0], 8)
        exact = generate(replace(SCENARIOS[0], noisy=False), 8)
        self.assertEqual(tuple(replace(j, forecast=j.work) for j in noisy.jobs), exact.jobs)
        self.assertEqual(tuple(replace(w, planned=w.cutoff) for w in noisy.windows),
                         exact.windows)

    def test_paired_traces_and_drain(self):
        for a,b in zip(SCENARIOS[::2], SCENARIOS[1::2]):
            tr = generate(a, 27)
            self.assertEqual(tr, generate(b, 27))
            for sc in (a,b):
                ends = set()
                for p in POLICIES:
                    log = simulate(tr, p, sc.resume)
                    m = audit(tr, log, sc.resume)
                    self.assertEqual(m["completed"], len(tr.jobs))
                    if sc.resume:
                        self.assertEqual(m["restart_loss_s"], 0)
                        ends.add(log[-1].end)
                if sc.resume:
                    self.assertEqual(len(ends), 1)


if __name__ == "__main__":
    unittest.main()
