# Cover-Graph Stability and Smooth Sensitivity for Kemeny Rank Aggregation

**Ravi Andrew Bajaj** and **Alexander Burns**

Correspondence: Ravi Andrew Bajaj, `rbajaj5@jh.edu`

Research note, updated 30 December 2026

> **Status.** The propositions in this note are proved below and accompanied by
> executable finite verification. Their novelty relative to the complete
> literature has not been certified. The exact zero-plus comparison with the
> closest ranking-breakdown work is now included, with an explicit
> total-variation normalization audit and no priority claim.

## Abstract

We place finite ranking profiles in the componentwise multiset poset and
observe that its undirected Hasse graph is exactly the add/remove-one-record
adjacency graph of unbounded differential privacy. This viewpoint turns
instance stability into a cover-distance question. For a profile with a unique
Kemeny optimum $`\sigma`$, we prove an exact formula for the minimum number of
cover moves required to destroy uniqueness:

```math
R(x)=\min_{\tau\ne\sigma}
\left\lceil
\frac{C_x(\tau)-C_x(\sigma)}{d_K(\sigma,\tau)}
\right\rceil .
```

Writing the corresponding normalized margin as $`\mu(x)`$, we independently
derive the exact zero-plus breakdown problem under
$`\mathrm{TV}(p,q)=\|p-q\|_1/2`$. Its value $`b_{\mathrm{TV}}`$ satisfies
$`b_{\mathrm{TV}}\ge\mu/2`$, with equality under a transparent empirical-mass
condition; in that case $`R(x)=\lceil2|x|b_{\mathrm{TV}}\rceil`$. This exposes a
factor-of-two normalization mismatch in the closest ICML 2023 analysis while
keeping continuous contamination distinct from add/remove cover adjacency.

We also prove exact formulas for the one-step local sensitivity of the scalar
optimal Kemeny score and derive a $`\beta`$-smooth upper bound for the
Kendall-metric local sensitivity of a deterministic Kemeny selector. The
scalar score has exact smooth sensitivity
$`\max\{LS_{\mathrm{OPT}}(x),D e^{-\beta}\}`$ because a neighbor
always attains the global sensitivity. We simulate the corresponding scalar
release and check the identities on all profiles of at most four ballots
over three candidates. We also derive optimal strategies for adversarial
ballot additions with fixed and random turns. Finally, we explain how the
three-voter NP-hardness of exact Kemeny aggregation constrains
sample-and-aggregate designs and provide a non-private center-of-attention
utility prototype.

As a separate finite-model extension, we place complete two-color Y-game
boards in a Boolean-lattice Hasse graph. The known three-cell majority
reduction preserves the global Y winner. For any nonconstant total binary
query on a Hamming graph, we prove that its exact smooth sensitivity is
determined by distance to the opposite outcome, and we verify the Y
specialization exhaustively through triangular boards of side six.

## 1. Introduction

Kemeny rank aggregation chooses a ranking minimizing the sum of Kendall
distances to the input ballots. Two issues are immediate in private data
analysis. First, the selected ranking can change discontinuously after a
single ballot is added or removed. Second, exact Kemeny aggregation is
computationally hard; Peters proves NP-hardness even for three input rankings.

The differential-privacy survey of Dwork emphasizes three tools relevant here:
global and local sensitivity, smooth upper bounds on local sensitivity, and
geometric dimension reduction. The supplied slide deck additionally
foregrounds covering relations and Hasse diagrams. We use those ideas
literally: a database of ballots is a finite multiset, a one-record change is a
cover move, and the full privacy neighborhood is a Hasse shell.

Following Jaffe and Liu, we distinguish a diagrammatic language $`L`$, a
target mathematical reality $`R`$, and a simulation $`S:L\to R`$. Here a
Hasse diagram is not itself a privacy theorem: the simulation must prove that
its edges are precisely database adjacencies and that its path metric is the
claimed database distance. The same discipline applies later to coloring
diagrams, ranking-vector embeddings, and market encodings.

This note makes six contributions:

1. it identifies the exact profile cover graph and its metric;
2. it derives exact local and smooth sensitivity of the optimal score,
   and game values for adversarial ballot additions;
3. it proves an exact cover-distance certificate for a unique Kemeny ranking
   and a smooth upper bound derived from that certificate;
4. it derives the exact finite zero-plus TV contamination problem and a
   factor-explicit bridge to the integer cover radius;
5. it supplies executable exact verification and a computationally explicit
   sample-and-aggregate design constraint; and
6. in a separate Hex/Y model, it gives an exact Boolean-output
   smooth-sensitivity identity and exhaustive majority-reduction checks.

The claims are mathematical propositions, not yet claims of bibliographic
novelty.

## 2. Preliminaries

Let $`[m]`$ be the candidate set and $`S_m`$ the set of all linear rankings.
For $`\pi,\sigma\in S_m`$, let $`d_K(\pi,\sigma)`$ be Kendall distance. Its
diameter is

```math
D=\binom m2.
```

A profile is a count vector $`x\in\mathbb N^{m!}`$, indexed by rankings. Its
Kemeny score at output $`\sigma`$ and its optimal value are

```math
C_x(\sigma)=\sum_{\pi\in S_m}x_\pi d_K(\pi,\sigma),
\qquad
\mathrm{OPT}(x)=\min_{\sigma\in S_m} C_x(\sigma).
```

We use unbounded-DP adjacency: two profiles are adjacent when one is obtained
from the other by adding or removing one ballot.

## 3. Profiles as a graded poset

Order $`\mathbb N^{m!}`$ componentwise. The rank of profile $`x`$ is its number
of ballots, $`|x|_1`$.

**Proposition 1 (cover graph).** A profile $`y`$ covers $`x`$ precisely when
$`y=x+e_\pi`$ for some $`\pi\in S_m`$. Consequently, the undirected Hasse graph
is the unbounded-DP adjacency graph and

```math
d_H(x,y)=\| x-y\|_1.
```

