# Cluster and cut recovery at finite privacy budgets

## Objects and privacy model

Fix a finite public graph on $d$ vertices, one histogram cell per vertex. For ranking data the vertices are the $k!$ permutations. Relative to a public reference order, take the set of pairs reversed by each permutation. Inclusion gives the weak order. Its undirected covers swap adjacent entries. The rank equals Kendall distance from the reference. The database is a multiset of ballots on these vertices, with histogram $h$. This differs from a poset whose vertices are whole databases and whose edges edit one vote.

A cut is a nonempty proper order ideal $I$ and its complement. A public family $\mathcal C$ of distinct ideals can be all such ideals or a restricted search space. A positive linear combination of inversion indicators increases on every cover. Its lower threshold sets are therefore ideals. Changing the weights can change the family of cuts. Rotating an embedding and the measuring direction together preserves every dot product. A fixed height only sweeps a chain of ideals.

Use two scalar functions for two different tasks. The rank height generates cuts. The data-dependent histogram height generates connected components of the superlevel graph. Applying ordinary sublevel homology to an isotone height on the full order complex would be uninformative here. Every nonempty ideal contains the identity permutation, hence its order complex is a cone with that apex.

A neighbor adds or removes **one ballot**, with no change to the domain, graph, reference, thresholds or cut family. Use a fixed public split $a+b=\epsilon$, $a,b>0$.

1. Draw independent $Z_v\sim\mathrm{Laplace}(0,1/a)$ and threshold $Y=h+Z$ at public count level $t$. Return the connected vertex sets, including singletons.
2. Independently draw one ideal with probability proportional to $\exp(-bL_I/2)$, where $L_I=|2h(I)-\sum_v h_v|$. This loss measures imbalance. It does not optimize the Kemeny consensus objective.

The histogram has $\ell_1$ sensitivity one. Its noise density ratio is at most $e^a$ by the triangle inequality. Every signed imbalance changes by exactly one in magnitude of the increment, so each absolute loss changes by at most one. Each exponential weight and the ratio of normalizers contribute at most $e^{b/2}$. Multiplication bounds the joint likelihood ratio by $e^{a+b}$. For replacement neighbors, calibrate both mechanisms to sensitivity two, equivalently halve their rate arguments. If individuals can contribute multiple records, bound their contributions and recalibrate.

## Theorem 1. Exact conditional law

Condition on the entire finite input $h$. Put $m_v=|h_v-t|$, $L_*=\min_I L_I$, $g_I=L_I-L_*$, $W=\{I:g_I=0\}$, $w=|W|$, $M=|\mathcal C|$. Recovery requires **all** component vertex sets to agree and the sampled ideal to lie in $W$.

$$
P_{\rm joint}(h;a,b)
=\underbrace{\prod_v (1-\tfrac12 e^{-a m_v})}_{P_H}
\ \underbrace{\frac{w}{w+\sum_{I\notin W}e^{-b g_I/2}}}_{P_C}.
$$

**Proof.** The union of the components recovers the active set. Conversely that set determines every component on the fixed graph. Each threshold error is a one-sided Laplace tail, even at a tie where it is $1/2$. Multiply their complements using independent coordinates. Dividing all exponential weights by the maximum weight proves the cut factor. Given $h$, the two sets of random coins are independent. This proves the identity, without a large-sample approximation. A designated winner has probability $P_C/w$ when ties occur. The law is specific to these mechanisms.

When the whole loss spectrum is costly to obtain, put $m=\min_v m_v$, $\Delta=\min_{g_I>0} g_I$ and take the denominator correction as zero if every cut wins. Then

$$
P_{\rm joint}\ \ge\
\frac{(1-\tfrac12 e^{-a m})^d}{1+((M-w)/w)e^{-b\Delta/2}}.
$$

Replace every margin and positive gap by its minimum. Equality holds when all margins coincide and all positive gaps coincide. These conditions are attainable together, for instance on a three-vertex chain with histogram $(1,1,3)$ at $t=2$ and its two nontrivial ideals. This sharpness statement imposes no assertion of attainment for each possible tuple of parameters. If $q$ competitors have gap $\Delta$, keeping just these gives the upper bound $P_H/(1+(q/w)e^{-b\Delta/2})$.

For a fixed profile replicated $r$ times and threshold $rt$, all margins and gaps scale by $r$. At a fixed split fraction, replacing $\epsilon$ by $r\epsilon$ on the original profile gives exactly the same law. Thus for strict margins the least positive replication count for 95% success is $\max(1,\lceil\epsilon_{95}/\epsilon\rceil)$. Independent resampling has a different law. See [sampling](sampling.md).

