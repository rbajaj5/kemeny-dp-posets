# Cover-Graph Stability and Smooth Sensitivity for Kemeny Aggregation

## Status

This is an executable research note. Claims marked **Proved** have proofs below
and are checked exhaustively for every profile of up to four ballots over three
candidates. The positioning against prior literature is not a claim of novelty.
The integer stability radius and the zero-plus breakdown function are now
compared exactly under standard half-`L1` total variation; novelty remains
unconfirmed.

## 1. The profile poset

Fix `m` candidates and let `S_m` be the set of all rankings. A profile is a
finite multiset of rankings, equivalently a vector

```text
x in N^(m!).
```

Order profiles componentwise. Profile `y` covers `x` exactly when

```text
y = x + e_pi
```

for one ranking `pi`. The undirected Hasse graph is therefore exactly the
add/remove-one-ballot adjacency graph used by unbounded differential privacy.
Its path metric is

```text
d_H(x, y) = ||x - y||_1.
```

This makes the slide deck's covering-relation viewpoint operational: local
sensitivity lives on Hasse edges, while smooth sensitivity discounts entire
Hasse shells.

**Proved.** The statements follow directly from the componentwise order on
`N^(m!)`: each cover changes one coordinate by one, and any path between two
count vectors must perform at least their L1 difference in unit coordinate
changes. That lower bound is attained by deleting surplus counts and adding
deficient counts.

## 2. Baseline sensitivity

Let `d` be Kendall distance and

```text
D = choose(m, 2)
C_x(sigma) = sum_pi x_pi d(pi, sigma)
OPT(x) = min_sigma C_x(sigma).
```

**Proved.** For a fixed output ranking `sigma`, `C_x(sigma)` has global
sensitivity `D`. The scalar `OPT(x)` also has global sensitivity at most `D`.

**Proof.** Adding or removing one ballot changes a fixed score by a value in
`[0,D]`. If every function in a family is `D`-Lipschitz, their pointwise
minimum is also `D`-Lipschitz.

The bound is tight. For example, adding the reverse of the sole unanimous
ranking to a one-ballot profile changes `OPT` from `0` to `D`.

### Exact local sensitivity from one score landscape

Let

```text
g_x(sigma) = C_x(sigma) - OPT(x).
```

**Proved.** The change caused by adding ballot `rho` is exactly

```text
OPT(x + e_rho) - OPT(x)
  = min_sigma [g_x(sigma) + d(rho, sigma)].
```

For an existing ballot `rho`, the change caused by its removal is exactly

```text
OPT(x) - OPT(x - e_rho)
  = max_sigma [d(rho, sigma) - g_x(sigma)].
```

Taking the maximum of these expressions over possible additions and valid
removals gives `LS_OPT(x)`. The code computes this expression and checks it
against explicit neighbor enumeration on every three-candidate profile with up
to four ballots.

**Proof.** Substitute
`C_(x+e_rho)(sigma)=C_x(sigma)+d(rho,sigma)` into the definition of `OPT` and
subtract `OPT(x)`. The removal identity follows similarly from
`C_(x-e_rho)(sigma)=C_x(sigma)-d(rho,sigma)`.

## 3. Exact Hasse distance to loss of a unique Kemeny optimum

Assume `sigma` is the unique Kemeny optimum at profile `x`. For every
competitor `tau != sigma`, define

```text
gap_x(tau) = C_x(tau) - C_x(sigma) > 0.
```

### Proposition (Proved)

The exact distance in the profile Hasse graph to a profile where `sigma` is no
longer uniquely optimal is

```text
R(x) = min_{tau != sigma}
       ceil(gap_x(tau) / d(sigma, tau)).
```

Set `R(x)=0` when the optimum is already non-unique.

### Proof

For one cover step that adds or removes ballot `pi`, the competitor gap changes
by

```text
+/- [d(pi, tau) - d(pi, sigma)].
```

The reverse triangle inequality bounds its magnitude by `d(sigma,tau)`.
Consequently, after `k` Hasse steps, the gap against `tau` can fall by at most
`k d(sigma,tau)`. If

```text
k < ceil(gap_x(tau) / d(sigma,tau)),
```

the gap remains positive.

The bound is attained: add `k` copies of the competitor ranking `tau`.
Every such addition reduces its gap against `sigma` by exactly
`d(sigma,tau)`. At the displayed ceiling, `tau` ties or beats `sigma`.
Taking the minimum over competitors proves the formula.

### Interpretation

This is an integer, finite-sample analogue of a breakdown radius. It is sharper
than using only the second-best score gap because competitors farther from the
optimum can close their gap faster per added ballot.

### Exact comparison with continuous contamination

Let `n=sum(x)`, `p=x/n`, and

