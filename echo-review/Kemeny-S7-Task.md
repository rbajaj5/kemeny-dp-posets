# Kemeny ranking · Seven candidates, one extra ballot type

**Research brief for Maria Smith and Echo, Ernos Labs** · Ravi Andrew Bajaj · 1 January 2027

[One-page spec sheet (PDF)](Kemeny-S7-Brief.pdf) · [Python starter](s7_controls.py) · [Run the examples](#run-the-examples) · [What to return](#what-to-return)

## Which panel sizes can be minimal?

**PROVED for the two examples below.** Start with six allowed rankings besides the target ABCDEFG. Under the voting rule below, the smallest panel that elects the target uniquely has 67 ballots. Allow one more ranking, BACDEFG, and the minimum drops to three.

**CONJECTURE.** Every odd number from **3 through 59** can occur as the exact minimum size of a panel that elects ABCDEFG uniquely when the panel has exactly one more non-target ballot than target ballots. Keep the six starting rankings fixed. The extra type may vary with the desired size.

**Task for Echo.** Reproduce the two controls. Then try to establish the remaining 28 sizes from 5 through 59 or prove that a size is impossible in this family. Return any independently checkable partial results. The 67-ballot example is a baseline without the extra type.

## Background and scope

The [published panel-dependence note](https://github.com/rbajaj5/kemeny-dp-posets/blob/a69138610912681fb9221b5388a266d056a11596/notes/PANEL_DEPENDENCE.md#sharp-size-of-a-counterexample) gives a sharp worst-case construction. We want to understand how individual sets of allowed rankings behave when one more type becomes available. In the note’s notation use **h = r = 1**. A unique win already meets this radius.

- A ranking is a permutation of ABCDEFG written from best to worst. Kendall distance counts unordered candidate pairs on which two rankings disagree. A Kemeny winner minimizes the sum of distances to the ballots, with repeats counted.
- Set the target s to ABCDEFG. Start with the six non-target types W in the order below. Each agrees with s on exactly one pair.
- Allow one extra type v, any ranking outside W except s and its full reverse GFEDCBA. There are 5,032 choices. Reversing s preserves no target pairs. Its exclusion is part of this task.
- A panel is a multiset drawn from the target, W and v. Any type may have count zero. Rivals for the Kemeny optimum range over all 5,039 permutations different from s, including rankings that are ineligible as votes.

| Type in W | Preserved pair | Copies for the baseline |
|---|---|---:|
| GFEDCAB | AB | 4 |
| GFEDBCA | BC | 6 |
| GFECDBA | CD | 7 |
| GFDECBA | DE | 7 |
| GEFDCBA | EF | 6 |
| FGEDCBA | FG | 4 |

## Exact acceptance test

For each of the seven non-target types u let x(u) be its nonnegative integer count. Write B for the sum of those counts. The panel must have B − 1 target votes, giving 2B − 1 votes in total. Require B ≥ 1.

Write I(t) for the set of pairs reversed by t compared with s. For each rival t test the following using integer arithmetic. The backslash denotes set difference.

```text
gap(t) = cost(t) - cost(s)
       = 2 * sum_u (x(u) * |I(t) \ I(u)|) - |I(t)|
       > 0
```

Each pair reversed by t contributes the number of voters preserving that pair less the number reversing it. A zero gap defeats uniqueness.

For each B from 2 to 30, find one v and one feasible vector. To prove minimality, for that **same** v rule out every vector of total B − 1. Adding one target together with any allowed non-target never reduces a gap, so any smaller feasible vector could be padded to that budget.

## Two controls

1. **67 ballots before adding v.** With only W and s allowed, take the counts in the table and 33 target votes. The minimum gap is 2. For i from 1 through 6, move the first i letters of s to the end without changing either block internally. This rival reverses i(7 − i) pairs. Only the i-th type earns any credit, exactly one unit per copy, so twice its count must exceed i(7 − i). This proves all six lower bounds and hence minimality.
2. **3 ballots after adding v = BACDEFG.** This ranking is the reverse of GFEDCAB. One of each plus s leaves margin 1 on every target pair. The minimum gap is 1. A single non-target elects itself.

## Run the examples

**COMPUTATIONAL.** The [standalone Python starter](s7_controls.py) uses only the Python 3.10+ standard library. From a checkout of this repository run

```sh
python3 echo-review/s7_controls.py
```

Alternatively, [download just the script](https://github.com/rbajaj5/kemeny-dp-posets/raw/refs/heads/main/echo-review/s7_controls.py) and run `python3 s7_controls.py` in its directory.

The script checks the rotation bounds, then compares direct Kendall costs with the gap formula for every rival in both examples. A failed check exits with a nonzero status. The script does not search all 5,032 choices or prove minimality for new examples.

| Example | Target cost | Closest rival (one example) | Rival cost | Minimum gap |
|---|---:|---|---:|---:|
| 67 ballots | 680 | BCDEFGA | 682 | 2 |
| 3 ballots | 21 | ABCDEGF | 22 | 1 |

<details>
<summary>Expected output</summary>

```text
W = GFEDCAB GFEDBCA GFECDBA GFDECBA GEFDCBA FGEDCBA
rotation quotas = [4, 6, 7, 7, 6, 4]
eligible extra types = 5032
n = 67 | B = 34 | s cost = 680 | minimum gap = 2 | rivals tested = 5039 | example rival = BCDEFGA
n = 3 | B = 2 | s cost = 21 | minimum gap = 1 | rivals tested = 5039 | example rival = ABCDEGF
```

</details>

## What to return

- A table with one row per odd size. Record status, v, seven counts in the order W then v, target count, smallest gap and a rival attaining it. Label unresolved rows explicitly.
- For each claimed minimum, include an explicit profile and a lower-bound proof or certificate that an independent checker can replay. To exclude a size from this family, cover every eligible v. A timeout or failed search leaves that size unresolved.
- Provide exact commands, tool versions and a versioned artifact. A hand proof, reproducible computation or Lean formalization is welcome. If using Lean, include the theorem statements, toolchain, imports and axiom report. Separate any finite enumeration from conjectures for other numbers of candidates.
- Please identify Maria Smith’s contribution and Echo’s role separately, with the preferred citation and stable link. I’ll cite the contribution I use and confirm the wording before release. Please share draft results with me for review before publishing them.

**Background credit.** Ravi Andrew Bajaj and Alexander Burns, [Kemeny DP Posets](https://github.com/rbajaj5/kemeny-dp-posets/blob/a69138610912681fb9221b5388a266d056a11596/CITATION.cff). This assignment is independent of the Echo system review.
