# Two changes of order are unavoidable

**Theorem.** In the [fair-start game](RADIUS_CROSSOVERS.md), at every
integer radius $`R\ge2`$, Kjos-Hanssen gives the higher cumulative loss
probability on turn $`R`$, Bajaj gives the higher probability on some
later turn, and Kjos-Hanssen gives the higher probability on all
sufficiently late turns. For $`R\ge5`$ the intermediate turn can be
taken at or before $`3R`$. This proves that the last crossover exists.
There are [exactly two for all sufficiently large radii](TWO_CROSSOVERS.md).
The exact count for every radius remains open here.

Write $`T`$ for first loss and $`L(h)=\Pr(T\le h)`$. At $`h=R`$
only a run of attacks can hit. Bajaj forces a flip after the first
bit. Kjos-Hanssen permits such a run with probability

```math
L_K(R)=\frac12\prod_{j=1}^{R-1}\frac{j}{2j+2}
=\frac{1}{R\,2^R}>0=L_B(R).
```

The [first-passage comparison](FIRST_PASSAGE.md#fair-start) supplies
the eventual strict inequality in the same direction. It remains to
find just one turn with $`L_B(h)>L_K(h)`$.

For $`2\le R\le255`$ the [finite check](../scripts/crossover_witnesses.py)
compares cumulative first-hit masses at $`h=R+12`$ for $`R=2,3,4`$
and $`h=3R`$ for the rest. It rounds down all probabilities in the
[integer recursion](RADIUS_CROSSOVERS.md#why-the-algorithm-terminates)
and adds all discarded mass to the Kjos-Hanssen side. Even then the
Bajaj lower bound exceeds the Kjos-Hanssen upper bound in every case.
At scale $`10^{36}`$ the smallest certified lower bound on
$`L_B/L_K-1`$ exceeds 0.000157, at radius two on turn 14.
Run `python scripts/crossover_witnesses.py` to reproduce the check.

## A weighted comparison for every larger radius

Take $`R\ge256`$ and $`N=3R`$. For $`0 < u < 1`$ let
$`\theta_u=\frac12\log((1+u)/(1-u))`$, $`x_u=\sqrt{1-u^2}`$ and

```math
w_u(t)=e^{\theta_u R}x_u^t.
```

At $`u=1/2`$ we will prove

```math
\mathbb E_B[w_u(T)\mathbf{1}_{\{T\le N\}}]>\mathbb E_K[w_u(T)].
```

The weights are positive and decreasing. The truncated expectation
equals $`w_u(N)L(N)+\sum_{t=1}^{N-1}(w_u(t)-w_u(t+1))L(t)`$.
Therefore the inequality forces $`L_B(t)>L_K(t)`$ for some $`t\le N`$.

### A lower bound for Bajaj

For each $`u`$ set $`d_N=0`$ and work backwards,

```math
d_t=\frac{1-d_{t+1}}{t(1-u^2d_{t+1})},
\qquad P_t=\prod_{i=1}^t(1-u^2 d_i).
```

We have $`0\le d_t\le1/t`$. The following positive martingale has
mean one under a fair opening assignment,

```math
Z_t=\frac{x_u^t e^{\theta_u S_t}(1-u d_t X_t)}{P_t}.
```

Indeed, $`x_u e^{\theta_u X}=1+uX`$ for either move sign. The
conditional mean of $`X_{t+1}`$ is $`-X_t/t`$. Expanding the next
factor and taking conditional expectations gives
$`(1-u^2d_{t+1})(1-u d_t X_t)`$. At turn one, averaging over the
two signs gives $`\mathbb E Z_1=1`$.

Stop at $`T\wedge N`$ and multiply by $`P_N`$. On a hit, $`X_T=1`$
and $`P_N/P_T\le1`$, so the hit contribution is at most the
truncated expectation of $`w_u(T)`$. On survival the contribution
is the expectation of $`x_u^N e^{\theta_u S_N}`$ restricted to
$`S_N < R`$ and no earlier hit. Compare this integrand for $`u=1/2`$
to the one for $`v=1/3`$. Their ratio on survival is at most

```math
\left(\sqrt{3/2}\,(27/32)^{3/2}\right)^R < (19/20)^R.
```

At $`v`$ the unrestricted expectation is at most one by the same
martingale at $`N`$ with $`d_N=0`$. Thus at $`u=1/2`$ the truncated
expectation is at least $`P_N-(19/20)^R`$.

To bound $`P_N`$, insert $`d_{t+1}\le1/(t+1)`$ into the decreasing
recursion to get $`d_t\ge4/(4t+3)`$ for $`t < N`$. Substitution again
gives $`d_1\le7/10`$, $`d_2\le11/28`$ and $`d_3\le5/18`$. Hence
$`P_3>69/100`$. For $`t\ge4`$, concavity gives
$`1-d_t/4\ge1-1/(4t)\ge((t-1)/t)^{1/4}`$. Multiplication yields

```math
\mathbb E_B[w_{1/2}(T)\mathbf{1}_{\{T\le N\}}]
>0.69 R^{-1/4}-0.95^R.
```

### An upper bound for Kjos-Hanssen

Let $`G_j`$ be the number of zeros between ones $`j`$ and $`j+1`$.
The [gaps](ADVERSARIAL_BALLOTS.md#long-games) are independent. With
$`q_j=j/(2j+2)`$, a gap is zero with probability $`q_j`$ and has
mass $`(1-q_j)^2 q_j^{k-1}`$ at each $`k\ge1`$. Summing the geometric
series gives

```math
r_j^+=\mathbb E[(1+u)(1-u)^{G_j}]
=1-\frac{2u^2}{2+j(1+u)},
```

```math
r_j^-=\mathbb E[(1-u^2)(1+u)^{G_j-1}]
=1-\frac{2u^2}{2+j(1-u)}.
```

For each sign form the product $`Z_m^\pm`$ of the first $`m`$ random
factors inside its expectation, each divided by its own $`r_j^\pm`$.
These are nonnegative martingales of mean one. The stopping indices
below are finite almost surely by the [first-passage bound](FIRST_PASSAGE.md#compare-surviving-paths-to-a-fair-walk).
At each index the expectation is at most one by truncation and Fatou's lemma.

**Attacker first.** When the $`(m+1)`$-st one arrives, the balance is
$`1+\sum_{j=1}^m(1-G_j)`$. Let $`J`$ be the first such index $`m`$
at which it reaches $`R`$. Then $`J\ge R-1`$. Counting the ones
and zeros at the hit gives
$`w_u(T)=(1+u)Z_J^+\prod_{j=1}^J r_j^+`$.
At $`u=1/2`$,

```math
\mathbb E_{K,+}w_{1/2}(T)
\le\frac32\prod_{j=1}^{R-1}\frac{j+1}{j+4/3}
\le\frac32(2/R)^{1/3}.
```

For the last step cube each factor and use
$`(1+1/(3(j+1)))^3\ge1+1/(j+1)`$.

**Defender first.** Now $`V_m=\sum_{j=1}^m(G_j-1)`$ is the balance
at the end of gap $`m`$. Let $`J`$ be the first index with
$`V_J\ge R`$. The first hit occurs inside that gap at $`T=2J+R`$.
Conditional on the previous gaps and on crossing in gap $`j`$, the
overshoot $`V_j-R`$ has geometric continuation probability $`q_j`$.
Thus the conditional expectation of $`(1+u)^{V_j-R}`$ is

```math
\rho_j=\frac{1-q_j}{1-(1+u)q_j}=\frac{j+2}{2+j(1-u)}.
```

In particular for any set of indices $`A`$,

```math
\mathbb E_{K,-}[w_u(T)\mathbf{1}_{\{J\in A\}}]
=\mathbb E_{K,-}\left[Z_J^-\mathbf{1}_{\{J\in A\}}
\frac{\prod_{j=1}^J r_j^-}{\rho_J}\right].
```

Indeed the unnormalized product is $`(1-u^2)^J(1+u)^{V_J}`$,
while $`w_u(T)=(1-u^2)^J(1+u)^R`$. At $`u=1/2`$ the product of
the means is $`4/(J+4)`$ and its ratio to $`\rho_J`$ is $`2/(J+2)`$.
This bounds the contribution on $`J\ge R/5`$ by $`10/R`$.

On $`J < R/5`$ we have $`T < 7R/5`$. Compare to $`v=2/3`$. The
last expectation identity gives $`\mathbb E_{K,-} w_v(T)\le1`$
since the product of means is at most one and $`\rho_J\ge1`$.
On the specified event,

```math
\frac{w_{1/2}(T)}{w_v(T)}\le
\left(\sqrt{3/5}\,(27/20)^{7/10}\right)^R < 0.96^R.
```

### Put the bounds together

Averaging the two assignments now gives

```math
\mathbb E_K w_{1/2}(T)
\le\frac34(2/R)^{1/3}+5/R+0.96^R/2
< 0.69 R^{-1/4}-0.95^R.
```

For the strict inequality move $`0.95^R`$ left and multiply by
$`R^{1/4}`$. All four terms decrease from $`R=256`$ onward. At 256
the first is $`(3/4)2^{-1/3} < 0.6`$, the second is $`5/64`$, and
the exponential terms together are less than $`0.001`$. This proves
the weighted comparison and hence the intermediate reversal.
