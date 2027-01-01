"""Check a single scheduling decision independently of the queue simulator."""
from itertools import product
import random
import unittest

from policies import Request, Slot, gain, optimal, stable


def brute_force_score(jobs, slots):
    """Enumerate every feasible partial assignment, allowing idle windows."""
    horizon = slots[-1].start + slots[-1].span
    options = []
    for slot in slots:
        choices = [(None, 0)]
        for job in jobs:
            if job.need <= slot.span:
                choices.append((job.key, gain(job, slot, horizon)))
        options.append(choices)
    best = 0
    for assignment in product(*options):
        keys = [key for key, _ in assignment if key is not None]
        if len(keys) == len(set(keys)):
            best = max(best, sum(weight for _, weight in assignment))
    return best


class MatchingTests(unittest.TestCase):
    def check_feasible(self, result, jobs, slots):
        self.assertIsInstance(result, dict)
        self.assertEqual(len(result), len(set(result.values())))
        for i, key in result.items():
            self.assertIn(i, range(len(slots)))
            self.assertIn(key, jobs)
            self.assertLessEqual(jobs[key].need, slots[i].span)

    def check_stable(self, result, jobs, slots):
        """An earlier feasible window and a willing host would block."""
        assigned = {key: i for i, key in result.items()}
        for i, slot in enumerate(slots):
            for job in jobs.values():
                if job.need > slot.span or assigned.get(job.key, len(slots)) <= i:
                    continue
                self.assertIn(i, result, f"Empty slot {i} could take job {job.key}")
                host_choice = jobs[result[i]]
                # Maximizing runtime among feasible jobs minimizes slack.
                self.assertGreater(
                    (host_choice.need, host_choice.age, -host_choice.key),
                    (job.need, job.age, -job.key),
                    f"Job {job.key} and slot {i} form a blocking pair",
                )

    def test_stable_ties(self):
        jobs = [Request(4, 100, 3), Request(8, 10, 6),
                Request(6, 20, 6), Request(2, 20, 6)]
        slots = [Slot(i * 10, 6) for i in range(4)]
        for order in (jobs, jobs[::-1]):
            self.assertEqual(stable(order, slots), {0: 2, 1: 6, 2: 8, 3: 4})

    def test_no_match(self):
        for matcher in (stable, optimal):
            for jobs in ([], [Request(0, 100, 7)]):
                with self.subTest(matcher=matcher.__name__, jobs=jobs):
                    self.assertEqual(matcher(jobs, [Slot(0, 6)]), {})

    def test_small_markets(self):
        rng = random.Random(20270101)
        for case in range(240):
            # Nonconsecutive IDs distinguish job keys from positions in a list.
            keys = rng.sample([0, 2, 5, 11, 17, 23], 1 + case % 5)
            jobs = [Request(k, rng.randrange(4) * 60_000_000,
                            rng.randint(1, 7) * 1_000_000) for k in keys]
            slots = [Slot(i * 10_000_000, rng.randint(1, 6) * 1_000_000)
                     for i in range(1 + case % 4)]
            by_key = {job.key: job for job in jobs}
            with self.subTest(case=case, jobs=jobs, slots=slots):
                for matcher in (stable, optimal):
                    result = matcher(jobs[:], slots[:])
                    self.check_feasible(result, by_key, slots)
                    self.assertEqual(result, matcher(jobs[:], slots[:]))
                    if matcher is stable:
                        self.check_stable(result, by_key, slots)
                    else:
                        horizon = slots[-1].start + slots[-1].span
                        score = sum(gain(by_key[key], slots[i], horizon)
                                    for i, key in result.items())
                        self.assertEqual(score, brute_force_score(jobs, slots))


if __name__ == "__main__":
    unittest.main()
