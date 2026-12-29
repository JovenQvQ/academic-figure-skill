"""Draw the result panels from summary.csv and assemble them with native diagram PDFs."""
import argparse
import csv
from io import BytesIO
from pathlib import Path

import matplotlib as mpl
from matplotlib import pyplot as plt
import numpy as np
from pypdf import PdfReader, PdfWriter, Transformation

from diagram import STYLES, INK
from experiment import ROOT, DATA, SIZES, METHODS

WIDTH, HEIGHT = 178, 121  # mm
MM = 72 / 25.4
TITLES = {"sum": "Block sum", "sample": "Top-left sample"}
MODES = ("original", "matched", "revised")


def load_table(path):
    records = {}
    with path.open(newline="") as stream:
        for r in csv.DictReader(stream):
            key = r["method"], int(r["k"]), r["digit"]
            if key in records:
                raise ValueError(f"Duplicate summary key {key}")
            count, slots, n = int(r["hits"]), int(r["slots"]), int(r["queries"])
            if slots != 5*n or not 0 <= count <= slots or n < 1:
                raise ValueError(f"Invalid denominator or hits for {key}")
            if float(r["recall_pct"]) != 100*count/slots:
                raise ValueError(f"Metric and counts disagree for {key}")
            records[key] = r
    expected = {(m, k, "all") for m in METHODS for k in SIZES}
    expected.update((m, 40, str(d)) for m in METHODS for d in range(10))
    if set(records) != expected:
        raise ValueError(f"Missing or extra keys: {set(records) ^ expected}")
    return records


def heading(fig, x, y, letter, title):
    fig.text(x/WIDTH, y/HEIGHT, letter, size=11, weight="bold", va="center")
    fig.text((x+6.7)/WIDTH, y/HEIGHT, title, size=9.3, weight="bold", va="center")


def axes(fig, left, width):
    ax = fig.add_axes((left/WIDTH, 13/HEIGHT, width/WIDTH, 49/HEIGHT))
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=2.8, pad=3, width=.65, labelsize=7.6)
    ax.set_axisbelow(True)
    return ax


def panels(mode, rows):
    original = mode == "original"
    palette = STYLES["original" if original else "matched"]
    markers = {"sum": "o", "sample": "^"} if original else {"sum": "D", "sample": "s"}
    fig = plt.figure(figsize=(WIDTH/25.4, HEIGHT/25.4))
    heading(fig, 1, 116.4, "a", "Two-stage retrieval with alternative descriptors")
    heading(fig, 1, 68, "b", "Recall by shortlist size")
    heading(fig, 93, 68, "c", "Recall by query digit at k = 40")
    left, right = axes(fig, 14, 70), axes(fig, 108, 66)
    left.set_xscale("log", base=2)
    left.set_xticks(SIZES, [str(k) for k in SIZES])
    left.set(xlim=(4.25, 190), ylim=(20, 104), yticks=(20, 40, 60, 80, 100),
             xlabel="Shortlist size (k)" if mode == "revised" else "Candidates (k)",
             ylabel="Recall@5 (%)")
    left.axvline(40, zorder=0, color="#98A6B2", lw=.65, ls=(0, (3, 3)))
    left.grid(axis="y", color="#DFE4E9", linewidth=.55)
    digits = np.arange(10)
    right.set(ylim=(9.65, -.65), yticks=digits, ylabel="Query digit", xlabel="Recall@5 (%)",
              xlim=(55, 101), xticks=(60, 70, 80, 90, 100))
    right.grid(axis="x", color="#DFE4E9", linewidth=.55)
    right.tick_params(axis="y", length=0, pad=4)
    right.spines["left"].set_visible(False)
    marks = []
    handles = []
    by_digit = {}

    def capture(panel, m, artist, group_ids):
        # Record actual artist coordinates with stable scientific keys, independent of legend text.
        for (x, y), (k, digit) in zip(artist.get_xydata(), group_ids, strict=True):
            entry = rows[m, k, digit]
            expected = (k, float(entry["recall_pct"])) if panel=="b" else (float(entry["recall_pct"]), int(digit))
            np.testing.assert_array_equal((x, y), expected)
            marks.append([panel, m, f"{k}/{digit}", x, y, entry["queries"], entry["hits"],
                          entry["slots"], "percentage"])

    for m in ("sum", "sample"):
        vals = [float(rows[m, k, "all"]["recall_pct"]) for k in SIZES]
        by_digit[m] = [float(rows[m, 40, str(d)]["recall_pct"]) for d in digits]
        style = "-" if m == "sum" else ("--" if original else ":")
        line, = left.plot(SIZES, vals, marker=markers[m], color=palette[m], ms=4.2, lw=1.55,
                          label=TITLES[m], ls=style, markeredgewidth=.55, zorder=3)
        handles.append(line)
        capture("b", m, line, [(k, "all") for k in SIZES])
        score = vals[SIZES.index(40)]
        offset = (-6, 4.5) if m == "sum" else (6, -10)
        left.annotate(f"{score:.1f}", (40, score), xytext=offset,
                      ha="right" if m == "sum" else "left", textcoords="offset points",
                      fontsize=7.7, weight="bold", color=palette[m], zorder=5)
        dots, = right.plot(by_digit[m], digits, marker=markers[m], color=palette[m],
                           ms=4.3, mew=.45, ls="none", zorder=3)
        capture("c", m, dots, [(40, str(d)) for d in digits])
    right.hlines(digits, by_digit["sample"], by_digit["sum"], color="#9DACBA", lw=1.25)
    fig.legend(handles=handles, loc="center right", bbox_to_anchor=(.997, 116.4/HEIGHT),
               ncol=2, fontsize=7.7, frameon=False, handlelength=1.9,
               borderaxespad=0, handletextpad=.52, columnspacing=1.25)
    return fig, marks


