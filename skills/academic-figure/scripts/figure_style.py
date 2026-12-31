#!/usr/bin/env python3
"""Resolve a paper figure's layout and visual roles. Python 3.9+, standard library."""
import argparse
import json
import math
from pathlib import Path
import re
import sys


# Identify the reader's task from the science before selecting appearance.
# Each row has a wide layout, compact layout and candidates for labeled symbols.
DIAGRAMS = {
    "pipeline": ("left-to-right stages", "stack stages", []),
    "routing": ("stages with a fork", "stack stages, then fork", ["edge", "cloud"]),
    "exchange": ("aligned lanes", "stack lanes", ["agent", "message", "packet"]),
    "graph": ("network and relation key", "focus subgraph and key", []),
}
# A reading task alone cannot distinguish an evolving graph from a graph mapping.
# The agent infers this optional second choice from the method's dependencies.
# Each row gives the editable page ID, native width in mm, wide and compact layouts.
STRUCTURES = {
    "overview-detail": ("hybridflow", 178, "overview above one expanded operation",
                        "stack the overview and detail, with local return paths"),
    "offline-online": ("bandmas", 178, "online path above training, with decisions on the right",
                       "stack training, frozen model and online decisions"),
    "state-update": ("idea-graph", 178, "matched snapshots around parallel edits, decision below",
                     "stack aligned snapshots with edit rows between them and feedback outside"),
    "graph-mapping": ("s-dag", 85, "matched graphs side by side with the mapping between them",
                      "stack aligned graphs and keep the mapping beside the first graph"),
}
PLOTS = {
    "comparison": ("aligned axes", "one comparison per row"),
    "magnitude": ("shared scale", "scale below panel"),
    "deviation": ("shared centered scale", "centered scale below panel"),
}
# These are reading tasks derived from the examples in references/published.md.
TRACE = {
    "overview-detail": "Repeat a selected object ID in the overview and detail. State when the selection is illustrative.",
    "offline-online": "Group operations by phase. Label exactly what crosses the training boundary and when.",
    "state-update": "Keep shared nodes in place. Label added links in the new view and removed links in the old view.",
    "graph-mapping": "Reuse the same IDs across representations and make any omissions explicit.",
}
VIEWS = {
    "sweep": "ordered observations with direct labels and a measured comparison point",
    "parity": "one point per matched unit with an equal-value diagonal",
}
SIZES = {"panel": 10, "stage": 9.5, "label": 8.5, "small": 7.5}
MARKS = (("o", "-"), ("s", "--"), ("^", "-."), ("D", ":"))
PALETTE = (("#006B9E", "#E5F2FA"), ("#AC4900", "#FFF0DD"),
           ("#007361", "#E1F4EE"), ("#724195", "#F3EBFB"))
SLOTS = ("primary", "accent", "success", "secondary")
PALETTES = Path(__file__).resolve().parents[1] / "assets" / "palettes.json"
LIGHT_DEFAULTS = {"pipeline":"lagoon", "routing":"garden", "exchange":"garden", "graph":"sorbet"}


def light_scheme(name, keys):
    """Resolve a hue family for each named role. Preserve the key order in paper themes."""
    data = json.loads(PALETTES.read_text(encoding="utf8"))
    if name not in data["schemes"]:
        raise ValueError(f"Unknown palette {name!r}. Choose from {', '.join(data['schemes'])}")
    scheme = data["schemes"][name]
    by_role = scheme["modules"]
    used = {by_role[k] for k in keys if k in by_role}
    pool = [h for h in dict.fromkeys(by_role.values()) if h not in used]
    result = {}
    for i, key in enumerate(keys):
        hue = by_role.get(key)
        if hue is None:
            if scheme["treatment"] == "focus":
                hue = by_role["router"] if key == "focus" else "slate"
            elif scheme["treatment"] == "stages":
                hue = list(by_role.values())[min(i, 4)]
            else:
                hue = pool.pop(0) if pool else "slate"
        steps = data["hues"][hue]
        fill = steps["fill"]
        if scheme["treatment"] == "stages":
            fill = "#FFFFFF"
        elif scheme["treatment"] == "focus" and hue == "slate":
            fill = steps["wash"]
        result[key] = dict(color=steps["line"], fill=fill, wash=steps["wash"],
                           accent=steps["accent"], hue=hue)
    return data, scheme["treatment"], result


