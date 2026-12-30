# The first crossover at large radius

In the [fair-start game](RADIUS_CROSSOVERS.md) write $`L_B(n)`$ and
$`L_K(n)`$ for the probabilities of a first loss by turn $`n`$. Count
only changes between strict signs of $`L_K-L_B`$, ignoring equalities.

**Theorem.** For all sufficiently large integer radii $`R`$, there is
exactly one crossover in $`R\le n\le 3R/2`$. If $`C_1(R)`$ is its turn,
then, with natural logarithms,

```math
C_1(R)=R+\frac{2R}{\log R}
\left(W\!\left(\frac{\log R}{8}\right)+o(1)\right).
```

Here $`W(x)`$ denotes the positive solution of $`W e^W=x`$ for $`x>0`$.
Kjos-Hanssen leads first, then Bajaj. The proof compares two sums of
terminal probabilities with the same binomial factor. We estimate their ratios
on **adjacent** turns of hit parity to rule out repeated reversals near
the transition.

## 1. Terminal probabilities

Write $`S_n`$ for attacks minus defenses and $`T`$ for the first hit of
$`R`$. The first hit has the parity of $`R`$, so take

```math
n=R+2l,\qquad m=n-l=R+l,\qquad 0\le l\le R/4.
```

For any of the laws put
$`A(n)=\Pr(S_n\ge R)+\Pr(S_n>R)`$. We use $`A_B`$ for the fair
Bajaj law and $`A_+`$ for **half** the Kjos-Hanssen value conditional
on the attacker moving first. Similarly put
$`L_\pm(n)=\tfrac12\Pr_{K,\pm}(T\le n)`$, so $`L_K=L_++L_-`$.
Here $`\Pr_{K,+}`$ and $`\Pr_{K,-}`$ condition on the attacker
and defender starting, respectively.

Use the complex variable $`w`$ and set

```math
u=\frac{1-w}{1+w},\qquad y=1-u^2,\qquad
\alpha=1+w,\qquad \beta=(1+w)u^2.
```

We will obtain
$`A_X(n)=2^{-n}[w^l]\,(1+w)^n F_X(w)`$, where the functions $`F_X`$
depend also on $`n`$ or $`m`$. The notation $`[w^l]`$ means taking
the coefficient of $`w^l`$.

