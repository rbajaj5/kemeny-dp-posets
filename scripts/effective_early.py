"""Outward integer bounds for notes/EFFECTIVE_EARLY.md. No external packages."""

from functools import lru_cache
from itertools import pairwise
from math import isqrt

SCALE = 10**24
J = 24
K = 17


class I:
    """Closed interval, endpoints in integer multiples of 1/SCALE."""

    def __init__(self, lo, hi=None):
        self.lo = lo
        self.hi = lo if hi is None else hi
        assert type(lo) is int and type(self.hi) is int and lo <= self.hi

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __add__(self, other):
        b = interval(other)
        return I(self.lo + b.lo, self.hi + b.hi)

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, other):
        if type(other) is int:
            return I(self.lo * other, self.hi * other) if other >= 0 else -self * (-other)
        v = (self.lo * other.lo, self.lo * other.hi, self.hi * other.lo, self.hi * other.hi)
        return I(min(v) // SCALE, -(-max(v) // SCALE))

    __rmul__ = __mul__

    def __truediv__(self, other):
        b = interval(other)
        assert b.lo > 0
        if type(other) is int:
            return I(self.lo // other, -(-self.hi // other))
        return self * I(SCALE**2 // b.hi, -(-(SCALE**2) // b.lo))

    def __rtruediv__(self, other):
        return interval(other) / self

    def __pow__(self, k):
        assert k >= 0
        if not k:
            return ONE
        if k == 1:
            return self
        half = self ** (k // 2)
        return half * half * self if k % 2 else half * half


def interval(n):
    return n if isinstance(n, I) else I(n * SCALE)


ONE = I(SCALE)
ZERO = I(0)
UNIT = I(0, SCALE)


def symmetric(x):
    return I(-x.hi, x.hi)


def sqrt(x):
    return I(isqrt(x.lo * SCALE), isqrt(x.hi * SCALE) + 1)


def small_log(x):
    # 1 <= x <= 2. Use 2 atanh((x-1)/(x+1)).
    z = (x - 1) / (x + 1)
    assert z.lo >= 0 and z.hi * 100 < 34 * SCALE
    square = z * z
    total = ZERO
    for i in range(43, 0, -2):
        total = ONE / i + total * square
    return 2 * z * total + I(0, 1000)


LOG2 = small_log(2 * ONE)


@lru_cache(maxsize=20000)
def point_log(x):
    assert x > 0
    power = 0
    denominator = SCALE
    while x < denominator:
        power -= 1
        x *= 2
    while x >= 2 * denominator:
        power += 1
        denominator *= 2
    return power * LOG2 + small_log(I(x * SCALE // denominator, -(-x * SCALE // denominator)))


def log(x):
    x = interval(x)
    return I(point_log(x.lo).lo, point_log(x.hi).hi)


def harmonic(n):
    return sum(ONE / j for j in range(1, n + 1))


GAMMA = harmonic(4096) - log(4096) - UNIT / 4096
H = harmonic(J)
D = harmonic(J + 1)
E = harmonic(J - 2) - ONE / (J - 1)


def prefix_polynomials():
    # First J factors for the gap product and its denominator.
    top = bottom = p = prev = [ONE]
    for j in range(1, J + 1):
        top = [x + y / j for x, y in zip(top + [ZERO], [ZERO] + top)]
        bottom = [x + y / (j + 1) for x, y in zip(bottom + [ZERO], [ZERO] + bottom)]
        if j >= 4:
            weight = ONE * j / ((j - 1) * (j - 2))
            prev, p = p, [x + weight * y for x, y in zip(p + [ZERO], [ZERO] + prev)]
    return top, bottom, p


TOP, BOTTOM, PATH = prefix_polynomials()


def log_prefix(poly, x):
    # Logarithm and its first three Taylor coefficients at x.
    v0 = v1 = v2 = v3 = ZERO
    for a in reversed(poly):
        v3, v2, v1, v0 = v2 + x * v3, v1 + x * v2, v0 + x * v1, a + x * v0
    p, q, r = v1 / v0, v2 / v0, v3 / v0
    return log(v0), p, q - p * p / 2, r - p * q + p**3 / 3


def compose(poly, x, tail, square, cube):
    # Input tail has log R removed from the first power sum.
    v, p, q, r = log_prefix(poly, x[0])
    v += x[0] * tail - x[0] ** 2 * square / 2
    p += tail - x[0] * square
    q -= square / 2
    r += cube / 3
    return [v, p * x[1], p * x[2] + q * x[1] ** 2, p * x[3] + 2 * q * x[1] * x[2] + r * x[1] ** 3]


def parameters(s, h, inv, plus):
    # Return log amplitude with log R removed, and three scaled series terms.
    sm, sp = 1 - s, 1 + s
    if plus:
        x = [4 * s / sp, 4 / sp**2, -4 / sp**3, 4 / sp**4]
        linear = [s, ONE, ZERO, ZERO]
        a = compose(TOP, x, GAMMA - log(sm) - H - UNIT * inv, UNIT / J, UNIT / (2 * J**2))
        b = compose(
            BOTTOM,
            linear,
            GAMMA - log(sm) - D + UNIT * inv,
            UNIT / (J + 1),
            UNIT / (2 * (J + 1) ** 2),
        )
        const = a[0] - b[0] - UNIT * inv
        terms = [
            x[j] - linear[j] + h * (a[j] - b[j] + ONE / (j * sm**j) + symmetric(2 * inv * 8**j))
            for j in range(1, 4)
        ]
    else:
        y = [4 * s / sp**2, 4 * (1 - s) / sp**3, -4 * (2 - s) / sp**4, 4 * (3 - s) / sp**5]
        a = compose(
            PATH,
            y,
            GAMMA + log(sp / sm) - E - 4 * inv * UNIT,
            3 * UNIT / (J - 4),
            12 * UNIT / (J - 4),
        )
        const = a[0]
        terms = [y[j] + h * (a[j] + (1 / sm**j + (-1) ** j / sp**j) / j) for j in range(1, 4)]
    p, q, r = terms
    coeff = [ONE, p, p**2 / 2 + h * q, p**3 / 6 + h * p * q + h**2 * r]
    return const, coeff


def higher_terms(s, h, inv, plus):
    # Exponentiate a majorant for the ratio. The numerator products
    # are bounded factor by factor via 1+z <= exp(z) coefficientwise.
    z = h / (1 + s)
    logs = [ZERO]
    for j in range(1, K + 1):
        if plus:
            shape = 4 / (1 + s) ** 2 * z ** (j - 1) + (h / 2) ** (j - 1)
        else:
            shape = 4 * j / (1 + s) ** 3 * z ** (j - 1)
        logs.append(
            (1 + h) * shape + (h / (1 - s)) ** j / j + (4 * inv * (4 * h) ** j if plus else 0)
        )
    out = [ONE]
    for j in range(1, K + 1):
        out.append(sum(i * logs[i] * out[j - i] for i in range(1, j + 1)) / j)
    return out


def moments(s, inv, p, v):
    # nu = L^j mu_j, xi = L^(j-1) mu_j/s, rho = R L^(j-1) delta_mu_j
    den = 1 / (1 - s)
    nu = [ONE, -s * p / (den + inv)]
    xi = [ZERO, -inv / (den + inv)]
    rho = [ZERO, (1 - s - xi[1] * s) / (den + 2 * inv)]
    for j in range(1, K + 1):
        a = (2 * j + 1) * s + j
        b = j * (1 + s)
        q = den + (j + 1) * inv
        nu.append(-(a * p * nu[j] + b * s * v * nu[j - 1]) / q)
        xi.append(-(a * p * xi[j] + b * p * nu[j - 1]) / q)
        rho.append(
            ((1 - s) * nu[j] - xi[j + 1] * s - (a + s - 1) * p * rho[j] - b * s * v * rho[j - 1])
            / (den + (j + 2) * inv)
        )
    return nu, xi, rho


def exp_upper(x):
    # For |x| <= 500, (1 - x/2^24)^(-2^24) >= exp(x).
    assert -500 * SCALE <= x.lo <= x.hi <= 500 * SCALE
    return (1 / (1 - x / 2**24)) ** (2**24)


def concentrated_terms(s, h, inv, p, v, r):
    nu, xi, rho = moments(s, inv, p, v)
    out = []
    # Taylor terms of order >=18, after multiplying by R.
    # 12*2.1*2*sqrt(19) < 221, 19/e < 7.
    rem = 221 * (175 * s * (1 - s * s)) ** 9 * sqrt(sqrt(interval(r))) / r**7
    for plus in (False, True):
        const, coeff = parameters(s, h, inv, plus)
        majorant = higher_terms(s, h, inv, plus)
        coeff.extend(symmetric(a) for a in majorant[4:])
        u = sum(a * nu[j] for j, a in enumerate(coeff)) + symmetric(rem * inv)
        slope = sum(a * rho[j] for j, a in enumerate(coeff))
        shift = symmetric(2 * s * rem)
        if not plus:
            u += sum(a * xi[j + 1] for j, a in enumerate(coeff))
            shift += sum(a * rho[j + 1] for j, a in enumerate(coeff))
        out.append((const, u, shift, slope))
    return out


def defender(r, s, lower):
    # Upper bound on R L_-/A_+, assuming l >= sqrt(R) and s >= lower.
    upper = I(max(s.hi, SCALE // 25))
    d = 1 + 1 / upper
    beta = (1 - upper) ** 2 / (upper * (1 + upper))
    power = ONE * 3 / 2 + (1 - lower) ** 2 / (1 + lower)
    lmin = I(max((r * lower / (1 - lower)).lo, sqrt(interval(r)).lo))
    exponent = ONE if (r * lower / (1 - lower)).lo >= sqrt(interval(r)).hi else ONE / 2
    # R grows while this s-box stays fixed.
    if (exponent * beta * lmin / (1 + d + lmin)).lo <= power.hi:
        return None
    prefix = ONE
    for i in range(1, 25):
        prefix *= 1 - beta / (i + d)
    exponent = power * log(r) - beta * log((lmin + 1 + d) / (25 + d))
    return (17 * ONE / 10) * sqrt(upper / (1 - upper)) / (1 - upper) * prefix * exp_upper(exponent)


def check(s, r, end):
    # One box R in [r,end], or [r,infinity) if end is zero.
    a, b = log(r), log(end) if end else None
    h = I((1 / b).lo if end else 0, (1 / a).hi)
    inv = I(SCALE // end if end else 0, (ONE / r).hi)
    p = I((b / end).lo if end else 0, (a / r).hi)
    v = I((b * b / end).lo if end else 0, (a * a / r).hi)
    (cb, ub, tb, db), (ck, uk, tk, dk) = concentrated_terms(s, h, inv, p, v, r)
    if min(ub.lo, uk.lo) < 9 * SCALE // 10 or max(ub.hi, uk.hi) > 11 * SCALE // 10:
        return "coefficient"
    lo = I(s.lo)
    hi = I(s.hi)
    # Consecutive terminal ratio cap for both ends of the comparison.
    snext = hi + ONE / r
    q = 5 * snext / (1 + snext) ** 2
    if q.hi >= 71 * SCALE // 100:
        return "step"
    cost = q * (1 + q) / (1 - q) ** 3
    # Sum of the one-sided after-hit errors, in units 1/R.
    pos = (q + cost * inv) / (1 - inv)
    neg = cost * inv
    # log(A_+ / A_B) = center - log(8s) - d(s) log R.
    center = ck - cb + log(1 + s) + log(1 + s - (1 - s) * inv) + log(uk / ub)

    def penalty(x, z):
        return log(8 * x) + x * ((1 - x) / (1 + x)) ** 2 * z

    if end and (center - penalty(hi, b) - (neg + pos) * inv * 2).lo > 0:
        return "initial"
    # For l < sqrt(R), use s < 1/sqrt(R). The lower bound
    # on A_+/A_B increases with R in this range.
    if (lo * sqrt(interval(r))).lo <= SCALE and (
        center - penalty(1 / sqrt(interval(r)), a) - 2 * (neg + pos) * inv
    ).lo <= 0:
        return "small"
    extra = defender(r, snext, lo)
    if extra is None:
        return "defender"
    # Endpoint and boxes beyond the transition need no adjacent test.
    if (lo * sqrt(interval(r))).lo > SCALE and (
        center - penalty(lo, a) + (pos + extra) * inv
    ).hi < 0:
        return "final"
    # Cost of comparing the two adjacent ratios in units of 1/R.
    post = (
        2 * pos
        + extra
        + pos * (pos + extra) * inv
        + neg * (1 + (pos + extra) * inv) * (1 + pos * inv) / (1 - neg * inv)
    )
    ratio = 2 * (1 - s) / (1 + s + (1 - s) * inv)
    constant = (1 - ratio * inv) * tb / ub - (1 + post * inv) * tk / uk - s * (ratio + post)
    slope = (1 - ratio * inv) * db / ub - (1 + post * inv) * dk / uk
    if not end and slope.lo < 0:
        return "infinite"
    bound = constant + s * slope * (I(a.lo, b.hi) if end else a)
    if bound.lo <= 0:
        return "adjacent"
    return "monotone"


def main():
    if not __debug__:
        raise RuntimeError("run this certificate with assertions enabled")
    breaks = (821, 1200, 2400, 8000, 100000, 100000000, 0)
    for r, end in pairwise(breaks):
        width = 1 if r == 821 else 2
        counts = {"initial": 0, "monotone": 0, "final": 0}
        for i in range(0, 200, width):
            s = I(i * SCALE // 1000, (i + width) * SCALE // 1000)
            status = check(s, r, end)
            if status not in counts:
                raise ArithmeticError(f"R >= {r}, s near {i}/1000: {status} inconclusive")
            if status != "final" and (counts["final"] or i + width > 195):
                raise ArithmeticError(f"no final negative interval at R >= {r}, s near {i}/1000")
            counts[status] += 1
        print(f"R in [{r},{end or 'infinity'}], mesh {width}/1000: {counts}")


if __name__ == "__main__":
    main()
