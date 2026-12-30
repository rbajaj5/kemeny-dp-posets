# An explicit bound for the first crossover

**Theorem.** In the [fair-start problem](RADIUS_CROSSOVERS.md) there is
exactly one change of strict sign of $`L_K(n)-L_B(n)`$ on
$`R\le n\le 3R/2`$ for every integer $`R\ge821`$. The sign starts
positive and ends negative.

This is a computer-assisted proof. Run
`python scripts/effective_early.py` to check its 700 boxes of real
parameters. The [verifier](../scripts/effective_early.py) uses only
integer arithmetic. One range extends to infinity. The
[asymptotic proof](CROSSOVER_EARLY.md) explains the location of
this crossover and supplies the exact generating functions used here.

## 1. Set up the comparisons

Restrict to hit parity. Put
$`n=R+2l`$, $`m=R+l`$, $`s=l/m`$, $`L=\log R`$. Thus
$`0\le s\le1/5`$ and $`m=R/(1-s)`$. Define

```math
\mathcal C(F)=\frac{[w^l]\,(1+w)^n F(w)}{\binom nl},
\qquad b=2^{-n}\binom nl.
```

Use $`\mathcal C'`$ for the same operator at $`n+2,l+1`$ and $`b'`$
for its binomial mass. A prime on the operator changes the indices,
without changing the function inside.

