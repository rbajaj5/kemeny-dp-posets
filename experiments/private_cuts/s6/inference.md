# Inference over all ideals of the six-candidate weak order

The histogram, order, level and equal privacy split are fixed throughout. The random samples in this file are a numerical integration method. They do not represent repeated draws of the ballots. The confidence levels refer to computational uncertainty for this one synthetic profile. The DP mechanism is the one in [the original proof](../docs/recovery.md).

## Target and cancellation

Let $T$ be the number of ideals including both endpoints. There are $T-2$ eligible cuts. With $N=2m+1$ ballots define $p_j$ for $0\le j<m$ as the number of ideals of volume $m-j$ or $m+1+j$ divided by $T$. Set the endpoint class $p_m=0$. All vertex weights in the fixture are positive. The minimum possible imbalance is 1 by parity, and the projected family already attains it. At total privacy budget $\epsilon$, write $q=\exp(-\epsilon/2)$ and

$$
H=\prod_v(1-q^{|h_v-t|}/2).
$$

Dividing the exponential weights by the maximum gives joint success

$$
P(\epsilon)=H\frac{p_0}{p_0+\sum_{j=1}^{m-1}p_j q^j}.
$$

Thus the unknown $T$ cancels. All margins are strict. This expression increases continuously from below 0.95 to 1, so the root $\epsilon_*$ exists and is unique. For the projected family the first two multiplicities are both 1, then the next loss is 51. This puts the root close to $2\log 19$. A spectrum with near-constant multiplicity for small $j$ gives approximately $1-q$ near the root and hence $2\log 20$. This heuristic is for interpretation only.

## Exact sampling law

