"""Reproduce the five-ballot Hasse diagram, endpoint laws and stopping games."""

from __future__ import annotations

from fractions import Fraction
from functools import cache
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kemeny_dp import (
    KemenyAnalyzer, LossPaths, RankingSpace, SensitivityAnalyzer, SwitchingTurns,
    invert_upper_set_probabilities, kjos_hanssen_switch, upper_set_probabilities,
)
from kemeny_dp.core import Profile
from kemeny_dp.poset import children, edit_counts, parents, shortest_path_count


def endpoint_law(game: KemenyAnalyzer, graph: LossPaths) -> dict:
    """Choose uniformly among ordered shortest paths and recover the endpoint law."""
    root = graph.layers[0][0]
    edits = {p: edit_counts(root, p) for layer in graph.layers for p in layer}
    states = tuple(edits.values())
    ideal = set(states)
    covers = {(low, high) for high in states for low in parents(high)}
    assert all(low in ideal for low, _ in covers)
    assert covers == {(edits[p], edits[q]) for p, q in graph.edges}
    law = dict.fromkeys(states, Fraction(0))
    endpoints = []
    for p, count in zip(graph.endpoints, graph.endpoint_counts):
        assert count == shortest_path_count(root, p)
        law[edits[p]] = Fraction(count, graph.path_count)
        endpoints.append({
            "profile": game.space.profile_label(p),
            "optima": [game.space.ranking_label(s) for s in game.optima(p)],
            "paths": count,
            "mass": str(law[edits[p]]),
        })
    upper = upper_set_probabilities(states, law)
    assert invert_upper_set_probabilities(states, upper) == law
    return {
        "layers": list(map(len, graph.layers)),
        "covers": len(covers),
        "paths": graph.path_count,
        "endpoints": endpoints,
        "probability_endpoint_contains_edit": {
            game.space.profile_label(p): str(upper[edits[p]]) for p in graph.layers[1]
        },
    }


def stopping_value(game: KemenyAnalyzer, root: Profile, rule: SwitchingTurns, h: int):
    """Independent minimax oracle using all ballot choices and actual optima."""
    initial = game.optima(root)

    @cache
    def play(p, turn, ones, bit, max_bit):
        if game.optima(p) != initial:
            return Fraction(1)
        if turn > h:
            return Fraction(0)
        choose = max if bit == max_bit else min
        flip = rule.switch(turn, ones) if turn < h else 0
        return choose(
            (1 - flip) * play(q, turn + 1, ones + bit, bit, max_bit)
            + flip * play(q, turn + 1, ones + 1 - bit, 1 - bit, max_bit)
            for q in children(p)
        )

    return (play(root, 1, 1, 1, 0) + play(root, 1, 1, 1, 1)) / 2


def compare_games(game: KemenyAnalyzer, root: Profile, radius: int) -> dict:
    result = {}
    for name, rule in (
        ("Bajaj", SwitchingTurns(lambda i, k: Fraction(i + 1, 2 * i))),
        ("Kjos-Hanssen", SwitchingTurns(kjos_hanssen_switch)),
        ("Independent", SwitchingTurns(lambda i, k: Fraction(1, 2))),
    ):
        rows = {}
        for h in (4, 8, 20):
            hits = rule.first_loss_distribution(h, radius)
            ever = sum(hits.values(), Fraction())
            law = rule.balance_distribution(h)
            terminal = sum(p for balance, p in law.items() if balance >= radius)
            if h == 4:
                assert ever == stopping_value(game, root, rule, h)
            rows[h] = {
                "first_loss": {t: str(p) for t, p in hits.items()},
                "ever": str(ever), "terminal": str(terminal),
                "recovered_by_end": str(ever - terminal),
            }
        result[name] = rows
    return result