**Proof.** A componentwise increase is a cover exactly when one coordinate
increases by one. Thus each undirected edge adds or removes one ballot. Every
path from $`x`$ to $`y`$ must make at least
$`\sum_\pi|x_\pi-y_\pi|`$ unit coordinate changes. Deleting surplus ballots
and adding deficient ballots attains this bound. □

This identifies local sensitivity with behavior on incident Hasse edges and
smooth sensitivity with an exponentially discounted maximum over Hasse
shells.

## 4. Sensitivity of the optimal value

**Proposition 2 (global sensitivity).** A fixed score $`C_x(\sigma)`$ and the
scalar $`\mathrm{OPT}(x)`$ have global sensitivity at most $`D`$. The
bound is tight for $`\mathrm{OPT}`$.

**Proof.** Adding or removing ballot $`\pi`$ changes $`C_x(\sigma)`$ by
$`d_K(\pi,\sigma)\in[0,D]`$. A pointwise minimum of $`D`$-Lipschitz functions
is $`D`$-Lipschitz. For tightness, start with one ballot $`\pi`$, whose optimal
value is zero, and add its reverse. For every output $`\sigma`$, the two
distances sum to $`D`$, so the new optimal value is $`D`$. □

Define the score excess

```math
g_x(\sigma)=C_x(\sigma)-\mathrm{OPT}(x).
```

**Proposition 3 (exact one-step changes).** Adding ballot $`\rho`$ changes the
optimal value by

```math
\mathrm{OPT}(x+e_\rho)-\mathrm{OPT}(x)
=\min_\sigma\left[g_x(\sigma)+d_K(\rho,\sigma)\right].
```

If $`x_\rho>0`$, removing one copy changes it by

```math
\mathrm{OPT}(x)-\mathrm{OPT}(x-e_\rho)
=\max_\sigma\left[d_K(\rho,\sigma)-g_x(\sigma)\right].
```

The local sensitivity of $`\mathrm{OPT}`$ is the maximum of these
quantities over all additions and valid removals.

**Proof.** Substitute
$`C_{x+e_\rho}(\sigma)=C_x(\sigma)+d_K(\rho,\sigma)`$, minimize, and subtract
$`\mathrm{OPT}(x)`$. For removal,
```math
\mathrm{OPT}(x-e_\rho)-\mathrm{OPT}(x)
=\min_\sigma[g_x(\sigma)-d_K(\rho,\sigma)],
```
and negating a minimum gives the stated maximum. □

## 5. Exact distance to loss of uniqueness

Suppose $`\sigma`$ is the unique Kemeny optimum at $`x`$. For
$`\tau\ne\sigma`$, write

```math
\Delta_x(\tau)=C_x(\tau)-C_x(\sigma)>0.
```

**Theorem 4 (exact uniqueness radius).** The minimum Hasse distance from $`x`$
to a profile at which $`\sigma`$ is no longer uniquely optimal is

```math
R(x)=\min_{\tau\ne\sigma}
\left\lceil\frac{\Delta_x(\tau)}{d_K(\sigma,\tau)}\right\rceil.
```

If the optimum is already non-unique, define $`R(x)=0`$.

**Proof.** A cover move involving ballot $`\pi`$ changes the gap against
competitor $`\tau`$ by

```math
\pm\left[d_K(\pi,\tau)-d_K(\pi,\sigma)\right].
```

The reverse triangle inequality bounds the magnitude by
$`d_K(\sigma,\tau)`$. Hence $`k`$ cover moves can reduce
$`\Delta_x(\tau)`$ by at most $`k\,d_K(\sigma,\tau)`$. The gap therefore
remains positive whenever
```math
k<
\left\lceil\frac{\Delta_x(\tau)}{d_K(\sigma,\tau)}\right\rceil.
```

For tightness, add $`k`$ copies of the competitor ranking $`\tau`$. Each
addition raises $`C(\sigma)`$ by $`d_K(\sigma,\tau)`$ and leaves $`C(\tau)`$
unchanged, reducing the gap by exactly this amount. At the ceiling, $`\tau`$
ties or beats $`\sigma`$. Minimizing over competitors proves the formula.
□

The denominator matters: the second-best score alone need not determine the
first destabilizing competitor. A more distant ranking can close a larger
score gap faster per added ballot.

### Hasse paths to loss and recovery

Hold $`\sigma`$ fixed and continue to evaluate the minimum in Theorem 4
even when $`\sigma`$ ceases to win. Denote it by $`H_\sigma(x)`$.
One cover changes this integer by at most one. Adding $`\sigma`$ raises
every normalized gap by one. Adding its reverse lowers every normalized
gap by one since Kendall distances to opposite rankings sum to $`D`$.
Thus a positive height is the distance to loss, and at nonpositive
height the distance back to sole optimality is $`1-H_\sigma(x)`$.

Every shortest loss path descends one height unit on each edge.
Conversely, any such prefix extends to a shortest path by adding reversed
ballots. Separate the additions and removals into two sets of coordinates.
All orders of the same shortest edit multiset are legal, so the prefixes
form the lower ideal generated by the antichain of shortest losing edits.
The [cover calculation](../notes/HASSE_PATHS.md) counts paths, recovers
endpoint masses by Möbius inversion and solves the first-loss game.

### Continuous zero-plus contamination

Let $`n=\sum_\pi x_\pi`$, let $`p_x=x/n`$, and define

```math
\mu(x)=
\min_{\tau\ne\sigma}
\frac{\Delta_x(\tau)}
     {n\,d_K(\sigma,\tau)}.
```

Theorem 4 is equivalently $`R(x)=\lceil n\mu(x)\rceil`$. Now use the standard
total-variation convention
$`\mathrm{TV}(p,q)=\|p-q\|_1/2`$, and define

```math
b_{\mathrm{TV}}(p_x)=
\inf\{\mathrm{TV}(p_x,q):
\sigma\text{ is not the unique Kemeny optimum under }q\}.
```

For a competitor $`\tau`$, put

```math
f_\tau(\rho)=d_K(\rho,\tau)-d_K(\rho,\sigma),
\qquad
g_\tau=\mathbb{E}_{p_x}f_\tau
=\frac{\Delta_x(\tau)}n.
```

