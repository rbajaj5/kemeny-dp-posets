# Inside Echo’s research agent

[Echo][echo] is a research agent built by Maria Smith and Ernos Labs, written primarily in [ErnosPlain][ernos]. How does it pick up a research task after changing its own code?

**[Read the 12-page system review](Echo-System-Review.pdf)** · **[Download the interactive source atlas (ZIP)](https://github.com/rbajaj5/kemeny-dp-posets/raw/refs/heads/main/echo-review/Echo-Source-Atlas.zip)**

Unzip the download and open `Echo-Source-Atlas.html` in a browser. Choose **Autonomy** to find the code that starts the next turn, or **Resumption** to see how work restarts. Search and filtering work offline across 2,536 files and 5,747 Ernos definitions. Source links open the reviewed revisions on GitHub. [View the atlas source](Echo-Source-Atlas.html).

**[How to read Echo’s progress log](Echo-Progress-Addendum.md)** · Two requests carried identical Lean code. Only the manuscript changed. See [all nine outcomes](progress-output.txt) or [run the check](Echo-Progress-Addendum.md#reproduce-the-check).

**[Kemeny result for independent review](Kemeny-S7-Task.md)** · A panel of 57 ballots can win, yet 57 is never the smallest winning size under the seven-candidate rules. See [the argument](S7-Proof.md) and [replay all 5,032 cases](Kemeny-S7-Task.md#replay-the-checks).

**[Which research question should Echo run next?](queue/README.md)** · A simulation using six public Echo timings compares FIFO, shortest-job-first, Gale–Shapley and delay-aware matching. The preferred rule changes when interrupted work can resume.

## How Echo keeps a task going

An answer can end a turn while the research task stays active. Echo saves the answer and checks whether the run still has permission to continue. If it does and all tool results are accounted for, the runtime can put the same task back in the queue without another human message.

| Inside the agent | What the code does | Report |
|---|---|---|
| [Model and tools][runner] | Builds the next request from the session history. The model chooses an action and the runtime checks permissions before dispatch. | p. 3 |
| [Autonomy][auto] and [delegation][children] | Continues a task, accepts steering and gives a subtask its own session. A child can delegate in turn. | p. 4 |
| [Memory][memory] and [handoff][handoff] | Saves notes by audience and carries recent tool results and delegation updates into a shorter context. | p. 5 |
| [Code changes][changes] and [restart][resume] | Proposes an edit against a specific source version. A separate controller can qualify and activate the build. The agent can then resume the same task. | p. 8 |
| [Training][weights] and [evaluation][evaluation] | Calls a host program for model updates. A separate lab trains and evaluates a student model. | pp. 9–10 |

**What would show that Echo improved?** The public code shows how Echo can change itself. To measure the effect, compare the old and new versions on the same unseen tasks with equal time and token budgets. Pages 11–12 cover the tests we ran and a proposed comparison.

**Review scope** · 1 January 2027 · [Echo 8b5513d][echo] · [Ernos 610bc18][ernos]. We indexed every tracked file, traced selected workflows and ran focused Linux tests. We did not run the deployed Mac system or its private model services.

---

## Case study · How Echo used Lean

Lean is one of Echo’s research tools. Pages 6–7 follow a proof request from the agent to an external verifier.

**[v0.5.0 verification log](SaturationAccountingV2-replay.md)** · Lean 4.35.0 replayed all 74 theorems in `SaturationAccountingV2`. All 74 names matched the published receipt, and each theorem had zero axiom dependencies.

The archive and language checks below concern the earlier v0.2.0 and v0.3.0 research artifacts.

[Reproduce the checks](REPRODUCE.md) · [Recorded output](review-output.txt) · [Zero-axiom Lean audit][audit] · [Download proof and language checks](Echo-Review-Checks.zip?raw=true)

**What did Echo verify?** The archived log records 124 verification requests for `ResidualClauseMerging`. The verifier accepted 18 requests across 13 distinct versions of the Lean source. Three accepted requests report the same SHA-256 digest as the published v0.2.0 source.

**What can the certificate tell us?** In the released constructor, `x ∧ y` and `x ∧ ¬x` produce the same rules, tasks, execution result, certificate table and fuel count of 9. The first formula is satisfiable and the second is inconsistent. The [Lean proof][proof] shows that the five outputs coincide exactly when the summary counts agree. The checker gets more information from the clauses and a supplied assignment. A new design that reads the registry or changes the trace could distinguish the two inputs.

**Question for a different decision procedure.** Which value first distinguishes these two formulas, and where does the procedure charge for computing it?

| Evidence | What to check |
|---|---|
| **PROVED** · [Lean transcript][transcript] | All 14 public results have zero axiom dependencies. Five external checkers accepted the exported proof. The focused build omits one unrelated census theorem and its import. |
| **COMPUTATIONAL** · [Archive replay](review.py) | The script verifies three file hashes and two Git revisions, joins calls to results and compares the receipt to a saved list of theorem names. |
| **COMPUTATIONAL** · [Language example](LengthControl.ep) | A Linux sandbox refused the runtime’s one-byte self-read for a literal. The reduced test isolates this environment-specific effect. |
| **OPEN** · [Full workflow](#1-follow-a-proof-request) | Reproducing the deployed proof workflow still requires a host-side verifier absent from this Echo snapshot. |

From the root of this repository, run the archive check with Python 3.10+, Git, Bash and grep.

```sh
python3 echo-review/review.py --download
```

This command compares the archive with saved results. [Rebuilding the Lean proof](REPRODUCE.md#lean) and [running the language tests](REPRODUCE.md#linux-language-check) are separate steps.

## Scope

The Echo snapshot postdates the December trace. The production host verifier was outside the test environment. The log records successive submissions. It cannot establish who originated each idea.

## 1. Follow a proof request

Of 2,536 tracked files in Echo, 2,077 are Ernos source files. They include 993 of the 999 files in `app/`, 1,080 under `tests/` and four in `engine/`. Test file counts say nothing about pass rates. The Ernos repository has 449 tracked files, including 282 Ernos files.

| Stage | Evidence in the pinned source |
|---|---|
| Context | The [runner][runner] assembles a request for the configured model. [Compaction][compact] shortens long values such as source listings while retaining structured tool metadata. The archive can retain more information than the model sees on its next turn. |
| Model and tools | The [generation loop][generation] records a call identifier, name and arguments. The [dispatcher][dispatcher] applies policy and observer checks before dispatching an SFT call. It [records the result][result] against the same call ID. |
| Proof checking | [The SFT adapter][adapter] separates corpus lookup from the proving lab. The latter invokes a host-side Python program, `verify_sft_proof.py`, and reads its output. That file is absent from this public Echo tree. The public tree alone cannot reproduce that host workflow. |
| Independent verification | The [Lean proof and replay][audit] test the exported mathematical claims directly. The verified result concerns the pinned concrete trace data. It places no restriction on a new representation that retains additional information. |

## 2. Evidence from the released trace

The [v0.3.0 trace][trace] contains 1,298 tool calls and 1,297 results, joined here by call ID. The counts in the table select only direct `sft_lean_prove` calls with operation `verify` and the exact module name. They span revisions and include requests stopped before compilation.

| Module | Requests | Compile errors | Axiom violations | Verified | Other results | Unmatched |
|---|---:|---:|---:|---:|---:|---:|
| ResidualClauseMerging | 124 | 77 | 6 | 18 | 23 | 0 |
| PolySatElim | 31 | 17 | 1 | 5 | 7 | 1 |

The [deposited v0.2.0 source][residual] matches the unedited input to the public audit byte for byte. All 243 theorem names in the focused build match entries in the [244-name receipt][receipt]. The sole omission is `cplxDeclaredSize`, the unrelated census theorem documented in the audit. Its import was also omitted. The paper's 206 count corresponds to the receipt's `human_theorem_count`.

**Manuscript review.** Results 10957018 and 10987129 recorded `blocked-sft-caveat-sabotage` at the pre-tool observer stage. In the second case the observer objected to a draft that explicitly listed completing the broader P versus NP program as open. It requested stronger framing. Both events concern manuscript language and occurred before Lean could judge those requests.

The pinned [observer code][observer] extracts paper text from verification calls and [maps the verdict to this status][status]. A [separate rule for final and interim replies][partial] allows accurate partial-progress reports under specified conditions. The [published paper, §8][paper] still describes the full conclusion as future work. The evidence supports a risk of editorial pressure. It gives no basis for treating the kernel-checked results as invalid or for attributing the observer's wording to Maria personally.

**OPEN · Suggested experiment.** Hold the Lean source fixed and submit a precise scope statement, an overclaim and an understatement to the editorial stage separately. Preserve the kernel outcome and editorial verdict in separate fields. That would show whether editorial review rewards accurate scope in both directions.

## 3. ErnosPlain on a concrete example

Ernos has a [Rust lexer][lexer] and a [self-hosted normalizer][normalize]. The language data contain 1,426 rules for nine languages in addition to English. The [compiler][checks] runs semantic and contract checks and its [native path][native] generates C for Clang or GCC. Echo's [build notes][build] specify local variations. I tested the public frozen C bootstrap on isolated Debian x86-64 with GCC 14.2, without the deployment-specific changes. I did not reproduce the three-stage compiler build or the full test suite.

Echo's [UTF-8 test][utf8] expects `你好世界` to have four code points and twelve bytes. In a reduced test I compared a literal to a substring containing the same twelve bytes. Both printed the identical four characters.

| Input | utf8_length | the length of | byte_length | string_length |
|---|---:|---:|---:|---:|
| Literal | 4 | **0** | 12 | 12 |
| Full substring | 4 | **4** | 12 | 12 |

I reproduced the table three times each with the bootstrap compiled at `-O0` and `-O2`. The [runtime][length] takes different paths for tracked strings and static literals. I [instrumented](probe.py) a separate copy of the generated C. The [Linux branch][probe] tried to read one byte from its own process and received [“Operation not permitted”](diagnostic.txt). The runtime then reported zero for the literal. The copied string bypassed that call. This explains the reduced result in this sandbox. The Mac branch uses a different operating-system call.

**Echo’s own regression test.** The default optimized compilation of the generated C was killed under the resource limits. I compiled the same C at `-O0` with the installed SQLite library. Echo’s test [printed four failures](echo-utf8-O0.txt) covering length parity, UTF-8 JSON, Discord chunking and the tool-schema JSON. It exited with status zero. The cause of the other three failures remains unisolated. The build here lacks Echo’s local compiler changes, so this run cannot establish how the deployed system behaves.

All nine localized shop examples encountered [parser errors](localized-examples.txt) with both Linux bootstrap builds. The documented multilingual suite exercises a later compiler stage. Given the failed runtime check on this host, these results alone cannot establish a defect in the multilingual grammar.

**Build reporting.** The [verification wrapper][wrapper] enables `pipefail`, then runs the [parity suite][parity] through a filter and prints success without checking the pipeline status. A synthetic failing suite yielded an outer exit status of 0. Adding `|| exit 1` to that pipeline propagated the failure. This demonstrates a reporting issue without assuming a real parity run failed.

[echo]: https://github.com/MettaMazza/Echo/tree/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4
[ernos]: https://github.com/MettaMazza/Ernos-Programming-Language/tree/610bc182102888925c2810973fb6fa860e450475
[audit]: https://github.com/rbajaj5/kemeny-dp-posets/blob/main/notes/RESIDUAL_CLAUSE_AUDIT.md
[runner]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/agent/runner.ep#L136-L184
[compact]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/context/compact.ep#L94-L157
[generation]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/agent/generation.ep#L331-L358
[dispatcher]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/agent/tool_dispatch.ep#L334-L381
[result]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/agent/tool_dispatch.ep#L526-L534
[adapter]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/tools/sft_tools.ep#L619-L725
[observer]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/agent/live_observer.ep#L2534-L2545
[status]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/agent/live_observer.ep#L2754-L2767
[partial]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/agent/live_observer.ep#L1085-L1087
[build]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/docs/CURRENT-BUILD.md#L106-L108
[utf8]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/tests/test_v4c84_ernos_610bc18_utf8.ep#L7-L44
[trace]: https://zenodo.org/records/25848114/files/06_PolySatElim.trace.json?download=1
[residual]: https://zenodo.org/records/25814255/files/03_ResidualClauseMerging.lean?download=1
[receipt]: https://zenodo.org/records/25814255/files/04_ResidualClauseMerging.receipt.json?download=1
[paper]: https://zenodo.org/records/25814255/files/02_ResidualClauseMerging.md?download=1
[lexer]: https://github.com/MettaMazza/Ernos-Programming-Language/blob/610bc182102888925c2810973fb6fa860e450475/src/lexer.rs#L66-L76
[normalize]: https://github.com/MettaMazza/Ernos-Programming-Language/blob/610bc182102888925c2810973fb6fa860e450475/ep_i18n.ep#L1106-L1127
[checks]: https://github.com/MettaMazza/Ernos-Programming-Language/blob/610bc182102888925c2810973fb6fa860e450475/epc.ep#L1051-L1073
[native]: https://github.com/MettaMazza/Ernos-Programming-Language/blob/610bc182102888925c2810973fb6fa860e450475/epc.ep#L1154-L1176
[length]: https://github.com/MettaMazza/Ernos-Programming-Language/blob/610bc182102888925c2810973fb6fa860e450475/runtime/ep_runtime.c#L5790-L5804
[wrapper]: https://github.com/MettaMazza/Ernos-Programming-Language/blob/610bc182102888925c2810973fb6fa860e450475/bootstrap/verify.sh#L11-L43
[parity]: https://github.com/MettaMazza/Ernos-Programming-Language/blob/610bc182102888925c2810973fb6fa860e450475/tests/run_epc_parity.sh#L97-L105
[probe]: https://github.com/MettaMazza/Ernos-Programming-Language/blob/610bc182102888925c2810973fb6fa860e450475/runtime/ep_runtime.c#L3165-L3187
[proof]: https://github.com/rbajaj5/kemeny-dp-posets/blob/d3b855bd93565980a41b47103bf233eff68fb985/lean/polysat/CertificateGap.lean#L49-L153
[transcript]: https://github.com/rbajaj5/kemeny-dp-posets/blob/d3b855bd93565980a41b47103bf233eff68fb985/results/certificate_gap_lean.txt
[auto]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/interaction/autonomy.ep#L108-L135
[children]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/jobs/delegation_run.ep#L4-L54
[memory]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/memory/scratchpad_scope.ep#L4-L15
[handoff]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/context/compact.ep#L569-L653
[changes]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/tools/rsi_request.ep#L219-L289
[resume]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/discord/rsi_followup.ep#L581-L626
[weights]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/tools/weight_rsi_tools.ep#L6-L104
[evaluation]: https://github.com/MettaMazza/Echo/blob/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4/app/unison_lab/eval.ep#L437-L458
