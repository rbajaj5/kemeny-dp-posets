# When does a Kemeny ranking need a majority?

A panel can give a ranking two thirds of its ballots by counting the
same judgment twice in each row. Resampling individual cells then gives
a very different answer from resampling complete rows. The difference
persists even with arbitrarily many simulated panels.

The first result below identifies exactly when the count of one ballot
type determines whether that entire ranking wins. It also gives a sharp
size bound for counterexamples with a prescribed stability radius.

## An example with nine ballots

**COMPUTATIONAL.** This anonymized example uses three rows of rankings
from a small AI evaluation. Each column represents a criterion. Labels A,
B and C stand for alternatives. The order runs from first to last. We
compare sampling rules conditional on this array. The nine cells give no
independent estimate of how a new rater would respond.

| Row | Criterion 1 | Criterion 2 | Criterion 3 |
|---|---|---|---|
| 1 | ABC | CAB | CAB |
| 2 | BAC | CAB | CAB |
| 3 | ABC | CAB | CAB |

The last two columns agree in every row. Agreement alone cannot tell
us how much independent evidence they carry. Consider three ways of
building another panel with nine ballots, always sampling with replacement.

| Sampling rule | Probability that CAB is the unique optimum |
|---|---:|
| Sample nine cells independently | 16832/19683 ≈ 85.5154% |
| Sample three rows and keep all three entries per row | 1 |
| Give columns 2 and 3 one combined vote per row, then sample nine cells independently from the six remaining cells | 1/2 |

Every non-CAB ballot in this array puts A before C, an adjacent pair in
CAB. If X ballots are CAB, swapping C and A costs exactly 2X − 9 extra
disagreements relative to CAB. For X ≥ 5, every pair in CAB wins by at
least that much. Thus CAB wins precisely for X ≥ 5, and its radius when
it wins is 2X − 9. The three sampling rules use a binomial count with
p = 2/3, a constant count of six, and a binomial count with p = 1/2.
The third row is a sensitivity check on the weighting decision.

## The adjacent-pair criterion

**PROVED.** Fix an allowed set S of strict rankings of m ≥ 2 alternatives
and a target ranking s in S. Profiles are nonempty multisets drawn from S.
Some allowed rankings may have count zero. The Kemeny minimization and all
single-ballot additions used to define the radius range over **all** rankings.

The following conditions are equivalent.

1. Some adjacent pair of s is reversed by every other ranking in S.
2. On every profile drawn from S, s is the unique Kemeny optimum exactly
   when more than half the ballots equal s.
3. Condition 2 holds for every odd profile size.

When condition 1 holds and X out of n ballots equal s, the radius of a
unique win by s is exactly 2X − n.

**Proof of sufficiency.** Number positions in s from 1 to m. For each
pair in s, its margin is the number of ballots preserving it minus the
number reversing it. The cost gap of a competitor t is the sum of the
margins of the pairs it reverses. Each margin is at least 2X − n. Swapping
a common reversed adjacent pair in s gives a competitor with gap exactly
2X − n. This proves both directions in condition 2 under condition 1.
A single edit changes any margin by at most one. Adding 2X − n copies of
the swapped ranking when X is a majority attains the first tie. Condition
2 implies condition 3 immediately. The construction below proves necessity.

## Sharp size of a counterexample

**PROVED.** Suppose there is no common reversed adjacent pair. Fix any
integer deficit h ≥ 0 and desired integer add/remove radius r ≥ 1. There
exists a profile with exactly h more non-target ballots than copies of s
in which s wins uniquely with radius at least r. The smallest size bound
valid uniformly over these allowed sets for m ≥ 3 is

```math
D_i=i(m-i),\qquad
b_i=1+\left\lfloor\frac{(h+r-1)D_i}{2}\right\rfloor,\qquad
N(m,h,r)=2\sum_{i=1}^{m-1}b_i-h.
```

**Construction.** For each cut i between adjacent positions, choose one
non-target ranking that preserves that adjacent pair. Give it $`b_i`$
copies, accumulating the counts if a ranking is chosen more than once.
Write $`B=\sum_i b_i`$. Add B − h copies of s. This is positive since
m ≥ 3 gives $`D_i\ge 2`$ and $`b_i\ge h+1`$. The case m = 2 always
has a common reversal, including vacuously when only s is allowed.

For a competitor t let I be the nonempty set of adjacent pairs of s
reversed by t. Every inversion of t relative to s spans a cut in I,
since otherwise transitivity would preserve the endpoints. There are
$`D_i`$ pairs spanning cut i, so $`d_K(s,t)\le\sum_{i\in I}D_i`$.
Each margin is at least −h and the margin at cut i is at least
$`2b_i-h`$. Therefore, with d the Kendall distance,

```math
\mathrm{gap}(t)
\ge -hd+2\sum_{i\in I}b_i
> -hd+(h+r-1)\sum_{i\in I}D_i
\ge (r-1)d.
```

The strict inequality also holds for h = 0 and r = 1. Fewer than r edits
can reduce the gap by at most (r − 1)d, so s remains unique. Setting
h = r = 1 gives the odd counterexample needed for condition 3 above.

**Sharpness.** Allow s and, for each i, the reverse of s with just the
pair at positions i and i+1 of s switched back. This ballot agrees with
s on precisely that pair. Write $`u_i`$ for its count. Compare s with the
ranking that moves the first i positions to the end, keeping both blocks
internally ordered. It inverts all $`D_i`$ crossing pairs, including
exactly one adjacent pair of s. Its gap is $`2u_i-hD_i`$. Adding r − 1
copies of this competitor reduces the gap by $`(r-1)D_i`$. To retain a
unique win we need $`2u_i>(h+r-1)D_i`$, hence $`u_i\ge b_i`$ at every
cut. This forces at least N ballots. The argument proves a worst-case
bound over allowed sets. An individual set may have a smaller witness.

