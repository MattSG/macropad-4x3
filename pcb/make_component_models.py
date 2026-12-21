import json
from pathlib import Path
import runpy

p=Path("Macropad.3dshapes")
p.mkdir(exist_ok=True)
for kind in ("Alps-EC11E15244G1",):
    model=runpy.run_path("make_enclosure.py")
    model["commands"].clear()
    step,box=model["step"],model["box"]
    groups={}
    def block(name,x,y,z,w,d,h,color):
        box(name,x,y,z,w,d,h)
        groups[name]=color
    if kind=="Gateron-3pin":
        x,y=-2.54,-5.08
        block("Bottom housing",x-6.8,y-6.8,0,13.6,13.6,3.3,"#b7ada0")
        block("Upper housing",x-7,y-7,3.3,14,14,4.1,"#ece2c8")
        block("Stem",x-3.1,y-3.1,7.4,6.2,6.2,3.5,"#e0aa3d")
        block("Cross A",x-2.1,y-.56,10.9,4.2,1.12,.85,"#e8ba55")
        block("Cross B",x-.56,y-2.1,10.9,1.12,4.2,.85,"#e8ba55")
    elif kind=="Alps-EC11E15244G1":
        # Alps EC11E vertical, H20: shaft on pin C's line midway between the mounting tabs,
        # 11.7 mm housing, M7 bushing, 6 mm D-shaft topping out 20 mm above the seating plane.
        x,y=7.5,-2.5
        block("Metal housing",x-5.85,y-6,0,11.7,12,6.5,"#a9aeb4")
        block("Retainer",x-6.05,y-6,0,12.1,12,1.3,"#444955")
        step("solid.cylinder",body_name="Bushing",base=[x,y,6.5],diameter=7,height=5)
        groups["Bushing"]="#c3c7cc"
        step("solid.cylinder",body_name="Shaft",base=[x,y,11.5],diameter=6,height=8.5)
        block("Shaft flat",x+1.5,y-3,15,2,6,5.1,"#a5a6ac")
        step("solid.combine",target="Shaft",tools=["Shaft flat"],operation="cut")
        groups.pop("Shaft flat")
        groups["Shaft"]="#a5a6ac"
        for n,(px,py) in enumerate([(0,0),(0,-2.5),(0,-5),(14.5,0),(14.5,-5)]):
            step("solid.cylinder",body_name=f"Pin {n}",base=[px,py,-3.5],diameter=.8,height=3.5)
            groups[f"Pin {n}"]="#c9ccd0"
        for n,py in enumerate((3.1,-8.1)):
            block(f"Mounting tab {n}",x-1.1,py-.25,-3.5,2.2,.5,3.5,"#a9aeb4")
    else:
        block("Package", -1.85,-1.75,0,3.7,3.5,.82,"#262b33")
        step("solid.cylinder",body_name="Diffused lens",base=[0,0,.82],diameter=2.8,height=.28)
        groups["Diffused lens"]="#f4e8d2"
    for body,color in groups.items():
        step("appearance.assign",bodies=[body],color=color)
    (p/(kind+".json")).write_text(json.dumps(dict(commands=model["commands"])))
