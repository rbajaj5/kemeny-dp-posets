# How to read Echo’s progress log

**1 January 2027** · [Echo architecture and system review](README.md) · [Check the data](#reproduce-the-check) · [Recorded output](progress-output.txt) · [Lean replay](SaturationAccountingV2-replay.md)

**One status field covers several kinds of work.** Echo sends both Lean code and manuscript text to the same verification tool. In two v0.5.0 submissions, the Lean code stayed byte-for-byte identical while the result changed from a manuscript rejection to a verified result. Counting every rejection as a failed proof would misrepresent Echo’s work.

## What the forecast assumes

In the excerpt of Maria Smith’s post shared for this review, she reports asking Gemini to estimate the time remaining from Echo’s development logs. Gemini estimated **one to three days or longer** of continuous autonomous work, conditional on the informal argument translating cleanly into Lean. That condition matters. Even a good estimate of the time to formalize a correct argument tells us little about the probability that the argument is correct.

The excerpt is the source of the forecast. The checks below use the authors’ public v0.5.0 files. They do not assume that Gemini saw the same log or that the timestamps represent uninterrupted autonomous work.

## Two observations from the public record

The first three times below are when the tool returned its results. The last time comes from the saved receipt’s `verified_utc` field.

| Time on 1 January, UTC | Record | What it shows |
|---|---|---|
| 16:59:28 | Result `13966441` | The tool cited paragraph length and the presentation of formal statements. |
| 17:10:07 | Result `13982784` | The tool verified a 72-theorem draft. Compared with the preceding row, only `paper_markdown` differed. Both carried the same 25,334 bytes of Lean code. |
| 17:51:06 | Result `14038324` | A verification run with saving disabled reported 74 theorems. Its source hash and all 74 names match the release. |
| 18:09:29 | Saved receipt | The receipt records the same source hash and theorem names, now with both `saved` and `paper_verified` true. |

**The 72-theorem comparison isolates a difference in the submitted material.** We can see what changed in the requests. The archive does not expose every part of the verifier’s internal state. The later 74-theorem release has a different source hash.

**The 74-theorem comparison separates two milestones by 18 minutes and 23 seconds.** This is elapsed time between recorded events. It does not measure time spent editing, the length of a proof search or the expected duration of a future release. The final verification request has no paired result in the exported trace. The saved receipt is separate evidence.

Of the nine direct verification requests for this module, three returned `verified`, three cited manuscript requirements, two returned `compile-error` and one had no recorded response. These are related revisions of one project. A success rate calculated from these counts would be a poor forecast for a new theorem.

## How to report progress

For each release, report the first verification of the exact published source, the saved manuscript receipt and an independent clean replay as three separate events. Preserve the source hash and separate the tool’s manuscript diagnostics from Lean’s output. This gives a reader a way to tell which milestone changed, even when several submissions use identical code.

Our [independent Lean replay](SaturationAccountingV2-replay.md) confirmed zero axiom dependencies for all 74 released theorems. The pinned tree needed an archived copy of `NatPrelude.lean`. Both local builds exported identical theorem data, though their compiled module hashes differed from the receipt. This addendum makes no assessment of completeness, runtime or a resolution date.

## Reproduce the check

[Python script](check_progress.py) · [Recorded output](progress-output.txt) · [Public trace][trace] · [Git receipt][receipt] · [Zenodo release][zenodo]

From the root of this repository, run the following command with Python 3.10 or newer. It downloads about 10 MB from the pinned GitHub revision and needs no extra packages. It reads the upstream files as data. It never executes the downloaded Lean source or starts Echo.

```sh
python3 echo-review/check_progress.py --download
```

The last line should read

```text
PASS | 9 requests | 3 verified | 3 manuscript rejections | 2 compile errors | 1 unmatched
```

The [complete output](progress-output.txt) lists every request and result ID. The script checks file hashes, joins requests to responses by call ID and selects only `sft_lean_prove` calls with `operation = verify` and `name = SaturationAccountingV2`. It checks the manuscript diagnostics before classifying rejections. It compares the two draft submissions field by field and uses the two `verified_utc` timestamps to compute the release interval. A failed check exits with a nonzero status.

**Why the trace has two hashes.** GitHub stores a compressed file containing compact JSON. The script checks the compressed and decompressed bytes separately. Writing the same 4,915 records and their metadata as UTF-8 JSON with two-space indentation, the original key order, unescaped Unicode and a final newline reproduces the receipt’s `trace_sha256`. No record needs editing.

### Offline and Zenodo checks

If you already have a Git repository containing [the pinned SFT revision][revision], use `--repo` instead of `--download`. The checkout can be on any branch. To repeat the comparison with the [Zenodo receipt][zenreceipt], add `--zenodo` with the path to the original downloaded JSON file. Replace the example paths with your own.

```sh
python3 echo-review/check_progress.py --repo /path/to/SFT-v4-LEAN-VERIFIED \
  --zenodo /path/to/04_SaturationAccountingV2.receipt.json
```

The optional comparison checks the Zenodo file’s own SHA-256 and eleven shared fields. The two receipts agree on the module, verification time, status, save flag, manuscript flag, zero-axiom flag, source hash, theorem count, theorem names, trace record count and trace hash. The separate [Lean replay](SaturationAccountingV2-replay.md) checks axiom dependencies independently.

[trace]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/eae8e718f79cf42e17ba4e24a228b778855391aa/papers/echo-contributions/SaturationAccountingV2.trace.json.gz
[receipt]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/eae8e718f79cf42e17ba4e24a228b778855391aa/model/SFT/EchoContributions/SaturationAccountingV2.receipt.json
[revision]: https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/tree/eae8e718f79cf42e17ba4e24a228b778855391aa
[zenodo]: https://zenodo.org/records/25874030
[zenreceipt]: https://zenodo.org/records/25874030/files/04_SaturationAccountingV2.receipt.json?download=1
