"""Regression tests for native layout templates and their published exports."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from PIL import Image
from pypdf import PdfReader

from build import generate
from diagram import HERE, MM, SKILL, resolve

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
                    if "shape=stencil(" in style:
                        icons.add(key)
                    if "container=1;" in style and "fillColor=#FFFFFF;" not in style:
                        self.assertIn("fillOpacity=25;", style)
                self.assertTrue(icons)
                for a, b in edges(cells):
                    for endpoint in (a, b):
                        self.assertNotIn(endpoint, icons)
                        self.assertEqual(cells[endpoint].get("vertex"), "1")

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
