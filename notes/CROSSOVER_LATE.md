# Why the late crossover is unique for large radii

Use the [fair-start rules](RADIUS_CROSSOVERS.md) and write $`R`$ for the
positive integer radius. Let $`S_t`$ be attack turns minus defense turns,
$`T`$ the first time this balance reaches $`R`$, and $`L_X(n)=\Pr_X(T\le n)`$
for $`X=B`$ (Bajaj) or $`X=K`$ (Kjos-Hanssen). Put
$`F(n)=L_K(n)-L_B(n)`$. A hit is possible only when
$`n\equiv R\pmod 2`$. We work on this parity throughout, since each
intervening turn repeats the previous value.

**Theorem.** For all sufficiently large $`R`$ there is exactly one
change of strict sign from $`R^2/\log R`$ onward. More precisely,

- $`F(n) < 0`$ for $`R^2/\log R\le n\le R^3\log R`$.
- $`F(n)-F(n-2)>0`$ for $`R^3\log R\le n\le 5R^3\log R`$.
- $`F(n)>0`$ for $`n\ge 5R^3\log R`$.

This allows an equality at the transition. A [weighted comparison](EFFECTIVE_LATE.md)
gives explicit cutoffs for uniqueness and is used in the [proof for all
radii](EFFECTIVE_CROSSOVERS.md). All logarithms here are natural.
The key estimate concerns the probability of a **first hit
at a specified turn**, which controls the discrete increment of $`F`$.

## Signs outside the transition interval

Write $`p_r(d)`$ for the probability of position $`d`$ after $`r`$ steps
of a simple symmetric walk from zero. Let $`P=p_{n+(n\bmod 2)}(0)`$.
We use the notation and estimates of the
[asymptotic calculation](CROSSOVER_ASYMPTOTICS.md). In particular,
$`D_X`$ is the expected martingale correction at a hit under rule $`X`$,
$`\Delta=D_K-D_B=R^{-2}+O(R^{-3}\log R)`$, and $`c=c_K-c_B`$ is the
constant in the drift comparison there.

Keeping the exact factor $`h_n(R)=R p_n(R)/n`$ in the drift and
boundary estimates of sections 2 and 3 of that calculation gives,
uniformly for $`n\ge R^2/\log R`$,

```math
\frac{n F(n)}{R P}
=\frac{n\Delta}{R}
-\frac{p_n(R)}{P}(\log n+c)
+O\!\left(\frac{\log^2 n}{R}+\frac{1}{\sqrt n}\right).
```

For $`R^2/\log R\le n\le R^3\log R`$ the ratio satisfies

```math
\log\frac{p_n(R)}{P}=-\frac{R^2}{2n}+o(1).
```

Indeed, start at $`i=n\bmod 2`$, where $`p_n(i)=P`$. Each step from
$`i`$ to $`i+2`$ adds
$`\log((n-i)/(n+i+2))=-2(i+1)/n+O((i+1)^2/n^2)`$.
The total error is $`O(R^3/n^2+1/n)=o(1)`$.

Up to $`R^2`$ the ratio is therefore at least $`R^{-1/2}/2`$. The
negative term dominates both $`n\Delta/R=O(1/R)`$ and the displayed
error. From $`R^2`$ to $`R^3\log R`$ the ratio is at least
$`e^{-1/2}-o(1)`$, while $`n\Delta/R\le(1+o(1))\log R`$.
Since $`2e^{-1/2}>1`$, the sign remains negative.

