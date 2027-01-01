"""Draw paired mean differences from benchmark.py's CSV, with no plot dependencies."""
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
LABELS = {"sparse-": "25% load", "light-": "50% load", "": "85% load", "heavy-": "115% load",
          "exact-": "Perfect forecasts", "long-": "Long audit mix"}


def render(folder):
    with (folder / "paired.csv").open(encoding="utf8") as f:
        points = {r["scenario"]: r for r in csv.DictReader(f)
                  if r["baseline"] == "SJF" and r["metric"] == "mean_s"}
    ink, muted = "#152E40", "#466074"
    green, blue = "#006C60", "#2859B1"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="538" '
           'viewBox="0 0 1000 538" role="img">',
           '<title>Difference in average turnaround, in seconds, delay-aware minus SJF</title>',
           '<desc>Resumable jobs favor shortest-job-first across all six settings. '
           'Restart jobs favor matching at 50, 85 and 115 percent load and with perfect forecasts. '
           'Intervals cross zero for sparse demand and the long audit mix.</desc>',
           '<rect width="1000" height="538" rx="14" fill="#FAFCFD"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']

    def text(x, y, s, size=16, color=ink, align="start", weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'text-anchor="{align}" font-weight="{weight}">{s}</text>')

    def line(x, y, x2, y2, color, width=1):
        svg.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" '
                   f'stroke="{color}" stroke-width="{width}"/>')

    def marker(x, y, mode):
        if mode == "restart":
            svg.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{green}"/>')
        else:
            svg.append(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="{blue}"/>')

    def xcoord(v):
        return round(190 + (v + 210) * 2.05, 2)

    text(28, 40, "How much time does matching save or cost?", 27, weight=700)
    text(28, 69, "Mean turnaround in seconds      /      Delay-aware matching minus shortest-job-first", 17, muted)
    text(190, 110, "Matching faster", 16, muted, weight=700)
    text(740, 110, "SJF faster", 16, muted, "end", 700)
    for mode, col, x in [("restart", green, 857), ("resume", blue, 957)]:
        marker(x-72, 104, mode)
        text(x, 110, mode.capitalize(), 15, col, "end", 700)
    svg.append('<rect x="14" y="240" width="972" height="56" rx="6" fill="#E6F1F4"/>')
    for v in range(-200, 51, 50):
        x = xcoord(v)
        line(x, 126, x, 471, muted if v == 0 else "#D3DFE6", 2 if v == 0 else 1)
        text(x, 492, f"{v:+d}" if v else "0", 15, muted, "middle")
    for i, (prefix, label) in enumerate(LABELS.items()):
        y = 154 + 57*i
        text(28, y+6, label, 17, ink, weight=700 if not prefix else 400)
        for mode, offset, color, col in [("restart", -9, green, 857), ("resume", 9, blue, 957)]:
            row = points[prefix + mode]
            lo, mid, hi = (float(row[k]) for k in ("low","delta","high"))
            if lo < -210 or hi > 75:
                raise ValueError("Expand plotting range for this run")
            a, b = xcoord(lo), xcoord(hi)
            h = y + offset
            line(a, h, b, h, color, 2)
            for x in [a,b]:
                line(x, h-5, x, h+5, color, 2)
            marker(xcoord(mid), h, mode)
            text(col, y+6, f"{mid:+.1f}", 17, color, "end", 700)
    text(28, 523, f"Simulated queues     /     {points['resume']['n']} paired seeds per setting     /     Bars show approximate 95% Monte Carlo intervals", 15, muted)
    svg.append('</g></svg>')
    (folder / "turnaround.svg").write_text("\n".join(svg)+"\n", encoding="utf8")


if __name__ == "__main__":
    render(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results")
