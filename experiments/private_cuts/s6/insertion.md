# Exact recurrence on insertion chains

The following independently represents all weak-order ideals of $S_k$ for $2\le k\le 6$. The full six-candidate recurrence is implemented. The computations below distinguish its symbolic size from the cases contracted to completion.

## Factorization

For every permutation $u$ of the first $k-1$ letters, form a chain $u_t$ by inserting the largest letter with $t$ letters to its right, $0\le t<k$. Moving it one place left is an upward cover. Every ideal therefore selects a prefix of length $a_u\in\{0,\ldots,k\}$ from each chain. Let $W_u(a)=\sum_{t<a}h(u_t)$ be its weight.

An upward adjacent swap $u\to v$ at zero-based positions $r,r+1$ of the shorter word gives covers $u_t\to v_t$ at every level except $t=k-2-r$, where the largest letter separates the two swapped letters. Thus the factor $F_{uv}$ is 1 if $a_u\ge a_v$ or $(a_u,a_v)=(k-2-r,k-1-r)$ and 0 otherwise. These two kinds of edges exhaust the covers. Consequently prefix lengths satisfying all factors biject to ideals, proving the identity

$$
P(z)=\sum_{(a_u)}\prod_u z^{W_u(a_u)}\prod_{u\to v} F_{uv}(a_u,a_v).
$$

The empty and full ideals are included in the unrestricted polynomial. A rank window $[L,U]$ forces ranks below $L$ into the ideal and excludes ranks above $U$. Restrict $a_u$ to the interval with endpoints $L-\operatorname{rank}(u)$ and $U+1-\operatorname{rank}(u)$, each clamped to $[0,k]$. Omit edge tests where one vertex is fixed, since these are then already satisfied. Factor out the monomial for the forced volume.

## Contraction and resource guard

Eliminate a variable $a_u$ by replacing its incident factors with their product summed over its allowed values, multiplying each summand by its free-volume monomial. Repeated application of distributivity proves exactness in any of the rings used here.

On each remaining variable a factor need only remember the comparisons $a_v>t$ that its children use. If these inspected levels form a set $B_v$, its possible comparison vectors form a chain of $1+|B_v|$ states. Thus a dense output table requires $\prod_v(1+|B_v|)$ entries. The deterministic heuristic in [insertion.py](insertion.py) minimizes this size multiplied by one plus twice the number of missing edges among the neighbors of the variable being removed, breaking ties by that missing edge count then by index.

The largest planned table for unrestricted $S_6$ has **4,824,733,217,390,275,632,178,176 entries**. This figure refers to the chosen contraction order and representation. It provides no complexity lower bound for alternative algorithms. The default guard stops before allocation. Passing a cell limit of `None` removes the guard. Each entry can itself occupy many bytes.

For feasible instances, evaluation at 1 yields the count $T$. Evaluating again at the smallest power of 256 greater than $T$ gives all coefficients as digits, since each final coefficient is at most $T$. Python integer arithmetic is exact. The separate modular evaluation checks one polynomial value only.

## Checks

Run `python3 check_insertion.py -v` in this directory. The four tests compare the full and restricted weighted polynomials of $S_3,S_4$ to direct enumeration, compute the full $S_5$ count 29,126,211,377, check the unrestricted $S_6$ plan and independently verify the [six-candidate middle window](window_coefficients.csv). For that window, ranks 7 and 8 are free. The largest table has 354,294 entries. Writing $Q(z)=z^{-10519}P(z)$ gives

$$
Q(1)=23468969265890061353640243777751640340900,
\qquad Q(2)\equiv794981228\pmod{1000000007}.
$$

This window is a strict subset of the full ideal family. Neither value determines the unrestricted recovery threshold.
