"""Build PolySatElim and audit the Kemeny proof and optionally the certificate results.

Run with --download or provide --root and --receipt for offline use.
The default run omits one unused theorem in ResidualClauseMerging and its
import. --full builds all 541 modules untouched, requiring much more memory.
"""
import argparse
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from graphlib import TopologicalSorter
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.error import URLError
from urllib.request import urlopen
from zipfile import ZipFile

from recover import DEPOSIT, NAT_FILE, NAT_SHA256, TRACE_SHA256, fetch_trace, recover, verify

HERE = Path(__file__).resolve().parent
RECEIPT = "04_PolySatElim.receipt.json"
RECEIPT_SHA256 = "3bbea731f7bf3a68ac7fca41675c7ce8a1ed1c10a72a423438785de807169eb9"
MANIFEST_SHA256 = "1b8e36d906fadf87807256c3402c6884342eee03fccafefa3c0ed493cd9daf4f"
ARCHIVE = "https://zenodo.org/api/records/25265019/files/SFT-2781-Lean-build-sources.zip/content"
ARCHIVE_SHA256 = "072dc049376673ab61ddcee4d0109ca5c64e2da607844bef6fd305f8721d825c"
COMMIT = "b3c5654184a15cd1985ed828943a3778516404e8"
BASE = f"https://raw.githubusercontent.com/MettaMazza/SFT-v4-LEAN-VERIFIED/{COMMIT}/model/SFT"
NAT = "EchoContributions/NatPrelude.lean"
TARGET = "EchoContributions/PolySatElim.lean"
NAT_OLEAN = "987f1fdd45f4d5434bb9f30e346c9ec7c4199ad64d7bde0b6732c9753b7cc5d5"
PROOF_MODULES = ("Examples", "Basis", "Input", "Pivot", "Cube", "Transitions", "Growth", "Counterexample")
RESIDUAL = "EchoContributions/ResidualClauseMerging.lean"
CERTIFICATE_ROOTS = tuple("CertificateGap." + name for name in (
    "compatible_iff", "check_iff", "sat_iff_exists_check", "decide_iff_exists_check",
    "run_returns_certificate", "observe_eq_iff", "collision", "no_trace_decider",
    "no_certificate_decider", "no_trace_selector", "incompatible_prefix", "cnfFuel_exact",
    "fuel_bounds", "two_clause_fuel",
))


def manifest():
    data = verify((HERE / "upstream.sha256").read_bytes(), MANIFEST_SHA256, "manifest")
    return {path: digest for digest, path in (line.split() for line in data.decode().splitlines())}


def download(url, limit):
    for attempt in range(3):
        try:
            with urlopen(url, timeout=180) as response:
                return response.read(limit + 1)
        except (TimeoutError, URLError):
            if attempt == 2:
                raise


def fetch_sources(root, pins):
    """Use the 2781-source archive as a cache. Fetch only different files from GitHub."""
    archive = verify(download(ARCHIVE, 44_792_909), ARCHIVE_SHA256, "SFT archive")
    missing = []
    with ZipFile(BytesIO(archive)) as z:
        for name, digest in pins.items():
            if name == NAT:
                continue
            try:
                data = z.read("SFT/" + name)
            except KeyError:
                data = b""
            if sha256(data).hexdigest() != digest:
                missing.append(name)
                continue
            path = root / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(data)

    def fetch_one(name):
        path = root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(verify(download(f"{BASE}/{name}", 2_000_000), pins[name], name))

    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(fetch_one, missing))


def prepare(work, root, pins, full=False):
    """Copy only verified source files, excluding any precompiled .oleans."""
    graph = {}
    for name, digest in pins.items():
        source = NAT_FILE if name == NAT else root / name
        data = verify(source.read_bytes(), digest, name)
        path = "SFT/" + name
        dest = work / path
        dest.parent.mkdir(exist_ok=True, parents=True)
        if not full and name == RESIDUAL:
            # Only cplxDeclaredSize uses this unrelated eight-axis census.
            # Leave line numbers intact and never edit the checkout itself.
            lines = data.splitlines(keepends=True)
            for i in (2, *range(3163, 3169)):
                lines[i - 1] = b"\n"
            data = b"".join(lines)
        dest.write_bytes(data)
        imports = re.findall(r"^\s*(?:(?:public|private)\s+)?import\s+(SFT\.[\w.]+)",
                             data.decode("utf-8"), re.M)
        graph[path] = [s.replace(".", "/") + ".lean" for s in imports]
    needed = {}

    def visit(module):
        if module not in needed:
            needed[module] = graph[module]
            for parent in graph[module]:
                visit(parent)

    visit("SFT/" + TARGET)
    if len(needed) != (541 if full else 183):
        raise ValueError("Unexpected module closure")
    return needed


