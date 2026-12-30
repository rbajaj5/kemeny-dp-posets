# Exactly two first-loss crossovers for every integer radius at least two

**Theorem (computer-assisted).** In the [unrestricted game](ADVERSARIAL_BALLOTS.md)
with one fair opening assignment, start with uniqueness radius $`R`$.
Let $`T`$ be the first turn on which
the incumbent loses its unique lead. A tie counts, even if the incumbent
later recovers. For every integer $`R\ge2`$ the difference

```math
F(n)=\Pr_{\mathrm{Kjos\text{-}Hanssen}}(T\le n)
     -\Pr_{\mathrm{Bajaj}}(T\le n)
```

has exactly two strict sign changes. In order, the signs are
**positive, negative, positive**, with equalities omitted. In particular
one can take **$`R_0=821`$** for the uniform part of the proof.
We make no claim that this cutoff is optimal.

For example, [at radius two](LAST_CROSSOVER.md) the changes occur at
turns 14 and 320. The comparison concerns the probability of **ever**
losing the lead by a given turn. The [terminal comparison](CONVERGENCE_RATES.md)
asks who leads at that turn and has a different limit.

## Process and proof

Start with bit one. A public fair coin assigns this bit to the attacker
or defender for the whole game. With $`k`$ ones through turn $`t`$,
the next bit flips with probability $`(t+1)/(2t)`$ under Bajaj or
$`(k+2)/(2k+2)`$ under Kjos-Hanssen. The [game reduction](FIRST_PASSAGE.md)
gives $`S_t=s(2k-t)`$ for attacks minus defenses, with $`s=1`$ if the
attacker starts and $`s=-1`$ otherwise. The first hit of $`R`$ is $`T`$.
Only turns $`n\equiv R\pmod 2`$ can change the comparison. Before
$`R`$ both probabilities vanish.

The earlier [asymptotic argument](TWO_CROSSOVERS.md) locates both
crossovers as $`R`$ grows. Here we bound four ranges directly. The
first three place the first change and exclude any intervening changes.
The fourth prevents any return to a negative difference once the sign
has recovered.

| Turns of hit parity | Radii | Conclusion |
|---|---:|---|
| $`R\le n\le3R/2`$ | $`R\ge821`$ | [One reversal](EFFECTIVE_EARLY.md), starting positive and ending negative |
| $`3R/2\le n\le10R`$ | $`R\ge500`$ | [Strictly negative](EFFECTIVE_MIDDLE.md) |
| $`10R\le n\le2R^2`$ | $`R\ge500`$ | [Strictly negative](EFFECTIVE_DIFFUSIVE.md) |
| $`n\ge2R^2`$ | $`R\ge200`$ | [Weighted inequality](EFFECTIVE_LATE.md) below |

The first proof covers 700 closed parameter boxes by outward integer
bounds, including a row extending to infinite radius. At a potential
first crossing it compares the **ratios** of the probabilities on
adjacent turns of hit parity. The middle estimates compare two terminal
tails and bound the error of continuing play after a first hit.

For the last range the key is to compare a weighted difference,

```math
n F(n)-(n-1)F(n-2)>0 .
```