Let $`Q_\tau(u)`$ be the decreasing quantile of $`f_\tau(\rho)`$ under
$`\rho\sim p_x`$, and write $`d_\tau=d_K(\sigma,\tau)`$.

**Proposition 4.1 (exact zero-plus TV breakdown).** The TV distance to the
boundary where $`\tau`$ ties $`\sigma`$ is

```math
b_\tau=
\inf\left\{t\ge0:
\int_0^t\bigl(Q_\tau(u)+d_\tau\bigr)\,du\ge g_\tau\right\},
```

and

```math
b_{\mathrm{TV}}(p_x)=\min_{\tau\ne\sigma}b_\tau
\ge\frac{\mu(x)}2.
```

If a competitor attaining $`\mu(x)`$ has at least
$`\Delta_x(\tau)/(2nd_\tau)`$ empirical mass on the coefficient level
$`f_\tau=d_\tau`$, equality holds. In particular,

```math
\mu(x)\le2p_x(\sigma)
\quad\Longrightarrow\quad
b_{\mathrm{TV}}(p_x)=\frac{\mu(x)}2
\quad\text{and}\quad
R(x)=\left\lceil2n b_{\mathrm{TV}}(p_x)\right\rceil.
```

**Proof.** A TV move of size $`t`$ removes $`t`$ mass and adds $`t`$ mass.
For fixed $`t`$, the greatest reduction of $`\mathbb{E} f_\tau`$ removes mass
from decreasing coefficient levels and adds it at the minimum
$`-d_\tau`$, attained at $`\rho=\tau`$. This is exactly the displayed
quantile integral. A competitor reaches the Kemeny boundary precisely when
its expectation reaches zero, proving the minimization formula. Reverse
triangle inequality gives
$`-d_\tau\le f_\tau\le d_\tau`$, so each unit of TV reduces the expectation
by at most $`2d_\tau`$. Hence
$`b_\tau\ge g_\tau/(2d_\tau)`$, and minimization gives the lower bound.
Enough mass at the upper endpoint permits transport directly from that level
to the lower endpoint and attains the bound. Since $`\rho=\sigma`$ is an
upper-endpoint state, the stated empirical-mass condition is sufficient.
□

At attack amplitude $`\delta\to0^+`$, the displayed upper expression in
Goibert et al.'s Theorem 3.1 simplifies to $`\mu(x)`$. Their construction
removes $`\epsilon/2`$ mass from the original median and adds it to its
reverse, so its standard TV is $`\epsilon/2`$. Their Equation (4) explicitly
uses half-$`L^1`$ TV, but Appendix C.2, Equation (33), bounds the full
$`L^1`$ difference by the same TV budget. The factor-two mismatch explains
why the construction yields $`\mu/2`$, not $`\mu`$, in the present convention.
This note does not claim a general correction for positive attack levels or
bucket rankings.

The identity is conditional, not universal. An exact four-candidate,
ten-ballot profile in `results/breakdown_comparison.json` has
$`\mu/2=1/30`$ and $`b_{\mathrm{TV}}=1/20`$. The numerical bridge also does not
identify the two perturbation models: TV moves fractional mass at fixed total
probability, whereas a cover move adds or removes an integer ballot.

### Exact stability witnesses by subset dynamic programming

Theorem 4 need not be evaluated by enumerating all $`m!`$ rankings. After
finding a selected optimum $`\sigma`$, define the distance-stratified score
profile

```math
F_x(d)=
\min_{\tau:\,d_K(\sigma,\tau)=d} C_x(\tau),
\qquad 0\le d\le D.
```

For $`S\subseteq[m]`$, let $`A(S,d)`$ be the minimum partial Kemeny cost of an
ordering of $`S`$ whose Kendall distance from $`\sigma|_S`$ is $`d`$. Write
$`q(a,b)`$ for the number of ballots placing $`a`$ before $`b`$, and set

```math
r_\sigma(a,S)=
\left|\{b\in S\setminus\{a\}:
        \sigma\text{ places }a\text{ before }b\}\right|.
```

Conditioning on the last candidate $`a`$ gives the recurrence

```math
A(S,d)=
\min_{a\in S}
\left[
A(S\setminus\{a\},d-r_\sigma(a,S))
+\sum_{b\in S\setminus\{a\}}q(a,b)
\right],
```

with $`A(\varnothing,0)=0`$ and infeasible states assigned infinity.

**Proposition 4.2 (distance-stratified certificate).** The full-set DP values
satisfy $`A([m],d)=F_x(d)`$. If $`\sigma`$ is unique, then

```math
\min_{d\ge1}F_x(d)
```

is the second-best score and

```math
R(x)=\min_{d\ge1}
\left\lceil\frac{F_x(d)-\mathrm{OPT}(x)}d\right\rceil.
```

A parent-pointer witness at a minimizing distance is a ranking whose repeated
addition attains the radius. With precomputed transitions, the DP uses
$`O(mD2^m)`$ time and $`O(D2^m)`$ numeric states plus parent pointers.

**Proof.** If $`a`$ is last in an ordering of $`S`$, each
$`b\in S\setminus\{a\}`$ is placed before $`a`$. The new Kemeny disagreements
are exactly the ballots counted by $`q(a,b)`$. The new inversions relative to
$`\sigma`$ are exactly those pairs for which $`\sigma`$ places $`a`$ before
$`b`$, counted by $`r_\sigma(a,S)`$. Removing the last candidate is a
bijection between feasible full states and the recurrence's predecessor
states, so induction on $`|S|`$ proves $`A([m],d)=F_x(d)`$. The two displayed
conclusions then follow from the definitions and Theorem 4. Adding $`R(x)`$
copies of the returned competitor reduces its gap by
$`R(x)d_K(\sigma,\tau)`$, proving witness attainment. □

For the five-ballot profile

```math
(ABC,ABC,ABC,BCA,CAB),
```

the unique optimum $`ABC`$ has cost $`4`$, and
$`F_x(1),F_x(2),F_x(3)=(7,8,11)`$. The second-best witness $`ACB`$ has gap
three and attack radius three, whereas $`BCA`$ has the larger gap four but
Kendall distance two and attack radius two. This is a strict finite example
showing why the distance denominator cannot be discarded.

