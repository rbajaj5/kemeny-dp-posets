"""Verify and extract NatPrelude.lean from the public PolySatElim v0.3.0 trace.

The output is the exact UTF-8 source deposited in three tool results. Maria
Smith, Ernos Labs, Zenodo 25848114, CC BY 4.0. See notes/POLYSAT_AUDIT.md.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

DEPOSIT = "https://zenodo.org/records/25848114/files/"
TRACE = "06_PolySatElim.trace.json"
TRACE_SHA256 = "502750e92e867f14f7e05faf11a67c1be8705f0184c5d25e429c5903b6f2e8d8"
NAT_SHA256 = "bbf5d064757bf20da54cd5b7edc20f8d5c4ea6869f4583aa7b32077201b4a7f2"
SEQUENCES = (8573989, 8864093, 9245890)
NAT_FILE = Path(__file__).with_name("NatPrelude.lean")


def verify(data, digest, label):
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {label}")
    return data


def recover(data):
    """Read only the pinned source_text and receipt fields from the three records."""
    records = json.loads(verify(data, TRACE_SHA256, TRACE))["records"]
    copies = []
    for item in records:
        if item["sequence"] not in SEQUENCES:
            continue
        result = json.loads(item["result_excerpt"])
        receipt = result["receipt"]
        if (receipt["module"] != "SFT.EchoContributions.NatPrelude"
                or receipt["source_sha256"] != NAT_SHA256):
            raise ValueError("Unexpected embedded NatPrelude receipt")
        copies.append(verify(result["source_text"].encode("utf-8"), NAT_SHA256, "source_text"))
    if len(copies) != len(SEQUENCES) or len(set(copies)) != 1:
        raise ValueError("Expected three identical copies of NatPrelude")
    return copies[0]


def fetch_trace():
    with urlopen(DEPOSIT + TRACE + "?download=1", timeout=180) as response:
        return response.read(26_319_209)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, help="use a downloaded trace instead of Zenodo")
    parser.add_argument("--stdout", action="store_true", help="emit the original source bytes")
    args = parser.parse_args()
    source = recover(args.trace.read_bytes() if args.trace else fetch_trace())
    if args.stdout:
        sys.stdout.buffer.write(source)
    elif source != NAT_FILE.read_bytes():
        raise ValueError("Local NatPrelude differs from Zenodo")
    else:
        print(f"All three trace copies match NatPrelude.lean ({len(source)} bytes, SHA-256 {NAT_SHA256})")
