# Kemeny DP Posets

**Ravi Andrew Bajaj and Alexander Burns** · [Paper](paper/PAPER.md) · [Proofs](notes/RESULTS.md) · [Adversarial games](notes/ADVERSARIAL_BALLOTS.md) · [Results](results/) · [Citation](CITATION.cff) · [Echo architecture](echo-review/README.md)

How many ballots would it take to change the consensus? A **Kemeny ranking**
minimizes the total number of pairwise disagreements with the voters.
This Python package computes that ranking, finds the smallest change that
breaks its uniqueness, and measures how much one ballot can change its score.

The differential privacy model treats adding or removing one ballot as a
single change. The ranking solver uses dynamic programming over candidate
subsets to find a competitor and the ballots needed to make it catch up.

## Try five ballots

From this checkout, install with `python -m pip install -e .`. Python 3.10+
is required. There are no third-party runtime dependencies.

```python
from kemeny_dp import exact_kemeny_stability_subset_dp, exact_kemeny_subset_dp

abc, bca, cab = (0, 1, 2), (1, 2, 0), (2, 0, 1)
votes = [abc, abc, abc, bca, cab]
cert = exact_kemeny_stability_subset_dp(votes)
assert cert.solution.selected_ranking == abc
assert cert.solution.optimum_cost == 4
assert cert.uniqueness_radius == 2
assert cert.destabilizing_ranking == bca

after = exact_kemeny_subset_dp(votes + [bca] * cert.added_witness_copies)
assert (after.optimum_cost, after.optimum_count) == (8, 2)
```

ABC wins outright. The runner-up ACB costs 7 and needs three copies to
catch ABC. BCA costs 8, yet each new BCA ballot closes the gap by two.
**Two BCA ballots force a tie.** The [subset DP audit](results/subset_dp_certificates.json)
finds 84 such cases among 3,002 three-candidate profiles through eight ballots.

## Which paths break the lead?

Read the Hasse diagram upward from the five ballots. Each line adds one
ballot and lowers ABC's remaining distance to loss by one. The seven
shortest sequences reach five tied profiles. Adding BCA then CBA, for
example, reaches the same profile as adding CBA then BCA.

![Seven shortest sequences of additions lead to five ties](artifacts/hasse_loss_paths.svg)

Allowing removals gives **14 shortest paths to nine profiles**. The
[path solver and proof](notes/HASSE_PATHS.md) show how to count the
orders of edits, recover the endpoint distribution by Möbius inversion
and compute the distance back to a unique lead.

### What if the starting voters agree?

With two identical ABC ballots, two additions create a tie exactly when
both reverse AB or both reverse BC. That happens in **17 of 36** ordered
pairs. With six candidates, **427,479 of 518,400** ordered pairs tie the
original ranking. The [counting proof](notes/UNANIMOUS_PATHS.md) works
for any number of identical starting ballots and counts distinct final
profiles separately.

```python
from kemeny_dp import unanimous_loss_counts

loss = unanimous_loss_counts(candidate_count=6, copies=2)
assert (loss.path_count, loss.endpoint_count) == (427_479, 214_099)
```

### How does Echo run a research task?