The recurrence and proof are contributions of this executable note only in
the limited sense that they are established here. Their novelty relative to
the parameterized and exact Kemeny literature has not been determined.

### A sharp consequence for three voters

The exact formula yields a stronger bound whenever at least one input ballot
differs from the unique optimum.

**Corollary 4.3 (non-unanimous radius bound).** In any metric 1-median problem
with $`n\ge3`$ input records, if the optimum $`\sigma`$ is unique and the
profile is not unanimous at $`\sigma`$, then

```math
R(x)\le n-2.
```

For exactly three voters, the radius is therefore exactly one at every unique
non-unanimous profile. A unanimous three-voter profile has radius three.

**Proof.** Choose an input record $`\rho\ne\sigma`$, and distinguish that copy
from the other $`n-1`$ records. Its competitor gap satisfies

```math
\begin{aligned}
C_x(\rho)-C_x(\sigma)
&=-d(\rho,\sigma)
  +\sum_{\pi\ne\rho}\bigl(d(\pi,\rho)-d(\pi,\sigma)\bigr)\\
&\le -d(\rho,\sigma)+(n-1)d(\rho,\sigma)\\
&=(n-2)d(\rho,\sigma),
\end{aligned}
```

where the inequality is the triangle inequality. Uniqueness makes the gap
positive. Substituting competitor $`\tau=\rho`$ in Theorem 4 gives
$`R(x)\le n-2`$. When $`n=3`$, the positive integer radius is one. If all three
records equal $`\sigma`$, every competitor $`\tau`$ has gap
$`3d(\sigma,\tau)`$, so Theorem 4 gives radius three. □

This metric argument is computationally agnostic: Peters's theorem says
finding the three-voter Kemeny optimum is NP-hard as the candidate count grows,
while the corollary characterizes the optimum's cover stability once it is
known.

## 6. A smooth bound for ranking-output sensitivity

Let $`\kappa(x)`$ be a deterministic Kemeny selector with any fixed
tie-breaking rule, and measure output change by $`d_K`$. Define

```math
B_\beta(x)=D\exp\{-\beta\max(R(x)-1,0)\}.
```

**Theorem 5 (smooth upper bound).** $`B_\beta`$ is a $`\beta`$-smooth upper
bound on the local sensitivity of $`\kappa`$.

**Proof.** If $`R(x)\ge2`$, every neighbor remains inside the same
unique-optimum region, so every neighbor has selected output $`\sigma`$ and
the local sensitivity is zero. If $`R(x)\le1`$, then $`B_\beta(x)=D`$, the
diameter of the output space, and therefore bounds local sensitivity.

It remains to prove smoothness. Within one unique-optimum region, $`R`$ is the
graph distance to that region's complement and changes by at most one across
an edge. If adjacent unique profiles have different optima, each has radius
one because its neighbor lies outside its own region. A tied endpoint has
radius zero. Thus the clipped quantity $`\max(R-1,0)`$ changes by at most one
on every edge, giving
```math
B_\beta(x)\le e^\beta B_\beta(y)
```
for adjacent $`x,y`$. □

This theorem supplies a smooth sensitivity bound, not by itself a complete
private mechanism for a discrete ranking output. A mechanism still needs an
admissible output perturbation or embedding and a utility analysis.

For exactly three voters, Corollary 4.1 makes this particular bound
degenerate away from unanimity: it equals the global diameter $`D`$ at every
non-unanimous unique profile and at every tied profile, while a unanimous
profile receives the smaller value $`D e^{-2\beta}`$. Thus a more informative
three-voter mechanism would need a finer statistic than distance to loss of
uniqueness alone.

## 7. Exact scalar smooth sensitivity

For the scalar optimal value, define

```math
SS_\beta(x)=
\max_y LS_{\mathrm{OPT}}(y)e^{-\beta d_H(x,y)}.
```

**Proposition 5.1 (a maximizing neighbor).** Under unrestricted one-ballot
additions and removals, for every profile and every $`\beta>0`$,

```math
SS_\beta(x)=\max\{LS_{\mathrm{OPT}}(x),D e^{-\beta}\}.
```

**Proof.** Choose any optimum $`s`$ at $`x`$, including when the minimum is
tied. At $`y=x+e_s`$ the optimum is unchanged. For each ranking $`u`$,
the opposite ballots $`s,\bar s`$ contribute exactly one disagreement
per pair, so

```math
C_{y+e_{\bar s}}(u)=C_x(u)+D.
```

Taking minima, the second addition increases the optimum by $`D`$.
Thus $`LS_{\mathrm{OPT}}(y)=D`$ by Proposition 2. No point at
positive distance can contribute more than $`D e^{-\beta}`$, and this
neighbor attains it. The distance-zero term completes the proof. □

The formula also covers the empty profile. It concerns scalar cost under
add/remove adjacency. Theorem 5 treats the different query returning a
ranking. The [computation note](../notes/RESULTS.md) gives an adjacent-swap
algorithm for the local term.

For $`\varepsilon>0`$ and $`0<\delta<1`$, the implemented one-dimensional
Nissim–Raskhodnikova–Smith calibration uses

```math
\alpha=\varepsilon/2,\qquad
\beta=\frac{\varepsilon}{2\log(2/\delta)}
```

and releases

```math
\mathrm{OPT}(x)+\frac{SS_\beta(x)}{\alpha}Z,
\qquad Z\sim\mathrm{Laplace}(1).
```

Only this noisy scalar models the release. The simulation record also
contains the unnoised value and must remain private.

### 7.1. Adversarial ballot additions

Let Max and Min add complete rankings, observing previous votes and
evaluating the result only after the final turn. For the scalar payoff
$`\mathrm{OPT}`$, let $`A(x)`$ be the maximum one-ballot increase
from Proposition 3. When all rankings are legal and Max starts, strict
alternation for $`h\ge1`$ turns has value

```math
\mathrm{OPT}(x)+A(x)+\lfloor(h-1)/2\rfloor D.
```

