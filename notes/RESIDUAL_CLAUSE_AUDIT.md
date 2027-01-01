# Can the residual-clause table decide SAT on its own?

[Lean proof](../lean/polysat/CertificateGap.lean) · [Axiom audit](../lean/polysat/CertificateAudit.lean) · [Replay transcript](../results/certificate_gap_lean.txt) · [Earlier elimination audit](POLYSAT_AUDIT.md)

**Proved in Lean 4.35.0 with zero axiom dependencies.** In the pinned
[ResidualClauseMerging.lean][source], the concrete trace records exactly
how many summary clauses it received. Two equally long lists produce
identical rules, tasks, run results, certificate tables and fuel counts.
The checker can distinguish the lists because it also reads the clauses
and a candidate assignment.

## A two-clause test

Set both $x$ and $y$ to true. Each input below is unchanged by one
`pendingCanonicalize []` pass, so the example also works after an actual
merge pass at the empty assignment.

| Input | Terminal table | Fuel | Checker with this assignment | SAT |
|---|---|---:|---|---|
| $x \land y$ | `[("", ""), ("s", "s")]` | 9 | Accept | Yes |
| $x \land \neg x$ | `[("", ""), ("s", "s")]` | 9 | Reject | No |

The second input is unsatisfiable for **every** assignment. Lean establishes
this using the released `decide_iff` on that concrete input. A single
rejected assignment by itself would not establish UNSAT.