[Propp and Wilson's coupling from the past](https://www.math.cmu.edu/~af1p/Teaching/MCC17/Papers/propp_wilson.pdf) gives a way to sample uniformly over all $T$ ideals. An upper neighbor in the ideal forces a vertex in. A lower neighbor out forces it out. Otherwise use a fair bit. These updates preserve the uniform measure by conditional sampling. For a given bit, the new value is the OR of upper neighbors if the bit is zero and the AND of lower neighbors if it is one, on feasible inputs. This is monotone.

Sweep all even sites, then all odd sites. Start the empty and full states at time $-b$ with $b=1$, and give them the same updates through time zero. If they disagree at zero, double $b$ and prepend fresh maps, retaining all previously used maps. Once the states agree, any earlier start gives the same answer by monotonicity. A sufficiently long run of all-zero sweeps clears a maximal layer each sweep and has positive probability, giving almost sure coalescence. At each deterministic horizon an independent uniform initial ideal would end uniform. Its result can differ from the coupled output only when coalescence has yet to occur. Letting the horizon grow proves uniformity.

Each batch computes 64 lanes in parallel. With independent bits, the answers are independent functions of their own bit streams. Waiting for the slowest lane cannot change any coalesced answer. Fresh blocks use new independent bits in the mathematical model. The implementation uses reproducible `std::mt19937_64` pseudorandom words. The confidence claims assume the ideal independent-bit model. A safety guard aborts the entire run on a failure to couple by 65,536 sweeps. There is no rejection or replacement of slow batches. All recorded batches finished.

## Integrating the odd ranks

Given the even sites, every free odd site is a conditionally independent fair choice because no cover joins two odd sites. For fixed volume $v$ and free set $F$, the conditional polynomial is

$$
2^{-|F|} z^v \prod_{u\in F}(1+z^{h_u}).
$$

Let $C_j$ be its pair of coefficients summed as in $p_j$. Then $E C_j=p_j$. The free set is an antichain since every assignment of the free sites is feasible. A matching between two copies of the vertices along directed covers partitions the poset into chains. [The checker](compare.py) verifies 101 chains for $S_6$ and 22 for $S_5$, bounding the number of free sites. Each pair of integer coefficients fits within 128 bits. The subset-sum update goes downward in volume and discards only degrees above the largest query. A zero is used if the requested range is outside the support.

The reported point estimates insert sample means into the target formula using $j=0,\ldots,8$. They are estimates of a ratio and its root. The confidence calculation below accounts for the discarded tail and rounding.

## Confidence interval for the 95% budget

The argument uses nonnegative products of mean-one factors, related to [betting intervals for bounded means](https://arxiv.org/abs/2010.09686). Define

$$
X=(20H-19)C_0-19\sum_{j=1}^{m-1}q^j C_j,\qquad
Z=-X,\qquad Y=X/(19q).
$$

At the deterministic true root, $E X=0$ and $H\ge0.95$. On the domain $H\ge0.95$, $Z\ge-1$ and decreases weakly with $\epsilon$, while $Y\ge-1$ and increases weakly. For the latter, expand $Y=(20H-19)C_0/(19q)-\sum_{j\ge1}q^{j-1}C_j$. The lower bounds follow from $\sum_j C_j\le1$.

For $\lambda=0.99$ and independent samples indexed by $i$, each of the products

$$
\prod_i (1+\lambda Z_i(\epsilon_*)),\qquad
\prod_i (1+\lambda Y_i(\epsilon_*))
$$

has mean one. By Markov's inequality and a union bound, the probability that either reaches 400 at the root is at most $2/400=0.005$. If the first product at a proposed lower endpoint exceeds 400 and the second at a proposed upper endpoint exceeds 400, monotonicity excludes roots outside the interval except on that event. Both candidate endpoints have $H\ge0.95$, by $H\ge1-dq^{25}/2$ with $d$ cells. This proof tests only the single true root and permits searching over endpoints. It assumes fixed sample counts and a fixed betting fraction.

For $S_6$, [the moments](moments6.txt) give lower bounds **7.06278** and **7.47267** on the log products at $q=0.05004$ and $0.04996$. Each exceeds 6, and $e^6>400$. The exact interval endpoints in increasing order are $-2\log(0.05004)$ and $-2\log(0.04996)$. For the separate [five-candidate control](moments5.txt) the two $q$ values are 0.051 and 0.049.

### Rational arithmetic for the sign checks

The program records $u_j=\lfloor S C_j\rfloor$ for $S=2^{43}$ and $0\le j\le8$. Each run has at most $2^{20}$ samples. The sums of $u_j$ and of $u_i u_j$ therefore fit in unsigned 64 and 128 bits respectively. Each `row j` stores the sum followed by the cross-products from column $j$ through 8. The active constraints are recomputed on the graph supplied by [graph.py](graph.py).

For $a=-\lambda$ or $a=\lambda/(19q)$ let $\beta=(a,-19aq,\ldots,-19aq^8)$ and $x=\beta^\top u/S$. The exact wager increment is $y=aX$. By the margin bound, the omitted tail and the downward rounding,

$$
|x-y|\le\delta=\|\beta\|_1/S+|a|(10d q^{25}+19q^9).
$$

For $y\ge-0.99$, $\log(1+y)\ge y-4y^2$. Differentiate the difference to see its minimum occurs at zero or the left endpoint, where the difference is positive. Since $|x|\le\|\beta\|_\infty$,

$$
\sum_i \log(1+y_i)\ge
\sum_i x_i-4\sum_i x_i^2-n\delta(1+8\|\beta\|_\infty+4\delta).
$$

All terms on the right are computed from the saved integer statistics using rational arithmetic. The comparison with 6 is exact. Decimal endpoints use floating-point logarithms.

## A separate estimate of the total count

Start at the exact 202-site middle window and introduce 518 vertices in outward order, processing each successive pair of outer ranks in lexicographic order. Each added vertex is minimal or maximal relative to the current order, and the growing sets are order-convex. Every existing ideal has one extension, and sometimes two. A new minimum allows both choices if all its upper neighbors are absent. A new maximum allows both if all lower neighbors are present.

At step $i$, let $r_i$ be the probability of two extensions for a uniform ideal before the addition. The next count equals the current count times $1+r_i$. Use $b=32768$ fresh coupled samples at every step for an empirical frequency $\widehat r_i$. The product of the 518 estimated ratios times the known window count $T_0$ is unbiased by independence. See [growth.csv](growth.csv).

Write $A=\sum_i\log(1+\widehat r_i)$ and $s=518/b$. Changing any one Bernoulli outcome changes $A$ by at most $1/b$. The bounded differences inequality gives $|A-EA|\le\sqrt{3s}$ except with probability at most $2e^{-6}<0.005$. By concavity, second derivative magnitude at most one and variance at most $1/(4b)$,

$$
0\le\log(T/T_0)-EA\le s/8.
$$

Consequently a 99.5% interval for $T$ is $T_0$ times the exponential of $[A-\sqrt{3s}, A+\sqrt{3s}+s/8]$. This interval and the $S_6$ recovery interval have simultaneous coverage at least 99% by a union bound in the independent-bit model. The five-candidate check is separate. No normalization estimate is fed into the recovery calculation.