def build(graph, run, jobs):
    """Compile modules in dependency order. A failed compiler invocation aborts the run."""
    todo = TopologicalSorter(graph)
    todo.prepare()
    pending = {}
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        while todo.is_active():
            for name in todo.get_ready():
                output = str(Path(name).with_suffix(".olean"))
                pending[pool.submit(run, "-j1", "-o", output, name)] = name
            done, _ = wait(pending, return_when=FIRST_COMPLETED)
            for job in done:
                job.result()
                todo.done(pending.pop(job))


def check_proof(work, run, names):
    """Compile the proof, then inspect its declarations from a separate Lean module."""
    shutil.copyfile(HERE / "Audit.lean", work / "Audit.lean")
    for name in PROOF_MODULES:
        src = name + ".lean"
        shutil.copyfile(HERE / src, work / src)
        output = run("-j1", "-DwarningAsError=true", "-o", name + ".olean", src)
        if name == "Examples":
            print("Both clause orders passed for k = 1 through 10. Chain-first (k, sweepFuel)")
            print(output.strip().splitlines()[-1])

    report = run("-j1", "-DwarningAsError=true", "Audit.lean")
    verified = re.findall(r"^receipt (\S+)$", report, re.M)
    if Counter(verified) != Counter(names):
        raise RuntimeError("Lean's theorem names differ from the Zenodo receipt")
    for theorem in ("two_edges", "kemeny_counterexample", "no_polynomial_sweep_bound"):
        if f"'KemenyAudit.{theorem}' does not depend on any axioms" not in report.splitlines():
            raise RuntimeError(f"Missing zero-axiom report for {theorem}")
    if "Kemeny total  " not in report or "SFT.EchoContributions.NatPrelude  150 " not in report:
        raise RuntimeError("Incomplete module audit")
    print(f"PolySatElim matched all {len(verified)} receipt theorems with zero axioms.\n")
    print("\n".join(line for line in report.splitlines() if not line.startswith("receipt ")))


def compiler(lean, work):
    path = shutil.which(lean)
    if not path:
        raise FileNotFoundError(lean)
    executable = os.path.abspath(path)
    env = dict(os.environ, LEAN_PATH=str(work.resolve()))

    def run(*args):
        result = subprocess.run(
            [executable, *args], cwd=work, env=env, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, encoding="utf-8", check=False,
        )
        if result.returncode:
            raise RuntimeError(f"Lean exited {result.returncode} on {args[-1]}\n{result.stdout}")
        return result.stdout

    version = run("--version")
    if "version 4.35.0," not in version:
        raise RuntimeError("Expected Lean 4.35.0, got " + version)
    print(version.strip())
    return run


def audit_build(work, run, receipt):
    # Binary identity is a separate observation. It can vary with toolchain build or platform.
    for name, expected in ((NAT, NAT_OLEAN), (TARGET, receipt["olean_sha256"])):
        path = (work / "SFT" / name).with_suffix(".olean")
        digest = sha256(path.read_bytes()).hexdigest()
        print(path.name, digest, "matches receipt" if digest == expected else "DIFFERS from receipt")
    check_proof(work, run, receipt["theorems"])


def check_certificate(work, run, pins):
    """Compile the audit separately and require a report for every public theorem."""
    print("\nResidualClauseMerging source SHA-256", pins[RESIDUAL])
    print("ResidualClauseMerging build input SHA-256",
          sha256((work / "SFT" / RESIDUAL).read_bytes()).hexdigest())
    for name in ("CertificateGap.lean", "CertificateAudit.lean"):
        shutil.copyfile(HERE / name, work / name)
    run("-j1", "-DwarningAsError=true", "-o", "CertificateGap.olean", "CertificateGap.lean")
    report = run("-j1", "-DwarningAsError=true", "CertificateAudit.lean")
    for theorem in CERTIFICATE_ROOTS:
        if f"'{theorem}' does not depend on any axioms" not in report.splitlines():
            raise RuntimeError(f"Missing zero-axiom report for {theorem}")
    for module in ("SFT.EchoContributions.ResidualClauseMerging", "CertificateGap"):
        if not re.search(rf"^{re.escape(module)}  \d+ declarations  \d+ theorems  zero axioms$", report, re.M):
            raise RuntimeError(f"Missing declaration audit for {module}")
    print(report.strip())


