# The last crossover is turn 320

**Theorem (computer-assisted).** Start the [Hasse game](HASSE_PATHS.md)
at uniqueness radius two. Assign the first bit to either player with
equal probability, once at the start. Allow the attacker to play the
reverse of the initial winner and the defender to play the initial
winner. Count a tie as a loss even if the lead is later recovered.
Write $`L_B(h)`$ and $`L_K(h)`$ for the probability of at least one
loss by turn $`h`$ under [Bajaj's rule](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness)
and [Kjos-Hanssen's rule](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness#191373).

| Turns | Rule with the higher probability of ever losing |
|---|---|
| 0 and 1 | Equal, both zero |
| 2 through 13 | Kjos-Hanssen |
| 14 through 319 | Bajaj |
| 320 onward | Kjos-Hanssen |

The [asymptotic comparison](FIRST_PASSAGE.md) gives the eventual winner.
To locate the **last** change of order, we need a bound valid at every
later time. We prove such a bound from 32,768 on and check the finite
prefix by integer arithmetic.

## Finite part

Let $`X_t`$ be $`+1`$ on an attack and $`-1`$ on a defense. Put
$`S_t=\sum_{i=1}^t X_i`$ and $`T=\inf\{t:S_t=2\}`$. Under optimal play
the signed height is $`2-S_t`$, so $`L(h)=\Pr(T\le h)`$. A first hit is
possible only on an even turn. In particular turn 319 has the same
cumulative probabilities as 318.

The [certificate](../results/last_crossover.json) gives these differences,
rounded here to twelve decimal places.

| Turn | $`L_K-L_B`$ |
|---:|---:|
| 12 | +0.002822283063 |
| 14 | −0.000086324429 |
| 318 | −0.000001884532 |
| 320 | +0.000000810409 |

Run `python scripts/prove_last_crossover.py` from the repository root.
The [verifier](../scripts/prove_last_crossover.py) checks all signs from
turn 2 through $`N=32768`$. It propagates both first-player assignments
separately and then averages them. The live states are indexed by the
number of ones and the last bit. At each step it takes out first hits,
rounds probability masses down to integer multiples of $`10^{-22}`$ and
accounts for all discarded mass. A lower bound on a survival probability
is the sum of retained live masses. Adding all discarded mass gives an
upper bound. Each strict inequality uses disjoint intervals.

The same recursion supplies two inputs to the analytic part. Write
$`U(h)=1-L(h)`$. The first input is

```math
U_B(8192),\ U_K(8192) < 0.017.
```

The second concerns the correction at a hit, defined next.

## A finite-time identity

Let $`B_t`$ be the bit at turn $`t`$, with $`B_1=1`$, $`K_t`$ the number
of ones through turn $`t`$ and $`s=X_1`$, so $`X_t=s(2B_t-1)`$. The flip probabilities are
$`(t+1)/(2t)`$ and $`(K_t+2)/(2K_t+2)`$, respectively. Use the corrections
from the [stopped martingales](FIRST_PASSAGE.md#evaluate-the-expected-distance-by-stopping-a-martingale),

```math
b_t^{B}=a_t X_t,\qquad a_t=\int_0^1 v^{t-1}e^{v-1}\,dv,\qquad
b_t^{K}=-\frac{2s(1-B_t)}{K_t+2}.
```

In either process $`M_t=S_t-b_t`$ is a martingale. At a first hit
$`b_T^B=a_T\in[0,1/T]`$ and $`b_T^K`$ is zero for Max first and
$`4/(T+2)`$ for Min first. Write $`D_B,D_K`$ for the respective
expectations of $`b_T`$. The second certified input is

```math
D_K-D_B>0.0144.
```

Indeed, $`D_K-D_B=A_B-A_K`$ for the fair-start constants in the
[first-passage proof](FIRST_PASSAGE.md#finite-certificate-for-the-remaining-radii).
The integer calculation bounds the two expectations including the
uncomputed tail, using $`a_t=(1-a_{t+1})/t`$ and $`0\le a_t\le1/t`$.

### Compare to a simple symmetric walk

Fix even $`n\ge N`$. For the reference walk $`W`$ starting at zero,
let $`p_r(d)=\Pr(W_r=d)`$ and let $`q_r(d)`$ be the probability of
staying strictly below $`d`$ for $`r`$ steps, with $`q_r(0)=0`$.
Write $`P=p_n(0)`$. At time $`t`$ before a hit, let $`d=2-S_t`$ and
$`r=n-t`$. They have the same parity. For $`r\ge1`$ and $`x=\pm1`$,

```math
q_{r-1}(d-x)=q_r(d)-x p_r(d),\qquad
p_{r-1}(d-x)=(1+xd/r)p_r(d).
```

The first identity follows from the reflection formula
$`q_r(d)=\Pr(-d\le W_r < d)`$ by comparing the two possible first
steps. The second follows by taking ratios of binomial masses. Both
hold also at $`d=r=1`$, where a hit on the next step is possible.

Stop the following quantity at $`T\wedge n`$.

```math
F_t=q_r(d)+b_t p_r(d).
```

Write $`\mathbb E_t`$ for conditional expectation given the history.
The martingale relation says $`\mathbb E_t(b_{t+1}-b_t)=\mathbb E_t X_{t+1}`$.
Substituting the two walk identities therefore cancels the terms of
first degree in the next sign, leaving

```math
\mathbb E_t(F_{t+1}-F_t)=\frac{d}{r}p_r(d)\,c_t,\qquad
c_t=\mathbb E_t[b_{t+1}X_{t+1}].
```

For Bajaj, $`c_t=a_{t+1}\ge0`$. For Kjos-Hanssen the product is nonzero
only when the next bit is zero. Its conditional expectation satisfies

```math
0\le c_t=\frac{2\Pr(B_{t+1}=0\mid\mathcal F_t)}{K_t+2}
\le\frac1{K_t+1},
```

where $`\mathcal F_t`$ denotes the history. Let $`G`$ be the sum over
$`1\le t\le n-1`$ of the expectations of these drifts times
$`\mathbf{1}_{\{T>t\}}`$. At a hit $`F_T=b_T p_{n-T}(0)`$. On survival
$`F_n=1`$. Telescoping gives the exact identity

```math
U(n)=\mathbb E F_1+G-
\mathbb E[b_T p_{n-T}(0)\mathbf{1}_{\{T\le n\}}].
```

For Kjos-Hanssen $`b_1=0`$, hence $`\mathbb E F_1=q_n(2)`$.
For Bajaj the fair average gives
$`\mathbb E F_1=q_n(2)+2a_1 p_n(2)/n\ge q_n(2)`$.
This common reference term will cancel in the comparison.

## Uniform bounds for every even n from 32,768 onward

We will use

```math
P\ge\frac1{\sqrt{2n}},\qquad
\frac{p_r(d)}{P}\le\sqrt{\frac nr}\quad(1\le r\le n),
\qquad d\,p_r(d)\le1\quad(d\ge1).
```

For even $`r\ge2`$, the central mass is maximal, and
$`p_{r+2}(0)/p_r(0)=(r+1)/(r+2)`$ shows that $`\sqrt r\,p_r(0)`$
increases along even indices. Start at $`r=2`$ for the first bound.
For odd $`r`$, the maximum is $`p_r(1)=p_{r+1}(0)`$.
For the last bound, when $`p_r(d)>0`$ all $`d+1`$ sites of the same
parity from $`-d`$ through $`d`$ have mass at least $`p_r(d)`$.

### Lower bound for Bajaj

Discard the nonnegative drift. For hits at $`t\le n/2`$, the excess
of $`p_{n-t}(0)/P`$ above one is at most $`t/n`$, since
$`(1-u)^{-1/2}\le1+u`$ on $`0\le u\le1/2`$. Multiplying by
$`a_t\le1/t`$ costs at most $`1/n`$ in expectation. For later hits use
$`a_t\le2/n`$, $`p_{n-t}(0)\le1`$ and
$`\Pr(T>n/2)\le U_B(8192) < 0.017`$. Thus

```math
U_B(n)\ge q_n(2)-P\left(D_B+\frac1n+0.034\sqrt{\frac2n}\right).
```

### Upper bound for Kjos-Hanssen

At any hit by $`n`$, the even central mass $`p_{n-T}(0)`$ is at least
$`P`$. The omitted expectation of $`b_T`$ for $`T>n`$ is at most
$`2/n`$, since only the Min-first half can contribute. Therefore

```math
U_K(n)\le q_n(2)-P(D_K-2/n)+G_K.
```

We bound $`G_K`$ in two parts. First, two auxiliary estimates hold for
all $`t\ge1`$.

1. **Expected distance on surviving paths.** The fair initial mean of
   $`M_1`$ is zero. Stopping at $`T\wedge t`$ gives
   $`\mathbb E[(2-M_t)\mathbf{1}_{\{T>t\}}]\le2`$ because the stopped
   distance at a hit is nonnegative. Since $`d=2-M_t-b_t`$, only the
   Max-first half needs an upward adjustment, by at most $`2/3`$. Thus
   $`\mathbb E[d\mathbf{1}_{\{T>t\}}]\le 2+1/3`$.

2. **Too few ones.** The martingale
   $`Y_t=sM_t=2K_t-t+2(1-B_t)/(K_t+2)`$ starts at one. Its increments
   have absolute value at most one, as a repeated bit gives magnitude
   one and a flip gives $`K_t/(K_t+2)`$. On $`K_t < t/4`$ we have
   $`Y_t-1\le-t/2`$. For a conditionally centered increment $`Z`$ in
   $`[-1,1]`$, convexity gives
   $`\mathbb E_t e^{-Z/2}\le\cosh(1/2)\le e^{1/8}`$.
   Iteration and Markov's inequality then give
   $`\Pr(K_t < t/4)\le e^{-t/8}\le (8/9)^t`$.

**Early drift, $`1\le t\le n/2`$.** On $`K_t\ge t/4`$ use
$`c_t\le4/t`$. On the exceptional event use $`c_t\le1/2`$ and
$`d\le t+2`$. The two estimates above give

```math
\mathbb E[d c_t\mathbf{1}_{\{T>t\}}]\le
\frac{10}{t}+\frac{t+2}{2}(8/9)^t.
```

Since $`p_r(d)/(rP)\le(n/r)^{3/2}/n`$ and
$`(1-u)^{-3/2}\le1+4u`$ on $`0\le u\le1/2`$ by convexity, we obtain

```math
\frac{G_{\mathrm{early}}}{P}
\le\frac1n\sum_{t=1}^{n/2}(1+4t/n)
\left(\frac{10}{t}+\frac{t+2}{2}(8/9)^t\right)
\le\frac{10(3+\log n)+45}{n}.
```

Here the harmonic sum is at most $`1+\log n`$. The geometric part
inside the sum, extended to infinity, is $`44+2736/n < 45`$ by summing
the zeroth, first and second moments of $`(8/9)^t`$.

**Late drift, $`n/2 < t < n`$.** Survival is at most
$`U_K(8192) < 0.017`$. Splitting at $`K_t=t/4`$ as before gives

```math
\mathbb E[c_t\mathbf{1}_{\{T>t\}}]\le
\frac{4(0.017)}{t}+e^{-t/8}\le\frac{0.069}{t}.
```

Indeed $`e^{-t/8}\le3072/t^3\le0.001/t`$ for $`t\ge16384`$.
Use $`d p_r(d)\le1`$ and sum by partial fractions,

```math
\frac{G_{\mathrm{late}}}{P}
\le0.069\sqrt{2n}\sum_{t=n/2+1}^{n-1}\frac1{t(n-t)}
\le0.069\sqrt{\frac2n}(1+\log n).
```

The final sum before multiplication is
$`(H_{n-1}-2/n)/n`$, where $`H_j`$ is the $`j`$-th harmonic number.

## No later crossing

Subtract the bounds. Since $`L_K-L_B=U_B-U_K`$,

```math
\frac{L_K(n)-L_B(n)}{P}\ge D_K-D_B-E(n),
```

```math
E(n)=\frac{10(3+\log n)+48}{n}
+\left(0.034+0.069(1+\log n)\right)\sqrt{\frac2n}.
```

Both terms decrease for $`n\ge N`$. At $`N=2^{15}`$, use
$`\log N < 11`$ and $`\sqrt{2/N}=1/128`$. Hence

```math
E(n)\le\frac{188}{32768}+\frac{0.862}{128}
=0.0124716796875 < 0.0144 < D_K-D_B.
```

This proves a strictly positive difference for all even $`n\ge N`$.
The odd turns inherit the preceding even value. Together with the
finite certificate this proves that **320 is the last crossover**.
The statement concerns the fair-start probability of ever losing at
radius two. The [general proof](RADIUS_CROSSOVERS.md) extends the
calculation to any positive integer radius with the same fair start.
