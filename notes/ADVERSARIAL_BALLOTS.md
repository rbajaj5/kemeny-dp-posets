# Adversarial ballots and alternating computation

Start with one voter who ranks **ABC**. Max wants the final Kemeny cost
to be large. Min wants it to be small. Each player adds a complete ballot
after observing every previous move.

| Order | Information available to Max | Optimal final cost |
|---|---|---:|
| Max, Max, Min | Both attacks precede the reply | 4 |
| Max, Min, Max | The second attack can depend on the reply | 6 |

**Proof.** In the first game Min can add a current optimum, leaving the
cost unchanged. Any three ballots have optimum at most 4 because the costs
of any ranking and its reverse sum to 9. Max reaches 4 with BCA and CAB.
These create a majority cycle. Following all three majority edges is
impossible, and ABC violates just one, giving cost 4.

In the second game Max opens with CBA. If Min adds any ranking, Max adds
its reverse. Each opposite pair contributes exactly 3 to every ranking.
Thus all six rankings tie at cost 6, also the upper bound by averaging
a ranking and its reverse. The [recorded replies](../results/ballot_games.json)
show how Max plays against all six moves.

## What alternates

For a profile `P`, let `C_P(s)` be the sum of Kendall distances from ranking
`s` to the ballots. Write `f(P) = min_s C_P(s)`. The one-move increase is
at least `t` exactly when

```text
exists ballot b, for every ranking s,
    C_P(s) + d(b,s) >= f(P) + t.
```

One can avoid putting the optimum on the right side by guessing one more
ranking `u` alongside `b` and substituting `C_P(u)` for `f(P)`. An optimum
works when the inequality is feasible, and any other choice only raises
the target. For a decrease of at least `t`, guess a present ballot `b`
and ranking `u`, then check `C_(P-b)(u) + t <= C_P(s)` for every `s`.
These are existential–universal decision procedures with polynomial-time
checks on explicit ballots. They give an upper bound in the second
existential level of the polynomial hierarchy. Hardness is open here.

In the adaptive example the threshold question for an absolute cost `T` is

```text
exists b1, for every b2, exists b3, for every s,
    C_(P+b1+b2+b3)(s) >= T.
```

Moving the choice of `b3` before `b2` removes the ability to respond.
The two schedules disagree at `T = 5`. The final universal check accounts
for the best ranking after play. It is distinct from Min's ballot choice.

