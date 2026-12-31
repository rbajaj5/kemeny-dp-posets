# Exact counts on the six-candidate order

Let $V(I)$ be the total weight of the rankings in an ideal $I$. We seek coefficients of the integer polynomial $\sum_I z^{V(I)}$. The weights come from the same [fixture](../recovery.py) throughout.

## What can be computed directly

The [insertion recurrence](insertion.md) operates on the full poset and gives a compact sum over 120 chain variables. The output table at the most expensive step of the current dense elimination plan exceeds available memory by many orders of magnitude. We use two complementary exact calculations below. Neither gives the complete unrestricted polynomial.

### Unrestricted tails

[tails.cpp](tails.cpp) uses a linear extension of all 720 vertices. For a partial ideal, the ready vertices are absent vertices with no missing lower covers. Record the current volume once. Branch over ready vertices whose indices exceed the most recently inserted index, activate one, update its upper neighbors and recurse, then undo the update. In the implementation, earlier bits may remain set but the starting index skips them. Each ideal has exactly one increasing listing, and each prefix of this listing is an ideal. Positive weights permit pruning a branch as soon as the volume exceeds the requested cap. Counts use 12 unsigned 64-bit limbs, more than needed even for $2^{720}$ subsets.

Reversing the order and complementing the answer maps volume $v$ to $26271-v$. Thus the two traversals recover every coefficient of the full polynomial in

- [0 through 2,048](lower.csv), summing to 530,253,870 ideals, and
- [24,223 through 26,271](upper.csv), summing to 637,471,713 ideals.

This yields 4,098 exact coefficients and includes the two trivial ideals. The missing interior determines the practically important near-optimal losses. Treating the missing coefficients as zeros would invalidate the recovery calculation.

### Full distribution within ranks 7 and 8

Require all ranks at most 6 to be present and all ranks at least 9 absent. The forced volume is 10,519. In the two free ranks there are 202 vertices and 260 covers. Each vertex $v$ has a bit $x_v$. Give the bit weight $z^{h_v x_v}$ and forbid $(x_v,x_u)=(0,1)$ whenever $u$ covers $v$. These conditions exactly characterize this family.

[window_ntt.py](window_ntt.py) eliminates each bit by multiplying its unary weight, incident edge constraints and all incoming factors containing that bit, then summing over the bit. The outgoing factor depends on the remaining neighbors. Distributivity preserves the exact sum. The recorded order has at most 14 live neighbors and creates a circuit with 336,284 binary arithmetic gates. Its polynomial degree is at most 5,320 before multiplying by the forced monomial.

[window_ntt.cpp](window_ntt.cpp) evaluates that circuit at all 8,192nd roots of unity in each of seven prime fields. A modular inverse transform recovers coefficients since the degree is less than 8,192. The driver checks primality, distinct moduli and exact root orders. The Chinese remainder product exceeds $2^{202}$, an upper bound on every coefficient. The [5,321 integer coefficients](window_coefficients.csv) therefore reconstruct without ambiguity. An independent insertion-chain contraction checks their sum and a polynomial evaluation modulo 1,000,000,007. The modular check alone would not certify each coefficient.

## Comparison without rounding the threshold

The rank window contains no trivial cut. All nonempty ideals contain the identity, so an unordered cut has a unique ideal side. Use the global total **26,271** to form the loss $|2V-26271|$. A volume table whose last entry is 15,839 cannot supply the global total.

Only three of the 340 projected cuts lie in the window. Their losses are 5,233, 109 and 5,407. For a nested comparison add the other 337 ideals to the window. This includes the projected minimizer and its nearest competitor exactly once each.

For each family let $a_j$ count loss $1+2j$. At $q=e^{-\epsilon/2}$ joint success exceeds 95% precisely when

$$
(20H-19)a_0-19\sum_{j\ge1}a_jq^j>0,
\qquad H=\prod_v(1-q^{|h_v-t|}/2).
$$

[compare.py](compare.py) evaluates the sign with rational bounds. Start with $a_0-19\sum_{j=1}^{20} a_j q^j$ as an upper bound. Subtract $10d q^{25}a_0+19q^{21}\sum_j a_j$ for a lower bound, using the minimum margin 25 across $d=720$ cells. These signs bracket the roots in the following open intervals.

| Family | Lower endpoint | Upper endpoint |
|---|---:|---:|
| Projected | $-2\log(0.0526316)$ | $-2\log(0.0526315)$ |
| Window | $-2\log(0.050001)$ | $-2\log(0.05)$ |
| Window plus projected | $-2\log(0.050001)$ | $-2\log(0.05)$ |

In particular, the enlarged family provably requires a higher budget than the projected family. Adding cuts can add winners as well as competitors, so this argument by itself does not establish an ordering for the unrestricted family.

## Unrestricted deterministic bounds

The window and the two tails above are disjoint. Their counts sum to a valid lower bound on $T$, the total number of ideals including both endpoints. For an upper bound, partition by the first letter. The order on each part is isomorphic to the five-candidate weak order since comparisons involving the first letter are constant there. Restriction to the six parts is injective, giving $T\le29{,}126{,}211{,}377^6$. [The sampling calculation](inference.md) narrows this very wide range statistically.
