"""Small negative and positive tests for the skill's read-only checks."""
import base64
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import quote
import zlib

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1] / "skills" / "academic-figure" / "scripts"
XML = """<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>
<mxCell id="q" vertex="1" parent="1" value="Query"/>
<mxCell id="r" vertex="1" parent="1" value="Rerank"/>
<mxCell id="e" edge="1" parent="1" source="q" target="r">
<mxGeometry relative="1" as="geometry"/></mxCell></root></mxGraphModel>"""


def page(model, pid="method"):
    return f'<diagram id="{pid}">{model}</diagram>'


class Checks(unittest.TestCase):
    def setUp(self):
        wd = TemporaryDirectory()
        self.addCleanup(wd.cleanup)
        self.work = Path(wd.name)

    def invoke(self, status, tool, *args):
        p = subprocess.run([sys.executable, TOOLS/tool, *args], cwd=self.work,
                           capture_output=True, text=True)
        self.assertEqual(status, p.returncode, p.stderr + p.stdout)

    def test_scoped_change(self):
        first, last = page(XML), page(XML, "other")
        change = first.replace("Rerank", "Exact rerank")
        compress = zlib.compressobj(wbits=-15)
        raw = compress.compress(quote(XML).encode()) + compress.flush()
        old = page(base64.b64encode(raw).decode()) + last
        (self.work/"before").write_text(f"<mxfile>{old}</mxfile>")
        for status, new in [
            (0, change+last), (1, first+last), (1, last+change),
            (1, change.replace('source="q"', 'source="r"')+last),
            (1, change.replace("<mxGraphModel>", '<mxGraphModel pageScale="2">')+last),
            (1, change+last.replace("Query", "Key")),
            (1, change.replace('id="r"', 'id="r" style="opacity=0;"')+last),
        ]:
            with self.subTest(new=new):
                (self.work/"after").write_text(f"<mxfile>{new}</mxfile>")
                self.invoke(status, "check_drawio.py", "after", "--before", "before",
                            "--only-label", "method", "r")

    def test_structural_faults(self):
        for status, model in [
            (0, XML), (1, XML.replace('source="q"', 'source="missing"')),
            (1, XML.replace('id="q"', 'id="q" style="opacity=0;"')),
            (1, XML.replace('target="r"', "")), (1, XML.replace('parent="0"', 'parent="e"')),
            (2, XML.replace('id="r"', 'id="q"')), (2, "<mxGraphModel>"),
        ]:
            with self.subTest(model=model):
                (self.work/"test").write_text(model)
                self.invoke(status, "check_drawio.py", "test", "--strict")

    def test_keyed_values(self):
        (self.work/"before").write_text("id,y,unit\na,2,%\nb,NA,%\n")
        for status, body in [(0,"b,NA,%\na,2.00,%"), (1,"a,3,%\nb,NA,%"),
                             (1,"a,2,%"), (1,"a,2,ms\nb,NA,%"), (2,"a,2,%\na,2,%"),
                             (2,"a,nan,%"), (2,"a,inf,%"), (2,""), (2,"a,2")]:
            with self.subTest(body=body):
                (self.work/"after").write_text("id,y,unit\n"+body)
                self.invoke(status, "compare_values.py", "before", "after", "--key", "id",
                            "--numeric", "y", "--missing", "NA")


if __name__ == "__main__":
    unittest.main()
