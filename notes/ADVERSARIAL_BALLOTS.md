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
suite enumerates all switching paths through eight turns and independently
enumerates rankings on a restricted game. The formulas require the stated
unrestricted rules.
Neither these strategies nor the exact costs are private releases.
