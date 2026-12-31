"""Verify the supplied examples. Run without Python's -O optimization."""
import argparse
import csv
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import numpy as np
from matplotlib import pyplot as plt
from PIL import Image, ImageChops
from pypdf import PdfReader

from experiment import DATA, ROOT, inputs
from figures import MODES, load_table, panels

CHECKS = ROOT.parents[1] / "skills" / "academic-figure" / "scripts"


def check(name, *args):
    subprocess.run([sys.executable, CHECKS/name, *args], check=True, cwd=ROOT)


def recompute():
    """Use direct differences and count ranks, independent of the production sort/rerank."""
    g, q, digit = inputs()
    rows = np.genfromtxt(DATA/"per_query.csv", names=True, delimiter=",", dtype=int)
    np.testing.assert_array_equal(rows["query_id"], np.arange(len(q)))
    np.testing.assert_array_equal(rows["digit"], digit)
    original = np.arange(len(g))
    expected = np.zeros((2, 6, len(q)), dtype=int)
    for i, query in enumerate(q):
        diff = g-query
        squared = np.einsum("ij,ij->i", diff, diff)
        ids = np.argsort(squared, kind="stable")[:5]
        pixels = diff.reshape(-1, 8, 8)
        parts = [pixels[:, a::2, b::2] for a in range(2) for b in range(2)]
        for m, values in enumerate((parts[0], sum(parts))):
            dist = np.einsum("ijk,ijk->i", values, values)
            tied = (dist[:, None] == dist[ids]) & (original[:, None] < ids)
            ranks = 1 + ((dist[:, None] < dist[ids]) | tied).sum(axis=0)
            expected[m, :, i] = (ranks[None, :] <= np.array([5,10,20,40,80,160])[:,None]).sum(1)
    table = load_table(DATA/"summary.csv")
    for ix, method in enumerate(("sample", "sum")):
        for j, k in enumerate((5,10,20,40,80,160)):
            counts = expected[ix, j]
            np.testing.assert_array_equal(counts, rows[f"{method}_{k}"])
            for d in (["all", *range(10)] if k == 40 else ["all"]):
                r = table[method, k, str(d)]
                part = counts if d == "all" else counts[digit == d]
                assert len(part) == int(r["queries"]) and sum(part) == int(r["hits"])
    with (ROOT/"paired"/"counts.csv").open() as f:
        grid = list(csv.DictReader(f))
    cells = {(int(r["block_sum_hits"]), int(r["sample_hits"])) for r in grid}
    assert len(grid) == 36 and cells == set(np.ndindex((6, 6)))
    for r in grid:
        b, s = int(r["block_sum_hits"]), int(r["sample_hits"])
        assert int(r["difference"]) == b-s
        assert int(r["queries"]) == np.sum((expected[1,3] == b) & (expected[0,3] == s))
    print("Recomputed all 21,564 query-level outcomes, 32 summaries and 36 paired counts.", flush=True)
    return table


def diagrams_and_marks(table):
    baseline = None
    axes_before = None
    for mode in MODES:
        path = ROOT/mode
        graph = ET.parse(path/"method.drawio")
        edges = [(e.get("id"), e.get("source"), e.get("target"))
                 for e in graph.findall(".//mxCell[@edge='1']")]
        assert len(edges) == 9
        # The restyle is allowed to change style attributes only. The final
        # revision also changes the rank title, checked separately below.
        for cell in graph.findall(".//mxCell"):
            cell.attrib.pop("style", None)
            if mode == "revised" and cell.get("id") == "rank-title":
                assert cell.get("value") == "Exact rerank"
                cell.set("value", "Rerank")
        content = ET.tostring(graph.getroot())
        if baseline is None:
            baseline = content
        assert baseline == content
        check("check_drawio.py", path/"method.drawio", "--strict")
        fig, _ = panels(mode, table)
        axes = [(ax.get_xscale(), ax.get_yscale(), ax.get_xlim(), ax.get_ylim(),
                 tuple(ax.get_xticks()), tuple(ax.get_yticks())) for ax in fig.axes]
        assert axes[0][0] == "log" and axes[1][0] == "linear"
        if axes_before is None:
            axes_before = axes
        assert axes_before == axes
        plt.close(fig)
        with (path/"marks.csv").open() as f:
            marks = list(csv.DictReader(f))
        keys = set()
        for mark in marks:
            k, group = mark["point"].split("/")
            key = (mark["series"], int(k), group)
            r = table[key]
            keys.add(key)
            p = float(r["recall_pct"])
            assert mark["panel"] == ("b" if group == "all" else "c")
            xy = (int(k), p) if group == "all" else (p, int(group))
            assert (float(mark["x"]), float(mark["y"])) == xy
            assert all(mark[c] == r[c] for c in ("queries", "hits", "slots"))
        assert keys == set(table) and len(marks) == len(keys)
        if mode != "original":
            check("compare_values.py", "original/marks.csv", path/"marks.csv",
                  "--key", "panel", "series", "point", "--numeric", "x", "y", "queries", "hits", "slots")
    check("check_drawio.py", "revised/method.drawio", "--before", "matched/method.drawio",
          "--only-label", "method", "rank-title", "--strict")


