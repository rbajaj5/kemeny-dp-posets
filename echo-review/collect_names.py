"""Build the focused Lean dependencies, check axioms and print theorem names."""
import argparse
from contextlib import redirect_stdout
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

# Pin the proof directory itself. A commit changing only documentation can replay it.
PROOF_TREE = "368712756cfb2c096c01fd86810d9e1c9bb43a17"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="path to kemeny-dp-posets")
    parser.add_argument("sft", type=Path, nargs="?", help="pinned model/SFT, omit to download")
    args = parser.parse_args()
    git = ["git", "-C", str(args.repo)]
    tree = subprocess.check_output(git + ["rev-parse", "HEAD:lean/polysat"], text=True)
    if tree.strip() != PROOF_TREE:
        raise ValueError("Use the lean/polysat tree from d3b855bd93565980a41b47103bf233eff68fb985")
    subprocess.run(git + ["diff", "--exit-code", "--quiet", "HEAD", "--", "lean/polysat"],
                   check=True)
    sys.path.insert(0, str(args.repo.resolve() / "lean" / "polysat"))
    import replay

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        with redirect_stdout(sys.stderr):
            run = replay.compiler("lean", work)
            pins = replay.manifest()
            if args.sft:
                source = args.sft.resolve()
            else:
                source = work / "inputs"
                replay.fetch_sources(source, pins)
            graph = replay.prepare(work, source, pins)
            replay.build(graph, run, 3)
        shutil.copyfile(Path(__file__).with_name("ResidualNames.lean"), work / "ResidualNames.lean")
        print(run("-j1", "ResidualNames.lean"), end="")


if __name__ == "__main__":
    main()