Max opens with a maximizing ballot, then reverses each Min ballot when a
reply remains. Each completed pair adds $`D`$ to every cost. Conversely
Min reverses every Max ballot before the final Max move and, if given
the last turn, adds a current optimum. These strategies give matching
lower and upper bounds.

For a unique initial optimum $`s`$, instead give Max payoff one for a
tie or displacement of $`s`$ at the end. With $`a`$ Max moves and
$`b`$ Min moves in any order, the value is $`\mathbf{1}\{a-b\ge R(x)\}`$.
Indeed, playing $`s`$ increases every gap by its Kendall distance from
$`s`$. Playing a minimizing competitor in Theorem 4 reduces that
competitor's gap by the same distance. By the triangle inequality neither
player can change that gap faster. These strategies hold for every turn
sequence, so an exogenous random schedule gives the corresponding tail
probability. See the [game note](../notes/ADVERSARIAL_BALLOTS.md) for
the quantifiers, proofs, restricted menus and exact experiments.

The [rate comparison](../notes/CONVERGENCE_RATES.md) considers two laws
for assigning turns, with an equal chance of either player starting.
For fixed positive radius, let $`b_h`$ count the integers strictly between
$`-R`$ and $`R`$ with the parity of $`h`$. When $`b_h=0`$ the loss
probability is exactly one half. Otherwise both shortfalls have leading
term $`b_h/\sqrt{2\pi h}`$. The coefficient of the relative correction
$`(\log h)/h`$ is one for Bajaj's rule and two for Kjos-Hanssen's.

### First loss of the unique lead

Stop as soon as the original optimum ties or loses. The height argument
above shows that optimal play hits this boundary when the excess number
of Max moves first reaches $`R`$. For a fair initial assignment and fixed
positive radius, the probability of surviving through turn $`h`$ is
$`A\sqrt{2/(\pi h)}+o(h^{-1/2})`$. The coefficient is smaller under
Bajaj's rule at radius one and under Kjos-Hanssen's at every larger
radius. The [proof and finite certificate](../notes/FIRST_PASSAGE.md)
use a comparison with a simple walk, stopped martingales, integer
intervals for radii 2 through 15 and analytic bounds from 16 onward.

At radius two and with the same fair start, the cumulative loss
probability is strictly higher under Bajaj on turns 14 through 319.
Kjos-Hanssen gives the higher probability on turns 2 through 13
and on all turns from 320 onward. The [last-crossover proof](../notes/LAST_CROSSOVER.md)
compares the stopped processes to a simple symmetric walk. A uniform
bound proves the sign for all horizons from 32,768 onward, and integer
intervals certify the finite prefix.

More generally, radius one has no change of order. At each integer
radius $`R\ge2`$, the [weighted comparison and finite checks](../notes/CROSSOVER_EXISTENCE.md)
prove that Bajaj leads at some intermediate turn between two strict
Kjos-Hanssen leads. A [terminating algorithm](../notes/RADIUS_CROSSOVERS.md)
gives the last reversal $`C(R)`$ and certifies exactly two reversals
for each radius from 2 through 30. A [uniform expansion](../notes/CROSSOVER_ASYMPTOTICS.md)
gives, with natural logarithms,

```math
C(R)=R^3(3\log R+\log\log R+\kappa+o(1)),\qquad
\kappa=\log 3+2\gamma-2\log 2-3+E_1(1).
```

Here $`\gamma`$ is Euler's constant and $`E_1(1)=\int_1^\infty e^{-x}\,dx/x`$.

**Number of reversals.** At every integer $`R\ge2`$ there are
[exactly two](../notes/EFFECTIVE_CROSSOVERS.md), ignoring equalities.
The [asymptotic analysis](../notes/TWO_CROSSOVERS.md) places the first at

```math
C_1(R)=R+\frac{2R}{\log R}\left(W\!\left(\frac{\log R}{8}\right)+o(1)\right),
\qquad W(x)e^{W(x)}=x,\quad W(x)>0\quad(x>0).
```

For $`R\ge821`$ an [interval argument](../notes/EFFECTIVE_EARLY.md)
proves one reversal by $`3R/2`$. Bajaj then gives the higher probability
through $`2R^2`$. For the difference $`F=L_K-L_B`$, the
[weighted inequality](../notes/EFFECTIVE_LATE.md)
$`nF(n)>(n-1)F(n-2)`$ holds from $`2R^2`$ on turns of hit parity.
Once $`F`$ becomes nonnegative, it stays strictly positive at subsequent
hit turns. Eventual positivity therefore forces exactly one more change.
For radii 31 through 820, [finite prefix checks](../results/first_crossovers.csv)
reach the applicable uniform estimates. The individual certificates
above cover the remaining radii.

## 8. Computation and the three-voter barrier

The repository implements exact Kemeny enumeration for small candidate sets,
cover relations, local sensitivity, certified scalar smooth sensitivity, the
uniqueness radius, and a pure-DP exponential-mechanism baseline.

Peters's three-voter hardness theorem makes one sample-and-aggregate pitfall
precise: after computing block estimates, using their exact Kemeny median as a
generic combining step is already NP-hard once there are three aggregate
rankings. Nissim, Raskhodnikova, and Smith instead give a center-of-attention
construction based on pairwise metric distances. We implement the constrained
utility-side center

```math
\arg\min_{z\in\{z_1,\ldots,z_q\}}
\min\{r:\#\{i:d_K(z,z_i)\le r\}\ge
\lfloor(q+s)/2\rfloor+1\}.
```

The current pipeline shuffles ballots, computes exact Kemeny outputs on
complete blocks, and applies this center. It is explicitly a utility
prototype: privacy requires completing and proving the sampling-influence and
admissible-noise stages.

Write $`r_{\mathrm{in}}`$ for the displayed input-restricted radius and
$`r_{\mathrm{all}}`$ for the minimum radius when the center may be any ranking.

**Proposition 8.1 (input-center approximation).** In every metric space,

```math
r_{\mathrm{all}}\le r_{\mathrm{in}}\le2r_{\mathrm{all}}.
```

