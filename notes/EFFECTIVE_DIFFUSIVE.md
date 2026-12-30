# From ten times the radius through twice its square

**Claim.** In the [fair-start game](RADIUS_CROSSOVERS.md), take $`R\ge500`$
and $`10R\le n\le 2R^2`$, $`n\equiv R\pmod 2`$. Then
$`L_B(n)>L_K(n)`$. Here $`L`$ counts a loss by turn $`n`$, even if
the lead is later recovered.

Write $`A=\Pr(S_n\ge R)+\Pr(S_n>R)`$, and use the [terminal coefficient
formulas](TWO_CROSSOVERS.md#three-exact-coefficient-formulas). As there,
$`A_0`$ is the independent fair walk value. The proof estimates the
effect of continuing after a hit, and compares the two terminal
expressions. All logarithms are natural. Set

```math
u=R/n,\quad x=Ru,\quad L=\log n,\quad \rho=u^2 L,\quad
p=2^{-n}\binom{n}{(n-R)/2},\quad H=up .
```

Thus $`0 < u\le0.1`$, $`x\ge1/2`$, $`n\ge5000`$. Use
$`I(v)=((1+v)\log(1+v)+(1-v)\log(1-v))/2`$.
Stirling's inequalities give $`p\ge0.79 e^{-nI(u)}/\sqrt n`$.
The square-root factor is $`\sqrt{2/(\pi n(1-u^2))}`$ and the two
denominator errors cost a factor at most $`\exp(2/(12\cdot0.45n))`$.
Also $`I(u)\le0.51u^2`$ by its series. Successive binomial masses above
$`R`$ have ratio at most $`(1-u)/(1+u)`$. The central interval of the
reflection formula contains $`R`$ sites with mass at least $`p`$.
Consequently

```math
p\le A_0\le \min(p/u,1-Rp).
```

## After a hit

For Bajaj, $`L_B\ge A_B`$. Conditional on the first hit, the rest of
the alternating run contributes either zero or minus one, and the
remaining suffix is symmetric. Apply the [sign identity](TWO_CROSSOVERS.md#from-terminal-tails-to-first-hits).

**Short or long suffix under Kjos-Hanssen.** After any history with
$`k\ge100`$ ones the absolute expected sign of the remaining displacement
is at most $`1.2/(k+1)`$. Here and below the number of remaining steps
is fixed. To see this, compare the conditional suffix law and its bit
complement. Put $`a=k+1`$, and write $`Z_i=2Y_i-i`$ for the excess of
ones after $`i`$ bits of the suffix. The differences in their next
Bernoulli parameters have magnitudes

```math
D_0=1/a,\qquad D_i=\frac{|Z_i|}{2(a+Y_i)(a+i-Y_i)}\quad(i\ge1).
```

For two Bernoulli parameters in $`[(1-1/a)/2,(1+1/a)/2]`$, the sum of
squared differences of square roots of probabilities is at most
$`D_i^2/(1-1/a)`$ by rationalizing. For full paths the corresponding
sum of squares is the sum of these one-step costs weighted by the
geometric means of the prefix probabilities. This follows by telescoping
the affinities $`\sum\sqrt{pq}`$. Replace each geometric mean by the
arithmetic mean. By symmetry the bound is the same as taking expectations
under the original law alone. Total variation squared is bounded by the
full sum of squares by Cauchy-Schwarz. Since complementation reverses
the sign, the desired expectation in absolute value is bounded by
total variation.

The [corrected bit martingale](LAST_CROSSOVER.md#upper-bound-for-kjos-hanssen)
has increments bounded by one. Its change over the suffix differs
from $`Z_i`$ by at most $`2/(k+2) < 0.02`$. Hence
$`\mathbb E Z_i^2\le1.02^2 i`$ and
$`\Pr(|Z_i|>a+i/2)\le2\exp(-(a-0.02)/2-i/8)`$ by the exponential
moment bound. Off this event the denominator product before the factor
two is at least $`3(a+i/2)^2/4`$. On it use $`D_i\le1/a`$. We have

```math
\sum_{i\ge1}\frac{i}{(a+i/2)^4}
\le\frac{2}{3a^2}+\frac1{a^3}\le\frac{0.68}{a^2}
```

by integration plus the maximum of a unimodal function. Thus
$`a^2\sum_{i\ge0}\mathbb E D_i^2\le 1+4(1.02)^2(0.68)/9+0.001 < 1.32`$.
Division by $`1-1/a`$ gives less than $`1.2^2`$, proving the claim.

**Long suffix.** For $`2h`$ remaining steps with $`h\ge250`$ and
$`k\ge100`$, we also have the bound $`7/(k\sqrt h)`$.
Here are details because the extra square root matters near $`n=2R^2`$.
Write $`B(z)=1/(2-z)`$, $`g_j=Bq_j`$ as in the terminal formulas and
$`E_j=(1+z g_j)/(2B)=1-z(1-z)^2/(2+j(2-z))`$.

Given that the current bit is one, the expected sign of excess ones over
the next $`2h`$ steps is

```math
[z^h]\frac{2B^{h+1}}{1-z}
\left(E_{k+h}\prod_{j=k}^{k+h-1}q_j-1\right).
```

Indeed the two tails ask for at least $`h`$ and $`h+1`$ ones, so the
gap products start at $`k`$. Subtracting the geometric baseline
subtracts one. With a current zero, the first residual gap instead
has generating function $`(k+2)/(2+k(2-z))`$. Its difference from
$`g_k`$ is $`2(1-z)/(2+k(2-z))`$. The additional term is therefore

```math
[z^h]\frac{2(1+z g_{k+h})}{2+k(2-z)}\prod_{j=k+1}^{k+h-1}g_j .
```

Integrate on $`z=e^{i\theta}`$, writing $`w=|1-z|`$ and
$`M=(1+1.9w^2)^{-1/2}`$. Both $`B`$ and $`g_j`$ for $`j\ge100`$
have modulus at most $`M`$, by taking squared moduli in
$`g_j=(j+2z)/(2+j(2-z))`$. The imaginary part of each of
$`B/z,g_j/z`$ divided by its modulus has magnitude at most
$`1.01w^3`$. For the second this ratio in absolute value is

```math
\frac{j^2 w^2|\sin\theta|}{|j+2z|\,|2+j(2-z)|}.
```

The first follows by taking the limit. The corresponding bound for
each of $`B`$, $`1/(2+j(2-z))`$ and $`z`$ alone is $`w`$.

Telescope the product minus one in the first coefficient. For each
changed factor, cancel one $`1-z`$ and keep the other. After including
$`z^{-h}`$, the rest contains $`h`$ factors of the form $`B/z`$
or $`g_j/z`$, an extra $`B`$, a denominator and possibly $`z`$.
The relative imaginary parts of a product are bounded by the sum
of those of its factors in absolute value. Since
$`\Re(1-z)=w^2/2`$, the absolute real part of the integrand after
summing is bounded by

```math
\frac{4(h+1/2)}{k}\,(3.5 w^2+1.01 h w^4)M^h .
```

For the additional coefficient use $`4M^{h-1}/k`$ in absolute value.
The averages of $`w^j M^h`$ over the circle are at most
$`c_j h^{-(j+1)/2}`$ with $`c_0=0.35,c_2=0.24,c_4=0.47`$
for $`h\ge249`$. Indeed on $`w\le1/2`$ use
$`d\theta/dw\le1.04`$ on the positive half-circle and
$`M^h\le e^{-0.75h w^2}`$. Integrate the Gaussian on the positive
half-line with factor $`1.04/\pi`$. Outside use
$`2^j(1.475)^{-h/2}`$. Substitution gives the stated bound for
either starting bit, also when the assignment reverses the sign.

## How much can first loss exceed the terminal sum?

The Kjos-Hanssen martingale starts at $`\pm1`$, is within one of
the balance and has increments bounded by one. The exponential
supermartingale stopped on a hit gives, for $`R\le t\le n`$,

```math
\Pr_K(T\le t)\le e^{-t I((R-2)/t)}
\le 1.23 e^{-nI(u)}e^{-0.49 x(n/t-1)}.
```

Indeed optimize the bound $`e^{-v(R-2)}(\cosh v)^t`$. The derivative
of $`t I((R-2)/t)`$ is $`\tfrac12\log(1-(R-2)^2/t^2)`$.
Integrate using $`(R-2)^2\ge0.98R^2`$. At $`n`$ the change of
two in the threshold costs a factor at most $`(1+u)/(1-u)`$.

For $`T\le5R`$ use the first bound at $`5R`$ and $`I(v)\ge v^2/2`$.
The cost divided by $`H`$ is at most
$`\sqrt n\,e^{-0.049R+0.4}/(0.79u) < 0.001`$ for $`R\ge500`$.
For $`5R < T\le0.9 n`$ we have $`k=K_T\ge0.4T`$ and
$`h=(n-T)/2\ge n/20`$. The long suffix estimate gives
$`7\sqrt{20}/(0.4T\sqrt n)`$. With $`b=0.9n`$, integration of the
preceding tail bound gives

```math
\begin{aligned}
\mathbb E_K[1/T\,\mathbf 1_{\{T\le b\}}]
&=\Pr_K(T\le b)/b+\int_0^b\Pr_K(T\le t)\,dt/t^2\\
&\le \frac{1.23 e^{-nI(u)}}{n}
\left(\frac{10}9+\frac{1}{0.49x}\right).
\end{aligned}
```

For later hits $`k\ge0.4 n`$, so use $`3/n`$. In total,

```math
(1-3/n)L_K\le A_K+H\left(0.001+
\frac{123}{R}(1.12+2.05/x)\right).
```

## Terminal comparison for moderate tilts

Assume first $`\rho\le1/4`$. The following estimates are in units
of $`H`$.

**Bajaj.** With $`J`$ the number of alternating pairs, the conditional
terminal sum is the simple-walk value at $`n-2J`$. Thus $`A_B\le A_0`$.
The deficit is the expectation of the sum of simple first-hit masses
$`h_{n-2j}(R)`$ for $`0\le j < J`$, where $`h_n(R)=H`$.
For $`j\le6L`$ the ratio of consecutive masses in this sum is

```math
\frac{h_{t-2}(R)}{h_t(R)}=\frac{t^2-R^2}{(t-1)(t-2)}
\le e^{3.2/n},\qquad t=n-2j.
```

Use zero when the earlier hit is impossible. The accumulated ratio
is at most $`e^{19.2 L/n} < 1.034`$. To see that $`\mathbb E J\le L`$,
observe that the [pair probabilities](CONVERGENCE_RATES.md#proof-for-bajajs-rule)
are bounded by $`1/i`$, with savings $`1/2`$ and $`1/12`$ at
$`i=2,4`$. The harmonic sum through $`n-1`$ is less than $`L+7/12`$
by summing through 100 then integrating. For $`J>6L`$ use
$`\Pr(J>6L)\le n 2^{-6L}`$ and $`A_0/H\le1/u^2\le2n`$.
This gives $`(A_0-A_B)/H\le1.04 L`$.

**Kjos-Hanssen.** For each assignment $`\epsilon=\pm1`$, put
$`d=1+\epsilon u`$, $`s=2-d`$, $`a=nd/2`$, $`b=ns/2`$.
Use $`D_a`$ from the [terminal formulas](TWO_CROSSOVERS.md#three-exact-coefficient-formulas).
Write its factors as $`1-(1-z)^2 c_j(z)`$, where
$`c_j=2/(2+j(2-z))`$ for $`1\le j < a`$ and
$`c_a=z/(2+a(2-z))`$. Set
$`C(z)=(1-D_a(z))/(1-z)^2`$ and $`S=\sum c_j(s)`$.
By integration of the decreasing summands,

```math
\frac{2}{d}(L-2)\le S\le 2.23 L.
```

For the lower bound use $`\log(a/(1+2/d))\ge L-2`$.
For the upper bound replace the last numerator by two and sum from
one through $`a`$, using $`2/d>1`$. All factors at $`s`$ lie in
$`(0,1)`$, hence

```math
0\le C(s)\le S,\qquad C(s)\ge
\frac{1-e^{-u^2 S}}{u^2}
\ge\frac2d(L-2)(1-1.12\rho).
```

The deficit for this assignment, including weight one half, is
$`\epsilon[z^b]B^a(1-z)C(z)`$. The pole has canceled, so both
orientations now use ordinary coefficients. The exact zero and
first moments are

```math
[z^b]B^a=(a/n)p,\qquad
\frac{[z^b]\,(1-z)B^a}{[z^b]B^a}=\epsilon u-\frac{s}{n-1}.
```

We bound the cost of replacing $`C(z)`$ by $`C(s)`$ explicitly.
On $`z=s e^{i\theta}`$ put $`w=|1-e^{i\theta}|`$, $`v=sw`$.
Any product of a subset of the factors $`q_j(z)`$ with $`j < a`$
is at most its value at $`s`$ times $`\exp(4.8Lw^2)`$ in modulus.
Indeed, dividing the squared moduli of $`g_j`$ by their real values
squared gives an upper bound $`1/(1+\lambda_j w^2)`$, with

```math
\lambda_j=\frac{2s(1+1/j)}{(d+2/j)^2},\qquad
\lambda_\infty=\frac{2s}{d^2}.
```

The corresponding ratio for $`B`$ is exactly
$`1/(1+\lambda_\infty w^2)`$. Use
$`\lambda_\infty-\lambda_j\le\lambda_\infty(4/d-1)/j\le9.4/j`$
and $`\sum_{j < a}1/j\le L`$ (as $`a\le0.55n`$ and the harmonic
bound above).

We have $`|c_j(z)|\le c_j(s)`$. The bound for
$`|c_j(z)-c_j(s)|`$ is $`v c_j(s)/d`$, plus $`v c_a(s)/s`$ for
the last factor only. Summing gives at most $`2.5 vL`$.
For $`j < a`$,

```math
|q_j(z)-q_j(s)|\le c_j(s)\left((2u+u^2/d)v+v^2\right).
```

Use $`C(z)=\sum_j c_j(z)\prod_{i < j}q_i(z)`$ and telescope the
differences in each product. The double sum of the corresponding
$`c_i(s)c_j(s)`$ is at most $`S^2/2`$. We obtain

```math
|C(z)-C(s)|\le e^{4.8Lw^2}
\left((2.5L+5.3uL^2)v+2.5 L^2 v^2\right).
```

To pass to coefficients put $`D_*=(a/n)p e^{n I(u)}`$. This is
the baseline coefficient divided by $`B(s)^a s^{-b}`$ and is at
least $`0.79 d/(2\sqrt n)`$. With averages over $`-\pi\le\theta\le\pi`$,
the following bounds hold for $`j=1,2,3`$ respectively,

```math
\frac{1}{D_*}\mathrm{avg}_\theta
(1+\lambda_\infty w^2)^{-a/2}e^{4.8Lw^2}v^j
\le m_j n^{-j/2},\qquad (m_1,m_2,m_3)=(0.96,1.3,2.2).
```

Indeed for $`w\le1/4`$, use
$`\log(1+\lambda_\infty w^2)\ge0.92\lambda_\infty w^2`$
and $`a\lambda_\infty=ns/d`$. After including the positive exponent
we have at most $`\exp(-0.439nv^2)`$, since $`sd\le1`$.
Use $`d\theta/dv\le1.01/s`$ on the positive half-circle and
$`0.79sd/2\ge0.39`$. The three Gaussian integrals are bounded by
$`1.01/(\pi\cdot0.39)`$ times
$`\int_0^\infty y^j e^{-0.439y^2}\,dy`$, giving less than
$`0.94,1.26,2.14`$ after scaling.
Elsewhere $`\log(1+\lambda_\infty w^2)\ge0.48 w^2`$
by concavity, so the exponential bound is $`e^{-0.099 n w^2}`$.
The omitted scaled contribution is at most
$`2.2^j n^{(j+1)/2}e^{-0.099 n/16}/0.355`$.
For $`j=3`$ this is below $`0.001`$ at 5000 and decreases thereafter.

Since $`|1-z|\le u+v`$, the error divided by $`H`$ after adding
the assignments with weights $`a/n`$ is at most

```math
W=(2.5L+5.3uL^2)(0.96/\sqrt n+1.3/R)
+2.5 L^2(1.3/n+2.2/(R\sqrt n))+2.46L/R .
```

The last term covers the exact first moment's $`s/(n-1)`$ term.
In fact $`W < 1.3`$. In terms with $`1/\sqrt n`$ or $`1/n`$
set $`n=5000`$ and $`L=\log5000 < 8.52`$, as the corresponding
functions decrease. In terms with only $`1/R`$ use
$`L\le\log(2R^2)`$ and set $`R=500`$, $`\log(500000) < 13.13`$.
Use $`u\le0.1`$ throughout. This proves

```math
\frac{A_B-A_K}{H}
\ge 2(L-2)(1-1.12\rho)-1.04 L-1.3 .
```

**Sign check.** It suffices for this last bound to exceed
$`3 A_0/(nH)+0.001+123(1.12+2.05/x)/R`$, by the first-loss
bounds. Always $`3 A_0/(nH)\le 3/x`$.

- For $`x\ge4`$ use $`\rho\le\min(0.01L,1/4)`$. The lower bound
  is greater than 1.6. On $`8.5\le L\le25`$ minimize the concave
  quadratic at its endpoints, and thereafter use the increasing
  linear bound. The required upper bound is less than 1.16.
- For $`1\le x < 4`$, $`n\ge62500`$ and $`L>11`$.
  Here $`\rho\le16\log(2R^2)/R^2 < 0.001`$. The lower bound exceeds
  5.2 and the required upper bound is below 3.8.
- For $`1/2\le x < 1`$, $`L>12.4`$ and again $`\rho < 0.001`$.
  The lower bound exceeds 6.5. In this range
  $`3 A_0/(nH)\le3(e^{0.51x}/(0.79\sqrt{x})-1) < 4.1`$
  by checking the endpoints. The required sum is less than 5.4.

## Large tilts

If $`\rho>1/4`$ then $`L>25`$, $`u>1/(2\sqrt L)`$.
We compare multiplicatively to avoid subtracting nearly equal deficits.

**Bajaj.** Retain $`J\le6L`$ and terminal sites
$`R+2i`$ with $`0\le i\le6L/u`$. The loss from discarding the
other sites in the simple walk is at most
$`2 e^{-12L} A_0/u`$ by the geometric ratio. At every retained site
and every retained pair deletion,

```math
\frac{p_{t-2}(R+2i)}{p_t(R+2i)}
=\frac{t^2-(R+2i)^2}{t(t-1)}\ge e^{-1.02u^2}.
```

Indeed $`(R+2i)/t\le u(1+48L^2/n)/(1-12L/n)\le1.001u`$.
By Jensen, $`\mathbb E e^{-1.02u^2J}\ge e^{-1.02\rho}`$.
Discarding $`J>6L`$ costs at most $`n2^{-6L}`$. Thus
$`A_B\ge0.99 A_0 e^{-1.02\rho}`$.

**Kjos-Hanssen.** Here
$`D_a(s)\le\exp(-(2/d)(L-2)u^2)\le e^{-1.67\rho}`$.
In the coefficient formula keep $`D_a(s)`$ times the baseline.
For the rest telescope the factor differences as before, now dividing
by the full real product. Each real factor exceeds 0.99. Including
the last factor gives

```math
\left|\frac{D_a(z)}{D_a(s)}-1\right|
\le e^{4.8 L w^2}\, 6L(uv+v^2).
```

Indeed the sum of the absolute factor differences is bounded by
$`S(2uv+v^2)+2.5L u^2 v`$. Since $`|1-z|\ge u`$ the error
after summing is at most

```math
p e^{-1.67\rho}\,6L(0.96/\sqrt n+1.3/(nu))
<0.001 A_0 e^{-1.67\rho}.
```

This uses $`L>25`$ and $`n=e^L`$. Finally,
$`\Pr_K(T\le n/2)\le1.23e^{-nI(u)-0.49x}\le n^{-2} A_0`$,
since $`x>n/(4L)`$. Later hits have $`K_T\ge0.2n`$, so the
conditional sign costs at most $`6/n`$. Hence

```math
\frac{L_K}{A_0}\le\frac{1.001e^{-1.67\rho}+n^{-2}}{1-6/n}
<0.99e^{-1.02\rho}\le\frac{L_B}{A_0}.
```

The strict inequality uses $`1/4 < \rho\le0.01L`$. This finishes
both ranges.