```text
mu(x) = min_{tau != sigma}
        gap_x(tau) / (n d_K(sigma,tau)).
```

Then the preceding proposition is equivalently

```text
R(x) = ceil(n mu(x)).
```

Under the standard convention `TV(p,q)=||p-q||_1/2`, let `b_TV(p)` be the
infimum contamination needed to make `sigma` cease to be the unique Kemeny
optimum. For fixed `tau`, sort

```text
f_tau(rho) = d_K(rho,tau) - d_K(rho,sigma)
```

in decreasing order under mass `p`. Exact mass transport removes probability
from the largest coefficient levels and adds it at the minimum
`-d_K(sigma,tau)`. This gives an exact finite quantile formula, implemented
with rational arithmetic in `kemeny_dp.breakdown`.

Because `f_tau` has range at most `2d_K(sigma,tau)`,

```text
b_TV(p) >= mu(x)/2.
```

If `mu(x) <= 2p(sigma)`, moving `mu(x)/2` mass from `sigma` to its reverse
attains the bound. Therefore

```text
b_TV(p) = mu(x)/2
R(x)    = ceil(2n b_TV(p))
```

under that sufficient condition. The equality is not universal: an exact
four-candidate example has `mu/2=1/30` but `b_TV=1/20`.

At `delta -> 0+`, Goibert et al.'s Theorem 3.1 expression simplifies to
`mu(x)`. Their explicit attack has standard TV `mu(x)/2`. Their Equation (4)
uses half-`L1` TV, while Appendix C.2 treats the full `L1` difference as if it
were bounded by the same budget. The dedicated
`notes/BREAKDOWN_COMPARISON.md` proves the factor-explicit comparison and
limits any correction claim to this strict-ranking zero-plus setting.

### Distance-stratified subset-DP certificate

The exact formula appears to require all `m!` competitor scores. It can instead
be evaluated by a subset DP with an additional Kendall-distance coordinate.
Fix the selected optimum `sigma` and define

```text
F_x(d) = min_{tau: d_K(sigma, tau)=d} C_x(tau).
```

For a candidate subset `S`, let `A(S,d)` be the least partial Kemeny cost of
an ordering of `S` having `d` pair inversions relative to `sigma|S`. If `a`
is placed last, every other `b in S - {a}` precedes it. Let

```text
q(a,b) = number of ballots placing a before b
r_sigma(a,S) = number of b in S-{a} that sigma places after a.
```

Then

```text
A(S,d) = min over a in S [
    A(S-{a}, d-r_sigma(a,S))
    + sum over b in S-{a} q(a,b)
].
```

The base state is `A(empty,0)=0`, and the full-set values are exactly
`F_x(d)`. The recurrence follows by conditioning on the last candidate:
`q(a,b)` counts precisely the new disagreements, while
`r_sigma(a,S)` counts precisely the new inversions relative to `sigma`.
Induction on `|S|` proves exactness.

With `D=choose(m,2)`, precomputed transitions give `O(m D 2^m)` time and
`O(D 2^m)` numeric states plus parent pointers. Consequently:

```text
second_cost = min_{d>=1} F_x(d)
R(x) = min_{d>=1} ceil((F_x(d)-OPT(x))/d)
```

for a unique optimum. A minimizing parent-pointer path supplies a competitor
`tau`; adding `R(x)` copies of `tau` reduces its gap by
`R(x)d_K(sigma,tau)` and is therefore a constructive instability witness.
For a tied input, another optimum occurs in a positive-distance layer and the
reported radius is zero.

The distinction from the second-best score is already strict with three
candidates and five ballots:

```text
profile:       ABC, ABC, ABC, BCA, CAB
selected:      ABC with cost 4
F_x(1..3):     7, 8, 11
second-best:   ACB, gap 3, distance 1, attack radius 3
destabilizer:  BCA, gap 4, distance 2, attack radius 2
```

Thus the farther competitor has a larger raw gap but destabilizes sooner.
The executable audit checks all 3,002 three-candidate profiles of sizes one
through eight and finds 84 such strict denominator examples. It separately
checks all 2,600 four-candidate, three-voter profiles against factorial
enumeration. This algorithm and proof are established in the repository, but
their novelty relative to parameterized Kemeny algorithms is unconfirmed.

### Corollary: the three-voter radius dichotomy

**Proved.** For any metric 1-median problem on `n >= 3` input records, a unique
non-unanimous optimum has

```text
R(x) <= n - 2.
```

Choose an input record `rho` different from the optimum `sigma`. Its own term
in `C_x(rho)-C_x(sigma)` is `-d(rho,sigma)`. Each of the other `n-1` terms is
at most `d(rho,sigma)` by the triangle inequality. Thus the competitor gap for
`rho` is at most `(n-2)d(rho,sigma)`, and the exact radius formula gives the
claim.