## Corollary. Optimal allocation for a known instance

Let $u_v=e^{-a m_v}/2$ and let $Q_b$ be the cut distribution. Along $b=\epsilon-a$, log joint probability has derivatives

$$
\ell'(a)=\sum_v \frac{m_v u_v}{1-u_v}-\frac12 E_{Q_b}g,\qquad
\ell''(a)=-\sum_v\frac{m_v^2u_v}{(1-u_v)^2}-\frac14\mathrm{Var}_{Q_b}(g).
$$

Differentiate the finite sums, using $dE_{Q_b}g/db=-\mathrm{Var}_{Q_b}(g)/2$. Strict concavity holds if any margin is positive or any gap differs. Choose the interior zero of the first derivative or the maximizing endpoint. At $a=0$ the limiting threshold mechanism classifies each cell by an independent fair coin. At $b=0$ choose a uniform cut. Monotonicity under increased budgets permits scalar inversion for a desired success probability. A threshold tie places a ceiling on finite-noise recovery.

**Privacy caveat.** The optimizing fraction and the inferred budget are diagnostics on synthetic instances. Publishing or using an allocation inferred from confidential raw counts without a privacy argument can leak them. The verified fixed-split guarantee assumes the split is set beforehand. Neither the loss spectrum nor the simulation seeds are part of a protected release.

## Corollary. Several thresholds and merge heights

At ordered public levels, each $h_v$ lies in a unique half-open interval $[\ell_v,r_v)$ between consecutive boundaries, allowing infinite endpoints. All partitions agree simultaneously if and only if each $Y_v$ remains in its interval. Thus with one common release

$$
P_{\rm grid}=\prod_v\left[1-\tfrac12 e^{-a(h_v-\ell_v)}-\tfrac12 e^{-a(r_v-h_v)}\right].
$$

The component inclusion maps across levels also agree. Multiply by $P_C$ only for the separately randomized cut. The same noise at different thresholds makes the individual level events dependent.

For the continuous filtration on a connected graph write $M_h(i,j)=\max_{\pi:i\leadsto j}\min_{v\in\pi}h_v$, including $M_h(i,i)=h_i$. Each minimum and maximum is 1-Lipschitz in sup norm. The diagonal gives the reverse inequality, hence exactly

$$
\Pr(\|M_Y-M_h\|_\infty\le r)=(1-e^{-ar})^d,\qquad r\ge 0.
$$

Dropping the diagonal leaves a lower bound. This is an error tolerance for merge heights. Equality of all real-valued heights under continuous noise has probability zero.

## A sharp obstruction for arbitrary pure DP algorithms

Suppose two databases distance $r$ apart in the edit graph have disjoint correct output sets. For every pure $\epsilon$-DP algorithm at least one endpoint has error at least

$$
\eta_{2j}=\tfrac12 e^{-j\epsilon},\qquad
\eta_{2j+1}=\frac{e^{-j\epsilon}}{1+e^\epsilon}.
$$

For even distance use a shortest path and its midpoint. The errors at that midpoint relative to the two endpoint answers sum to at least one. Each is bounded by the corresponding endpoint error times $e^{j\epsilon}$. For odd distance take the two central neighbors. If both endpoint errors are at most $q$, the left correct set has probability at least $1-e^{j\epsilon}q$ at the left neighbor and at most $e^{j\epsilon}q$ at the right. Apply DP over that edge.

**Attainment for the two-point problem.** Use two fixed outputs, one correct at each endpoint. Let $s$ be edit distance to the left endpoint capped at $r$. Output the right answer with probability $\eta_r e^{s\epsilon}$ up to $s=\lfloor r/2\rfloor$ and use the reflected complement thereafter. Distance changes by at most one. On the increasing half the right probability grows by $e^\epsilon$ and its next value is at most $1/2$, so the complementary ratio is at most $e^\epsilon$ as well. The odd central transition is randomized response. Reflection proves the other half. This is minimax for **that pair**, with no optimality claim on all inputs simultaneously.

A witness uses the six S3 counts in `fixture(3)`. Add $i$ copies of ABC, $0\le i\le40$. The two smallest competing losses are $i$ and $40-i$, since every other loss starts at least 160 and changes by at most 40. Thus at the two endpoints the unique best ideals differ. With a separate fixed threshold 120.5 the cluster targets differ too. At $\epsilon=0.1$ at least one endpoint has error at least $e^{-2}/2$, about 6.77%. The tests solve the finite binary linear programs independently for even and odd distances.

