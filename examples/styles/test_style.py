"""Regression checks for style selection, native symbols and the exported examples."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
FILES = ROOT / "figures"
SCRIPTS = ROOT.parents[1] / "skills/academic-figure/scripts"
sys.path.insert(0, str(SCRIPTS))
from drawio_symbol import insert_symbol
from figure_style import resolve, contrast


class Style(unittest.TestCase):
    def test_comparison_views(self):
        sweep = resolve("comparison", keys=["sum", "sample"], view="sweep")
        paired = resolve("comparison", keys=["sample", "sum"], view="parity", style=sweep)
        self.assertEqual(sweep["theme"], paired["theme"])
        self.assertEqual(paired["active_roles"], ["sample", "sum"])
        self.assertEqual(paired["axes"], {"aspect": "equal", "adjustable": "box"})
        self.assertNotIn("axes", sweep)
        for kind, view, keys in [("routing", "sweep", []), ("comparison", "parity", ["one"]),
                                 ("comparison", "parity", ["one","two","three"])]:
            with self.assertRaises(ValueError):
                resolve(kind, keys=keys, view=view)
        self.assertNotIn("view", resolve("comparison", mode="refine", view="sweep"))

    def test_fill_opacity(self):
        theme = resolve("routing", keys=["planner","edge"], preset="none")
        self.assertEqual(theme["drawio"]["fillOpacity"], 25)
        self.assertEqual(theme["theme"]["roles"]["planner"]["fill"], "#C0F1D9")
        self.assertEqual(theme["drawio"]["visible_fills"]["planner"], "#EFFCF6")
        faint = resolve("routing", style=theme, fill_opacity=20)
        self.assertEqual(faint["theme"], theme["theme"])
        self.assertEqual(resolve("routing", style=faint)["drawio"]["fillOpacity"],20)
        opaque = resolve("routing", mode="match", style={"family":"Arial"})
        self.assertEqual(opaque["drawio"]["fillOpacity"], 100)
        self.assertEqual(resolve("routing", palette="grove")["drawio"]["fillOpacity"],100)
        for opacity in (-1, 101, 2.5):
            with self.assertRaises(ValueError):
                resolve("routing",fill_opacity=opacity)
        with self.assertRaises(ValueError):
            resolve("comparison",fill_opacity=25)

    def test_reflow(self):
        a, b = [resolve("routing", mm, keys=("edge", "cloud"), preset="none", canvas=1000)
                for mm in (178, 85)]
        self.assertNotEqual(a["layout"], b["layout"])
        self.assertEqual(a["theme"], b["theme"])
        self.assertEqual(set(b["icon_candidates"]), {"edge", "cloud"})
        for plan in (a, b):
            size = plan["drawio"]["fontSize"]["label"] / plan["drawio"]["units_per_pt"]
            self.assertAlmostEqual(size, 8.5, places=2)
        self.assertEqual(resolve("graph", preset="none")["icon_candidates"], [])
        self.assertIn("packet", resolve("exchange", preset="none")["icon_candidates"])
        self.assertEqual(resolve("comparison")["icon_candidates"], [])

    def test_scope_and_preferences(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(Path, "home", return_value=Path(folder)):
            path = Path(folder)/".drawio-skill/styles"
            path.mkdir(parents=True)
            style = {"default":True,"name":"test","font":{"fontFamily":"Georgia"},
                     "palette":{"primary":{"strokeColor":"#FFDD77","fillColor":"#FFF7CC"}}}
            f = path/"example.json"
            f.write_text(json.dumps(style))
            plan = resolve("pipeline")
            self.assertEqual(plan["theme"]["family"], "Georgia")
            self.assertNotEqual(plan["theme"]["roles"]["focus"]["color"], "#FFDD77")
            self.assertFalse(plan["warnings"])
            self.assertEqual(json.loads(f.read_text()), style)
            override = {"family":"Arial", "sizes_pt":{"label":7}}
            self.assertEqual(resolve("pipeline", style=override)["theme"]["sizes_pt"]["label"], 7)
            new = resolve("pipeline", mode="match", style=override)
            self.assertIsNone(new["preset"])
            self.assertEqual(new["theme"]["family"], "Arial")
            self.assertNotIn("theme", resolve("pipeline", mode="refine", style=override))
            with self.assertRaises(ValueError):
                resolve("pipeline", mode="match")

    def test_role_reuse(self):
        plan = resolve("exchange", keys=["s","r","x"], preset="none")
        subset = resolve("comparison", style=plan, keys=["x","s"])
        self.assertEqual(plan["theme"], subset["theme"])
        self.assertEqual(subset["active_roles"], ["x","s"])
        self.assertEqual(subset["rc"]["font.family"], plan["theme"]["family"])
        many = resolve("comparison", keys=list("abcdef"))
        self.assertIn("small multiples", many["layout"])
        self.assertEqual(len(many["theme"]["roles"]), 6)
        mono = resolve("comparison", style=plan, mono=True)
        for key, mark in mono["theme"]["roles"].items():
            self.assertEqual(mark["marker"], plan["theme"]["roles"][key]["marker"])
            self.assertEqual(mark["line"], plan["theme"]["roles"][key]["line"])
            self.assertEqual(mark["color"][1:3]*3, mark["color"][1:])

    def test_maps_and_invalid_inputs(self):
        self.assertEqual(resolve("deviation",center=1)["center"],1)
        self.assertNotEqual(resolve("magnitude")["cmap"],resolve("deviation",center=0)["cmap"])
        for args in [dict(kind="deviation"), dict(kind="magnitude",center=1),
                     dict(kind="deviation",center=float("nan")), dict(kind="comparison",width_mm=0),
                     dict(kind="comparison",keys=["a","a"]), dict(kind="comparison",style={"sizes_pt":{"label":-2}})]:
            with self.assertRaises(ValueError):
                resolve(**args)

    def test_low_contrast(self):
        self.assertAlmostEqual(contrast("#FFFFFF","#000000"),21)
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder)/"style.json"
            f.write_text(json.dumps({"ink":"#EEEEEE","roles":{"a":{"color":"#ffffff"}}}))
            cmd = [sys.executable, SCRIPTS/"figure_style.py", "comparison", "--mode", "match",
                   "--style", f, "--strict"]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(proc.returncode,1)
            data = json.loads(proc.stdout)
            self.assertEqual(len(data["warnings"]),2)
            self.assertEqual(data["theme"]["ink"],"#EEEEEE")
            self.assertEqual(data["theme"]["roles"]["a"]["color"],"#ffffff")

    def test_symbols(self):
        root = ET.fromstring('<root><mxCell id="owner"/></root>')
        for name in ["agent","query","message","packet","clock","router","cloud","edge"]:
            for i in range(2):
                key = name + str(i)
                group = insert_symbol(root, name, parent="owner", key=key, size=72, x=10, y=20)
                self.assertEqual(group.get("parent"),"owner")
                self.assertTrue(root.findall(f"mxCell[@parent='{key}']"))
                self.assertEqual(float(group.find("mxGeometry").get("width")),72)
        self.assertEqual(len(set(c.get("id") for c in root)),len(root))
        with self.assertRaises(ValueError):
            insert_symbol(root, "agent", parent="owner", key="agent0", size=72, x=0, y=0)


class Palettes(unittest.TestCase):
    def test_color_sheet(self):
        import colors
        import symbols
        assets = SCRIPTS.parent / "assets"
        data = json.loads((assets/"palettes.json").read_text())
        self.assertEqual(data, colors.palette())
        self.assertEqual(len(data["hues"]), 16)
        self.assertEqual(len(data["schemes"]),6)
        self.assertEqual(ET.tostring(colors.chart(data).getroot()),
                         ET.tostring(ET.parse(assets/"colors.drawio").getroot()))
        self.assertEqual(ET.tostring(symbols.library().getroot()),
                         ET.tostring(ET.parse(assets/"symbols.drawio").getroot()))
        for hue, ramp in data["hues"].items():
            self.assertEqual(len(ramp),4)
            for key in ("wash","fill","accent"):
                self.assertGreaterEqual(contrast(data["ink"],ramp[key]),4.5)
            self.assertGreaterEqual(contrast(ramp["line"],"#FFFFFF"),4.5)
            self.assertGreaterEqual(contrast(ramp["line"],ramp["fill"]),3)
            self.assertGreaterEqual(contrast(ramp["line"],ramp["wash"]),3)

    def test_selection(self):
        for kind, expected in [("pipeline","lagoon"),("graph","sorbet"),
                               ("exchange","garden"),("routing","garden")]:
            self.assertEqual(resolve(kind,preset="none")["palette"], expected)
        theme={"roles":{"input":{"hue":"mint"},"output":{"hue":"peach"}}}
        selected=resolve("pipeline",preset="none",style=theme)
        self.assertEqual(selected["theme"]["roles"]["input"]["fill"],"#C0F1D9")
        mono=resolve("routing",style=selected,mono=True)
        self.assertNotIn("accent",mono["theme"]["roles"]["input"])
        for bad in [dict(palette="unknown"), dict(style={"roles":{"x":{"hue":"unknown"}}})]:
            with self.assertRaises(ValueError):
                resolve("pipeline",preset="none",**bad)

    def test_editable_book(self):
        import build
        book=ET.parse(FILES/"HybridFlow.drawio")
        pages=book.findall("diagram")
        self.assertEqual(len(pages),16)
        self.assertEqual(len({p.get("id") for p in pages}),16)
        self.assertEqual([p.get("id") for p in pages[-2:]],["colors","symbols"])
        for page in pages[:-2]:
            key=page.get("id")
            one=ET.parse(FILES/(key+".drawio")).find("diagram")
            self.assertEqual(ET.tostring(page).strip(), ET.tostring(one).strip())
            mm=85 if key.endswith("column") else 178
            palette=key.split("-")[0] if "-" in key and not key.startswith("blank") else "garden"
            plan=build.diagram_plan(mm,palette)
            empty=key.startswith("blank-")
            if empty:
                plan["icon_candidates"]=[]
            self.assertEqual(plan,json.loads((FILES/(key+".json")).read_text()))
            expected=build.framework(plan).find("diagram")
            self.assertEqual(ET.tostring(page.find("mxGraphModel")),
                             ET.tostring(expected.find("mxGraphModel")))
            cells={c.get("id"):c for c in page.findall(".//mxCell")}
            self.assertFalse(any("image=" in c.get("style","") for c in cells.values()))
            for place in ("cloud","edge"):
                self.assertEqual(cells["router-to-"+place].get("target"),place)
                self.assertEqual(cells[place+"-title"].get("parent"),place)
                if empty:
                    self.assertNotIn(place+"-icon",cells)
                else:
                    icon=cells[place+"-icon"]
                    self.assertIn("shape=stencil(",icon.get("style"))
                    self.assertEqual(icon.get("parent"),place)

    def test_only_icons_removed(self):
        def model(tag):
            page=ET.parse(FILES/(tag+".drawio"))
            return {c.get("id"):ET.tostring(c) for c in page.findall(".//mxCell")}
        for tag in ("wide","column"):
            source=model(tag)
            for key in ("cloud-icon","edge-icon"):
                del source[key]
            self.assertEqual(source,model("blank-"+tag))


class Delivered(unittest.TestCase):
    def test_module_transparency(self):
        for tag in ("wide", "column"):
            xml = ET.parse(FILES / (tag + ".drawio"))
            modules = {c.get("id") for c in xml.iter("mxCell")
                       if "fillOpacity=25;" in c.get("style","")}
            self.assertEqual(modules, {"planner","dag","router","cloud","edge"})
            page = PdfReader(FILES / (tag+".pdf")).pages[0]
            states = page["/Resources"]["/ExtGState"]
            # In a PDF graphics state /ca controls fills and /CA controls strokes.
            stack, alpha, translucent = [], 1, []
            for args, op in page.get_contents().operations:
                if op == b"q":
                    stack.append(alpha)
                elif op == b"Q":
                    alpha = stack.pop()
                elif op == b"gs":
                    state = states[args[0]].get_object()
                    self.assertEqual(state.get("/CA", 1), 1)
                    alpha = float(state.get("/ca",alpha))
                elif op in (b"f",b"f*",b"B",b"B*") and alpha < 1:
                    translucent.append(alpha)
                elif op in (b"Tj",b"TJ"):
                    self.assertEqual(alpha,1)
            self.assertEqual(translucent, [0.25]*5)

    def test_documents(self):
        texts = {}
        for tag, mm in [("wide",178),("column",85),("color",85),("print",85)]:
            pdf = PdfReader(FILES/(tag+".pdf"))
            self.assertEqual(len(pdf.pages),1)
            p = pdf.pages[0]
            self.assertAlmostEqual(float(p.mediabox.width)*25.4/72, mm, places=3)
            self.assertFalse(p.images)
            texts[tag] = p.extract_text()
            plan = json.loads((FILES/(tag+".json")).read_text())
            self.assertFalse(plan["warnings"])
            self.assertEqual(plan["width_mm"],mm)
        self.assertEqual(texts["wide"],texts["column"])
        self.assertIn("Utility > threshold?",texts["wide"])
        self.assertEqual(texts["color"],texts["print"])
        self.assertIn("Exact-neighbor recall (%)",texts["color"])

    def test_edges(self):
        def graph(tag):
            xml = ET.parse(FILES/(tag+".drawio"))
            return {(e.get("source"),e.get("target")) for e in xml.findall(".//mxCell[@edge='1']")}
        edges = graph("column")
        self.assertEqual(edges,graph("wide"))
        self.assertEqual(len(edges),10)
        self.assertTrue({("router","cloud"), ("router","edge"), ("resources","router"),
                         ("dag","router")} <= edges)

    def test_data(self):
        with (ROOT.parent/"retrieval"/"data"/"summary.csv").open() as f:
            values = {(r["method"],r["k"]): 100*int(r["hits"])/int(r["slots"])
                      for r in csv.DictReader(f) if r["digit"]=="all"}
        for tag in ("color","print"):
            with (FILES/(tag+".csv")).open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows),12)
            self.assertEqual({(r["method"],r["k"]):float(r["recall_pct"]) for r in rows},values)


if __name__ == "__main__":
    unittest.main()
