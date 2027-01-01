"""Optional provenance check against an existing Echo checkout, no network needed."""
import json
from decimal import Decimal
from hashlib import sha1
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ANCHORS = json.loads((HERE / "anchors.json").read_text())
BLOBS = {
    "docs/phase2/DELEGATION-BROWSER-20261018.json": "b2f04751856439236b10eabdb8aa1964d2df2cc2",
    "docs/phase2/FOUNDATION-VERIFICATION.json": "6b3dd632cb862e73c20f5d7ce266eb2cb508226e",
    "docs/latency-verification-20261101.md": "a28c9fa8c02894cb330c3ea1b88ef0afe72ed856",
    "docs/releases/1.9/retained-verification.json": "1bbaca150f688afb0a973c5bf4c2ee6214375fe5",
}


def validate(get_bytes):
    files = {p: get_bytes(p) for p in BLOBS}
    for p, data in files.items():
        if sha1(b"blob %d\0" % len(data) + data).hexdigest() != BLOBS[p]:
            raise ValueError("Git blob mismatch for " + p)

    def source(name):
        path, lines = ANCHORS["sources"][name].split("#L")
        a, *b = lines.split("-L")
        return files[path].decode().splitlines()[int(a)-1:int(b[0] if b else a)]

    fields = {"calculation": "calculation_seconds", "research": "research_seconds",
              "delegation": "elapsed_seconds", "intervening_request": "intervening_request_seconds"}
    expected = {**ANCHORS["durations_us"],
                "intervening_request": ANCHORS["intervening_request_us"]}
    for name, us in expected.items():
        lines = source(name)
        if name in fields:
            field = '"' + fields[name] + '"'
            raw, = [v.split(":")[-1].strip(" ,") for v in lines if field in v]
        else:
            raw = lines[0].split("|")[-2].strip().split()[0]
        if Decimal(raw) * 1_000_000 != us:
            raise ValueError(name)
    print("PASS: four pinned Echo blobs and six historical measurements")


if __name__ == "__main__":
    checkout = sys.argv[1]
    validate(lambda p: subprocess.check_output(
        ["git", "-C", checkout, "show", ANCHORS["revision"] + ":" + p]))
