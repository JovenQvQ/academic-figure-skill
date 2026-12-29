"""A paired analysis of the same 1,797 queries at k=40."""
import csv

import matplotlib as mpl
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

from experiment import DATA, ROOT
from diagram import INK, STYLES, blend


def paired_counts(path):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    ids = [int(r["query_id"]) for r in rows]
    if sorted(ids) != list(range(1797)):
        raise ValueError("Expected one row for each test query")
    sample, block = [np.array([int(r[m+"_40"]) for r in rows]) for m in ("sample", "sum")]
    if np.any((block < 0) | (sample < 0) | (block > 5) | (sample > 5)):
        raise ValueError("Hit counts must be in 0 through 5")
    matrix = np.zeros((6, 6), dtype=int)
    np.add.at(matrix, (block, sample), 1)
    deltas = np.arange(-5, 6)
    counts = np.array([np.count_nonzero(block-sample == d) for d in deltas])
    np.testing.assert_array_equal(counts, [np.trace(matrix, offset=-int(d)) for d in deltas])
    return matrix, deltas, counts


def color(delta):
    if delta == 0:
        return "#68798B"
    return STYLES["original"]["sum" if delta > 0 else "sample"]


def make_plot(matrix, deltas, counts):
    width, height = 178, 82
    fig = plt.figure(figsize=(width/25.4, height/25.4))
    for x, letter, title in [(1, "a", "Exact neighbors recovered"), (87, "b", "Difference within each query")]:
        fig.text(x/width, .94, letter, size=11, weight="bold", va="center")
        fig.text((x+6.5)/width, .94, title, size=9.3, weight="bold", va="center")

    ax = fig.add_axes((14/width, 14/height, 57/width, 57/height))
    ax.set(xlim=(-.5, 5.5), ylim=(-.5, 5.5), xticks=range(6), yticks=range(6),
           xlabel="Top-left sample (hits)", ylabel="Block sum (hits)")
    ax.tick_params(length=0, pad=4, labelsize=7.7)
    ax.spines[:].set_visible(False)
    # Hue encodes sign only. All cells display their exact counts.
    for (row, col), value in np.ndenumerate(matrix):
        base = color(row-col)
        ax.add_patch(Rectangle((col-.49, row-.49), .98, .98,
                               facecolor=blend(base, .145), edgecolor="none"))
        ax.text(col, row, str(value), va="center", ha="center", color=INK,
                size=8.6, weight="bold" if row == col else "normal")
    bar = fig.add_axes((97/width, 14/height, 79/width, 57/height))
    bar.set(ylim=(0, 820), yticks=(0, 200, 400, 600, 800), xticks=deltas,
            xlim=(-5.6, 5.6), ylabel="Queries", xlabel="Block sum hits − top-left sample hits")
    bar.spines[["top", "right"]].set_visible(False)
    bar.tick_params(labelsize=7.6, length=2.5, width=.65)
    bar.set_axisbelow(True)
    bar.grid(axis="y", linewidth=.55, color="#DFE4E9")
    rects = bar.bar(deltas, counts, width=.74, color=[color(d) for d in deltas])
    bar.bar_label(rects, labels=[str(c) for c in counts], fontsize=7.5, padding=2)
    np.testing.assert_array_equal([r.get_height() for r in rects], counts)
    return fig


def render(path, target):
    matrix, deltas, counts = paired_counts(path)
    target.mkdir(exist_ok=True, parents=True)
    with (target/"counts.csv").open("w", newline="") as stream:
        rows = csv.writer(stream, lineterminator="\n")
        rows.writerow(["block_sum_hits", "sample_hits", "difference", "queries"])
        for (row, col), n in np.ndenumerate(matrix):
            rows.writerow([row, col, row-col, n])
    with mpl.rc_context({"font.family": "DejaVu Sans", "font.size": 8, "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                         "axes.linewidth": .65, "axes.edgecolor": "#6B7986",
                         "pdf.fonttype": 42, "savefig.bbox": None}):
        fig = make_plot(matrix, deltas, counts)
        fig.savefig(target/"figure.pdf", metadata={"CreationDate": None,
                    "Title": "Paired retrieval outcomes at k=40",
                    "Subject": "Derived from UCI Optical Digits by E. Alpaydin and C. Kaynak, "
                               "1998. CC BY 4.0. doi:10.24432/C50P49."})
        plt.close(fig)
    print("More, equal, fewer hits for block sums:", counts[deltas>0].sum(),
          counts[deltas==0].sum(), counts[deltas<0].sum())


if __name__ == "__main__":
    render(DATA/"per_query.csv", ROOT/"paired")