Consequently, with exactly three voters:

- every unique non-unanimous profile has radius exactly `1`;
- every unanimous profile has radius exactly `3`; and
- a tied profile has radius `0` by definition.

This has an immediate limitation for the smooth ranking bound below: on three
voters it improves over the global diameter only at unanimous profiles.

## 4. A smooth upper bound for ranking-output sensitivity

Let `kappa(x)` be a deterministic Kemeny selector using any fixed tie-breaking
rule, and measure output changes in Kendall distance. Its global sensitivity is
at most `D`, but it can be zero on stable profiles.

For a unique profile, let `R(x)` be the radius above; for a tied profile set it
to zero. Define

```text
B_beta(x) = D exp(-beta max(R(x)-1, 0)).
```

### Proposition (Proved)

`B_beta` is a beta-smooth upper bound on the local sensitivity of `kappa`.

### Proof sketch

- If `R(x) >= 2`, every neighbor still has the same unique optimum, so local
  sensitivity is zero.
- If `R(x) <= 1`, `B_beta(x)=D`, which bounds any Kendall change.
- Within a region having the same unique optimum, `R` is distance to the
  region's complement and changes by at most one across a Hasse edge.
- An edge crossing between optimum regions has radius at most one at both
  endpoints; an edge incident to a tied profile is handled by the clipping.

Therefore the exponent changes by at most `beta` on every edge, giving

```text
B_beta(x) <= exp(beta) B_beta(y)
```

for neighboring profiles.

For exactly three voters, the proved radius dichotomy reduces this bound to
`D exp(-2 beta)` at unanimous profiles and `D` everywhere else.

This is a sensitivity result, not yet a complete discrete-output mechanism.
One path is to embed a ranking as its pairwise-preference vector, add
smoothly-calibrated vector noise, and postprocess back to a ranking. Exact
nearest-ranking postprocessing is another feedback-arc/Kemeny problem, so
efficient approximation and utility analysis remain open.

## 5. Exact smooth sensitivity of the scalar optimal score

**Proved.** For any finite profile, including ties and the empty profile,
under add/remove adjacency and for positive beta,

```text
SS_beta(x) = max_y LS_OPT(y) exp(-beta d_H(x,y))
           = max(LS_OPT(x), D exp(-beta)).
```

**Proof.** Every term away from the input is at most `D exp(-beta)`.
Choose any optimum `s` and add it to the profile. The optimal cost stays
unchanged. Adding the reverse of `s` next adds exactly `D` to every
original cost, since the two new ballots disagree on every pair. Thus
the first neighbor has local sensitivity `D`, proving equality.

### Computing all one-ballot changes

Write `A(r)` for the increase after adding `r`. By section 2 and the
identity `d(r,s) + d(reverse(r),s) = D`,

```text
A(r) = min_s [g_x(s) + d(r,s)]
OPT(x) - OPT(x - e_r) = D - A(reverse(r))   whenever x_r > 0.
```

The adjacent-swap graph on rankings has shortest-path metric equal to
Kendall distance. Each swap changes one pair, and sorting toward the
target swaps each inverted pair once. Give each vertex `s` the initial
label `g_x(s)`. Propagating these labels along unit edges in increasing
distance order finds the minimum over all starting vertices of initial
label plus path length, precisely `A(r)`. A zero-gap source reaches every
vertex within `D` steps, so capping initial labels at `D` is safe.
The code processes integer labels in buckets and ignores superseded entries.

[`exact_score_sensitivity`](../src/kemeny_dp/sensitivity.py) computes all
scores from pair counts and returns a maximizing addition and a maximizing
valid removal. For `n` ballots, computing pair counts and scores costs
`O((n + m!) m²)` time. Each of the `m!` rankings has `m-1` neighbors,
with `O(m)` tuple work per edge under standard hash-table assumptions.
Total space is `O(n m + m m!)`, including normalized ballots. The function
requires a nonempty sequence to infer the candidates. The existing
`SensitivityAnalyzer` accepts a specified space and handles empty profiles.

### Scalar release

`release_optimum_score` then instantiates the one-dimensional Laplace
calibration from Nissim, Raskhodnikova, and Smith (2007):

```text
alpha = epsilon / 2
beta  = epsilon / (2 log(2/delta))
release = OPT(x) + SS_beta(x)/alpha * Laplace(1).
```

Only `released_value` models the noisy score. The returned simulation
record also contains `exact_value` and data-dependent diagnostics.
The [game note](ADVERSARIAL_BALLOTS.md) applies the same reversal identity
to deterministic, random and adaptive ballot additions.

## 6. Where the 2026 three-voter hardness result enters

