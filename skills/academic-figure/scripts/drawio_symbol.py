"""Insert a native symbol group into an uncompressed draw.io model (Python 3.9+)."""
from pathlib import Path
import math
import re
import xml.etree.ElementTree as ET

SHEET = Path(__file__).resolve().parents[1] / "assets" / "symbols.drawio"


def insert_symbol(root, symbol, *, parent, key, x, y, size, ink="#314257",
                  accent=None, single=False):
    """Append a copy to the mxGraphModel root. Use editor units relative to parent."""
    cells = {item.get("id"): item for item in ET.parse(SHEET).find(".//root")}
    group = cells.get(symbol)
    if group is None or group.get("style") != "group;":
        raise ValueError(f"Unknown symbol {symbol!r}")
    if not key or not re.fullmatch(r"#[0-9a-fA-F]{6}", ink):
        raise ValueError("Supply a unique group ID and a #RRGGBB ink color")
    if accent is not None and not re.fullmatch(r"#[0-9a-fA-F]{6}", accent):
        raise ValueError("Supply a #RRGGBB accent color")
    if size <= 0 or not all(math.isfinite(n) for n in (x, y, size)):
        raise ValueError("Expect finite coordinates and a positive size")
    children = [c for c in cells.values() if c.get("parent") == symbol]
    ids = {item.get("id") for item in root}
    names = [key + c.get("id")[len(symbol):] for c in children]
    if parent not in ids or ids.intersection([key, *names]):
        raise ValueError("Missing parent or duplicate symbol ID")
    geo = group.find("mxGeometry")
    scale = size / float(geo.get("width"))
    group.attrib.update(id=key, parent=parent)
    geo.attrib.update(x=str(x), y=str(y), width=str(size), height=str(size))
    for item, name in zip(children, names):
        style = item.get("style").replace("strokeColor=#314257;", f"strokeColor={ink};")
        if accent:
            style = re.sub(r"fillColor=#[\da-fA-F]{6};", f"fillColor={accent};", style)
        style = re.sub(r"strokeWidth=([0-9.]+);",
                       lambda m: f"strokeWidth={float(m[1])*scale:.4f};", style)
        item.attrib.update(id=name, parent=key, style=style)
        geom = item.find("mxGeometry")
        for dim in ("x","y","width","height"):
            geom.set(dim, f"{float(geom.get(dim))*scale:.4f}")
    if single:
        if len(children) != 1:
            raise ValueError("A replaceable symbol must have one native shape")
        art = children[0]
        art.attrib.update(id=key, parent=parent)
        art.find("mxGeometry").attrib.update(x=str(x), y=str(y))
        root.append(art)
        return art
    root.extend([group, *children])
    return group