**Corollary.** For h = r = 1 the first four worst-case sizes are 7, 13,
27 and 41 for m = 3, 4, 5 and 6. Allowing a larger odd deficit cannot
lower this worst-case size. Increasing h by two increases N by
$`2(\sum_i D_i-1)`$. For three candidates the sharp example is three
ABC, two BCA and two CAB ballots. ABC wins uniquely by a minimum cost
gap of two and has radius one.

## How much independence is enough?

**KNOWN method, PROVED reduction.** In the common-reversal case let each
ballot have the same marginal law, assigning mass p to s. Require every
subset of at most k ballots to be independent. For 1 ≤ r ≤ n, the event
that s wins uniquely with radius at least r is

```math
X\ge \left\lceil\frac{n+r}{2}\right\rceil.
```

An attainable count law q must match the binomial moments

```math
\sum_{x=0}^n q_x \binom{x}{j}=\binom{n}{j}p^j,\qquad 0\le j\le k.
```

Indeed each side counts the expected number of all-target j-subsets.
Conversely, sample X from q, choose X target positions uniformly, then
independently fill each other position from the marginal law conditional
on a non-target ballot. The displayed moments give joint all-target
probabilities $`p^j`$. Inclusion-exclusion gives the product law on every
set of at most k indicators. The conditional fills lift it to the full
ranking law. The deterministic endpoints p = 0 and p = 1 are immediate.
Thus optimizing over count laws gives sharp bounds for full ballots even
if the initial model did not assume exchangeability.

**COMPUTATIONAL.** For the nine-cell law, keeping all three columns and
r = 1 gives the following attainable intervals. The [exact report](../results/panel_dependence.json)
includes both extremizing count distributions for every row.

| Independence order k | Minimum | Maximum |
|---:|---:|---:|
| 1 | 2/5 | 1 |
| 2 | 2/3 | 1 |
| 3 | 32/45 | 104/105 |
| 4 | 2074/2835 | 131/135 |
| 5 | 359/486 | 76/81 |
| 6 | 187/243 | 227/243 |
| 7 | 197/243 | 2018/2187 |
| 8 | 5564/6561 | 626/729 |
| 9 | 16832/19683 | 16832/19683 |

For instance, both X = 4 or 7 with probabilities 1/3 and 2/3, and
X = 5 or 8 with probabilities 2/3 and 1/3, have mean six and variance
two. The construction above gives pairwise independent ballots in both
cases. CAB wins two thirds of the time in the first case and always in
the second.

### Rational certificates

[The solver](../src/kemeny_dp/panel_bounds.py) enumerates sets of k+1
distinct nodes in 0 through n. The expected Lagrange basis polynomials
under the binomial law are the only possible masses on those nodes.
It rejects negative masses. It then interpolates the tail indicator on
the same nodes. If the polynomial lies below the indicator on the whole
grid, its expectation bounds the minimum from below and the constructed
law attains it. The reversed comparison certifies the maximum.

Finite linear programming duality guarantees a matching node set. The
polynomial inequalities admit no line in coefficient space since a
degree-k polynomial vanishing on the grid is zero. An optimal dual
vertex therefore has at least k+1 distinct contacts. By complementary
slackness an optimal basic law uses at most k+1 of these contacts.
Pad with unused contacts of zero mass. This search is exponential in
the worst case and intended for small n.

**KNOWN comparison.** [Benjamini, Gurel-Gurevich and Peled](https://arxiv.org/abs/1201.3261)
study limited independence for Boolean functions, including majority.
[Natarajan, Ramachandra and Tan, Theorem 13](https://arxiv.org/abs/2211.01596)
give sharp tail bounds for (n − 1)-wise independent events with general
marginals. For identical marginals and a threshold t, the interval width
specializes to $`\binom{n-1}{t-1}\min(p,1-p)^{n-1}`$, a check on the
solver. The Kemeny question here is which allowed ballot sets make these
Boolean bounds exact for winning and for stability. Bibliographic novelty
of the adjacent-pair criterion and the size bound remains unconfirmed.

## Reproduction

```bash
python scripts/run_panel_dependence.py
python -m unittest discover -s tests -v
```

The first command uses only the standard library. It checks all 55
nine-ballot histograms on three ballot types, and all 27 row draws.
The tests also check the winner against all six rankings and sum the
weights of all 19,683 ordered sequences of ballot types.

**COMPUTATIONAL, Monte Carlo.** For the optional [simulation](../results/panel_simulation.json)
run `python scripts/run_panel_dependence.py --simulate` with NumPy 2.3.5.
Four generators each draw 25,000 multinomial histograms of 100 million
panels over the 55 profiles, using child seeds of 20261230. Summing them
represents ten trillion independent panels under the cell sampling rule.
This draws the aggregate counts directly. It generates no new human or
model assessments. The probabilities passed to NumPy use binary64.

| Winning ranking | Simulated count | Exact probability |
|---|---:|---:|
| CAB | 8,551,544,047,374 | 16832/19683 |
| ABC | 1,433,963,221,145 | 55554752/387420489 |
| BAC | 14,492,731,481 | 561481/387420489 |

The CAB count is about 1.89 simulation standard deviations above its
expectation. The [histogram solver](../src/kemeny_dp/subset_dp.py) can
also aggregate the ten trillion winning rankings as a single profile.
That second aggregation has radius 7,103,088,094,748 in units of panel
winners. The original nine ballots have radius **three**. Simulation
precision does not increase the information in those nine observations.
