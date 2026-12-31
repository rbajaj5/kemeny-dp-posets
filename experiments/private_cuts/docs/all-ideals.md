# Counting all weak-order ideals by volume

An ideal is a subset of permutations closed under swapping any descending adjacent pair into ascending order. Each permutation $p$ has rank $r(p)$ equal to its inversion count. Write $D=\binom n2$. The **volume** of an ideal $I$ is the sum of its node weights. Two public weight schedules are implemented.

* `uniform` gives every permutation weight 1.
* `weighted` gives weight 6 when $\min(r,D-r)\le \lfloor D/4\rfloor$ and weight 1 elsewhere. On $S_5$, the heavy ranks are 0–2 and 8–10.

The program computes every coefficient of $P(z)=\sum_I z^{\mathrm{vol}(I)}$, including the empty and full ideals. The full set has volume $W$.

| Order | Weights | $W$ | All ideals | Ideals of volume $W/2$ |
|---|---|---:|---:|---:|
| $S_4$ | Uniform | 24 | 856 | 84 |
| $S_4$ | Weighted | 64 | 856 | 84 |
| $S_5$ | Uniform | 120 | 29,126,211,377 | 1,120,394,945 |
| $S_5$ | Weighted | 260 | 29,126,211,377 | 1,110,065,543 |

For a cut with two nonempty sides, remove the single ideal at each endpoint. This leaves **29,126,211,375** candidates on $S_5$. Every nonempty ideal contains the identity, so each unordered cut has a unique ideal side. Complementary *volumes* generally have different contributing cuts. To count cuts of absolute imbalance $d$, sum coefficients over all distinct $v$ with $0<v<W$ and $|2v-W|=d$. Count the midpoint just once.

## Recurrence and proof

For $n=4,5$, $D=2m$ is even. Write $R_r$ for rank $r$ and $w_r$ for the common weight in that rank. For $A\subseteq R_r$, let $\partial A$ denote the set of immediate predecessors in $R_{r-1}$. At $r=0$ this set is empty.

In the poset restricted to ranks $0,\ldots,r$, let $F_r(S;x)$ count ideals containing $S\subseteq R_r$ by the volume **omitted**. Start with $F_{-1}(\varnothing;x)=1$. Then

$$
F_r(S;x)=\sum_{A\supseteq S}
x^{w_r(|R_r|-|A|)} F_{r-1}(\partial A;x).
$$

Indeed, the intersection with rank $r$ is some unique $A\supseteq S$. Exactly its shadow must be required in the previous rank. Once these requirements hold, any lower ideal extends by $A$. The exponent accounts for the omitted elements at rank $r$. The code initializes one polynomial per exact $A$ and applies a superset zeta transform, adding the row with a bit set to the row with it clear for each bit in turn. A row for $S$ need only reach the weight outside its downward closure, attained by the closure itself.

To combine the halves, let $c$ complement every symbol, sending $a$ to $n-1-a$ on zero-based symbols. This reverses every cover, sends rank $r$ to $D-r$, and preserves these weights. Let $L$ be the full volume below rank $m$ and $F=F_{m-1}$. Fix the chosen middle subset $M\subseteq R_m$. The lower ideal must contain $\partial M$. The excluded upper elements, after applying $c$, form a second lower ideal which must contain $\partial c(R_m\setminus M)$. These conditions suffice because every cover crossing between the halves touches rank $m$. The two choices are therefore independent given $M$.

If the two rows omit volumes $i$ and $j$, the true lower volume is $L-i$ and the included upper volume is $j$. In particular the upper contribution uses the **complement** of $M$ before applying the order reversal. Both schedules give $w_m=1$. Hence

$$
P(z)=\sum_{M\subseteq R_m} z^{L+|M|}
F(\partial M;z^{-1}) F(\partial c(R_m\setminus M);z).
$$

Applying $c$ to the complement of a full ideal yields an ideal of complementary volume. This proves coefficient symmetry.

## Computational checks

The rank sizes for $S_5$ are $1,4,9,15,20,22,20,15,9,4,1$. The largest lower table has $2^{20}$ rows. Combining the halves visits $2^{22}$ middle subsets. All lower rows count subsets of at most 49 nodes, fitting 64-bit unsigned integers even during the transform. Each product is widened before multiplication. All accumulated coefficients are bounded by $2^{120}$, fitting unsigned 128-bit integers. This implementation is restricted to $S_4$ and $S_5$.

From the experiment directory, with GCC or another compiler supporting unsigned 128-bit integers, run

```sh
g++ -std=c++17 -O3 all_ideals.cpp -o /tmp/all_ideals
/tmp/all_ideals 5 uniform > results/all_ideals_s5_uniform.csv
/tmp/all_ideals 5 weighted > results/all_ideals_s5_weighted.csv
python -m unittest discover -s tests -p test_all_ideals.py -v
```

In one Linux run with GCC 14.2 the uniform and weighted $S_5$ commands took 1.63 and 1.46 seconds respectively, excluding compilation. Peak resident memory was about 157 and 172 MiB. Timings vary by machine.

The tests independently enumerate ideals by inclusion of inversion sets. They compare every $S_4$ coefficient and the $S_5$ lower tails through volume 11 (uniform) and 40 (weighted). They also check coefficient symmetry and totals, then regenerate both complete $S_5$ files when `g++` is installed. An independent deletion recurrence in `tests/test_recovery.py` checks every coefficient of both distributions.

## Independent calculation for arbitrary positive integer weights

Write $P_S(z)$ for the sum of $z^{w(I)}$ over all ideals of the induced order on $S$, including both endpoints. Partition these ideals according to membership of a pivot $v$. Excluding it removes its entire upper cone. Including it forces its lower cone, with the rest free to form any ideal of the remaining order. Thus, with cones taken inside $S$,

$$
P_S=P_{S\setminus\uparrow v}+z^{w(\downarrow v)}P_{S\setminus\downarrow v},\qquad P_{\varnothing}=1.
$$

Disconnected components of the comparability graph factor independently. `polynomial.py` first evaluates at 1 to count the full set of ideals, say $T$. It then evaluates the recurrence at the smallest positive power of 256 exceeding $T$. Every ideal of an induced suborder injects into the full lattice of ideals by taking its downward closure and intersecting back with the suborder. Hence every subproblem coefficient is at most $T$. No digit can carry. Byte extraction returns the exact coefficient sequence. Runtime and memory can grow quickly with both the poset and the total weight.

In the asymmetric instance the sum of weights is 5,217. The coefficients at 2,608 and 2,609 sum to 86,985,337, the number of cuts of loss one. This distribution uses the deletion recurrence alone. `count_check.cpp` counts all ideals independently as antichains. A permutation and its inverse interchange the two usual conventions for inversion sets, preserving that total. For the benchmark loss spectrum, discard the empty and full ideals and group the remaining coefficients by absolute imbalance.
