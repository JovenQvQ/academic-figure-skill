"""Rebuild the palette examples and editable draw.io book in a new directory. See index.html for sources."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import matplotlib as mpl
from matplotlib import pyplot as plt
from pypdf import PdfReader, PdfWriter, Transformation

HERE = Path(__file__).resolve().parent
CHECKS = HERE.parents[1] / "skills" / "academic-figure" / "scripts"
sys.path[:0] = [str(CHECKS), str(HERE.parent / "retrieval")]
from figure_style import resolve, PALETTES
from drawio_symbol import insert_symbol
from figures import load_table
from experiment import SIZES, DATA

MM = 72 / 25.4
SCALE = 4  # editor units per point


BOOK = json.loads(PALETTES.read_text())
ROLES = ("planner", "dag", "router", "cloud", "edge")


def diagram_plan(width, palette="garden"):
    # Pin typography for reproducibility. The palette comes from the skill.
    theme = json.loads((HERE / "routing-theme.json").read_text())
    plan = resolve("routing", width, keys=ROLES, style=theme, palette=palette,
                   preset="none", canvas=width * MM * SCALE)
    if plan["warnings"]:
        raise ValueError(plan["warnings"])
    return plan


def framework(plan):
    """HybridFlow, Algorithm 1 through the choice of executor. DAG is illustrative."""
    doc = ET.Element("mxfile", host="drawio")
    page = ET.SubElement(doc, "diagram", id="hybridflow", name="Routing one ready subtask")
    t = plan["theme"]
    roles = t["roles"]
    ink, secondary, paper = t["ink"], t["secondary"], t["paper"]
    mm = plan["width_mm"]
    small = plan["layout"].startswith("stack")
    w, h = mm * MM, 225 if small else 126
    model = ET.SubElement(page, "mxGraphModel", grid="0", page="0", background=paper)
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    font, strokes = plan["drawio"]["fontSize"], plan["drawio"]["strokeWidth"]
    base = "html=0;whiteSpace=wrap;spacing=0;verticalAlign=middle;"
    container = "container=1;collapsible=0;"
    clear = "strokeColor=none;fillColor=none;"

    def vertex(key, box, style, value="", parent="1"):
        cell = ET.SubElement(root, "mxCell", id=key, parent=parent, vertex="1",
                             style=style, value=value)
        attrs = {k: f"{v*SCALE:.2f}" for k, v in zip(("x","y","width","height"), box)}
        ET.SubElement(cell, "mxGeometry", attrib={"as":"geometry", **attrs})

    def label(key, box, value, size="label", bold=False, color=ink, parent="1", align="center"):
        vertex(key, box, "text;" + base + clear + f"align={align};fontFamily={t['family']};"
               f"fontSize={font[size]};fontStyle={int(bold)};fontColor={color};", value, parent)

    def panel(key, box):
        color, fill = roles[key]["color"], roles[key]["fill"]
        vertex(key, box, container + "rounded=1;arcSize=12;"
               f"strokeWidth={strokes['border']};strokeColor={color};fillColor={fill};"
               f"fillOpacity={plan['drawio']['fillOpacity']};")

    def arrow(src, dst, start, end, bend=False, parent="1", color=secondary, thin=False):
        ports = f"exitX={start[0]};exitY={start[1]};entryX={end[0]};entryY={end[1]};"
        routing = "edgeStyle=orthogonalEdgeStyle;orthogonalLoop=1;jettySize=auto;" if bend else "edgeStyle=none;"
        style = (routing + "rounded=1;endArrow=classic;endFill=1;"
                 f"strokeColor={color};strokeWidth={strokes['border' if thin else 'connector']};"
                 f"endSize={10 if thin else 13};{ports}")
        edge = ET.SubElement(root, "mxCell", id=src+"-to-"+dst, edge="1", parent=parent,
                             source=src, target=dst, style=style)
        ET.SubElement(edge, "mxGeometry", relative="1", attrib={"as":"geometry"})

    def heading(key, x, y, span, numeral, title):
        label(key+"-num", (x,y,14,15), numeral, "stage", True, secondary, align="left")
        label(key+"-title", (x+16,y,span-16,15), title, "stage", True, align="left")
        vertex(key+"-rule", (x,y+18,span,.6), "strokeColor=none;fillColor=#A9BBC7;")

    def endpoint(key, x, y, width, title, model_name):
        role = t["roles"][key]
        panel(key, (x,y,width,32))
        label(key+"-title", (32,4,width-36,12), title, bold=True, parent=key)
        label(key+"-model", (32,16,width-36,12), model_name, "small", parent=key)
        if key not in plan["icon_candidates"]:
            return
        size = 23 * strokes["icon"]
        insert_symbol(root, key, parent=key, key=key+"-icon", ink=ink, size=size,
                      x=18*SCALE-size/2, y=16*SCALE-size/2, single=True, accent=role["accent"])

    # Stage I. The four numbered nodes illustrate a fork and a join.
    vertex("paper", (0,0,w,h), container + f"strokeColor=none;fillColor={paper};movable=0;")
    right, left, top, bottom = (1,.5), (0,.5), (.5,0), (.5,1)
    # Each stage owns its background and components. Only the handoff crosses groups.
    split_x, split_y = (0,96) if small else (213,0)
    bands = plan["treatment"] == "stages"
    for key, role, box in [
            ("stage-1", "planner", (0,0,w if small else 208,93.5 if small else h)),
            ("stage-2", "router", (split_x,split_y,w-split_x,h-split_y))]:
        tint = roles[role]["wash"] if bands else "none"
        vertex(key,box,container + f"rounded=1;arcSize=7;strokeColor=none;fillColor={tint};")
    heading("decompose", 4, 2, w-8 if small else 198, "I", "Task decomposition")
    cy, px, gx = (62, 55, 139) if small else (75, 46, 116)
    label("query", (2,cy-14,32,28), "User\nquery")
    panel("planner", (px,cy-16,52,32))
    label("planner-name", (0,4,52,12), "Planner", bold=True, parent="planner")
    label("planner-model", (0,16,52,12), "SLM", "small", parent="planner")
    panel("dag", (gx,cy-39,86,69))
    label("dag-name", (0,1.5,86,12), "Subtask DAG", "small", True, parent="dag")
    for n, (cx, dy) in enumerate([(13,0),(43,-16),(43,16),(73,0)], 1):
        vertex(f"t{n}", (cx-7,32+dy,14,14), "ellipse;" + base +
               f"strokeColor={secondary};strokeWidth={strokes['border']};fillColor={paper};"
               f"fontFamily={t['family']};fontColor={ink};fontSize={font['small']};",
               str(n), "dag")
    for n, side in (("t2", .25), ("t3", .75)):
        arrow("t1", n, (.933,side), (.067,1-side), parent="dag", thin=True)
        arrow(n, "t4", (.933,1-side), (.067,side), parent="dag", thin=True)
    arrow("query", "planner", right, left)
    arrow("planner", "dag", right, (0,39/69))

    # Stage II. Resource use conditions the routing decision. Equality goes to edge.
    rx, ry = (131, 127) if small else (261, 56)
    heading("route", 4 if small else 217, 98 if small else 2, 140 if small else w-221,
            "II", "Budget-adaptive routing")
    panel("router", (rx,ry,102,38))
    label("router-name", (0,5,102,13), "Router", bold=True, parent="router")
    label("decision", (0,19,102,13), "Utility > threshold?", parent="router")
    if small:
        label("resources", (4,130,100,32), "Current resource use", "small", color=secondary)
        label("ready", (183,98,56,24), "Ready\nsubtask", "small", color=secondary)
        arrow("dag", "router", bottom, top)
        arrow("resources", "router", right, left)
        endpoint("cloud", 8, 188, 95, "Cloud", "LLM")
        endpoint("edge", 138, 188, 95, "Edge", "SLM")
        arrow("router", "cloud", (.25,1), top, bend=True)
        arrow("router", "edge", ((185.5-rx)/102,1), top)
        label("yes", (74,164,34,11), "Yes", "small", True)
        label("no", (189,171,24,11), "No", "small", True)
    else:
        label("resources", (259,24,106,15), "Current resource use", "small", color=secondary)
        label("ready", (214,48,47,24), "Ready\nsubtask", "small", color=secondary)
        arrow("dag", "router", (1,39/69), left)
        arrow("resources", "router", bottom, top)
        endpoint("cloud", 416, 32, 84, "Cloud", "LLM")
        endpoint("edge", 416, 86, 84, "Edge", "SLM")
        arrow("router", "cloud", (1,.25), left, bend=True)
        arrow("router", "edge", (1,.75), left, bend=True)
        label("yes", (387,33,27,12), "Yes", "small", True)
        label("no", (387,87,27,12), "No", "small", True)
    for cell in root:
        key = cell.get("id")
        if cell.get("parent") != "1" or key == "paper":
            continue
        if key in ("stage-1","stage-2","dag-to-router"):
            cell.set("parent","paper")
        elif key.startswith("decompose-") or key in ("query","planner","dag","query-to-planner","planner-to-dag"):
            cell.set("parent","stage-1")
        else:
            cell.set("parent","stage-2")
            for point in cell.iter():
                for dim, offset in (("x",split_x), ("y",split_y)):
                    if dim in point.attrib:
                        point.set(dim,str(float(point.get(dim))-offset*SCALE))
    ET.indent(doc)
    return ET.ElementTree(doc)


def add_examples(out):
    """Provide individual editable files plus a single portable book with named tabs."""
    doc = ET.Element("mxfile", host="drawio")
    pages = []
    for palette in [*BOOK["schemes"], "blank"]:
        for width,mm in [("wide",178),("column",85)]:
            tag = width if palette=="garden" else palette+"-"+width
            name = "Your icons" if palette=="blank" else palette.title()
            plan = diagram_plan(mm, "garden" if palette=="blank" else palette)
            if palette=="blank":
                plan["icon_candidates"] = []
            model = framework(plan)
            page = model.find("diagram")
            page.set("id",tag)
            page.set("name",f"{name} · {mm} mm")
            model.write(out/(tag+".drawio"), encoding="utf-8", xml_declaration=True)
            (out/(tag+".json")).write_text(json.dumps(plan, indent=2)+"\n")
            doc.append(page)
            pages.append((tag,mm))
    for tag in ["colors","symbols"]:
        page = ET.parse(CHECKS.parent/"assets"/(tag+".drawio")).find("diagram")
        doc.append(page)
        pages.append((tag,None))
    book = out/"HybridFlow.drawio"
    ET.indent(doc)
    ET.ElementTree(doc).write(book, encoding="utf-8", xml_declaration=True)
    subprocess.run([sys.executable, CHECKS/"check_drawio.py", book, "--strict"], check=True)
    return book,pages


def drawio_export(book,pages):
    """Render every tab once, then size each page independently."""
    out=book.parent
    with TemporaryDirectory() as folder:
        raw = Path(folder)/"export.pdf"
        subprocess.run(["drawio","-x","-f","pdf","--all-pages","--crop","-b","0",
                        "-o",str(raw),str(book)], check=True)
        source=PdfReader(raw)
        if len(source.pages)!=len(pages):
            raise ValueError("Missing draw.io pages")
        for page,(tag,mm) in zip(source.pages,pages):
            w,h=float(page.mediabox.width),float(page.mediabox.height)
            if not mm:
                mm=178
            width = mm * MM
            writer = PdfWriter()
            # The diagram contains live fill transparency.
            writer.pdf_header = "%PDF-1.7"
            target = writer.add_blank_page(width=width, height=h*width/w)
            target.merge_transformed_page(page,Transformation().scale(width/w))
            pdf=(out if tag in ("wide","column") else Path(folder))/(tag+".pdf")
            writer.write(pdf)
            preview(pdf,out/tag)


def preview(pdf, stem=None):
    subprocess.run(["pdftoppm","-png","-singlefile","-r","300",
                    str(pdf),str(stem or pdf.with_suffix(""))],check=True)


def comparison(destination, monochrome):
    shades = BOOK["hues"]
    style = {"ink":BOOK["ink"], "secondary":BOOK["secondary"], "roles":{
             key:{"color":shades[hue]["line"],"fill":shades[hue]["fill"]}
             for key,hue in (("sum","blue"),("sample","coral"))}}
    plan = resolve("comparison", 85, keys=("sum","sample"), mono=monochrome, style=style)
    rows = load_table(DATA / "summary.csv")
    names = {"sum": "Block sum", "sample": "Top-left sample"}
    tag = "print" if monochrome else "color"
    # At k=160 the gap between markers is only 3.3 percentage points.
    plan["rc"]["lines.markersize"] = 3.7
    plan["rc"]["lines.markeredgewidth"] = .85
    with mpl.rc_context(plan["rc"]):
        fig = plt.figure(figsize=(plan["width_mm"]/25.4, 60/25.4))
        ax = fig.add_axes([.16,.205,.81,.75])
        ax.spines[["top","right"]].set_visible(False)
        ax.set_xscale("log", base=2)
        ax.set_xticks(SIZES, [str(k) for k in SIZES])
        ax.set(xlim=(4.45,179), ylim=(20,104), yticks=(20,40,60,80,100),
               xlabel="Shortlist size (k)", ylabel="Exact-neighbor recall (%)")
        ax.tick_params(length=2.8, pad=3, width=.65)
        with (destination/(tag+".csv")).open("x", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["method","k","recall_pct"])
            for key in plan["active_roles"]:
                mark = plan["theme"]["roles"][key]
                values = [float(rows[key,k,"all"]["recall_pct"]) for k in SIZES]
                face = mark["color"] if key=="sum" else plan["theme"]["paper"]
                if not monochrome and key=="sample":
                    face = mark["fill"]
                line, = ax.plot(SIZES, values, label=names[key], marker=mark["marker"],
                                color=mark["color"], linestyle=mark["line"],
                                markerfacecolor=face)
                writer.writerows((key,x,y) for x,y in zip(line.get_xdata(), line.get_ydata()))
        ax.legend(loc="lower right", frameon=False, borderaxespad=.4, handlelength=2.8,
                  labelspacing=.65, handletextpad=.65)
        fig.savefig(destination/(tag+".pdf"))
        plt.close(fig)
    return plan


def build(out):
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out/"colors.js").write_text("const library = " + json.dumps(BOOK,indent=2)+";\n")
    drawio_export(*add_examples(out))
    for name in ("color","print"):
        plan = comparison(out, name=="print")
        preview(out/(name+".pdf"))
        (out/(name+".json")).write_text(json.dumps(plan, indent=2)+"\n")
    subprocess.run([sys.executable, CHECKS/"compare_values.py", out/"color.csv", out/"print.csv",
                    "--key", "method", "k", "--numeric", "recall_pct"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="A fresh output directory")
    build(parser.parse_args().destination)
