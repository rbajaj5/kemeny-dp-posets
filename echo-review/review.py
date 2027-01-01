"""Reproduce the public Echo inventory, trace counts, receipt comparison and shell control."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from difflib import unified_diff
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import subprocess
import tempfile
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ECHO = "8b5513da7c4e82c3a5d965b3eaa808cbfec6f6a4"
ERNOS = "610bc182102888925c2810973fb6fa860e450475"
RCM = "9c71540abe07ff6f9e0857329d8b328b4bfcaedff35f0dae5fbb956a4b011e93"
RECEIPT = "934585fa5481dd3cfad6526a6cf09cccc30b98fa74fa32ba83d01f4117a04dd6"
TRACE = "502750e92e867f14f7e05faf11a67c1be8705f0184c5d25e429c5903b6f2e8d8"
INPUTS = [
    ("25814255", "03_ResidualClauseMerging.lean", RCM, 137636),
    ("25814255", "04_ResidualClauseMerging.receipt.json", RECEIPT, 104291),
    ("25848114", "06_PolySatElim.trace.json", TRACE, 26319208),
]


def verify(data, digest, label):
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Wrong SHA-256 for {label}")
    return data


def git(directory, *args):
    return subprocess.check_output(["git", "-C", str(directory), *args]).decode()


def download(root):
    """Fetch data into a disposable directory. Do not check out or run upstream code."""
    paths = []
    for name, revision in (("Echo", ECHO), ("Ernos-Programming-Language", ERNOS)):
        repo = root / name
        git(root, "init", "--bare", "-q", name)
        git(repo, "fetch", "-q", "--depth=1", "--no-tags",
            f"https://github.com/MettaMazza/{name}.git", revision)
        paths.append(repo)
    for record, filename, digest, size in INPUTS:
        url = f"https://zenodo.org/records/{record}/files/{filename}?download=1"
        with urlopen(url, timeout=180) as response:
            data = verify(response.read(size + 1), digest, filename)
        path = root / filename
        path.write_bytes(data)
        paths.append(path)
    return paths


def inventory(directory, revision):
    files = git(directory, "ls-tree", "-rz", "--name-only", revision).rstrip("\0").split("\0")
    groups = ("app/", "engine/", "tests/", "tools/", "docs/") if revision == ECHO else ()
    for prefix in ("", *groups):
        group = [p for p in files if p.startswith(prefix)]
        print(prefix or revision, len(group), "tracked files,",
              sum(p.endswith(".ep") for p in group), "Ernos files")
    return files


def compare_receipt(receipt, names):
    if receipt["source_sha256"] != RCM:
        raise ValueError("Source and receipt disagree")
    published = Counter(receipt["theorems"])
    compiled = Counter(names.read_text(encoding="utf-8").splitlines())
    omitted = Counter({"SFT.EchoContributions.ResidualClauseMerging.cplxDeclaredSize": 1})
    if compiled + omitted != published:
        raise ValueError("Unexpected declaration mismatch")
    print("theorem names", published.total(), "in receipt,", compiled.total(), "in focused build")
    print("Only cplxDeclaredSize omitted")
    print("receipt human_theorem_count", receipt["human_theorem_count"])


def trace_counts(records):
    calls = [r for r in records if r["kind"] == "tool_call"]
    replies = [r for r in records if r["kind"] == "tool_result"]
    results = {r["call_id"]: r for r in replies}
    ids = {r["call_id"] for r in calls}
    if len(results) != len(replies) or len(ids) != len(calls) or not results.keys() <= ids:
        raise ValueError("Duplicate call IDs or orphan tool results")
    print("calls", len(calls), "results", len(results))
    for name in ("ResidualClauseMerging", "PolySatElim"):
        counts = Counter()
        verified = Counter()
        for call in calls:
            if call.get("name") != "sft_lean_prove":
                continue
            arg = json.loads(call["arguments"])
            if arg.get("name") != name or arg.get("operation") != "verify":
                continue
            reply = results.get(call["call_id"])
            if reply is None:
                counts["missing"] += 1
                continue
            data = json.loads(reply["result_excerpt"])
            status = data["status"]
            counts[status] += 1
            if status == "blocked-sft-caveat-sabotage":
                print(name, call["sequence"], "->", reply["sequence"], data["stage"], data["category"])
            if status == "verified":
                verified[data["source_sha256"]] += 1
        print(name, counts.total(), dict(sorted(counts.items())))
        print("distinct verified source hashes", len(verified))
        if name == "ResidualClauseMerging":
            print("matches to published residual source", verified[RCM])


def shell_control(ernos):
    # Verify the two relevant lines, then run only a local synthetic example.
    lines = git(ernos, "show", ERNOS + ":bootstrap/verify.sh").splitlines()
    if ("set -uo pipefail" not in lines or
            lines[-2] != 'bash tests/run_epc_parity.sh | grep -E "epc parity|rejection"'):
        raise ValueError("Unexpected parity wrapper")
    for fix in ("", " || exit 1"):
        script = """set -uo pipefail
( echo 'epc parity: PASS 0/1 runnable'; exit 1 ) | grep -E 'epc parity|rejection'""" + fix + "\necho OK"
        proc = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
        print("shell control", repr(fix), "status", proc.returncode, "printed OK", proc.stdout.endswith("OK\n"))


def check(echo, ernos, source, receipt, trace, names):
    efiles = inventory(echo, ECHO)
    print("verify_sft_proof.py in Echo:", [p for p in efiles if Path(p).name == "verify_sft_proof.py"])
    inventory(ernos, ERNOS)
    lang = json.loads(git(ernos, "show", ERNOS + ":i18n/languages.json"))["languages"]
    print("languages", len(lang), "rules", sum(len(k["rules"]) for k in lang))
    verify(source.read_bytes(), RCM, source)
    compare_receipt(json.loads(verify(receipt.read_bytes(), RECEIPT, receipt)), names)
    trace_counts(json.loads(verify(trace.read_bytes(), TRACE, trace))["records"])
    shell_control(ernos)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="get public inputs in a temporary folder")
    parser.add_argument("--names", type=Path, default=HERE / "rcmnames.log", help="Lean name list")
    parser.add_argument("paths", type=Path, nargs="*", help="Echo Ernos source receipt trace [names]")
    args = parser.parse_args()
    if (args.download and args.paths) or (not args.download and len(args.paths) not in (5, 6)):
        parser.error("supply --download or Echo Ernos source receipt trace [names]")
    with tempfile.TemporaryDirectory() as tmp:
        paths = download(Path(tmp)) if args.download else args.paths
        names = paths[5] if len(paths) == 6 else args.names
        output = StringIO()
        with redirect_stdout(output):
            check(*paths[:5], names)
        actual = output.getvalue()
        print(actual, end="")
        expected = (HERE / "review-output.txt").read_text(encoding="utf-8")
        if actual != expected:
            raise SystemExit("".join(unified_diff(expected.splitlines(True), actual.splitlines(True),
                                                 "review-output.txt", "observed")))


if __name__ == "__main__":
    main()
