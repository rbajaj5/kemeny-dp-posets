# Hasse paths to loss and recovery

Start with three ABC ballots, one BCA and one CAB. How many ways can two
more ballots cost ABC its unique lead? The **seven** shortest sequences
reach **five** tied profiles. BCA followed by CBA gives the same profile
as CBA followed by BCA. This creates a diamond in the Hasse diagram.
The pair CAB and CBA creates a second diamond.

![All seven shortest addition paths from the five-ballot example](../artifacts/hasse_loss_paths.svg)

Every edge here is an upward cover of the profile poset. The diagram
keeps just the covers on shortest paths to loss. The profile rank
(number of ballots) increases upward. The label H counts the steps
remaining to loss, so it decreases upward in this diagram.

## A signed height for a fixed ranking

**Proved.** Fix a complete ranking $`s`$ of at least two candidates,
even when another ranking later becomes optimal. For a multiset of
ballots $`x`$, let $`C_x(t)`$ be the total Kendall cost of $`t`$. Define

```math
H_s(x)=\min_{t\ne s}\left\lceil
\frac{C_x(t)-C_x(s)}{d_K(s,t)}\right\rceil .
```

The height is positive exactly where $`s`$ wins uniquely. Each cover
changes it by at most one. Two particular upward covers attain the
extremes at **every** profile. With $`\bar s`$ the reversal of $`s`$,

```math
H_s(x+e_s)=H_s(x)+1,\qquad
H_s(x+e_{\bar s})=H_s(x)-1.
```

**Proof.** For each competitor $`t`$, a cover changes the numerator by
at most $`d_K(s,t)`$ by the triangle inequality. Division, taking ceilings
and taking the minimum preserve the unit bound. An added $`s`$ raises
every normalized gap by exactly one. For the reverse ballot,
$`d_K(\bar s,t)=D-d_K(s,t)`$ where $`D`$ is the Kendall diameter.
Every normalized gap drops by exactly one. This also proves the
following distances, in the full undirected Hasse graph and even
when only additions are allowed.

| Starting condition | Goal | Shortest distance | A shortest sequence |
|---|---|---:|---|
| $`H_s\ge 1`$ | Tie or displace $`s`$ | $`H_s`$ | Repeat the reverse |
| $`H_s\le 0`$ | Make $`s`$ the sole winner | $`1-H_s`$ | Repeat $`s`$ |

The first row recovers the [uniqueness radius](RESULTS.md).
Height zero can include a strict displacement because the ceiling can
round a negative fraction to zero. For example, DCAB uniquely wins on
BDCA, CABD and DCAB. Adding ABCD makes CABD the sole winner with
$`H_{\mathrm{DCAB}}=0`$. One DCAB vote restores the original winner.
This is why a solver must keep the identity of the initial winner.

## All shortest paths from the covers

**Proved.** Start at $`x`$ with $`R=H_s(x)>0`$. A shortest path to loss
has length $`R`$ and must lower height by one at every step. Conversely,
any such prefix extends to a shortest loss path by repeating $`\bar s`$.
Thus one can discard every other edge without a second reachability pass.
Layer $`i`$ consists of the reachable profiles of height $`R-i`$ after
$`i`$ edits. Start the count at one. At each retained edge add the
source count to the destination count. This counts each ordered path
once, including paths that merge. The graph can still be large.

```python
from kemeny_dp import KemenyAnalyzer, RankingSpace, SensitivityAnalyzer

space = RankingSpace.create(3)
votes = [(0, 1, 2)] * 3 + [(1, 2, 0), (2, 0, 1)]
root = space.profile_from_ballots(votes)
analyzer = SensitivityAnalyzer(KemenyAnalyzer(space))
g = analyzer.shortest_loss_paths(root, additions_only=True)
assert (g.radius, g.path_count, len(g.endpoints)) == (2, 7, 5)
assert sorted(g.endpoint_counts) == [1, 1, 1, 2, 2]
both = analyzer.shortest_loss_paths(root)
assert (both.radius, both.path_count, len(both.endpoints)) == (2, 14, 9)
```

**Intervals and antichains.** For each endpoint $`y`$, take the positive
and negative parts of $`y-x`$ as separate addition and removal counts.
A shortest path cannot both add and remove the same ballot type.
Otherwise cancelling one of each would shorten a path to the same
endpoint. Consequently any order of these edits is legal. Every
intermediate profile lies in the coordinatewise interval

```math
[x\wedge y,x\vee y]=\prod_j[\min(x_j,y_j),\max(x_j,y_j)].
```

Conversely, any profile in this box lies on a shortest path, since the
distances to the two ends sum to $`R`$. There are exactly

```math
\frac{R!}{\prod_j |x_j-y_j|!}
```

