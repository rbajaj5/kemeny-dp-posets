# Exactly two crossovers at all sufficiently large radii

**Theorem.** In the [fair-start game](RADIUS_CROSSOVERS.md) there is an
integer $`R_0`$ such that for every integer $`R\ge R_0`$ the two
probabilities of ever losing the lead change order **exactly twice**.

Write $`F(n)=L_K(n)-L_B(n)`$, where $`L(n)=\Pr(T\le n)`$ and $`T`$
is the first turn at which the attack balance $`S_t`$ reaches the
initial uniqueness radius $`R`$. The comparison starts positive at
$`R`$, becomes negative and finally becomes positive again. As in the
[finite algorithm](RADIUS_CROSSOVERS.md), ignore equalities when
counting reversals. Only turns $`n\equiv R\pmod 2`$ can change the
comparison. We restrict to this parity throughout. All logarithms
are natural.

This result leaves a finite range of possible exceptions. The proof
does not give a numerical value for $`R_0`$.
The [existence proof](CROSSOVER_EXISTENCE.md) gives at least two
reversals for every $`R\ge2`$. The [finite certificates](../results/radius_crossovers.json)
settle the exact count for the individual radii listed there.

**What a counterexample would require.** Every radius $`R\ge2`$
starts and ends with $`F>0`$, and has $`F < 0`$ at some intermediate
turn. Thus a counterexample must have at least four strict changes.
Equivalently, there would be three turns $`i < j < k`$ with
$`F(i) < 0`$, $`F(j)>0`$ and $`F(k) < 0`$. A tie between strict
signs of the same kind cannot create a counterexample.

## Proof outline

1. The [early comparison](CROSSOVER_EARLY.md) gives just one change
   from positive to negative for $`R\le n\le3R/2`$. More precisely,
   the first change occurs at $`R+2R(W(\log R/8)+o(1))/\log R`$,
   where $`W(x)e^{W(x)}=x`$ and $`W(x)>0`$ for $`x>0`$.
2. **Between the two changes**, $`F(n) < 0`$ uniformly for
   $`3R/2\le n\le R^2/\log R`$. The proof below uses the
   two terminal tails at neighboring thresholds. Their sum estimates
   the chance of a first hit accurately enough even when both tails
   are exponentially small.
3. The [late comparison](CROSSOVER_LATE.md) gives just one change
   from negative to positive from $`R^2/\log R`$ onward. It controls
   the **individual first-hit masses** near the [last crossover](CROSSOVER_ASYMPTOTICS.md),
   whose leading term is $`3R^3\log R`$.

These intervals cover every possible hit turn. The early proof gives
a negative sign at the last attainable turn up to $`3R/2`$. The
late proof starts with a negative sign. Thus the junctions introduce
no further changes, even if a cutoff lies between two attainable turns.

## From terminal tails to first hits

