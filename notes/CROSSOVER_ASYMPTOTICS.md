# Growth of the last crossover

Let $`C(R)`$ be the last strict change of order between the probabilities
of **ever** losing a unique lead by a specified turn. Use the [fair-start
game and definition](RADIUS_CROSSOVERS.md) with positive integer radius
$`R`$. All logarithms are natural.

**Theorem.** The [last crossover exists](CROSSOVER_EXISTENCE.md) for all $`R\ge2`$.
For large $`R`$, let $`z_R`$ be the unique solution on $`(1,\infty)`$ of

```math
z_R-\log z_R=3\log R+c_K-c_B,
\quad c_B=-E_1(1),\quad c_K=2\gamma-2\log 2-3.
```

Here $`\gamma`$ is Euler's constant and $`E_1(1)=\int_1^\infty e^{-u}\,du/u`$.
Then

```math
C(R)=R^3 z_R+O(R^2\log^2 R).
```

In particular,

```math
\frac{C(R)}{R^3}
=3\log R+\log\log R+\log 3+c_K-c_B+o(1).
```

The constant after the two logarithms is approximately −1.913867.
These are the constants in the [terminal-loss calculation](CONVERGENCE_RATES.md),
although the event here is first passage. The implicit equation estimates
the location of the crossover. Use the [finite verifier](../scripts/radius_crossovers.py)
for its exact turn. This proof does not require a conjecture about the
number of earlier changes of order. The [separate uniqueness proof](TWO_CROSSOVERS.md)
shows that for sufficiently large radii there is just one earlier change.

## 1. Size of the limiting difference

Use the [first-passage notation](FIRST_PASSAGE.md). Under optimal play
let $`S_t`$ be attack turns minus defense turns and $`T`$ the first time
$`S_t=R`$. The positive bit is assigned to a player by a single fair
draw. For either rule let $`U(n)=\Pr(T>n)`$, $`L(n)=1-U(n)`$.
Recall the corrections at a hit,

```math
D_B=\mathbb E_B a_T,\qquad
a_t=\int_0^1 v^{t-1}e^{v-1}\,dv,\qquad
D_K=\mathbb E_{K,-}\frac{2}{T-R+4}.
```

The expectation for Bajaj averages the assignments. The one for
Kjos-Hanssen conditions on the defender starting, with the factor
one half already included. We first show

```math
D_K-D_B=R^{-2}+O(R^{-3}\log R).
```

For a simple symmetric walk $`W`$ let $`\tau_a`$ be its first hit of
a positive integer $`a`$.
Stopping $`e^{\theta W_t}(\cosh\theta)^{-t}`$ gives
$`\mathbb E[(\cosh\theta)^{-\tau_a}]=e^{-a\theta}`$ for $`\theta>0`$.
On no hit by time $`n`$ the remaining expectation is at most
$`e^{a\theta}(\cosh\theta)^{-n}`$. Integrate the generating function
against $`dx/x`$ with $`x=1/\cosh\theta`$, then against
$`(-\log x)dx/x`$, to get

```math
\mathbb E[1/\tau_a]=\int_0^\infty e^{-a\theta}\tanh\theta\,d\theta
=a^{-2}+O(a^{-4}),\qquad
\mathbb E[1/\tau_a^2]=O(a^{-4}).
```

Here $`\tanh\theta=\theta+O(\theta^3)`$ and
$`\log\cosh\theta\le\theta^2/2`$.

