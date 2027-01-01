"""Rebuild and check the S7 release. Use --cpp to add the independent C++17 search."""
import argparse
from collections import Counter
import csv
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def run(*args, **kw):
    subprocess.run(args, check=True, cwd=HERE, **kw)


def check_examples(fresh):
    with fresh.open(newline="", encoding="utf-8") as f:
        all_rows = {r["v"]: r for r in csv.DictReader(f)}
    counts = Counter(int(r["n"]) for r in all_rows.values())
    with (HERE / "s7_examples.csv").open(newline="", encoding="utf-8") as f:
        examples = list(csv.DictReader(f))
    if [int(r["n"]) for r in examples] != list(range(3, 60, 2)) or sum(counts.values()) != 5032:
        raise ValueError("Summary coverage mismatch")
    for r in examples:
        n = int(r["n"])
        status, total = r.pop("status"), int(r.pop("domains"))
        if total != counts[n] or status != ("attained" if total else "excluded"):
            raise ValueError(f"Bad summary for {n}")
        if total and all_rows.get(r["v"]) != r:
            raise ValueError(f"Summary witness missing for {n}")
        if not total and any(value for key, value in r.items() if key != "n"):
            raise ValueError("Excluded size has a witness")
    if sum(counts[n] for n in range(3, 60, 2)) != 5032:
        raise ValueError("Minima outside summary")
    print("PASS | 29 summary rows match the complete census", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpp", action="store_true", help="requires a C++17 compiler named c++")
    args = parser.parse_args()
    py = [sys.executable, "-B"]
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        run(*py, "s7_controls.py")
        run(*py, "s7_tests.py")
        run(*py, "s7_boundary.py")
        fresh = path / "fresh.csv"
        with fresh.open("wb") as out:
            run(*py, "s7_solve.py", stdout=out)
        def normalized(p):
            return p.read_bytes().replace(b"\r\n", b"\n")
        if normalized(fresh) != normalized(HERE / "s7_certificates.csv"):
            raise ValueError("Regenerated certificates differ")
        print("PASS | regeneration agrees with the released CSV after normalizing line endings",
              flush=True)
        check_examples(fresh)
        compare = []
        if args.cpp:
            exe, other = path / "independent", path / "independent.csv"
            run("c++", "-std=c++17", "-O3", "s7_independent.cpp", "-o", exe)
            with other.open("wb") as out:
                run(exe, stdout=out, stderr=subprocess.PIPE)
            compare = ["--compare", other]
        run(*py, "s7_verify.py", fresh, *compare)


if __name__ == "__main__":
    main()
