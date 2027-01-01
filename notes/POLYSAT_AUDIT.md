# What does a linear number of elimination rounds buy?

**A Kemeny stress test for [PolySatElim v0.3.0](https://zenodo.org/records/25848114)**
[Zero-axiom Lean proof](../lean/polysat/Counterexample.lean) · [How to audit](#auditing-the-general-theorem) · [Python replay](../scripts/run_polysat_audit.py) · [Exact counts](../results/polysat_audit.json) · [Lean replay](../lean/polysat/replay.py) · [Lean output](../results/polysat_lean.txt)

The same 54 clauses in two different orders gave the same correct
answer. In one order the largest list had **54 clauses**. In the other
it had **262,144 distinct clauses**, containing 4,718,592 literals. Both
runs took exactly 124 rounds. Each variable occurred at most three
times in the input.

**Conclusion.** The missing resource bound would have to control the
whole run by a fixed polynomial in the *original* input size. For the
released list procedure even its own counter, `sweepFuel`, violates such a
bound. We prove this below for a family of voting questions. The result
leaves the release's correctness theorem intact and settles neither
direction of P versus NP.

**Follow-up.** A [separate zero-axiom audit of ResidualClauseMerging](RESIDUAL_CLAUSE_AUDIT.md)
examines the trace, certificate checker and quadratic fuel bound. Its
two-clause example is independent of the exponential family below.

## What the source actually proves

The [December 31, 2026 deposit](https://doi.org/10.5281/zenodo.25848114)
lists Maria Smith as creator and credits Echo Ernos Smith for the Lean
work and manuscript. This audit concerns only that version. Its section
*Running-Time Envelope and Honest Scope* explicitly limits the general
complexity statement to iteration of a bound. A prediction about P versus
NP is separate from the deposited theorems.

Write $`S`$ for the literal count with multiplicity and $`M`$ for the
number of clauses, including empty ones. Each row refers to the
[pinned source](https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/PolySatElim.lean).

| Declaration | Scope |
|---|---|
| `decide_iff` (1159) | The Boolean result is true iff some assignment satisfies the input. |
| `varList_len` (1449) | The initial literal pool supplies exactly $`S_0`$ rounds. A variable can appear repeatedly. |
| `elimVar_fsize_le`, `elimVar_len_le` (1423–1446) | One round outputs at most $`S+1+(SM+S)M`$ literals and $`M+M^2`$ clauses in terms of the **current** input. |
| `elimAll_env_bound`, `polyDecide_size_bound` (1501–1530) | An iterated upper bound controls intermediate lists. The latter theorem concerns the final literal count, which `finalAllEmpty` already implies is zero. |
| `roundFuel`, `sweepFuel`, `sweepFuel_bound` (1461–1478, 1601) | Sum $`M+S+1`$ over round **inputs**. Bound the sum using the final iterated envelope. |

There are two separate checks to make.

1. **Growth.** The clause envelope obeys $`U_{t+1}=U_t+U_t^2`$.
   For $`U_0\ge2`$ this gives $`U_t\ge U_0^{2^t}`$. A loose upper
   bound alone says little about actual growth. The family below
   gives an exact lower bound on the actual lists. It also rules out
   the manuscript's informal bounded-occurrence shortcut if the
   hypothesis restricts only the initial occurrences. Controlling
   occurrences throughout the run would be a different hypothesis.
2. **Execution cost.** The counter charges the input to each round once.
   It has no individual charges for repeated filters, pair formation,
   literal copying or the final scan. For example, $`q`$ copies of
   $`(x\lor a)`$ and $`q`$ copies of $`(\neg x\lor b)`$ cost $`6q+1`$
   in that round and produce $`q^2`$ list entries. A machine-time claim
   would need a justified relation to the implementation and input
   encoding. The counter is an exact mathematical quantity in this audit.

The code at lines 392–401 excludes a parent containing both signs of the
**pivot**. It still emits $`(a\lor\neg a)`$ from $`(x\lor a)`$ and
$`(\neg x\lor\neg a)`$. It preserves repeated clauses and literals.
The main example below needs neither tautologies nor duplicate clauses.

## From ballots to a small formula

View one added ballot as one added row in a database. With identical
rows allowed, a profile records the **multiplicity** of each ranking.
Increasing one multiplicity by one moves up a single edge in the
[Hasse diagram](HASSE_PATHS.md). The rank is the total number of ballots.
This is the add/remove adjacency used in differential privacy. Here we
use only the adjacency relation and make no privacy claim.

Start at rank two with two identical rankings on $`k+1`$ candidates.
Move up two edges by adding two arbitrary ballots. For the $`i`$th adjacent
pair of the original ranking, let
$`a_i,b_i`$ say whether the first and second added ballots reverse that
pair. By the [common reversal criterion](UNANIMOUS_PATHS.md) the original
ranking ties exactly when

```math
F_k(a,b)=\bigvee_{i=1}^k(a_i\land b_i).
```

Every bit pattern occurs. Orienting the edges of a path can never
make a directed cycle, so a topological ordering realizes the choices
on each ballot. Different patterns need not have equal probability.

**Example.** For ABC, a tie means the two ballots both reverse AB
or both reverse BC. Distributing the disjunction gives four clauses

```math
(a_1\lor a_2)(a_1\lor b_2)(b_1\lor a_2)(b_1\lor b_2).
```

Here juxtaposition means conjunction. We can encode the same test more
compactly in general. Use a selector $`x_i`$ for a common reversal and
a continuation $`y_i`$ to pass the choice to the next pair. Write the
following $`k`$ clauses in increasing order of $`i`$, omitting the first
literal at $`i=1`$ and the last at $`i=k`$.

```math
(\neg y_{i-1}\lor x_i\lor y_i)
```

Then append, in order for each $`i`$,

```math
(\neg x_i\lor a_i),\qquad(\neg x_i\lor b_i).
```

If all selectors are false, the chain forces all continuations true
and fails at its final clause. Any common reversal at position $`i`$
allows just $`x_i`$ to be true, with the continuations true exactly
before $`i`$. Thus existentially eliminating the auxiliaries leaves
exactly $`F_k`$. The unpinned input asks whether a tie is possible.
Appending unit clauses for the ballot bits tests a particular pair.

## Exact growth under the released order

**Proved in Lean for the explicit lists.** For every $`k\ge1`$ this input has
$`3k`$ clauses, $`7k-2`$ literals, width at most three and at most three
occurrences per variable. After precisely $`3k-2`$ rounds it contains
exactly $`2^k`$ distinct clauses of width $`k`$.

**Proof.** Each $`x_i`$ occurs three times, each $`y_i`$ twice and
each ballot bit once. The initial chain in the flattened literal pool
gives the pivot sequence
$`x_1,y_1,y_1,x_2,y_2,y_2,\ldots,x_k`$. A repeated pivot still incurs
a charge. Before $`x_i`$, each active clause has one choice from each
earlier pair, then $`x_i`$, then $`y_i`$ if present. This holds for the
first clause. Resolving on $`x_i`$ against its two implications appends
one of $`a_i,b_i`$ to each choice. Resolving on $`y_i`$ joins these
clauses to the next chain clause. Its repeated elimination changes
nothing. This proves the invariant, including the order of the choices.
At $`x_k`$ the final two-way split leaves precisely the Cartesian product

```math
\left\{(z_1\lor\cdots\lor z_k)\ \middle|\ z_i\in\{a_i,b_i\}\right\}.
```

The next round alone costs $`(k+1)2^k+1`$. This is superpolynomial
even if variable identifiers use $`O(\log k)`$ bits and the entire
input uses $`O(k\log k)`$ bits. Appending ballot units last preserves
all these clauses at that cut, plus the units, for both a yes and a no
instance. The tests use two reverse ballots and, separately, a reverse
ballot followed by the original ranking.

**Why simplification at that cut cannot suffice.** Consider the $`2^k`$
false inputs with exactly one true bit in each pair. The coordinatewise
OR of any two different such inputs satisfies $`F_k`$. Assignments
falsifying one clause form a subcube closed under coordinatewise OR,
even with negative literals. Hence each clause of any equivalent CNF on
the ballot bits alone can exclude at most one of these false inputs.
The displayed product has the minimum possible clause count. This
argument requires exact projection onto those bits. It does not apply
to auxiliary representations, a decision-only output or other orders.

## Matched control and exact charges

Move the $`2k`$ implications ahead of the chain without changing any
literal within a clause. Each block of pivots is now $`x_i,a_i,x_i,b_i`$.
Its two resolvents disappear on the pure ballot bits before any chain
pivots occur. No round exceeds the input in clause or literal count.

| Adjacent pairs | Input clauses | Rounds | Peak with chain first | Peak with implications first | Chain-first fuel | Implications-first fuel |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 12 | 26 | 16 | 12 | 651 | 348 |
| 8 | 24 | 54 | 256 | 24 | 14,199 | 1,344 |
| 12 | 36 | 82 | 4,096 | 36 | 313,347 | 2,980 |
| 16 | 48 | 110 | 65,536 | 48 | 6,557,295 | 5,256 |
| 18 | 54 | 124 | 262,144 | 54 | 29,364,825 | 6,634 |

**Proved.** The two values of `sweepFuel` are

```math
W_{\rm chain}=(6k+4)2^k+15k^2-9k-1,\qquad
W_{\rm links}=20k^2+9k-8.
```

<details>
<summary>Derivation including every repeated pivot</summary>

Let $`B_i`$ and $`A_i`$ denote $`M+S+1`$ just before and after
eliminating $`x_i`$ for the first time. Counting the active clauses
and the remaining chain and implications gives, for $`1\le i\lt k`$,

```math
B_i=(i+2)2^{i-1}+10(k-i)+6,\qquad A_i=(i+2)2^i+10(k-i).
```

The final clause lacks a continuation, giving
$`B_k=(k+1)2^{k-1}+7`$ and $`A_k=(k+1)2^k+1`$.
Every $`B_i`$ after the first is also charged on a repeated continuation.
After the cut, the pivots $`x_1,a_1,x_1,b_1`$ charge the full list
twice, then the half-list twice, then leave an empty list. Each remaining
round costs one. With $`H=(k+1)2^{k-1}+1`$ the total is

```math
B_1+2\sum_{i=2}^k B_i+\sum_{i=1}^{k-1} A_i+2A_k+2H+4(k-1).
```

Summing the geometric terms gives $`W_{\rm chain}`$.
For the control let $`w_i`$ be the width of chain clause $`i`$, with
one literal omitted at each boundary. Its group contributes $`w_i+7`$
to $`M+S`$ before processing, $`2(w_i+1)`$ after the first pivot
and $`w_i+1`$ at each of the next two inputs. Earlier groups each
charge this untouched group four times. Adding the unit charge for
all rounds yields

```math
7k-2+\sum_{i=1}^k\big[5w_i+11+4(i-1)(w_i+7)\big]=W_{\rm links}.
```

</details>

The distinction between a particular order and the existence of a
favorable order is classical. Compare [Ordyniak, Paulusma and Szeider,
section 3, Proposition 1](https://satassociation.org/proceedings/SAT11/papers/SAT2011-page-047.pdf#page=4)
on DP-simplicial orders. Our control concerns this specific ballot
encoding. There is no claim of novelty for elimination growth or for
the general phenomenon of exponential expansion into CNF.

## Reproduce the checks

**Computational.** The standard-library Python audit compares exact list
contents at the projection, measures both clause orders and checks the
Kemeny interpretation against the existing subset solver. The largest
explicit run uses hundreds of thousands of clauses. The routine unit
tests use smaller cases. From the repository root after installation,

```bash
python -m unittest discover -s tests -v
python scripts/run_polysat_audit.py --check
```

Omit `--check` to regenerate [the counts](../results/polysat_audit.json).
The Python code groups parents once per pivot, preserving the list order
and multiplicities. Its wall time cannot stand in for Lean's. The
[profile checks](UNANIMOUS_PATHS.md#independent-checks) cover every
unordered pair of additions for two through six candidates.

### Lean 4.35.0

**Zero-axiom replay.** The [main proof](../lean/polysat/Counterexample.lean)
keeps the same hypotheses and conclusions as the
[first formalization](https://github.com/rbajaj5/kemeny-dp-posets/blob/723f9965f0fab0b03e3893265cb3bba981dded0f/lean/polysat/Counterexample.lean).
Structural inductions on lists and natural numbers replace uses of
library lemmas and tactics that introduced `propext`, `Quot.sound` or
`Classical.choice`. For example, `assoc0` proves associativity of append
by induction on the first list.

Run from the repository root with Python 3.10 or newer and Lean 4.35.0.

```bash
ELAN_TOOLCHAIN=leanprover/lean4:v4.35.0 python lean/polysat/replay.py --download
```

The [replay](../lean/polysat/replay.py) verifies the
[manifest](../lean/polysat/upstream.sha256) and source bytes, compiles in
an empty directory and imports the proof into a separate
[audit module](../lean/polysat/Audit.lean). The proof never imports the
auditor. See the [output](../results/polysat_lean.txt) for the two theorem
statements, `#print axioms` reports and declaration counts.

| What Lean checks | Scope |
|---|---|
| Kemeny proof and examples | All 186 declarations in the eight modules, including private helpers and generated declarations |
| Recovered `NatPrelude` | All 150 declarations, including 48 theorems |
| `PolySatElim` | All 108 theorem names on the Zenodo receipt, including private pattern-matching equations |

The auditor calls `Lean.collectAxioms` and fails on **any** dependency
in those checks. The [examples](../lean/polysat/Examples.lean) also
evaluate both orders for $`1\le k\le 10`$. The universal proof does
not depend on these finite evaluations.

#### Where the missing file was found

The [pinned directory](https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/tree/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions)
lacks `NatPrelude.lean`. The [Zenodo trace](https://zenodo.org/records/25848114/files/06_PolySatElim.trace.json?download=1)
contains the complete source in three tool results. Their sequence numbers
are **8573989**, **8864093** and **9245890**. Each result has a
`source_text` field and a matching embedded receipt.

[recover.py](../lean/polysat/recover.py) verifies the trace against the
digest in the [release receipt](https://zenodo.org/records/25848114/files/04_PolySatElim.receipt.json?download=1).
It then checks all three UTF-8 copies against the embedded source hash
and the [committed file](../lean/polysat/NatPrelude.lean). To check just
the recovery, without installing Lean, run

```bash
python lean/polysat/recover.py
```

The recovered file is 17,198 bytes. Its SHA-256 is
`bbf5d064757bf20da54cd5b7edc20f8d5c4ea6869f4583aa7b32077201b4a7f2`.
The compiled `NatPrelude.olean` also matches the embedded receipt.

**Attribution.** `NatPrelude.lean` is reproduced unchanged from
[PolySatElim v0.3.0](https://doi.org/10.5281/zenodo.25848114), Maria
Smith, Ernos Labs, with Lean work credited to Echo Ernos Smith.
The deposit's [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
license applies to that file. The repository's MIT license covers our code.

#### Build scope

The [original target](https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/PolySatElim.lean)
and all three of its import lines are unchanged. Its SHA-256 is
`cb524d4b833befe268de64beddd4cf38b02944e16a67a49d07b83749d2d0f2ed`.
The recovered file and all of its imports also build unchanged.

The default check uses 183 modules. In a temporary copy of
[ResidualClauseMerging.lean](https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean#L3163-L3168)
it omits one unused theorem, `cplxDeclaredSize` (lines 3163–3168), and its
import (line 2). That theorem counts a separate 256-element product.
No replacement assumption is introduced. All other lines are retained.
The counterexample uses the original implementations of `elimVar`,
`elimAll`, `varList`, `fsize` and `sweepFuel`.

**Binary comparison.** The focused build reproduced the source hash of
`PolySatElim.lean` and all 108 theorem reports. Its `PolySatElim.olean`
hash **differs** from the receipt. The recorded hash starts with
`eec23b40` and the released hash with `55798e04`. Only the recovered
`NatPrelude` is claimed to match at both source and compiled levels.

The optional `--full --jobs 1` requests all 541 modules unchanged. Our
parallel attempt stopped after compiler failures in `ElectronCountSpinGrammar`
and `GeneratorThreeCensus1`. We verified the full list of source hashes
and did not complete that build.

For offline use, replace `--download` with
`--root /path/to/model/SFT --receipt /path/to/04_PolySatElim.receipt.json`.
The checkout must be at the pinned commit. The replay supplies the
recovered file from this repository. Add `--trace /path/to/06_PolySatElim.trace.json`
to verify all three copies offline. The online command uses
[the SFT archive](https://zenodo.org/records/25265019) for 477 matching
files and downloads the remaining 63 GitHub files at the pinned commit.

#### Independent checks of the exported proofs

To repeat the extra checks, put the Lean 4.35.0 binaries on `PATH` and run

```bash
python lean/polysat/replay.py --download --external
```

The [exporter](https://github.com/leanprover/lean4export) starts at
`kemeny_counterexample`, `no_polynomial_sweep_bound` and `cut_semantics`.
Their dependencies produced 331 definitions, 291 theorems, 38 inductive
groups and **zero axiom entries**. All five checks passed on that export.
`lean4lean`, `con-leche` and `con-ron` each reported 660 declarations.
`nanoda_bin` reported 744 under its own counting convention with an
empty list of permitted axioms. `leanchecker-paranoid` reported kernel
acceptance. The [transcript](../results/polysat_lean.txt) includes the
export hash. These checks concern our three results and their dependencies.

As a negative control, a temporary private lemma using `propext` caused
the module audit to fail. Removing that lemma restored a clean audit.
The recovery script also rejected a trace shortened by one byte.

## Auditing the general theorem

Start with [Counterexample.lean](../lean/polysat/Counterexample.lean).
The only hypothesis of `KemenyAudit.kemeny_counterexample` is $`0 < k`$.
At zero the generator produces an empty list, as `cut_zero` checks.
The proof uses the same `tieCNF k false` as the finite examples. In Lean
the first pair has index zero.

| Check | Where to inspect |
|---|---|
| Does the induction start from the tested generator? | [Input.lean](../lean/polysat/Input.lean) proves `tie_eq` and the width and occurrence bounds. `pool_eq` splits the actual `varList` at the chain, keeping both copies of every continuation. |
| Are these the released resolution steps? | [Pivot.lean](../lean/polysat/Pivot.lean) expands the filters and the nested joins in `elimVar`. [Transitions.lean](../lean/polysat/Transitions.lean) proves `run_block` by induction and accounts for the idle repeated turns. |
| Is the count inflated by redundant entries? | `cut_eq_cube` is a list equality. [Basis.lean](../lean/polysat/Basis.lean) defines the product. [Cube.lean](../lean/polysat/Cube.lean) proves length, width, sorted variables, absence of duplicates and the inclusion antichain property. |
| What does the output mean? | `cut_semantics` uses the released `satAll` and `Holds`. An assignment satisfies the cut exactly when some pair has both reversal bits true. |
| Is the large list ever charged? | `fuel_lower_bound` splits `sweepFuel` at the same prefix. The nonempty suffix guarantees a charge of $`(k+1)2^k+1`$ for that list alone. |

[Growth.lean](../lean/polysat/Growth.lean) supplies the arithmetic for
`no_polynomial_sweep_bound`. For **every** natural coefficient $`C`$,
degree $`d`$ and cutoff $`N`$, there exists $`k>N`$ with

```math
C(M_0+S_0+1)^d < \mathrm{sweepFuel}(\mathrm{varList}(cs),cs),
\qquad cs=\mathrm{tieCNF}(k,\mathrm{false}).
```

**Scope.** The ballot-to-bit argument, the minimum clause count over all
equivalent projections, the variants with ballot units and the exact fuel
totals for both orders have written arguments above. The Lean theorem
covers the chain-first formula with free ballot bits and a lower bound on
the counter. It gives no machine-time bound or general SAT lower bound.