Write $`A`$ for the sum of the probabilities $`\Pr(S_n\ge R)`$ and
$`\Pr(S_n>R)`$. Use the fair law for Bajaj. Include a factor of one
half in each Kjos-Hanssen assignment $`+, -`$, with the attacker
and defender starting respectively. In particular $`L_K=L_++L_-`$.
For $`X=B,+`$, [the exact coefficients](CROSSOVER_EARLY.md#1-terminal-probabilities)
give $`A_X(n)=b\mathcal C(F_X)`$. At $`l=0`$ we have
$`L_K=A_+=2^{-R}/R`$ and $`L_B=0`$. Elsewhere define

```math
U_X=\frac{\mathcal C(F_X)}{F_X(s)},\qquad
V_X=Rs\frac{(\mathcal C'-\mathcal C)(F_X)}{F_X(s)},\qquad
D_X=\frac{V_X}{U_X}.
```

Sections 2 and 3 enclose these quantities, including the uniform
test $`0.9\le U_X\le1.1`$ on every box. Section 4 converts those
bounds into a comparison of first losses. One useful feature is that
we need no estimate of the derivative of a remainder term.

**Updating the turn.** For $`l+1\le R/4`$ we have

```math
A_B(n+2)\ge (1-2/(n+1))b'\mathcal C'(F_B),\qquad
A_+(n+2)\le b'\mathcal C'(F_+).
```

For Bajaj retain just the outcomes with the next two links unmarked.
Their probability is $`(1-1/n)(1-1/(n+1))`$ and they add two fair signs.

For Kjos-Hanssen use the arrival variable $`z=2w/(1+w)`$ from the
coefficient formula. Write $`G_j=\prod_{i=1}^j g_i`$ and
$`B(z)=1/(2-z)`$. Keeping $`F_+`$ fixed inserts one factor $`B`$
in the gap product, since $`B(z)=(1+w)/2`$. The difference of the
right side and the actual next value is

```math
[z^{l+1}]\,
\frac{G_{m-1}(B-g_m)+zG_m(B-g_{m+1})}{2(1-z)}.
```

Now $`B-g_j=2B(1-z)^2/(2+j(2-z))`$. After cancellation each term
has one factor $`1-z`$ multiplying a series with nonnegative
coefficients increasing through degree $`l+1`$. Indeed, from
$`G_{m-1}`$ one can remove $`(1-z/4)^{-(m-1)}`$ with nonnegative
coefficients remaining, since $`i/(2i+2)\ge1/4`$. The removed
factor has consecutive coefficient ratios $`(m+k-2)/(4k)\ge1`$
for $`1\le k\le l+1`$. This proves both inequalities.

## 2. Enclosing the two functions

Put $`y=4w/(1+w)^2`$, $`x=4w/(1+w)`$, $`\beta=(1-w)^2/(1+w)`$
and $`\kappa=w(1-w)^2/(1+w)^2`$. Rearranging the two exact functions
gives

```math
F_B(w)=\frac{8w}{(n-1)(1-w^2)}P(y),\qquad
F_+(w)=\frac{1-\kappa/(m+1+w)}{m(1-w)}
  \prod_{i=1}^{m-1}\frac{1+x/i}{1+w/(i+1)}.
```

Here $`P(y)`$ sums $`\prod_{i\in A}(a_i y)`$ over subsets $`A`$ of
$`4,\dots,n`$ with no consecutive indices, including the empty set.
Use $`a_i=i/((i-1)(i-2))`$ for $`i < n`$ and $`a_n=1/(n-2)`$.
This follows by splitting sets according to the last index in the
[recursion for the unpaired position](CROSSOVER_EARLY.md#2-uniform-analytic-estimates).

### Finite products and their tails

Use $`J=24`$ and keep factors through $`J`$ in both gap products and
indices through $`J`$ in the polynomial $`P`$. For each product in
its own real variable $`v\ge0`$ the log of the full product minus
the log of this prefix is a sum of

```math
\log(1+b_i v)-\log(1+c_i v),\qquad b_i\ge c_i\ge0.
```

For the gap products just add new factors with $`c_i=0`$. For
$`P`$ use the symmetric tridiagonal matrix with diagonal zero and
off-diagonal entries $`\sqrt{a_i}`$, one per edge. Expanding the
determinant of the identity minus $`z`$ times this matrix gives
$`P(-z^2)`$ by the same recursion. Its eigenvalues come in opposite
pairs by changing signs at alternate vertices. Thus the parameters
in the product for $`P`$ are the squares of the positive eigenvalues.
The prefix uses a principal submatrix, so interlacing gives the stated
ordering after padding the smaller list with zeros.

Write $`H_k=\sum_{i=1}^k1/i`$ and $`S_j=\sum_i(b_i^j-c_i^j)`$.
Here are the first sums and upper bounds for the next two.

| Product | $`S_1`$ | Bound for $`S_2`$ | Bound for $`S_3`$ |
|---|---|---:|---:|
| $`1+x/i`$ factors | $`H_{m-1}-H_J`$ | $`1/J`$ | $`1/(2J^2)`$ |
| $`1+w/(i+1)`$ factors | $`H_m-H_{J+1}`$ | $`1/(J+1)`$ | $`1/(2(J+1)^2)`$ |
| $`P`$ | $`H_{n-3}-H_{J-2}+1/(J-1)`$ | $`3/(J-4)`$ | $`12/(J-4)`$ |

For the last row the first power sum of the full list is
$`\sum a_i=H_{n-3}-1/2`$. Its second power sum is
$`\sum a_i^2+2\sum a_{i-1}a_i`$ by the first two coefficients.
Subtracting the prefix leaves terms bounded by
$`3\sum_{i>J}(i-4)^{-2}`$. The row sums of absolute matrix entries
are at most $`2\sqrt{2/3}`$, hence $`b_i\le8/3`$ and
$`b_i^3-c_i^3\le4(b_i^2-c_i^2)`$.

For a log tail the value and the coefficients of powers 1 through 3
in its Taylor expansion at $`v`$ lie respectively in

```math
v S_1-[0,v^2 S_2/2],\quad S_1-[0,v S_2],\quad
[-S_2/2,0],\quad[0,S_3/3].
```

These enclose the entire tail. For the first two integrate
$`v/(1+t v)`$ and $`(1+t v)^{-2}`$ from $`c_i`$ to $`b_i`$,
using $`1/(1+z)\ge1-z`$ and $`(1+z)^{-2}\ge1-2z`$ for $`z\ge0`$.
For degrees $`k=2,3`$ use that the derivative of
$`(t/(1+t v))^k`$ lies between zero and $`kt^{k-1}`$.

The verifier uses $`H_{m-1}-\log m-\gamma\in[-1/m,0]`$,
$`H_m-\log m-\gamma\in[0,1/m]`$ and
$`H_{n-3}-\log n-\gamma\in[-4/n,0]`$, by integral comparison.
It subtracts $`L`$ from each $`S_1`$ before computing these intervals.
Thus `parameters` returns the following constants evaluated at $`s`$,

```math
c_B=\log P(y)-Ly,\qquad
c_+=\log\left[\left(1-\frac{\kappa}{m+1+s}\right)
\prod_{i=1}^{m-1}\frac{1+x/i}{1+s/(i+1)}\right]-L(x-s).
```

The log of the small prefactor in brackets is in $`[-1/R,0]`$.
On the complex disks $`|w-s|\le1/8`$ and $`|w-s|\le1/4`$ its
absolute value is at most $`2/R`$ and $`4/R`$, respectively, by
$`|\kappa|\le |w|(1+|w|)^2/(1-|w|)^2`$. Cauchy's estimates apply
on either disk.

### Taylor coefficients and a uniform remainder

Write $`a=1`$ for Bajaj and $`a=0`$ for the attacker-first law. Define
$`c_j`$ separately for each function by

```math
\frac{F_X(s+z)}{F_X(s)}=(1+z/s)^a\sum_{j\ge0} c_j (Lz)^j.
```

For degrees 1 through 3, `parameters` composes the preceding
logarithm bounds with $`y(s+z)`$, $`x(s+z)`$ or $`s+z`$, restores
the terms multiplied by $`L`$, includes the pole and exponentiates.
The factor $`w`$ for Bajaj is kept separate.

For higher orders use coefficientwise absolute bounds. Set
$`h=1/L`$. The sequence $`|c_j|`$ is majorized by the coefficients
of $`\exp(\sum_{j\ge1}p_j z^j)`$, where

```math
p_j=(1+h)Q_j+\frac{(h/(1-s))^j}{j}
+\mathbf 1_{\{X=+\}}\frac4R(4h)^j,
```

```math
Q_j^B=\frac{4j}{(1+s)^3}\left(\frac h{1+s}\right)^{j-1},
\qquad
Q_j^+=\frac4{(1+s)^2}\left(\frac h{1+s}\right)^{j-1}
+(h/2)^{j-1}.
```

Indeed, each numerator product normalized at its argument $`v`$
has factors $`1+b_i\,\delta v/(1+b_i v)`$. Majorize by the exponential
of the absolute series for the argument change times the full first
power sum, at most $`L+1`$. The unscaled absolute Taylor coefficients
of $`y`$ and $`x`$ in degree $`j\ge1`$ are
$`4(j-s)/(1+s)^{j+2}`$ and $`4/(1+s)^{j+1}`$.
For the gap denominator expand the logarithm and use
$`\sum_{i=1}^{m-1}(i+1+s)^{-j}\le(L+1)2^{1-j}`$.
The normalized pole in either formula is majorized by
$`1/(1-z/(1-s))`$ before rescaling. For Bajaj this follows by
partial fractions of $`1/(1-w^2)`$. Finally apply the larger
Cauchy disk to the small prefactor.

At $`|z|=1/5`$ the resulting majorant for the unscaled series is at
most $`6R^{5/4}`$. Indeed the two sums of the shape terms, before
multiplication by $`L+1`$, are at most $`5/4`$ and $`1+2/9`$.
The pole costs at most $`4/3`$, and the small prefactor costs
at most $`e^{16/R}`$. The same bound holds for the absolute
function ratio on $`|w|=s`$, even where $`|z|=|w-s|>1/5`$.
For Bajaj use $`|y(w)|\le5/4`$ and $`P(y(s))\ge1`$.
For the gap product use $`|x(w)|\le1`$ and bound the reciprocal
denominator by $`\exp((2/9)(L+1))`$ relative to its value at zero.
For the normalization at $`s`$, the full gap product is at least
one since $`x(s)\ge s`$. The pole ratios have modulus at most one.
Therefore on the entire circle the error after degree 17, with
$`(1+z/s)^a`$ kept intact, is at most

```math
12R^{5/4}(5|z|)^{18}.
```

Inside the small disk use the majorant for the omitted terms.
Outside it apply the two bounds separately to the function and its
Taylor polynomial. The separated factor has modulus one on the circle.

## 3. Evaluating the coefficients

Put $`\mu_j=\mathcal C((w-s)^j)`$ and
$`\mu'_j=\mathcal C'((w-s)^j)`$, keeping the same center. Both
sequences start at one. With $`A_j=(2j+1)s+j`$ the recurrence is

```math
(m+j+1)\mu_{j+1}=-A_j\mu_j-js(1+s)\mu_{j-1}.
```

For the primed version replace $`m`$ by $`m+1`$ and $`A_j`$ by
$`A_j+s-1`$. The last term vanishes at zero. To check this integrate
the derivative of $`(1+w)^{n+1}w^{-l}(w-s)^j`$ around a circle
centered at zero. The primed version uses $`(m+1)s-(l+1)=s-1`$.

For numerical stability, `moments` sets $`\nu_0=1`$,
$`\xi_0=\rho_0=0`$ and uses the following scaling for $`j\ge1`$,

```math
\nu_j=L^j\mu_j,\qquad
\xi_j=L^{j-1}\mu_j/s,\qquad
\rho_j=R L^{j-1}(\mu'_j-\mu_j).
```

The recursions for $`j\ge1`$ follow by scaling and subtraction.
They extend to $`s=0`$, so a box may include zero. The degree-17
Taylor contributions to $`U_X,V_X`$ are

```math
U_X\approx\sum_{j=0}^{17}c_j(\nu_j+a\xi_{j+1}),\qquad
V_X\approx T_X+sL Z_X,\quad
T_X=a\sum_{j=0}^{17}c_j\rho_{j+1},\quad
Z_X=\sum_{j=0}^{17}c_j\rho_j.
```

The verifier adds symmetric errors $`E/R`$ to the first sum and
$`2sE`$ to $`T_X`$, where

```math
E=221(175s(1-s^2))^9 R^{-27/4}.
```

To justify these errors take $`w=s e^{i\theta}`$, $`|\theta|\le\pi`$
and put $`z=w-s`$, $`\sigma^2=s(1-s^2)/R`$,
$`V=lm/n=s^2/\sigma^2`$. Stirling's bounds give

```math
\left|\frac{(1+w)^n w^{-l}}{\binom nl}\right|
\le 1.1\sqrt{2\pi V}\exp(-|z|^2/(2\sigma^2)).
```

Here the Stirling error factor is at most
$`e^{1/(12l)+1/(12m)} < 1.1`$ and
$`|1+w|^2=(1+s)^2-|z|^2/s`$. For the adjacent operator multiply
the bound by at most $`(1+1/l)(1+1/m) < 2.1`$, from the adjacent
binomial ratio. In the integral with measure $`d\theta/(2\pi)`$
the eighteenth power of $`|z|`$ times the exponential is bounded by

```math
(19\sigma^2/e)^9 \exp(-|z|^2/(38\sigma^2)).
```

This is the maximum of the power times the unused part of the
Gaussian. Using $`|z|\ge 2s|\theta|/\pi`$, the remaining Gaussian
integrates, including the factor $`1.1\sqrt{2\pi V}`$, to at most
$`2\sqrt{19}`$. Now $`19/e < 7`$ and
$`12\cdot2.1\cdot2\sqrt{19} < 221`$. Combining with the Taylor
remainder proves the asserted bounds for both operators.

## 4. Quantitative first-loss bounds

Let $`r`$ be the lower radius of a box $`s_0\le s\le s_1`$. Set
$`s_* = s_1+1/r`$ and $`q=5s_* /(1+s_*)^2`$. Thus $`s_*`$
also bounds the adjacent argument $`(l+1)/(m+1)`$. All boxes have
$`q < 0.71`$. For either terminal sum at the current or next
admissible turn, the ratio going back two turns is at most $`q`$.
Indeed the binomial ratio is $`4lm/(n(n-1))`$. The ratios of the
$`U`$ factors are at most $`11/9`$. For the remaining function
ratio at the previous turn, its argument $`(l-1)/(m-1)`$ is at
most $`s`$. Under Bajaj every factor is increasing in this argument
and two unmarked links give a ratio bound $`(n-1)/(n-3)`$.
For Kjos-Hanssen the factors $`1-\beta/(i+1+s)`$ increase in $`s`$.
Dropping the preceding small prefactor and removing the last factor
cost at most $`(1-1/m)^{-2}`$ together. In each case the ratio
bound is at most $`5s/(1+s)^2`$ for $`R\ge821`$. At $`l=0`$
the exact terminal values agree with the coefficient formula.
The same $`q`$ thus works for every earlier step.

Define
$`H=q(1+q)/(1-q)^3`$, $`P=(q+H/R)/(1-1/R)`$ and $`N=H/R`$.
At the current turn and its successor of hit parity,

```math
1\le L_B/A_B\le 1+P/R,\qquad
1-N/R\le L_+/A_+\le1+P/R.
```

Here and below ratios with $`A_B`$ in the denominator use $`l\ge1`$.
On a first hit the last sign was an attack. The terminal indicator
sum after $`2j`$ more steps is one plus the sign of the remaining
displacement. With deterministic forcing probabilities, condition
on the forced links. Unless the first link is forced the expected
sign is zero. If forced, the suffix starts with a defense and its
initial alternating run contributes either zero or minus one. The
rest is symmetric, so the expected sign lies in $`[-1,0]`$.
This bounds the overall expectation of the sign by $`[-1/R,0]`$
for Bajaj.

For the attacker-first law, the number $`k`$ of ones at the hit is
at least $`R`$. Compare the suffix to deterministic forcing
probabilities $`1/(k+1+i/2)`$ after $`i`$ suffix moves. The actual
and comparison probabilities of a flip on any common history differ
by at most $`i/(4R^2)`$. Using the same uniforms until the first
discrepancy changes the expected sign by at most
$`2\sum_{i=0}^{2j-1}i/(4R^2)\le j^2/R^2`$.

The weighted first-hit mass at $`n-2j`$ is at most $`A_X(n-2j)`$,
hence the summed quadratic error costs at most $`H A_X(n)/R^2`$.
The one-sided $`1/R`$ error costs at most $`L_X(n-2)/R`$, since
$`j=0`$ incurs no error. First use the looser bound
$`L_X\le (1+H/R^2)A_X/(1-1/R)`$ at $`n-2`$, then use the factor
$`q`$. This gives the stated $`P,N`$.

### Defender-first contribution

For $`l\ge\sqrt R`$, the [gap estimate](CROSSOVER_EARLY.md#4-return-to-first-loss)
bounds $`2L_-(n)`$ by

```math
2^{-n}(1+s)^n s^{-l}
\prod_{i=1}^l\left(1-\frac{2u^2}{2+i(1-u)}\right),
\qquad u=\frac{1-s}{1+s}.
```

Indeed the maximum there is attained at $`j=l`$, since each factor
is at least $`1-u^2`$. Also $`A_+\ge0.9 b m^{-\beta(s)}`$.
To see this, $`1-\beta/(i+1+s)\ge(1-1/(i+1))^\beta`$ by
concavity for $`0\le\beta\le1`$, and
$`(1-\kappa/(m+1+s))/(1-s)\ge1`$. Thus Stirling's bound above
gives $`R L_-/A_+`$ at most $`1.7 R\sqrt l\,m^{\beta(s)}`$
times the product.

The code `defender` bounds this also at the next admissible
turn. Put $`t=\max(s_*,1/25)`$, $`d=1+1/t`$,
$`b_*=(1-t)^2/(t(1+t))`$, $`p=3/2+\beta(s_0)`$, and
$`M(R)=\max(\sqrt R,Rs_0/(1-s_0))`$. The gap factors increase with
$`s`$. Bound the first 24 at $`t`$, then use $`1-z\le e^{-z}`$
and the harmonic integral for the others. Since $`\beta`$ decreases,
the resulting bound for $`R L_-/A_+`$ is

```math
1.7\frac{\sqrt{t/(1-t)}}{1-t} R^p
\prod_{i=1}^{24}\left(1-\frac{b_*}{i+d}\right)
\left(\frac{25+d}{M(R)+1+d}\right)^{b_*}.
```

Evaluate at $`R=r`$ and call this upper bound, rounded upward, $`B`$. The code
checks it decreases in $`R`$ by verifying
$`p < \alpha b_* M(r)/(1+d+M(r))`$, with $`\alpha=1`$ if the
linear term in $`M`$ already dominates at $`r`$, otherwise
$`\alpha=1/2`$. This is sufficient by logarithmic differentiation.

## 5. The interval tests

Define $`d(s)=s((1-s)/(1+s))^2`$, increasing through $`s=1/5`$.
With the constants in section 2 the exact terminal log ratio is

```math
\log\frac{A_+}{A_B}
=c_+-c_B+\log(1+s)+\log(1+s-(1-s)/R)
+\log(U_+/U_B)-\log(8s)-d(s)L.
```

The verifier accepts an initial box when the lower bound exceeds
$`2(N+P)/R`$. This implies $`L_K>L_B`$. For $`l < \sqrt R`$ the
same test uses $`s\le1/\sqrt R`$ and bounds the last two penalties
at $`R=r`$ since $`\log(8/\sqrt R)+d(1/\sqrt R)\log R`$ decreases.
All other tests below use $`l\ge\sqrt R`$. A final box must have
$`s_0>1/\sqrt r`$ and an upper log ratio less than $`-(P+B)/R`$,
which implies $`L_K < L_B`$.

For any remaining box put
$`a=2R/(n+1)`$ and define $`b_1`$ by

```math
1+b_1/R=\frac{(1+(P+B)/R)(1+P/R)}{1-N/R}.
```

The test for strict decrease of $`L_K/L_B`$ at the next hit turn is

```math
(1-a/R)D_B-(1+b_1/R)D_+ > s(a+b_1).
```

Indeed the two bounds on updating the turn in section 1 compare the
next terminal sums via $`1+D_X/(Rs)`$, with the common factor
$`b'/b`$ cancelling. Section 4 costs at most $`1+b_1/R`$ in the ratio
of ratios. Multiplication gives exactly this sufficient condition.

Run `python scripts/effective_early.py`. The verifier checks every
box in each row. Counts in the last three columns are numbers of boxes.

| Radius range | Mesh in $`s`$ | Initial | Decreasing | Final |
|---|---:|---:|---:|---:|
| 821 to 1,200 | 0.001 | 111 | 20 | 69 |
| 1,200 to 2,400 | 0.002 | 51 | 14 | 35 |
| 2,400 to 8,000 | 0.002 | 47 | 14 | 39 |
| 8,000 to 100,000 | 0.002 | 41 | 14 | 45 |
| 100,000 to 100,000,000 | 0.002 | 31 | 16 | 53 |
| 100,000,000 onward | 0.002 | 0 | 35 | 65 |

Every radius starts positive at $`l=0`$. Once the sign is nonpositive,
an initial test cannot apply, and the small-$`l`$ case is excluded.
A decreasing test forces the next sign to be negative. All boxes
after a final box are final. The verifier requires final boxes from
$`s=0.195`$ onward, covering $`l=\lfloor R/4\rfloor`$. Hence there
is exactly one strict change.

### Details of the arithmetic

All endpoints are rounded outward in units of $`10^{-24}`$. Integer
square roots enclose radicals. Scale logarithm arguments by powers
of two into $`[1,2]`$, then use $`2\sum_{i=1,3,\ldots,43}z^i/i`$
for $`z=(x-1)/(x+1)`$. The omitted sum is at most
$`2(0.34)^{45}/(45(1-0.34^2)) < 10^{-21}`$.
The Euler constant lies between $`H_{4096}-\log4096-1/4096`$
and $`H_{4096}-\log4096`$. Exponential upper bounds use
$`e^x\le(1-x/2^{24})^{-2^{24}}`$ for the checked arguments.

The scale factors $`1/L,1/R,L/R,L^2/R`$ are decreasing and enclosed
by endpoints, using zero at infinity. In the last row the unbounded
$`L`$ occurs in the adjacent test only in the separated term $`sL`$
times a bounded coefficient. The verifier checks this coefficient
is nonnegative before using the left endpoint for $`L`$.
