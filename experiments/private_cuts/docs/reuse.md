# Reusing a single noisy histogram for balanced cuts

Let $h\in\mathbb N^d$ count one bin per person on a fixed public domain.
For a public family of nonempty proper cuts, write $s_A=2\mathbf 1_A-\mathbf 1$.
Score cut $A$ by its absolute imbalance $|s_A^\top h|$ and minimize this score.
Identify complementary and duplicate masks before scoring, since they always tie.

Under add/remove adjacency the histogram has $\ell_1$ sensitivity one. Release
$Y=h+Z$ once with independent $Z_i\sim\mathrm{Laplace}(0,1/\varepsilon)$,
where the second parameter is scale. The joint density ratio at any output
is at most $\exp(\varepsilon\|h-h'\|_1)\le e^\varepsilon$. All cut searches
using only this release and public information are postprocessing. Replacement
adjacency requires scale $2/\varepsilon$ here, so pass half the privacy budget
as the numerical argument `eps` in that setting.

The following accuracy statements assume **one shared noise vector** and
the raw scores $|s_A^\top Y|$. Both sides of a cut use the noisy counts.
Clipping, rounding, fixing the total, or sampling fresh noise separately for
each cut changes the calculation. The accuracy routines take the true histogram
and are for analysis on known or synthetic inputs. Their outputs themselves
would need privacy protection if computed on sensitive data.

## Exact pairwise probability

Compare a fixed reference $A$ and challenger $B$. Set $a=s_A^\top h$,
$b=s_B^\top h$, $k=|A\triangle B|$. Then $0<k<d$. Define

$$
U=\tfrac12(s_B-s_A)^\top Y,\qquad V=\tfrac12(s_B+s_A)^\top Y.
$$

The key is disjoint support. $U$ uses the $k$ bins on which the cuts disagree,
and $V$ the remaining $d-k$. They are independent even though the two noisy
cut scores generally share noise. Factor the difference of squares to obtain

$$
|s_B^\top Y|^2-|s_A^\top Y|^2=4UV.
$$

The challenger wins exactly when $U,V$ have opposite signs. The noise is
continuous, so a noisy tie has probability zero. Their respective means are
$(b-a)/2$ and $(b+a)/2$. By symmetry, each centered factor has the law of
a sum of independent Laplace variables, regardless of the signs of the bins.

Let $T_k(x)$ denote the upper tail of a sum of $k$ independent unit-scale
Laplace variables at $x\ge0$. Put

$$
u=T_k(\varepsilon |b-a|/2),\qquad
v=T_{d-k}(\varepsilon |b+a|/2).
$$

If $|a|<|b|$, the two means have the same sign and exactly one must flip.
Therefore

$$
p_{BA}=\Pr(|s_B^\top Y|<|s_A^\top Y|)=u(1-v)+v(1-u).
$$

For $|a|>|b|$ take the complement. For $|a|=|b|$ at least one factor
is centered and symmetric, so $p_{BA}=1/2$. This shows why two challengers
with the same raw imbalance may present different risks. Their numbers of
disagreeing bins can differ.

## Finite tail evaluation

A standard Laplace random variable has the law of a difference of two
independent unit exponentials. Thus $T_k(x)=\Pr(G-H>x)$ for independent
unit-rate $\mathrm{Gamma}(k,1)$ variables. Condition on $H=y$ and expand the
integer-shape survival function of $G$ to obtain

$$
T_k(x)=\int_0^\infty
\frac{y^{k-1}e^{-y}}{(k-1)!}\ e^{-(x+y)}
\sum_{m=0}^{k-1}\frac{(x+y)^m}{m!}\,dy
=\sum_{i=0}^{k-1}\binom{k+i-1}{i}2^{-k-i}Q(k-i,x),
$$

where $Q(n,x)=e^{-x}\sum_{j=0}^{n-1}x^j/j!$ is the regularized upper
incomplete gamma function. The second equality collects powers $y^i$ and
uses $\int_0^\infty y^{k+i-1}e^{-2y}\,dy=(k+i-1)!/2^{k+i}$.

All terms are nonnegative. At $x=0$ the weights sum to $1/2$ by symmetry.
`reuse.py` computes the weights backwards with
$w_{i-1}/w_i=2i/(k+i-1)$, normalizes them to $1/2$, and evaluates
`scipy.special.gammaincc` directly. This avoids large factorials and
subtracting a nearly unit CDF from one. Floating-point values can still round
to 0 or 1 in extreme tails. The implementation does not use directed rounding.

## From pairwise risk to bounds

If $A$ is the unique true optimum, failure is the union of the events that
a challenger beats $A$. Consequently `bounds(hist, masks, eps)` returns

$$
\max\left(0,1-\sum_{B\ne A}p_{BA}\right)
\le \Pr(\widehat A=A)
\le 1-\max_{B\ne A}p_{BA}.
$$

For a singleton family success is one. For two cuts both bounds are exact.
For larger families the pairwise events can be dependent. In particular,
multiplying pairwise success probabilities has no general justification.
For $m$ candidate masks the computation takes $O(md)$ work for a unique optimum.

If $W$ is the full set of true minimizers, selecting a particular $B\notin W$
requires beating **every** member of $W$. A union bound gives

$$
\Pr(\widehat A\in W)\ge
\max\left(0,1-\sum_{B\notin W}\min_{A\in W}p_{BA}\right).
$$

`optimal_set_bounds` uses this lower bound and the trivial upper bound one
for $|W|>1$. Success here means selecting any minimizer. A designated
tie-broken winner is a different target. Both routines require a family
fixed independently of the shared noise for these probability guarantees.

## Example

Take $h=(4,3,2)$, $A=\{1\}$ and $B=\{1,2\}$ with $\varepsilon=1$.
The signed margins are $-1$ and $5$, with one disagreement.
Here $u=e^{-3}/2$ and $v=e^{-2}$, so the exact success probability is
$1-u-v+2uv\approx 0.846509$. The tests include the analytic two-cut example,
direct gamma integration up to 720 bins, and a seeded shared-noise simulation.