The factor two is sharp in Kendall space. The full set of input centers
attaining $`r_{\mathrm{in}}`$ is equivariant under a common relabeling of
candidates, although lexicographically selecting one minimizer is not.

**Proof.** The first inequality follows by domain inclusion. A radius
$`r_{\mathrm{all}}`$ ball contains the target number of input points. Choose one
such input point as a new center. Triangle inequality places every point in
the same witness set within radius $`2r_{\mathrm{all}}`$ of it. For sharpness, use
the two three-candidate rankings $`ABC`$ and $`BCA`$: either input center has
radius two, while $`BAC`$ has radius one. Common relabeling preserves all
Kendall distances and therefore maps the minimizing set equivariantly.
□

For two-ballot blocks, either input is an exact Kemeny optimum by triangle
inequality. The implementation returns the lexicographically smaller input in
linear input time. It also supplies Borda as a polynomial-time option for
larger blocks and validates every ballot before shuffling, including ballots
that would fall in an incomplete discarded block.

The exact finite audit checks 8,581 center certificates through seven points
in the three-candidate space. It finds zero witness, approximation, or
minimizer-set equivariance failures and 986 sharp factor-two cases. It also
checks all 612 ordered two-ballot profiles through four candidates with zero
optimality failures. Borda attains exact Kemeny cost on 2,712 of the 3,002
three-candidate profiles through eight ballots; the largest observed cost
ratio is $`3/2`$, which is not asserted as a general bound.

Lexicographic resolution is intentionally labeled non-neutral. On the
candidate-symmetric multiset containing every ranking equally often, no
deterministic single-ranking output can be invariant under every candidate
relabeling. The certificate therefore exposes the complete minimizing set for
set-valued or explicitly randomized downstream use.

## 9. Exhaustive verification

The test suite checks the identities independently on every profile with
three candidates and at most four ballots. This covers 210 profiles. Among
them, 126 have unique optima. The observed uniqueness-radius histogram is

```math
\{0:84,\ 1:60,\ 2:54,\ 3:6,\ 4:6\}.
```

The exact local-sensitivity histogram for the scalar optimal value is

```math
\{0:1,\ 2:44,\ 3:165\}.
```

For three unanimous $`ABC`$ ballots, the uniqueness radius is three and the
ranking selector has zero one-step local sensitivity. At $`\beta=0.7`$, the
smooth upper bound is $`3e^{-1.4}\approx0.7398`$, below the global diameter
three. These are finite computational observations, not asymptotic claims.

The dedicated application script additionally exhausts all three-voter
profiles for three, four, and five candidates. It checks 56, 2,600, and
295,240 multiset profiles, respectively. In all three atlases, every unique
non-unanimous profile has radius one and the only radius-three profiles are
the $`m!`$ unanimous profiles, as Corollary 4.1 requires.

## 10. A robust market-design application

Carroll studies a bilateral accept/reject game for one fixed deal under
uncertainty about the agents' information structure. Under his Condition B,
the simple consent mechanism achieves the optimal robust guarantee. That
single-deal result has no ranking-aggregation stage, so the Peters theorem does
not apply to it directly.

Carroll's Section 5.3 asks about multiple alternative deals and leaves that
extension open. Consider a two-stage mechanism that first ranks candidate
proposals using three priority lists and then submits the selected proposal to
bilateral accept/reject. The three rankings might come from a buyer, seller,
and regulator, or from price, time, and size priorities on a set of orders.

**Proposition 6 (market-priority hardness).** Suppose distinct orders receive
separate price, time, and size rankings, and a composite priority rule minimizes
total Kendall distance to those three rankings. Computing the exact composite
ranking is NP-hard in the number of orders.

**Proof.** Any three rankings can be encoded by assigning distinct prices in
the order of the first ranking, timestamps in the order of the second, and
sizes in the order of the third. An exact composite-priority solver would
therefore solve an arbitrary three-voter Kemeny instance. Peters's theorem
gives the result. □

The radius dichotomy then says that a unique non-unanimous composite has cover
radius one. This applies to adding or removing a priority source, not to a
small numeric perturbation of an order attribute.

The hardness is domain-dependent. For one-dimensional proposal prices and
three single-peaked stakeholder rankings, pairwise majority is transitive and
the generic feedback-arc obstruction disappears. In 500 synthetic trials at
each of 5, 8, 10, and 12 proposals, every single-peaked instance had a unique
Kemeny ranking and no majority cycle. With independent price, time, and size
rankings, the observed majority-cycle rates were 0.350, 0.760, 0.914, and
0.986. These are computational illustrations, not equilibrium or welfare
claims; finite-sample intervals are reported in the experiment artifact.

A Carroll-style economic extension must specify how proposal selection changes
the prior over bilateral values, the allowed cross-proposal information
structures, strategic reporting in the ranking stage, and equilibrium
selection. The present proposition establishes a computational boundary for a
candidate selection layer; it does not extend Carroll's robust welfare theorem.

## 11. A Hex/Y local-to-global extension

This section is deliberately separate from the rank-aggregation theorems.
Karlin and Peres describe the following reduction for the game of Y. A
complete two-color triangular hex board has a unique monochromatic connected
component meeting all three sides. Replacing each cell of a board of side
$`n-1`$ by the majority color of its corresponding triangle of three adjacent
cells in the side-$`n`$ board preserves the winner. Iteration reaches one cell.
This is a known combinatorial-game result, not a contribution of this note.

The reduction also gives an exact monotone ternary-majority circuit. Its depth
is $`n-1`$, and its number of gates is

```math
\sum_{k=1}^{n-1}\frac{k(k+1)}2
=\frac{(n-1)n(n+1)}6
=\binom{n+1}{3}.
```

This representation is exact on the Boolean domain; it is not a learned
smooth approximation.

The cover geometry supplies a new application of the same sensitivity
language. Let $`T_n`$ be the cells and represent a coloring by its blue subset
$`B\subseteq T_n`$. Covers in the Boolean lattice $`2^{T_n}`$ add one blue
cell; the undirected Hasse graph joins colorings differing at one cell, and
its metric is Hamming distance. Let $`w(B)\in\{0,1\}`$ be the unique winner and