Indeed, the left side equals $`F(n-2)`$ plus $`n`$ times the difference
of the first-hit masses at $`n`$. The weights cancel a leading boundary
term. In particular, if $`F(n-2)\ge0`$ then $`F(n)>0`$.
We already know [eventual strict positivity](FIRST_PASSAGE.md#fair-start)
for each fixed $`R\ge2`$. Starting from the last negative comparison in
the preceding range, the sign must therefore reverse once and can never
reverse again. This also handles a possible equality at the transition.

This proves the theorem for $`R\ge821`$. At every junction the adjacent
ranges include all admissible turns. For example, for odd $`R`$ the
last turn of hit parity below $`2R^2`$ is $`2R^2-1`$ and the weighted
inequality first applies at $`2R^2+1`$, using precisely that predecessor.

## Closing the finite range

For $`2\le R\le30`$ use the [individual certificates](../results/radius_crossovers.json)
and their [finite algorithm and infinite bound](RADIUS_CROSSOVERS.md).
Each gives exactly two strict changes and certifies the eventual sign
beyond its own cutoff.

For $`31\le R\le820`$ the [finite verifier](../scripts/finite_crossovers.py)
checks the sign at every admissible turn from $`R`$ through the inclusive
horizon $`M_R`$ in this table. It finds **one** change, from positive to
negative, for each of the 790 radii. The [CSV](../results/first_crossovers.csv)
records each horizon and the turn of that change.

| Radius | $`M_R`$ | How the proof continues |
|---|---:|---|
| 31–49 | 250,000 | Weighted inequality from 250,000 |
| 50–199 | 150,000 | Weighted inequality from 100,000 |
| 200–499 | $`2R^2`$ | Weighted inequality from $`2R^2`$ |
| 500–820 | $`10R`$ | Strict negativity through $`2R^2`$, then the weighted inequality |

The first two cutoffs for the weighted inequality are proved in the
[same late estimate](EFFECTIVE_LATE.md). In each row exactly one
additional change follows by the preceding argument. In total, the
finite verifier separates the probability intervals in
$`\sum_{R=31}^{820}(1+\lfloor(M_R-R)/2\rfloor)=53{,}411{,}870`$
comparisons. It needs no estimate of the turn of the last crossover.
This finishes the proof.

As a check at the interface, the first change occurs at turn 1,052 for
$`R=820`$ and at turn 1,053 for $`R=821`$. The [regression tests](../tests/test_effective_crossovers.py)
verify both values independently by propagating integer lower bounds
and charging every discarded unit against the comparison.

## Why the finite comparisons certify signs

Fix the law and opening assignment. Track the live masses at
$`(t,k,0)`$ and $`(t,k,1)`$, where the final coordinate is the current
bit. Start at $`(1,1,1)`$. Write $`j=t`$ under Bajaj and $`j=k+1`$
under Kjos-Hanssen. If the two masses in a column are $`a,b`$, they
send

```math
\frac{j-1}{2j}a+\frac{j+1}{2j}b,\qquad
\frac{j+1}{2j}a+\frac{j-1}{2j}b
```

to bit zero in column $`k`$ and bit one in column $`k+1`$, respectively.
These are the only incoming terms for those two states. Sweep columns
in descending order. At each possible hit, transfer the mass reaching
$`S_t=R`$ on an attack to the cumulative hit total and remove it from
the live states.

**Trimming.** The code can discard a pair of live states at either end
of the range, adding their full mass to a separate total. Fix the
sequence of removals actually selected, even if the decisions were
affected by rounding. In exact arithmetic for these removals the
retained hit total is a lower bound. Adding the discarded total is an
upper bound, since a discarded path can contribute at most once to a
first hit. Thus the trimming threshold only affects speed and interval
width. The range starts with one column, grows by one per turn and
keeps at least one. There are at most $`t-1`$ removed columns in total
through turn $`t`$.

**Roundoff.** Use binary64, round to nearest, with fast-math disabled.
Write $`u=2^{-53}`$. Every basic rounded operation on the masses is its
exact result times $`1+\delta`$, $`|\delta|\le u`$, plus an absolute
error bounded by $`2^{-1022}`$ to cover underflow. Transition
numerators and denominators are exactly representable integers. All
calculations through the retained and discarded totals are nonnegative,
with masses bounded by one in exact arithmetic and ample exponent
range. Threshold calculations do not enter these totals.

Expand a computed total as a sum over paths. A path encounters at
most three roundings per transition (division, multiplication and
addition), at most one local sum at removal, at most $`t`$ accumulator
additions and at most five operations for averaging the assignments
and combining totals. Thus $`8t`$ factors suffice for $`t\ge2`$.
Ignoring the additive errors for a moment, each total lies between
$`(1-u)^{8t}`$ and $`(1+u)^{8t}`$ times its exact value.

There are fewer than $`100t^2`$ relevant operations through turn $`t`$
for the two assignments of a law, counting a division each time a
precomputed weight is used. An additive perturbation of a mass
propagates with total absolute weight at most $`(1+u)^{8t}<2`$, since
each exact transition conserves mass including the two absorbing
totals. For a perturbation of a transition weight the input mass is
at most two as well, by the same bound inductively. Thus the absolute
error contribution is at most $`400t^2\,2^{-1022}<2^{-960}`$ for
$`t\le2^{24}`$.

Let $`v,d`$ be the computed averages of retained and discarded totals.
The code encloses the true probability between the following rounded
endpoints, using $`e=t\,2^{-46}=128tu`$.

```math
v(1-e)-2^{-950},\qquad (v+d)(1+e)+2^{-950}.
```

Here $`1\pm e`$ are exactly representable. The relative allowance
covers inversion of the preceding factors and the endpoint operations,
since $`(1-u)^{-(8t+4)}\le1+24tu`$ and
$`(1+u)^{-(8t+4)}\ge1-24tu`$ on this range. The absolute padding
covers the accumulated underflow errors and rounding of the padding.
A comparison succeeds only when the two resulting intervals are
strictly disjoint. An overlap stops the verifier.

## Reproduction

From the root of the repository, run Python with assertions enabled.
The first three checks use the standard library. The last two use
NumPy and Numba. The last command recomputes the CSV and compares it
with the checked-in file. The small-radius command also prints the
two crossover turns for each radius from 2 to 30.

```sh
python scripts/effective_early.py
python scripts/effective_middle.py
python scripts/effective_late.py
python -m pip install numpy numba
python scripts/radius_crossovers.py 1 --through 30 --fast
python scripts/finite_crossovers.py --jobs 6
```

The [estimate from ten times the radius through twice its square](EFFECTIVE_DIFFUSIVE.md)
uses analytic inequalities only. The programs verify the finite
calculations in the proof. The analytic arguments require mathematical
review independently of the code.