Use the [bit conventions](RADIUS_CROSSOVERS.md#certified-values) with
first bit one, $`K_t`$ ones so far and the assignment drawn just once.
Continue the turns after the first hit. Put

```math
A(n)=\Pr(S_n\ge R)+\Pr(S_n>R).
```

On paths before their first hit both events are false. On paths
that have hit, the payoff in this sum is one plus the sign of the
displacement from the hit. Thus

```math
A(n)-L(n)=\mathbb E[\mathbf{1}_{\{T\le n\}}\,\mathrm{sgn}(S_n-S_T)].
```

**Lemma.** Given any history through turn $`t`$ and any remaining
length, the conditional expected sign of the remaining displacement
has magnitude at most $`1/t`$ for Bajaj and at most $`C/(1+K_t)`$
for Kjos-Hanssen, with an absolute constant $`C`$.

For Bajaj, at the next link a fresh fair sign starts a symmetric
suffix except on the forced-flip event of probability $`1/t`$.
For Kjos-Hanssen let $`k=K_t\ge1`$ and compare the conditional
suffix distribution with its bit complement. With $`i`$ suffix bits
observed, of which $`Y_i`$ are ones, the two conditional laws of the
next bit have parameters in $`[1/4,3/4]`$. At $`i=0`$
their difference in magnitude is $`1/(k+1)`$. For $`i\ge1`$ it is

```math
\frac{|2Y_i-i|}{2(k+1+Y_i)(k+1+i-Y_i)}.
```

For clarity, the complement law starts from the same fixed history
and complements only the suffix. After the first suffix bit a flip
is a flip under either description.

The squared difference bounds the relative entropy of this Bernoulli
step up to an absolute factor, by $`\log x\le x-1`$. Conditional on
the initial history, $`2Y_i-i`$ differs by at most two from an
increment over $`i`$ steps of the [corrected bit martingale](LAST_CROSSOVER.md#upper-bound-for-kjos-hanssen).
Its second moment is $`O(i)`$ and the probability of
$`|2Y_i-i|>i/2`$ is $`O(e^{-c i})`$ by bounded increments. On the
complementary event the product of the two denominator factors is
at least $`c(k+i)^2`$. It is always at least $`k^2`$. Summing the
expected conditional entropies therefore bounds the relative entropy
of the two suffix laws by

```math
C\left(k^{-2}+\sum_{i\ge1}\left(\frac{i}{(k+i)^4}
+\frac{e^{-ci}}{k^4}\right)\right)=O(k^{-2}).
```

This sum rule follows by factoring each path likelihood into its
one-step conditional probabilities and taking logarithms. For laws
$`p,q`$, Jensen gives $`\sum\sqrt{pq}\ge\exp(-D(p\Vert q)/2)`$,
where $`D`$ is relative entropy. Cauchy-Schwarz applied to
$`|\sqrt p-\sqrt q|(\sqrt p+\sqrt q)`$ bounds total variation by
$`\sqrt{1-(\sum\sqrt{pq})^2}`$. The displacement changes sign under
complementation, so its expected sign is bounded by the total
variation. This proves the lemma.

## The intermediate range

Fix $`0 < \eta < 1`$. Work uniformly as $`R\to\infty`$ with

```math
u=R/n\le1-\eta,\qquad nu^2\ge\log R.
```

Taking $`\eta=1/3`$ covers the desired middle interval.
In inequalities with unspecified constants those constants may depend
on $`\eta`$. Write $`m=(n+R)/2`$, $`l=(n-R)/2`$. Let $`A_0`$ be the
paired terminal tail for independent fair signs. Define
$`I(u)=u\theta-\log\cosh\theta`$ with $`\theta`$ given by
$`\tanh\theta=u`$. A single binomial mass and Stirling's formula give
$`A_0\ge c n^{-1/2}e^{-n I(u)}`$.

### Sufficient accuracy of the terminal comparison

We claim, for each switching law,

```math
|A(n)-L(n)|\le (C/n)L(n)+O(n^{-2})A_0.
```

It suffices by the lemma to discard hits so early that $`T`$ or
$`K_T`$ can be small. For any $`v>0`$ the probability of a hit by
turn $`h`$ satisfies

```math
\Pr(T\le h)\le C e^{-vR}(\cosh v)^h,
```

with a constant uniform for bounded $`v`$. For Kjos-Hanssen apply the
exponential supermartingale to the [bounded-increment martingale](FIRST_PASSAGE.md#evaluate-the-expected-distance-by-stopping-a-martingale)
starting at $`\pm1`$ and within one of the walk. The bound on the
conditional exponential moment is $`\cosh v`$ by convexity. For Bajaj
use the [exponential supermartingale](FIRST_PASSAGE.md#fair-start)
with parameter $`v`$ and hit factor at least $`1-1/R`$.

If $`u\ge1/128`$, discard $`T\le (1-\eta/2)n`$ using $`v=\theta`$.
This costs $`O(e^{-c n})A_0`$. Otherwise discard $`T\le n/32`$ using
$`v=16u`$. Since $`\log\cosh v\le v^2/2`$, this probability is
at most $`C\exp(-12nu^2)`$. Here $`I(u)\le u^2`$ and
$`\log n\le2\log R`$ for large $`R`$, so the cost is
$`O(n^{-2})A_0`$. In either case every retained hit has
$`T\ge c n`$ and $`K_T\ge(T-R)/2\ge c n`$, as required.

### Three exact coefficient formulas

Write $`M_n(y)=\mathbb E y^{J_n}`$ for the generating polynomial of
the number of [paired signs](CONVERGENCE_RATES.md#proof-for-bajajs-rule)
in the alternating runs under Bajaj. A pair contributes one attack and
one defense. The remaining signs are independent and fair. Summing
the terminal masses at and above the threshold, with weight two
strictly above, gives

```math
A_B=2^{-n}[z^l]\, (1+z)^n\frac{1+z}{1-z}
 M_n\left(\frac{4z}{(1+z)^2}\right).
```

For Kjos-Hanssen write $`A_K=A_++A_-`$, **including** the one-half
assignment weight in each term. The [gap generating functions](CONVERGENCE_RATES.md#proof-for-kjos-hanssens-rule)
are

```math
g_j(z)=B(z)q_j(z),\qquad B(z)=\frac1{2-z},\qquad
q_j(z)=1-\frac{2(1-z)^2}{2+j(2-z)}.
```

Put $`G_j=\prod_{i=1}^j g_i`$. For $`\epsilon=+1`$ take
$`(a,b)=(m,l)`$ and for $`\epsilon=-1`$ take $`(a,b)=(l,m)`$.
We have

```math
A_\epsilon=[z^b]\frac{G_{a-1}(z)(1+z g_a(z))}{2\epsilon(1-z)}
=[z^b]\frac{B(z)^a}{\epsilon(1-z)}D_a(z),
```

```math
D_a(z)=\left(1-\frac{z(1-z)^2}{2+a(2-z)}\right)
\prod_{j=1}^{a-1}q_j(z).
```

Use the inner expansion $`|z| < 1`$ for the plus sign and the Laurent
expansion $`1 < |z| < 2`$ for the minus sign. Indeed, starting with
an attack requires at least $`m`$ or at least $`m+1`$ ones for the
two tails. The events require at most $`l`$ zeros before the
$`m`$-th one, or at most $`l-1`$ before the $`(m+1)`$-st one.
Starting with a defense requires at most $`l`$ or at most $`l-1`$
ones. Equivalently there must be at least $`m`$ zeros before the
$`(l+1)`$-st one or at least $`m+1`$ before the $`l`$-th one.
These are the two outer coefficients.

Replacing $`M_n`$ by one gives $`A_0`$. Replacing $`D_a`$ by one
gives $`A_{0,\epsilon}`$, the corresponding weighted contribution
with a fixed first sign and independent fair signs thereafter. Thus
$`A_{0,+}+A_{0,-}=A_0`$.

### Estimate the multipliers

The following estimates hold at the positive saddle points of the
three coefficients,

```math
\begin{aligned}
\log M_n(1-u^2)&=-u^2\log n+O(u^2),\\
\log D_a(1-\epsilon u)&=-\frac{2u^2}{1+\epsilon u}\log n+O(u^2).
\end{aligned}
```

For the second line each factor is positive and bounded away from
zero on the indicated compact range of real arguments. Expand its
logarithm and sum the $`O(u^2/j^2)`$ errors. The first factor
outside the product contributes only $`O(u^2/n)`$.

For the first line let $`U_t`$ be the contribution to $`M_t(y)`$
from the event that the last position is unpaired in greedy pairing.
Put $`v_t=(t-1)U_t`$. A pair ending at time $`t`$ contributes
$`y U_{t-1}/(t-1)`$. The next position is unpaired if a pair just
ended or if the last position was unpaired and the new link is
unmarked. Consequently $`v_3=v_4=2y`$, and with $`r_t=v_{t+1}/v_t`$,

```math
r_3=1,\qquad r_t=1+\frac{yt}{(t-1)(t-2)r_{t-1}}\quad(t\ge4),
\qquad
M_n(y)=\frac{v_n}{n-1}\left(1+\frac{y}{(n-2)r_{n-1}}\right).
```

For $`y`$ in any compact subinterval of $`(0,\infty)`$,
$`1\le r_t\le1+C/t`$. Differentiating the recursion yields
$`|r_t'|\le(C/t)(1+|r_{t-1}'|)=O(1/t)`$ and then
$`(\log r_t)'=1/t+O(1/t^2)`$. Hence $`(\log M_n)'=\log n+O(1)`$.
Integrate from $`y=1`$, where $`M_n(1)=1`$.

### Why evaluation at the saddle is accurate enough

For the Bajaj formula set $`s=l/m`$, $`H(z)=M_n(4z/(1+z)^2)`$.
For either gap formula set $`s=1-\epsilon u=2b/n`$, $`H(z)=D_a(z)`$.
We show in all three cases that the ratio of the coefficient to its
baseline (same formula with $`H=1`$) is

```math
H(s)\left(1+O\left(\frac{\log n+u^2\log^2 n}{n}\right)\right).
```

The error must be smaller than $`u^2\log n`$ even near the diffusive
end of this range. We give the details to justify that uniformity.

On the circle $`z=s e^{i\phi}`$, let $`W(z)`$ be $`(1+z)^n`$ or
$`B(z)^a`$, respectively. Write $`b=l`$ in the first case. Set

```math
\psi(\phi)=\frac{W(z)}{W(s)}e^{-i b\phi}.
```

The saddle choice cancels the linear term in $`\log\psi`$. Since
$`s`$ ranges over a compact subinterval of $`(0,2)`$ and $`a,b`$
are comparable to $`n`$, direct expansion gives for small $`\phi`$

```math
\log\psi=-\frac12 V\phi^2+O(n|\phi|^3),\qquad
V=\frac{ns}{(1+s)^2}\ \text{or}\ \frac{2as}{(2-s)^2}.
```

In particular $`c n\le V\le C n`$,
$`|\psi|\le e^{-c n\phi^2}`$ and
$`|\Im\psi|\le C n|\phi|^3 e^{-c n\phi^2}`$ on
$`|\phi|\le n^{-2/5}`$. Normalize the remaining pole factor
$`(1+z)/(1-z)`$ or $`1/(\epsilon(1-z))`$ by its value at $`s`$
and call the result $`P(\phi)`$. It is bounded on the circle and
$`|P(\phi)-1|\le C|\phi|/u`$. Thus the integral of $`\psi P`$
over the central arc is $`(1+o(1))\sqrt{2\pi/V}`$ by Gaussian
integration, since $`u\sqrt n\to\infty`$.

On this arc,

```math
\frac{H(s e^{i\phi})}{H(s)}
=1+iD\phi+O((\log n+u^2\log^2 n)\phi^2),\qquad
D\in\mathbb R,\quad |D|\le C u\log n.
```

For the gap product differentiate its logarithm on the arc. The
first derivative is $`O((u+|\phi|)\log n)`$ and the second is
$`O(\log n)`$, directly from the factors. For Bajaj the first two
derivatives of $`M_n`$ near $`y_0=1-u^2`$ are bounded by
$`C M_n(y_0)\log^j n`$ for derivative order $`j=1,2`$ on the disk
of radius $`1/\log n`$. Indeed nonnegative coefficients give a
bound by $`M_n(y_0+2/\log n)`$ on the doubled disk, and the real
logarithmic derivative estimate and Cauchy's bounds apply.
The inner argument has derivative $`O(u)`$ at the saddle and bounded
second derivative. This proves the expansion in both cases, using
$`n^{-4/5}\log n=o(1)`$.

The integral of the linear term against an even real Gaussian is
zero. More directly, use the bound on $`\Im\psi`$ for its integral
against $`\psi`$, then the bound on $`|P-1|`$ for the rest.
Relative to the baseline integral the linear term costs at most
$`C|D|(1/n+1/(nu))`$. The quadratic remainder costs at most
$`C(\log n+u^2\log^2 n)/n`$.

Finally the rest of each circle is negligible. For the gaps use the
original products of $`g_j`$ at radius $`s`$. After weighting their
coefficients by $`s^k`$ and normalizing, each has probabilities at
zero and one bounded below by a positive constant depending only
on $`\eta`$. Their product decays relative to its positive real
value by $`\exp(-cn\phi^2)`$ for $`|\phi|\le\pi`$. The same holds
for the geometric baseline. For Bajaj expand according to $`J_n`$.
Terms with $`J_n\le n/4`$ retain at least $`n/2`$ factors of
$`1+z`$, giving the same decay. The other terms at the positive
radius contribute at most $`n2^{-n/4}`$ relative to the unmodified
binomial factor since $`\mathbb E 2^{J_n}\le n`$. This remains
negligible after dividing by $`H(s)`$, which is at worst polynomially
small. These bounds prove the coefficient estimate.

### Strict ordering

The gap exponents both exceed the Bajaj exponent, uniformly by at least
$`c_\eta u^2`$, since

```math
\frac{2u^2}{1+\epsilon u}-u^2
=u^2\frac{1-\epsilon u}{1+\epsilon u}.
```

The two baseline assignment weights are nonnegative and sum to the
Bajaj baseline. We obtain

```math
\frac{A_K}{A_B}\le
\exp\left(-c_\eta u^2\log n+O(u^2)+
O\left(\frac{\log n+u^2\log^2 n}{n}\right)\right).
```

Both error terms are $`o(u^2\log n)`$ because $`nu^2\ge\log R`$.
Also $`A_B/A_0\ge c n^{-u^2}\ge c/n`$. The earlier terminal-to-hit
estimate thus gives $`L_K/L_B\le(A_K/A_B)(1+O(1/n))+O(1/n)`$,
strictly less than one throughout this range for large $`R`$.
This proves the middle comparison and completes the proof together
with the early and late estimates.