def rgb(color):
    if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        raise ValueError(f"Expected opaque #RRGGBB, got {color!r}")
    return [int(color[i:i+2], 16) for i in (1, 3, 5)]


def composite(foreground, background, opacity):
    """Approximate a draw.io fill over one opaque sRGB surface (opacity in percent)."""
    channels = zip(rgb(foreground), rgb(background))
    return "#" + "".join(f"{(a*opacity + b*(100-opacity) + 50)//100:02X}" for a,b in channels)


def contrast(a, b):
    def luminance(color):
        def linear(x):
            return x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
        return sum(w * linear(x / 255) for w, x in zip((.2126, .7152, .0722), rgb(color)))
    lo, hi = sorted((luminance(a), luminance(b)))
    return (hi + .05) / (lo + .05)


def positive(x, field):
    if type(x) not in (int, float) or not math.isfinite(x) or x <= 0:
        raise ValueError(f"{field} must be finite and positive")
    return x


def preset_data(preset):
    if preset == "none":
        return {}
    if preset != "auto":
        return json.loads(Path(preset).expanduser().read_text(encoding="utf8"))
    found = []
    for path in sorted((Path.home() / ".drawio-skill/styles").glob("*.json")):
        item = json.loads(path.read_text(encoding="utf8"))
        if isinstance(item, dict) and item.get("default") is True:
            found.append(item)
    if len(found) > 1:
        raise ValueError("Multiple draw.io defaults. Choose --preset PATH or none")
    return found[0] if found else {}


