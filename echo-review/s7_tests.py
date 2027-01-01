"""Adversarial profiles and deliberate certificate errors for the S7 census."""
from random import Random

from s7_oracle import _direct, closest, self_test
from s7_verify import (DOMAINS, FIELDS, HERE, S, W, certify, read_rows,
                       require, verify_row)


def reject(action, reason):
    try:
        action()
    except ValueError as err:
        if reason not in str(err):
            raise ValueError(f"Wrong rejection, expected {reason!r}") from err
        return
    raise ValueError(f"Expected rejection for {reason!r}")


def main():
    self_test()
    seed = Random(712027)
    for _ in range(64):
        profile = {"".join(seed.sample(S, 7)): seed.randrange(1, 10)
                   for _ in range(seed.randrange(1, 10))}
        profile[S] = seed.randrange(1, 10)
        require(closest(profile) == _direct(profile), "Random scoring mismatch")
    print("PASS | 64 seeded panels x 5040 rankings | DP and swap costs agree")

    # Even checking all single adjacent swaps and every allowed rival can miss a tie.
    trap = dict(zip(W, (3, 6, 7, 7, 6, 4)))
    trap[S] = 32
    require(closest(trap) == (660, 660, "BCDEFGA", 1), "Global tie missing")
    for i in range(6):
        margin = sum(n if v.index(S[i]) < v.index(S[i+1]) else -n for v, n in trap.items())
        require(margin > 0, "Adjacent test should pass")
    require("BCDEFGA" not in trap, "Tying rival must be outside the allowed votes")
    print("PASS | 65 votes | strict adjacent margins, yet BCDEFGA ties at 660")

    rows = read_rows(HERE / "s7_certificates.csv", FIELDS)
    require(len(rows) == len(DOMAINS), "Unexpected input size")
    sample = next(r for r in rows if r["v"] == "GFEDBAC")
    require(verify_row(sample) == 55, "Missing 55-vote control")
    # Winning at 57 votes does not make 57 the minimum for this domain.
    padded = dict(sample, n="57", target_count="28", xv="4",
                  target_cost="576", gap="1", rival="BACDEFG", nearest_count="1")
    require(verify_row(padded, lower=False) == 57, "Padded panel should win")
    reject(lambda: verify_row(padded), "leaves z=3 open")
    print("PASS | 57 votes | 576 vs 577 wins, lower certificate fails at z=3")

    mutations = [
        ({"n": "57"}, "size or deficit"),
        ({"target_count": "28"}, "size or deficit"),
        ({"x2": "-1"}, "multiplicities"),
        ({"v": W[0]}, "Ineligible"),
        ({"v": S[::-1]}, "Ineligible"),
        ({"v": S}, "Ineligible"),
        ({"target_cost": "556"}, "Cost, gap"),
        ({"gap": "2"}, "Cost, gap"),
        ({"rival": S}, "Cost, gap"),
        ({"nearest_count": "1"}, "multiplicity"),
        ({"lower1": S}, "Invalid lower-bound rival"),
        ({"lower1": "BACDEFG BCDEFGA"}, "Repeated cut"),
        ({"lower1": ""}, "Empty"),
        ({"lower2": ""}, "leaves z="),
    ]
    for change, why in mutations:
        reject(lambda: verify_row({**sample, **change}), why)
    reject(lambda: certify([sample, sample]), "Duplicate extra")
    reject(lambda: certify([sample]), "Incomplete census")
    print(f"PASS | {len(mutations)} corrupted rows plus duplicate and incomplete censuses rejected")


if __name__ == "__main__":
    main()