[Chandra, Kozen and Stockmeyer](https://research.ibm.com/publications/alternation)
give the alternating computation model. A polynomial-length explicit game
admits a polynomial-space depth-first decision procedure, storing one
history at a time. [Hemaspaandra, Hemaspaandra and Rothe](https://arxiv.org/abs/1310.6997)
study online election manipulation with past votes visible. Our payoffs
refer to the cost and uniqueness of a complete Kemeny ranking. We make no
completeness or priority claim.

## Unrestricted alternating play

**Proved.** Suppose every turn admits every ranking, ballots can repeat,
Max starts, the players strictly alternate, and the payoff is evaluated
only at the end. Let `D = choose(m,2)` and let

```text
A(P) = max_b ( f(P+b) - f(P) ).
```

For the final score under optimal play after `h` turns,

```text
V_0(P) = f(P)
V_h(P) = f(P) + A(P) + floor((h-1)/2) D     for h >= 1.
```

**Lower bound.** Max starts with a ballot attaining `A(P)`, then reverses
each Min move whenever a reply remains. Each completed pair adds `D` to
every score. An unpaired final Min move cannot lower the optimum.

**Upper bound.** Min reverses every Max move before the last Max turn.
This adds the same constant to all scores, preserving the original
one-ballot increase `A(P)`. The last Max move gains at most that amount.
If Min has a final turn, playing a current optimum keeps the cost fixed.
The bounds coincide. Once `exact_score_sensitivity` has computed `A(P)`,
`alternating_value(h)` needs no game search.

## Protecting a unique ranking

**Proved.** Suppose there are at least two candidates and the initial
optimum `s` is unique. All ballots are available. Let `R(P)` be the
[distance to loss of uniqueness](RESULTS.md). Give Max one point if
`s` is tied or displaced at the end. A temporary tie earns nothing.
For **any** turn order with `a` moves by Max and `b` moves by Min, the
value under optimal play is

```text
1 if a - b >= R(P), otherwise 0.
```

**Proof.** For a competitor `u` write `g(u) = C_P(u) - C_P(s)` and
`d = d_K(s,u)`. One ballot changes that gap by at most `d` in either
direction. Min can always add `s`, increasing every competitor's gap by
its own distance. Thus the final gap is at least `g(u) - (a-b)d` for
every competitor. All these lower bounds are positive if
`a-b < min_u ceil(g(u)/d_K(s,u)) = R(P)`.

Conversely, Max can repeat a competitor attaining the minimum, lowering
its gap by exactly `d` each time. Even the best defense leaves this
particular gap at most `g(u) - (a-b)d`. It is nonpositive when
`a-b >= R(P)`. Both strategies work without knowing future turns.
For strict alternation starting with Max this reduces to odd `h` and
`R(P) = 1`. Move order matters for the score example above, whereas the
terminal uniqueness payoff depends only on the balance.

An alternative attack is to add the reverse of the original winner.
This reduces every normalized gap by one. The
[Hasse path argument](HASSE_PATHS.md) tracks that winner after a loss
and handles both terminal outcomes and the first time the lead is lost.

## Random turns and a switching rule

Ravi Andrew Bajaj's [2015 post on potential theory](https://rabajaj.wordpress.com/2015/05/05/discrete-stochastic-processes-2-potential-theory/)
mentions random-turn tug-of-war. We borrow the coin deciding **who acts**
from [Peres, Schramm, Sheffield and Wilson](https://arxiv.org/abs/math/0605002).
Our horizon is finite and every move adds a ballot. No limiting PDE
result is needed.

**Proved.** A fair turn has value half the sum of the largest and smallest
child values. If `c` fair turns supplement `a` fixed Max turns and `b`
fixed Min turns, let `J` count the tosses won by Max. The two strategies
above work for every realization, so the exact loss probability is

```text
Pr[a - b + 2J - c >= R(P)],    J ~ Binomial(c, 1/2).
```

For a different turn law, use the switching schedule proposed in
[Bajaj's 2014 MathOverflow question](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness).
The binary sequence now specifies the player to act. Start with a fair
choice. After turn `i` switch players independently with probability
`q_i = (i+1)/(2i)`. This is a time-dependent Markov chain. A fair start
and the same transition rule for both players make the path law symmetric
under exchanging Max and Min. Binary switching and existential–universal
computation play different roles here.

For current balance `z` and last player `x` in `{+1,-1}`, send mass
`1-q_i` times the state probability to `(z+x,x)` and the remaining mass
to `(z-x,-x)`. This is the law of total probability conditioned on the
last player. [The implementation](../src/kemeny_dp/ballot_game.py) uses
exact fractions, O(h²) arithmetic operations and O(h) live states for
`h` turns. Sum the final masses at balances at least `R(P)`.

For the five ballots ABC, ABC, ABC, BCA, CAB the radius is two.
With four turns the terminal loss probabilities are

| Turn rule | Switch probabilities | Loss probability |
|---|---|---:|
| Strict alternation | 1, 1, 1 | 0 |
| Time-dependent switching | 1, 3/4, 2/3 | 1/6 |
| Independent fair turns | 1/2, 1/2, 1/2 | 5/16 |

The first two turns in the middle row cancel. Max must get both remaining
turns, with probability `(1/2)(1-2/3) = 1/6`. With independent turns
Max needs at least three of four tosses, giving `(4+1)/16`.

## Counting ones

[Bjørn Kjos-Hanssen's answer on MathOverflow](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness#191373)
uses the number of ones seen so far. We follow his example with the first
bit fixed at 1. Given the current bit and the count `k` including that bit,
flip the bit with conditional probability

```math
p_k = \frac12\left(1+\frac1{k+1}\right)=\frac{k+2}{2(k+1)}.
```

For example, after 10 the probability of changing players is still 3/4.
After 11 it is 2/3. Ballots have no effect on these probabilities.
The answer supplies the switching law. The game calculations below
are applications of that law.

### Four turns and a radius of two

**Proved.** The optimal unrestricted strategies for losing or preserving
uniqueness still work for every turn history. Only the distribution of the
turn balance changes. Write `K_h` for the count of ones after `h` turns.
The attacker's excess is `2 K_h - h` if Max gets bit 1, and its negative
if Min gets bit 1. To treat both players symmetrically we also consider
one public fair draw assigning bit 1 before play, as suggested by the
discussion of symmetry under the answer. The assignment lasts all game.

With the same five ballots as above, Max needs at least three of four
turns to tie or displace ABC. Multiplying conditional probabilities gives
the successful paths.

| Bit 1 belongs to | Winning bit strings | Loss probability |
|---|---|---:|
| Max | 1011, 1101, 1110, 1111 | 3/16 + 1/9 + 5/96 + 1/32 = 55/144 |
| Min | 1000 | (3/4)(1/4)(1/4) = 3/64 |
| Fair draw once | Average of the two cases | 247/1152 |

Randomizing only the initial bit while continuing to count Max turns
produces a different game. A first bit of 0 gives `p_0 = 1` and forces
the next bit to be 1. In that branch only 0111 succeeds, with conditional
probability `(1/4)(1/3) = 1/12`. The overall loss probability would be
`(55/144 + 1/12)/2 = 67/288`. A fair assignment of labels instead preserves
the entire path law under exchanging players.

**Computational.** Under the fair assignment, neither switching rule
consistently gives Max a higher chance of success. The comparison changes
between eight and ten turns. Entries below are rounded from
[exact rational calculations](../results/ballot_games.json).

| Turns | Bajaj | Kjos-Hanssen | Independent fair turns |
|---:|---:|---:|---:|
| 4 | 16.67% | 21.44% | 31.25% |
| 8 | 30.63% | 30.92% | 36.33% |
| 10 | 33.52% | 33.43% | 37.70% |
| 20 | 39.57% | 39.26% | 41.19% |

### What changes when the payoff is the score?

**Computational.** Return to one initial ABC ballot and three additional
turns. All six rankings are legal. Players observe who has control now
and the past history. They choose the current ballot before learning the
next bit.

| Rule | Expected optimal cost with a fair assignment |
|---|---:|
| Bajaj | 9/2 |
| Kjos-Hanssen | 33/8 |
| Independent fair turns | 15/4 |

For Kjos-Hanssen, Max opens with CBA when given bit 1, obtaining 79/16
in expectation. If Min gets bit 1, Min opens with ABC and the value is
53/16. The fair average is 33/8. Announcing the entire schedule before
play would give 101/24. This difference is why the solver computes the
conditional expected value **for each ballot before taking the maximum
or minimum**. Its state includes the added multiset, current bit, count
of ones and assignment. The terminal solver uses subset DP as before.

```python
from fractions import Fraction
from itertools import permutations
from kemeny_dp import SwitchingTurns, kjos_hanssen_switch

turns = SwitchingTurns(kjos_hanssen_switch, one_player="random")
law = turns.balance_distribution(4)
assert sum(p for z, p in law.items() if z >= 2) == Fraction(247, 1152)

menu = tuple(permutations(range(3)))
assert turns.game_value([(0, 1, 2)], [menu] * 3) == Fraction(33, 8)
```

### Long games

The [convergence comparison](CONVERGENCE_RATES.md) separates the chance
that the next turn changes hands from the probability of losing the lead.
With a fair start and radius two, both loss probabilities approach one half
at the same inverse-square-root rate. The first logarithmic correction
is smaller for Bajaj's rule.

**Proved.** For any fixed positive uniqueness radius, the probability
that the incumbent is tied or displaced at the end tends to **one half**
under Kjos-Hanssen's rule, for either assignment. This is a terminal
event. The [first-loss distribution](HASSE_PATHS.md#the-first-loss-and-the-final-result)
counts temporary losses as well. Its cumulative probability
[converges to one](FIRST_PASSAGE.md) under either switching rule.

Let `G_k` count zeros between the k-th and (k+1)-st ones. During that
gap the count stays at k. With fresh independent draws, successive gaps
are independent because each starts at a new one with a known count.
Write `p = (k + 2) / (2k + 2)` for the chance of switching and `r = 1 − p`
for the chance of repeating.

| Quantity for gap number k | Exact value |
|---|---:|
| Probability of no intervening zeros | r |
| Probability of exactly j zeros, for j ≥ 1 | p² r<sup>j−1</sup> |
| Mean number of zeros | 1 |
| Variance of the number of zeros | 2k / (k + 2) |

Indeed, conditional on moving to zero, the number of zeros has a
geometric distribution with success probability `p_k` on the positive
integers. The time of the n-th one is `T_n = n + sum_{k<n} G_k`, with
mean `2n-1` and variance asymptotic to `2n`. Since every `p_k >= 1/2`,
the third absolute centered moments are uniformly bounded. The
[central limit theorem for independent variables](https://people.math.harvard.edu/~knill/teaching/math464_1997/math464-565_1997.pdf#page=39)
therefore gives a standard normal limit for the centered and standardized
arrival time.

For Max assigned 1 the loss event is `T_n <= h` at
`n = ceil((h+R)/2)`. For Max assigned 0 it is `T_n > h` at
`n = floor((h-R)/2)+1`. Both standardized cutoffs tend to zero for
fixed radius R. More generally if `R / sqrt(h)` tends to a finite
nonnegative number `a`, both probabilities tend to `1 - Phi(a)`, where
`Phi` is the standard normal distribution function.

## Restricted menus and verification

[`solve_ballot_game`](../src/kemeny_dp/ballot_game.py) supports different
menus on each turn and consecutive moves by one player. Its deterministic
backward induction takes a maximum at existential turns and a minimum at
universal turns. At each terminal multiset, subset dynamic programming
returns the minimum score, a minimizing ranking and the number of minimizers.
At a fixed depth the remaining menus are fixed, so histories with the same
added multiset share one continuation. The returned object retains every
legal reply for inspection. This can take exponential time and space.

```python
from kemeny_dp import solve_ballot_game

abc, cba = (0, 1, 2), (2, 1, 0)
attack = ("max", [cba])
defend = ("min", [abc, cba])
game = solve_ballot_game([abc], [attack, defend], objective="break_uniqueness")
assert game.value == 0
assert game.after(cba).move == abc
assert game.after(cba).after(cba).value == 1
```

**Computational.** Run `python scripts/run_ballot_games.py` to compare
backward induction with the two unrestricted formulas on all 209 nonempty
three-candidate profiles through four ballots. For horizons zero through
four this gives 1,045 score checks, 630 deterministic uniqueness checks
and 630 independent fair-turn checks on the 126 unique profiles. The test
suite enumerates Bajaj paths through eight turns, Kjos-Hanssen paths
through seven, and rankings on a restricted game. The formulas require the stated
unrestricted rules.
Neither these strategies nor the exact costs are private releases.
