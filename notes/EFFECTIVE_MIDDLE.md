# An explicit bound for the middle turns

**Theorem.** In the [fair-start game](RADIUS_CROSSOVERS.md), take
$`R\ge500`$ and a turn $`n\equiv R\pmod 2`$ with $`3R/2\le n\le10R`$.
Then $`L_B(n)>L_K(n)`$. Here $`L(n)=\Pr(T\le n)`$ counts any first hit,
including a tie followed by recovery. Other turns copy the preceding
hit-parity turn.

This proof uses a binomial lower bound for Bajaj and an absolute
integral upper bound for Kjos-Hanssen. The [rational interval check](../scripts/effective_middle.py)
verifies the final inequalities. Run `python scripts/effective_middle.py`
from the repository root. No third-party packages are needed.

## Normalization

Write $`u=R/n`$, $`y=1-u^2`$, $`m=(n+R)/2`$, $`l=(n-R)/2`$ and

```math
I=\tfrac12((1+u)\log(1+u)+(1-u)\log(1-u)),\qquad
Q=\frac{e^{-nI}}{u}\sqrt{\frac{2}{\pi n y}}.
```

Use $`P=25`$ and $`Z=(n/(P-1))^{u^2}`$. We bound
$`Z(L_B-L_K)/Q`$ from below. The intermediate quantity
$`A(n)=\Pr(S_n\ge R)+\Pr(S_n>R)`$ is the sum of two terminal tails.
We use the [terminal identities](TWO_CROSSOVERS.md#three-exact-coefficient-formulas)
for the process continued after a first hit.

## Bajaj lower bound

After a hit, an initial string of forced flips contributes zero or
minus one before the first fresh fair sign. The rest of the suffix
is symmetric, including the case of an empty suffix. Thus the
conditional expected sign of displacement is nonpositive and
$`L_B\ge A_B`$.

For a fair independent walk of $`N\ge R`$ steps of matching parity,
write $`p_N(d)`$ for its mass at $`d`$ and $`A_0(N,R)`$ for its paired
tail. The identity
$`d p_N(d)=N(p_{N-1}(d-1)-p_{N-1}(d+1))/2`$ gives

```math
N p_N(R)-R A_0(N,R)=4\sum_{i\ge1} i\,p_N(R+2i)
\le \frac{N^2-R^2}{R^2}p_N(R).
```

The inequality sums the geometric majorant from the successive mass
ratios, all at most $`(N-R)/(N+R)`$. Consequently for $`N\le n`$,

```math
A_0(N,R)\ge\frac{N}{R}p_N(R)\left(1-\frac{y}{nu^2}\right).
```

We also have $`p_n(R)\ge uQ(1-1/(3ny))`$ by Stirling's formula
with log factorial remainder between zero and $`1/(12n)`$, applied
to $`n,m,l`$. Indeed the remainders decrease to zero and their
successive differences are
$`(j+1/2)\log(1+1/j)-1=\sum_{k\ge1}(2j+1)^{-2k}/(2k+1)`$,
bounded by $`1/(12j(j+1))`$.

In [Bajaj's marked-link representation](CONVERGENCE_RATES.md#proof-for-bajajs-rule)
let $`J`$ be the number of greedily paired signs through turn $`n`$.
Given the marks, $`N=n-2J`$ independent signs remain. Put

```math
c=\max\left\{\frac{128u^2}{49ny},\frac{256}{n(n-16)}\right\},
\qquad \mu=\log n+\tfrac12.
```

For $`j\le n/16`$ we have $`n-2j\ge R`$. Removing one pair at a time,

```math
\begin{aligned}
\frac{p_{n-2j}(R)}{p_n(R)}
&=\prod_{i=0}^{j-1}\frac{(n-2i)^2-R^2}{(n-2i)(n-2i-1)}\\
&\ge y^j\left(1-\frac{128u^2}{49ny}j(j-1)\right).
\end{aligned}
```

Indeed each factor divided by $`y`$ is at least
$`1-4iu^2/(ny(1-2i/n)^2)`$. Use $`1-2i/n\ge7/8`$ and sum the
deficits. For $`j>n/16`$, $`c j(j-1)\ge1`$, so the following bound
also holds when there are too few unpaired signs to hit.

```math
A_0(n-2j,R)\ge Q\left(1-\frac{1}{3ny}\right)
\left(1-\frac{y}{nu^2}\right)y^j
\left(1-\frac{2j}{n}-c j(j-1)\right).
```

Under weighting by $`y^J`$, the means of $`J`$ and $`J(J-1)`$ can
only decrease, since the weight decreases in $`J`$. Without weighting
they are bounded by $`\mu`$ and $`\mu^2-1`$ respectively. Indeed each
pair uses a marked link and link two cannot form a pair since link
one always does. The number of marks excluding link two is a sum
of independent indicators with mean at most $`\mu`$. Its second
factorial moment is the squared mean minus the sum of the squared
probabilities, which includes one.

For $`M_t=\mathbb E y^{J_t}`$, with $`J_t`$ counting pairs through
turn $`t`$, let $`U_t`$ be the contribution when the last sign is
unpaired. Evaluate $`M_P`$ from

```math
M_1=U_1=1,\quad M_{i+1}=M_i-(1-y)U_i/i,\quad
U_{i+1}=M_{i+1}-yU_i/i.
```

Since $`U_i\le M_i`$, for $`i\ge P`$ each multiplier is at least
$`1-u^2/i\ge(1-1/i)^{u^2}`$ by concavity. Thus $`Z M_n\ge M_P`$.
Combining these estimates gives

```math
\frac{Z L_B}{Q}\ge
M_P\left(1-\frac{1}{3ny}\right)\left(1-\frac{y}{nu^2}\right)
\left(1-\frac{2\mu}{n}-c(\mu^2-1)\right).
\qquad (1)
```

All three factors are positive in the interval check below.

## Kjos-Hanssen upper bound

Include the half weight for each starting sign $`\epsilon=\pm1`$.
Set

```math
h=\frac{1+\epsilon u}{2},\quad a=nh,\quad b=n-a,\quad
s=2(1-h),\quad \alpha=1/h,\quad \beta=\alpha u^2,\quad
\delta=4(1-h)/h^2.
```

For $`g_j(z)=(j+2z)/(2+j(2-z))`$ the paired terminal tail is

```math
A_\epsilon=[z^b]\frac{1+z g_a(z)}{2\epsilon(1-z)}
\prod_{j=1}^{a-1}g_j(z).
```

Use the circle $`|z|=s`$, with the outer Laurent expansion for the
minus sign. At the positive real point the integrand including
$`s^{-b}`$ is at most $`e^{-nI}D/u`$, where

```math
D=\prod_{j=1}^{a-1}\left(1-\frac{\beta}{j+\alpha}\right).
```

Indeed the remaining multiplier from the terminal numerator is
$`1-s(1-s)^2/(2+a(2-s))\le1`$. On the circle the absolute numerator
is bounded by its value at $`s`$, and $`|1-z|\ge u`$.

Write $`z=s e^{i\phi}`$ and $`v=\sin^2(\phi/2)`$. Bounding the
numerator of each $`g_j`$ separately gives

```math
\frac{|g_j(z)|}{g_j(s)}
\le (1+\delta_j v)^{-1/2},\qquad
\frac{\delta_j}{\delta}=\frac{j(j+1)}{(j+\alpha)^2}
\ge 1-\frac{2\alpha-1}{j+\alpha}.
```

Since $`\delta_j\le\delta`$, concavity of the logarithm bounds the
whole product of ratios by $`(1+\delta v)^{-N/2}`$, where

```math
N=a-1-(2\alpha-1)\log(1+a/\alpha),\qquad
\lambda=(N-3)/a.
```

Here we used an integral upper bound on the sum of $`1/(j+\alpha)`$.
The interval check gives $`\lambda\ge1/2`$.

The average of this last majorant around the circle is

```math
\frac1\pi\int_0^1\frac{(1+\delta v)^{-N/2}}{\sqrt{v(1-v)}}\,dv
\le \sqrt{\frac{2}{\pi\delta(N-2)}}
\left(1+\frac1{\delta(N-3)}\right)+(1+\delta/2)^{-N/2}.
```

On $`v\le1/2`$ use $`(1-v)^{-1/2}\le1+v`$ and extend to infinity.
The two beta integrals have ratio $`1/(\delta(N-3))`$. For the
first integral use
$`\Gamma((N-1)/2)^2\le\Gamma((N-2)/2)\Gamma(N/2)`$ by
Cauchy-Schwarz. On the other half take the maximum of the power.
The last term is at most $`2^{-n/48}`$, since $`N\ge a/2\ge n/12`$
and $`1+\delta/2\ge37/25>\sqrt2`$. For $`n\ge750`$,
$`2n^{3/2}2^{-n/48}<1`$ by checking 750 and monotonicity.

Define

```math
D_*=\prod_{j=1}^{P-1}\left(1-\frac{\beta}{j+\alpha}\right),\qquad
E=u^2\log\frac n{P-1}-\beta\log\frac a{P+\alpha},
\qquad
B=h\frac{1+1/\lambda}{2}\left(1+\frac1{\delta a\lambda}\right)+\frac1n.
```

Bounding the product from $`P`$ onward by the exponential of
$`-\beta\sum_{j=P}^{a-1}1/(j+\alpha)`$ gives $`ZD\le D_*e^E`$.
Also $`\sqrt{ny/(\delta a)}=h`$ and
$`1/\sqrt\lambda\le(1+1/\lambda)/2`$. Hence $`Z A_\epsilon/Q\le D_*e^E B`$.

### From terminal tails to hits

Let $`q_+=R`$ and $`q_-=\max(100,l/2)`$. For hits with at least
$`q_\epsilon`$ ones, the [suffix sign estimate](EFFECTIVE_DIFFUSIVE.md#after-a-hit)
bounds the corresponding contribution to $`L_\epsilon`$ by
$`A_\epsilon/(1-6/(5q_\epsilon))`$. The plus assignment has no other
hits. For the minus assignment write $`J=(T-R)/2`$ for the number
of ones at the hit. The [gap martingale](CROSSOVER_EXISTENCE.md#an-upper-bound-for-kjos-hanssen)
gives $`\mathbb E_-[e^{R\theta}y^{T/2}]\le1`$ for $`\tanh\theta=u`$.
On $`J < q_-`$ the variable is at least $`e^{nI}y^{q_- - l}`$.
Including the half weight and using $`\log y\le-u^2-u^4/2`$ yields

```math
\frac{ZL_K}{Q}\le
\sum_{\epsilon=\pm1}\frac{D_* e^E B}{1-6/(5q_\epsilon)}
+u\sqrt n\exp\left(u^2\log\frac n{P-1}
-(u^2+u^4/2)(l-q_-)\right).
\qquad (2)
```

## One finite check for all larger radii

At fixed $`u\in[1/10,2/3]`$, it suffices to evaluate these bounds at
the real value $`n=500/u`$. In (1) all factors increase or stay fixed.
For the last factor this follows from the decrease of
$`\mu/n`$ and $`(\mu^2-1)/n`$. In (2), $`E`$ decreases since
$`\beta>u^2`$. Also $`\lambda`$ increases since
$`\log(1+a/\alpha)/a`$ decreases. Thus $`B`$ and the factors
$`1/(1-6/(5q_\epsilon))`$ do not increase. The final term decreases
on both branches of $`q_-`$, since
$`n u^2(1-u)/4\ge500u(1-u)/4>1/2+u^2`$.

The [checker](../scripts/effective_middle.py) divides the interval
for $`u`$ into 340 closed intervals of width $`1/600`$. It takes
endpoint bounds for each factor, using the lower endpoint of $`y`$
for the polynomial $`M_P`$, whose coefficients are nonnegative.
For $`E`$ the logarithm being subtracted is positive. For the final
term, $`l-q_-=\min(l-100,l/2)`$ increases with $`l`$.

All bounds use rational arithmetic. For $`1\le x\le10000`$, split
$`x=2^k v`$ with $`1\le v<2`$. For each logarithm of two or of
$`v`$ use the series for twice the inverse hyperbolic tangent with
argument at most $`1/3`$, through degree 13. The total omitted tail
is bounded by $`14\cdot2\cdot 3^{-15}/(15(1-1/9))<10^{-6}`$.
Exponentials are bounded above by $`(1-x/4096)^{-4096}`$ for
$`x<4096`$, with upward rounding at every square.

The resulting lower bound for (1) minus (2) is at least
$`16022/1000000`$ throughout. The smallest interval bound occurs
on $`[60/600,61/600]`$.
