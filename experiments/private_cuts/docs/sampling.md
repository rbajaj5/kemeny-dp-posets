# Recovery under repeated i.i.d. sampling

The target here is the underlying ballot distribution, even when the best
cut of a particular sample differs from the population optimum. This
distinction matters most at large privacy budgets.

## Design and target

Let $p$ be a distribution on $d$ public vertices with a fixed graph and
a fixed family of distinct cut masks. Draw $n$ i.i.d. ballots to get
$H\sim\mathrm{Multinomial}(n,p)$. The two targets are

- the exact family of connected components of the induced graph on
  $\{v:p_v\ge\tau\}$, retaining all vertices of every component, including
  singletons,
- any mask attaining the smallest $|2p(I)-1|$ in the family.

For the first output, add independent $\mathrm{Lap}(1/\epsilon_h)$ noise
to every count and threshold at $n\tau$. For the second, sample a mask
with weights $w_I=\exp(-\epsilon_c L_I/2)$, where
$L_I=|2H(I)-\sum_v H_v|$. The two randomizations are independent
conditional on the same ballots. They are generally dependent after
averaging over the sample.

One record contributes to exactly one cell. Under add/remove adjacency
the histogram has sensitivity one in $\ell_1$, and each $L_I$ has
sensitivity at most one since its signed sum changes by one.
Laplace noise and the exponential mechanism therefore give joint pure
$(\epsilon_h+\epsilon_c)$-DP by composition. Here $n$ is the fixed
public design number for the histogram threshold, even on neighboring
inputs of a different size. The cut loss uses the actual total internally.
The analysis conditions on files of size $n$ without revealing their size
as an additional data-dependent output.

The formulas evaluate performance under a specified model. Computing or
publishing model weights, true winners or diagnostic probabilities from
confidential data is outside this guarantee.

## Exact probability of cluster recovery

Exact component recovery is equivalent to correct classification of
every vertex, since the union of the components recovers the active set.
Set $b_v=1$ for $p_v\ge\tau$ and $-1$ otherwise. Write $F$ for the CDF of
a standard unit-scale Laplace variable. Given counts $k_v$, the
conditional cluster success probability is
$G(k)=\prod_v g_v(k_v)$, where
$g_v(k)=F(\epsilon_h b_v(k-n\tau))$.

Define
$$
 B_v(z)=\sum_{k=0}^n
  \Pr\{\mathrm{Pois}(np_v)=k\}\, g_v(k) z^k,\qquad
 D_n=\Pr\{\mathrm{Pois}(n)=n\}.
$$

Then the exact finite-sample probability is

$$
 P_h=\frac{[z^n]\prod_v B_v(z)}{D_n}.
$$

Indeed, independent Poisson counts conditioned on their total being
$n$ have the multinomial law, by direct cancellation of the factorials.
Terms beyond degree $n$ cannot contribute. This calculation retains
dependence between the counts. Multiplying unconditional per-cell
success probabilities would lose it. Using $g_v=1$ everywhere gives
the unweighted mass $1$.

## Exact pairwise law with the same ballots

Use either weighting above and write $T=E[G]$ for its mass.
For a population optimum $I$ and an outside challenger $J$, let
$S_I=2H(I)-n$ and similarly for $J$. Split cells into the four blocks
$++$, $--$, $-+$ and $+-$ by membership in $I,J$, with $+$ meaning
included. Let $R_{\sigma}$ be the product of $B_v$ in block $\sigma$,
equal to $1$ for an empty block. Denote its degree-$u$ coefficient by
$R_\sigma[u]$.

Put $X=(S_I+S_J)/2$ and $Y=(S_J-S_I)/2$. For each total $k$ on
the agreement blocks, take the two arrays

$$
 a_k(2u-k)=R_{++}[u]R_{--}[k-u],\qquad
 b_{n-k}(2v-(n-k))=R_{-+}[v]R_{+-}[n-k-v].
$$

Here $0\le u\le k$ and $0\le v\le n-k$. Their outer product divided by
$D_n$ gives the weighted joint masses of $(X,Y)$ at this $k$.
The half-gap simplifies to

$$
 s=\frac{L_J-L_I}{2}
  =\frac{|X+Y|-|X-Y|}{2}
  =\operatorname{sign}(XY)\min(|X|,|Y|).
$$

For each sign pair, mass at radius $r$ is the sum of the disjoint cases
$|X|=r\le |Y|$ and $|Y|=r<|X|$. Suffix sums on each sign array compute
all radii in linear time per $k$. Assign zero to the positive sign
when indexing and pool all radius-zero mass. Summing over $k$ yields
the complete law
$\mu_{IJ}(s)=E[G\,\mathbf{1}_{(L_J-L_I)/2=s}]$.

