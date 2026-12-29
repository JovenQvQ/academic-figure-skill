#!/usr/bin/env python3
"""Read-only checks for native draw.io XML and scoped changes (Python 3.9+)."""
import argparse
import base64
from pathlib import Path
import sys
from urllib.parse import unquote
import xml.etree.ElementTree as ET
import zlib


def pages(path):
    doc = ET.parse(path).getroot()
    if doc.tag == "mxGraphModel":
        yield "1", {}, doc
        return
    if doc.tag != "mxfile" or not doc.findall("diagram"):
        raise ValueError("Expected .drawio XML with at least one diagram page")
    seen = set()
    for i, page in enumerate(doc.findall("diagram"), 1):
        key = page.get("id") or page.get("name") or str(i)
        if key in seen:
            raise ValueError(f"Duplicate page key {key}")
        seen.add(key)
        model = page.find("mxGraphModel")
        if model is None:
            raw = (page.text or "").strip()
            if not raw.startswith("<"):
                raw = unquote(zlib.decompress(base64.b64decode(raw), -15).decode())
            model = ET.fromstring(raw)
        yield key, page.attrib, model


def signature(node, omit=None):
    """Compare an XML subtree, ignoring formatting whitespace and attribute order."""
    attrs = {k: v for k, v in node.items() if k != omit}
    return (node.tag, attrs, (node.text or "").strip(),
            tuple(signature(child) for child in node))


def check_cells(cells, errors, reviews):
    roots = [key for key, cell in cells.items() if "parent" not in cell.attrib]
    if len(roots) != 1:
        errors.append(f"expected one root cell, found {len(roots)}")
    elif any(cells[roots[0]].get(k) == "1" for k in ("vertex", "edge")):
        errors.append(f"{roots[0]}: the root cannot be a vertex or edge")
    elif not any(c.get("parent") == roots[0] for c in cells.values()):
        errors.append(f"{roots[0]}: missing diagram layer")
    # Check both missing parents and cycles, including disconnected group cycles.
    complete = set()
    for key in cells:
        chain = set()
        cur = key
        while cur in cells and cur not in complete:
            if cur in chain:
                errors.append(f"{cur}: cyclic containment")
                break
            chain.add(cur)
            parent = cells[cur].get("parent")
            if parent is not None and parent not in cells:
                errors.append(f"{cur}: unknown parent {parent}")
            cur = parent
        complete.update(chain)

    for key, edge in cells.items():
        if edge.get("edge") != "1":
            continue
        geom = edge.find("mxGeometry")
        if geom is None:
            errors.append(f"{key}: missing edge geometry")
        elif geom.get("relative") != "1" or geom.get("as") != "geometry":
            reviews.append(f"{key}: check nonstandard edge geometry")
        for end in ("source", "target"):
            label, dest = f"{key} {end}", edge.get(end)
            if not dest:
                reviews.append(f"{label}: free endpoint")
                continue
            if dest not in cells:
                errors.append(f"{label}: missing cell {dest}")
                continue
            vertex = cells[dest]
            if vertex.get("vertex") != "1":
                reviews.append(f"{label}: {dest} is not a vertex")
                continue
            style = dict(pair.split("=", 1) for pair in
                         vertex.get("style", "").split(";") if "=" in pair)
            parent = cells.get(vertex.get("parent"))
            hidden = style.get("opacity") in {"0", "0.0"} or vertex.get("visible") == "0"
            if hidden and (parent is None or parent.get("vertex") != "1"):
                reviews.append(f"{label}: invisible anchor {dest} outside a module")


def inspect(path, strict):
    items, settings, problems = {}, {}, []
    for page, attrs, model in pages(path):
        root = model.find("root")
        if model.tag != "mxGraphModel" or root is None or len(root) == 0:
            raise ValueError(f"{page}: missing graph or empty root")
        cells = {}
        for item in root:
            cell = item if item.tag == "mxCell" else item.find("mxCell")
            if cell is None:
                raise ValueError(f"{page}: unsupported element {item.tag}")
            key = item.get("id") or cell.get("id")
            if not key or key in cells:
                raise ValueError(f"{page}: missing or duplicate cell ID {key!r}")
            cells[key] = cell
            items[(page, key)] = item
        # dx/dy record the editor viewport. Keep the rest, including stacking order.
        settings[page] = (attrs, {k: v for k, v in model.items() if k not in ("dx", "dy")},
                          list(cells))
        edges = sum(c.get("edge") == "1" for c in cells.values())
        print(f"{path.name} / {page}: {len(cells)} cells, {edges} edges")
        errors, reviews = [], []
        check_cells(cells, errors, reviews)
        for issue in reviews:
            print(f"REVIEW {path.name}/{page}/{issue}")
        problems.extend(f"{path.name}/{page}/{e}" for e in errors + (reviews if strict else []))
    return items, settings, problems


def compare(before, current, only_label):
    old, prev, issues = before
    new, now, _ = current
    for issue in issues:
        print("BASELINE", issue)
    changed = set()
    for key in sorted(new.keys() | old.keys()):
        if key in old and key in new and signature(old[key]) == signature(new[key]):
            continue
        action = "added" if key not in old else "removed" if key not in new else "changed"
        print(action, "/".join(key))
        changed.add(key)
    layout = list(prev) != list(now)
    if layout:
        print("changed page list or page order")
    for page in sorted(prev.keys() & now.keys()):
        if prev[page] != now[page]:
            print("changed page settings, cell list or stacking order", page)
            layout = True
    print(f"{len(changed)} cell difference" + ("" if len(changed) == 1 else "s"))
    if only_label is None:
        return []
    key = tuple(only_label)
    if layout or changed != {key} or key not in old or key not in new:
        return ["expected exactly one existing label change and no page or order change"]
    attr = "value" if old[key].tag == "mxCell" else "label"
    if signature(old[key], attr) != signature(new[key], attr):
        return [f"changes outside {attr} on {'/'.join(key)}"]
    print("Verified single label field change", "/".join(key))
    return []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure", type=Path)
    parser.add_argument("--before", type=Path, help="Earlier .drawio file with stable IDs")
    parser.add_argument("--only-label", nargs=2, metavar=("PAGE_ID", "CELL_ID"),
                        help="Require exactly this label to change with --before")
    parser.add_argument("--strict", action="store_true", help="Fail on review items in the new file")
    args = parser.parse_args()
    if args.only_label and not args.before:
        parser.error("--only-label requires --before")
    try:
        current = inspect(args.figure, args.strict)
        errors = list(current[2])
        if args.before:
            errors += compare(inspect(args.before, False), current, args.only_label)
        for issue in errors:
            print("ERROR", issue, file=sys.stderr)
        return 1 if errors else 0
    except (OSError, ValueError, ET.ParseError, zlib.error) as exc:
        print(f"Cannot inspect diagram: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