def resolve(kind, width_mm=None, *, keys=(), mode="new", style=None, mono=False,
            center=None, preset="auto", canvas=None, palette="auto", fill_opacity=None,
            structure=None, view=None):
    """Return a JSON-compatible plan. A saved plan's theme is reusable by role ID."""
    if kind not in {**DIAGRAMS, **PLOTS} or mode not in ("new", "match", "refine"):
        raise ValueError("Unknown task or mode")
    if mode == "refine":
        return {"kind": kind, "mode": mode, "action": "Keep the baseline. Patch only requested properties."}
    if style is None:
        style = {}
    if not isinstance(style, dict):
        raise ValueError("Style must be an object")
    previous = style
    style = style.get("theme", style)
    if not isinstance(style, dict) or (mode == "match" and not style):
        raise ValueError("Supply measured reference properties in --style for a match")
    diagram = kind in DIAGRAMS
    if structure is not None and (not diagram or mode != "new" or structure not in STRUCTURES):
        raise ValueError("Choose a known --structure only for a new method diagram")
    if view is not None and (kind != "comparison" or mode != "new" or view not in VIEWS):
        raise ValueError("Choose a known --view only for a new comparison plot")
    heatmap = kind in ("magnitude", "deviation")
    if kind == "deviation":
        if type(center) not in (int, float) or not math.isfinite(center):
            raise ValueError("A deviation needs a finite, scientifically justified --center")
    elif center is not None:
        raise ValueError("Only a deviation has a center")
    if heatmap and keys:
        raise ValueError("Use a scale for measured cells. Resolve categorical overlays separately")
    width = (178 if diagram else 85) if width_mm is None else positive(width_mm, "width")
    compact = width < 120
    rule = (DIAGRAMS if diagram else PLOTS)[kind]
    # Match and local changes never inherit a competing machine-wide default.
    local = preset_data(preset) if preset != "auto" or (diagram and mode == "new") else {}
    font = local.get("font", {})
    extras = local.get("extras", {})
    theme = {"family": font.get("fontFamily", "Arial" if diagram else "DejaVu Sans"),
             "paper": extras.get("background", "#FFFFFF"),
             "ink": extras.get("fontColor", "#192D40"), "secondary": "#40556A",
             "sizes_pt": dict(SIZES), "roles": {}}
    unknown = style.keys() - theme.keys()
    if unknown:
        raise ValueError(f"Unknown theme properties: {sorted(unknown)}")
    for prop in ("family", "ink", "paper", "secondary"):
        if prop in style:
            theme[prop] = style[prop]
    if not isinstance(theme["family"], str) or not theme["family"].strip():
        raise ValueError("Use one nonempty text family")
    sizes = style.get("sizes_pt", {})
    if not isinstance(sizes, dict) or sizes.keys() - SIZES.keys():
        raise ValueError("Unknown type role in sizes_pt")
    theme["sizes_pt"].update({name: positive(v, name) for name, v in sizes.items()})
    roles = style.get("roles", {})
    if not isinstance(roles, dict):
        raise ValueError("Expected roles keyed by stable names")
    if view == "parity":
        keys = keys or list(roles) or ["x", "y"]
        if len(keys) != 2:
            raise ValueError("Parity requires two series in x, y order")
    if not keys and not heatmap:
        keys = list(roles) or (["focus"] if diagram else ["series"])
    if len(set(keys)) != len(keys) or any(not str(k).strip() for k in keys):
        raise ValueError("Use unique, nonempty role IDs")
    # Keep inactive roles so a subset or a later panel cannot reassign their marks.
    names = list(dict.fromkeys([*roles, *keys]))
    layout = rule[int(compact)]
    notes, warnings = [], []
    many = len(keys) > (5 if diagram else len(MARKS))
    if palette == "auto":
        palette = "preset"
        if mode == "new" and preset in ("auto", "none") and not roles:
            palette = LIGHT_DEFAULTS.get(kind, "preset")
    if mono:
        palette = "preset"
    treatment, shades = "standard", {}
    data = None
    if palette != "preset":
        if heatmap:
            raise ValueError("Use a sequential or diverging scale for quantitative maps")
        data, treatment, shades = light_scheme(palette, names)
        for k in ("ink", "secondary"):
            if k not in style:
                theme[k] = data[k]
    elif not mono and previous.get("theme") and roles:
        treatment = previous.get("treatment", treatment)
        palette = previous.get("palette", palette)
    if many:
        if structure is None:
            layout = "labeled groups" if diagram else "directly labeled small multiples with shared axes"
        notes.append("Use direct labels for every role. Use position to separate groups.")
    if structure:
        page_id, template_mm, wide_layout, compact_layout = STRUCTURES[structure]
        layout = compact_layout if compact else wide_layout
        notes.append(TRACE[structure])
        if width != template_mm:
            notes.append(f"Reflow the {template_mm} mm template at {width:g} mm. Check placed type sizes.")
    if mono:
        theme.update(ink="#222222", secondary="#424242", paper="#FFFFFF")
    for index, name in enumerate(names):
        i = index % len(MARKS)
        slot = local.get("palette", {}).get(SLOTS[i]) or {}
        supplied = roles.get(name, {})
        if not isinstance(supplied, dict) or supplied.keys() - {"color","fill","marker","line","wash","accent","hue"}:
            raise ValueError(f"Unknown mark property for {name}")
        color = slot.get("strokeColor", PALETTE[i][0])
        fill = supplied.get("fill", slot.get("fillColor", PALETTE[i][1]))
        if many or index >= len(MARKS):
            slot, color, fill = {}, theme["ink"], theme["paper"]
        # Adapt pale preset strokes, but never silently alter an explicit reference.
        if slot and not shades and not mono and "color" not in supplied:
            initial = color
            for factor in range(95, 0, -5):
                if min(contrast(color, b) for b in (theme["paper"], fill)) >= 3:
                    break
                color = "#" + "".join(f"{round(c*factor/100):02X}" for c in rgb(initial))
            if color != initial:
                notes.append(f"{name} stroke darkened from {initial} to {color} for contrast")
        mark = dict(color=color, fill=fill, marker=MARKS[i][0], line=MARKS[i][1])
        if diagram or not many:
            mark.update(shades.get(name, {}))
        if "hue" in supplied and not mono:
            if data is None:
                data = json.loads(PALETTES.read_text(encoding="utf8"))
            hue = supplied["hue"]
            if hue not in data["hues"]:
                raise ValueError(f"Unknown color family {hue!r} for {name}")
            tones = data["hues"][hue]
            mark.update(color=tones["line"], fill=tones["fill"], accent=tones["accent"],
                        wash=tones["wash"])
        mark.update(supplied)
        if mono:
            for prop in ("wash","accent","hue"):
                mark.pop(prop, None)
            mark.update(color=("#181818", "#505050", "#333333", "#666666")[i],
                        fill=("#FFFFFF", "#F0F0F0", "#F8F8F8", "#EBEBEB")[i])
        for prop in ("color","fill","wash","accent"):
            if prop in mark:
                rgb(mark[prop])
        if any(not isinstance(mark[prop], str) for prop in ("line","marker")):
            raise ValueError(f"Use string markers and line patterns for {name}")
        theme["roles"][name] = mark
    ink, secondary, paper = (theme[p] for p in ("ink", "secondary", "paper"))
    visible_fills = {}
    if diagram:
        # Adjust the module surface only. Existing references and white modules
        # over colored stages retain their own treatment.
        if fill_opacity is None:
            light = mode == "new" and treatment in ("modules", "focus") and not mono
            fill_opacity = previous.get("drawio", {}).get("fillOpacity", 25 if light else 100)
        if type(fill_opacity) is not int or not 0 <= fill_opacity <= 100:
            raise ValueError("Fill opacity must be an integer from 0 to 100")
    elif fill_opacity is not None:
        raise ValueError("--fill-opacity applies to diagram modules only")
    checks = {}
    def check(name, fg, bg, minimum):
        value = contrast(fg, bg)
        checks[name] = round(value, 3)
        if value < minimum:
            warnings.append(f"{name} falls below {minimum}:1")
    check("ink on paper", ink, paper, 4.5)
    check("secondary on paper", secondary, paper, 4.5)
    seen = set()
    for name in keys:
        mark = theme["roles"][name]
        check(name + " mark on paper", mark["color"], paper, 3)
        if diagram:
            base = mark.get("wash", paper) if treatment == "stages" else paper
            visible = composite(mark["fill"], base, fill_opacity)
            visible_fills[name] = visible
            check(name + " mark on fill", mark["color"], visible, 3)
            check(name + " text on fill", ink, visible, 4.5)
            if "wash" in mark:
                check(name + " text on wash", ink, mark["wash"], 4.5)
                check(name + " links on wash", secondary, mark["wash"], 3)
            if "accent" in mark:
                check(name + " outline on detail", ink, mark["accent"], 3)
        pair = mark["marker"], mark["line"]
        if not diagram and not many and pair in seen:
            warnings.append(f"Give {name} a distinct marker or line pattern")
        seen.add(pair)
    candidates = list(rule[2]) if diagram else []
    if kind == "routing":
        candidates = [name for name in candidates if name in keys]
    plan = dict(kind=kind, mode=mode, width_mm=width, layout=layout,
                palette=palette, treatment=treatment,
                icon_candidates=candidates, preset=local.get("name"),
                mono=mono, theme=theme, active_roles=list(keys), contrast=checks,
                notes=notes, warnings=warnings)
    sizes = theme["sizes_pt"]
    if diagram:
        if structure:
            plan["structure"] = structure
            plan["template"] = {"file": "assets/layouts.drawio", "page_id": page_id,
                                "width_mm": template_mm}
        plan["stroke_pt"] = {"connector": .85, "border": .65, "icon": 1.0}
        plan["drawio"] = {"fillOpacity": fill_opacity, "visible_fills": visible_fills}
        if canvas is not None:
            scale = positive(canvas, "canvas") * 25.4 / (72 * width)
            plan["drawio"].update({"units_per_pt": scale, "fontSize": {
                k: round(v * scale, 2) for k, v in sizes.items()},
                "strokeWidth": {k: round(v * scale, 2) for k, v in plan["stroke_pt"].items()}})
    else:
        if canvas is not None:
            raise ValueError("--canvas is for a diagram")
        if view:
            plan["view"] = view
            if not many:
                plan["layout"] = VIEWS[view]
            if view == "parity":
                plan["axes"] = {"aspect": "equal", "adjustable": "box"}
                notes.extend([
                    f"Match {keys[0]} (x) and {keys[1]} (y) by ID. Check units and denominators.",
                    "Use identical limits and transforms, draw y = x, and offset labels only.",
                ])
            else:
                notes.append("Plot tested settings at their true positions. Label any log base and distinguish observed from interpolated values.")
        plan["rc"] = {"font.family": theme["family"], "font.size": sizes["label"],
                      "axes.labelsize": sizes["label"], "axes.titlesize": sizes["stage"],
                      "xtick.labelsize": sizes["small"], "ytick.labelsize": sizes["small"],
                      "legend.fontsize": sizes["small"], "axes.linewidth": .65,
                      "lines.linewidth": 1.35, "lines.markersize": 4.5,
                      "text.color": ink, "axes.labelcolor": ink, "axes.edgecolor": secondary,
                      "xtick.color": ink, "ytick.color": ink, "figure.facecolor": paper,
                      "axes.facecolor": paper, "pdf.fonttype": 42, "svg.fonttype": "none",
                      "savefig.bbox": None}
        if heatmap:
            plan["cmap"] = "gray_r" if mono else ("RdBu_r" if kind == "deviation" else "cividis")
            if kind == "deviation":
                plan["center"] = center
                if mono:
                    notes.append("Label signs and the center explicitly on the grayscale ramp")
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=[*DIAGRAMS, *PLOTS])
    parser.add_argument("--mode", choices=["new", "match", "refine"], default="new")
    parser.add_argument("--width-mm", type=float, help="Placed width, defaults to 178 for diagrams and 85 for plots")
    parser.add_argument("--structure", choices=STRUCTURES, help="Dependency pattern for a new diagram")
    parser.add_argument("--view", choices=VIEWS, help="Reading task for a new comparison plot")
    parser.add_argument("--canvas", type=float, help="Cropped diagram width in editor units")
    parser.add_argument("--fill-opacity", type=int, help="Module fill percentage (25 means 75%% transparent)")
    parser.add_argument("--keys", nargs="+", default=[], help="Stable IDs for categorical roles")
    parser.add_argument("--style", type=Path, help="Style properties or an earlier plan in JSON")
    parser.add_argument("--preset", default="auto", help="draw.io preset JSON path, auto or none")
    parser.add_argument("--palette", default="auto",
                        help="auto, garden, lagoon, sorbet, porcelain, grove, focus, or preset for original preset colors")
    parser.add_argument("--mono", action="store_true")
    parser.add_argument("--center", type=float, help="Reference value for a deviation map")
    parser.add_argument("--strict", action="store_true", help="Exit 1 for unresolved contrast or series warnings")
    args = vars(parser.parse_args())
    strict = args.pop("strict")
    try:
        if args["style"] is not None:
            args["style"] = json.loads(args["style"].read_text(encoding="utf8"))
        result = resolve(**args)
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
        if strict and result.get("warnings"):
            return 1
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