For just two choices with a unique population winner this yields the
**exact** probability
$$
 \sum_s \frac{\mu_{IJ}(s)}{1+\exp(-\epsilon_c s)}.
$$
With histogram weights this is joint success. With unit weights this is
cut success alone. A population tie between both choices makes the cut
event certain, including when empirical scores differ.

## Brackets for larger families

Let $A$ be the $m$ population-optimal masks and $B$ the $q$ others.
For $q=0$ the probability is $T$. Otherwise, for each $I\in A$ define
$r_J=w_J/w_I=\exp(-\epsilon_c s_{IJ})$ for $J\in B$ and
$Q_I=(1+\sum_{J\in B}r_J)^{-1}$. If $Q$ is the conditional probability
of any correct cut, then

$$
 \max_{I\in A}Q_I\le Q\le \sum_{I\in A}Q_I.
$$

The left inequality adds winning choices, and the right bounds each
winner's probability by discarding other winners from its denominator.
For each $I$, the elementary bounds are

$$
 1-\sum_J\frac{r_J}{1+r_J}\le Q_I\le
 \min_J\frac{1}{1+r_J}.
$$

For a sharper bracket near $\epsilon_c=0$, take any fixed nonnegative
anchors $a_J$ and write $b=1+\sum_J a_J$, $u_J=(r_J-a_J)_+$,
$v_J=(a_J-r_J)_+$. Then

$$
 \frac{1}{b}\left(1-\sum_J\frac{u_J}{b+u_J}\right)
 \le Q_I\le
 \frac{1}{b}\left(1+\sum_J\frac{v_J}{1+r_J}\right).
$$

For the lower bound, $Q_I\ge 1/(b+\sum_J u_J)$ and
$\sum_J u_J/(b+\sum_J u_J)\le\sum_J u_J/(b+u_J)$.
For the upper bound, $bQ_I-1=Q_I\sum_J(a_J-r_J)$ and
$Q_I\le 1/(1+r_J)$. The implementation sets
$a_J=\exp[-n\epsilon_c (|2p(J)-1|-|2p(I)-1|)/2]$.

Multiply each inequality by $G$ and average. Each separate function of
$r_J$ integrates exactly against $\mu_{IJ}$, and constants pick up a
factor $T$. For a minimum of upper bounds use the minimum of their
expectations. Combine lower bounds by maximum and upper bounds by
minimum for each $I$, then take the maximum lower bound and the sum of
upper bounds over $I$. Also use
$Tm/(m+q\exp(\epsilon_c n/2))\le E[GQ]\le T$ from $0\le L_I\le n$.
Intersect joint bounds with the elementary Fréchet event bounds.
The resulting intervals need not be sharp with many competitors.

Direct convolution costs $O(dn^2)$ per pair, followed by $O(n^2)$
signed sums. Coefficient arrays need $O(dn)$ working memory apart from
the candidate masks. These identities are exact in real arithmetic.
The implementation uses double precision, not certified interval
arithmetic. Tiny masses can underflow and the implementation clips
probabilities at numerical boundaries. Positive total integer weights
specify $p$ up to normalization. Population optima are identified using
integer arithmetic. The threshold is interpreted as a decimal or
rational string for target comparisons.

## Reproducible benchmark

Run **python sample_demo.py** from the experiment root. The output in
[results/sampling.csv](../results/sampling.csv) uses weights
$(100,80,300,120,280,120)$ on $(ABC,BAC,BCA,CBA,CAB,ACB)$, all nine
nonempty proper ideals of the weak order relative to $ABC$, and
$\tau=0.2$. The targets are the singleton components $BCA$ and $CAB$
and the sole balanced ideal $\{ABC,ACB,CAB\}$. Both mechanisms use
half the total budget. Each row simulates 50,000 independent draws
of the ballots **and** the two randomizations with its recorded seed.

| n | Total ε | Exact cluster success | Joint lower | Joint MC | Joint upper |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.10 | 0.09941 | 0.01930 | 0.01952 | 0.02470 |
| 400 | 0.10 | 0.58147 | 0.21568 | 0.23114 | 0.29794 |
| 1,000 | 0.10 | 0.95850 | 0.52233 | 0.55072 | 0.57292 |
| 1,000 | 1.00 | 0.99999999 | 0.70734 | 0.70970 | 0.71174 |

Even when histogram errors nearly disappear at $n=1000$, the runner-up
population cut has only a 40-ballot expected imbalance gap. Resampling
can still change the best cut. A fixed-histogram recovery probability is
therefore a different quantity.

Monte Carlo estimates are noisy and may land outside a probability
bracket. A simultaneous 95% Hoeffding tolerance for the 54 reported
estimates is $\sqrt{\log(2\cdot54/0.05)/(2\cdot50000)}<0.00877$.
For deterministic checks, the sampling tests compare the coefficients
and bounds with exhaustive enumeration of small ordered ballot samples.
