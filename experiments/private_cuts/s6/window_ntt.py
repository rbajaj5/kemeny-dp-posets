"""Exact elimination for all ideals between ranks <=6 and <=8 of S6.

Build an arithmetic circuit and evaluate at roots of unity in prime fields.
Run python3 window_ntt.py > window_coefficients.csv from this directory.
"""
import csv
from math import isqrt
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from recovery import fixture


# Indices in the lexicographically sorted 202-element list of permutations
# at ranks 7 and 8. A heuristic search minimized factor sizes. Any ordering
# gives the same answer, but this one only needs 14 live neighbors.
ORDER = (
    147, 96, 102, 29, 124, 133, 42, 51, 172, 77, 138, 183, 67, 36, 196, 159,
    137, 184, 72, 71, 143, 64, 33, 24, 160, 190, 50, 129, 46, 169, 155, 106,
    13, 201, 55, 123, 114, 78, 38, 132, 109, 150, 126, 118, 177, 166, 181, 35,
    85, 135, 164, 15, 157, 151, 6, 60, 182, 95, 53, 18, 75, 176, 163, 54,
    121, 175, 43, 68, 48, 89, 99, 199, 87, 194, 116, 61, 113, 37, 17, 128,
    174, 34, 117, 131, 167, 88, 59, 134, 80, 86, 130, 20, 44, 105, 22, 148,
    45, 8, 19, 12, 1, 140, 186, 125, 32, 153, 191, 5, 185, 58, 76, 165,
    188, 156, 65, 79, 120, 52, 11, 111, 198, 136, 142, 81, 195, 82, 171, 112,
    98, 41, 0, 179, 66, 62, 100, 97, 146, 162, 25, 30, 21, 83, 92, 108,
    39, 168, 180, 16, 10, 104, 119, 154, 145, 141, 56, 107, 149, 26, 197, 189,
    101, 2, 3, 57, 93, 200, 90, 192, 27, 94, 14, 187, 47, 173, 158, 40,
    139, 63, 7, 170, 178, 152, 161, 193, 73, 144, 115, 69, 4, 70, 49, 103,
    9, 23, 122, 28, 84, 110, 31, 127, 74, 91,
)

# Each base supplies a root of exact order 2^16. Checked before use.
FIELDS = ((1073479681, 11), (1072496641, 11), (1071513601, 23),
          (1070727169, 11), (1069219841, 3), (1068564481, 7),
          (1068433409, 6))


def circuit(order, graph, rank, weights):
    """Return (number of neighbors at widest step, nodes, output ID).

    Node 0 is zero, 1 is one and 1+i denotes z^i up to max(weights).
    Successive nodes have form (a,b,op) with op 0 for sum and 1 for product.
    """
    pos = {v: i for i, v in enumerate(order)}
    if len(pos) != len(order):
        raise ValueError('duplicate vertex')
    first = 2 + int(max(weights[v] for v in order))
    nodes = []

    def mul(a, b):
        if min(a, b) < 2:
            return 0 if min(a, b) == 0 else max(a, b)
        nodes.append((a, b, 1))
        return first + len(nodes) - 1

    def add(a, b):
        if min(a, b) == 0:
            return max(a, b)
        nodes.append((a, b, 0))
        return first + len(nodes) - 1

    # Index each stored factor by its first uneliminated vertex.
    pending = [[] for _ in order]
    final = 1
    width = 0
    for i, v in enumerate(order):
        raw = {pos[u] for u in graph[v] if pos.get(u, -1) > i}
        scope = sorted(raw.union(*(s[1:] for s, _ in pending[i])))
        width = max(width, len(scope))
        if width > 18:
            raise ValueError('ordering exceeds the configured memory limit')
        bits = {j: 1 << p for p, j in enumerate(scope)}
        low = sum(bits[j] for j in raw if rank[order[j]] < rank[v])
        high = sum(bits[j] for j in raw if rank[order[j]] > rank[v])
        inputs = [([bits[j] for j in s[1:]], vals) for s, vals in pending[i]]
        table = []
        for mask in range(1 << len(scope)):
            # Omission requires all higher neighbors absent. Inclusion
            # requires all lower neighbors present. Earlier edges have
            # already been included in the incoming factors.
            empty = 0 if mask & high else 1
            take = 1 + int(weights[v]) if mask & low == low else 0
            for subset, vals in inputs:
                row = sum(2 << k for k, b in enumerate(subset) if mask & b)
                empty = mul(empty, vals[row])
                take = mul(take, vals[row+1])
            table.append(add(empty, take))
        pending[i] = []
        if scope:
            pending[scope[0]].append((scope, table))
        else:
            final = mul(final, table[0])
    return width, nodes, final


def integer_coefficients(order, graph, rank, weights, executable):
    """Recover nonnegative coefficients from modular images using CRT."""
    width, nodes, out = circuit(order, graph, rank, weights)
    print(f'{len(order)} vertices, width {width}, {len(nodes)} operations', file=sys.stderr)
    degree = sum(int(weights[v]) for v in order)
    largest = max(int(weights[v]) for v in order)
    length = 1 << degree.bit_length()
    if not 2 <= length <= 65536:
        raise ValueError('unsupported transform length')
    parts = [f'{length} {largest} {len(nodes)} {out}']
    parts.extend(f'{u} {v} {op}' for u, v, op in nodes)
    primes = []
    product = 1
    for p, g in FIELDS:
        z = pow(g, (p-1)//length, p)
        if (any(p % i == 0 for i in range(2, isqrt(p)+1)) or
                pow(z, length // 2, p) != p-1 or p in primes):
            raise ArithmeticError('bad field or root')
        primes.append(p)
        product *= p
        parts.append(f'{p} {z}')
        if product > (1 << len(order)):
            break
    if product <= (1 << len(order)):
        raise ValueError('insufficient modulus')
    data = subprocess.check_output([str(executable)], text=True,
                                   input='\n'.join(parts)+'\n')
    rows = data.splitlines()
    if len(rows) != len(primes):
        raise ArithmeticError('missing residue vectors')
    coeff = [0]*length
    modulus = 1
    for p, row in zip(primes, rows):
        residues = list(map(int, row.split()))
        if len(residues) != length:
            raise ArithmeticError('truncated transform')
        inv = pow(modulus, -1, p)
        coeff = [x + modulus * ((y-x)*inv % p) for x,y in zip(coeff, residues)]
        modulus *= p
    if any(coeff[degree+1:]) or sum(coeff) > 1 << len(order):
        raise ArithmeticError('unexpected polynomial')
    return coeff[:degree+1]


def main():
    h, _, inv, graph = fixture(6)
    rank = inv.sum(1)
    vertices = np.flatnonzero((rank == 7) | (rank == 8)).tolist()
    if sorted(ORDER) != list(range(len(vertices))):
        raise ValueError('ordering mismatch')
    order = [vertices[i] for i in ORDER]
    with tempfile.TemporaryDirectory() as directory:
        exe = Path(directory)/'eval'
        subprocess.run(['g++', '-O3', '-march=native', '-std=c++17',
                        str(HERE/'window_ntt.cpp'), '-o', str(exe)], check=True)
        poly = integer_coefficients(order, graph, rank, h, exe)
    if poly[0] != 1 or poly[-1] != 1:
        raise ArithmeticError('extreme coefficient mismatch')
    print(f'{sum(poly)} ideals', file=sys.stderr)
    offset = int(h[rank < 7].sum())
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(('volume', 'multiplicity'))
    out.writerows(enumerate(poly, offset))


if __name__ == '__main__':
    main()