**Bajaj.** Mark each link $`i`$ independently with probability $`1/i`$.
Reverse the sign on a marked link and draw a fresh fair sign otherwise.
Pair consecutive signs greedily within the resulting alternating runs.
As in the [terminal comparison](CONVERGENCE_RATES.md#proof-for-bajajs-rule),
conditional on the marks each pair contributes one defense and each
unpaired sign is independently fair. Let $`J_t`$ count pairs through
turn $`t`$ and $`M_t(y)=\mathbb E y^{J_t}`$. The generating function
for the number of defenses is $`2^{-n}(1+w)^n M_n(4w/(1+w)^2)`$.
Adding the tails through $`l`$ and $`l-1`$ gives

```math
F_B(w)=\frac{1+w}{1-w} M_n(y).
```

**Kjos-Hanssen, attacker first.** Let $`G_j`$ count zeros between the
$`j`$th and $`(j+1)`$st ones. These [independent gaps](ADVERSARIAL_BALLOTS.md#long-games)
have generating functions $`g_j(z)=(j+2z)/(2+j(2-z))`$. The two
terminal events require at least $`m`$ and at least $`m+1`$ ones.
In terms of their arrival times this gives

```math
A_+(n)=[z^l]\frac{1+z g_m(z)}{2(1-z)}\prod_{j=1}^{m-1}g_j(z).
```

Substitute $`z=2w/(1+w)=1-u`$ in the coefficient integral. Then
$`dz/z=dw/(w(1+w))`$ and
$`g_j(z)=(1+w)(1-\beta/(j+\alpha))/2`$. Collecting factors gives

```math
F_+(w)=\frac{1}{1-w}
\left(1-\frac{(1-u)\beta}{2(m+\alpha)}\right)
\prod_{j=1}^{m-1}\left(1-\frac{\beta}{j+\alpha}\right).
```

## 2. Uniform analytic estimates

On a fixed complex neighborhood of the real interval $`0\le w\le1/5`$
the two functions have the form

```math
F_X(w)=f_X(w)(1+O(1/N)),\qquad
f_X(w)=w^a g_X(w)N^{\phi_X(w)}.
```

Here $`N^{\phi}=\exp(\phi\log N)`$. The error is uniform, and the
functions $`g_X`$ are independent of $`N`$, analytic and nonzero on a
neighborhood of this interval.

| Law | $`N`$ | $`a`$ | $`\phi_X(w)`$ | $`g_X(0)`$ |
|---|---:|---:|---|---:|
| Bajaj | $`n`$ | 1 | $`-u^2`$ | 8 |
| Kjos-Hanssen, attacker first with weight one half | $`m`$ | 0 | $`-\beta`$ | 1 |

For Kjos-Hanssen the factors of the product are nonzero on a common
neighborhood since $`\alpha-\beta=4w/(1+w)`$. Their logarithms are
$`-\beta/j+O(j^{-2})`$ uniformly, using the branch real at zero.
Summing gives $`-\beta\log m`$ plus an analytic function independent
of $`m`$ and a uniform $`O(1/m)`$ remainder. At zero the product is
exactly $`1/m`$.

For Bajaj put $`U_t=\mathbb E[y^{J_t}\mathbf 1_{\{\text{last sign unpaired}\}}]`$.
A pair ending at $`t`$ contributes
$`yU_{t-1}/(t-1)`$ to $`M_t`$. The next sign is unpaired unless a
marked link follows an unpaired sign. Thus

```math
U_1=1,\quad U_2=0,\quad
U_{t+1}=(1-1/t)U_t+\frac{y}{t-1}U_{t-1}\quad(t\ge2).
```

Put $`v_t=(t-1)U_t`$. Then $`v_3=v_4=2y`$ and
$`v_{t+1}=v_t+ytv_{t-1}/((t-1)(t-2))`$ for $`t\ge4`$.
The ratios $`r_t=v_{t+1}/v_t`$, extended at zero, satisfy

```math
r_3=1,\qquad r_t=1+\frac{yt}{(t-1)(t-2)r_{t-1}}.
```

For real $`0\le y\le5/9`$ all these ratios are at least one.
Take a small complex neighborhood of this interval where $`|y|\le1`$
and the finitely many ratios through $`r_7`$ are analytic and
have real part greater than $`1/2`$. Inductively the latter bound
persists since $`2t/((t-1)(t-2)) < 1/2`$ for $`t\ge8`$.
Thus $`\log r_t=y/t+O(t^{-2})`$ uniformly. This neighborhood
contains the image of a neighborhood of $`0\le w\le1/5`$ under
$`y=4w/(1+w)^2`$. Summation as above and the identity

```math
M_n(y)=\frac{v_n}{n-1}
\left(1+\frac{y}{(n-2)r_{n-1}}\right)
```

give $`M_n(y)=2y n^{y-1}G(y)(1+O(1/n))`$ with $`G(0)=1`$ and
$`G`$ analytic and nonzero. This proves the table, including the factor
$`8`$ from $`2y`$ at small $`w`$.

For the rest of each coefficient circle, the crude bound
$`|F_X(w)|\le Cn^C`$ holds on the full disk $`|w|\le1/5`$.
For Kjos-Hanssen take absolute values of the factors $`1+O(1/j)`$.
For Bajaj, $`|y|\le5/4`$ there, and $`J_n`$ is at most the number of
marked links. In particular $`\mathbb E 2^{J_n}\le n`$.

## 3. Adjacent binomial coefficients

Define

```math
\mathcal C_{n,l}(F)=
\frac{[w^l]\,(1+w)^n F(w)}{\binom nl},\qquad s=\frac lm,\qquad
b_{n,l}=2^{-n}\binom nl.
```

For $`1\le l\le R/4`$ we first claim, uniformly as $`R\to\infty`$,

```math
A_X(n)/b_{n,l}=\mathcal C_{n,l}(F_X)=f_X(s)(1+o(1)).
\qquad (1)
```

Take the circle $`w=s e^{i\theta}`$, $`|\theta|\le\pi`$. Then

```math
\mathcal C_{n,l}(F)=\int_{-\pi}^{\pi}
\frac{(1+w)^n w^{-l}}{\binom nl}F(w)\,\frac{d\theta}{2\pi}.
```

The absolute value of the factor multiplying $`F(w)`$ is at most
$`C\sqrt l\,e^{-c l\theta^2}`$ for positive constants $`C,c`$.
Indeed, Stirling's bounds give
$`(1+s)^n s^{-l}/\binom nl=O(\sqrt l)`$ and

```math
\left|\frac{1+s e^{i\theta}}{1+s}\right|^2
=1-\frac{2s(1-\cos\theta)}{(1+s)^2}.
```

We use the local analytic form only where the segment from $`s`$
to $`s e^{i\theta}`$ lies in its neighborhood. This covers the
entire circle for all sufficiently small $`s`$ and a fixed arc
$`|\theta|\le c_0`$ for every other $`s`$. In the latter case
$`l\ge c n`$, so any omitted portion is exponentially small by the
Gaussian and polynomial bounds, including for the adjacent coefficient
below. The same estimates apply to the constant and linear Taylor
polynomials when integrating them around the whole circle.

Write $`D=1+s\log n`$. On such a segment,
for $`j=0,1,2`$ and either leading function $`f=f_X`$,

```math
s^j |f^{(j)}(w)|\le C f(s) D^j e^{C s\log n\,|\theta|}.
```

This follows by differentiating the analytic form in the table and
using $`|w|\le s`$ and $`|w-s|\le s|\theta|`$. In the integrals the
extra exponential is absorbed into the Gaussian with a change of
constants since $`s\log n/\sqrt l=O(\log n/\sqrt n)`$. Replacing
$`F_X`$ by $`f_X`$ therefore costs $`O(f_X(s)/n)`$, also for the
adjacent coefficient below. Replacing $`f_X(w)`$ by $`f_X(s)`$ costs
$`O(f_X(s)D/\sqrt l)`$ by the first derivative bound. This proves
(1) when $`l\to\infty`$. For bounded positive $`l`$, replace just
$`g_X(w)N^{\phi_X(w)}`$ by $`g_X(0)/N`$ with relative error
$`O_l(\log n/n)`$ on the circle. Then use
$`\mathcal C_{n,l}(1)=1`$ and $`\mathcal C_{n,l}(w)=l/(m+1)`$.
At $`l=0`$ we have $`A_B=0`$ and $`A_+=2^{-R}/R`$ exactly.

The more precise estimate we need for $`l\ge R/\log^2 R`$ is

```math
\log \frac{A_X(n+2)/b_{n+2,l+1}}{A_X(n)/b_{n,l}}
=\frac{1-s}{m}\left(\frac{a}{s}+\phi_X'(s)\log N\right)+O(1/n).
\qquad (2)
```

To prove it first keep $`f_X`$ fixed. On the same circle the
difference $`\mathcal C_{n+2,l+1}-\mathcal C_{n,l}`$ inserts the factor

```math
\frac{(1+w)^2(l+1)(m+1)}{w(n+2)(n+1)}-1
=O(|\theta|+1/l)
```

in the integral. This operator kills constants. Its value on $`w`$ is

```math
\frac{l+1}{m+2}-\frac{l}{m+1}=\frac{1-s}{m}+O(m^{-2}).
```

Expand $`f_X(w)`$ at $`s`$ through the linear term. Integrating the
quadratic remainder with the extra factor costs
$`O(f_X(s)D^2/l^{3/2})`$ by the derivative bounds. Updating $`N`$
to $`N+2`$ or $`N+1`$ changes the leading function by a relative
$`O(1/n)`$ on the analytic neighborhood. Dividing by the old coefficient costs only
another $`O(D^2/l^{3/2})`$ in the relative increment, since the linear
term divided by $`f_X(s)`$ is $`O(D/l)`$ and the relative error in
(1) is $`O(D/\sqrt l)`$ here. The logarithm adds $`O(D^2/l^2)`$.
Both errors are $`o(1/n)`$ in the specified range. Finally
$`f_X'(s)/f_X(s)=a/s+\phi_X'(s)\log N+O(1)`$, proving (2).

## 4. Return to first loss

For Bajaj and for Kjos-Hanssen with the attacker starting, uniformly
throughout this interval,

```math
L_B(n)=A_B(n)(1+O(1/R)),\qquad L_+(n)=A_+(n)(1+O(1/R)).
\qquad (3)
```

Indeed, at a hit the time and, in the attacker-first case, the
number of ones are at least $`R`$. Apply the [conditional sign
lemma](TWO_CROSSOVERS.md#from-terminal-tails-to-first-hits) after
the first hit. The two terminal indicators then sum in expectation
to $`1+O(1/R)`$ uniformly over hit times. The attacker-first
assignment has weight one half in both quantities.

**Defender first under Kjos-Hanssen.** For $`l\ge R/\log^2 R`$ we
show $`L_-(n)=o(A_+(n)/n)`$. Use $`u=u(s)=R/n`$ and
$`w_u(t)=((1+u)/(1-u))^{R/2}(1-u^2)^{t/2}`$. Let $`J`$
be the number of ones at the hit, so $`T=R+2J`$. The
[gap martingale and overshoot identity](CROSSOVER_EXISTENCE.md#an-upper-bound-for-kjos-hanssen)
give a nonnegative stopped variable $`Z_J^-`$ of expectation at most
one and, for each $`j`$,

```math
\mathbb E_{K,-}[w_u(T)\mathbf 1_{\{J=j\}}]
=\mathbb E_{K,-}[Z_J^-\mathbf 1_{\{J=j\}}]\,
\frac{1}{\rho_j}\prod_{i=1}^j
\left(1-\frac{2u^2}{2+i(1-u)}\right),\qquad \rho_j\ge1.
```

Consequently $`2L_-(n)`$ is at most

```math
w_u(n)^{-1}
\max_{1\le j\le l} y(s)^{l-j}
\prod_{i=1}^j\left(1-\frac{2u^2}{2+i(1-u)}\right).
```

Here $`u\ge 2/3`$, so $`y(s)\le5/9`$ and
$`2u^2/(2+i(1-u))\ge 2.6/i`$ for $`i\ge234`$. For $`j\ge l/2`$ the
product is $`O(l^{-2.6})`$, and for smaller $`j`$ the preceding power
is exponentially small. By Stirling's bounds
$`w_u(n)^{-1}=(1+s)^n s^{-l}2^{-n}=O(\sqrt l\,b_{n,l})`$.
Equation (1) gives $`A_+\ge c b_{n,l}/n`$ since $`\beta(s)\le1`$.
Thus $`L_-/A_+=O(n l^{-2.1})=o(1/n)`$ in the stated range.

## 5. A single transition and its location

Put $`d(s)=\beta(s)-u(s)^2=s u(s)^2`$. Equations (1) and (3) give
uniformly for $`1\le l\le R/4`$

```math
\frac{L_+(n)}{L_B(n)}
=\frac{g_+(s)(1+s)^{\beta(s)}}{s g_B(s)}
\exp(-d(s)\log n)(1+o(1)).
\qquad (4)
```

When $`l=0`$, Kjos-Hanssen alone can hit. For $`1\le l < R/\log^2 R`$
the ratio in (4) tends uniformly to infinity, since $`s\log n=o(1)`$
and the prefactor grows like $`1/(8s)`$. At $`l=\lfloor R/4\rfloor`$
the ratio in (4) tends to zero, and the defender-first contribution
is negligible there.

For adjacent indices with $`R/\log^2 R\le l < \lfloor R/4\rfloor`$,
subtract (2) for the two laws and use (3) and the defender-first bound.
This yields

```math
\log\frac{L_K(n+2)/L_B(n+2)}{L_K(n)/L_B(n)}
=\frac{1-s}{m}\left(-\frac1s-d'(s)\log n\right)+O(1/n) < 0
```

for large $`R`$, since $`d'(s)=(1-s)(1-4s-s^2)/(1+s)^3\ge2/27`$ on
$`0\le s\le1/5`$. The first index of this decreasing range still
has ratio tending to infinity by (4). Hence there is exactly one
strict change of order.

Finally let $`a_R=W(\log R/8)`$. At
$`l=\lfloor R(a_R+x)/\log R\rfloor`$ for any fixed real $`x`$,
we have $`a_R\to\infty`$, $`a_R=O(\log\log R)`$ and
$`d(s)\log n=a_R+x+o(1)`$ because $`s^2\log R=o(1)`$.
The prefactor in (4) is asymptotic to $`1/(8s)`$. Using
$`a_R e^{a_R}=\log R/8`$ gives

```math
\frac{L_K(n)}{L_B(n)}\longrightarrow e^{-x}.
```

Taking $`x`$ arbitrarily close to zero on either side traps the first
crossover as claimed.
