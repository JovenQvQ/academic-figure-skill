"""Synthetic workflow demonstration only. Run with Python 3 and Matplotlib 3.6+."""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt

# Illustrative values in percentage points. No experiment is represented.
K = (5, 10, 20, 40, 80)
A = (43, 54, 60, 62, 63)
B = (48, 61, 71, 75, 76)
COLORS = ("#4E4973", "#A84310")
MARKERS = ("s", "D")
STYLES = (":", "-")
X_LABEL = "Shortlist size (k)"


def draw():
    fig, ax = plt.subplots(figsize=(90 / 25.4, 50 / 25.4), layout="constrained")
    for i, values in enumerate((A, B)):
        ax.plot(K, values, label=["Model A", "Model B"][i], color=COLORS[i],
                marker=MARKERS[i], markersize=4.5, linestyle=STYLES[i], linewidth=1.6)
    ax.set_xscale("log", base=2)
    ax.set_xticks(K, labels=[str(k) for k in K])
    ax.set(xlabel=X_LABEL, ylabel="Recall@5 (%)", ylim=(38, 82), yticks=range(40, 81, 10))
    ax.spines[["top","right"]].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#D8DCE0", linewidth=0.6)
    ax.tick_params(length=3, width=0.7)
    ax.legend(frameon=True, facecolor="white", framealpha=1, edgecolor="none", loc="lower right", handlelength=2.6)
    return fig, ax


if __name__ == "__main__":
    with mpl.rc_context({"font.size": 9, "pdf.fonttype": 42, "savefig.bbox": None,
                         "axes.linewidth": 0.7, "axes.labelcolor": "#202837"}):
        fig, ax = draw()
        for fmt in ("pdf", "png"):
            fig.savefig(Path(__file__).with_suffix("." + fmt), dpi=300)
        plt.close(fig)
