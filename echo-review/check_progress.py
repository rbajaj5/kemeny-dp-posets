"""Verify Echo v0.5.0 workflow metadata. No archived code is executed."""
import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256
import gzip
import json
from pathlib import Path
import subprocess
from urllib.request import urlopen

REV = "eae8e718f79cf42e17ba4e24a228b778855391aa"
RAW = f"https://raw.githubusercontent.com/MettaMazza/SFT-v4-LEAN-VERIFIED/{REV}/"
NAME = "SaturationAccountingV2"
STEM = "model/SFT/EchoContributions/" + NAME
TRACE = "papers/echo-contributions/" + NAME + ".trace.json.gz"
SOURCE_HASH = "deaaf7edf1998393e65914f24c30ba80f1028d16aa375b02c6a1c591b2ff0c17"
GIT_RECEIPT_HASH = "de7c9760efcfc5c279ebcc62381aec8a3eec0410370194735d040d1694c80b1e"
ZEN_RECEIPT_HASH = "31343c4a9fc60b703705be746bdf5ae4156ee9a0f4d8825a57490d0960379e33"
GZIP_HASH = "616c2282a106dfffb78dd28b985c0ce84c600907d11e1fdc659700c532e225ac"
COMPACT_HASH = "9dcb0caab604e1626b8ec61ffa516c33306db5e2f6fb0a5863ae0053670c7ed8"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verified(data, expected, label):
    check(sha256(data).hexdigest() == expected, f"SHA-256 mismatch for {label}")
    return data


