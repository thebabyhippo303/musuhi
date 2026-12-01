#!/usr/bin/env python3
"""Four Swords (section 2.2): radio marks by player, agreement of the two coders, and Figure 8.

Run from the repository root: python3 research/coding/analyze_swords.py
Reads   research/coding/key_swords.json, coder_A_swords.json, coder_B_swords.json,
        swords_entries.json, swords_host_frames.csv
Writes  research/coding/results_swords.json and research/charts/fig8-four-swords.png
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
MARKS = ["report", "direct", "teach", "ask", "correct_other", "correct_self", "limit"]
PLAYERS = ["Chroma", "Vellum", "Mica", "Kestrel", "Sable", "Lark"]


def sec(hms):
    h, m, s = (int(x) for x in hms.split(":"))
    return h * 3600 + m * 60 + s


# ---- radio marks ----
key = json.loads((HERE / "key_swords.json").read_text())
A = json.loads((HERE / "coder_A_swords.json").read_text())
B = json.loads((HERE / "coder_B_swords.json").read_text())
ids = sorted(key)
assert set(ids) == set(A) == set(B), "the coders must have scored every message"


def kappa(xs, ys):
    n = len(xs)
    po = sum(1 for x, y in zip(xs, ys) if x == y) / n
    px, py = sum(xs) / n, sum(ys) / n
    pe = px * py + (1 - px) * (1 - py)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


report = {"messages": len(ids), "agreement": {}, "players": {}}
for m in MARKS:
    xs = [A[i][m] for i in ids]
    ys = [B[i][m] for i in ids]
    report["agreement"][m] = {
        "exact_pct": round(100 * sum(1 for x, y in zip(xs, ys) if x == y) / len(ids), 1),
        "kappa": round(kappa(xs, ys), 2),
        "marked_by_A": sum(xs),
        "marked_by_B": sum(ys),
    }
by = defaultdict(list)
for i in ids:
    by[key[i]["player"]].append(i)
for p in PLAYERS:
    rows = by.get(p, [])
    d = {"messages": len(rows)}
    for m in MARKS:
        # share of the player's messages that carry the mark: mean of the two coders
        d[m] = round(100 * sum(A[i][m] + B[i][m] for i in rows) / (2 * len(rows)), 1) if rows else None
        d[m + "_both"] = sum(1 for i in rows if A[i][m] and B[i][m])
    report["players"][p] = d
(HERE / "results_swords.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))

# ---- Figure 8 ----
entries = json.loads((HERE / "swords_entries.json").read_text())
frames = defaultdict(list)  # minute of the day -> frames per second, the host's own count
with open(HERE / "swords_host_frames.csv") as fh:
    for r in csv.DictReader(fh):
        t = sec(r["time"])
        if any(sec(e["start"]) <= t < sec(e["shown_until"] if "shown_until" in e else e["end"]) for e in entries):
            frames[t // 60].append(int(r["frames_in_2s"]) / 2)
    # Area 2, after the clear, until the run ended
with open(HERE / "swords_host_frames.csv") as fh:
    for r in csv.DictReader(fh):
        t = sec(r["time"])
        if sec("23:22:40") <= t < sec("23:47:20"):
            frames[t // 60].append(int(r["frames_in_2s"]) / 2)

plt.rcParams.update({"figure.facecolor": "#0b1026", "axes.facecolor": "#111836", "axes.edgecolor": "#2d3a6e", "text.color": "#d8e0ff", "xtick.color": "#b8c4f0", "ytick.color": "#b8c4f0", "axes.labelcolor": "#d8e0ff", "font.size": 12})
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(21, 10.6), dpi=110, sharex=True, gridspec_kw={"height_ratios": [1.0, 1.25]})
LEVEL = {2: 1, 3: 0, 4: 1, 8: 1, 13: 0, 14: 1, 15: 2, 16: 1, 17: 0}  # label height, so that the numbers of short entries do not collide
COL = {"game_over": "#f472b6", "room_ended": "#8b95c9", "area_cleared": "#4ade80"}
for e in entries:
    a, b = sec(e["start"]) / 3600, sec(e["end"]) / 3600
    w = max(b - a, 0.025)
    ax.barh(1, w, left=a, height=0.62, color=COL[e["end_kind"]], edgecolor="#0b1026", lw=0.8)
    ax.text(a + w / 2, 1.40 + 0.26 * LEVEL.get(e["n"], 0), str(e["n"]), ha="center", va="bottom", fontsize=10.5, color="#fdf1d6")
ax.barh(1, (sec("23:47:20") - sec("23:22:40")) / 3600, left=sec("23:22:40") / 3600, height=0.62, color="#4ade80", alpha=0.35, edgecolor="#0b1026", lw=0.8)
ax.text(sec("23:35:00") / 3600, 0.35, "Area 2", ha="center", va="top", fontsize=10.5, color="#9be7b4")
SEATS = [("Chroma · Gemini 4 Neon · laptop, host", "13:39:00", "23:41:40", "#4ade80"),
         ("Vellum · GPT-6.2 Astra · mini PC", "13:39:00", "23:47:20", "#60a5fa"),
         ("Mica · Wonder-Full 1.0", "13:39:00", "15:29:00", "#a78bfa"),
         ("Sable · GPT-6.2 Sol · Windows PC 1", "15:30:32", "23:47:20", "#a78bfa"),
         ("Kestrel · GPT-6.2 Sol", "13:39:00", "18:39:00", "#f87171"),
         ("Lark · GPT-6.2 Sol · Windows PC 2", "18:42:53", "23:47:20", "#f87171")]
ROW = {0: -0.25, 1: -0.95, 2: -1.65, 3: -1.65, 4: -2.35, 5: -2.35}
for k, (name, a, b, c) in enumerate(SEATS):
    y = ROW[k]
    ax.barh(y, (sec(b) - sec(a)) / 3600, left=sec(a) / 3600, height=0.46, color=c, alpha=0.30 if k in (2, 4) else 0.55, edgecolor="#0b1026", lw=0.8)
    ax.text(sec(a) / 3600 + 0.04, y, name, va="center", ha="left", fontsize=10.5, color="#fdf1d6")
ax.set_ylim(-2.8, 2.45)
ax.set_yticks([1, -1.3])
ax.set_yticklabels(["entries into\nSea of Trees", "seats"])
ax.grid(axis="x", color="#24305e", ls="--", lw=0.8)
ax.legend(handles=[Patch(color=COL["game_over"], label="Game Over (13)"), Patch(color=COL["room_ended"], label="room ended (3)"), Patch(color=COL["area_cleared"], label="Area 1 cleared (entry 17)")],
          loc="upper center", bbox_to_anchor=(0.40, 1.0), ncol=3, facecolor="#16204a", edgecolor="#2d3a6e", fontsize=10.5)
ax.set_title("Seventeen entries into the stage, and who sat in each seat", fontsize=13, color="#fdf1d6")

xs = sorted(frames)
ax2.scatter([m / 60 + 1 / 120 for m in xs], [sum(frames[m]) / len(frames[m]) for m in xs], s=26, color="#3ee6d2", label="mean of one minute in the stage")
ax2.scatter([m / 60 + 1 / 120 for m in xs], [min(frames[m]) for m in xs], s=10, color="#f5b342", alpha=0.7, label="slowest 2 seconds of that minute")
ax2.axhline(60, color="#4ade80", lw=1.2, ls=":")
for a, b in (("18:51:17", "19:00:20"), ("21:09:01", "21:17:00"), ("21:17:00", "22:17:18")):
    ax2.axvspan(sec(a) / 3600, sec(b) / 3600, color="#f5b342", alpha=0.10 if a != "21:17:00" else 0.05)
NOTE = dict(fontsize=10.5, color="#fbbf24", ha="center", arrowprops=dict(arrowstyle="->", color="#fbbf24"))
ax2.annotate("first diagnosis (Vellum):\nthe mini PC's CPU was capped;\ncap lifted at 19:00", xy=(sec("18:57:00") / 3600, 39), xytext=(17.75, 27), **NOTE)
ax2.annotate("recorder and live feed\non the host laptop", xy=(sec("21:14:30") / 3600, 48), xytext=(20.35, 31), **NOTE)
ax2.text((sec("21:17:00") + sec("22:17:18")) / 7200, 22.5, "second diagnosis:\neight matched test arms,\nno play", ha="center", va="bottom", fontsize=10.5, color="#fbbf24")
ax2.annotate("recording moved to\nWindows PC 1 (22:17)", xy=(sec("22:17:18") / 3600, 59), xytext=(22.95, 30), **NOTE)
ax2.set_ylim(20, 64)
ax2.set_ylabel("frames per second on the host (its own count)")
ax2.set_xlim(13.5, 24.0)
ax2.set_xticks(range(14, 25))
ax2.set_xticklabels([f"{h:02d}:00" for h in range(14, 24)] + ["24:00"])
ax2.grid(color="#24305e", ls="--", lw=0.8)
ax2.legend(loc="lower left", facecolor="#16204a", edgecolor="#2d3a6e", fontsize=10.5)
ax2.set_xlabel("local time, 30 November 2026")
ax2.set_title("Frame rate while the four were in the stage", fontsize=13, color="#fdf1d6")

fig.suptitle("FIGURE 8  ·  FOUR SWORDS: ONE DAY, SEVENTEEN ENTRIES, ONE AREA CLEARED", fontsize=17, weight="bold", color="#fdf1d6", y=0.985)
fig.text(0.5, 0.925, "Above: every entry into Sea of Trees and how it ended. Below: the host's frame count in the stage; the players diagnosed both slow stretches themselves.", ha="center", fontsize=12.5, color="#fbbf24")
fig.tight_layout(rect=(0, 0, 1, 0.91))
fig.savefig(HERE.parent / "charts" / "fig8-four-swords.png", facecolor=fig.get_facecolor())
print(json.dumps(report["agreement"], indent=1))
print(json.dumps(report["players"], indent=1))
