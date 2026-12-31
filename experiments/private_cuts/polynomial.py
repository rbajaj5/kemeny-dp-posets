"""Deletion recurrence for arbitrary positive integral volumes on S3 to S5."""
from functools import lru_cache
import csv
from pathlib import Path
import numpy as np

from recovery import fixture


def volume_polynomial(inv, weights):
    """Return the full ideal volume sequence, including its two endpoints."""
    if len(inv) > 120 or len(inv) != len(weights):
        raise ValueError("expected at most 120 compatible entries")
    if any(not isinstance(v, (int, np.integer)) or v < 1 for v in weights):
        raise ValueError("expected positive integer weights")
    weights = list(map(int,weights))
    bits = [1 << i for i in range(len(inv))]
    lower, upper = [], []
    masks = [int.from_bytes(x.tobytes(), 'big') for x in np.packbits(inv,axis=1)]
    for x in masks:
        lower.append(sum(b for b,y in zip(bits,masks) if x&y == y))
        upper.append(sum(b for b,y in zip(bits,masks) if x&y == x))
    adj = [l|u for l,u in zip(lower,upper)]

    def members(x):
        while x:
            b = x & -x
            yield b.bit_length()-1
            x ^= b

    def component(s):
        part = todo = s & -s
        while todo:
            b = todo & -todo
            nbr = adj[b.bit_length()-1] & s & ~part
            part |= nbr
            todo = (todo ^ b) | nbr
        return part

    def branch(s):
        i = max(members(s),key=lambda j: (adj[j]&s).bit_count())
        return s&~upper[i], s&~lower[i], s&lower[i]

    @lru_cache(80000)
    def count(s):
        if not s:
            return 1
        c = component(s)
        if c != s:
            return count(c) * count(s ^ c)
        a,b,_ = branch(s)
        return count(a)+count(b)

    full = (1 << len(inv))-1
    total = count(full)
    count.cache_clear()
    width = (total.bit_length()+7)//8
    # Evaluate at a power of 256 larger than every coefficient.
    @lru_cache(15000)
    def pack(s):
        if not s:
            return 1
        c = component(s)
        if c != s:
            return pack(c) * pack(s ^ c)
        a,b,forced = branch(s)
        shift = sum(weights[i] for i in members(forced)) * width * 8
        return pack(a) + (pack(b) << shift)
    raw = pack(full).to_bytes((sum(weights)+1)*width, 'little')
    pack.cache_clear()
    poly = [int.from_bytes(raw[i:i+width],'little') for i in range(0,len(raw),width)]
    assert sum(poly) == total
    return poly


if __name__ == '__main__':
    h, _, inv, _ = fixture(5)
    poly = volume_polynomial(inv, h)
    with (Path(__file__).parent/'results/all_ideals_s5_mixed.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['volume','multiplicity'])
        out.writerows(enumerate(poly))
    print(sum(poly), 'ideals')