Nissim-Raskhodnikova-Smith explicitly note that medians in permutation spaces
can be NP-hard and replace the metric median in sample-and-aggregate with an
efficient center-of-attention aggregator based only on pairwise distances.
Peters (2026) sharpens the computational obstruction: exact Kemeny aggregation
is NP-hard already for three rankings.

That gives a concrete design constraint for private sample-and-aggregate:

- exact Kemeny on three or more subaggregate rankings cannot be the generic
  polynomial-time combining step unless P=NP;
- the center-of-attention aggregator remains efficient because Kendall
  distances are efficient;
- block estimators may use exact two-voter Kemeny, Borda/footrule, or a Kemeny
  approximation, followed by center-of-attention.

The repository does not yet claim a new end-to-end privacy or distributional
utility theorem for this pipeline. It now includes exact utility-side
certificates:

```text
validated random ballot blocks
  -> exact two-ballot, enumerated Kemeny, or Borda outputs
  -> certified constrained center-of-attention under Kendall distance.
```

If `r_in` is the best radius among input points and `r_all` the best radius
among all metric points for the same target count, triangle inequality gives

```text
r_all <= r_in <= 2 r_all.
```

The bound is sharp for the two rankings `ABC,BCA`: an input center has radius
two and `BAC` has radius one. The minimizing input-center **set** is equivariant
under common candidate relabeling. The lexicographically selected member is
not neutral, and cannot be made deterministically neutral on every symmetric
input while remaining a single linear ranking.

The exact audit checks 8,581 center certificates, all 612 ordered two-ballot
profiles through four candidates, and all 3,002 three-candidate profiles
through eight ballots for the Borda option. Detailed results and the discarded
invalid-ballot validation correction are in
`notes/SAMPLE_AGGREGATE_AUDIT.md`.

No privacy claim attaches to this prototype until the sampling influence and
admissible-noise steps are implemented and analyzed.

## 7. Johnson-Lindenstrauss direction

Dwork's 2008 survey uses Johnson-Lindenstrauss projection to preserve angles
for halfspace-query utility before private release. A ranking has a natural
pairwise sign-vector embedding in dimension `D`, where L1 distance corresponds
to Kendall distance.

An open direction is to project a finite candidate family of such embeddings
to lower dimension, privately estimate or select there, and postprocess to a
transitive ranking. What is currently justified:

- random projection can preserve Euclidean geometry of a fixed finite family;
- later work shows some JL transforms themselves provide DP under additional
  spectral and adjacency assumptions;
- neither fact alone proves a private, utility-preserving Kemeny mechanism.

The transitivity constraint and the mismatch between Euclidean distortion and
Kendall/L1 objectives are the main technical obstacles.

## 8. Computational observations

Run:

```bash
python scripts/run_experiments.py
```

The generated results exhaust all profiles with three candidates and zero to
four ballots. They verify the uniqueness-radius proposition by a separate BFS
oracle in the test suite and record:

- uniqueness and tie frequencies;
- exact local sensitivity of `OPT`;
- local sensitivity of the selected ranking;
- the smooth radius bound at `beta=0.7`;
- exact scalar smooth sensitivity for representative profiles.

These observations are finite checks, not asymptotic theorems.

## 9. Hex/Y Boolean-lattice extension

For a triangular Y board, identify a coloring with the subset of blue cells.
The coloring space is a Boolean lattice; its undirected cover graph is
one-cell substitution adjacency and its distance is Hamming distance.

For the unique binary winner `w`, define `R_Y(B)` as the Hamming distance to
the nearest coloring with the opposite winner. Since local sensitivity is one
exactly at pivotal colorings, the distance to the local-sensitivity-one set is
exactly `R_Y(B)-1`. Therefore:

```text
SS_beta(B) = exp(-beta * max(R_Y(B)-1, 0)).
```

This is an exact smooth sensitivity formula, not merely an upper bound. It is
a general nonconstant binary-function observation and is not claimed as novel. It also
does not constitute a complete private release of the deterministic winner.

The known three-cell majority reduction and unique-Y theorem were implemented
and tested on every coloring through side six. All 2,097,152 side-six
colorings passed both the unique-winner and winner-preservation checks.
Exact radius histograms through side five and Monte Carlo results through side
24 are documented in `notes/HEX_Y.md`.

The full reduction is also a monotone ternary-majority circuit of depth `n-1`
and size

```text
sum_{k=1}^{n-1} k(k+1)/2 = choose(n+1, 3).
```

Repeated same-input benchmarks found no disagreement with direct
connectivity, but the standard-library circuit implementation was 4.47 to
15.17 times slower over sides 8 to 24. Those ratios are machine-dependent and
support using the circuit as a proof object rather than claiming a throughput
improvement.
