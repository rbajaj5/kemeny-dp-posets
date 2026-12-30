# How fast does the probability of ever losing approach one?

**Result.** For a fixed positive integer radius and an equal chance of
either player starting, both rules give eventual loss with probability
one. The probability of surviving through turn $`h`$ decays like
$`h^{-1/2}`$. The leading constants decide which rule approaches one
faster.

| Who starts | Radius one | Every fixed radius of at least two |
|---|---|---|
| Fair draw | Bajaj | Kjos-Hanssen |
| Max (attacker) | Immediate loss under both rules | Kjos-Hanssen |
| Min (defender) | Bajaj | Bajaj |

Each entry names the rule with the **larger probability of a loss by
turn $`h`$ for all sufficiently large $`h`$**. The table compares the
same starting convention in both games. The result for the fair start
uses an integer computation for radii 2 through 15, with an analytic
bound for larger radii. No novelty claim is made.

## The event and the rates

In the [Hasse game](HASSE_PATHS.md#the-first-loss-and-the-final-result)
let $`R`$ be the initial uniqueness radius. Max can add the incumbent's
reverse, and Min can add the incumbent. These strategies solve the
game simultaneously for all horizons. Each Max turn subtracts one from
the incumbent's signed height and each Min turn adds one. Write $`X_i`$
for the move sign, $`+1`$ for Max and $`-1`$ for Min. Put

```math
S_i=\sum_{j=1}^i X_j,\qquad
T=\inf\{i\ge1:S_i=R\},\qquad L(h)=\Pr(T\le h).
```

A tie counts as a loss, even if the incumbent later recovers. The
[probability of loss at the end](CONVERGENCE_RATES.md) instead asks
whether $`S_h\ge R`$ and tends to one half.

The bit sequence starts at $`B_1=1`$. Let $`s=X_1`$ be fixed or drawn
fairly once. Write $`X_i=s(2B_i-1)`$ and $`K_i=\sum_{j=1}^i B_j`$.
Use independent fresh draws to flip the current bit with probability

- $`(i+1)/(2i)`$ under [Bajaj's rule](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness),
- $`(K_i+2)/(2K_i+2)`$ under [Kjos-Hanssen's rule](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness#191373).

**Theorem.** With $`R`$ fixed, under either law,

```math
1-L(h)=\Pr(T>h)=\sqrt{\frac{2}{\pi h}}\,A+o(h^{-1/2}).
```

For a fair draw take the mean of the two fixed-start constants below.
The expectations are under the rule and assignment in their own cell.
Define $`a_i=\int_0^1 v^{i-1}e^{v-1}\,dv`$.

| Rule | Max starts | Min starts |
|---|---|---|
| Bajaj | $`R-e^{-1}-\mathbb E[a_T]`$ | $`R+e^{-1}-\mathbb E[a_T]`$ |
| Kjos-Hanssen | $`R-1`$ | $`R+1-\mathbb E[4/(T-R+4)]`$ |

Only the immediate loss at $`R=1`$ with Max starting gives zero.
The same leading formula holds on even and odd turns. A first hit is
possible only on turns of the same parity as $`R`$, so the cumulative
probability stays constant on intervening turns.

## Five ballots and a fair start

**Certified computation.** With three ABC ballots, one BCA and one CAB,
$`R=2`$. The [integer calculation](../scripts/run_first_passage.py)
gives the following outward bounds for $`A`$.

| Starting player | Bajaj | Kjos-Hanssen |
|---|---:|---:|
| Fair draw | 1.912580607 to 1.912582668 | 1.898030072 to 1.898036097 |
| Max | 1.528227721 to 1.528229368 | 1 exactly |
| Min | 2.296933492 to 2.296935967 | 2.796060145 to 2.796072194 |

Thus the fair-start survival probabilities have leading terms about
$`1.52602/\sqrt h`$ and $`1.51441/\sqrt h`$, respectively. The limiting
ratio of Kjos-Hanssen survival to Bajaj survival lies between 0.99239
and 0.99240. Thus survival under Kjos-Hanssen is about **0.76% less
likely** in the limit. The difference in cumulative loss probabilities
tends to zero.

| Turns | Bajaj ever lost | Kjos-Hanssen ever lost | Higher |
|---:|---:|---:|---|
| 4 | 0.16666667 | 0.24218750 | Kjos-Hanssen |
| 12 | 0.51006090 | 0.51288318 | Kjos-Hanssen |
| 14 | 0.54915832 | 0.54907200 | Bajaj |
| 20 | 0.62849873 | 0.62522955 | Bajaj |
| 318 | 0.91329283 | 0.91329095 | Bajaj |
| 320 | 0.91356971 | 0.91357052 | Kjos-Hanssen |
| 1,000 | 0.95148743 | 0.95169020 | Kjos-Hanssen |
| 8,192 | 0.98312456 | 0.98324182 | Kjos-Hanssen |

The ordering changes exactly twice, at 14 and 320. The
[last-crossover proof](LAST_CROSSOVER.md) checks the signs through
32,768 by integer intervals and controls all later turns by a uniform
bound on the error in the comparison. For other radii see the
[general verifier and table](RADIUS_CROSSOVERS.md).

## Proof of the survival asymptotic

### Compare surviving paths to a fair walk

Let $`W_n`$ be a simple symmetric walk from zero. For a positive integer
$`d`$, write $`q_n(d)`$ for the chance it stays strictly below $`d`$
through step $`n`$. Set $`q_n(d)=0`$ for $`d\le0`$. Reflection of the
path after its first hit of $`d`$ pairs paths ending below $`d`$ after
a hit with paths ending above $`d`$. Symmetry gives

```math
q_n(d)=\Pr(-d\le W_n < d).
```

There are $`d`$ sites with the right parity in this interval. By the
central binomial bound and [Stirling's formula](https://dlmf.nist.gov/5.11.E1),
$`q_n(d)=O(d/\sqrt n)`$ and, uniformly for
$`1\le d\le b_n`$ with any $`b_n=o(\sqrt n)`$,

```math
q_n(d)=\sqrt{\frac{2}{\pi n}}\,d(1+o(1)).
```

Indeed, the binomial masses at these sites differ from the central mass
by a relative $`O((1+d^2)/n)`$, by multiplying adjacent mass ratios.

Couple either process to fresh fair signs. On link $`i`$ force a flip
with probability $`1/i`$ for Bajaj or $`1/(K_i+1)`$ for Kjos-Hanssen.
Otherwise take the fresh sign. This realizes exactly the required
switching probabilities. Use separate independent uniforms for forcing
and for the fair signs.

**Coupling bound.** Except on an event of probability $`O(h^{-3})`$,
there are at most $`C\log h`$ forced links up to $`h`$ for a fixed $`C`$.
For Kjos-Hanssen the conditional probability of a one is at least
$`1/4`$, since $`K_i\ge1`$. In particular
$`\mathbb E[2^{-K_i}]\le(7/8)^{i-1}/2`$ by conditioning successively.
Markov's inequality bounds $`\Pr(K_i < i/8)`$ exponentially in $`i`$
because $`2^{1/8}(7/8) < 1`$. A union bound therefore gives
$`K_i\ge i/8`$ at all times from $`C_0\log h`$ onward except with
probability $`O(h^{-3})`$, for large enough $`C_0`$. After that time,
the same forcing uniforms bound the number of forced links in either
rule by a sum $`N`$ of independent Bernoulli variables with probabilities
$`\min(1,8/i)`$. Since $`\mathbb E[2^N]\le\exp(\sum_{i=1}^h8/i)=O(h^8)`$,
another application of Markov's inequality proves the bound.

Consequently the partial sums on any segment differ from those of
fresh fair signs by at most $`b_h=O(\log h)`$ with the stated exception.
Include two extra units for the initial sign and take integer bounds.
Comparison from the start gives
$`\Pr(T>h)=O_R(\log h/\sqrt h)`$, so $`T`$ is finite almost surely.

Now split at $`m=\lfloor h^{1/3}\rfloor`$. On survival to that time
put $`d=R-S_m`$. Future fair signs are independent of the past.
Sandwich survival through $`h`$ between the expectations

```math
\mathbb E[\mathbf{1}_{T>m} q_{h-m}(d-b_h)]
\quad\text{and}\quad
\mathbb E[\mathbf{1}_{T>m} q_{h-m}(d+b_h)]
```

up to additive $`O(h^{-3})`$. This uses inclusions outside the exceptional
event and does not condition the fresh signs on that event. The largest
distance is at most $`R+m+b_h=o(\sqrt h)`$. Replacing either shifted
distance, truncated at zero, by $`d`$ costs at most
$`b_h\Pr(T>m)=o(1)`$ in expected distance. By the uniform estimate for
$`q`$, it remains to show

```math
\mathbb E[(R-S_m)\mathbf{1}_{T>m}]\longrightarrow A.
```

### Evaluate the expected distance by stopping a martingale

For each process take a martingale $`M_i`$ whose difference from $`S_i`$
is bounded by one. Write $`M_T=R-c_T`$. Stopping at $`T\wedge m`$ gives

```math
\mathbb E[(R-S_m)\mathbf{1}_{T>m}]
=R-\mathbb E M_1-\mathbb E[c_T\mathbf{1}_{T\le m}]
+\mathbb E[(M_m-S_m)\mathbf{1}_{T>m}].
```

The last term tends to zero by the survival bound. Thus
$`A=R-\mathbb E M_1-\mathbb E c_T`$.

**Bajaj.** Integration by parts gives $`i a_i=1-a_{i+1}`$,
$`a_1=1-e^{-1}`$ and $`0 < a_i\le1/i`$. Given the past through turn
$`i`$, the next sign has conditional mean $`-X_i/i`$. Therefore

```math
M_i=S_i-a_i X_i
```

has conditional mean at step $`i+1`$ equal to its current value.
The starting value is $`s/e`$ and the sign at a first hit is positive,
so $`c_T=a_T`$.

**Kjos-Hanssen.** Use

```math
M_i=S_i+\frac{2s(1-B_i)}{K_i+2}.
```

To check this, let $`k=K_i`$ and $`p=(k+2)/(2k+2)`$. After a one, the
conditional mean of $`(M_{i+1}-S_i)/s`$ equals
$`1-2p+2p/(k+2)=0`$. After a zero it equals
$`2p-1+2(1-p)/(k+2)=2/(k+2)`$. This proves the martingale identity.
The starting value is $`s`$. A Max-first hit ends in a one and has
$`c_T=0`$. A Min-first hit ends in a zero with $`K_T=(T-R)/2`$, giving
$`c_T=4/(T-R+4)`$. This proves the constants in the theorem.

## Which coefficient is smaller?

### Fixed starting player

For Max first and $`R\ge2`$, Bajaj's coefficient is at least
$`R-1/e-1/R>R-1`$, so Kjos-Hanssen is faster. If $`R=1`$, both hit
on the first turn.

For Min first under Kjos-Hanssen write $`J=K_T`$, so $`T=2J+R`$.
The probability $`J=1`$ is $`(3/4)(1/4)^R`$, since at least $`R+1`$
zeros must follow the first one. Hence

```math
\mathbb E\frac{2}{J+2}
\le\frac12+\frac16\Pr(J=1)\le\frac{17}{32}.
```

Kjos-Hanssen's coefficient is at least $`R+15/32`$, strictly larger
than Bajaj's upper bound $`R+1/e`$. This proves the Min-first row and
also the fair-start result at radius one.

### Fair start

Averaging the assignments gives

```math
A_B=R-D_B,\qquad D_B=\mathbb E_{\mathrm{fair}}[a_T],
\qquad
A_K=R-D_K,\qquad D_K=\mathbb E_{-}\frac1{J+2}.
```

The expectation for $`D_B`$ uses Bajaj's process. The one for $`D_K`$
uses Kjos-Hanssen's process with Min first. We prove $`D_K>D_B`$
for every $`R\ge2`$.

**Upper bound for Bajaj.** For $`\theta>0`$ set
$`x=1/\cosh\theta`$ and $`u=\tanh\theta`$. The positive process

```math
Z_i=x^i e^{\theta S_i}(1-a_i u X_i)
```

is a supermartingale. In fact $`xe^{\theta X}=1+uX`$ for either sign.
The conditional mean at the next step, divided by
$`x^i e^{\theta S_i}`$, is
$`1-a_i u X_i-a_{i+1}u^2`$. Its initial expectation under a fair draw
is $`1-a_1u^2\le1`$. Stop at $`T\wedge n`$, keep only the contribution
from hits by $`n`$, then pass to the limit. Since $`T\ge R`$,

```math
\mathbb E[x^T]\le\frac{e^{-R\theta}}{1-1/R}.
```

Integrating against $`dx/x`$ on $`(0,1)`$ gives a bound on
$`\mathbb E[1/T]`$. The substitution above uses
$`-dx/x=\tanh\theta\,d\theta\le\theta\,d\theta`$. Consequently

```math
R^2 D_B\le R^2\mathbb E[1/T]\le\frac{R}{R-1}.
```

**Lower bound for Kjos-Hanssen.** With Min first, let $`G_j`$ count
the zeros after the $`j`$-th one and before the next one. The
[gap law](ADVERSARIAL_BALLOTS.md#long-games) makes these counts
independent, each of mean one. Write $`V_j=\sum_{i=1}^j(G_i-1)`$.
The attack balance just before the next one is $`V_j`$, its maximum
during that gap. Thus $`J`$ is the first $`j`$ with $`V_j\ge R`$.

Let $`0 < u\le1/3`$, $`z=1+u`$. The gap generating function gives

```math
m_j=\mathbb E[z^{G_j-1}]=\frac{r_j}{1-u^2},\qquad
r_j=1-\frac{2u^2}{2+j(1-u)}\ge1-\frac{4u^2}{4+j}.
```

Each $`m_j\ge1`$ by convexity. The martingale
$`z^{V_j}/\prod_{i=1}^j m_i`$ stopped at $`J`$ has expectation one.
Indeed, stop first at $`J\wedge n`$. On $`J>n`$ the residual contribution
is bounded by $`z^R\Pr(J>n)`$, which tends to zero. Conditional on a
crossing at gap $`j`$ and on the preceding gaps, the overshoot $`V_J-R`$
has a geometric tail with continuation probability $`j/(2j+2)\le1/2`$.
This follows from the memoryless positive part of the gap law. Its
conditional $`z`$-moment is at most $`1/(1-u)`$.

For $`j\ge12`$ use $`r_j\ge1-u^2/4`$. Any initial segment of the
first eleven factors has product at least $`1-5u^2`$, since
$`\sum_{j=1}^{11}4/(4+j) < 5`$. With $`x=(1-u^2)/(1-u^2/4)`$,
the reciprocal product of the $`m_i`$ through $`J`$ is at most
$`x^J/(1-5u^2)`$. Combining the bounds in the stopped identity gives

```math
1\le\frac{z^R\,\mathbb E[x^J]}{(1-u)(1-5u^2)}.
```

Now $`D_K=\int_0^1 x\,\mathbb E[x^J]\,dx`$. Integrate just over
the range of $`x`$ corresponding to $`0\le u\le1/3`$. Use
$`-xx'(u)\ge(3/2)u(1-u^2)`$ and $`z^{-R}\ge e^{-Ru}`$.
Since $`(1-u^2)(1-u)(1-5u^2)\ge1-u-6u^2`$ on this interval, and
the latter polynomial is nonpositive beyond it,

```math
D_K\ge\frac32\int_0^\infty u e^{-Ru}(1-u-6u^2)\,du
=\frac{3}{2R^2}\left(1-\frac2R-\frac{36}{R^2}\right).
```

At $`R=16`$ the lower bound on $`R^2D_K`$ is $`1.1015625`$, above the
upper bound $`16/15`$ on $`R^2D_B`$. The lower bound increases and the
upper bound decreases thereafter. This proves the comparison for all
$`R\ge16`$.

### Finite certificate for the remaining radii

For $`2\le R\le15`$ the [recorded intervals](../results/first_passage.json)
strictly separate the coefficients using 512 steps. The smallest
certified separation exceeds 0.0018 at radius 15. The same calculation
also checks radius one.

Run `python scripts/run_first_passage.py` to reproduce the bounds and
the longer radius-two comparison. The [code](../scripts/run_first_passage.py)
propagates live mass on pairs of the number of ones and the latest bit,
absorbing a path the first time $`s(2K_i-i)=R`$. It uses integers in
units of $`10^{-22}`$, rounding every transition downward. The discarded
mass is recorded. Thus the stored hits and survivors are lower bounds,
and the total discarded mass bounds the error of any one event.

For the expectation of $`c_T`$, use the stored hits and let discarded
mass contribute between zero and its full weight. For known surviving
mass at the cutoff $`N`$, the future correction per path is at most
$`1/(N+1)`$ for Bajaj and $`4/(N+1-R+4)`$ for Kjos-Hanssen with Min
first. For Max first under Kjos-Hanssen the correction vanishes.
The bounds for $`a_i`$ start with $`0\le a_{N+1}\le1/(N+1)`$
and use the backward recurrence with outward rounding. All comparisons
use integer or rational bounds. Only the supplemental scaled survival
estimates use floating point.