def render(mode, rows, source, target):
    target.mkdir(exist_ok=True, parents=True)
    with mpl.rc_context({"font.family": "DejaVu Sans", "font.size": 8, "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                         "axes.linewidth": .65, "axes.edgecolor": "#6B7986",
                         "pdf.fonttype": 42, "savefig.bbox": None}):
        fig, marks = panels(mode, rows)
        stream = BytesIO()
        fig.savefig(stream, format="pdf", metadata={"CreationDate": None})
        plt.close(fig)
    with (target/"marks.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["panel", "series", "point", "x", "y", "queries", "hits", "slots", "units"])
        writer.writerows(marks)
    # Position the vector diagram without rasterizing it or resizing the chart text.
    builder = PdfWriter()
    paper = builder.add_page(PdfReader(stream).pages[0])
    parts = PdfReader(source/"method.pdf").pages
    if len(parts) != 1:
        raise ValueError("Export one method panel")
    part = parts[0]
    box = part.cropbox
    w, h = float(box.width), float(box.height)
    scale = 176*MM / w
    if h*scale > 37.5*MM:
        raise ValueError("Method panel exceeds its space. Adjust the layout.")
    transform = (Transformation().translate(-float(box.left), -float(box.bottom))
                   .scale(scale).translate(MM, 92.7*MM-h*scale/2))
    paper.merge_transformed_page(part, transform)
    builder.add_metadata({"/Title": "Two-stage retrieval on UCI Optical Digits",
                         "/Subject": "Data by E. Alpaydin and C. Kaynak (1998), CC BY 4.0. "
                                     "doi:10.24432/C50P49. Derived retrieval example."})
    builder.write(target/"figure.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--methods", type=Path, default=ROOT, help="Folders with exported method.pdf files")
    parser.add_argument("--output", type=Path, default=ROOT, help="Destination for the three figure variants")
    parser.add_argument("--table", type=Path, default=DATA/"summary.csv")
    opts = parser.parse_args()
    records = load_table(opts.table)
    for m in MODES:
        render(m, records, opts.methods/m, opts.output/m)
        print(opts.output/m/"figure.pdf")
