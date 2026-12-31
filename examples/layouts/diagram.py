"""Draw native diagrams in publication points. Children keep their module as parent."""

import sys
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[1] / "skills" / "academic-figure"
sys.path.insert(0, str(SKILL / "scripts"))
from drawio_symbol import insert_symbol
from figure_style import resolve

MM = 72 / 25.4
U = 4  # Editor units per placed point.
L, R, T, B = (0, 0.5), (1, 0.5), (0.5, 0), (0.5, 1)
COLORS = ("mint", "lilac", "honey", "sky", "coral")


def units(value):
    return f"{value * U:.3f}".rstrip("0").rstrip(".") or "0"


class Figure:
    def __init__(self, key, title, kind, structure, height, width=178, *, style=None):
        self.key, self.mm = key, width
        self.width, self.height = width * MM, height
        self.plan = resolve(
            kind,
            width,
            structure=structure,
            keys=COLORS,
            palette="garden",
            preset="none",
            style=style or {"family": "Georgia"},
            canvas=self.width * U,
        )
        if self.plan["warnings"]:
            raise ValueError(self.plan["warnings"])
        template = self.plan.get("template")
        if template and (key != template["page_id"] or width != template["width_mm"]):
            raise ValueError(f"Unexpected layout for {structure}")
        theme = self.plan["theme"]
        self.ink, self.mid, self.paper = theme["ink"], theme["secondary"], theme["paper"]
        self.font, self.roles = theme["family"], theme["roles"]
        self.type = self.plan["drawio"]["fontSize"]
        self.strokes = self.plan["stroke_pt"]
        self.alpha = self.plan["drawio"]["fillOpacity"]
        self.doc = ET.Element("mxfile", host="drawio")
        self.page = ET.SubElement(self.doc, "diagram", id=key, name=title)
        model = ET.SubElement(self.page, "mxGraphModel", page="0", grid="0", background=self.paper)
        self.root = ET.SubElement(model, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")
        self.boxes = {"1": (0, 0, self.width, height)}
        self.cell(
            "page",
            (0, 0, self.width, height),
            f"container=1;collapsible=0;movable=0;fillColor={self.paper};strokeColor=none;",
            parent="1",
        )

    def cell(self, key, box, style, value="", parent="page"):
        if key in self.boxes:
            raise ValueError(f"Duplicate vertex {key}")
        self.boxes[key] = box
        x, y, w, h = box
        px, py, _, _ = self.boxes[parent]
        v = ET.SubElement(
            self.root, "mxCell", id=key, parent=parent, style=style, value=value, vertex="1"
        )
        ET.SubElement(
            v,
            "mxGeometry",
            x=units(x - px),
            y=units(y - py),
            width=units(w),
            height=units(h),
            attrib={"as": "geometry"},
        )
        return v

    def group(self, key, box, parent="page"):
        self.cell(key, box, "group;", parent=parent)

    def phase(self, key, box, hue, members):
        """Enclose a phase, preserving absolute placement and cross-phase connections."""
        x, y, w, h = box
        self.shape(key, box, hue, stroke="none")
        # Place the backdrop below the other objects in the draw.io stacking order.
        node = self.root[-1]
        self.root.remove(node)
        self.root.insert(3, node)
        for child in self.root:
            name = child.get("id")
            if name not in members:
                continue
            left, top, width, height = self.boxes[name]
            if not (x <= left <= x + w - width and y <= top <= y + h - height):
                raise ValueError(f"{name} would overhang {key}")
            child.set("parent", key)
            child.find("mxGeometry").attrib.update(x=units(left - x), y=units(top - y))
        # Internal bends must also move with the group. External arrows stay on the page.
        for edge in self.root.findall("mxCell[@edge='1']"):
            if edge.get("source") in members and edge.get("target") in members:
                edge.set("parent", key)
                for bend in edge.iter("mxPoint"):
                    for axis, origin in (("x", x), ("y", y)):
                        bend.set(axis, units(float(bend.get(axis)) / U - origin))

    def typography(self, size, bold=False, align="center", ink=None, italic=False):
        return (
            "html=0;spacing=0;verticalAlign=middle;whiteSpace=nowrap;"
            f"align={align};fontFamily={self.font};fontColor={ink or self.ink};"
            f"fontStyle={int(bold) + 2 * int(italic)};fontSize={self.type[size]};"
        )

    def text(
        self,
        key,
        box,
        label,
        size="small",
        bold=False,
        parent="page",
        align="center",
        ink=None,
        italic=False,
    ):
        self.cell(
            key,
            box,
            "text;fillColor=none;strokeColor=none;" + self.typography(size, bold, align, ink, italic),
            label,
            parent,
        )

    def rule(self, key, box, color="#B8C9D4", parent="page"):
        self.cell(key, box, f"fillColor={color};strokeColor=none;", parent=parent)

    def header(self, letter, title, x, y, w, *, title_width=None):
        self.text("panel-" + letter, (x, y, 10, 14), letter, "panel", True, align="left")
        self.text(
            "heading-" + letter,
            (x + 14, y, title_width or w - 14, 14),
            title,
            "stage",
            True,
            align="left",
        )
        self.rule("rule-" + letter, (x, y + 16, w, 0.55))

    def shape(
        self,
        key,
        box,
        hue=None,
        label="",
        parent="page",
        shape="box",
        size="label",
        bold=False,
        white=False,
        dashed=False,
        stroke=None,
        weight=None,
        italic=False,
    ):
        color = self.roles[hue] if hue else None
        fill = color["fill"] if color and not white else self.paper
        border = stroke or (color["color"] if color else "#748CA0")
        line = units(weight if weight is not None else self.strokes["border"])
        code = {
            "box": "rounded=1;arcSize=13;",
            "circle": "ellipse;",
            "diamond": "rhombus;",
            "pill": "rounded=1;arcSize=50;",
        }[shape]
        style = (
            code
            + "container=1;collapsible=0;"
            + f"strokeColor={border};strokeWidth={line};fillColor={fill};"
            f"fillOpacity={self.alpha if fill != self.paper else 100};"
        )
        if dashed:
            style += "dashed=1;dashPattern=4 3;"
        if label:
            style += self.typography(size, bold, italic=italic)
        self.cell(key, box, style, label, parent=parent)

    def icon(self, key, symbol, x, y, size, hue, parent):
        px, py, _, _ = self.boxes[parent]
        insert_symbol(
            self.root,
            symbol,
            parent=parent,
            key=key,
            x=(x - px) * U,
            y=(y - py) * U,
            size=size * U,
            ink=self.ink,
            accent=self.roles[hue]["accent"],
            single=True,
        )

    def module(self, key, box, hue, title, sub="", symbol=None, parent="page"):
        x, y, w, h = box
        self.shape(key, box, hue, parent=parent)
        if symbol:
            side = min(20, h - 8)
            self.icon(key + "-icon", symbol, x + 5, y + (h - side) / 2, side, hue, key)
            x += side + 6
            w -= side + 9
        if sub:
            self.text(key + "-title", (x, y + h / 2 - 12, w, 12), title, "label", True, key)
            self.text(key + "-note", (x, y + h / 2, w, 12), sub, parent=key)
        else:
            self.text(key + "-title", (x, y, w, h), title, "label", True, key)

    def badge(self, key, x, y, label, hue, parent="page", d=14, white=False, weight=None):
        self.shape(
            key,
            (x - d / 2, y - d / 2, d, d),
            hue,
            label,
            parent,
            "circle",
            size="small",
            bold=True,
            white=white,
            weight=weight,
        )

    def arrow(
        self,
        a,
        b,
        start=R,
        end=L,
        *,
        via=(),
        parent="page",
        dash=False,
        hue=None,
        thin=False,
        head=True,
        name=None,
    ):
        """Native terminals, explicit ports for buses and floating ports within graphs."""
        stroke = self.roles[hue]["color"] if hue else self.mid
        line = self.strokes["border" if thin else "connector"]
        style = (
            "edgeStyle=none;rounded=1;startArrow=none;endFill=1;"
            f"endArrow={'classic' if head else 'none'};endSize={9 if thin else 13};"
            f"strokeWidth={units(line)};strokeColor={stroke};"
        )
        for prefix, port in (("exit", start), ("entry", end)):
            if port:
                style += f"{prefix}X={port[0]};{prefix}Y={port[1]};"
        if dash:
            style += "dashed=1;dashPattern=4 3;"
        edge = ET.SubElement(
            self.root,
            "mxCell",
            id=name or a + "-to-" + b,
            edge="1",
            parent=parent,
            source=a,
            target=b,
            style=style,
        )
        geom = ET.SubElement(edge, "mxGeometry", relative="1", attrib={"as": "geometry"})
        if via:
            px, py, _, _ = self.boxes[parent]
            arr = ET.SubElement(geom, "Array", attrib={"as": "points"})
            for x, y in via:
                ET.SubElement(arr, "mxPoint", x=units(x - px), y=units(y - py))
        return edge

    def condition(self, edge, key, text, *, dx=0, dy=-9, bold=False):
        """Anchor the editable label to the midpoint of a straight connector."""
        style = "edgeLabel;resizable=0;connectable=0;" + self.typography(
            "small", bold, ink=self.ink if bold else self.mid
        )
        label = ET.SubElement(
            self.root, "mxCell", id=key, vertex="1", parent=edge.get("id"), style=style, value=text
        )
        geometry = ET.SubElement(label, "mxGeometry", relative="1", attrib={"as": "geometry"})
        ET.SubElement(geometry, "mxPoint", x=units(dx), y=units(dy), attrib={"as": "offset"})

    def network(self, parent, nodes, edges, *, diameter=14, undirected=False, focus=None):
        """A local graph with a common node vocabulary, attached perimeter links and stable IDs."""
        for label, (x, y, hue) in nodes.items():
            self.badge(
                parent + "-" + label,
                x,
                y,
                label,
                hue,
                parent,
                diameter,
                weight=1.35 if label == focus else None,
            )
        for a, b in edges:
            self.arrow(
                parent + "-" + a,
                parent + "-" + b,
                None,
                None,
                parent=parent,
                thin=True,
                head=not undirected,
            )

    def write(self, path):
        ET.indent(self.doc)
        ET.ElementTree(self.doc).write(path, encoding="utf-8", xml_declaration=True)