Use the [coupling with fresh fair signs](FIRST_PASSAGE.md#compare-surviving-paths-to-a-fair-walk)
through $`N=R^4`$. With probability at least $`1-O(N^{-3})`$, the two
paths differ by at most $`b=O(\log R)`$ at every step. This construction
works for either fixed starting sign. Round $`b`$ up to an integer.
On the good event the hit time, capped at $`N`$, lies between the
similarly capped $`\tau_{R-b}`$ and $`\tau_{R+b}`$. Capping changes
inverse moments of order $`j`$ by at most $`N^{-j}`$. It follows that

```math
\mathbb E[1/T]=R^{-2}+O(R^{-3}\log R),
\qquad \mathbb E[1/T^2]=O(R^{-4}).
```

Now $`a_t=1/t+O(t^{-2})`$ by the backward recurrence. Under the
Kjos-Hanssen law, $`\Pr(T < 2R)`$ is exponentially small in $`R`$.
Indeed, the corrected walk starts at
$`\pm1`$, has increments bounded by one and stays within one of $`S_t`$.
The exponential moment bound for bounded centered increments and a union
bound over $`t\le2R`$ give $`2R\exp(-(R-2)^2/(4R))`$ for $`R>2`$.
On $`T\ge2R`$, the difference between $`2/(T-R+4)`$ and $`2/T`$ is
$`O(R/T^2)`$. This proves the stated difference of corrections.

## 2. One more simple-walk identity

Take $`n\equiv R\pmod 2`$, $`n\ge 2R`$. Use $`p_r(d)=\Pr(W_r=d)`$,
$`P=p_{n+(n\bmod 2)}(0)`$ and the [finite-time decomposition](LAST_CROSSOVER.md#a-finite-time-identity)
with $`d=R-S_t`$. Define

```math
h_r(d)=\frac{d}{r}p_r(d),\qquad
H_t=\mathbf{1}_{\{T>t\}}h_{n-t}(R-S_t),\quad 0\le t < n.
```

Here $`h_r(0)=0`$. Continue drawing turns after the first hit so that
the unconditional expectations below are defined. Only $`H_t`$ is
set to zero on a hit and thereafter. In the decomposition the drift is
$`G=\sum_{t=1}^{n-1}\mathbb E[H_t c_t]`$, where
$`c_t=\mathbb E_t[b_{t+1} X_{t+1}]`$, $`X_t=S_t-S_{t-1}`$ and
$`b_t=S_t-M_t`$ is the correction from the corresponding martingale.
We will show, uniformly in the radius,

```math
G=h_n(R)\sum_{t=1}^{n-1}\mathbb E c_t+
O\!\left(\frac{\log^2 n}{n^{3/2}}\right).
```

The key identity, valid for $`r\ge2`$, $`d\ge1`$, $`x=\pm1`$, is

```math
h_{r-1}(d-x)=h_r(d)+x j_r(d),\qquad
j_r(d)=\frac{d^2-r}{r(r-1)}p_r(d).
```

It follows from the adjacent binomial coefficients. A hit at the next
step gives zero on the left, as required for the stopped process.
Uniformly in $`d\ge0`$ we have $`h_r(d)=O(1/r)`$ and
$`j_r(d)=O(r^{-3/2})`$. For the latter, the binomial bound
$`p_r(d)\le C r^{-1/2} e^{-c d^2/r}`$ follows by multiplying the ratios
$`(r-i)/(r+i+2)\le\exp(-2(i+1)/(r+1))`$ from the center.

Write $`\mu_t=\mathbb E_t X_{t+1}`$ and $`e_t=c_t-\lambda/t`$,
where $`\lambda=1`$ for Bajaj and $`\lambda=2`$ for Kjos-Hanssen.
For the unconditional root mean square norm,

```math
\|\mu_t\|_2=O(1/t),\qquad \|e_t\|_2=O(t^{-3/2}).
```

For Bajaj these follow from $`\mu_t=-X_t/t`$ and
$`c_t=a_{t+1}`$. For Kjos-Hanssen, $`|\mu_t|=1/(K_t+1)`$ and
$`c_t=1/(K_t+1)+O((K_t+1)^{-2})`$, where $`K_t`$ counts ones.
The [bounded-increment calculation](LAST_CROSSOVER.md#upper-bound-for-kjos-hanssen)
gives $`\Pr(K_t < t/4)\le e^{-t/8}`$ and
$`\mathbb E(2K_t-t)^2=O(t)`$. On the complementary event
$`|c_t-2/t|\le C(1+|2K_t-t|)/t^2`$, proving the estimates.

The initial sign is fair. Thus $`\mathbb E H_1=H_0=h_n(R)`$.
At subsequent steps the conditional mean increment of $`H_t`$ is
$`\mathbf{1}_{\{T>t\}}\mu_t j_{n-t}(R-S_t)`$. Consequently

```math
\sum_{t=1}^{n-1}\frac{|\mathbb E H_t-H_0|}{t}
\le C\sum_{i=1}^{n-2}
\frac{\sum_{i < t < n}1/t}{i(n-i)^{3/2}}
=O(n^{-3/2}\log^2 n).
```

Split at $`i=n/2`$. In the second half use
$`\sum_{i < t < n}1/t\le 2(n-i)/n`$.

For $`t\le n/2`$ subtract conditional means from the increments.
The centered differences are orthogonal and each has norm
$`O(n^{-3/2})`$. The norms of the conditional means sum to
$`O(n^{-3/2}\log(1+t))`$. Thus
$`\|H_t-H_0\|_2=O(\sqrt t/n^{3/2})`$. Later use
$`\|H_t-H_0\|_2=O(1/(n-t))`$. Cauchy-Schwarz now gives

```math
\sum_{t=1}^{n-1}|\mathbb E[(H_t-H_0)e_t]|
=O(n^{-3/2}\log n).
```

Adding the last two estimates proves the claimed formula for $`G`$.

## 3. Evaluate the sum and control the hits

For Bajaj the initial term in the survival identity contributes
$`a_1h_n(R)`$ above the common simple-walk survival. Adding this to the
drift includes the missing first term,

```math
a_1+\sum_{t=1}^{n-1}\mathbb E_B c_t
=\sum_{i=1}^n a_i=\log n+c_B+O(1/n).
```

Sum the defining integrals. Subtracting the harmonic number leaves
$`\int_0^1(e^{-u}-1)(1-(1-u)^n)\,du/u`$. The error on replacing
$`(1-u)^n`$ by zero is at most $`1/(n+1)`$. This gives
$`c_B=\gamma+\int_0^1(e^{-u}-1)\,du/u=-E_1(1)`$.

For Kjos-Hanssen the initial correction is zero. Each observed zero
after the $`j`$-th one contributes $`2/(j+2)`$ in expectation to the
sum, by the tower property. Complete the last gap of zeros. The event
that the $`j`$-th one has arrived by $`n`$ depends only on earlier gaps.
Each [gap](ADVERSARIAL_BALLOTS.md#long-games) has mean one. The expected
sum with the gap completed is therefore
$`2\mathbb E[\mathcal H_{K_n+2}-\mathcal H_2]`$, where
$`\mathcal H_j`$ denotes a harmonic number. Conditional on the history,
the expected number of unobserved zeros in that last gap is one if
the current bit is one, and $`K_n/(K_n+2)`$ otherwise. The extra cost
is $`O(1/n)`$. The same concentration and second-moment bounds as before
give $`\mathbb E\mathcal H_{K_n+2}=\mathcal H_{\lfloor n/2\rfloor+2}+O(n^{-1/2})`$. Hence

```math
\sum_{t=1}^{n-1}\mathbb E_K c_t=2\log n+c_K+O(n^{-1/2}).
```

For the boundary term in the survival identity, uniformly for $`n\ge4R`$,

```math
P^{-1}\mathbb E[b_T p_{n-T}(0)\mathbf{1}_{\{T\le n\}}]=D+O(1/n).
```

To see this, the omitted tail costs $`O(1/n)`$. For $`T\le n/2`$ the
central mass ratio differs from one by $`O((T+1)/n)`$. We have
$`\mathbb E[(T+1)b_T]=O(1)`$ by the hit formulas and the exponential
bound on $`T < 2R`$ above. For later hits use
$`\Pr(T=t)=O(1/t)`$ with a constant independent of $`R`$. Indeed,
split histories at $`m=\lfloor t/2\rfloor`$. For Kjos-Hanssen, histories
with $`K_m < m/4`$ have exponentially small total probability. From each
remaining surviving history, every continuation has probability at most
$`(1+4/m)^{t-m}`$ times its simple-walk probability. For Bajaj there
is no exceptional event. From distance $`d`$ the simple walk first
hits in exactly $`t-m`$ steps with probability $`h_{t-m}(d)`$, by
reflection or the recursion for $`h`$ with its one-step base case.
This is uniformly $`O(1/t)`$. Now sum
$`O(n^{-2})\sqrt{(n+1)/(n-t+1)}`$ over the late hit times to obtain
$`O(1/n)`$.

## 4. Locate the final reversal

Combine the drift and boundary estimates. For $`n\ge\max(R^2,4R)`$ of hit parity,
binomial ratios give $`p_n(R)/P=1+O(R^2/n)`$. Thus, writing
$`\Delta=D_K-D_B`$ and $`c=c_K-c_B`$, we have

```math
\frac{L_K(n)-L_B(n)}P=
\Delta-\frac Rn(\log n+c)
+O\!\left(\frac{\log^2 n}{n}+\frac{R^3\log n}{n^2}\right).
```

The expansion is uniform. In particular, for $`z=n/R^3\ge\log R`$,
multiplication by $`n/R`$ gives

```math
\frac{n(L_K(n)-L_B(n))}{R P}
=z-\log z-3\log R-c
+O\!\left(\frac{z\log R}{R}
+\frac{\log^2 n}{R}+\frac{R^2\log n}{n}\right).
```

The error is $`O(z\log R/R)`$ throughout this range. For example,
$`(\log(R^3z))^2/z`$ is decreasing there for large $`R`$. The main
term has derivative $`1-1/z`$, bounded below by one half for large
$`R`$. Its root $`z_R`$ lies between $`2\log R`$ and $`4\log R`$.

Subtracting a sufficiently large multiple of $`z\log R/R`$ still
leaves an increasing function. Thus for a fixed large enough $`C`$,
all hit-parity turns with $`z\ge z_R+C\log^2 R/R`$ have positive
difference. At the hit-parity turn immediately below
$`R^3(z_R-C\log^2 R/R)`$ the difference is negative. The remaining
turns inherit the preceding sign. This both proves existence and
traps the last crossover to within $`O(R^2\log^2 R)`$ turns of
$`R^3z_R`$. Substitution in the defining equation for $`z_R`$ gives
the displayed expansion.

The first possible hit favors Kjos-Hanssen, so this argument also
gives two changes for sufficiently large $`R`$. The [weighted
comparison](CROSSOVER_EXISTENCE.md) locates a turn favoring Bajaj
much earlier, by $`3R`$ for every $`R\ge5`$.
