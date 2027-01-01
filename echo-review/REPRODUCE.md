# Reproduce the Echo and ErnosPlain review

[Read the findings](README.md) · [Expected archive output](review-output.txt) · [Lean names](rcmnames.log)

## Archive check

Use Python 3.10+, Git, Bash and grep. From the directory containing `review.py` run

```sh
python3 review.py --download
```

This fetches two pinned Git commits into temporary bare repositories and three public Zenodo files. The script verifies the file hashes and compares its entire output with `review-output.txt`. A mismatch exits with a nonzero status. The check uses the saved Lean names by default. It does not start Echo, run downloaded scripts, invoke Lean or compile the language. The [Lean instructions](#lean) explain how to rebuild the names independently.

### Local inputs

To run offline, supply repositories containing the listed commits and copies of these three files. The active branches do not matter.

- [Echo at 8b5513d](https://github.com/MettaMazza/Echo/tree/8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4)
- [Ernos at 610bc18](https://github.com/MettaMazza/Ernos-Programming-Language/tree/610bc182102888925c2810973fb6fa860e450475)
- [03_ResidualClauseMerging.lean](https://zenodo.org/records/25814255/files/03_ResidualClauseMerging.lean?download=1)
- [04_ResidualClauseMerging.receipt.json](https://zenodo.org/records/25814255/files/04_ResidualClauseMerging.receipt.json?download=1)
- [06_PolySatElim.trace.json](https://zenodo.org/records/25848114/files/06_PolySatElim.trace.json?download=1)

```sh
python3 review.py Echo Ernos-Programming-Language \
  03_ResidualClauseMerging.lean 04_ResidualClauseMerging.receipt.json \
  06_PolySatElim.trace.json rcmnames.log
```

The script joins direct tool calls to results, counts statuses and identifies two pre-tool blocks by sequence number. It does not print prompts, paper drafts or full tool payloads. The synthetic shell check replaces the parity suite with a failing stub to isolate exit-status handling.

## Lean

Use Lean 4.35.0 on PATH in a Git clone of [kemeny-dp-posets](https://github.com/rbajaj5/kemeny-dp-posets). From the repository root, replay the SAT proofs and the five external checks with

```sh
python3 lean/polysat/replay.py --download --certificate --external
```

The [full instructions](https://github.com/rbajaj5/kemeny-dp-posets/blob/main/notes/RESIDUAL_CLAUSE_AUDIT.md#reproduce-the-audit) give the scope and alternatives. To regenerate the residual theorem list and independently compare it with the receipt, run from the repository root

```sh
python3 echo-review/collect_names.py . > fresh-names.txt
python3 echo-review/review.py --download --names fresh-names.txt
```

For local sources, append the path to `model/SFT` after the dot in the first command and use the local inputs above with `fresh-names.txt` as the last file in place of `rcmnames.log`. To avoid a rebuild if a focused build is already available, copy `ResidualNames.lean` into its root and run `LEAN_PATH="$PWD" lean -j1 ResidualNames.lean > fresh-names.txt` there.

The helper pins the Git tree for `lean/polysat` at [d3b855b](https://github.com/rbajaj5/kemeny-dp-posets/tree/d3b855bd93565980a41b47103bf233eff68fb985/lean/polysat). If the proof directory changes, create a separate worktree with `git worktree add --detach ../kemeny-proof d3b855bd93565980a41b47103bf233eff68fb985` and pass `../kemeny-proof` in place of the dot. Lean checks every residual declaration for axiom dependencies and emits all theorem names including generated ones. The focused build omits `cplxDeclaredSize` and its import, so the expected comparison is 243 of 244 names. The earlier [transcript](https://github.com/rbajaj5/kemeny-dp-posets/blob/d3b855bd93565980a41b47103bf233eff68fb985/results/certificate_gap_lean.txt) records that the compiled focused PolySatElim binary differs from the release.

## Linux language check

The [reduced example](LengthControl.ep) is a standalone reduced example. It emits the two strings and, for each string, four lengths in the order utf8_length, the length of, byte_length, string_length. The expected four numbers for either row are 4, 4, 12 and 12.

In an isolated Linux scratch copy of the pinned Ernos tree, copy LengthControl.ep into the root. The tested compiler was the direct bootstrap from C. Repeat with -O0 in place of -O2 to compare.

```sh
gcc -O2 bootstrap/epc_bootstrap.c -o boot0 -lpthread
./boot0 LengthControl.ep
./LengthControl
```

Debian 13 x86-64, GCC 14.2, C.UTF-8 locale. Each compiler used GCC -O2 for the generated program. Each program ran three times. The sandbox excluded the network and host home directory. No model weights, private checker or deployment files were used. Results here do not determine behavior on a different operating system or a later compiler stage.

See [the -O0 results](length-O0.txt) and [the -O2 results](length-O2.txt).

The nine localized examples are the unmodified .ep programs in examples/multilingual. The recorded first parser diagnostic per example comes from compiling each separately with the -O2 bootstrap. This is a narrower check than the project's full multilingual comparison.

### Why a literal can differ

To instrument only the existing Linux branch of the generated reduced example, put probe.py next to LengthControl_compiled.c and run

```sh
python3 probe.py
gcc -O2 LengthDiagnostic.c -o diag -lpthread
./diag >diagnostic.txt 2>&1
```

The diagnostic preserves the original call and merely logs its return and errno. A restricted Linux environment can refuse the runtime’s self-read. A result of 1 indicates success. This check logged -1 and “Operation not permitted”. The return value is environment dependent.

### Echo's UTF-8 regression

Place the pinned Echo checkout in a subdirectory named Echo within the scratch copy of Ernos. With SQLite available, run the following steps from the Ernos root.

```sh
gcc -O0 bootstrap/epc_bootstrap.c -o epc -lpthread
./epc Echo/tests/test_v4c84_ernos_610bc18_utf8.ep
```

Here, the initial compiler generated C, then the default optimizing GCC invocation was killed under the resource limits. After confirming that the generated file existed in this clean scratch tree, I compiled it directly with the system SQLite shared library.

```sh
gcc -O0 Echo/tests/test_v4c84_ernos_610bc18_utf8_compiled.c \
    -o utf8_control -lpthread -DEP_HAS_SQLITE -l:libsqlite3.so.0
./utf8_control
```

Compare the printed verdict to echo-utf8-O0.txt. The test prints a failure marker even when the program exits with status zero. Only this single integration test ran. These results apply to this host and bootstrap, with the documented deployment changes absent.
