# Why seven-candidate panels skip 57

[Results and examples](Kemeny-S7-Task.md) · [Full census](s7_certificates.csv) · [Verification code](s7_verify.py) · [Boundary check](s7_boundary.py)

**COMPUTATIONAL · exact finite result.** Fix any target ranking of seven candidates. Among panels with one more non-target vote than target votes, consider the smallest panel that makes the target the unique Kemeny winner for each allowed set of ballot types. Ignore infeasible sets. The possible minima are

| Allowed non-target types | All possible minima |
|---|---|
| Six baseline types plus one eligible extra type | Odd sizes 3 through 55, and 59 |
| Any subset of the other 5,039 rankings | Odd sizes 3 through 55, 59 and 67 |

The second line uses a reduction to small cases. We did not enumerate all subsets of 5,039 rankings. The arguments below use exact integer calculations and reproducible finite checks. There is no claim of a Lean formalization, a general formula for other candidate counts or bibliographic priority.

## 1. A ballot and a rival have different jobs

Relabel candidates so the target s is ABCDEFG. The allowed set contains s. Allowed counts may be zero. All 5,039 other rankings are rivals for the optimum, including rankings that cannot be cast as votes. Repeated ballots count separately. The Kemeny cost of a ranking is the sum of its Kendall distances to all ballots.