def inputs(repo, zenodo):
    def read(path, expected):
        if repo is None:
            with urlopen(RAW + path, timeout=120) as response:
                data = response.read(11_000_000)
        else:
            data = subprocess.check_output(["git", "-C", str(repo), "show", f"{REV}:{path}"])
        return verified(data, expected, path)

    receipt = json.loads(read(STEM + ".receipt.json", GIT_RECEIPT_HASH))
    if zenodo is not None:
        other = json.loads(verified(zenodo.read_bytes(), ZEN_RECEIPT_HASH, "Zenodo receipt"))
        for key in ("module", "verified_utc", "status", "saved", "paper_verified",
                    "zero_axioms_verified", "source_sha256", "theorem_count", "theorems",
                    "trace_record_count", "trace_sha256"):
            check(receipt[key] == other[key], f"Receipt mismatch for {key}")
    read(STEM + ".lean", SOURCE_HASH)
    check(receipt["source_sha256"] == SOURCE_HASH, "Receipt points to different Lean source")
    compact = gzip.decompress(read(TRACE, GZIP_HASH))
    trace = json.loads(verified(compact, COMPACT_HASH, "compact JSON"))
    # The receipt hashes a different serialization of the same JSON document.
    pretty = (json.dumps(trace, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    verified(pretty, receipt["trace_sha256"], "JSON formatted for the receipt")
    check(trace["module"] == receipt["module"] == "SFT.EchoContributions." + NAME,
          "Unexpected module")
    check(len(trace["records"]) == trace["record_count"] == receipt["trace_record_count"] == 4915,
          "Trace record count mismatch")
    return trace["records"], receipt


def select(events):
    calls = [e for e in events if e["kind"] == "tool_call"]
    results = [e for e in events if e["kind"] == "tool_result"]
    ids = {c["call_id"] for c in calls}
    by_id = {r["call_id"]: r for r in results}
    check(len(ids) == len(calls) and len(by_id) == len(results), "Duplicate call or result ID")
    check(by_id.keys() <= ids, "Orphan result")
    rows = []
    for c in calls:
        if c["name"] != "sft_lean_prove":
            continue
        check(not c.get("payload_omitted_for_privacy"), "Omitted tool request")
        args = json.loads(c["arguments"])
        if (args.get("name"), args.get("operation")) != (NAME, "verify"):
            continue
        r = by_id.get(c["call_id"])
        if r is None:
            check(c["sequence"] == 14066435, "Unexpected unpaired request")
            rows.append((c, args, None, {"status": "unmatched"}))
            continue
        check(r["tool_name"] == c["name"] and not r.get("result_truncated")
              and not r.get("payload_omitted_for_privacy"), "Wrong or incomplete response")
        out = json.loads(r["result_excerpt"])
        if out["status"] == "rejected-sft-constraints":
            errors = out["errors"]
            check(errors and all(e.startswith(("Scientific manuscript", "paper_markdown",
                                               "missing or too-short mandatory")) for e in errors),
                  "Review the constraint diagnostics before classifying them")
        rows.append((c, args, r, out))
    return rows


def utc(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def report(rows, receipt):
    counts = Counter(out["status"] for _, _, _, out in rows)
    check(counts == {"verified": 3, "rejected-sft-constraints": 3,
                     "compile-error": 2, "unmatched": 1}, "Unexpected result counts")
    pairs = {r["sequence"]: (args, out) for _, args, r, out in rows if r}
    check(len(pairs) == 8, "Duplicate result sequence")
    a, rejected = pairs[13966441]
    b, accepted = pairs[13982784]
    check(a.keys() == b.keys() and {k for k in a if a[k] != b[k]} == {"paper_markdown"},
          "The requests differ outside the manuscript or have identical manuscripts")
    code = a["code"].encode("utf-8")
    check(len(code) == 25334 and rejected["status"] == "rejected-sft-constraints"
          and accepted["status"] == "verified" and accepted["theorem_count"] == 72,
          "Draft comparison failed")
    verified(code, accepted["source_sha256"], "72-theorem draft")
    check(accepted["source_sha256"] != SOURCE_HASH, "Draft and release unexpectedly coincide")

    request, early = pairs[14038324]
    check(early["status"] == receipt["status"] == "verified"
          and early["source_sha256"] == receipt["source_sha256"] == SOURCE_HASH,
          "Release source mismatch")
    check(request["save"] is False and early["saved"] is False
          and receipt["saved"] is True and receipt["paper_verified"] is True,
          "Unexpected save or paper status")
    check(sorted(early["theorems"]) == sorted(receipt["theorems"])
          and len(set(early["theorems"])) == len(early["theorems"]) == 74
          and early["theorem_count"] == receipt["theorem_count"] == 74,
          "Theorem inventory mismatch")
    interval = utc(receipt["verified_utc"]) - utc(early["verified_utc"])
    check(interval.total_seconds() == 1103, "Unexpected verification interval")

    print("Pinned Git revision", REV)
    print("Compact JSON SHA-256", COMPACT_HASH)
    print("Receipt-formatted JSON SHA-256", receipt["trace_sha256"])
    print("Released Lean SHA-256", SOURCE_HASH)
    print("Trace records", receipt["trace_record_count"])
    print()
    print("Call      Result    Result time (UTC)     Status                     Theorems")
    for c, _, r, out in rows:
        seq, when = (r["sequence"], r["utc"]) if r else ("-", "-")
        print(f"{c['sequence']:<9} {seq:<9} {when:<21} {out['status']:<26} {out.get('theorem_count', '-')}")
    print()
    print("Draft SHA-256", accepted["source_sha256"])
    print("13966441 and 13982784 |", len(code), "identical Lean bytes | only paper_markdown changed")
    print("Release verification", early["verified_utc"], "| saved receipt", receipt["verified_utc"])
    print("Elapsed", interval, "| 74 distinct theorem names and release source match")
    print("PASS | 9 requests | 3 verified | 3 manuscript rejections | 2 compile errors | 1 unmatched")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--download", action="store_true", help="read three pinned GitHub files")
    source.add_argument("--repo", type=Path, help="offline Git repository containing the revision")
    parser.add_argument("--zenodo", type=Path, help="also check the original Zenodo receipt")
    args = parser.parse_args()
    events, receipt = inputs(args.repo, args.zenodo)
    report(select(events), receipt)
    if args.zenodo:
        print("PASS | optional Zenodo receipt hash and 11 shared fields")


if __name__ == "__main__":
    main()