ordered paths to $`y`$. Identical ballots are indistinguishable.
[`shortest_path_count`](../src/kemeny_dp/poset.py) uses interleavings
to check the counts independently.

Order the **edit counts** by multiset inclusion. In this order the
endpoints form an antichain because every endpoint has edit rank $`R`$.
Their downward closure is precisely the set of shortest prefixes. Each
retained edge adds one edit and is a cover in this lower ideal. This
distinction matters with removals, which point down in the original
profile poset. Loss itself is not upward closed in that poset. A single
incumbent ballot takes a height-zero profile back to height one.

## A probability law on the edit ideal

Choose uniformly from the seven shortest addition sequences. The endpoint
with BCA and CBA has probability 2/7. The probability of at least one CBA
is 5/7. Three endpoints contain CBA, with path counts 2, 1 and 2.
This illustrative law on paths is separate from random assignment of turns.

For a mass function $`f`$ on a finite lower ideal of edit counts,
$`Z(u)=\sum_{v\ge u} f(v)`$ gives the probability that the endpoint
contains all edits in $`u`$. The [implementation](../src/kemeny_dp/law_hierarchy.py)
computes this upper zeta transform by processing one coordinate at a time.
Within each coordinate, sweep from high rank to low and add the upper
value into its immediate predecessor. For any comparable pair there is
exactly one path that lowers coordinates in the prescribed order.
Every intermediate state lies in the ideal. This counts the upper mass
once, even when the two states span a diamond. Reversing the sweeps and
subtracting gives Möbius inversion.

Each transform uses **one exact arithmetic operation per cover**.
Building and hashing tuples also takes time. With $`N`$ states,
$`E`$ covers and $`d`$ coordinates, the implementation uses expected
$`O(d(N+E))`$ tuple work and $`O(N+d)`$ extra space, excluding the
bit cost of rational arithmetic. Arbitrary input with missing parents
retains the direct comparison algorithm. See
[Kaski, Kohonen and Westerbäck](https://arxiv.org/abs/1603.03889)
for the general theory of transforms using one operation per cover.

## The first loss and the final result

**Proved.** Suppose that Max may always add the original winner's reverse
and Min may always add the original winner. Let $`S_i`$ count Max moves
minus Min moves through turn $`i`$. Max can force height at most
$`R-S_i`$ at every prefix, and Min can force at least that much.
When both use these strategies, equality holds simultaneously at every
turn. Neither player needs to see the future. The same strategies solve
both of the following games for each schedule.

| Max wins if the original winner loses its unique lead | Winning condition |
|---|---|
| At the end of turn $`h`$ | $`S_h\ge R`$ |
| At least once through turn $`h`$ | $`\max_{1\le i\le h} S_i\ge R`$ |

For first loss, remove probability mass when the walk first reaches
$`R`$. The remaining mass is the probability of survival. The switching
law still needs the current bit and the count of ones. For an exogenous
law depending on the turn and that count, the forward recursion uses
$`O(h^2)`$ arithmetic operations and $`O(h)`$ live states.

**Computed.** Four turns, radius two, an initial fair assignment and
[the same switching laws](ADVERSARIAL_BALLOTS.md#counting-ones) give

| Rule | First on turn 2 | First on turn 4 | Ever by turn 4 | Lost at turn 4 | Recovered by turn 4 |
|---|---:|---:|---:|---:|---:|
| Bajaj | 0 | 1/6 | 1/6 | 1/6 | 0 |
| Kjos-Hanssen | 1/8 | 15/128 | 31/128 | 247/1152 | 1/36 |
| Independent fair | 1/4 | 1/8 | 3/8 | 5/16 | 1/16 |

Recovery means the original ranking lost its lead earlier and finishes
as the sole winner under the two stated strategies. With Kjos-Hanssen's
rule, the early loss can occur on two consecutive Max turns. With
Bajaj's rule the first switch is certain.

The [first-passage asymptotics](FIRST_PASSAGE.md) compare the rate
at which the probability of ever losing tends to one. At radius two
with a fair start, Bajaj has the higher cumulative loss probability
on turns 14 through 319. Kjos-Hanssen pulls ahead on
[turn 320 and stays ahead](LAST_CROSSOVER.md).

```python
from fractions import Fraction
from kemeny_dp import SwitchingTurns, kjos_hanssen_switch

turns = SwitchingTurns(kjos_hanssen_switch)
hits = turns.first_loss_distribution(turns=4, radius=2)
assert hits == {2: Fraction(1, 8), 4: Fraction(15, 128)}
assert sum(hits.values()) == Fraction(31, 128)
```

Run [`python scripts/run_hasse_paths.py`](../scripts/run_hasse_paths.py)
to regenerate the diagram and [exact results](../results/hasse_paths.json).
It checks the four-turn stopping values against full backward induction
over legal ballot covers. These paths and probabilities describe the
input ballots and may reveal private information.
