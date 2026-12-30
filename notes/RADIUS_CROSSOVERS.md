# Last crossover as a function of the radius

For the fair-start [Hasse game](HASSE_PATHS.md), let $`C(R)`$ be the
last turn at which the two probabilities of **ever losing the lead**
change order. A tie for first place counts as losing the lead, even if
the incumbent later recovers. The [terminal payoff](CONVERGENCE_RATES.md)
asks a different question.

**Result.** Radius one has no crossover. At every integer radius
$`R\ge2`$ there are [exactly two reversals](EFFECTIVE_CROSSOVERS.md).
The last one is always a switch to a higher loss probability under
Kjos-Hanssen. The [algorithm](../scripts/radius_crossovers.py) below
terminates for every input radius and returns the exact answer.
The [large-radius proof](CROSSOVER_ASYMPTOTICS.md) gives the growth
law, with natural logarithms,

```math
C(R)=R^3\left(3\log R+\log\log R+\kappa+o(1)\right),
\qquad \kappa\approx-1.913867.
```

The leading term alone can be a poor estimate. At radius two it gives
about 17 turns, while the [exact answer is 320](LAST_CROSSOVER.md).

## Certified values

Start with bit $`B_1=1`$ and assign it to the attacker or defender by
one fair draw. Let $`K_t`$ count ones through time $`t`$. After turn
$`t`$ flip the current bit with probability $`(t+1)/(2t)`$ for
[Bajaj](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness)
or $`(K_t+2)/(2K_t+2)`$ for
[Kjos-Hanssen](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness#191373).
Write $`s=+1`$ if the attacker starts and $`s=-1`$ otherwise. With
unrestricted ballots the attacker can add the incumbent's reverse and
the defender can add the incumbent. The [optimal strategies](HASSE_PATHS.md#the-first-loss-and-the-final-result)
give signed height $`R-S_t`$, where

```math
X_t=s(2B_t-1),\qquad S_t=s(2K_t-t),\qquad
T=\inf\{t\ge1:S_t=R\}.
```

Put $`L(n)=\Pr(T\le n)`$, $`U(n)=1-L(n)`$ and
$`F(n)=L_K(n)-L_B(n)=U_B(n)-U_K(n)`$. A crossover is a change
between consecutive **strict** signs of $`F`$, dated at the new sign.
Ignore equalities. Since $`T\equiv R\pmod 2`$, each turn of the other
parity repeats the previous comparison.

For $`R=1`$ the laws tie through turn two. Bajaj has the higher
probability from turn three onward. For every row below, Kjos-Hanssen
leads from turn $`R`$ until the first change, Bajaj leads until the
second, and Kjos-Hanssen leads forever after that. Both probabilities
are zero before turn $`R`$.

| Radius | First turn Bajaj leads | Last crossover $`C(R)`$ |
|---:|---:|---:|
| 2 | 14 | 320 |
| 3 | 13 | 493 |
| 4 | 14 | 858 |
| 5 | 15 | 1,419 |
| 6 | 16 | 2,216 |
| 7 | 17 | 3,303 |
| 8 | 18 | 4,730 |
| 9 | 19 | 6,559 |
| 10 | 20 | 8,852 |
| 11 | 21 | 11,671 |
| 12 | 22 | 15,086 |
| 13 | 25 | 19,165 |
| 14 | 26 | 23,982 |
| 15 | 27 | 29,607 |
| 16 | 28 | 36,118 |
| 17 | 29 | 43,591 |
| 18 | 30 | 52,104 |
| 19 | 33 | 61,737 |
| 20 | 34 | 72,574 |
| 21 | 35 | 84,693 |
| 22 | 36 | 98,180 |
| 23 | 37 | 113,119 |
| 24 | 40 | 129,596 |
| 25 | 41 | 147,695 |
| 26 | 42 | 167,508 |
| 27 | 43 | 189,119 |
| 28 | 44 | 212,618 |
| 29 | 45 | 238,097 |
| 30 | 48 | 265,644 |

These [certificates](../results/radius_crossovers.json) prove exactly
two changes for each radius from 2 through 30. The [proof for all
radii](EFFECTIVE_CROSSOVERS.md) uses these certificates, shorter
calculations through radius 820 and uniform inequalities thereafter.
The algorithm here makes no assumption about the number of changes.

## Reproduce a value

From the repository root, `python scripts/radius_crossovers.py 3`
computes the two changes at 13 and 493 using only the standard library.
With NumPy and Numba installed, the optional `--fast` implementation
reproduces the full table much faster.

```bash
python scripts/radius_crossovers.py 1 --through 30 --fast --output results/radius_crossovers.json
```

For programmatic use from the repository with the package installed,
`from scripts.radius_crossovers import last_crossover` gives
`last_crossover(3) == 493` and `last_crossover(1) is None`.
Time and memory grow with the radius. The complete check includes
every possible first-hit turn up to a certified cutoff.

## A finite test for the infinite tail

Take an even cutoff $`N\ge\max(8192,2R)`$. The [first-passage theorem](FIRST_PASSAGE.md#fair-start)
gives $`A_B=R-D_B`$ and $`A_K=R-D_K`$, where

```math
D_B=\mathbb E_B a_T,\quad a_t=\int_0^1 v^{t-1}e^{v-1}\,dv,\qquad
D_K=\mathbb E_{K,-}\frac{2}{T-R+4}.
```

The Bajaj expectation averages both assignments. The Kjos-Hanssen
expectation uses the defender first and includes the weight one half
in the numerator. Set $`\sigma=1`$ for $`R\ge2`$ and $`\sigma=-1`$
for $`R=1`$. Then $`\sigma(D_K-D_B)>0`$ for every radius.

For $`R\ge2`$ we need a lower bound on $`U_B`$ and an upper bound
on $`U_K`$. For $`R=1`$ interchange the rules. Use these three inputs
from a finite computation.

- $`g`$ is a lower bound on $`\sigma(D_K-D_B)`$.
- $`V`$ bounds survival from above at $`N/2`$ under the rule whose
  survival we bound **below**.
- $`H`$ bounds the mean, over the two starting assignments, of the
  **largest single live state mass** at $`N/2`$ under the rule whose
  survival we bound **above**. A state records $`(K_t,B_t)`$.

For any $`n\ge N`$ with $`n\equiv R\pmod 2`$, put
$`P=p_{n+(n\bmod 2)}(0)`$, where $`p_r(d)`$ is the mass at $`d`$
of a simple symmetric walk after $`r`$ steps. We claim

```math
\frac{\sigma F(n)}{P}\ge g-E_N,
```

```math
E_N=\frac{1+1/N}{N}\left((2R+3)(3+\log N)+11R+37\right)
+10(1+1/N)H+\frac{7+\beta V\sqrt{2(N+1)}}{N},
```

where $`\beta=2`$ for $`R\ge2`$ and $`\beta=8`$ for $`R=1`$.
Thus $`g>E_N`$ settles **every** remaining turn of hit parity.
For odd $`R`$, turn $`N`$ itself simply copies turn $`N-1`$.

This gives a finite formula for the exact answer. For $`R\ge2`$ let
$`I_R`$ contain the turns of the same parity as $`R`$ from $`R`$
through $`N+(R\bmod 2)`$. Compute

```math
m_R=\max\{t\in I_R:F(t) < 0\},\qquad
C(R)=\min\{t\in I_R:t>m_R,\ F(t)>0\}.
```

The [intermediate reversal](CROSSOVER_EXISTENCE.md) makes the first
set nonempty. The tail test makes the second nonempty and excludes a
later change. This formula also handles any ties between strict signs.

### Proof of the tail test

Use the [finite-time identity](LAST_CROSSOVER.md#a-finite-time-identity)
with distance $`d=R-S_t`$ and $`r=n-t`$. Its proof only uses matching
parity of $`r,d`$ and also allows an immediate hit at turn one. With
$`q_n(R)`$ the reference walk's survival probability, it reads

```math
U(n)=q_n(R)+I+G-
\mathbb E[b_T p_{n-T}(0)\mathbf{1}_{\{T\le n\}}],
\qquad
G=\sum_{t=1}^{n-1}\mathbb E\left[\mathbf{1}_{\{T>t\}}\frac{d}{r}p_r(d)c_t\right].
```

Here $`M_t=S_t-b_t`$ is a [martingale](FIRST_PASSAGE.md#evaluate-the-expected-distance-by-stopping-a-martingale),
$`c_t=\mathbb E_t[b_{t+1}X_{t+1}]\ge0`$ and $`D=\mathbb E b_T`$.
The conditional expectation $`\mathbb E_t`$ uses the assignment and
bits through turn $`t`$.

| Rule | $`b_t`$ | $`I`$ | Upper bound for $`c_t`$ |
|---|---|---|---|
| Bajaj | $`a_t X_t`$ | $`a_1 R p_n(R)/n`$ | $`1/t`$ |
| Kjos-Hanssen | $`-2s(1-B_t)/(K_t+2)`$ | 0 | $`1/(K_t+1)`$ |

The central binomial masses satisfy $`1/P\le\sqrt{2(n+1)}`$ and
$`p_r(d)/P\le\sqrt{(n+1)/r}`$ for $`1\le r\le n`$. Indeed,
$`\sqrt r\,p_r(0)`$ increases along positive even indices, and the
odd maximum equals the next even maximum.

**Initial and hit terms.** The reference survival cancels. For the
lower survival bound drop $`I`$ and $`G`$. If $`T\le n/2`$, the excess
of $`p_{n-T}(0)/P`$ above one is at most $`(T+1)/n`$. This follows
from $`(1-u)^{-1/2}\le1+u`$ for $`0\le u\le1/2`$ and
$`\sqrt{1+1/n}\le1+1/(2n)`$. Under Bajaj, $`b_T\le1/T`$, so the excess
costs at most $`2/n`$. For later hits use $`b_T\le2/n`$ and survival
at most $`V`$. For the upper survival bound under Kjos-Hanssen, the
central mass at a hit is at least $`P`$. The omitted tail of $`D_K`$
costs at most $`4/n`$ since only the defender-first half contributes
and $`n\ge2R`$.

When $`R=1`$, the lower bound uses $`b_T\le4/(T+3)`$ under
Kjos-Hanssen, costing at most $`4/n`$ for the early excess and
$`8V/(nP)`$ for late hits. In the upper bound under Bajaj the omitted
tail and $`I/P`$ each cost at most $`1/n`$. In either case, the total
adverse contribution after division by $`P`$ is at most

```math
6/n+\beta V\sqrt{2(n+1)}/n.
```

**Early drift in the upper bound.** For either law,

```math
w_t=\mathbb E[d c_t\mathbf{1}_{\{T>t\}}]
\le \frac{2R+3}{t}+\frac{2R}{t^{3/2}}+\frac{R+t}{2}(8/9)^t.
```

Stopping $`M`$ at $`T\wedge t`$ gives
$`\mathbb E[d\mathbf{1}_{\{T>t\}}]\le R+1`$ under Bajaj. This suffices
there. For Kjos-Hanssen the same bound improves to $`R+1/3`$, since
only the attacker-first half needs a correction of at most $`2/3`$.
In both cases $`R-M_T=b_T\ge0`$ and $`\mathbb E M_1=0`$.

For Kjos-Hanssen put $`Z=2K_t-t`$ and $`W=sM_t-1`$. The latter
martingale starts at zero with increments bounded by one. Thus
$`\mathbb E W^2\le t`$ and $`\mathbb E W_-\le\sqrt t/2`$, where
$`W_-=\max(0,-W)`$. The [exponential bound](LAST_CROSSOVER.md#upper-bound-for-kjos-hanssen)
gives $`\Pr(K_t < t/4)\le e^{-t/8}\le(8/9)^t`$. There use
$`c_t\le1/2`$ and $`d\le R+t`$. Elsewhere,

```math
\frac1{K_t+1}\le\frac2t+\frac{4(-Z-2)_+}{t^2}.
```

Here $`x_+=\max(x,0)`$. When $`Z < -2`$, $`|Z|\le W_-`$.
Given the bit history, averaging
$`d\mathbf{1}_{\{T>t\}}`$ over assignments gives at most $`R+|Z|/2`$,
by dropping negative distances and any survival restrictions on positive
ones. The second term therefore costs at most
$`4\mathbb E[R W_-+W_-^2/2]/t^2\le 2R/t^{3/2}+2/t`$.
This proves the bound on $`w_t`$.

For $`t\le n/2`$, use $`(1-t/n)^{-3/2}\le1+4t/n`$ by convexity. Hence

```math
\frac{G_{\mathrm{early}}}{P}
\le\frac{1+1/n}{n}\sum_{1\le t\le n/2}(1+4t/n)w_t
\le\frac{1+1/n}{n}\left((2R+3)(3+\log n)+11R+37\right).
```

Indeed, the harmonic part uses $`\sum_{t\le n/2}1/t\le1+\log n`$.
The second part is at most $`(6+8\sqrt{2/n})R`$ by integral comparison.
The geometric part extended to infinity is
$`4R+36+(144R+2448)/n`$. The last two sum to at most $`11R+37`$
for $`n\ge8192`$.

**Late drift in the upper bound.** For each assignment the largest
live state mass cannot increase. At fixed $`K_t`$ each destination
is a convex combination of two previous entries, followed by removal
of first hits. At a specified distance there are at most two bits
per assignment, so after averaging, its live mass is at most $`2H`$
at all $`t\ge N/2`$.

For $`t>n/2`$, use $`c_t\le5/(2t)`$ except for Kjos-Hanssen with
$`K_t < 2t/5`$. There $`W\le-t/5`$, so the same exponential argument
with parameter $`1/5`$ bounds the probability by $`e^{-t/50}`$.
Since $`d p_r(d)/r\le1`$, the exceptional part after division by
$`P`$ is at most $`n\sqrt{2(n+1)}e^{-n/100}\le1/n`$ for $`n\ge8192`$.
For the rest, $`\sum_{d>0}d p_r(d)\le\sqrt r/2`$ by symmetry and
Cauchy-Schwarz. Consequently

```math
\frac{G_{\mathrm{late}}}{P}\le\frac1n+
\frac52 H\sqrt{2(n+1)}\sum_{n/2 < t < n}\frac1{t\sqrt{n-t}}
\le\frac1n+10H\sqrt{1+1/n}.
```

Here $`\sum_{r\le n/2}r^{-1/2}\le\sqrt{2n}`$. Adding the bounds,
using $`\sqrt{1+1/n}\le1+1/n`$ and decreasing each error by increasing
$`n`$ from $`N`$ proves the claim.

## Why the algorithm terminates

The [integer recursion](../scripts/run_first_passage.py) propagates
live masses for each rule and assignment, absorbs first hits and
rounds down at scale $`Q`$. The two outgoing masses for a fixed count
sum to an integer in these units before rounding. Together they lose at
most one unit. Thus the recorded total discarded mass bounds the error
of any event and is at most $`N^2/Q`$. To bound $`H`$ add all discarded
mass at the midpoint to the largest retained state mass in each
assignment, then average. For $`V`$ subtract retained hits from one.

Compute $`g`$ using the [constant bounds](FIRST_PASSAGE.md#finite-certificate-for-the-remaining-radii)
through $`m=\min(N,\max(8192,64R^2,\lfloor\sqrt N\rfloor))`$, including
the remainder after $`m`$. Round $`\log N`$ upward to
$`0.7\lceil\log_2 N\rceil`$ and $`\sqrt{2(N+1)}`$ upward to the next
integer. All acceptance tests now use rational numbers.

If the gap does not exceed this error, double $`N`$ and increase
$`Q`$ to at least $`N^4`$. For each fixed $`R`$, $`m`$ tends to
infinity and the rounding and remainder bounds tend to zero. Thus
$`g`$ tends to a strictly positive gap. The bound $`H`$ tends to zero
because each live mass is bounded by survival, which tends to zero.
Every other error also tends to zero. Some finite cutoff must pass.

Finally scan the entire prefix through $`N`$. Compare cumulative
retained hits using the discarded masses on the two sides. Recompute
long ambiguous prefixes with finer integer units, then resolve any
remaining overlaps with exact fractions, including genuine ties.
For instance, at radius 19 and turn 61,737, $`F`$ is only about
$`7.97\times10^{-12}`$. The verifier uses a second scale there.
The strict tail and the finite list together determine $`C(R)`$.
When $`R`$ is odd, append the proven sign at $`N+1`$ since $`N-1`$
can still have a different sign.
