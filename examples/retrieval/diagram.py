"""Generate initial draw.io sources from the worked query. Use a fresh output folder."""
import argparse
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from experiment import inputs, coarse, distance, METHODS

INK = "#1B3045"
MUTED = "#41576B"
STYLES = {
    "original": {"sample": "#944267", "sum": "#007567", "outline": "#425973"},
    "matched": {"sample": "#4E4973", "sum": "#A84310", "outline": "#4E4973"},
}


def blend(color, weight):
    return "#" + "".join(f"{round(255 - (255-int(color[i:i+2],16))*weight):02X}"
                         for i in (1, 3, 5))


def worked_query(query_id=5, k=40):
    gallery, queries, _ = inputs()
    if not (0 <= query_id < len(queries) and 5 <= k <= len(gallery)):
        raise ValueError("Expected a valid query ID and at least five candidates")
    query = queries[query_id:query_id+1]
    full = distance(query, gallery)[0]
    truth = np.argsort(full, kind="stable")[:5]
    selected = {}
    for m in METHODS:
        scores = distance(coarse(query, m), coarse(gallery, m))[0]
        ids = np.argsort(scores, kind="stable")[:k]
        selected[m] = ids[np.lexsort((ids, full[ids]))][:5]
    return query, gallery, truth, selected


def build(mode):
    query, gallery, truth, selected = worked_query()
    palette = STYLES[mode]
    link = palette["outline"]
    doc = ET.Element("mxfile", host="drawio")
    page = ET.SubElement(doc, "diagram", id="method", name="Shortlist and rerank")
    model = ET.SubElement(page, "mxGraphModel", page="0", grid="0", background="#FFFFFF")
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")

    def node(key, parent, box, style, text=""):
        item = ET.SubElement(root, "mxCell", id=key, vertex="1", parent=parent,
                             style=style, value=text)
        x, y, w, h = box
        ET.SubElement(item, "mxGeometry", x=str(x), y=str(y), width=str(w),
                      height=str(h), attrib={"as": "geometry"})

    def group(key, parent, box):
        node(key, parent, box, "group;")

    def panel(key, parent, box, edge, base):
        node(key, parent, box, f"container=1;collapsible=0;rounded={int(mode=='original')};arcSize=10;"
             f"strokeColor={edge};fillColor={base};strokeWidth=2.2;")

    def text(key, parent, box, label, size=24, ink=INK, bold=False):
        node(key, parent, box, "text;align=center;verticalAlign=middle;html=0;"
             "strokeColor=none;fillColor=none;fontFamily=Helvetica;"
             f"fontSize={size};fontStyle={int(bold)};fontColor={ink};", label)

    def matrix(key, parent, x, y, arr, width, color, maximum, gap):
        n = int(np.sqrt(arr.size))
        step = width // n
        group(key, parent, (x, y, width, width))
        for i, v in enumerate(arr.ravel()):
            tint = blend(color, .07 + .93*int(v)/maximum)
            node(f"{key}-{i}", key, ((i%n)*step, (i//n)*step, step-gap, step-gap),
                 f"rounded=0;fillColor={tint};strokeColor=none;")

    def arrow(a, b, sy=.5, ty=.5, via=None, suffix=""):
        ports = f"exitX=1;exitY={sy};entryX=0;entryY={ty};"
        if via:
            ports = "exitX=0.5;exitY=0;entryX=0.5;entryY=0;"
        style = ("edgeStyle=orthogonalEdgeStyle;rounded=1;jettySize=auto;orthogonalLoop=1;"
                 f"strokeColor={link};strokeWidth=2.7;endArrow=block;endSize=9;endFill=1;"
                 f"html=1;{ports}fontFamily=Helvetica;fontSize=24;fontColor={INK};"
                 "labelBackgroundColor=#FFFFFF;")
        e = ET.SubElement(root, "mxCell", id=f"{a}-to-{b}{suffix}", source=a, target=b,
                          parent="1", edge="1", style=style,
                          value="&nbsp; Original 64 features &nbsp;" if via else "")
        geom = ET.SubElement(e, "mxGeometry", relative="1", attrib={"as": "geometry"})
        if via:
            waypoints = ET.SubElement(geom, "Array", attrib={"as": "points"})
            for x, y in via:
                ET.SubElement(waypoints, "mxPoint", x=str(x), y=str(y))

    # All counts are native vector cells. Each tile moves with its parent group.
    matrix("input", "1", 12, 120, query, 168, INK, 16, 1)
    text("input-title", "input", (0, 174, 168, 36), "8 × 8 input", 24, INK, True)
    for m, y, label in (("sum", 78, "Block sum"), ("sample", 218, "Top-left sample")):
        col = palette[m]
        panel(m, "1", (242, y, 328, 112), col, blend(col, .065))
        matrix(m+"-map", m, 14, 12, coarse(query, m), 88, col, 64 if m == "sum" else 16, 1)
        text(m+"-label", m, (105, 17, 219, 36), label, 25, col, True)
        text(m+"-note", m, (105, 55, 219, 34), "4 cells per block" if m=="sum"
             else "1 cell per block", 23, INK)
    for ident, x, title, count, features in (("shortlist", 642, "Shortlist", "3,823 → k", "16 features"),
                                              ("rank", 934, "Rerank", "k → 5", "64 features")):
        base = "#F1F5F8" if mode == "original" else "#F0EFFA"
        panel(ident, "1", (x, 89, 222, 230), link, base)
        text(ident+"-title", ident, (4, 37, 214, 42), title, 27, INK, True)
        text(ident+"-count", ident, (4, 94, 214, 42), count, 30, link)
        text(ident+"-features", ident, (4, 150, 214, 40), features, 24, MUTED)

    text("matches", "1", (1218, 16, 392, 40), "Top five at k = 40", 26, INK, True)
    for m, y in (("sum", 78), ("sample", 218)):
        key = "result-"+m
        group(key, "1", (1220, y, 392, 112))
        for n, idx in enumerate(selected[m]):
            color = palette[m] if idx in truth else "#8A939E"
            matrix(key+f"-{n}", key, 42+n*60, 0, gallery[idx], 56, color, 16, 0)
        count = int(np.isin(selected[m], truth).sum())
        text(key+"-count", key, (0, 63, 380, 39), f"{count} of 5 exact neighbors",
             24, palette[m], True)

    for m, loc in (("sum", 0), ("sample", 1)):
        center = 134 + loc * 140
        port = (center-89)/230
        arrow("input", m, (center-120)/168)
        arrow(m, "shortlist", .5, port)
        arrow("rank", "result-"+m, port, .5)
        arrow("shortlist", "rank", port, port, suffix="-"+m)
    arrow("input", "rank", via=[(96, 35), (1045, 35)])
    ET.indent(doc)
    return doc


def write_all(dest):
    for name in ("original", "matched", "revised"):
        model = build("original" if name == "original" else "matched")
        if name == "revised":
            model.find(".//mxCell[@id='rank-title']").set("value", "Exact rerank")
        path = dest/name/"method.drawio"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            ET.ElementTree(model).write(f, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    write_all(parser.parse_args().destination)