```math
R_Y(B)=\min\{|B\triangle B'|:w(B')\ne w(B)\}.
```

In picture-language terms, the local rewrite is sound because the winner maps
commute:

```math
w_{n-1}\circ M_n=w_n.
```

Thus repeated picture reduction is complete for the specific winner query.
No completeness claim is made for arbitrary connectivity, influence, or
probability questions.

**Proposition 7 (exact binary smooth sensitivity).** For any nonconstant total
binary query on a Hamming graph, including $`w`$,

```math
SS_\beta(B)=
\exp\{-\beta\max(R_Y(B)-1,0)\}.
```

**Proof.** The local sensitivity is one exactly on the set $`\Pi`$ of pivotal
inputs. Along a shortest path from $`B`$ to the opposite output, the
penultimate input is pivotal, so $`d(B,\Pi)\le R_Y(B)-1`$. Conversely, a
pivotal input at distance $`d`$ has an opposite-output neighbor at distance at
most $`d+1`$, so $`R_Y(B)\le d+1`$. Hence
$`d(B,\Pi)=R_Y(B)-1`$. Maximizing
$`e^{-\beta d(B,B')}LS(B')`$ therefore gives the displayed identity.
□

This is a general Boolean-function specialization of smooth sensitivity, and
no novelty claim is made. It does not by itself make exact winner release
private: adjacent pivotal colorings have different deterministic outputs.

The implementation found zero unique-winner or reduction failures for every
board through side six, including all $`2^{21}=2{,}097{,}152`$ colorings at
side six. Exact uniform-random-cell pivotal probabilities for sides one
through five were

```math
1,\quad 0.5,\quad 0.3125,\quad 0.22109375,\quad 0.16826171875.
```

Monte Carlo estimates at larger sizes suggest threshold sharpening as the
blue-cell probability moves away from one half; these finite observations are
not an asymptotic theorem. The full counts, Wilson intervals, outcome-radius
histograms, and implementation details appear in `notes/HEX_Y.md` and
`results/hex_y.json`.

The occurrence of three inputs in the local majority gate does not invoke
Peters's hardness theorem. A fixed binary majority gate is constant-size,
whereas Peters concerns a Kemeny median of three arbitrary permutations as
the candidate count grows. The common structure is the cover-radius question,
not computational complexity.

## 12. Benchmark-validity extensions

Two small exact laboratories record evaluation distinctions that apply to
future computational work but do not alter the Kemeny or privacy theorems.

First, the grounded Button Game of Gessler et al. has hidden bit
$`b\in\{0,1\}`$, sender button $`a`$, and observed bulb
$`\ell=2a+b`$. Parity decodes $`b`$ independently of $`a`$. A receiver that
learns parity only for one button and uses a fixed guess elsewhere has
self-play accuracy one and off-diagonal cross-play accuracy one half; covering
all buttons restores accuracy one. This is a state-coverage failure.

Coverage cannot solve every coordination problem. Consider the two
ungrounded encoders $`e_0=(0,1)`$ and $`e_1=(1,0)`$. Both cover both messages.

**Proposition 8 (binary convention obstruction).** A paired encoder-decoder
has uniform-bit accuracy one, a crossed pair has accuracy zero, and every
fixed deterministic decoder has mean accuracy one half under a uniform choice
of encoder. One labeled interaction identifies the active bijective encoder.

**Proof.** A paired decoder is the inverse and the crossed inverse flips both
bits. Across the two encoders, each observed message corresponds once to each
hidden bit, so a fixed guess is correct in exactly half the encoder-bit cases.
The equality or inequality of one observed message and its revealed bit
distinguishes identity from flip. □

Second, following Kong, Ram, and Yu, the implementation reports oracle-match
rate, longest labeled oracle-consistent chain, first failure in original game
plies, and perfect-trace rate separately. An exact Chomp oracle uses

```math
g(s)=\mathrm{mex}\{g(s'):s'\in N(s)\},
```

and labels moves from $`g(s)\ne0`$ as optimal precisely when they reach Grundy
zero. Exhaustion of all 923 nonempty partition states in a $`6\times6`$ box
finds 875 winning labeled states. The exact policy matches all 875. A
largest-bite negative control matches only 10, or $`2/175`$, and has no
perfect trace on the 25 full rectangular starts with side lengths two through
six. This is an implementation check, not an AlphaZero reproduction.

The PIKS analysis of Bona-Pellissier et al. supplies a compatible caution:
ordinary value convergence and linear-operator consistency are distinct
claims. Its universal-consistency theorem depends on RKHS density, bounded
linear operators, compatible sampling, bounded data and features, and a
regularization regime. Transitivity of finite rankings is not such a
differential operator, so no PIKS theorem is imported. Future Kemeny
heuristics should nevertheless report objective regret and structural
validity separately.

Li and Xia's counterexample to the zero-mass conjecture supplies a different
one-sided-implication warning. At finite stage $`j`$, their two-dimensional
map has degree $`4^j`$, while the potential is scaled by $`2^{-j}`$. Thus

```math
(2^{-j})^2 4^j=1,\qquad \nu(q_j,0)=2^{-j}.
```

The implementation checks these exact identities through stage 20. The
counterexample itself needs the source's decreasing truncations, sweeping
formula, weak Monge-Ampere convergence, and directional witness argument; it
is not computationally verified here. No complex-analytic theorem transfers
to ranking aggregation. The relevant proof discipline is already visible in
Proposition 4.1: the lower bound $`b_{\mathrm{TV}}\geq\mu/2`$ is not reversible
without an additional endpoint-mass condition.

## 13. Relation to prior work and open questions

Hay, Elagina, and Miklau introduced differentially private rank aggregation.
Alabi et al. studied private rank aggregation in central and local models, and
Hillebrand et al. subsequently improved private algorithms. Goibert et al.
study robustness and breakdown functions for ranking medians. Proposition 4.1
now gives the exact zero-plus comparison under standard half-$`L^1`$ TV:
the cover radius is a discretized normalized margin, continuous breakdown is
an exact mass-transport problem, and the factor-two bridge holds under a
sufficient endpoint-mass condition. Novelty remains unconfirmed.

