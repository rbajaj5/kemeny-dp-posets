# An explicit cutoff for the late crossover

**Theorem.** Under the [fair opening assignment](RADIUS_CROSSOVERS.md),
let $`T`$ be the first turn at which the attack balance reaches $`R`$,
$`L_X(n)=\Pr_X(T\le n)`$ and $`F(n)=L_K(n)-L_B(n)`$, with $`B`$ for
Bajaj and $`K`$ for Kjos-Hanssen. For $`n\equiv R\pmod 2`$ the following
inequality holds at every turn from the indicated cutoff on.

```math
n F(n)-(n-1)F(n-2)>0.
```

| Integer radius | Cutoff |
|---|---:|
| 31 through 49 | 250,000 |
| 50 through 199 | 100,000 |
| 200 and above | $`2R^2`$ |

In particular, once the difference is nonnegative it stays strictly
positive at all later turns of hit parity in this range. If it is
negative at any turn in the range there is exactly one further reversal by
[eventual positivity](FIRST_PASSAGE.md#fair-start). The other parity
repeats the preceding comparison.

The proof combines the survival and individual hit identities from
[the late comparison](CROSSOVER_LATE.md). The particular weights above
eliminate the limiting correction at a hit. This leaves a positive
term growing like a logarithm and errors that can be bounded directly.
Run `python scripts/effective_late.py` to check the finite arithmetic,
including the final margins. The argument uses natural logarithms.

## 1. Kernels and normalization

Throughout, $`R\ge31`$, $`n\ge\max(80000,2R^2)`$,
$`L=\log n`$, $`M=R n^{-3/2}`$, $`u=\lceil n/2\rceil`$.
All error allowances in the final comparison are in units of $`M`$.

For independent fair signs $`Y_i`$, let

```math
D_j(r,d)=\mathbb E\left[Y_1\cdots Y_j\,
 \mathbf1_{\{Y_1+\cdots+Y_r=d\}}\right],\qquad 0\le j\le r.
```

In the earlier notation $`D_0=p`$, $`D_1=h`$, $`D_2=j_r`$,
$`D_3=k_r`$ and $`D_4=\ell_r`$. Conditioning on the next sign gives
$`D_j(r-1,d-x)=D_j(r,d)+xD_{j+1}(r,d)`$ for $`x=\pm1`$.
Applying this twice gives $`D_j(r,d)-D_j(r-2,d)=D_{j+2}(r,d)`$.
All uses below have enough remaining steps for these identities.

Two bounds will be useful. Fourier inversion, symmetry and
$`\cos v\le e^{-v^2/2}`$ on $`[0,\pi/2]`$ give, for $`r>j`$,

```math
|D_j(r,d)|\le\frac2\pi\int_0^\infty v^j e^{-(r-j)v^2/2}\,dv.
```

In particular $`p_r(d)\le0.8/\sqrt r`$. For $`r\ge700`$ one may
use $`0.81r^{-3/2}`$ and $`1.31r^{-2}`$ for $`D_2,D_3`$.
For $`r\ge39999`$, valid constants multiplying $`r^{-(j+1)/2}`$
for $`j=2,3,4,5`$ are $`0.81,1.30,2.41,5.2`$ respectively.
The integral constants before replacing $`r-j`$ by $`r`$ are
$`\sqrt{2/\pi},4/\pi,3\sqrt{2/\pi},16/\pi`$.

Also, averaging the sign product over all size-$`j`$ subsets gives
a function of the sum. Distinct products are orthogonal, so its
second moment is $`1/\binom rj`$. By symmetry and Cauchy-Schwarz,

```math
\sum_{d>0}d^a |D_j(r,d)|
\le\frac12\sqrt{\frac{\mathbb E(Y_1+\cdots+Y_r)^{2a}}{\binom rj}}
\quad(a=1,2).
```

The two moments in the numerator are $`r`$ and $`3r^2-2r`$.
The following kernels always use the same fixed $`n`$, with arguments
$`(r,d)`$ suppressed.

```math
A=D_1+(n-1)D_3,\qquad B=D_2+(n-1)D_4,\qquad C=D_3+(n-1)D_5.
```

Here $`B`$ as a kernel is distinct from the subscript for Bajaj.
For $`r=n-t`$, $`0\le t\le u`$, $`x=t/n`$, the Fourier bounds imply

```math
|B|\le n^{-3/2} b(x),\qquad |C|\le n^{-2} c(x),
```

```math
b(x)=3.3+7.3x+37x^2\le3.3+26x,\qquad
c(x)=6.5+18.2x+126x^2\le6.5+81.3x.
```

Indeed, bound $`0.81(1-x)^{-3/2}+2.41(1-x)^{-5/2}`$ and
$`1.30(1-x)^{-2}+5.2(1-x)^{-3}`$ by the quadratics on
$`[0,0.50001]`$ using their positive Taylor coefficients of order
two and higher. For the second bound we will also use
$`|C| n^2\le6.5+81x`$, by convexity of the original expression
and its value at $`0.50001`$.

## 2. Turn estimates

Use $`s`$ for the sign assigned to bit one, $`X_t`$ for the move sign,
$`S_t`$ for the attack balance and $`K_t`$ for the number of ones.
Let $`b_t`$ be the correction making $`S_t-b_t`$ a martingale,
$`\mu_t=\mathbb E_t X_{t+1}`$ and
$`c_t=\mathbb E_t[b_{t+1}X_{t+1}]`$ with the history through $`t`$
known. These time-indexed quantities are the ones in the
[stopped identity](CROSSOVER_LATE.md#a-stopped-identity-for-a-single-hit).

For Bajaj, $`b_t=a_t X_t`$, $`a_t=\int_0^1 v^{t-1}e^{v-1}\,dv`$,
$`c_t=a_{t+1}`$ and $`|\mu_t|=1/t`$. Under Kjos-Hanssen, writing
$`k=K_t`$ and $`z`$ for the current bit, we have

```math
b_t=-\frac{2s(1-z)}{k+2},\qquad |\mu_t|=\frac1{k+1},\qquad
c_t=\frac1{k+1}-\frac{2(1-z)}{(k+1)(k+2)}.
```

Under Kjos-Hanssen the conditional probability of a one is at least
$`1/4`$. Thus $`K_t`$
dominates a binomial count with $`t`$ trials of probability $`1/4`$,
giving $`\mathbb E[1/(K_t+1)]\le4/(t+1)`$ by integration of the
generating function. Under either assignment and either rule,

```math
\mathbb E|b_t|\le\min(1,8/t),\qquad
\mathbb E c_t\le4/t,\qquad
\sum_{i=1}^{v-1}\mathbb E c_i\le2\log(v+1).
```

For the last inequality use the
[completed gap sum](CROSSOVER_ASYMPTOTICS.md#3-evaluate-the-sum-and-control-the-hits)
under Kjos-Hanssen. It gives $`2\mathbb E H_{K_v+2}-3`$ before
subtracting the incomplete part, with $`H_j`$ the harmonic number.
Use $`H_j\le1+\log j`$ and $`K_v\le v`$. For Bajaj sum
$`a_{i+1}\le1/(i+1)`$.

Set $`\alpha_B=a_1`$ and $`\alpha_K=0`$. We need

```math
\alpha_B+\sum_{t=1}^{n-3}\mathbb E_B c_t\le L,\qquad
\sum_{t=1}^{n-3}\mathbb E_K c_t\ge2L-3.4.
```

Indeed $`\log j+0.57\le H_j\le\log j+0.59`$ for $`j\ge100`$
by integral comparison from 100. For Bajaj
$`\sum_{i=1}^4 a_i=4/e`$, saving more than 0.59 from $`H_{n-2}`$.
For Kjos-Hanssen put $`v=n-2`$. Conditional on the history at $`v`$,
the unfinished part costs at most $`2/(K_v+2)`$. Restrict the
completed sum minus this cost to $`K_v\ge0.49v`$.
The excluded probability is at most $`e^{-v/5000}`$ by the
[bounded increment estimate](LAST_CROSSOVER.md#upper-bound-for-kjos-hanssen)
for $`s(S_t-b_t)-1`$. The retained lower bound is
$`(1-e^{-v/5000})(2\log(0.49v)+1.14-3-2/(0.49v))\ge2L-3.4`$.
The discarded integrand is nonnegative even at $`K_v=1`$.

For the fair assignment, $`0\le\mathbb E b_T\le0.005`$.
For Bajaj this follows from the [inverse hit time bound](FIRST_PASSAGE.md#fair-start)
$`1/(R(R-1))`$. For Kjos-Hanssen the mean is
$`\mathbb E_{K,-}[1/(K_T+2)]`$. On the same path, increasing the
radius cannot decrease $`K_T`$. The [integer check](../scripts/effective_late.py)
at radius 31, using 512 steps with the certified remainder, bounds this
mean by 0.005.

### A second moment for the random coefficient

For Kjos-Hanssen write $`e_t=c_t-2/t`$. Then

```math
\|e_t\|_2\le2.7t^{-3/2}.
```

The verifier checks $`1\le t < 1600`$ by propagating unabsorbed masses
with upward rounding and summing an upper bound on $`t^3\mathbb E e_t^2`$.
For larger $`t`$ let $`Z=2K_t-t`$. The martingale $`s(S_t-b_t)-1`$
starts at zero and has increments of magnitude at most one. Its
second and fourth moments are bounded by $`t`$ and $`3t^2`$.
For the fourth moment, convexity bounds the one-step conditional
fourth moment at value $`y`$ by $`y^4+6y^2+1`$.
The martingale differs from $`Z`$ by at most one.

On $`K_t\ge3t/8`$, expand
$`2/(t+Z+2)`$ through its linear term, using the exact remainder
$`2(Z+2)^2/(t^2(t+Z+2))`$. On the complement, of probability
at most $`e^{-t/32}`$, use $`|e_t|\le1/2`$. By the triangle inequality,

```math
t^{3/2}\|e_t\|_2
\le 2+\frac{6+(8/3)(1.32+3/\sqrt t)^2+128/9}{\sqrt t}
+\frac12 t^{3/2} e^{-t/64}\le 2.7.
```

## 3. A bound for a single surviving distance

Under either starting assignment and either law, for $`t\ge39999`$,

```math
\Pr(T>t,\ R-S_t=d)\le 2 R d\,t^{-3/2}\qquad(d\ge1).
```

Let $`w=\lfloor4\sqrt t\rfloor`$, $`m=t-w`$. From any surviving
history at $`m`$, compare the last $`w`$ steps with fair signs. For
Kjos-Hanssen exclude $`K_m < 0.45m`$, of probability at most
$`e^{-m/200}`$. Every continuation otherwise has likelihood ratio at
most $`\exp(2.23w/m)\le1.047`$ under either rule.

For a fair walk starting at distance $`y`$ the surviving mass at
distance $`d`$ after $`r`$ steps is, by reflection,

```math
W_r(y)=p_r(y-d)-p_r(y+d)
=2\sum_{j=0}^{d-1} D_1(r+1,y+1-d+2j).
```

The last equality telescopes adjacent binomial masses. Denote by
$`V_r,U_r`$ the same sums with $`D_2,D_3`$ in place of $`D_1`$.
In particular $`V_r(0)=-W_{r-1}(1)\le0`$. Also
$`W_t(R)\le1.6 R d/t^{3/2}`$. In its sum, opposite arguments of the
odd kernel cancel, leaving positive arguments whose sum is $`Rd`$.
Use $`D_1(r,y)=y p_r(y)/r`$ and the central mass bound.

Stop $`W_{t-i}(R-S_i)-b_i V_{t-i}(R-S_i)`$ at $`T\wedge m`$.
The two kernel identities and the martingale property give conditional
drift $`-c_i U_{t-i}(R-S_i)`$ before stopping. At a hit the stopped
value is nonnegative. At turn one it is
$`W_t(R)+(s-b_1)V_t(R)-sb_1 U_t(R)`$. Thus, using $`|s-b_1|\le1`$,

```math
\begin{aligned}
\mathbb E[\mathbf1_{\{T>m\}} W_w(R-S_m)]
\le {}& W_t(R)+1.62d\, t^{-3/2}+2.62d\,t^{-2}\\
&+2.62d\sum_{i=1}^{m-1}\frac{\mathbb E c_i}{(t-i)^2}
+\frac{1.62d}{w^{3/2}}\frac8m.
\end{aligned}
```

In the sum use $`2\log t`$ for the sum of the coefficients through
$`t/2`$, and $`8/t`$ for each later coefficient. Since
$`\sum_{r>w}r^{-2}\le1/w`$, the sum is at most
$`8\log t/t^2+8/(tw)`$. Thus the right side is at most
$`(1.6R+8.3)d/t^{3/2}`$, using $`w\ge3.99\sqrt t`$ and
$`m\ge0.979t`$. Multiply by 1.047 and add the exceptional probability
to obtain the stated bound for $`R\ge31`$.

## 4. A comparison without the limiting correction

Set $`d_i=R-S_i`$ and $`J_i=\mathbf1_{\{T>i\}} A(n-i,d_i)`$ for
$`0\le i\le n-3`$. For one law let

```math
Q=\alpha A(n,R)+\sum_{i=1}^{n-3}\mathbb E[J_i c_i],\qquad
H=\mathbb E\left[\mathbf1_{\{T\le n-2\}}
 \frac{T b_T p_{n-T}(0)}{n-T-1}\right].
```

At time $`t=n-2`$ define $`\delta`$ as the conditional probability of
two successive attacks minus $`(1-b_t)/4`$. Put
$`E=n\mathbb E[\mathbf1_{\{T>t,\,d_t=2\}}\delta]`$. The exact
identity we need is

```math
n F(n)-(n-1)F(n-2)=Q_B-Q_K+H_B-H_K+E_K-E_B.
```

Indeed, take $`n`$ times the
[single-hit formula](CROSSOVER_LATE.md#a-stopped-identity-for-a-single-hit)
with its exact endpoint correction and subtract the
[survival identity](LAST_CROSSOVER.md#a-finite-time-identity) at $`n-2`$.
The simple-walk terms are common to both rules. The drift kernel is
$`n D_3(r,d)+D_1(r-2,d)=A(r,d)`$. For $`r=n-T`$ even and at least two,
$`p_{r-2}(0)=r p_r(0)/(r-1)`$, giving the factor $`T/(r-1)`$ in $`H`$.

### Boundary and endpoint costs

We claim
$`H_B-H_K+E_K-E_B\ge-(4.1+10/R)M`$.
Clearly $`H_B\ge0`$. For Kjos-Hanssen only the defender-first half
contributes to $`H_K`$, and then $`b_T=4/(T-R+4)`$.
For $`T\le n/2`$ use $`\mathbb E[T b_T]\le4.04`$. Indeed, for
$`T\ge2R`$ use $`T b_T\le8`$ in that half. For earlier hits
$`T b_T\le R`$ and their probability is bounded by
$`e^{-(R-2)^2/(4R)}`$ by stopping the exponential supermartingale
of the centered bounded-increment walk at the hit or $`2R`$.
Here $`R e^{-(R-2)^2/(4R)} < 0.04`$ from 31 onward. Since
$`p_r(0)/(r-1)\le2.27 n^{-3/2}`$ for $`r\ge n/2`$, the early cost
is at most $`10M/R`$.

For $`t>n/2`$ the defender-first hit mass at $`t`$ is at most
$`1.001 R t^{-3/2}`$. Apply section 3 at $`t-1`$, distance one,
then multiply by at most $`(1+2/(t-R))/2`$ for the attack step.
Now $`t b_t/2\le2.02`$ on these hits since $`R/n\le1/400`$.
For even $`r\ge2`$, the weights
$`p_r(0)/(r-1)=p_{r-2}(0)-p_r(0)`$ sum to one.
The sum up to $`n/2`$ after multiplying by $`(n/(n-r))^{3/2}`$
is at most $`1+4(1+0.8\sqrt{n/2})/n`$. Indeed the multiplier
is at most $`1+4r/n`$ and $`r p_r(0)/(r-1)=p_{r-2}(0)`$.
Thus the late cost is at most $`2.06M`$.

For Bajaj at $`t=n-2`$,
$`4\delta=-1/(n-1)+X_t(a_t-1/(n-1))\le0`$ by $`0\le a_t\le1/t`$.
For Kjos-Hanssen at distance two, let $`k=K_t`$ and $`a=(1+s)/2`$.
The probability of the two attacks is

```math
\frac14\left(1-\frac{X_t}{k+1}\right)
\left(1-\frac1{k+1+a}\right),\qquad b_t=\frac{X_t-s}{k+2}.
```

Substitution gives $`n\delta=-n/(n+R)`$ for $`s=1`$. For $`s=-1`$
it gives $`4\delta=(-1+X_t/(k+1))/((k+1)(k+2))`$ with
$`k=(n-R)/2`$, so $`n\delta\ge-2/n`$. Section 3 at distance two
and the two half weights give $`E_K\ge-2.01M`$.
This proves the claimed combined bound with room to spare.

## 5. Comparing the drifts

Replace $`J_t`$ by $`J_0=A(n,R)`$ in $`Q`$. We give four bounds
$`M E_1,\ldots,M E_4`$ on the resulting errors, summed over both
laws. For the deterministic part of $`c_t`$ use $`a_{t+1}`$ under
Bajaj and $`2/t`$ under Kjos-Hanssen. The remaining coefficient is
zero under Bajaj and $`e_t`$ under Kjos-Hanssen.

### Mean increments through the midpoint

Put $`v=\min(t,u)`$. First estimate $`|\mathbb E J_v-J_0|`$.
Stop $`A(n-i,d_i)-b_i B(n-i,d_i)`$ at $`T\wedge v`$.
Its initial expectation at turn one is $`J_0-\alpha C(n,R)`$,
its conditional drift is $`-c_i C(n-i,d_i)`$ and $`A(r,0)=0`$.
Therefore

```math
|\mathbb E J_v-J_0|
\le\frac{6.5+2L(6.5+81v/n)}{n^2}
+\frac{b(v/n)}{n^{3/2}}\left(\min(1,8/v)+0.005\right).
```

Here $`\sum_{i < v}\mathbb E c_i\le2\log(v+1)\le2L`$.
Sum with weight $`3/t`$, bounding the two deterministic coefficients
together. In the term with $`\min(1,8/v)`$ use

```math
\sum_{t=1}^{n-3}\frac{b(v/n)}{t}\min(1,8/v)
\le3.3(H_8+1)+208(1+L)/n+16.4\cdot17/n < 13.
```

For $`t\le u`$ this follows from the linear bound on $`b`$ and
$`\sum_{t>8}t^{-2}\le1/8`$. The last term covers $`t>u`$.
Thus an allowance in units of $`M`$ is

```math
E_1=\frac3R\left(
\frac{6.5(L+1)+2L(6.5(L+1)+81)}{\sqrt n}
+13+0.005(3.3(L+1)+26)\right).
```

### Random coefficient through the midpoint

Under Kjos-Hanssen put $`\tau=T\wedge t`$ for $`t\le u`$.
The kernel identities imply the pathwise inequality

```math
|J_t-J_0|\le |S_\tau| n^{-3/2} b(t/n)
+\frac t2 n^{-2} c(t/n).
```

Indeed $`J_t=A(n-\tau,R-S_\tau)`$. If $`\tau`$ is odd, first
take one step in the direction of $`S_\tau`$, costing at most
the bound on $`B`$. Then adjust time in pairs, costing the bound
on $`C`$ per pair, and adjust distance in pairs, costing twice
the bound on $`B`$ per pair. For even $`\tau`$ omit the first step.

Orthogonality of the increments of the stopped martingale gives
$`\|S_\tau-b_\tau\|_2\le\sqrt t`$, so
$`\|S_\tau\|_2\le\sqrt t+2/3`$. Apply Cauchy-Schwarz and the moment
estimate of section 2 to $`\mathbb E[(J_t-J_0)e_t]`$. The resulting
allowance is

```math
E_2=\frac{2.7}{R}\left(3.3(L+1)+27\right).
```

In detail, summing the three terms after removing $`2.7/R`$ gives

```math
\begin{aligned}
\sum_{t=1}^u b(t/n)/t &\le 3.3(L+1)+8.5,\\
\frac23\sum_{t=1}^u b(t/n)t^{-3/2} &\le7,\\
\frac1{2\sqrt n}\sum_{t=1}^u c(t/n)t^{-1/2} &\le11.5.
\end{aligned}
```

Use the quadratics of section 1 in the first and third lines and
the linear bound on $`b`$ in the second. These estimates follow from
$`\sum_{t=1}^u t^{-3/2}\le3`$, $`\sum_{t=1}^u t^{-1/2}\le2\sqrt u`$
and $`\sum_{t=1}^u t^a\le(u+1)^{a+1}/(a+1)`$ for $`a\ge0`$.

### Mean increments after the midpoint

For Kjos-Hanssen exclude $`K_i < 2i/5`$ at each $`i\ge u`$.
The probability is at most $`e^{-i/50}`$. On the rest
$`|\mu_i|\le2.5/i`$ and
$`|e_i|\le2.5(|S_i|+7)/i^2`$, directly from section 2.
The total contribution of the exceptions to each of the next
two bounds, in units of $`M`$, is at most $`1/\sqrt n`$.
Indeed all kernels $`D_j`$ have magnitude at most one, so even
$`10 n^3 e^{-n/100}/M\le1/\sqrt n`$.

For $`t>u`$ telescope $`\mathbb E J_t-\mathbb E J_u`$ using the
conditional mean increments $`\mathbf1_{\{T>i\}}\mu_i B(n-i,d_i)`$.
At $`i`$ set $`r=n-i`$. The sum of the future weights $`1/t`$ is
at most $`\log(n/i)\le1.4r/n`$. The combined coefficient from the
two laws including the biases is bounded by $`(1+2\cdot2.5)/i=6/i`$.
By section 1,

```math
\sum_{d>0} d |B(r,d)|\le
\frac{0.71}{\sqrt{r-1}}+\frac{2.45n}{(r-3)^{3/2}}.
```

Together with section 3 this gives the following allowance,

```math
\begin{aligned}
&\frac{1}{\sqrt n}+\frac{16.8}{n^2}
\sum_{4\le r\le n/2}\frac{r}{(1-r/n)^{5/2}}
\left(\frac{0.71}{\sqrt{r-1}}+\frac{2.45n}{(r-3)^{3/2}}\right)\\
&\le E_3=\frac{180}{\sqrt n}.
\end{aligned}
```

For the first term of the sum use
$`r/\sqrt{r-1}\le1.16\sqrt r`$, $`(1-r/n)^{-5/2}\le5.66`$
and $`\sum_{r\le n/2}\sqrt r\le0.236 n^{3/2}`$.
For the second, write $`r=q+3`$ and use the chord
$`(1-r/n)^{-5/2}\le1+9.32 r/n`$ on the $`q^{-1/2}`$ part, and
5.66 on the $`3q^{-3/2}`$ part. This gives

```math
\frac1{\sqrt n}\sum_{4\le r\le n/2}
\frac{r}{(r-3)^{3/2}(1-r/n)^{5/2}}
\le 1.415+9.32(0.236+3\cdot1.415/n)+9\cdot5.66/\sqrt n < 3.81.
```

### Random coefficient after the midpoint

It remains to bound the sum of
$`\mathbb E[(J_t-J_0)e_t]`$ for $`t>u`$. The constant part costs
at most $`4/\sqrt n`$ in units of $`M`$ since
$`|J_0|\le1.61M`$ and $`\sum_{u < t\le n} 2.7t^{-3/2}\le 5.4(\sqrt2-1)/\sqrt n`$.

For the remaining term, use $`|S_t|\le R+d_t`$ and section 3.
By the moment bounds of section 1, for $`r\ge3`$,

```math
\begin{aligned}
\sum_{d>0}d|A(r,d)|&\le \frac12+\frac{1.23n}{r-2},\\
\sum_{d>0}d^2|A(r,d)|&\le0.87\sqrt r+\frac{2.61n}{\sqrt{r-2}}.
\end{aligned}
```

With $`w_r=1+21r/n\ge(1-r/n)^{-7/2}`$, we obtain

```math
\begin{aligned}
&\frac5{\sqrt n}+\frac5{n^2}\sum_{3\le r\le n/2}w_r
\left((R+7)\left(\frac12+\frac{1.23n}{r-2}\right)
+0.87\sqrt r+\frac{2.61n}{\sqrt{r-2}}\right)\\
&\le E_4=5\left(\frac{R+7}{n}(1.23L+18)+\frac{20}{\sqrt n}\right).
\end{aligned}
```

The first term includes the exceptional histories. To check the sum,
use $`w_r\le11.5`$ on the constant and $`\sqrt r`$ terms. Putting
$`q=r-2`$ in the other terms gives

```math
\sum_{3\le r\le n/2}\frac{w_r}{r-2}
\le L+1+10.5+42(L+1)/n\le L+11.51,
```

```math
\frac1{\sqrt n}\sum_{3\le r\le n/2}\frac{w_r}{\sqrt{r-2}}
\le1.415+21(0.236+2\cdot1.415/n)\le6.373.
```

## 6. Positive margins

By the explicit formula for $`D_3`$,

```math
-J_0=\frac{2n-R^2}{n-2}\frac{R}{n}p_n(R).
```

For $`v=R^2/n`$ we have $`p_n(R)\ge0.79 e^{-0.51 v}/\sqrt n`$.
Indeed the central mass at the correct parity equals the even central
mass at time $`n+(n\bmod2)`$. The latter is at least
$`\sqrt{2/(\pi(n+2))}`$ by the Wallis bound. This also follows by
integrating consecutive powers of cosine on $`[0,\pi/2]`$.
Each ratio going out from the center has logarithm
$`\log((1-z)/(1+z))\ge-2z/(1-z^2)`$ for
$`z=(i+1)/(n+1)`$ on the step from $`i`$ to $`i+2`$.
Sum these bounds using $`R/n\le1/400`$.

Apply the coefficient estimates from section 2 and all error allowances.
The result, divided by $`M`$, is at least

```math
0.79(2-v)e^{-0.51v}(L-3.4)
-\sum_{j=1}^4 E_j - 4.1 -10/R.
```

The [rational calculation](../scripts/effective_late.py) bounds
$`1/R`$ by its largest value in each row below and bounds $`v`$
by its largest value, using $`1/2`$ for the last row.
For $`(R+7)/n`$ in $`E_4`$ use the largest radius in each finite
row, and $`0.734/\sqrt n`$ in the last row.
Use the cubic Taylor lower bound for the exponential. All terms of
the form $`L^j/n^a`$ that occur with $`a>0`$ decrease for $`L>11`$.
The coefficient of the remaining linear term in $`L`$ is positive.
It therefore suffices to use the minimum $`n`$ for each row.

| Radius | Minimum $`n`$ used in the comparison | Strict lower bound |
|---|---:|---:|
| 31 to 49 | 250,000 | 0.77 |
| 50 to 79 | 100,000 | 1.49 |
| 80 to 119 | 100,000 | 2.50 |
| 120 to 159 | 100,000 | 2.33 |
| 160 to 199 | 100,000 | 1.39 |
| 200 onward | 80,000 with $`n\ge2R^2`$ | 0.37 |

All entries are positive. This proves the weighted inequality and
hence the claimed restriction on further changes of order.
