"""Replay the 108 Zenodo names and the arbitrary-k Kemeny counterexample.

Run with --download or provide --root and --receipt for offline use.
The local compatibility module is compiled separately so Lean generates fresh
private pattern matchers in the target module, as in the original compilation.
This checks names and axiom lists, not byte identity or other receipt fields.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from urllib.request import urlopen

RECEIPT_SHA256 = "3bbea731f7bf3a68ac7fca41675c7ce8a1ed1c10a72a423438785de807169eb9"
MODULE = "SFT.EchoContributions.PolySatElim"
PROOF_MODULES = ("Basis", "Input", "Pivot", "Cube", "Transitions", "Growth", "Counterexample")
THEOREMS = (
    "cut_zero", "pool_eq", "input_bounds", "run_block", "cut_eq_cube",
    "cut_semantics", "fuel_lower_bound", "kemeny_counterexample", "no_polynomial_sweep_bound",
)
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
HASHES = {
    "InformationScience/EncodingMaps": "e6f973233ccdd04fe6a48849ac5985a89dad4d31e8f42b9c209b20d0edb4bff2",
    "Mathematics/DiscreteObjects": "1b82bd93333ff9e73474101481c2630a781ee5833aaedabc4345a8a5ca8251be",
    "EchoContributions/ResidualClauseMerging": "9c71540abe07ff6f9e0857329d8b328b4bfcaedff35f0dae5fbb956a4b011e93",
    "EchoContributions/PolySatElim": "cb524d4b833befe268de64beddd4cf38b02944e16a67a49d07b83749d2d0f2ed",
}


def read(root, name):
    path = root / (name + ".lean")
    data = path.read_bytes()
    if sha256(data).hexdigest() != HASHES[name]:
        raise ValueError(f"SHA-256 mismatch for {path}")
    return data.decode("utf-8")


def extract(root, name, ranges, opening=""):
    """Copy 1-based inclusive line ranges of the pinned declarations."""
    lines = read(root, name).splitlines(keepends=True)
    namespace = "SFT." + name.replace("/", ".")
    parts = [f"namespace {namespace}\n", opening]
    for first, last in ranges:
        parts.append(f"-- {name}.lean lines {first}–{last}\n")
        parts.append("".join(lines[first - 1:last]))
    parts.append(f"end {namespace}\n")
    return "\n".join(parts)


def compatibility_module(root):
    return "\n".join([
        extract(root, "InformationScience/EncodingMaps", [(6, 8)]),
        extract(root, "Mathematics/DiscreteObjects", [(9, 11), (45, 46), (54, 69)]),
        extract(root, "EchoContributions/ResidualClauseMerging",
                [(12, 20), (138, 140), (151, 152), (173, 203), (267, 310), (473, 475)],
                "open SFT.InformationScience.EncodingMaps SFT.Mathematics.DiscreteObjects\n"),
        Path(__file__).with_name("NatCompatibility.lean").read_text(encoding="utf-8"),
    ])


def check_counterexample(work, run):
    """Compile from source, then inspect the public results from a fresh import."""
    for name in PROOF_MODULES:
        filename = name + ".lean"
        shutil.copyfile(Path(__file__).with_name(filename), work / filename)
        run("-DwarningAsError=true", "-o", name + ".olean", filename)
    commands = ["import Counterexample", "open KemenyAudit"]
    commands += ["#check " + name for name in THEOREMS[-2:]]
    commands += ["#print axioms " + name for name in THEOREMS]
    (work / "Audit.lean").write_text("\n".join(commands) + "\n", encoding="utf-8")
    report = run("-DwarningAsError=true", "Audit.lean")
    rows = re.findall(
        r"^'KemenyAudit\.([\w]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])$",
        report, re.M,
    )
    if [name for name, _ in rows] != list(THEOREMS):
        raise RuntimeError("Missing or unexpected theorem reports\n" + report)
    for name, axioms in rows:
        extra = set(axioms.split(", ")) - STANDARD_AXIOMS if axioms else set()
        if extra:
            raise RuntimeError(f"Unexpected axioms in {name}: {sorted(extra)}")
    print("\nArbitrary-k Kemeny proof passed. Theorem statements and dependencies")
    print(report.strip())


def check(root, receipt, lean):
    data = receipt.read_bytes()
    if sha256(data).hexdigest() != RECEIPT_SHA256:
        raise ValueError("Expected the pinned Zenodo receipt")
    names = json.loads(data)["theorems"]
    if len(names) != 108 or len(set(names)) != 108:
        raise ValueError("Unexpected theorem list")
    path = shutil.which(lean)
    if not path:
        raise FileNotFoundError(lean)
    compiler = os.path.abspath(path)
    # Keep private numeric name components out of Lean source. Lean resolves
    # these local names and prints the complete internal names for comparison.
    commands = ["#print axioms " + n.removeprefix(f"_private.{MODULE}.0.") for n in names]
    body = read(root, "EchoContributions/PolySatElim").split("\n", 3)[3]
    compatibility = compatibility_module(root)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = dict(os.environ, LEAN_PATH=tmp)

        def run(*args):
            result = subprocess.run(
                [compiler, *args], cwd=work, env=env, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, encoding="utf-8", check=False,
            )
            if result.returncode:
                raise RuntimeError(result.stdout)
            return result.stdout

        version = run("--version")
        if "version 4.35.0," not in version:
            raise RuntimeError("Expected Lean 4.35.0, got " + version)
        print(version.strip())
        (work / "Compat.lean").write_text(compatibility, encoding="utf-8")
        run("-o", "Compat.olean", "Compat.lean")
        target = Path(*MODULE.split(".")).with_suffix(".lean")
        (work / target).parent.mkdir(parents=True)
        source = "import Compat\n" + body + "\n" + "\n".join(commands) + "\n"
        source += Path(__file__).with_name("Examples.lean").read_text(encoding="utf-8")
        (work / target).write_text(source, encoding="utf-8")
        result = run("-o", str(target.with_suffix(".olean")), str(target))
        reports = re.findall(r"^'([^'\n]+)' does not depend on any axioms$", result, re.M)
        if Counter(reports) != Counter(names + ["KemenyAudit.two_edges"]):
            raise RuntimeError("Unexpected axiom reports\n" + result)
        print(f"Compatibility replay passed. All {len(names)} receipt names are axiom-free.")
        print("Kemeny examples passed. The k=2 kernel check is axiom-free.")
        print("Chain-first (k, sweepFuel) from Lean")
        print(result.split("any axioms")[-1].strip())
        check_counterexample(work, run)


def download(directory):
    """Fetch only the pinned public inputs. check() verifies bytes before compilation."""
    commit = "b3c5654184a15cd1985ed828943a3778516404e8"
    base = f"https://raw.githubusercontent.com/MettaMazza/SFT-v4-LEAN-VERIFIED/{commit}/model/SFT"
    receipt = "04_PolySatElim.receipt.json"
    files = {name + ".lean": f"{base}/{name}.lean" for name in HASHES}
    files[receipt] = f"https://zenodo.org/records/25848114/files/{receipt}?download=1"
    for name, url in files.items():
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(url, timeout=60) as response:
            path.write_bytes(response.read(1_000_000))
    return directory / receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="pinned checkout's model/SFT directory")
    parser.add_argument("--receipt", type=Path, help="Zenodo 04_PolySatElim.receipt.json")
    parser.add_argument("--download", action="store_true", help="fetch pinned inputs into temporary storage")
    parser.add_argument("--lean", default="lean", help="Lean 4.35.0 executable")
    args = parser.parse_args()
    if args.download and not (args.root or args.receipt):
        with tempfile.TemporaryDirectory() as folder:
            check(Path(folder), download(Path(folder)), args.lean)
    elif not args.download and args.root and args.receipt:
        check(args.root, args.receipt, args.lean)
    else:
        parser.error("use either --download or both --root and --receipt")
