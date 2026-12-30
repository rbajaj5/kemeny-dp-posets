"""Optional NumPy/Numba accelerator for the integer first-passage proof.

compute uses int64 arrays in units of SCALE. Convert to Python integers
before forming products. precise_compute returns Python integers directly.
"""

from concurrent.futures import ThreadPoolExecutor

import numpy as np
from numba import njit


SCALE = 4 * 10**18
_RADIX = 10**8
PRECISE_SCALE = SCALE * _RADIX
PRECISE_LIMIT = 2**31 - 1
_CASES = tuple((kh, sign) for kh in (False, True) for sign in (1, -1))


@njit(nogil=True)
def _first_hits(kh, sign, radius, limit):
    """Lower hit masses, cumulative discarded masses and midpoint peak."""
    hits = np.zeros(limit + 1, np.int64)
    discarded = np.zeros(limit + 1, np.int64)
    if radius == 1 and sign == 1:
        hits[1] = SCALE
        return hits, discarded, 0
    zero = np.zeros(limit + 1, np.int64)
    one = np.zeros(limit + 1, np.int64)
    one[1] = SCALE
    max_live = SCALE if limit // 2 == 1 else 0
    lo = hi = 1
    for t in range(2, limit + 1):
        lost = 0
        for k in range(hi, lo - 1, -1):
            a, b = zero[k], one[k]
            j = k + 1 if kh else t - 1
            # The two real destinations sum to total. The first is
            # total // 2 + delta/(2*j), so their floors lose either 0 or 1.
            # This avoids overflowing int64 in j * total. The largest
            # intermediate magnitude in this loop is at most SCALE + 3*j.
            total = a + b
            delta = (total & 1) * j + b - a
            q = delta // (2 * j)
            defect = int(q * (2 * j) != delta)
            zero[k] = total // 2 + q
            one[k + 1] = total - zero[k] - defect
            lost += defect
        one[lo] = 0
        hi += 1
        discarded[t] = discarded[t - 1] + lost
        if t >= radius and (t - radius) % 2 == 0:
            k = (t + sign * radius) // 2
            boundary = one if sign == 1 else zero
            hits[t] = boundary[k]
            boundary[k] = 0
        if t == limit // 2:
            max_live = max(zero.max(), one.max())
        while lo < hi and not (zero[lo] or one[lo]):
            lo += 1
        while hi > lo and not (zero[hi] or one[hi]):
            hi -= 1
    if zero.sum() + one.sum() + hits.sum() + discarded[-1] != SCALE:
        raise ArithmeticError("probability mass mismatch")
    return hits, discarded, max_live


def _checked_hits(kh: bool, sign: int, radius: int, limit: int):
    if type(radius) is not int or radius < 1:
        raise ValueError("radius must be a positive integer")
    if type(limit) is not int or not 1 <= limit < 2**31:
        raise ValueError("limit must be a positive integer below 2**31")
    if type(kh) is not bool or type(sign) is not int or sign not in (1, -1):
        raise ValueError("require a Boolean rule and sign +/-1")
    # All boundaries beyond the horizon give the same unabsorbed recursion.
    hits, discarded, peak = _first_hits(kh, sign, min(radius, limit + 1), limit)
    return hits, discarded, int(peak)


def first_hits(kh: bool, sign: int, radius: int, limit: int):
    """Return the same two sequences as run_first_passage at this scale."""
    return _checked_hits(kh, sign, radius, limit)[:2]


def compute(radius: int, limit: int):
    """Return (hits, discarded, max_live) for each (kh, sign) pair.

    max_live is the largest single surviving state mass after absorption
    at turn limit // 2, excluding discarded mass. At turn zero it is zero.
    """
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {key: pool.submit(_checked_hits, *key, radius, limit) for key in _CASES}
        return {key: job.result() for key, job in jobs.items()}


@njit(nogil=True)
def _precise_hits(kh, sign, radius, limit):
    """Keep each mass as high * _RADIX + low, rounding only the low digit."""
    hits = np.zeros(limit + 1, np.int64)
    low_hits = np.zeros_like(hits)
    discarded = np.zeros_like(hits)
    if radius == 1 and sign == 1:
        hits[1] = SCALE
        return hits, low_hits, discarded, (0, 0)
    zero, one = np.zeros_like(hits), np.zeros_like(hits)
    low_zero, low_one = np.zeros_like(hits), np.zeros_like(hits)
    one[1] = SCALE
    peak = (SCALE if limit // 2 == 1 else 0, 0)
    lo = hi = 1
    for t in range(2, limit + 1):
        lost = 0
        for k in range(hi, lo - 1, -1):
            a, b = zero[k], one[k]
            x, y = low_zero[k], low_one[k]
            j = k + 1 if kh else t - 1
            # First divide the high digits as above, retaining the remainder.
            total = a + b
            q, rem = divmod((total & 1) * j + b - a, 2 * j)
            # rem < 2*j. The numerator is below 4*j*_RADIX < 2**63.
            numerator = rem * _RADIX + (j - 1) * x + (j + 1) * y
            digit, residual = divmod(numerator, 2 * j)
            carry, low_zero[k] = divmod(digit, _RADIX)
            zero[k] = total // 2 + q + carry
            defect = int(residual != 0)
            carry, low_one[k + 1] = divmod(x + y - low_zero[k] - defect, _RADIX)
            one[k + 1] = total - zero[k] + carry
            lost += defect
        one[lo] = low_one[lo] = 0
        hi += 1
        # At most one lost unit per state, at most limit*(limit+1)/2 in all.
        discarded[t] = discarded[t - 1] + lost
        if t >= radius and (t - radius) % 2 == 0:
            k = (t + sign * radius) // 2
            high, low = (one, low_one) if sign == 1 else (zero, low_zero)
            hits[t], low_hits[t] = high[k], low[k]
            high[k] = low[k] = 0
        if t == limit // 2:
            for k in range(lo, hi + 1):
                if (zero[k], low_zero[k]) > peak:
                    peak = (zero[k], low_zero[k])
                if (one[k], low_one[k]) > peak:
                    peak = (one[k], low_one[k])
        while lo < hi and not (zero[lo] or one[lo] or low_zero[lo] or low_one[lo]):
            lo += 1
        while hi > lo and not (zero[hi] or one[hi] or low_zero[hi] or low_one[hi]):
            hi -= 1
    # Three low-digit arrays sum to less than 3 * (limit + 1) * _RADIX.
    total_low = low_zero.sum() + low_one.sum() + low_hits.sum() + discarded[-1]
    carry, residue = divmod(total_low, _RADIX)
    if residue or zero.sum() + one.sum() + hits.sum() + carry != SCALE:
        raise ArithmeticError("probability mass mismatch")
    return hits, low_hits, discarded, peak


def precise_compute(radius: int, limit: int):
    """Return the same triples as compute, in Python ints at PRECISE_SCALE."""
    if type(radius) is not int or radius < 1:
        raise ValueError("radius must be a positive integer")
    if type(limit) is not int or not 1 <= limit <= PRECISE_LIMIT:
        raise ValueError(f"require an integer limit in [1, {PRECISE_LIMIT}]")
    radius = min(radius, limit + 1)
    results = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {key: pool.submit(_precise_hits, *key, radius, limit) for key in _CASES}
        for key, job in jobs.items():
            high, low, discarded, peak = job.result()
            hits = [a * _RADIX + b for a, b in zip(high.tolist(), low.tolist())]
            results[key] = hits, discarded.tolist(), int(peak[0]) * _RADIX + int(peak[1])
    return results
