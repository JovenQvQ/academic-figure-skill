"""Re-create the light palettes and their editable draw.io swatches in a fresh folder."""
from math import cos, radians, sin
from pathlib import Path
from xml.etree import ElementTree as ET
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"skills/academic-figure/scripts"))
from figure_style import contrast

# Hue in degrees. Four coordinated OKLCH lightness levels for different areas of ink.
HUES = dict(rose=355, coral=22, peach=53, honey=80, lemon=102, lime=125,
           sage=143, mint=164, teal=185, aqua=209, sky=232, blue=254,
           iris=277, lilac=303, orchid=329, slate=249)
TONES = dict(wash=(.968,.024), fill=(.917,.060), accent=(.815,.112), line=(.550,.122))
INK = "#314257"
ROLES = ["planner", "dag", "router", "cloud", "edge"]
# Each group has a stable module order, independent of the order used by a caller.
SCHEMES = {
    "garden": ("modules", ["mint","lilac","honey","sky","coral"]),
    "lagoon": ("modules", ["aqua","blue","iris","teal","slate"]),
    "sorbet": ("modules", ["peach","lemon","rose","orchid","sage"]),
    "porcelain": ("stages", ["blue","blue","peach","peach","peach"]),
    "grove": ("stages", ["mint","mint","lilac","lilac","lilac"]),
    "focus": ("focus", ["slate","slate","coral","slate","slate"]),
}


def srgb(light, chroma, hue):
    # OKLab to linear sRGB. Reduce chroma along the same hue until in gamut.
    def linear(c):
        a, b = c*cos(radians(hue)), c*sin(radians(hue))
        l = (light + .3963377774*a + .2158037573*b)**3
        m = (light - .1055613458*a - .0638541728*b)**3
        s = (light - .0894841775*a - 1.291485548*b)**3
        return (4.0767416621*l - 3.3077115913*m + .2309699292*s,
                -1.2684380046*l + 2.6097574011*m - .3413193965*s,
                -.0041960863*l - .7034186147*m + 1.707614701*s)
    lo, hi = 0, chroma
    for _ in range(26):
        c = (lo + hi) / 2
        if all(0 <= x <= 1 for x in linear(c)):
            lo = c
        else:
            hi = c
    def gamma(x):
        return 12.92*x if x <= .0031308 else 1.055*x**(1/2.4)-.055
    return "#" + "".join(f"{round(255*gamma(x)):02X}" for x in linear(lo))


def palette():
    hues = {}
    for name, angle in HUES.items():
        colors = {}
        for tone, (light, chroma) in TONES.items():
            if name == "slate":
                chroma *= .23
            sample = srgb(light,chroma,angle)
            if tone == "line":
                while contrast(sample, "#FFFFFF") < 4.55:
                    light -= .005
                    sample = srgb(light,chroma,angle)
            colors[tone] = sample
        hues[name] = colors
    recipes = {k:{"treatment":label,"modules":dict(zip(ROLES,names))}
               for k,(label,names) in SCHEMES.items()}
    return {"ink":INK, "secondary":"#516478", "hues":hues, "schemes":recipes}


def chart(data):
    doc = ET.Element("mxfile", host="drawio")
    page = ET.SubElement(doc, "diagram", id="colors", name="Color reference")
    model = ET.SubElement(page,"mxGraphModel",grid="0",page="0",background="#FFFFFF")
    root = ET.SubElement(model,"root")
    ET.SubElement(root,"mxCell",id="0")
    ET.SubElement(root,"mxCell",id="1",parent="0")

    def cell(key,x,y,w,h,value,fill="none",ink=INK,size=16,bold=False,align="center",font="Arial"):
        style = (f"html=0;rounded=1;arcSize=14;strokeColor=none;fillColor={fill};"
                 f"fontSize={size};fontFamily={font};fontStyle={int(bold)};"
                 f"fontColor={ink};align={align};verticalAlign=middle;spacing=0;")
        v=ET.SubElement(root,"mxCell",id=key,value=value,parent="1",vertex="1",style=style)
        ET.SubElement(v,"mxGeometry",x=str(x),y=str(y),width=str(w),height=str(h),attrib={"as":"geometry"})

    for side in range(2):
        x = side*648
        cell("hue-"+str(side),x,0,96,40,"Hue",size=17,bold=True,align="left")
        for i, title in enumerate(("Stage","Module","Detail","Line")):
            cell(f"heading-{side}-{i}",x+98+128*i,0,122,40,title,size=17,bold=True)
        for j, (name, colors) in enumerate(list(data["hues"].items())[side*8:(side+1)*8]):
            y = 44 + j*51
            cell(name,x,y,96,44,name.title(),align="left",bold=True)
            for i, (role,fill) in enumerate(colors.items()):
                cell(name+"-"+role,x+98+128*i,y,122,44,fill,fill=fill,
                     ink="#FFFFFF" if role=="line" else INK,size=16,font="Courier New")
    ET.indent(doc)
    return ET.ElementTree(doc)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    out=parser.parse_args().destination
    out.mkdir(exist_ok=False,parents=True)
    data=palette()
    (out/"palettes.json").write_text(json.dumps(data,indent=2)+"\n")
    chart(data).write(out/"colors.drawio",encoding="utf-8",xml_declaration=True)
