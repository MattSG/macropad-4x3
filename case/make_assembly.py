import json
from pathlib import Path
import runpy

# Assembled and exploded views. The PCB comes in as KiCad's STEP with every component model
# (Cherry MX, EC11, RP2040, LEDs, passives); only off-board parts are modelled here.
def oled_stl(cx, cy, z, pitch=(17.5/64, 35.05/128), h=.03):
    """oled_home.txt (64 x 128, '#' = lit) as an STL of one box per horizontal run of lit pixels."""
    px, py = pitch
    facets = []
    for r, line in enumerate(Path("oled_home.txt").read_text().split()):
        c = 0
        while c < 64:
            if line[c] != "#":
                c += 1
                continue
            start = c
            while c < 64 and line[c] == "#":
                c += 1
            x0, x1 = cx + (start-32)*px, cx + (c-32)*px
            y1 = cy + (64-r)*py - .02
            y0 = y1 - py + .04
            v = [(x, y, zz) for zz in (z, z+h) for x, y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
            for a, b, d in ((0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)):
                facets.append("facet normal 0 0 0\nouter loop\n" + "".join("vertex %.4f %.4f %.4f\n" % v[k] for k in (a,b,d)) + "endloop\nendfacet\n")
    return "solid oled\n" + "".join(facets) + "endsolid oled\n"


for exploded in (False, True):
    model = runpy.run_path("make_enclosure.py")
    commands = model["commands"]
    step, box = model["step"], model["box"]
    knob_x, knob_y = model["knob"]
    gx, gy = model["glass"][:2]
    pcb_z = 42 if exploded else 8
    plate_raise = 57 if exploded else 0
    caps_z = 89 if exploded else 19.8   # MX stem top 24.8; skirt 5.2 above plate clears 4 mm travel
    knob_z = 89 if exploded else 17.6   # EC11 H20 shaft tops out at 29.6
    screw_drop = -14 if exploded else 0

    if exploded:
        step("solid.move", bodies=["Top"], translate=[0,0,plate_raise])
        step("solid.move", bodies=["Band"], translate=[0,0,18])
    step("file.insert_step", path=str(Path("Macropad-assembly.step").resolve()), name="PCB assembly",
         matrix=[[1,0,0,0],[0,1,0,0],[0,0,1,pcb_z]])

    def color(body, value):
        step("appearance.assign", bodies=[body], color=value)

    for row in range(3):
        for col in range(4):
            i = 4*row+col+1
            x, y = model["KEY_X"]+col*model["PITCH"], model["KEY_Y"]-row*model["PITCH"]
            diffuser = f"RGB window {i}"
            box(diffuser, x-1.63, y+8.31, 14.42+plate_raise, 3.26, 1.34, .17)
            color(diffuser, "#f1ece2")
            # XDA: uniform 9.1 mm profile, 18 mm base drafted 10 deg to a ~14.8 mm top, shallow spherical dish.
            cap = f"Keycap {i}"
            box(cap, x-9, y-9, caps_z, 18, 18, 9.1)
            step("solid.draft", body=cap, angle=10, neutral={"origin":[0,0,caps_z],"normal":[0,0,1]},
                 faces=[[x-9,y,caps_z+4.55],[x+9,y,caps_z+4.55],[x,y-9,caps_z+4.55],[x,y+9,caps_z+4.55]])
            step("solid.fillet", body=cap, radius=2,
                 edges=[[x+sx*8.2,y+sy*8.2,caps_z+4.55] for sx in (-1,1) for sy in (-1,1)])
            step("solid.fillet", body=cap, radius=.8, edges=[[x,y+7.4,caps_z+9.1]])
            step("solid.sphere", radius=40, center=[x,y,caps_z+9.1+40-.5], operation="cut", targets=[cap])
            color(cap, "#e3e0d8")

    # Captive, non-adhesive soft foam rails. Uncompressed stock is 2.4 mm.
    # Keep the centre open for the harness and the rear of the display.
    for side, x, y, length in (("Left",77,30,25), ("Right",99,30,12), ("Upper right",99,56,10)):
        rail = side + " OLED spring"
        box(rail, x, y, 9.6 + (49 if exploded else 0), 3, length, 2.4 if exploded else 1.9)
        color(rail, "#ba8150")
    # Waveshare 1.54" OLED: 43 x 37.5 module under the plate, glass flush in the plate aperture.
    box("OLED module PCB", gx-37.5/2, gy-43/2+.3, 11.5+plate_raise, 37.5, 43, 1.6)
    color("OLED module PCB", "#1f4e86")
    box("OLED glass", gx-27.22/2, gy-42.04/2, 13.1+plate_raise, 27.22, 42.04, 1.48)
    color("OLED glass", "#101418")
    # The firmware's home screen (a frame from the OLED emulator) as raised pixels in the active area.
    stl = Path("Exploded-oled.stl" if exploded else "Assembled-oled.stl").resolve()
    stl.write_text(oled_stl(gx, gy, 14.6+plate_raise))
    step("file.insert_mesh", path=str(stl), name="OLED pixels", units="mm")
    color(stl.stem, "#e9f1ff")

    step("solid.cylinder", body_name="Volume knob", base=[knob_x,knob_y,knob_z], diameter=24, height=13.5)
    step("solid.fillet", body="Volume knob", radius=1.2, edges=[[knob_x+12,knob_y,knob_z+13.5]])
    # Straight knurl: 60 grooves on the lower 10 mm, smooth band at the top.
    step("solid.cylinder", name="Knurl groove", base=[knob_x+12.15,knob_y,knob_z-.1], diameter=.9, height=10.1,
         operation="cut", targets=["Volume knob"])
    step("solid.pattern.circular", features=["Knurl groove"], axis={"origin":[knob_x,knob_y,0],"dir":[0,0,1]}, count=60)
    step("solid.cylinder", base=[knob_x,knob_y,knob_z-.1], diameter=6.1, height=13.4, operation="cut",
         targets=["Volume knob"])
    # Recess for the M7 bushing (to z 21.1) so the knob clears it.
    step("solid.cylinder", base=[knob_x,knob_y,knob_z-.1], diameter=8.5, height=5.2, operation="cut",
         targets=["Volume knob"])
    color("Volume knob", "#3b3d42")

    # Hardware. Screws: ISO 7380 M2x10 with a modelled thread. Inserts: M2x3 brass, 3.5 mm knurled bands on a 3.1 mm core,
    # tapped M2. An insert overlaps the 3.2 mm hole on purpose: it is melted in.
    for i,(x,y) in enumerate(model["mounts"],1):
        seat = 2.5 + screw_drop
        screw = f"M2 screw {i}"
        step("parts.fastener", family="button_head_cap_screw", size="M2", length=10, point=[x,y,seat], direction=[0,0,-1], name=screw)
        if exploded:     # threads only show here, and the assembled scene stays light
            step("solid.thread", face=[x+1,y,seat+5], designation="M2", modeled=True)
        insert = f"M2 insert {i}"
        base = 9.65 + (plate_raise-10 if exploded else 0)
        step("solid.cylinder", body_name=insert, base=[x,y,base], diameter=3.1, height=3)
        for band, (low, height) in enumerate(((.4,.9),(1.7,.9))):
            ring = f"{insert} knurl {band+1}"
            step("solid.cylinder", body_name=ring, base=[x,y,base+low], diameter=3.5, height=height)
            if exploded:
                step("solid.cylinder", name=f"{ring} groove", base=[x+1.8,y,base+low-.1], diameter=.32, height=height+.2, operation="cut", targets=[ring])
                step("solid.pattern.circular", features=[f"{ring} groove"], axis={"origin":[x,y,0],"dir":[0,0,1]}, count=20)
            step("solid.combine", target=insert, tools=[ring], operation="join")
        step("solid.cylinder", base=[x,y,base-.1], diameter=2.0, height=3.2, operation="cut", targets=[insert])
        color(insert, "#c79a3b")
    for i,(x,y) in enumerate(model["feet"],1):
        foot = f"Rubber foot {i}"
        step("solid.cylinder", body_name=foot, base=[x,y,-1.4+(screw_drop-6 if exploded else 0)], diameter=7.8, height=2.2)
        color(foot, "#2a2a2a")

    Path("Exploded.json" if exploded else "Assembled.json").write_text(json.dumps(dict(commands=commands), indent=2))