[See the two inputs and the proof of `collision`](../lean/polysat/CertificateGap.lean#L101-L120).

## What the trace contains

The [constructor][constructor] numbers the summaries starting at zero.
It encodes the index $i$ as a string of $i$ copies of `s`. For a key `k`,
the rule is `(k, [], k)`, the task is `(k, [])` and the row is `(k, k)`.
The [trace evaluator][run] runs these tasks with an empty initial table.
[`cnfRun_finished`][finished] proves that the run succeeds for every
summary list. This holds even when the input is inconsistent.

Let `observe` collect the five values above, including the result of the
actual upstream `run`. The [general theorem](../lean/polysat/CertificateGap.lean#L49-L99) is

```lean
theorem observe_eq_iff (xs ys : List Clause) :
    observe xs = observe ys ↔ listLength xs = listLength ys
```

For the forward implication, count the certificate rows. For the reverse,
induct over the two lists together. Each step emits a key based only on
the index. Equal rules and tasks give equal run results and fuel by
substitution. The [consequences](../lean/polysat/CertificateGap.lean#L121-L154)
have no time restriction.

- `no_trace_decider` and `no_certificate_decider` rule out a correct SAT
  verdict computed solely from the tuple or solely from the table.
- `no_trace_selector` rules out always choosing one successful candidate
  from the tuple, even if the checker subsequently gets the clauses.
  The one-clause inputs $x$ and $\neg x$ are both satisfiable and give
  the same tuple, but they have no common model.

The tuple excludes the clause registry. The registry stores the actual
clauses. A procedure that consults it, inspects the original formula,
or changes what the trace encodes falls outside these impossibility results.
A decision procedure need not produce a witness.

## What the checker proves

The [row checker][checker] uses `decodeSummary cs` to recover each clause.
`cnfDecodeA b` returns the supplied `b` for every key. The resulting
[transport theorem][transport] has a precise interpretation. With no
prefixes, [the Lean proof](../lean/polysat/CertificateGap.lean#L15-L47)
gives both statements below.

```lean
cnfCertificate_check cs b = true ↔ satAll b cs
polyDecide cs = true ↔ ∃ b, cnfCertificate_check cs b = true
```

The second line combines the checker theorem with
[`PolySatElim.decide_iff`][decide]. The existential on the right is a
proposition. The Boolean procedure on the left uses the separate
elimination algorithm. Logical equivalence does not transfer the cost
of one computation to the other.

**Where does satisfaction enter the trace argument?** In the forward
direction of [`cnfConstructor_transport`][proof], the hypothesis `hall`
already says that `b` satisfies every input clause. The proof derives
`hcan` for the summaries and passes it to `cnfRulesOf_decoded` to justify
the local rules. This proves preservation of a given model. A successful
run by itself supplies no such hypothesis.

**Why the prefix hypothesis matters.** The theorem `compatible_iff`
quantifies over candidates extending every supplied prefix on both sides.
For $x \land \neg x$, a prefix setting $x$ true leaves just $\neg x$.
A candidate setting $x$ false passes that residual check, but violates
the prefix. [`incompatible_prefix`](../lean/polysat/CertificateGap.lean#L155-L165)
formalizes all three facts. The released theorem requires compatibility
and handles this example correctly.

## What the quadratic bound counts

Let $F(n)$ be the `cnfFuel` count for $n$ summary clauses. Each task
costs $2+n$ units plus the number of rows already in the table.
The first task sees zero rows, the second sees one, and the last sees
$n-1$. The [Lean proof of `cnfFuel_exact`](../lean/polysat/CertificateGap.lean#L166-L206)
adds those row counts using $T(0)=0$ and $T(n+1)=n+T(n)$. Summing gives

```math
F(n)=n(2+n)+\sum_{i=0}^{n-1}i=\frac{3n(n+1)}{2}.
```

**Two clauses cost 9 units.** The first task costs 4 and the second
costs 5. The [source comment][comment] gives 8 because it leaves out
the table charge in [`runFuel`][fuel]. The [proved upper bound][bound]
gives 12 and remains valid. More generally, `fuel_bounds` proves
$n(2+n) < F(n) \le 2n+2n^2$ whenever $n\ge 2$.

**Source audit.** The constructor supplies empty dependency lists, so
`inputs` performs no dependency lookups on these tasks. The evaluator
still appends rows. The counter charges for the growing table and counts
one unit per scanned rule, without a separate charge for string comparison,
construction of the rules and tasks, candidate selection or the row checks.
[Prefix normalization][prefixes] has a separate cost bound in terms of
the number of supplied prefixes and the input clause count. It also
bounds the summary count by the original clause count.

**Open for a proposed replacement.** Which additional data does the
decision procedure use to distinguish the two inputs? To establish an
end-to-end bound, both the arbitrary-CNF verdict theorem and the resource
theorem would have to cover that same computation from encoded input to
answer. These results make no claim about other compressed representations,
unreleased work or P versus NP.

## Reproduce the audit

This checks the module in [the pinned source tree][source] used by the
[PolySatElim v0.3.0 deposit][deposit] from Maria Smith and Echo Ernos Smith.
The scope is that snapshot. No identity with earlier releases is assumed.

With Python 3.10+ and the Lean 4.35.0 binaries on `PATH`, run from the
repository root

```sh
python3 lean/polysat/replay.py --download --certificate --external
```

Omit `--external` to use Lean alone. The [replay](../lean/polysat/replay.py)
also accepts [local pinned inputs](POLYSAT_AUDIT.md#build-scope).
It verifies 541 source hashes and rebuilds the 183-module dependency
set used by the earlier audit. In a temporary copy it omits only import
line 2 and the unrelated 256-element census `cplxDeclaredSize` at lines
3163–3168 of [the source][source]. Both file hashes appear in the
[transcript](../results/certificate_gap_lean.txt). No axiom replaces the
omitted theorem. The full 541-module build is outside this verification.
The focused `PolySatElim.olean` differs from the release binary.

- Lean checks all 488 declarations in the focused residual module and
  all 35 in `CertificateGap`, including private and generated declarations.
  It also prints the 14 public theorem statements and their axiom reports.
- The export of those 14 roots and their dependencies contains 543
  definitions, 331 theorems, 51 inductive groups and zero axiom entries.
  `lean4lean`, `leanchecker-paranoid`, `con-leche`, `con-ron` and
  `nanoda_bin` all accepted it.
- As a negative control, adding an unrelated private theorem invoking
  `propext` to a temporary copy caused the declaration audit to fail.

[source]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean
[constructor]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean#L2571-L2592
[run]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/Computation/DynamicProgrammingTrace.lean#L14-L46
[finished]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean#L2888-L2897
[proof]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean#L2914-L2961
[checker]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean#L3195-L3222
[transport]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean#L3280-L3327
[decide]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/PolySatElim.lean#L1157-L1161
[comment]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean#L2963-L2976
[fuel]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean#L3059-L3069
[bound]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean#L3131-L3149
[prefixes]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/b3c5654184a15cd1985ed828943a3778516404e8/model/SFT/EchoContributions/ResidualClauseMerging.lean#L808-L827
[deposit]: https://zenodo.org/records/25848114