def check_study(table):
    """Verify IDs, displayed ranks, and both views against independently checked counts."""
    from study import QUERY_ID, method
    from study_plot import K, _parity, _sweep
    from experiment import SIZES

    path = ROOT / "study"
    check("check_drawio.py", path/"method.drawio", "--strict")
    with TemporaryDirectory() as tmp:
        built = Path(tmp)/"method.drawio"
        method().write(built)
        assert built.read_bytes() == (path/"method.drawio").read_bytes()
    tree = ET.parse(path/"method.drawio")
    labels = {c.get("id"): c.get("value") for c in tree.iter("mxCell")}
    g,q,_ = inputs()
    diff = g - q[QUERY_ID]
    full = np.square(diff).sum(axis=1)
    ranks = np.argsort(np.argsort(full, kind="stable")) + 1
    blocks = diff.reshape(-1,4,2,4,2)
    for key, delta in [("sum",blocks.sum((2,4))), ("sample",blocks[:,:,0,:,0])]:
        candidates = np.argsort(np.square(delta).sum((1,2)), kind="stable")[:K]
        expected = np.sort(ranks[candidates])[:5]
        observed = [int(labels[f"result-{key}-{i}-rank"]) for i in range(5)]
        np.testing.assert_array_equal(expected, observed)
        assert labels[f"result-{key}-hits"] == f"{sum(expected<=5)}/5"
    fig, (sweep, paired) = plt.subplots(1, 2)
    try:
        _sweep(sweep,table)
        _parity(paired,table)
        fig.canvas.draw()
        assert sweep.get_xscale() == "log"
        np.testing.assert_allclose(np.diff(sweep.xaxis.get_transform().transform(SIZES)),1)
        for line,key in zip(sweep.lines[1:],("sum","sample"),strict=True):
            np.testing.assert_allclose(line.get_xydata(), [
                [k,float(table[key,k,"all"]["recall_pct"])] for k in SIZES])
        points = paired.collections[-1].get_offsets()
        np.testing.assert_allclose(points, [
            [float(table[m,K,str(i)]["recall_pct"]) for m in ("sample","sum")] for i in range(10)])
        assert (points[:,1] > points[:,0]).all()
        assert paired.get_xlim() == paired.get_ylim() and paired.get_aspect() == 1
        assert np.all((points>=paired.get_xlim()[0]) & (points<=paired.get_xlim()[1]))
    finally:
        plt.close(fig)
    pdf = PdfReader(path/"figure.pdf")
    page = pdf.pages[0]
    assert len(pdf.pages) == 1 and not page.images
    assert abs(float(page.mediabox.width)*25.4/72 - 178) < .01
    text = page.extract_text()
    for label in ("90.8%", "75.6%", "Equal recall", "3/5", "5/5", "Query ID 5"):
        assert label in text, label
    print("Verified study source, ten returned ranks, twelve sweep points and ten matched pairs.")


def render_pdfs(refresh):
    renders = {}
    with TemporaryDirectory() as tmp:
        for mode in (*MODES, "paired"):
            pdf = ROOT/mode/"figure.pdf"
            doc = PdfReader(pdf)
            assert len(doc.pages) == 1
            page = doc.pages[0]
            np.testing.assert_allclose(np.array([float(page.mediabox.width), float(page.mediabox.height)])
                                       *25.4/72, [178, 82 if mode == "paired" else 121], atol=.01)
            assert not page.images
            labels = page.extract_text()
            if mode == "paired":
                assert "715" in labels and "393" in labels
            else:
                assert "90.8" in labels and "75.6" in labels
                assert ("Exact rerank" in labels) == (mode == "revised")
                assert ("Shortlist size (k)" in labels) == (mode == "revised")
            subprocess.run(["pdftoppm", "-singlefile", "-png", "-r", "300", pdf, Path(tmp)/mode],
                           check=True)
            renders[mode] = Image.open(Path(tmp)/(mode+".png")).convert("RGB")
    # Narrow regions in normalized page coordinates. Require both labels to change.
    diff = ImageChops.difference(renders["matched"], renders["revised"])
    w, h = diff.size
    for rect in [(.58,.19,.70,.23), (.19,.93,.36,.98)]:
        box = tuple(round(a*b) for a,b in zip(rect, (w,h,w,h)))
        assert diff.crop(box).getbbox() is not None, "Expected label did not change"
        diff.paste((0,0,0), box)
    assert diff.getbbox() is None, f"Unexpected changed pixels at {diff.getbbox()}"
    if refresh:
        for mode, image in renders.items():
            image.save(ROOT/mode/"figure.png", dpi=(300,300))
    print("Verified dimensions and live text in the three editing examples and paired analysis.")
    print("Only the two requested label regions changed between the matched and revised examples.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previews", action="store_true", help="Refresh the PNGs after all checks pass")
    opts = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    checked = recompute()
    diagrams_and_marks(checked)
    check_study(checked)
    render_pdfs(opts.previews)
