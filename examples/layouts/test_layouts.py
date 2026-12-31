"""Regression tests for native layout templates and their published exports."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from PIL import Image
from pypdf import PdfReader

from build import generate
from diagram import HERE, MM, SKILL, U, resolve

BOOK = SKILL / "assets" / "layouts.drawio"
FILES = HERE / "figures"
WIDTHS = {"hybridflow": 178, "bandmas": 178, "idea-graph": 178, "s-dag": 85}


def edges(cells):
    return {(c.get("source"), c.get("target")): c for c in cells.values() if c.get("edge") == "1"}


def local_links(cells, prefix):
    return {
        (a.removeprefix(prefix), b.removeprefix(prefix))
        for a, b in edges(cells)
        if a.startswith(prefix) and b.startswith(prefix)
    }


def bounds(cells, name):
    """Read actual exported bounds in placed points, including nested module offsets."""
    cell = cells[name]
    geom = cell.find("mxGeometry")
    assert geom.get("relative") != "1", "Use absolute bounds only for shapes"
    x, y, w, h = (float(geom.get(k, 0)) / U for k in ("x", "y", "width", "height"))
    parent = cells[cell.get("parent")]
    if parent.get("vertex") == "1":
        outer = bounds(cells, parent.get("id"))
        x += outer["left"]
        y += outer["top"]
    return {
        "left": x,
        "right": x + w,
        "top": y,
        "bottom": y + h,
        "cx": x + w / 2,
        "cy": y + h / 2,
        "width": w,
        "height": h,
    }


class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p.get("id"): p for p in ET.parse(BOOK).getroot()}
        cls.cells = {name: {c.get("id"): c for c in p.iter("mxCell")} for name, p in cls.pages.items()}

    def test_source_rebuild(self):
        self.assertEqual(list(self.pages), list(WIDTHS))
        with TemporaryDirectory() as folder:
            items, book = generate(Path(folder))
            self.assertEqual(book.read_bytes(), BOOK.read_bytes())
            for item in items:
                filename = item.key + ".drawio"
                self.assertEqual((Path(folder) / filename).read_bytes(), (FILES / filename).read_bytes())
                self.assertEqual(SKILL / item.plan["template"]["file"], BOOK)

    def test_layout_selection(self):
        wide = resolve("graph", 178, structure="state-update", keys=list("abcdef"), preset="none")
        compact = resolve("graph", 85, structure="state-update", preset="none")
        self.assertNotEqual(wide["layout"], compact["layout"])
        self.assertEqual(wide["template"], compact["template"])
        self.assertEqual(compact["template"]["page_id"], "idea-graph")
        self.assertTrue(any("Reflow" in item for item in compact["notes"]))
        self.assertNotIn("template", resolve("graph", mode="refine", structure="state-update"))
        with self.assertRaises(ValueError):
            resolve("comparison", structure="state-update")

    def test_editable_modules_and_arrows(self):
        for name, cells in self.cells.items():
            with self.subTest(name=name):
                icons = set()
                for key, c in cells.items():
                    style = c.get("style", "")
                    self.assertNotIn("image=", style)
                    if c.get("value") in {"Yes", "No", "Done", "Commit head"}:
                        self.assertEqual(cells[c.get("parent")].get("edge"), "1", key)
                        self.assertEqual(c.find("mxGeometry").get("relative"), "1", key)
                    if "shape=stencil(" in style:
                        icons.add(key)
                    if "container=1;" in style and "fillColor=#FFFFFF;" not in style:
                        self.assertIn("fillOpacity=25;", style)
                self.assertTrue(icons)
                for a, b in edges(cells):
                    for endpoint in (a, b):
                        self.assertNotIn(endpoint, icons)
                        self.assertEqual(cells[endpoint].get("vertex"), "1")

    def aligned(self, page, names, *attributes):
        boxes = [bounds(self.cells[page], key) for key in names]
        for attr in attributes:
            values = [box[attr] for box in boxes]
            self.assertLess(max(values) - min(values), 0.01, (page, names, attr, values))

    def gaps(self, page, names, expected, *, vertical=False):
        end, start = ("bottom", "top") if vertical else ("right", "left")
        boxes = [bounds(self.cells[page], key) for key in names]
        for i, box in enumerate(boxes[1:]):
            self.assertAlmostEqual(
                box[start] - boxes[i][end], expected, delta=0.01, msg=(page, names[i : i + 2])
            )

    def test_executor_grid(self):
        p = "hybridflow"
        stages = ["input", "planner", "tasks", "queue", "run"]
        self.aligned(p, stages + ["aggregate"], "cy")
        self.gaps(p, stages, 16)
        self.aligned(p, ["tasks", "queue"], "top", "bottom")
        self.aligned(p, ["run", "cloud", "edge"], "left", "width")
        upper = ["task", "embedding", "utility", "cloud"]
        lower = ["usage", "budget", "threshold", "edge"]
        for row in (upper, lower):
            self.aligned(p, row, "top", "bottom")
            self.gaps(p, row[:3], 16)
        for pair in zip(upper, lower):
            self.aligned(p, pair, "left", "right")
            self.gaps(p, pair, 18, vertical=True)

    def test_respective_visual_roles(self):
        tasks = self.cells["hybridflow"]
        for key in ("tasks-2", "ready-2", "executing-2"):
            self.assertEqual(tasks[key].get("value"), "2")
            self.assertIn("strokeWidth=5.4;", tasks[key].get("style"))
        packets = self.cells["bandmas"]
        self.assertEqual(packets["scorer"].get("parent"), "ranking")
        self.assertEqual(packets["effect"].get("parent"), "replay")
        self.assertEqual(packets["effect-to-scorer"].get("parent"), "page")
        for a, b in [("source", "types"), ("suff", "effect"), ("nec", "effect")]:
            self.assertEqual(edges(packets)[a, b].get("parent"), packets[a].get("parent"))
        graph = self.cells["idea-graph"]
        for code, start, end in [("S", "3", "1"), ("D", "5", "4")]:
            self.assertEqual(graph["change-" + code].get("value"), code)
            self.assertIn("dashed=1", edges(graph)["updated-" + start, "updated-" + end].get("style"))
        team = self.cells["s-dag"]
        for letter in "ABCD":
            for prefix in ("row-", "col-", "subjects-dag-"):
                self.assertEqual(
                    team[prefix + letter].get("value"), team["expert-" + letter + "-id"].get("value")
                )
        self.assertIn("E omitted", team["chosen"].get("value"))

    def test_admission_grid(self):
        p = "bandmas"
        self.aligned(p, ["source", "types", "scorer", "cap"], "cy")
        self.aligned(p, ["types", "rule-b", "suff", "nec"], "right")
        self.aligned(p, ["scorer", "effect"], "left", "right")
        self.aligned(p, ["keep", "nec"], "bottom")
        stages = ["cap", "time", "context", "gain", "keep"]
        outcomes = [name + "-fail" for name in stages[:-1]] + ["order"]
        for column in (stages, outcomes):
            self.aligned(p, column, "left", "width", "height")
            self.gaps(p, column, 14, vertical=True)
        for pair in zip(stages, outcomes):
            self.aligned(p, pair, "cy")

    def test_edit_lanes(self):
        p = "idea-graph"
        lanes = ["mechanism", "feasibility", "novelty"]
        self.gaps(p, ["snapshot", "mechanism", "merge", "updated"], 18)
        self.gaps(p, lanes, 8, vertical=True)
        self.aligned(p, lanes, "left", "right", "height")
        self.aligned(p, ["snapshot", "updated", "mechanism"], "top")
        self.aligned(p, ["snapshot", "updated", "novelty"], "bottom")
        self.aligned(p, ["rule-c", "updated", "reencode"], "left", "right")
        self.aligned(p, ["proposal", "synthesis", "commit", "reencode"], "cy")
        self.gaps(p, ["synthesis", "commit", "reencode"], 54)

    def test_expert_grid(self):
        p = "s-dag"
        self.aligned(p, ["question", "bert", "gnn", "full"], "cy")
        self.aligned(p, ["full", "profiles", "assign"], "cx")
        self.aligned(p, ["gnn", "edges", "subjects-dag", "rule-b"], "right")
        self.gaps(p, ["subjects", "edges", "profiles"], 12)
        self.gaps(p, ["expert-B", "expert-C"], 12, vertical=True)
        self.aligned(p, ["expert-A", "expert-D", "answer"], "cy")
        self.aligned(p, ["expert-B", "expert-C"], "cx")
        self.gaps(p, ["row-" + letter for letter in "ABCDE"], 0, vertical=True)
        self.assertGreaterEqual(bounds(self.cells[p], "row-A")["height"], 9)
        self.assertGreaterEqual(
            bounds(self.cells[p], "team")["right"] - bounds(self.cells[p], "answer")["right"], 5
        )

    def test_scheduler_and_budget(self):
        cells = self.cells["hybridflow"]
        dag = local_links(cells, "tasks-")
        self.assertEqual(dag, set(map(tuple, ["12", "13", "24", "25", "35", "46", "56"])))
        ready = {c.get("value") for key, c in cells.items() if key.startswith("ready-")}
        self.assertEqual(ready, {b for a, b in dag if a == "1"})
        path = edges(cells)
        for edge in [("run", "queue"), ("record", "usage")]:
            self.assertIn("dashed=1", path[edge].get("style"))
        for target in ["utility", "threshold"]:
            self.assertIn(("budget", target), path)
            self.assertIn((target, "decision"), path)
        self.assertEqual({b for a, b in path if a == "decision"}, {"edge", "cloud"})

    def test_offline_handoff_and_failures(self):
        cells = self.cells["bandmas"]
        path = edges(cells)
        offline = {"suff", "nec", "effect"}
        self.assertEqual(
            {(a, b) for a, b in path if (a in offline) != (b in offline)}, {("effect", "scorer")}
        )
        self.assertIn("dashed=1", path["effect", "scorer"].get("style"))
        stages = ["scorer", "cap", "time", "context", "gain", "keep", "order"]
        for index, target in enumerate(stages[1:]):
            self.assertIn((stages[index], target), path)
        for key in stages[1:5]:
            self.assertIn((key, key + "-fail"), path)
            self.assertEqual(cells[key + "-fail"].get("value"), "Defer" if key == "context" else "Drop")

    def test_updated_graph(self):
        cells = self.cells["idea-graph"]
        path = edges(cells)
        before = local_links(cells, "snapshot-")
        after = local_links(cells, "updated-")
        edits = {
            tuple(cells[role + suffix].get("value") for suffix in ["-from", "-to"])
            for role in ["mechanism", "feasibility"]
        }
        self.assertEqual(edits, {("3", "1"), ("5", "4")})
        self.assertEqual(after, before | edits)
        self.assertEqual(after - before, edits)
        for i in "12345":
            self.assertEqual(
                cells["snapshot-" + i].find("mxGeometry").attrib,
                cells["updated-" + i].find("mxGeometry").attrib,
            )
        self.assertEqual({a for a, b in path if b == "merge"}, {"mechanism", "feasibility"})
        self.assertNotIn("novelty", {a for a, b in path})
        for edge in [
            ("merge", "updated"),
            ("updated", "reencode"),
            ("reencode", "commit"),
            ("commit", "snapshot"),
            ("commit", "synthesis"),
        ]:
            self.assertIn(edge, path)

    def test_subject_to_expert_mapping(self):
        cells = self.cells["s-dag"]
        chosen = local_links(cells, "subjects-dag-")
        self.assertEqual(chosen, set(map(tuple, ["AB", "AC", "BD", "CD"])))
        self.assertEqual(chosen, local_links(cells, "expert-"))
        self.assertNotIn("expert-E", cells)
        self.assertEqual(sum(k.startswith("adj-") for k in cells), 25)
        self.assertEqual({a for a, b in edges(cells) if b == "assign"}, {"profiles", "subjects-dag"})

    def test_print_exports(self):
        book = PdfReader(FILES / "layouts.pdf")
        self.assertEqual(len(book.pages), len(WIDTHS))
        self.assertEqual(
            [mark.title for mark in book.outline], [p.get("name") for p in self.pages.values()]
        )
        for (name, mm), combined in zip(WIDTHS.items(), book.pages):
            with self.subTest(name=name):
                separate = PdfReader(FILES / (name + ".pdf"))
                self.assertEqual(len(separate.pages), 1)
                page = separate.pages[0]
                self.assertEqual(page.mediabox, combined.mediabox)
                self.assertAlmostEqual(float(page.mediabox.width) / MM, mm, places=3)
                text = page.extract_text()
                self.assertEqual(combined.extract_text(), text)
                self.assertIn(self.cells[name]["heading-a"].get("value"), text)
                self.assertEqual(len(page.images), 0)
                resources = page["/Resources"]
                for f in resources["/Font"].values():
                    self.assertIn("Georgia", f.get_object()["/BaseFont"])
                    self.assertNotEqual(f.get_object()["/Subtype"], "/Type3")
                alpha = {float(v.get_object().get("/ca", 1)) for v in resources["/ExtGState"].values()}
                self.assertEqual(alpha, {0.25, 1})
                with Image.open(FILES / (name + ".png")) as preview:
                    self.assertAlmostEqual(preview.width, mm * 300 / 25.4, delta=1)
                    self.assertAlmostEqual(
                        preview.height, float(page.mediabox.height) * 300 / 72, delta=1
                    )
                    preview.verify()


if __name__ == "__main__":
    unittest.main()
