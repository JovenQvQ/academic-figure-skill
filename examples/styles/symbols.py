"""Draw eight original, portable draw.io stencils on a 32-unit grid."""
import argparse
import base64
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET
import zlib

WHITE, INK = "#FFFFFF", "#314257"
ICONS = {"agent":("Agent","#82DFC8"),"query":("Query","#A0CCFF"),
         "message":("Message","#FFBD8D"),"packet":("Packet","#CEB1FA"),
         "clock":("Time","#FFCB75"), "router":("Router","#A3D88A"),
         "edge":("Edge","#FFA7A4"), "cloud":("Cloud","#70CFFE")}


def stencil(name):
    """The current fill supplies the accent. White areas remain independent."""
    shape = ET.Element("shape", name=ICONS[name][0], h="32",w="32",
                       aspect="fixed",strokewidth="inherit")
    g = ET.SubElement(shape,"foreground")
    ET.SubElement(g,"linejoin",join="round")
    ET.SubElement(g,"linecap",cap="round")

    def draw(kind,fill,stroke,**attrs):
        ET.SubElement(g,"save")
        if fill not in (None, "accent"):
            ET.SubElement(g,"fillcolor",color=fill)
        elem=ET.SubElement(g,kind,{k:str(v) for k,v in attrs.items()})
        ET.SubElement(g,("fill" if fill else "")+("stroke" if stroke else ""))
        ET.SubElement(g,"restore")
        return elem

    def path(d,fill=None,stroke=True):
        node=draw("path",fill,stroke)
        parts=iter(d.split())
        for op in parts:
            tag, fields={"M":("move","x y"),"L":("line","x y"),"Z":("close",""),
                         "Q":("quad","x1 y1 x2 y2"),"C":("curve","x1 y1 x2 y2 x3 y3")}[op]
            ET.SubElement(node,tag,{f:next(parts) for f in fields.split()})

    def box(x,y,w,h,r,fill="accent",stroke=True):
        draw("roundrect",fill,stroke,x=x,y=y,w=w,h=h,arcsize=100*r/min(w,h))

    def circle(x,y,r,fill="accent",stroke=True):
        draw("ellipse",fill,stroke,x=x-r,y=y-r,w=2*r,h=2*r)

    if name=="agent":
        path("M 16 9 L 16 5")
        circle(16,3.9,2)
        box(1.7,14,28.6,8,2.2)
        box(4.9,8.3,22.2,19.7,6,WHITE)
        box(7.5,11.5,17,10.2,4,"accent",False)
        path("M 12 15 L 12 17.8 M 20 15 L 20 17.8 M 13 23.2 Q 16 25.4 19 23.2")
    elif name=="query":
        box(3,7,19,22,2.5)
        path("M 7 6 Q 7 3 10 3 L 21 3 L 27 9 L 27 22 Q 27 25 24 25 L 10 25 Q 7 25 7 22 Z",WHITE)
        path("M 21 3 L 21 9 L 27 9","accent")
        path("M 11 10 L 16 10 M 11 14 L 20 14 M 11 18 L 16 18")
        circle(23.5,22.5,7)
        path("M 21.6 20.4 C 21.6 18.1 25.9 18 25.6 20.5 C 25.5 22 23.5 21.8 23.5 23.4")
        circle(23.5,26,0.85,INK,False)
    elif name=="message":
        path("M 2.5 12 L 14 3.2 Q 16 1.8 18 3.2 L 29.5 12 L 29.5 25 Q 29.5 28 26 28 L 6 28 Q 2.5 28 2.5 25 Z","accent")
        box(6.3,5.5,19.4,18,2,WHITE)
        path("M 10.5 10 L 21.5 10 M 10.5 14 L 17.5 14")
        path("M 2.5 12 L 16 22 L 29.5 12 L 29.5 25 Q 29.5 28 26 28 L 6 28 Q 2.5 28 2.5 25 Z","accent")
        path("M 4 26.5 L 13 20 M 28 26.5 L 19 20")
    elif name=="packet":
        path("M 3 20 L 16 13 L 29 20 L 29 23 L 16 30 L 3 23 Z",WHITE)
        path("M 3 14 L 16 7 L 29 14 L 29 17 L 16 24 L 3 17 Z","accent")
        path("M 3 9 L 16 2 L 29 9 L 29 12 L 16 19 L 3 12 Z",WHITE)
        path("M 3 9 L 16 2 L 29 9 L 16 16 Z","accent")
        path("M 10 9 L 16 5.9 M 15 10.8 L 19 8.7")
    elif name=="clock":
        box(12,1.4,8,4,1.5)
        path("M 23.3 8.5 L 26.3 5.5 M 24.5 4 L 28 7")
        circle(16,17.5,12,WHITE)
        path("M 16 8.3 C 22 8.3 25.2 12.6 25.2 17.5 C 25.2 20.3 24 22.6 21.7 24.7 L 16 17.5 Z","accent",False)
        path("M 16 9 L 16 17.5 L 22 21.5 M 7.3 17.5 L 8.5 17.5 M 16 25 L 16 26")
        circle(16,17.5,1.5)
    elif name=="router":
        path("M 6 16 L 12.3 16 Q 16 16 16 12.3 L 16 9 Q 16 6 19 6 L 24 6 M 12 16 Q 16 16 16 20 L 16 23 Q 16 26 19 26 L 24 26")
        box(1.7,12,8,8,2,WHITE)
        circle(26,6,4)
        circle(26,26,4)
        path("M 16 10 L 22 16 L 16 22 L 10 16 Z","accent")
    elif name=="cloud":
        path("M 8 21 C 0 21 0 10 7.7 9.4 C 10 0 22 0.6 24 9 C 32 8.8 33 21 24 21 Z",WHITE)
        path("M 8.5 13.5 Q 8.9 12.2 10.6 12 C 11 8 13 6.5 16 6.5",None)
        box(8,15.2,20,6.9,2)
        box(8,22.1,20,6.9,2,WHITE)
        for y in (18.65,25.55):
            circle(12,y,1,INK,False)
            path(f"M 19 {y} L 24 {y}")
    elif name=="edge":
        box(4,4.5,24,20,2.6,WHITE)
        box(6.2,6.8,19.6,15.6,1.3,"accent",False)
        path("M 1.7 24 L 30.3 24 Q 30.3 28 26 28 L 6 28 Q 1.7 28 1.7 24 Z",WHITE)
        path("M 14 8.9 L 14 11 M 18 8.9 L 18 11 M 14 18 L 14 20.4 M 18 18 L 18 20.4 M 10 12.6 L 12 12.6 M 10 16.6 L 12 16.6 M 20 12.6 L 22 12.6 M 20 16.6 L 22 16.6")
        box(12,10.6,8,8,1.5,WHITE)
        box(14.5,13.1,3,3,.5,"accent",False)
    data=quote(ET.tostring(shape,encoding="unicode"),safe="-_.!~*'()").encode()
    return base64.b64encode(zlib.compress(data,9)[2:-4]).decode()


