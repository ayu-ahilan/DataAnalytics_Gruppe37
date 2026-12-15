"""Charts for the presentation slides, in the colour scheme of the slides.

Run after notebook 02 (needs the table 'analysis'):

    python -m src.slide_charts

Writes outputs/slide_chart_*.png.
"""
import matplotlib.pyplot as plt
import pandas as pd

from . import config
from .db import get_connection

INK, MUTED, BG, GRID = "#16202E", "#55606E", "#F6F4EF", "#DDD8CE"
BLUE, ORANGE = "#2E5E9E", "#D2631F"
REGIONS = [("German-speaking", BLUE, "German-speaking"), ("Romandy", ORANGE, "Romandy")]

plt.rcParams.update({
    "font.family": "Arial", "font.size": 28, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
})

FILTER = ("t.arr_scheduled IS NOT NULL AND t.cancelled = 0 AND t.arr_status = 'REAL' "
          "AND t.arr_delay_min BETWEEN -10 AND 180")
# big fonts: the charts are shown on a projector
FIG = (10.0, 6.0)
FUNNEL = [
    ("all train stops", "SELECT COUNT(*) FROM stops t"),
    ("after cleaning", f"SELECT COUNT(*) FROM stops t WHERE {FILTER}"),
    ("+ stations", f"SELECT COUNT(*) FROM stops t JOIN stations s ON s.bpuic = t.bpuic WHERE {FILTER}"),
    ("+ weather", "SELECT COUNT(*) FROM analysis"),
]


def delay_by_hour(conn, path):
    d = pd.read_sql("""
        SELECT region, CAST(strftime('%H', arr_scheduled) AS INT) AS hour,
               100.0 * AVG(arr_delay_min >= 3) AS share
        FROM analysis WHERE region IN ('German-speaking', 'Romandy')
        GROUP BY 1, 2""", conn)
    d = d[d.hour >= 5]  # night hours have too few trains
    fig, ax = plt.subplots(figsize=FIG)
    for a, b in [(6, 9), (16, 19)]:
        ax.axvspan(a - 0.5, b - 0.5, color=GRID, alpha=0.6, lw=0)
    top = d["share"].max() * 1.12
    for x in (7, 17):
        ax.text(x, top * 0.95, "Peak", ha="center", color=MUTED, fontsize=26)
    for region, col, label in REGIONS:
        s = d[d.region == region].sort_values("hour")
        ax.plot(s.hour, s.share, color=col, lw=5, marker="o", ms=8)
        last = s.iloc[-1]
        ax.text(last.hour + 0.4, last.share, label, color=col, fontsize=28, va="center", fontweight="bold")
    ax.set_xlim(4.5, 29.5); ax.set_ylim(0, top)
    ax.set_xticks(range(6, 24, 4)); ax.set_xticklabels([f"{h}:00" for h in range(6, 24, 4)])
    ax.set_ylabel("Late trains in %"); ax.set_xlabel("Planned arrival time")
    ax.grid(axis="y", color=GRID, lw=1); ax.set_axisbelow(True)
    ax.spines["bottom"].set_bounds(4.5, 23.5)
    plt.tight_layout(); plt.savefig(path, dpi=200); plt.close(fig)


def integration_funnel(conn, path):
    labels = [label for label, _ in FUNNEL][::-1]
    values = [conn.execute(q).fetchone()[0] / 1e6 for _, q in FUNNEL][::-1]
    fig, ax = plt.subplots(figsize=(8.0, 6.0))
    ax.barh(labels, values, color=[ORANGE] + [BLUE] * (len(values) - 1), height=0.6)
    for y, v in enumerate(values):
        ax.text(v + 0.12, y, f"{v:.2f} M", va="center", fontsize=32, color=INK, fontweight="bold")
    ax.set_xlim(0, max(values) * 1.38)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False); ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=32, labelcolor=INK)
    fig.text(0.03, 0.95, "Rows left after each step", fontsize=30, color=MUTED, ha="left", va="top")
    plt.tight_layout(rect=(0, 0, 1, 0.9)); plt.savefig(path, dpi=200); plt.close(fig)


def inherited_vs_gained(conn, path):
    d = pd.read_sql("""
        SELECT region,
               AVG(arr_delay_min >= 3) AS late,
               AVG(CASE WHEN arr_delay_min >= 3 THEN prev_dep_delay >= 3 END) AS late_already_before
        FROM analysis WHERE region IN ('German-speaking', 'Romandy') AND prev_dep_delay IS NOT NULL
        GROUP BY region""", conn).set_index("region")
    print(d)
    fig, ax = plt.subplots(figsize=FIG)
    for i, (region, col, label) in enumerate(REGIONS):
        before = 100 * d.loc[region, "late"] * d.loc[region, "late_already_before"]
        new = 100 * d.loc[region, "late"] - before
        ax.barh(i, before, color=col, height=0.55)
        ax.barh(i, new, left=before, color=col, alpha=0.35, height=0.55)
        ax.text(before + new + 0.2, i, f"{before + new:.1f} % late", va="center", fontsize=32,
                color=INK, fontweight="bold")
    ax.set_yticks([0, 1]); ax.set_yticklabels(["German-\nspeaking", "Romandy"])
    ax.set_xlabel("Late trains in %")
    ax.set_xlim(0, 12.5); ax.set_ylim(-0.6, 2.3)
    ax.text(0, 2.0, "\u25a0 dark = already late at the stop before", fontsize=30, color=INK)
    ax.text(0, 1.62, "\u25a0 light = new delay", fontsize=30, color=MUTED)
    ax.tick_params(axis="y", length=0, labelsize=32, labelcolor=INK); ax.spines["left"].set_visible(False)
    plt.tight_layout(); plt.savefig(path, dpi=200); plt.close(fig)


