"""Draw 'how we are doing' from scoreboard.csv. Run from repo root."""
import csv, sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
out = sys.argv[1] if len(sys.argv) > 1 else "studio/ANALYTICS/charts/how_we_are_doing.png"
rows = list(csv.DictReader(open("studio/ANALYTICS/scoreboard.csv")))
blue, txt, sec = "#257de0", "#191919", "#666666"
fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6.2), dpi=150, gridspec_kw={"width_ratios": [1.15, 1]})
for ax in (a, b):
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]: ax.spines[s].set_color("#cccccc")
    ax.tick_params(colors=sec, labelsize=9)
pts = [(int(r["seconds"]), float(r["yt_avg_pct"]), r["video"].split(" (")[0]) for r in rows
       if r["yt_avg_pct"] and r["yt_views"] and int(r["yt_views"]) >= 50]
a.grid(axis="y", color="#eeeeee", lw=0.8); a.set_axisbelow(True)
a.scatter([p[0] for p in pts], [p[1] for p in pts], s=70, color=blue, edgecolor="white", linewidth=2, zorder=3)
for x, y, n in pts:
    a.annotate(n, (x, y), xytext=(7, -13 if n.startswith("Pause") else 4), textcoords="offset points", fontsize=9, color=txt)
a.axhline(100, color=sec, lw=0.8, ls="--"); a.text(92, 101.5, "100% = watched once through", fontsize=8, color=sec, ha="right")
a.axvspan(20, 35, color=blue, alpha=0.07); a.text(27.5, 8, "new target\n20–35 s", ha="center", fontsize=8.5, color=sec)
a.set_xlim(10, 100); a.set_ylim(0, 125)
a.set_xlabel("Video length (seconds)", color=sec, fontsize=10); a.set_ylabel("YouTube: average % watched", color=sec, fontsize=10)
a.set_title("Shorter videos get watched to the end", loc="left", fontsize=13, color=txt, fontweight="bold")
ig = sorted([(r["video"].split(" (")[0] + (" (2nd post)" if "second" in r["video"] else ""), int(r["ig_views"]))
             for r in rows if r["ig_views"]], key=lambda t: t[1])
b.barh([t[0] for t in ig], [t[1] for t in ig], color=blue, height=0.62)
for i, (n, v) in enumerate(ig): b.text(v + 30, i, f"{v:,}", va="center", fontsize=8.5, color=txt)
b.set_xlabel("Instagram views", color=sec, fontsize=10); b.tick_params(axis="y", length=0, labelsize=9, labelcolor=txt)
b.spines["left"].set_visible(False)
b.set_title("Instagram: short loops lead", loc="left", fontsize=13, color=txt, fontweight="bold")
fig.text(0.01, 0.01, "Source: studio/ANALYTICS/scoreboard.csv. YouTube points with fewer than 50 views left out. "
         "Small sample: a trend to test, not proof.", fontsize=8, color=sec)
plt.tight_layout(rect=(0, 0.03, 1, 1)); plt.savefig(out, facecolor="white")