The [Echo architecture review](echo-review/README.md) follows the research
agent through autonomous turns, delegation, memory and a restart after a
code change. It includes a [12-page report](echo-review/Echo-System-Review.pdf)
and an [interactive source atlas (ZIP)](https://github.com/rbajaj5/kemeny-dp-posets/raw/refs/heads/main/echo-review/Echo-Source-Atlas.zip).
Unzip the atlas and open the HTML file in a browser to explore the code.

The following SAT examples examine research produced with Echo.
[Replay the archive and language checks](echo-review/REPRODUCE.md).

**Why can an easy tie test produce 262,144 clauses?** We encoded the
same question for 19 candidates and ran the elimination order from
[PolySatElim v0.3.0](https://zenodo.org/records/25848114). Reordering
the same 54 input clauses changed the peak from 54 to 262,144 in
exactly 124 rounds either way.

[Lean proves the general case with zero axiom dependencies](lean/polysat/Counterexample.lean). For
a ranking with $`k\ge1`$ adjacent pairs, the chain-first order reaches
exactly $`2^k`$ distinct clauses after $`3k-2`$ rounds. The next round charges
for that entire list. No polynomial in the original clause and literal
count bounds this procedure's `sweepFuel`.
[Read the argument](notes/POLYSAT_AUDIT.md) ·
[Replay the proof](notes/POLYSAT_AUDIT.md#lean-4350) ·
[Check the axioms](results/polysat_lean.txt) ·
[Recovered NatPrelude](notes/POLYSAT_AUDIT.md#where-the-missing-file-was-found)

**Can the residual-clause table answer SAT on its own?** The formulas
`x AND y` and `x AND NOT x` give identical tables. One is satisfiable.
The other is inconsistent. Our [follow-up audit](notes/RESIDUAL_CLAUSE_AUDIT.md)
proves in Lean that the trace captures exactly the summary count and
shows where the checker reads the clauses and the candidate assignment.

## Who gets to move?

Max adds ballots to disrupt the result. Min adds ballots to defend it.
With all rankings available, Max can break uniqueness at the end precisely
when Max has at least `cert.uniqueness_radius` more moves than Min.

For the same five votes and four additional turns, the chance that ABC
loses its unique lead under optimal play depends on how turns are assigned.

| Rule | Probability of changing players | Chance of losing the unique lead |
|---|---|---:|
| Strict alternation | 1, 1, 1 | 0 |
| [Bajaj](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness) | 1, 3/4, 2/3 | 1/6 |
| [Kjos-Hanssen](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness#191373) | `(k+2)/(2k+2)` after `k` ones | 247/1152 |
| Independent fair turns | 1/2, 1/2, 1/2 | 5/16 |

Kjos-Hanssen's example starts with bit 1. The table assigns that bit to
one player by a single fair draw. Fixing it to Max gives 55/144 and fixing
it to Min gives 3/64. The [switching analysis](notes/ADVERSARIAL_BALLOTS.md#counting-ones)
explains why the difference fades and how to compute the score when
future moves are unknown.

**Can ABC lose the lead and recover?** Under Kjos-Hanssen's rule, the
chance of a loss at any point through turn four is 31/128. ABC regains
its sole lead by the end with probability 1/36 overall. See the
[first-loss calculation](notes/HASSE_PATHS.md#the-first-loss-and-the-final-result).

**How fast does the chance of ever losing approach one?** With a fair
opening draw, the chance of getting through all $`h`$ turns without a
loss decays like $`1/\sqrt h`$ under either rule. At radius two the
leading multiplier is about 1.52602 for Bajaj and 1.51441 for Kjos-Hanssen.
The [first-passage proof](notes/FIRST_PASSAGE.md) shows why the eventual
ordering reverses at radius one and how the starting player matters.

**Turn 320 is the last crossover** for the five-ballot example with
a fair start. The probability of losing the lead at least once is
higher under Kjos-Hanssen on turns 2–13, under Bajaj on turns 14–319
and under Kjos-Hanssen on every turn from 320 onward. The
[proof](notes/LAST_CROSSOVER.md) combines a finite calculation with a
bound that holds for every later turn.

**How does the last crossover depend on the radius?** With the same
fair start, radius one has none. At every radius $`R\ge2`$ there
are [exactly two reversals](notes/EFFECTIVE_CROSSOVERS.md). The
[exact calculation](notes/RADIUS_CROSSOVERS.md) gives last turns
493, 858 and 1,419 at radii three, four and five, and 72,574 at
radius 20. As $`R`$ grows, the [last crossover](notes/CROSSOVER_ASYMPTOTICS.md)
is asymptotic to $`3R^3\log R`$.

**Which rule gives the higher chance of ever losing the lead?**
Kjos-Hanssen first, then Bajaj, then Kjos-Hanssen again. Equalities
are skipped. The [computer-assisted proof](notes/EFFECTIVE_CROSSOVERS.md)
covers every integer $`R\ge2`$ with a uniform bound from 821 and
finite checks below it. The [first change](notes/CROSSOVER_EARLY.md)
occurs at $`R+(2+o(1))R\log\log R/\log R`$ as $`R`$ grows.

**How fast does the chance of losing at the end approach one half?**
With a fair opening draw and radius two, the shortfall for either rule
is asymptotic to
$`1/\sqrt{2\pi h}`$ on even turns and twice that on odd turns. The
[convergence proof](notes/CONVERGENCE_RATES.md) compares the next terms
and explains why the order can reverse in short games.

Move order can change the **score** even with the same number of moves.
Start with one ABC voter. Compare two attacks made in advance with an
attack that can adapt to the defense.

```python
from itertools import permutations
from kemeny_dp import solve_ballot_game

menu = tuple(permutations(range(3)))
attack, defend = ("max", menu), ("min", menu)
start = [(0, 1, 2)]
fixed = solve_ballot_game(start, [attack, attack, defend])
adaptive = solve_ballot_game(start, [attack, defend, attack])
assert (fixed.value, adaptive.value) == (4, 6)

# After the opening CBA, Max can reverse any ballot Min plays.
for reply in menu:
    assert adaptive.after(adaptive.move).after(reply).move == reply[::-1]
```

See the [proofs and game rules](notes/ADVERSARIAL_BALLOTS.md) and the
[complete replies](results/ballot_games.json). The solver accepts restricted
menus, fair coin turns and a separate `break_uniqueness` objective.

## Sensitivity and privacy

For the scalar optimum, write `D = m(m-1)/2` for the Kendall diameter.
A neighbor always attains the global sensitivity, giving the exact formula

```math
SS_\beta(P) = \max\{LS(P), D e^{-\beta}\}.
```

```python
from kemeny_dp import exact_score_sensitivity

cycle = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
score = exact_score_sensitivity(cycle)
assert (score.max_addition, score.max_removal) == (1, 2)
assert round(score.smooth_sensitivity(beta=0.1), 6) == 2.714512
```

The [score solver](notes/RESULTS.md#5-exact-smooth-sensitivity-of-the-scalar-optimal-score)
enumerates rankings and avoids a table of all pairwise distances. It still
requires factorial space. The stability certificate uses exponential subset
DP. The general game solver retains all reachable states for replay.

**Privacy boundary.** Scores, strategies and certificates reveal information
about the ballots. The [mechanisms](src/kemeny_dp/mechanisms.py) are research
simulations with floating-point arithmetic. Only `ScalarRelease.released_value`
models a noisy output. The full record includes the exact score.

## Core results

For a unique optimum `s`, write `gap(t) = cost(t) - cost(s)`. The shortest
add/remove path to loss of uniqueness and the smooth upper bound for a
deterministic ranking selector are

```math
R(P)=\min_{t\ne s}\left\lceil\frac{\mathrm{gap}(t)}{d_K(s,t)}\right\rceil,
\qquad B_\beta(P)=D e^{-\beta\max(R(P)-1,0)}.
```

Set `R=0` on ties. For three voters and at least two candidates, the radius
of a unique optimum is 3 under unanimity and 1 otherwise. For empirical
laws, the [breakdown comparison](notes/BREAKDOWN_COMPARISON.md) relates the
integer radius to the zero-plus contamination threshold under half-L1
total variation and explains when the bound is strict.

## When does a ranking need a majority?

CAB, ABC and BAC are the only allowed ballots in this example. Both
alternatives to CAB put A before C. Since C and A are adjacent in CAB,
the number of CAB votes determines both its win and its stability.

```python
from kemeny_dp import majority_certificate, exact_kemeny_stability_subset_dp_counts

cab, abc, bac = (2, 0, 1), (0, 1, 2), (1, 0, 2)
counts = {cab: 6, abc: 2, bac: 1}
assert majority_certificate(cab, counts).reversed_pair == (2, 0)
assert exact_kemeny_stability_subset_dp_counts(counts).uniqueness_radius == 3
```

The [adjacent-pair criterion](notes/PANEL_DEPENDENCE.md) characterizes
when this works. If the test fails, it constructs a profile where the
target wins without a majority, with a sharp worst-case size bound.

In the [nine-ballot calculation](results/panel_dependence.json), sampling
individual ballots independently gives CAB an 85.52% chance of winning.
Sampling whole rows gives 100%. Giving two identical columns one combined
vote and sampling individual ballots gives 50%. The [simulation](results/panel_simulation.json)
uses count histograms to represent ten trillion panels.

## Reproduce the checks

```bash
python -m unittest discover -s tests -v
python scripts/run_hasse_paths.py
python scripts/run_ballot_games.py
python scripts/run_convergence.py
python scripts/run_first_passage.py
python scripts/prove_last_crossover.py
python scripts/radius_crossovers.py 3
python scripts/crossover_witnesses.py
python scripts/run_experiments.py
python scripts/run_subset_dp_certificates.py
python scripts/run_panel_dependence.py
python scripts/run_polysat_audit.py --check
```

The [provenance ledger](PROVENANCE.md) separates proofs, finite computations
and open questions. Bibliographic novelty remains unconfirmed.
See the [literature map](notes/LITERATURE.md) and [roadmap](ROADMAP.md).

<details>
<summary>Applications and supporting experiments</summary>

- [Three-voter aggregation](notes/THREE_VOTER_APPLICATIONS.md), [sample and aggregate](notes/SAMPLE_AGGREGATE_AUDIT.md), [random projections](notes/JL_CONSTRUCTION_ASSESSMENT.md) and [market design](notes/MARKET_MICROSTRUCTURE.md)
- [Hex and Y](notes/HEX_Y.md), [majority circuits](notes/KAN_HEX_ASSESSMENT.md), [coordination](notes/OVERCOOKEDV2_BENCHMARK_ASSESSMENT.md) and [game oracles](notes/ALPHAZERO_ORACLE_ASSESSMENT.md)
- [Profile laws](notes/LOOP_EQUATIONS_ASSESSMENT.md), [diagram interpretation](notes/PICTURE_LANGUAGE.md) and [structural residuals](notes/PIKS_SOURCE_ASSESSMENT.md)
- [Governance](notes/AI_RISK_GOVERNANCE.md), [topology](notes/TUFT_SOURCE_ASSESSMENT.md) and [zero-mass scaling](notes/ZERO_MASS_SOURCE_ASSESSMENT.md)

```bash
python scripts/run_three_voter_applications.py
python scripts/run_breakdown_comparison.py
python scripts/run_sample_aggregate_audit.py
python scripts/run_market_microstructure.py
python scripts/run_hex_y.py --exhaustive-max 6
python scripts/run_profile_law_hierarchy.py
python scripts/run_coordination_audit.py
python scripts/run_oracle_consistency_audit.py
python scripts/run_zero_mass_scaling_audit.py
python scripts/run_jl_construction_audit.py
python scripts/generate_hasse.py
python scripts/generate_hex_hasse.py
```

</details>

<details>
<summary>Selected sources</summary>

- [Dwork, *Differential Privacy: A Survey of Results* (2008)](https://www.microsoft.com/en-us/research/wp-content/uploads/2008/04/dwork_tamc.pdf)
- [Nissim, Raskhodnikova, and Smith, *Smooth Sensitivity and Sampling in Private Data Analysis* (2007)](https://people.csail.mit.edu/asmith/PS/stoc321-nissim.pdf)
- [Hay, Elagina, and Miklau, *Differentially Private Rank Aggregation* (2017)](https://people.cs.umass.edu/~miklau/assets/pubs/dp/hay17differentially.pdf)
- [Alabi et al., *Private Rank Aggregation in Central and Local Models* (2022)](https://arxiv.org/abs/2112.14652)
- [Hillebrand et al., *Improved Differentially Private Algorithms for Rank Aggregation* (2026)](https://arxiv.org/abs/2511.11319)
- [Peters, *Kemeny Rank Aggregation is NP-Hard for Three Voters* (2026)](https://arxiv.org/abs/2607.25540)
- [De et al., *Parameterized Aspects of Distinct Kemeny Rank Aggregation* (2023)](https://arxiv.org/abs/2309.03517)
- [Goibert et al., *Robust Consensus in Ranking Data Analysis* (2023)](https://proceedings.mlr.press/v202/goibert23a.html)
- [Carroll, *Informationally Robust Trade and Limits to Contagion* (2016)](http://individual.utoronto.ca/carroll/robustlemons.pdf)
- [Karlin and Peres, *Game Theory, Alive*](https://math.uchicago.edu/~shmuel/Modeling/Peres%20and%20Wilson%2C%20Game%20Theory%20Alive.pdf)
- [Hou et al., *Kolmogorov-Arnold Networks: A Critical Assessment*](https://arxiv.org/abs/2407.11075)
- [Critch and Tsimerman, *A Taxonomy of Omnicidal Futures Involving Artificial Intelligence*](https://arxiv.org/abs/2507.09369)
- [Jaffe and Liu, *A Mathematical Picture Language Program*](https://doi.org/10.1073/pnas.1710707114)
- [Bourgade and Huang, *Loop Equations Characterize Random Matrix Statistics*](https://arxiv.org/abs/2607.07617)
- [Gessler et al., *OvercookedV2: Rethinking Overcooked for Zero-Shot Coordination*](https://arxiv.org/abs/2503.17821)
- [Kong, Ram, and Yu, *AlphaZero in Sparsely Rewarded Games: Limits and Auxiliary Supervision*](https://arxiv.org/abs/2607.08984)
- [Bona-Pellissier et al., *PIKS: Universal Physics-Informed Kernel Methods*](https://arxiv.org/abs/2607.27062)
- [Li and Xia, *A counterexample to the zero-mass conjecture*](https://arxiv.org/abs/2607.26549)
- [Li, *Simple, unified analysis of Johnson-Lindenstrauss with applications*](https://arxiv.org/abs/2402.10232)

</details>

## Authorship and assistance

See [AUTHORS.md](AUTHORS.md) for authorship, correspondence and the role
of OpenAI Codex in computational and editorial assistance.
