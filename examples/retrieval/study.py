"""One worked query, a budget sweep and a matched comparison in a single vector figure."""

import argparse
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from pypdf import PdfReader, PdfWriter, Transformation

from diagram import blend, worked_query
from experiment import ROOT, coarse, distance
from study_plot import BLUE, INK, ORANGE, K, render

sys.path.insert(0, str(ROOT.parent))
from layouts.diagram import MM, SKILL, Figure, T

QUERY_ID = 5
METHODS = (
    ("sum", "Block sum", BLUE, "sky", "Sum four cells", 55),
    ("sample", "Top-left sample", ORANGE, "peach", "Keep one cell", 107),
)


def matrix(d, key, parent, x, y, size, values, hue, maximum):
    """Map each original cell count linearly to its fraction of the possible maximum."""
    side = int(np.sqrt(values.size))
    step = size / side
    d.group(key, (x, y, size, size), parent)
    for i, val in enumerate(values.ravel()):
        color = blend(hue, 0.055 + 0.945 * int(val) / maximum)
        gap = 0.4 if size > 20 else 0.12
        d.rule(
            f"{key}-{i}", (x + i % side * step, y + i // side * step, step - gap, step - gap), color, key
        )


def method():
    query, gallery, truth, outputs = worked_query(QUERY_ID, K)
    order = np.argsort(distance(query, gallery)[0], kind="stable")
    ranks = np.argsort(order) + 1
    np.testing.assert_array_equal(truth, order[:5])
    d = Figure(
        "retrieval", "Two-stage retrieval", "pipeline", None, 135, style={"family": "Arial", "ink": INK}
    )
    d.roles["peach"] = {"color": ORANGE, "fill": "#FFDBC6"}
    d.roles["sky"]["color"] = BLUE
    d.text("panel-a", (4, 4, 10, 14), "a", "panel", True, align="left")
    d.text("title", (17, 5, 140, 12), f"Two-stage retrieval at k = {K}", "stage", True, align="left")
    d.text("ranks", (350, 17, 123, 12), "Rank in the full search", "small", True)
    d.text("hits", (474, 17, 26, 12), "Hits", "small", True)

    matrix(d, "query", "page", 4, 57, 48, query, INK, 16)
    d.text("query-label", (4, 107, 48, 11), f"Query ID {QUERY_ID}", "label", True)
    d.text("query-size", (4, 118, 48, 11), "8 × 8")
    d.text("bypass", (120, 17, 100, 12), "Original 64 features", ink=d.mid)
    # The two methods share the search protocol. Their ranked candidates stay separate.
    for key, x, title, note, count in [
        ("select", 197, "Shortlist", "16 features", f"{len(gallery):,} to {K}"),
        ("rerank", 279, "Rerank", "64 features", f"{K} to 5"),
    ]:
        d.shape(key, (x, 35, 66, 92), None)
        d.text(key + "-title", (x, 69, 66, 12), title, "label", True, key)
        d.text(key + "-note", (x, 81, 66, 12), note, parent=key, ink=d.mid)
        for m, _, color, _, _, y in METHODS:
            d.text(key + "-" + m, (x, y - 6, 66, 12), count, "label", True, key, ink=color)
    d.arrow("query", "rerank", T, T, via=[(28, 30), (312, 30)])

    for m, name, color, hue, note, y in METHODS:
        d.shape(m, (73, y - 20, 108, 40), hue)
        matrix(d, m + "-map", m, 79, y - 14, 28, coarse(query, m), color, 64 if m == "sum" else 16)
        d.text(m + "-name", (110, y - 12, 69, 12), name, "label", True, m, ink=color)
        d.text(m + "-note", (110, y, 69, 12), note, parent=m)
        # Ranks 1 to 5 count as hits regardless of the digit of the returned item.
        result = "result-" + m
        d.group(result, (361, y - 20, 139, 40))
        selected = ranks[outputs[m]]
        for i, idx in enumerate(outputs[m]):
            rank = int(selected[i])
            tile = f"{result}-{i}"
            x = 361 + 22 * i
            shade = color if rank <= 5 else d.mid
            matrix(d, tile, result, x, y - 16, 19, gallery[idx], shade, 16)
            d.text(tile + "-rank", (x, y + 5, 19, 12), str(rank), "small", rank <= 5, result, ink=shade)
        hits = int((selected <= 5).sum())
        d.text(result + "-hits", (474, y - 7, 26, 14), f"{hits}/5", "stage", True, result, ink=color)
        start = 69 if m == "sum" else 93
        port = (y - 35) / 92
        d.arrow("query", m, (1, (start - 57) / 48), via=[(62, start), (62, y)], hue=hue)
        d.arrow(m, "select", end=(0, port), hue=hue)
        d.arrow("select", "rerank", (1, port), (0, port), hue=hue, name=m + "-candidates")
        d.arrow("rerank", result, (1, port), hue=hue)
    return d


def assemble(folder, source):
    """Place the cropped method and the fixed-size plot panels without rasterizing."""
    render(folder)
    with TemporaryDirectory() as td:
        path = Path(td) / "method.pdf"
        subprocess.run(
            ["drawio", "-x", "-f", "pdf", "--all-pages", "--crop", "-b", "0", "-o", path, source],
            check=True,
        )
        pages = PdfReader(path).pages
        if len(pages) != 1:
            raise ValueError("Choose a single-page draw.io method panel")
        top = pages[0]
        lower = PdfReader(folder / "plots.pdf").pages[0]
        width, height = map(float, [lower.mediabox.width, lower.mediabox.height])
        scale = width / float(top.mediabox.width)
        top_height = scale * float(top.mediabox.height)
        if abs(width - 178 * MM) > 0.05 or abs(top_height - 135) > 1.5:
            raise ValueError("Check the PDF crop and placement widths")
        writer = PdfWriter()
        writer.pdf_header = "%PDF-1.7"
        page = writer.add_blank_page(width=width, height=height + top_height + 3)
        page.merge_page(lower)
        page.merge_transformed_page(top, Transformation().scale(scale).translate(0, height + 3))
        writer.add_metadata(
            {
                "/Title": "Retrieving exact neighbors with two coarse descriptors",
                "/Subject": "UCI Optical Digits, E. Alpaydin and C. Kaynak (1998), CC BY 4.0. doi:10.24432/C50P49.",
            }
        )
        writer.write(folder / "figure.pdf")
    subprocess.run(
        ["pdftoppm", "-singlefile", "-png", "-r", "300", folder / "figure.pdf", folder / "figure"],
        check=True,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path, help="Fresh output folder")
    cli.add_argument("--method", type=Path, help="Use an edited copy of panel a at its original size")
    cli.add_argument("--source-only", action="store_true")
    args = cli.parse_args()
    out = args.directory.resolve()
    out.mkdir(parents=True)
    source = out / "method.drawio"
    if args.method:
        source.write_bytes(args.method.read_bytes())
    else:
        method().write(source)
    subprocess.run([sys.executable, SKILL / "scripts/check_drawio.py", source, "--strict"], check=True)
    if not args.source_only:
        assemble(out, source)