# ---- charts for the final presentation (read the result tables of notebook 04) ----
NICE = {"operator_group": "railway company", "log_station_size": "station size", "hour": "hour of day",
        "train_type_group": "train type", "peak": "peak hours", "precipitation": "rain amount",
        "temperature": "temperature", "weekend": "weekend", "wind": "wind"}


def model_comparison(path):
    d = pd.read_csv(config.OUTPUT_DIR / "04_cross_validation.csv", header=[0, 1], index_col=0)
    names = {"Baseline (always on time)": "Baseline", "Logistic regression": "Logistic\nregression",
             "Random forest": "Random\nforest", "Gradient boosting": "Gradient\nboosting"}
    mean, std = d[("ROC-AUC", "mean")], d[("ROC-AUC", "std")]
    fig, ax = plt.subplots(figsize=(10.0, 6.0))
    cols = [GRID if m.startswith("Baseline") else (ORANGE if m == "Gradient boosting" else BLUE) for m in mean.index]
    ax.bar([names[m] for m in mean.index], mean, yerr=std, color=cols, capsize=8, width=0.6,
           error_kw={"elinewidth": 2, "ecolor": INK})
    for i, v in enumerate(mean):
        ax.text(i, v + std.iloc[i] + 0.012, f"{v:.2f}", ha="center", fontsize=30, fontweight="bold", color=INK)
    ax.set_ylim(0.4, 0.8); ax.set_ylabel("ROC-AUC")
    ax.axhline(0.5, color=MUTED, lw=1.5, ls="--")
    ax.tick_params(axis="x", length=0, labelsize=26, labelcolor=INK)
    plt.tight_layout(); plt.savefig(path, dpi=200); plt.close(fig)


def importance_by_region(path):
    d = pd.read_csv(config.OUTPUT_DIR / "04_feature_importance_groups.csv", index_col=0)
    d = d.loc[[k for k in NICE if k in d.index and k not in ("wind", "weekend")], ["German-speaking", "Romandy"]]
    d = d.sort_values("Romandy")
    fig, ax = plt.subplots(figsize=(10.0, 6.4))
    y = range(len(d))
    ax.barh([i + 0.2 for i in y], d["German-speaking"], height=0.38, color=BLUE, label="German-speaking")
    ax.barh([i - 0.2 for i in y], d["Romandy"], height=0.38, color=ORANGE, label="Romandy")
    ax.set_yticks(list(y)); ax.set_yticklabels([NICE[k] for k in d.index])
    ax.set_xlabel("Importance (drop in ROC-AUC)")
    ax.tick_params(axis="y", length=0, labelsize=28, labelcolor=INK); ax.spines["left"].set_visible(False)
    ax.legend(frameon=False, fontsize=26, loc="lower center", bbox_to_anchor=(0.4, 1.0), ncol=2)
    plt.tight_layout(); plt.savefig(path, dpi=200); plt.close(fig)


def odds_ratios(path):
    d = pd.read_csv(config.OUTPUT_DIR / "04_logit_odds_ratios.csv", index_col=0)
    rows = [("peak", "Peak hours (German-sp.)"),
            ("C(region, Treatment('German-speaking'))[T.Romandy]", "Romandy (off-peak)"),
            ("C(region, Treatment('German-speaking'))[T.Romandy]:peak", "Extra peak effect Romandy"),
            ("precipitation", "Rain, per mm/h"),
            ("C(train_type_group, Treatment('S-Bahn'))[T.InterCity]", "InterCity vs. S-Bahn"),
            ("weekend", "Weekend")]
    fig, ax = plt.subplots(figsize=(10.0, 6.0))
    for i, (k, label) in enumerate(rows[::-1]):
        r = d.loc[k]; col = BLUE if r["Odds ratio"] >= 1 else ORANGE
        ax.plot([r["CI 2.5%"], r["CI 97.5%"]], [i, i], color=col, lw=4)
        ax.plot(r["Odds ratio"], i, "o", color=col, ms=16)
        ax.text(r["Odds ratio"], i + 0.22, f"{r['Odds ratio']:.2f}", ha="center", va="bottom",
                fontsize=28, fontweight="bold", color=INK)
    ax.axvline(1, color=MUTED, lw=2, ls="--")
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([l for _, l in rows[::-1]])
    ax.set_xlim(0.4, 2.4); ax.set_ylim(-0.5, 5.8); ax.set_xlabel("Odds ratio (1 = no effect)")
    ax.tick_params(axis="y", length=0, labelsize=26, labelcolor=INK); ax.spines["left"].set_visible(False)
    plt.tight_layout(); plt.savefig(path, dpi=200); plt.close(fig)


def main():
    conn = get_connection()
    config.OUTPUT_DIR.mkdir(exist_ok=True)
    delay_by_hour(conn, config.OUTPUT_DIR / "slide_chart_delay_by_hour.png")
    integration_funnel(conn, config.OUTPUT_DIR / "slide_chart_integration_funnel.png")
    inherited_vs_gained(conn, config.OUTPUT_DIR / "slide_chart_inherited_delay.png")
    model_comparison(config.OUTPUT_DIR / "slide_chart_model_comparison.png")
    importance_by_region(config.OUTPUT_DIR / "slide_chart_importance_by_region.png")
    odds_ratios(config.OUTPUT_DIR / "slide_chart_odds_ratios.png")
    print("slide charts written to", config.OUTPUT_DIR)


if __name__ == "__main__":
    main()