The Johnson–Lindenstrauss direction is geometric but incomplete. Pairwise
preference vectors embed rankings into $`\{-1,+1\}^D`$, with squared Euclidean
distance exactly four times Kendall distance. Li's Proposition 8 covers both
the binary-coin construction and independent columns uniform on the output
sphere, with the explicit fixed-vector sufficient dimension
$`64\epsilon^{-2}\log(2/\delta)`$. A finite-family union bound replaces the
logarithm by $`\log(2|X|/\delta)`$.

The implementation compares both constructions on all 7,140 unordered pairs
of the 120 five-candidate rankings. At $`\epsilon=0.4,\delta=0.05`$, the
explicit sufficient dimensions are 1,476 for one fixed vector and 5,025 for
all ranking differences, both larger than the exact ambient dimension 10.
The theorem is therefore conservative rather than a compression certificate
for this small complete family. Some JL transforms separately satisfy
differential privacy under additional spectral assumptions. Neither fact
alone preserves a Kemeny argmin, enforces transitivity, or yields a private
mechanism. A valid result needs to control score margins, projection
distortion, privacy adjacency, and postprocessing back into the linear-order
polytope together.

Concrete open problems are:

1. compare subset DP with ILP and fixed-parameter Kemeny oracles;
2. turn Theorem 5 into an end-to-end ranking-output mechanism;
3. complete the center-of-attention privacy and utility analysis;
4. determine whether JL dimension reduction improves any end-to-end
   rank-aggregation privacy/utility bound after enforcing transitivity; and
5. compare the Y pivotality data with rigorous influence and sharp-threshold
   results for monotone Boolean functions.

## References

1. C. Dwork. “Differential Privacy: A Survey of Results.” TAMC, 2008.
   [Microsoft Research PDF](https://www.microsoft.com/en-us/research/wp-content/uploads/2008/04/dwork_tamc.pdf).
2. K. Nissim, S. Raskhodnikova, and A. Smith. “Smooth Sensitivity and
   Sampling in Private Data Analysis.” STOC, 2007.
   [Author PDF](https://people.csail.mit.edu/asmith/PS/stoc321-nissim.pdf).
3. M. Hay, L. Elagina, and G. Miklau. “Differentially Private Rank
   Aggregation.” SDM, 2017.
   [Author PDF](https://people.cs.umass.edu/~miklau/assets/pubs/dp/hay17differentially.pdf).
4. D. Peters. “Kemeny Rank Aggregation is NP-Hard for Three Voters.” 2026.
   [arXiv:2607.25540](https://arxiv.org/abs/2607.25540).
5. D. Alabi et al. “Private Rank Aggregation in Central and Local Models.”
   ICML, 2022. [arXiv:2112.14652](https://arxiv.org/abs/2112.14652).
6. L. Hillebrand et al. “Improved Differentially Private Algorithms for Rank
   Aggregation.” 2026.
   [arXiv:2511.11319](https://arxiv.org/abs/2511.11319).
7. M. Goibert, C. Calauzènes, E. Irurozki, and S. Clémençon. “Robust
   Consensus in Ranking Data Analysis: Definitions, Properties and
   Computational Issues.” ICML, 2023.
   [PMLR](https://proceedings.mlr.press/v202/goibert23a.html).
8. J. Blocki et al. “The Johnson-Lindenstrauss Transform Itself Preserves
   Differential Privacy.” FOCS, 2012.
   [arXiv:1204.2136](https://arxiv.org/abs/1204.2136).
9. G. Carroll. “Informationally Robust Trade and Limits to Contagion.”
   *Journal of Economic Theory* 166, 2016, 334–361.
   [Author PDF](http://individual.utoronto.ca/carroll/robustlemons.pdf).
10. E. Budish, P. Cramton, and J. Shim. “The High-Frequency Trading Arms
    Race: Frequent Batch Auctions as a Market Design Response.” *Quarterly
    Journal of Economics* 130(4), 2015, 1547–1621.
    [DOI](https://doi.org/10.1093/qje/qjv027).
11. A. R. Karlin and Y. Peres. *Game Theory, Alive*. American Mathematical
    Society, 2017.
    [Author PDF](https://math.uchicago.edu/~shmuel/Modeling/Peres%20and%20Wilson%2C%20Game%20Theory%20Alive.pdf).
12. A. M. Jaffe and Z. Liu. "A Mathematical Picture Language Program."
    *Proceedings of the National Academy of Sciences* 115(1), 2018, 81-86.
    [DOI](https://doi.org/10.1073/pnas.1710707114).
13. K. De, H. Mittal, P. Dey, and N. Misra. "Parameterized Aspects of
    Distinct Kemeny Rank Aggregation." 2023.
    [arXiv:2309.03517](https://arxiv.org/abs/2309.03517).
14. T. Gessler et al. "OvercookedV2: Rethinking Overcooked for Zero-Shot
    Coordination." ICLR, 2025.
    [arXiv:2503.17821](https://arxiv.org/abs/2503.17821).
15. B. Kong, T. Ram, and T. Y. Yu. "AlphaZero in Sparsely Rewarded Games:
    Limits and Auxiliary Supervision." 2026.
    [arXiv:2607.08984](https://arxiv.org/abs/2607.08984).
16. J. Bona-Pellissier, G. Meanti, M. Santacesaria, and L. Rosasco. "PIKS:
    Universal Physics-Informed Kernel Methods." 2026.
    [arXiv:2607.27062](https://arxiv.org/abs/2607.27062).
17. L. Li and M. Xia. "A counterexample to the zero-mass conjecture." 2026.
    [arXiv:2607.26549](https://arxiv.org/abs/2607.26549).
18. Y. Li. "Simple, unified analysis of Johnson-Lindenstrauss with
    applications." 2024.
    [arXiv:2402.10232](https://arxiv.org/abs/2402.10232).

## Acknowledgments

OpenAI Codex provided computational and editorial assistance. It is not an
author.
