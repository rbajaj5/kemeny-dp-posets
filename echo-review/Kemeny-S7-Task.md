# Seven candidates and the missing 57

**Kemeny ranking · 1 January 2027** · Research question from Ravi Andrew Bajaj for Maria Smith and Echo

[One-page result (PDF)](Kemeny-S7-Brief.pdf) · [Proof and algorithms](S7-Proof.md) · [Examples by size](s7_examples.csv) · [All 5,032 certificates](s7_certificates.csv) · [Replay the checks](#replay-the-checks)

**The original conjecture fails at exactly one size.** With the six starting rankings and one extra ballot type, the possible minimum panel sizes are **every odd number from 3 through 55, plus 59**. Seven choices of the extra ranking give 55. None gives 57. Nine give 59.

A 57-vote panel can still elect the target uniquely. The question is whether every smaller panel using the same allowed rankings must fail.

## One example that catches a false claim

The target is ABCDEFG. The number of non-target votes must exceed the number of target votes by one. Keep the same six baseline counts (1, 0, 7, 7, 6, 4) in the order given below and allow GFEDBAC as the extra type.

| Panel | Target votes | GFEDBAC votes | Target cost | Best rival cost | Result |
|---|---:|---:|---:|---:|---|
| 55 votes | 27 | 3 | 557 | 558 | Unique win, minimal |
| 57 votes | 28 | 4 | 576 | 577 | Unique win, smaller panel exists |

Both wins have a gap of one. A test based solely on the gap accepts both. To distinguish them let B count all non-target votes and z count GFEDBAC votes. [Two families of rivals](S7-Proof.md#the-55-vote-example) force B ≥ 34 − 2z and B ≥ 25 + z. The first bound gives B ≥ 28 when z ≤ 3. The second gives B ≥ 28 when z ≥ 3. Thus 55 = 2 × 28 − 1 is the minimum for this choice. The second panel is a deliberate negative test for minimality.

## How far does the result extend?

| Allowed ballots, always including the target | Possible finite minima |
|---|---|
| Six baseline types, no extra | 67 |
| Six baseline types and one eligible extra | Odd numbers 3–55, plus 59 |
| Any set of strict rankings on seven candidates | Odd numbers 3–55, plus 59 and 67 |

**COMPUTATIONAL · exact finite checks.** For the second row, a Python search and a separate C++17 search agreed on every extra ranking. A third check recomputes the winning cost, nearest rival, number of nearest rivals and lower bounds from the certificates. The [independent boundary check](s7_boundary.py) can rule out 57 without either search. The [argument for arbitrary sets](S7-Proof.md#4-allow-any-set-of-non-target-rankings) uses a reduction to a smaller family. Exactly 1,280 allowed sets per fixed target require 59 votes, and two require 67.

These results concern seven candidates with deficit one and a strict win. They do not settle a general rule for other candidate counts or deficits. The checks use exact integer arithmetic. No Lean verification of this result is claimed.

## Frequency of each minimum

Each count is the number of eligible choices for the extra ranking that have the indicated minimum. Each set counts once, even if several panels attain its minimum.

| Votes | Count | Votes | Count | Votes | Count |
|---:|---:|---:|---:|---:|---:|
| 3 | 6 | 23 | 422 | 43 | 32 |
| 5 | 14 | 25 | 314 | 45 | 27 |
| 7 | 34 | 27 | 262 | 47 | 19 |
| 9 | 130 | 29 | 224 | 49 | 20 |
| 11 | 327 | 31 | 184 | 51 | 4 |
| 13 | 384 | 33 | 118 | 53 | 14 |
| 15 | 533 | 35 | 113 | 55 | 7 |
| 17 | 603 | 37 | 79 | **57** | **0** |
| 19 | 555 | 39 | 40 | 59 | 9 |
| 21 | 502 | 41 | 56 | Total | 5,032 |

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

## What a winning profile must satisfy

For each of the seven non-target types u let x(u) be its nonnegative integer count. Write B for the sum of those counts. The panel must have B − 1 target votes, giving 2B − 1 votes in total. Require B ≥ 1.

Write I(t) for the set of pairs reversed by t compared with s. For each rival t test the following using integer arithmetic. The backslash denotes set difference.

```text
gap(t) = cost(t) - cost(s)
       = 2 * sum_u (x(u) * |I(t) \ I(u)|) - |I(t)|
       > 0
```

Each pair reversed by t contributes the number of voters preserving that pair less the number reversing it. A zero gap defeats uniqueness.

A proof of minimality must also rule out every vector of total B − 1 for that **same** v. Adding one target together with any allowed non-target never reduces a gap, so any smaller feasible vector could be padded to that budget.

## Two starting examples

1. **67 ballots before adding v.** With only W and s allowed, take the counts in the table and 33 target votes. The minimum gap is 2. For i from 1 through 6, move the first i letters of s to the end without changing either block internally. This rival reverses i(7 − i) pairs. Only the i-th type earns any credit, exactly one unit per copy, so twice its count must exceed i(7 − i). This proves all six lower bounds and hence minimality.
2. **3 ballots after adding v = BACDEFG.** This ranking is the reverse of GFEDCAB. One of each plus s leaves margin 1 on every target pair. The minimum gap is 1. A single non-target elects itself.

## Replay the checks

[Download the complete audit ZIP](https://github.com/rbajaj5/kemeny-dp-posets/raw/refs/heads/main/echo-review/Kemeny-S7-Audit.zip) · [Recorded output](s7_output.txt) · [Original assignment](https://github.com/rbajaj5/kemeny-dp-posets/blob/8d501f10afca325ab73ae341e34d037bb655d34e/echo-review/Kemeny-S7-Task.md)

Use Python 3.10+ with no extra packages. Run these commands from the extracted folder or from `echo-review` in the repository. They can run offline. No administrator access is needed.

```sh
python3 s7_boundary.py
python3 s7_verify.py
python3 s7_replay.py --cpp
```

The first command checks the missing size independently. The second verifies all certificates without running a search. The third includes the original controls, adversarial tests, boundary check, full regeneration and comparison with a separate C++17 implementation. Omit `--cpp` to use just Python. The recorded run used Python 3.12.16 and GCC 14.2.0 on Linux.

| Check | What it can catch |
|---|---|
| [Starter](s7_controls.py) | Incorrect scores for the two original controls, tested against all 5,039 rivals per panel |
| [Adversarial profiles](s7_tests.py) | A 65-vote panel passes all adjacent swaps yet ties BCDEFGA at 660. A 57-vote winning panel fails the minimum test. Fourteen altered certificate rows, a duplicate and an incomplete census must be rejected. |
| [Subset dynamic program](s7_oracle.py) | Wrong nearest rivals and ties. Direct scoring by adjacent swaps agrees on all 5,040 rankings for each of 17 fixed and 64 seeded panels. |
| [Certificate checker](s7_verify.py) | A missing extra type, illegal multiplicities, repeated cuts within a rival family or any extra count at which a smaller panel has not been ruled out |
| [Python search](s7_solve.py) and [C++ search](s7_independent.cpp) | Search-specific errors. The two implementations group the problem differently and agree on all 5,032 minima. |
| [Boundary proof](S7-Proof.md#3-a-short-exclusion-check-independent-of-the-census) | Only 20 two-agreement and 49 three-agreement extras need explicit profiles. Each of the 4,963 remaining extras preserves a superset of one checked triple’s agreements. |

**Read a certificate.** In the [full CSV](s7_certificates.csv), `v` is the extra ranking. The first six non-target counts follow the table above and `xv` counts v. The column `rival` gives the alphabetically first closest rival. The field `nearest_count` counts all closest rivals. Each of `lower1` and `lower2` lists a family of rivals. A blank second field means the first family suffices. See the [lower-bound calculation](S7-Proof.md#2-lower-bounds-a-reader-can-check-by-hand).

## What Maria and Echo can independently check

The [original question](https://github.com/rbajaj5/kemeny-dp-posets/blob/8d501f10afca325ab73ae341e34d037bb655d34e/echo-review/Kemeny-S7-Task.md) asked for examples at every odd size from 3 through 59. The revised task is to challenge the exclusion of 57. A winning 57-ballot profile would need a proof that **no** 55-ballot profile wins on the same allowed set. Alternatively, review the two-family certificates, independently verify the reduction to arbitrary sets or formalize a step in Lean. Please report the exact input, method and version with any discrepancy.

**Credit.** The underlying [Kemeny DP Posets project](https://github.com/rbajaj5/kemeny-dp-posets/blob/8d501f10afca325ab73ae341e34d037bb655d34e/CITATION.cff) is by Ravi Andrew Bajaj and Alexander Burns. OpenAI Codex assisted with this computational investigation. Maria Smith and Echo are invited reviewers. Any contributions used will be credited separately with a versioned reference and agreed wording.
