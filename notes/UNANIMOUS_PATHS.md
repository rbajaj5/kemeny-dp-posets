# When do two new ballots force a tie?

Two voters agree on ABC. Two more arrive. BAC and BCA both put B ahead
of A, so swapping A and B now ties ABC. BAC and ACB reverse different
adjacent pairs, so ABC still wins alone.

There are 36 ordered pairs of new ballots. Exactly **17** produce a tie.
For each adjacent pair, three rankings reverse it, giving nine ordered
choices. Only CBA followed by CBA reverses both pairs on both ballots.
Inclusion-exclusion gives $`9+9-1=17`$. Ignoring order leaves 11 final
profiles. The same distinction between paths and endpoints matters for
the [general Hasse graph](HASSE_PATHS.md).

```python
from kemeny_dp import unanimous_loss_counts

counts = unanimous_loss_counts(candidate_count=6, copies=2)
assert counts.path_count == 427_479
assert counts.endpoint_count == 214_099
```

## The common reversal criterion

**Proved.** Start with $`r\ge1`$ copies of a strict ranking $`s`$ on
$`m\ge2`$ candidates. Allow every strict ranking as an addition, with
repetition. The shortest loss of uniqueness takes exactly $`r`$ additions.
At that point $`s`$ remains optimal. It ties precisely when some pair
adjacent in $`s`$ is reversed by **every** added ballot. The candidates
need not be adjacent in those ballots.

**Proof.** Before the last addition, every pair still strictly favors
$`s`$. After the last, every pair weakly favors it. The excess cost of
any competitor is the sum of the resulting margins over the pairs
it reverses relative to $`s`$. A tie requires all those margins to
vanish. Every different ordering must reverse at least one consecutive
pair of $`s`$, since keeping all consecutive pairs forces the entire
order by transitivity. Conversely, swapping just one adjacent pair with
zero margin preserves the score. Repeating the reverse ranking realizes
a tie at step $`r`$.

## Counting paths

**Known recurrence, applied here.** Relabel by the starting order.
Write each new ballot as the sequence of positions of candidates
$`1,\ldots,m`$ in that ballot. A reversal of adjacent labels is a
descent of this inverse permutation. Let $`T_j(n)`$ count ordered
$`j`$-tuples on $`n`$ labels with no common descent. Complementing
each position exchanges descents with ascents, so these are exactly
the numbers in [Li and Sundaram, Proposition 2.5](https://doi.org/10.54550/ECA2025V5S3R19).
For two ballots see also [Carlitz, Scoville and Vaughan](https://doi.org/10.1016/0012-365X(76)90035-2)
and [OEIS A000275](https://oeis.org/A000275).

```math
T_j(0)=1,\qquad
T_j(n)=\sum_{\ell=1}^n(-1)^{\ell-1}\binom n\ell^j T_j(n-\ell),
\qquad L_j(m)=(m!)^j-T_j(m).
```

To see the recurrence, expand inclusion-exclusion over the adjacent
pairs forced to be common descents. A chosen set breaks the labels
into consecutive decreasing blocks. If the first block has length
$`\ell`$, its internal edges contribute sign $`(-1)^{\ell-1}`$.
In each permutation choose its $`\ell`$ positions. Their order is forced.
The boundary edge, if present, is outside the chosen set and imposes no
condition. Standardizing the rest gives the smaller sum. By the criterion,
$`L_r(m)`$ is the desired number of ordered paths.

## Counting endpoints

**Proved.** Permuting the $`r`$ added ballots preserves the event. Its
orbits are precisely the final profiles. A permutation of the ballot
slots with $`j`$ cycles fixes a sequence exactly when it is constant
on each cycle. Choosing one ballot per cycle preserves the common
descent test, giving $`L_j(m)`$ fixed sequences. Burnside's lemma gives

```math
E_r(m)=\frac{1}{r!}\sum_{j=1}^r c(r,j)L_j(m),
\qquad
\sum_{j=1}^r c(r,j)z^j=z(z+1)\cdots(z+r-1).
```

Here $`c(r,j)`$ is an unsigned Stirling number of the first kind.
In particular $`2E_2=L_2+m!-1`$. The extra term counts repeated
ballots that work, namely every ranking except the original one.

The [implementation](../src/kemeny_dp/unanimous.py) uses
$`O(rm^2+r^2)`$ exact summands. Integer sizes grow with both parameters.
This specialization counts addition-only paths from unanimity. It
does not list the paths, handle removals, or supply a privacy guarantee.

## Independent checks

**Computational.** For each row, the [audit](../scripts/run_polysat_audit.py)
scores every unordered pair once with the existing subset solver. It
checks the optimum cost and tie indicator against the projected Boolean
formula from the [PolySatElim analysis](POLYSAT_AUDIT.md). Distinct pairs
have two orders, identical pairs one.

| Candidates | Profiles scored | Ordered pairs | Tying paths | Tied endpoints |
|---:|---:|---:|---:|---:|
| 2 | 3 | 4 | 1 | 1 |
| 3 | 21 | 36 | 17 | 11 |
| 4 | 300 | 576 | 365 | 194 |
| 5 | 7,260 | 14,400 | 10,749 | 5,434 |
| 6 | 259,560 | 518,400 | 427,479 | 214,099 |

All **267,144 profiles** agree. The [JSON](../results/polysat_audit.json)
lists larger recurrence-only counts separately. The [unit tests](../tests/test_unanimous.py)
also compare counts against explicit Hasse graphs for ten small parameter
pairs including cases with more than two additions.