def draw(game: KemenyAnalyzer, graph: LossPaths) -> str:
    """Lay out this particular addition ideal by its three first edits."""
    root = graph.layers[0][0]
    names = [game.space.ranking_label(r) for r in game.space.rankings]
    order = ("BCA", "CBA", "CAB")

    def key(p):
        return tuple(i for i, name in enumerate(order)
                     for _ in range(p[names.index(name)] - root[names.index(name)]))

    positions = {}
    for depth, layer in enumerate(graph.layers):
        for i, p in enumerate(sorted(layer, key=key)):
            positions[p] = (600 + (2 * i - len(layer) + 1) * 104, 377 - 119 * depth)
    counts = dict(zip(graph.endpoints, graph.endpoint_counts))
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="451" '
        'viewBox="0 0 1200 451" role="img" aria-labelledby="title desc">',
        '<title id="title">Seven shortest paths to five tied profiles</title>',
        '<desc id="desc">Read upward from ABC three times, BCA and CAB. '
        'Each edge adds a ballot. BCA and CBA commute, as do CAB and CBA.</desc>',
        '<rect width="1200" height="451" rx="16" fill="#f6f8fc"/>',
        '<g font-family="Segoe UI, Arial, sans-serif" fill="#172c4a">',
        '<text x="40" y="45" font-size="27" font-weight="bold">'
        'Seven shortest paths to five ties</text>',
        '<text x="40" y="76" font-size="18" fill="#40526c">'
        'Read upward. Each edge adds one ballot. Each box lists all additions since the start.</text>',
    ]
    for depth in range(3):
        y = 377 - 119 * depth
        svg.append(f'<text x="22" y="{y+6}" font-size="17" fill="#40526c">H = {2-depth}</text>')
    for p, q in graph.edges:
        x, y = positions[p]
        u, v = positions[q]
        svg.append(f'<line x1="{x}" y1="{y-29}" x2="{u}" y2="{v+29}" '
                   'stroke="#53708e" stroke-width="3"/>')
    for p, (x, y) in positions.items():
        labels = key(p)
        top = p in counts
        width = 184 if labels else 288
        main = ' + '.join(order[i] for i in labels) or '3 ABC + BCA + CAB'
        detail = 'ABC wins'
        if top:
            detail = f'{len(game.optima(p))}-way tie · {counts[p]} path' + ('s' if counts[p] > 1 else '')
        bg, fg = ('#fff1dd', '#8b3906') if top else ('#e1f3ee', '#085e57')
        if p == root:
            bg, fg = '#172c4a', '#ffffff'
        svg.extend([
            f'<g transform="translate({x} {y})" text-anchor="middle" fill="{fg}">',
            f'<rect x="{-width//2}" y="-33" width="{width}" height="66" rx="10" '
            f'fill="{bg}" stroke="{fg}" stroke-width="1.5"/>',
            f'<text y="-4" font-size="20" font-weight="bold">{main}</text>',
            f'<text y="20" font-size="16">{detail}</text>',
            '</g>',
        ])
    return '\n'.join([*svg, '</g></svg>', ''])


def main() -> None:
    space = RankingSpace.create(3)
    game = KemenyAnalyzer(space)
    analyzer = SensitivityAnalyzer(game)
    root = space.profile_from_ballots([(0, 1, 2)] * 3 + [(1, 2, 0), (2, 0, 1)])
    upward = analyzer.shortest_loss_paths(root, additions_only=True)
    both = analyzer.shortest_loss_paths(root)
    report = {
        "start": space.profile_label(root), "radius": upward.radius,
        "additions": endpoint_law(game, upward),
        "additions_and_removals": endpoint_law(game, both),
        "fair_start_unrestricted_additions": compare_games(game, root, upward.radius),
    }
    for folder, name, content in (
        ("results", "hasse_paths.json", json.dumps(report, indent=2) + "\n"),
        ("artifacts", "hasse_loss_paths.svg", draw(game, upward)),
    ):
        (ROOT / folder).mkdir(exist_ok=True)
        (ROOT / folder / name).write_text(content, encoding="utf-8")
        print(name)


if __name__ == "__main__":
    main()
