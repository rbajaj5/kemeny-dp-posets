"""Export the common lexicographic fixture with even sites listed first."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from recovery import fixture


def rows(k):
    if k not in (3,4,5,6):
        raise ValueError("expected 3..6 candidates")
    h, _, inv, graph = fixture(k)
    rank = inv.sum(1)
    yield len(h), int(h.sum())
    for i in sorted(range(len(h)), key=lambda i: rank[i]%2):
        lo = [j for j in graph[i] if rank[j]<rank[i]]
        hi = [j for j in graph[i] if rank[j]>rank[i]]
        yield i, int(h[i]), len(lo), len(hi), *lo, *hi


if __name__ == "__main__":
    for row in rows(int(sys.argv[1])):
        print(*row)
