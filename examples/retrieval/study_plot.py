"""Two quantitative panels for the retrieval study. All values come from summary.csv."""

import argparse
import sys
from pathlib import Path

import matplotlib as mpl
import numpy as np
from matplotlib import pyplot as plt

from experiment import DATA, ROOT, SIZES
from figures import load_table

sys.path.insert(0, str(ROOT.parents[1] / "skills/academic-figure/scripts"))
from figure_style import resolve

WIDTH, HEIGHT = 178, 76  # millimetres
INK = "#23384B"
SWEEP = resolve(
    "comparison",
    96,
    keys=["sum", "sample"],
    view="sweep",
    style={"family": "Arial", "ink": INK},
    preset="none",
)
PARITY = resolve("comparison", 76, keys=["sample", "sum"], view="parity", style=SWEEP, preset="none")
ROLES = SWEEP["theme"]["roles"]
BLUE, ORANGE = ROLES["sum"]["color"], ROLES["sample"]["color"]
if SWEEP["warnings"] or PARITY["warnings"]:
    raise ValueError(SWEEP["warnings"] + PARITY["warnings"])
K = 40


def _axes(fig, left, width):
    ax = fig.add_axes([left / WIDTH, 12 / HEIGHT, width / WIDTH, 55 / HEIGHT])
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=2.7, pad=3, width=0.65, labelsize=7.5)
    ax.set_axisbelow(True)
    return ax


def _recall(rows, method, k, digit="all"):
    return float(rows[method, k, str(digit)]["recall_pct"])


def _sweep(ax, rows):
    ax.set_xscale("log", base=2)
    ax.set_xticks(SIZES, [str(k) for k in SIZES])
    ax.set(
        xlim=(4.28, 188),
        ylim=(20, 105),
        yticks=range(20, 101, 20),
        xlabel="Shortlist size k (base-2 log scale)",
        ylabel="Recall@5 (%)",
    )
    ax.grid(axis="y", color="#DDE5EB", linewidth=0.55)
    ax.axvline(K, color="#8FA0AC", lw=0.75, ls=(0, (3, 3)), zorder=1)
    for method, name, anchor, offset in [
        ("sum", "Block sum", (7.8, 71), (-6, 5)),
        ("sample", "Top-left sample", (17, 34), (6, -12)),
    ]:
        role = ROLES[method]
        hue, marker, pattern = role["color"], role["marker"], role["line"]
        values = [_recall(rows, method, k) for k in SIZES]
        (line,) = ax.plot(
            SIZES,
            values,
            marker=marker,
            ls=pattern,
            color=hue,
            lw=1.45,
            ms=4.6,
            mec="white",
            mew=0.65,
            label=name,
            zorder=3,
        )
        np.testing.assert_array_equal(line.get_xydata(), [(k, _recall(rows, method, k)) for k in SIZES])
        ax.text(*anchor, name, ha="center", va="center", color=hue, weight="bold")
        score = _recall(rows, method, K)
        ax.annotate(
            f"{score:.1f}%",
            (K, score),
            xytext=offset,
            textcoords="offset points",
            ha="right" if method == "sum" else "left",
            fontsize=8.5,
            weight="bold",
            color=hue,
        )
    ax.get_xticklabels()[SIZES.index(K)].set_weight("bold")


def _parity(ax, rows):
    ticks = range(60, 101, 10)
    ax.set(
        xlim=(57, 101),
        ylim=(57, 101),
        xticks=ticks,
        yticks=ticks,
        xlabel="Top-left sample recall@5 (%)",
        ylabel="Block sum recall@5 (%)",
    )
    ax.set_aspect(**PARITY["axes"])
    limits = [57, 101]
    ax.fill_between(limits, limits, 101, color="#F0F7FC", linewidth=0)
    ax.fill_between(limits, 57, limits, color="#FFF8F2", linewidth=0)
    ax.plot(limits, limits, lw=0.8, ls=(0, (4, 2)), color="#8695A1")
    ax.text(83.5, 79.5, "Equal recall", rotation=45, ha="center", va="center", fontsize=7.5)
    # Keep every paired value at its measured coordinates. Only labels move, in points.
    offsets = [
        (17, -2),
        (15, 2),
        (-18, -1),
        (-9, 1),
        (-13, 8),
        (14, -1),
        (-9, 8),
        (15, -7),
        (9, 1),
        (-9, -7),
    ]
    digits = range(10)
    x_method, y_method = PARITY["active_roles"]
    for d in digits:
        if rows[x_method, K, str(d)]["queries"] != rows[y_method, K, str(d)]["queries"]:
            raise ValueError(f"Different query counts for digit {d}")
    x = [_recall(rows, x_method, K, d) for d in digits]
    y = [_recall(rows, y_method, K, d) for d in digits]
    points = ax.scatter(x, y, s=22, color=INK, edgecolor="white", lw=0.55, zorder=4)
    np.testing.assert_array_equal(
        points.get_offsets(),
        [(_recall(rows, "sample", K, d), _recall(rows, "sum", K, d)) for d in digits],
    )
    for d, point, delta in zip(digits, points.get_offsets(), offsets, strict=True):
        leader = {"arrowstyle": "-", "lw": 0.6, "color": "#60798C", "shrinkA": 0, "shrinkB": 2.7}
        ax.annotate(
            str(d),
            point,
            xytext=delta,
            textcoords="offset points",
            ha="center",
            va="center",
            fontsize=7.5,
            weight="bold",
            arrowprops=leader if np.hypot(*delta) > 10 else None,
        )


def render(target: Path):
    """Export the lower row at placement size, with embedded fonts and a 300 dpi preview."""
    rows = load_table(DATA / "summary.csv")
    target.mkdir(exist_ok=True, parents=True)
    style = {
        **SWEEP["rc"],
        "font.family": [SWEEP["theme"]["family"], "DejaVu Sans"],
        "font.size": 8,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.linewidth": 0.65,
        "axes.edgecolor": "#687F91",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "pdf.fonttype": 42,
        "savefig.bbox": None,
    }
    with mpl.rc_context(style):
        fig = plt.figure(figsize=(WIDTH / 25.4, HEIGHT / 25.4))
        try:
            for start, letter, title in [
                (4, "b", "Recall by shortlist size"),
                (288, "c", f"Recall by query digit at k = {K}"),
            ]:
                for x, text, size in [(start, letter, 10), (start + 13, title, 9.5)]:
                    fig.text(
                        x * 25.4 / (72 * WIDTH),
                        1 - 4 / HEIGHT,
                        text,
                        weight="bold",
                        size=size,
                        va="center",
                    )
            _sweep(_axes(fig, 13, 83), rows)
            _parity(_axes(fig, 118, 55), rows)
            fig.savefig(target / "plots.pdf", metadata={"CreationDate": None})
            fig.savefig(target / "plots.png", dpi=300)
        finally:
            plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    render(parser.parse_args().target)