def external_checks(work, module, roots):
    """Check the selected results and their transitive dependencies."""
    env = dict(os.environ, LEAN_PATH=str(work.resolve()), RUST_MIN_STACK="268435456")
    export = work / (module + ".ndjson")
    with export.open("wb") as out:
        subprocess.run(["leanexport", module, "--", *roots], cwd=work, env=env,
                       stdout=out, check=True)
    with export.open(encoding="utf-8") as records:
        kinds = Counter(key for line in records if line.strip() for key in json.loads(line))
    if kinds["axiom"] or kinds["thm"] < len(roots):
        raise ValueError("Export contains axioms or lacks theorem declarations")
    print("\nExternal checks of " + ", ".join(roots))
    print("Export SHA-256", sha256(export.read_bytes()).hexdigest())
    print(f'{kinds["def"]} definitions, {kinds["thm"]} theorems, '
          f'{kinds["inductive"]} inductive groups, {kinds["axiom"]} axiom entries')
    config = {
        "export_file_path": export.name, "permitted_axioms": [], "num_threads": 1,
        "unpermitted_axiom_hard_error": True, "nat_extension": True, "string_extension": True,
        "pp_to_stdout": True, "print_success_message": True,
    }
    (work / "nanoda.json").write_text(json.dumps(config), encoding="utf-8")
    for cmd in [
        ["lean4lean", "--import", export.name],
        ["leanchecker-paranoid", "--from-export", export.name],
        ["con-leche", "--verified", export.name],
        ["con-ron", "--verified", export.name],
        ["nanoda_bin", "nanoda.json"],
    ]:
        result = subprocess.run(cmd, cwd=work, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, encoding="utf-8")
        if result.returncode:
            raise RuntimeError(f"{cmd[0]} exited {result.returncode}\n{result.stdout}")
        print(cmd[0], result.stdout.strip())


def main(args):
    pins = manifest()
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        work = temp / "build"
        work.mkdir()
        run = compiler(args.lean, work)
        if args.download:
            root = temp / "sources"
            data = download(DEPOSIT + RECEIPT + "?download=1", 100_000)
            trace = fetch_trace()
        else:
            root = args.root
            data = args.receipt.read_bytes()
            trace = args.trace.read_bytes() if args.trace else None
        receipt = json.loads(verify(data, RECEIPT_SHA256, RECEIPT))
        if (len(receipt["theorems"]) != 108 or len(set(receipt["theorems"])) != 108
                or receipt["source_sha256"] != pins[TARGET] or receipt["trace_sha256"] != TRACE_SHA256):
            raise ValueError("Unexpected Zenodo receipt")
        if trace is not None:
            if recover(trace) != NAT_FILE.read_bytes():
                raise ValueError("NatPrelude differs from the three archived copies")
            print("NatPrelude.lean matches three source copies in the verified Zenodo trace.")
        if args.download:
            fetch_sources(root, pins)
        graph = prepare(work, root, pins, args.full)
        print("NatPrelude.lean", NAT_SHA256)
        print(f"Verified SHA-256 for {len(pins)} sources. Building {len(graph)} modules.", flush=True)
        if not args.full:
            print("Focused replay omits ResidualClauseMerging.cplxDeclaredSize and its import.", flush=True)
        build(graph, run, args.jobs)
        audit_build(work, run, receipt)
        if args.certificate:
            check_certificate(work, run, pins)
        if args.external:
            external_checks(work, "Counterexample", (
                "KemenyAudit.kemeny_counterexample", "KemenyAudit.no_polynomial_sweep_bound",
                "KemenyAudit.cut_semantics"))
            if args.certificate:
                external_checks(work, "CertificateGap", CERTIFICATE_ROOTS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="pinned checkout's model/SFT directory")
    parser.add_argument("--receipt", type=Path, help="Zenodo " + RECEIPT)
    parser.add_argument("--trace", type=Path, help="also verify the original trace offline")
    parser.add_argument("--download", action="store_true", help="fetch pinned inputs into temporary storage")
    parser.add_argument("--lean", default="lean", help="Lean 4.35.0 executable")
    parser.add_argument("--certificate", action="store_true", help="also audit ResidualClauseMerging and CertificateGap")
    parser.add_argument("--external", action="store_true", help="also run five export checkers on PATH")
    parser.add_argument("--full", action="store_true", help="include the unrelated census and its dependencies")
    parser.add_argument("--jobs", type=int, default=2, help="parallel upstream compiler processes")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    if args.download and (args.root or args.receipt or args.trace):
        parser.error("choose --download or offline inputs")
    if not args.download and not (args.root and args.receipt):
        parser.error("supply --download or both --root and --receipt")
    main(args)