For $`z=n/R^3\ge5\log R`$, the
[uniform expansion](CROSSOVER_ASYMPTOTICS.md#4-locate-the-final-reversal)
gives
$`nF(n)/(R P)=z-\log z-3\log R-c+O(z\log R/R)`$.
This is positive throughout that range, since $`3\log R\le3z/5`$
and $`(\log z)/z=o(1)`$ uniformly there.

## Live mass near the boundary

For the rest of the proof assume
$`R^3\log R\le n\le 5R^3\log R`$. All constants in the estimates below
are uniform in this interval. For either law and $`n/3\le t\le n`$,

```math
\Pr(T>t,\ R-S_t=d)\le C R d\,n^{-3/2}\qquad(d\ge1).
```

To prove this, split at $`m=\lfloor t/2\rfloor`$. The
[fair-walk coupling](FIRST_PASSAGE.md#compare-surviving-paths-to-a-fair-walk)
bounds survival at $`m`$ by
$`O((R+\log m)/\sqrt m)+O(m^{-3})=O(R/\sqrt n)`$.
For Kjos-Hanssen, exclude histories with fewer than $`m/4`$ ones by
$`m`$. Their probability is at most $`e^{-m/8}`$. On every remaining
history under either rule, each continuation has probability at most
$`(1+4/m)^{t-m}=O(1)`$ times its fair-walk probability, by the flip
probabilities and monotonicity of the count of ones.

For a fair walk starting at distance $`y>0`$, reflection gives the
probability of surviving and ending at distance $`d`$ after $`u=t-m`$
steps as $`p_u(y-d)-p_u(y+d)`$. This is $`O(d/u)`$ uniformly in $`y`$.
Indeed, each of the $`d`$ differences with spacing two has magnitude
$`O(1/u)`$, since
$`p_u(i)-p_u(i+2)=2(i+1)p_{u+1}(i+1)/(u+1)`$ and the binomial masses
have a Gaussian upper bound. Multiplication by the survival estimate
proves the claim, absorbing the exponentially small exception.
In particular, $`\Pr(T=t)=O(R n^{-3/2})`$ for $`t>n/2`$, since a
hit must come from distance one.

## A stopped identity for a single hit

Let $`B_t`$ be the current bit, $`K_t`$ the number of ones so far,
$`s=X_1`$ the fair starting sign and $`X_t=s(2B_t-1)`$ the increment
of $`S_t`$. Continue drawing bits after a hit. Write $`\mathbb E_t`$
for expectation given the sign and bits through time $`t`$. The
[corrected walk](FIRST_PASSAGE.md#evaluate-the-expected-distance-by-stopping-a-martingale)
$`M_t=S_t-b_t`$ is a martingale, where

```math
b_t^B=a_t X_t,\qquad
a_t=\int_0^1 v^{t-1}e^{v-1}\,dv,\qquad
b_t^K=-\frac{2s(1-B_t)}{K_t+2}.
```

In particular $`D_X=\mathbb E_X b_T`$. Suppress the rule index and set
$`\mu_t=\mathbb E_t X_{t+1}`$, $`c_t=\mathbb E_t[b_{t+1}X_{t+1}]`$.
For $`d=R-S_t`$ and $`r=n-t`$, define

```math
h_r(d)=\frac{d}{r}p_r(d),\qquad
j_r(d)=\frac{d^2-r}{r(r-1)}p_r(d),\qquad
k_r(d)=\frac{d(d^2-3r+2)}{r(r-1)(r-2)}p_r(d).
```

For $`x=\pm1`$ and $`r\ge3`$, the adjacent binomial ratios give

```math
h_{r-1}(d-x)=h_r(d)+x j_r(d),\qquad
j_{r-1}(d-x)=j_r(d)+x k_r(d).
```

Stop $`h_r(d)-b_t j_r(d)`$ at $`T\wedge(n-2)`$. Its conditional
mean increment before stopping is $`-c_t k_r(d)`$, because
$`\mathbb E_t[b_{t+1}-b_t]=\mu_t`$. The initial expectation at
turn one is $`h_n(R)-\alpha k_n(R)`$, with $`\alpha=a_1`$ for Bajaj
and zero for Kjos-Hanssen. At a hit before or at $`n-2`$, the stopped
value is $`b_T p_{n-T}(0)/(n-T-1)`$.

On survival to $`n-2`$, parity leaves only $`d=2`$ able to hit at
$`n`$. Other surviving distances have $`h_2(d)=j_2(d)=0`$. At
$`d=2`$, $`h_2(2)=j_2(2)=1/4`$. The probability of two successive
attacks given this history is $`1/4+O(1/n)`$, and $`b_{n-2}=O(1/n)`$,
since $`2K_{n-2}-(n-2)=s(R-2)`$. The live mass bound therefore makes
the total error at this endpoint $`O(R n^{-5/2})`$.

Put $`J_t=\mathbf{1}_{\{T>t\}}k_{n-t}(R-S_t)`$ for $`0\le t\le n-3`$.
Telescoping the stopped quantity gives

```math
\begin{aligned}
\Pr(T=n)={}& h_n(R)-\alpha k_n(R)-\sum_{t=1}^{n-3}\mathbb E[J_t c_t]\\
&-\mathbb E\left[b_T\frac{p_{n-T}(0)}{n-T-1}\mathbf{1}_{\{T\le n-2\}}\right]
+O(R n^{-5/2}).
\end{aligned}
```

The boundary expectation is $`D_X P/n+O(R n^{-5/2})`$. For
$`T\le n/2`$, the factor multiplying $`b_T`$ is
$`(P/n)(1+O((T+1)/n))`$ by central binomial ratios, and
$`\mathbb E[(T+1)b_T]=O(1)`$ by the
[hit estimates](CROSSOVER_ASYMPTOTICS.md#3-evaluate-the-sum-and-control-the-hits).
For later hits $`b_T=O(1/n)`$, so their contribution to $`D_X P/n`$
is $`O(n^{-5/2})`$. Their contribution to the boundary expectation is
$`O(R n^{-5/2})`$ by the single-hit bound and convergence of
$`\sum_{r\ge2}p_r(0)/(r-1)`$.

## Evaluate the drift

We show

```math
\sum_{t=1}^{n-3}\mathbb E[J_t c_t]
=k_n(R)\sum_{t=1}^{n-3}\mathbb E c_t
+O((R+\log^2 n)n^{-5/2}).
```

One further application of the binomial ratios gives, for $`r\ge4`$,

```math
k_{r-1}(d-x)=k_r(d)+x\ell_r(d),\qquad
\ell_r(d)=\frac{d^4-(6r-8)d^2+3r(r-2)}{r(r-1)(r-2)(r-3)}p_r(d).
```

The [Gaussian bound](CROSSOVER_ASYMPTOTICS.md#2-one-more-simple-walk-identity)
on $`p_r`$ implies
$`|k_r(d)|\le C r^{-2}e^{-c_0 d^2/r}`$ and
$`|\ell_r(d)|\le C r^{-5/2}e^{-c_0 d^2/r}`$ with $`c_0>0`$.
Since $`k_r(0)=0`$, the increment of $`J`$ before a hit is exactly
$`X_{t+1}\ell_r(d)`$ even on the step that hits. The fair first
sign gives $`\mathbb E J_1=J_0=k_n(R)`$.

Let $`\lambda=1`$ for Bajaj and $`2`$ for Kjos-Hanssen, and put
$`e_t=c_t-\lambda/t`$. From the same estimates as in section 2
of the asymptotic calculation, $`\|\mu_t\|_2=O(1/t)`$ and
$`\|e_t\|_2=O(t^{-3/2})`$. For $`t>n/2`$, except on an event of
exponentially small probability, $`|\mu_t|\le C/n`$ and
$`|e_t|\le C(1+|S_t|)/n^2`$.

**Mean increments.** Telescoping and reversing the finite sums gives

```math
\sum_{t=1}^{n-3}\frac{|\mathbb E J_t-J_0|}{t}
\le \sum_{i=1}^{n-4}
\mathbb E\!\left[\mathbf{1}_{\{T>i\}}|\mu_i\ell_{n-i}(R-S_i)|\right]
\sum_{i < t\le n-3}\frac1t.
```

For $`i\le n/2`$ this costs $`O(n^{-5/2}\log^2 n)`$, using the
uniform bound on $`\ell_{n-i}`$ and $`\mathbb E|\mu_i|\le C/i`$.
For larger $`i`$ use survival $`O(R/\sqrt n)`$, the bound on
$`|\mu_i|`$ and $`\sum_{i < t\le n-3}1/t\le2(n-i)/n`$. With
$`r=n-i`$ this gives $`O(R n^{-5/2}\sum_{r\ge4}r^{-3/2})`$,
absorbing the exponentially small exceptions.

**Remainder in the coefficient.** For $`t\le n/2`$, subtract the
conditional means of successive increments of $`J`$. The centered
increments are orthogonal and each has norm $`O(n^{-5/2})`$.
The conditional means have norms summing to $`O(n^{-5/2}\log(1+t))`$.
Thus $`\|J_t-J_0\|_2=O(\sqrt t\,n^{-5/2})`$, and Cauchy-Schwarz
gives
$`\sum_{t\le n/2}|\mathbb E[(J_t-J_0)e_t]|=O(n^{-5/2}\log n)`$.

For $`t>n/2`$, $`J_0=O(n^{-2})`$ and $`\mathbb E|e_t|=O(n^{-3/2})`$
give total cost $`O(n^{-5/2})`$ for the constant part. For $`J_t`$
use the live mass estimate at each $`d`$, with $`|S_t|\le R+d`$.
Apart from an exponentially small error the resulting sum is bounded by

```math
\begin{aligned}
C R n^{-7/2}\sum_{3\le r\le n/2}\sum_{d\ge1}
d(1+R+d)r^{-2} e^{-c_0d^2/r}
&\le C' R n^{-7/2}\sum_{3\le r\le n/2}
\left(\frac{1+R}{r}+\frac{1}{\sqrt r}\right)\\
&=O(R n^{-5/2}).
\end{aligned}
```

Here $`(1+R)\log n=O(n)`$ in the assumed interval. Combining the
two parts with $`c_t=\lambda/t+e_t`$ proves the drift estimate.

## Sign of the increment

The [coefficient sum](CROSSOVER_ASYMPTOTICS.md#3-evaluate-the-sum-and-control-the-hits)
gives $`\alpha+\sum_{t=1}^{n-3}\mathbb E c_t=\lambda\log n+O(1)`$.
Since $`k_n(R)=O(R n^{-5/2})`$ in this interval, substitution yields

```math
\Pr_X(T=n)=h_n(R)-\lambda_X k_n(R)\log n
-\frac{P}{n}D_X+O((R+\log^2 n)n^{-5/2}).
```

Subtract the Bajaj expression from the Kjos-Hanssen expression. Use
$`p_n(R)/P=1+O(R^2/n)`$, $`P`$ of order $`n^{-1/2}`$, and the
estimate for $`\Delta`$. We obtain

```math
\frac{n^2}{R P}\big(F(n)-F(n-2)\big)
=3\log n-\frac{n}{R^3}+O(1).
```

Indeed, $`-n^2 k_n(R)/(R P)=3+O(R^2/n)`$ and
$`n\Delta/R=n/R^3+O(\log^2 R/R)`$ in this interval. The right side
is at least $`4\log R+O(1)`$, strictly positive for sufficiently large
$`R`$. Together with the outside signs this proves uniqueness of the
late reversal.