Let B be the number of non-target votes. There are B − 1 copies of s and 2B − 1 ballots in all. The empty panel is excluded. At B = 1 the sole voter elects its own non-target ranking. We use the deficit-one, radius-one setting of the [panel-dependence note](https://github.com/rbajaj5/kemeny-dp-posets/blob/8d501f10afca325ab73ae341e34d037bb655d34e/notes/PANEL_DEPENDENCE.md#sharp-size-of-a-counterexample).

Write A(u) for the target pairs that ballot u preserves and I(t) for the pairs that rival t reverses. Let d(t) be the size of I(t). For every pair in I(t), a ballot preserving the pair adds one to cost(t) − cost(s), and one reversing it subtracts one. Other pairs contribute zero. Thus

```text
credit(t, u) = |I(t) ∩ A(u)|
gap(t)       = 2 × sum_u x(u) credit(t, u) − d(t)
q(t)         = 1 + floor(d(t) / 2)
```

The sum uses only non-target counts. The B − 1 target votes account for the final subtraction of d(t). A strict win requires at least q(t) credits for every rival. A zero gap is a tie.

**Two useful consequences.** Replacing a non-target vote by one preserving a superset of its pairs can only help. Adding a target plus one non-target preserves the deficit and cannot reduce any gap. Hence a win at 57 may be a padded win from a smaller size.

## 2. Lower bounds a reader can check by hand

Index the adjacent target pairs AB, BC, CD, DE, EF, FG by 1 through 6. Call each such position a cut. The six baseline ballots W preserve exactly one pair apiece.

| Cut i | Pair | Ballot Wᵢ | Rotation rival | Distance | Required credits |
|---:|---|---|---|---:|---:|
| 1 | AB | GFEDCAB | BCDEFGA | 6 | 4 |
| 2 | BC | GFEDBCA | CDEFGAB | 10 | 6 |
| 3 | CD | GFECDBA | DEFGABC | 12 | 7 |
| 4 | DE | GFDECBA | EFGABCD | 12 | 7 |
| 5 | EF | GEFDCBA | FGABCDE | 10 | 6 |
| 6 | FG | FGEDCBA | GABCDEF | 6 | 4 |

The rotation at cut i moves the first i letters to the end. It reverses i(7 − i) pairs but just one adjacent target pair. With W alone the six rows force B ≥ 34. The counts in the final column attain it with 33 target votes. [The starter](s7_controls.py) checks all rivals. This gives minimum 67.

Now allow a fixed extra type v, used z times. Let J(t) be the cuts reversed by rival t. For a winning panel,

```text
sum over i in J(t) of xᵢ  ≥  q(t) − z × credit(t, v).
```

Choose a family of rivals whose J sets are pairwise disjoint. Adding their inequalities counts each baseline vote at most once. If Q is the sum of their q values and K is the sum of their credits from one v, then

```text
B ≥ Q + (1 − K) z.
```

**How to read a certificate.** Each CSV row gives a winning panel of mass B and one or two rival families in `lower1` and `lower2`. Within a field the rankings are space-separated. The families can overlap with each other. Never sum the two bounds. For each possible extra count z from 0 to B − 1, take the larger bound. If it is at least B, no smaller winning panel can have that z. Larger z already forces at least B votes. This argument covers every integer histogram, including histograms giving v zero votes.

### The 55-vote example

Choose v = GFEDBAC. Its only agreements are AC and BC. All six rotations together have Q = 34 and K = 3, giving B ≥ 34 − 2z. For the second family use BACDEFG and rotations 3 through 6. They have disjoint cuts, Q = 1 + 7 + 7 + 6 + 4 = 25 and K = 0. Thus B ≥ 25 + z.

- At z ≤ 3 the first bound gives B ≥ 28.
- At z ≥ 3 the second gives B ≥ 28.

One feasible vector in W order is (1, 0, 7, 7, 6, 4), with z = 3 and 27 target votes. The target costs 557 and the closest rival costs 558. Therefore the minimum equals 55. With z = 4 and 28 target votes, the target still wins, 576 to 577. That larger panel passes a strict win test and fails the minimum-size test.

### The 59-vote example

Change v to GFEDACB, preserving AB and AC. Rotations 2 through 6 have Q = 30 and K = 1, hence B ≥ 30 for every z. Counts (0, 4, 7, 7, 6, 4), z = 2 and 29 target votes attain B = 30. The target costs 598 and the nearest rival 600. The two examples straddle the missing size. Proving absence requires covering the other choices too.

## 3. A short exclusion check independent of the census

The following argument only needs [s7_boundary.py](s7_boundary.py), which reads no certificate or solver output. It tests the stated profiles by counting the cost of all 5,040 rankings directly from voter preferences.

Call a ballot with two target agreements a double and one with three a triple. There is one zero-agreement ballot, the reverse, and exactly six single-agreement ballots, W. Every allowed extra therefore preserves at least two pairs.

| Number of agreements | Extra types | What the small check establishes |
|---:|---:|---|
| 2 | 20 | Eleven have a winning panel with B ≤ 28. Nine have minimum B = 30. |
| 3 | 49 | Each has a winning panel with B ≤ 28. |
| 4 or more | 4,963 | Each contains the agreements of a checked triple. |

**Why the last step works.** A ballot with more than three agreements has two consecutive letters in increasing alphabetical order. Otherwise it would be the complete reversal. Swapping those letters removes exactly their own agreement. Repeat until three remain. A winning panel using the resulting triple stays winning when each copy is replaced with the original, stronger ballot. The checker also tests containment for every such type.

**The nine exceptions.** For a double, record which rotations receive a positive credit from it. Draw an edge between those two cut numbers. For the nine exceptional doubles the edges are precisely

| Rotation support | Extra type | Rotation support | Extra type |
|---|---|---|---|
| 1,2 | GFEDACB | 2,6 | FGEDBCA |
| 1,3 | GFECDAB | 3,6 | FGECDBA |
| 1,4 | GFDECAB | 4,6 | FGDECBA |
| 1,5 | GEFDCAB | 5,6 | FEGDCBA |
| 1,6 | FGEDCAB | | |

For each edge choose an endpoint equal to 1 or 6. Omit that endpoint’s rotation. The five remaining rotations require 30 credits in total. Every baseline ballot and every copy of the chosen extra contributes at most one credit to their sum. This forces B ≥ 30. The checker verifies this coefficient bound and a matching panel for each of the nine. It also verifies explicit panels for the other 11 doubles and the 49 triples. This proves the dichotomy B ≤ 28 or minimum B = 30 in the one-extra family. In particular B = 29, or 57 total votes, cannot be minimal.

## 4. Allow any set of non-target rankings

**Reduction.** Each adjacent pair needs at least one available non-target preserver. If none exists, its adjacent swap beats the target. Conversely, if all six pairs are covered, take any desired baseline vote Wᵢ and replace it with an available preserver of pair i. The new vote preserves every pair that Wᵢ did. Reuse a type as often as needed and combine counts when replacements coincide. This transfers both the 67-vote construction and any smaller construction using extras that are available. In particular, coverage is sufficient for feasibility. The reverse ballot contributes zero credit and cannot decrease the minimum.

This leaves only the following possibilities for a feasible domain.

1. **Some extra outside the nine is available.** Transfer its one-extra panel. The minimum is at most 55.
2. **No extra is available.** Coverage forces all six baseline types. The minimum is 67 with or without the reverse.
3. **All available extras are among the nine, with at least one present.** If they all touch cut 1, omit rotation 1. If they all touch cut 6, omit rotation 6. The five remaining rotation inequalities still force B ≥ 30 because each individual ballot contributes at most one. A transferred one-extra panel attains 59.
4. **The exceptional edges have no common endpoint at 1 or 6.** There must be one edge (1,i) and one edge (j,6) with i and j in 2 through 5. There are 16 pairs, including i = j. The function `pair` gives a profile for each. The checker verifies B ≤ 28 and a strict win against every rival. Transfer missing baseline votes as above.

For clarity, the 16 profiles in case 4 start with counts (0, 6, 7, 7, 6, 0). If i and j differ, replace the i-th baseline group by equally many copies of the left edge, except at i = 2 where three baseline copies and three left copies suffice. Do the reflected operation for j, with the exception at j = 5. If i = j, delete that group and take four copies of each edge, reducing the left count to three at i = 2 or the right count to three at j = 5.

Thus arbitrary feasible sets add only 67 to the spectrum found in the census. The original target can always be restored by relabeling, which preserves every distance. An infeasible domain has no minimum.

### Counting the two largest cases for a fixed target

There are exactly two domains at 67. For 59, first restrict the nonempty edge set to edges incident to 1. The four ordinary edges (1,3) through (1,6) preserve the two corresponding adjacent pairs. Edge (1,2) preserves AB and AC, so it covers only cut 1 among adjacent pairs. Choose any subset of the four ordinary edges and optionally the exceptional edge (1,2), excluding the empty choice. With k ordinary edges selected, exactly 1 + k adjacent cuts are covered by extras. For each covered cut its baseline ballot is optional. The other baseline ballots are mandatory, and the reverse is optional. This gives 4 × (2 × 3⁴ − 1) = 644 domains. The reflected count is the same. The overlap has only edge (1,6) and eight choices for optional ballots. Hence **644 + 644 − 8 = 1,280** domains have minimum 59.

The checker counts all 65,536 subsets of the six baseline types, nine exceptional types and the reverse as a cross-check. Its infeasible count pertains only to those subsets.

## 5. What was computed independently

- [Python generator](s7_solve.py). For each z, rivals impose demands on 63 possible nonempty sets of reversed adjacent pairs. Keep the largest demand per set. A subset recurrence finds disjoint families giving a lower bound. Single-cut bounds supply a starting vector. Enumerate the residual counts at the proposed bound and check all demands. A rival has at most 21 inversions, so at z = 11 all positive-credit demands are already satisfied. No larger z can improve the minimum. The generator stops on an unattained bound or a missing certificate. The fact that two families suffice here is a finite observation.
- [Independent verifier](s7_verify.py). It recomputes lower inequalities from adjacent-swap distances using the identity 2 credit(t,u) = d(t,u) + d(t,s) − d(u,s). It checks that all expected extras appear exactly once, enforces the deficit and checks each rival family over all possible smaller extra counts. It also checks the symmetry that reverses both rankings and candidate labels.
- [Pairwise scoring](s7_oracle.py). Build a preference-count table. For each candidate subset store both the best order and the best order different from alphabetic order. Try every first letter. If that letter is the smallest, the second state must use a non-alphabetic suffix. Otherwise every suffix qualifies. The recurrence counts tied best rivals and returns the first in alphabetical order. No search-generated inversion masks enter this calculation.
- [C++17 search](s7_independent.cpp). Build the ungrouped 5,039 constraints from Kendall distances. Drop a baseline column only if the extra weakly dominates it on every row. Use single-column constraints as lower bounds. Enumerate remaining baseline counts below the incumbent and find the least extra count meeting all rows, then check the explicit costs. The Python verifier checks the alternate witnesses and compares the minimum for every extra type.
- [Adversarial tests](s7_tests.py). The independent scorer is checked against direct scoring by adjacent swaps on 17 fixed and 64 seeded profiles, each over all 5,040 rankings. Deliberately falsified rows include wrong scores, a repeated cut, a missing inequality, a wrong deficit and an incorrectly claimed minimum. The tests reject duplicate and incomplete censuses.

The labels above describe algorithmic independence. These checks were developed in the same review. Independent external replication remains welcome.
