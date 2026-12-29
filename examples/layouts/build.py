"""Build individual editable sources, a multi-page diagram, and true-size PDF previews."""

import argparse
import subprocess
import sys
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from pypdf import PdfReader, PdfWriter, Transformation

import layouts
from diagram import MM, SKILL

NAMES = ("hybridflow", "bandmas", "idea_graph", "s_dag")


def generate(where, names=NAMES):
    figures = [getattr(layouts, name)() for name in names]
    book = ET.Element("mxfile", host="drawio")
    for d in figures:
        d.write(where / (d.key + ".drawio"))
        book.append(deepcopy(d.page))
    ET.indent(book)
    path = where / "layouts.drawio"
    ET.ElementTree(book).write(path, encoding="utf-8", xml_declaration=True)
    subprocess.run([sys.executable, SKILL / "scripts" / "check_drawio.py", path, "--strict"], check=True)
    return figures, path


def render(where, figures, path):
    with TemporaryDirectory() as folder:
        raw = Path(folder) / "all.pdf"
        subprocess.run(
            ["drawio", "-x", "-f", "pdf", "--all-pages", "--crop", "-b", "0", "-o", raw, path],
            check=True,
        )
        source = PdfReader(raw)
        if len(source.pages) != len(figures):
            raise ValueError("Missing pages in draw.io export")
        collection = PdfWriter()
        collection.pdf_header = "%PDF-1.7"
        for d, page in zip(figures, source.pages):
            scale = d.mm * MM / float(page.mediabox.width)
            height = scale * float(page.mediabox.height)
            if abs(height - d.height) > 1.5:
                raise ValueError(f"Content exceeds planned crop for {d.key}: {height} vs {d.height}")
            writer = PdfWriter()
            writer.pdf_header = "%PDF-1.7"
            writer.add_metadata({"/Title": d.page.get("name")})
            target = writer.add_blank_page(width=d.width, height=height)
            target.merge_transformed_page(page, Transformation().scale(scale))
            pdf = where / (d.key + ".pdf")
            writer.write(pdf)
            collection.add_page(target)
            collection.add_outline_item(title=d.page.get("name"), page_number=len(collection.pages) - 1)
            subprocess.run(
                ["pdftoppm", "-singlefile", "-r", "300", "-png", pdf, where / d.key], check=True
            )
        collection.add_metadata({"/Title": "Four research figure layouts"})
        collection.write(where / "layouts.pdf")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path, help="A new destination, protecting manual edits")
    cli.add_argument("--source-only", action="store_true")
    cli.add_argument("--only", choices=NAMES, nargs="+", default=NAMES)
    opt = cli.parse_args()
    out = opt.directory.resolve()
    out.mkdir(parents=True)
    items, book = generate(out, opt.only)
    if not opt.source_only:
        render(out, items, book)
