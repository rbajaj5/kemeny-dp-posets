# Separation without exact membership

Treat two designated vertices as landmarks. The event $E$ requires each to be active and the pair to be in distinct components. Other vertices may change status. Let $p_v$ be the independent probability that $h_v+Z_v\ge t$ at histogram budget $a$. For $h_v\ge t$ it is $1-e^{-a|h_v-t|}/2$, and otherwise it is $e^{-a|h_v-t|}/2$.

## Exact hexagon calculation

In lexicographic order on $S_3$, the peaks have indices 3 and 4 (zero based). The two paths in the hexagon have interior vertex lists $(5)$ and $(2,0,1)$. These disjoint lists yield

$$
\Pr(E)=p_3p_4(1-p_5)(1-p_2p_0p_1).
$$

## Bounds on larger graphs

For $k\ge4$ set $D=\binom{k}{2}$, $R=\lfloor D/4\rfloor$. In the fixtures the true active regions are $r\le R$ and $r\ge D-R$ in inversion rank $r$. Each is connected by monotone paths to its extremum. The landmarks are the identity $s$ and reversal $u$. Write $G$ for the $L=D-2R-1$ gap ranks, and $P_H$ for exact active-set recovery.

Given active landmarks, any path between them must visit every gap rank because covers change rank by one. Independence across ranks bounds the conditional connection probability by

$$
B_1=\prod_{j\in G}\left(1-\prod_{v:r(v)=j}(1-p_v)\right).
$$

A stronger bound in sparse gaps uses the geometry. Choose a simple connecting path and stop at its first visit to the high region. After the last visit to the low region before that stop, there must be at least $L$ successive gap vertices beginning in rank $R+1$. For a fixed simple prefix the activation probability is the product of the vertex probabilities. Sum these products over simple prefixes and enlarge the sum to **all walks** of $L$ gap vertices with that start rank. Terms for repeated vertices are merely nonnegative additions. No independence for repeated visits is assumed.

With $q(v)=p_v\mathbf 1_{r(v)\in G}$ the walk sum is computed by

$$
F_1(v)=q(v)\mathbf 1_{r(v)=R+1},\quad
F_{i+1}(v)=q(v)\sum_{w\sim v}F_i(w),\quad B_2=\sum_v F_L(v).
$$

The two bounds use only gap vertices, independent of the landmarks. Also exact membership implies separation. Therefore

$$
\max\{P_H,p_sp_u(1-\min(1,B_1,B_2))\}\le\Pr(E)\le p_sp_u.
$$

For the independent cut release multiply both bounds by the conditional probability of selecting any optimum. The file [landmarks.csv](../results/landmarks.csv) uses only the histogram budget. On $S_8$ at $a=0.1$ the bounds evaluate to approximately 0.957547152149 and 0.957547152161, compared with $2.316\times10^{-235}$ for all memberships. There were 474 successful separations in 500 trials. The interval brackets the true probability. The Monte Carlo estimate has much greater uncertainty.

The tests enumerate all 64 hexagon states and all 65,536 gap states of $S_4$ with both outside regions forced active. The latter stress test maximizes possible bridging through the gap. The check at the two tested budgets is specific to the fixtures. In general only the path and rank terms are conditional guarantees for arbitrary states of the two outside regions.