def library():
    doc = ET.Element("mxfile",host="drawio")
    page = ET.SubElement(doc,"diagram",id="symbols",name="Icons")
    model = ET.SubElement(page,"mxGraphModel",page="0",grid="0",background=WHITE)
    root=ET.SubElement(model,"root")
    ET.SubElement(root,"mxCell",id="0")
    ET.SubElement(root,"mxCell",id="1",parent="0")

    def cell(key,parent,x,y,w,h,style,value=""):
        v=ET.SubElement(root,"mxCell",id=key,parent=parent,value=value,vertex="1",style=style)
        ET.SubElement(v,"mxGeometry",x=str(x),y=str(y),width=str(w),height=str(h),attrib={"as":"geometry"})

    for i,(key,(title,accent)) in enumerate(ICONS.items()):
        x = 160*i
        cell(key,"1",x+32,6,96,96,"group;")
        cell(key+"-art",key,0,0,96,96,
             f"shape=stencil({stencil(key)});strokeColor={INK};fillColor={accent};strokeWidth=4.35;")
        cell("caption-"+key,"1",x,108,160,45,
             f"text;html=0;spacing=0;align=center;verticalAlign=middle;strokeColor=none;fillColor=none;fontFamily=Georgia;fontSize=28;fontColor={INK};",title)
    ET.indent(doc)
    return ET.ElementTree(doc)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path)
    with parser.parse_args().file.open("xb") as f:
        library().write(f,encoding="utf-8",xml_declaration=True)
