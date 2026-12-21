import json
from pathlib import Path
import runpy

# Assembled and exploded views. The PCB comes in as KiCad's STEP with every component model
# (Cherry MX, EC11, RP2040-Zero, LEDs, passives); only off-board parts are modelled here.
for exploded in (False, True):
    model = runpy.run_path("make_enclosure.py")
    commands = model["commands"]
    step, box = model["step"], model["box"]
    knob_x, knob_y = model["knob"]
    gx, gy = model["glass"][:2]
    pcb_z = 26 if exploded else 8
    plate_raise = 41 if exploded else 0
    caps_z = 73 if exploded else 19.8   # MX stem top 24.8; skirt 5.2 above plate clears 4 mm travel
    knob_z = 73 if exploded else 16.5   # EC11 H20 shaft tops out at 29.6
    screw_drop = -14 if exploded else 0

    if exploded:
        step("solid.move", bodies=["Plate"], translate=[0,0,plate_raise])
    step("file.insert_step", path=str(Path("Macropad-assembly.step").resolve()), name="PCB assembly",
         matrix=[[1,0,0,0],[0,1,0,0],[0,0,1,pcb_z]])

    def color(body, value):
        step("appearance.assign", bodies=[body], color=value)

    for row in range(3):
        for col in range(4):
            i = 4*row+col+1
            x, y = 7.46+col*19.05, 50.92-row*19.05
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

    # Waveshare 1.54" OLED: 43 x 37.5 module under the plate, glass flush in the plate aperture.
    box("OLED module PCB", gx-37.5/2, gy-43/2+.3, 11.5+plate_raise, 37.5, 43, 1.6)
    color("OLED module PCB", "#1f4e86")
    box("OLED glass", gx-27.22/2, gy-42.04/2, 13.1+plate_raise, 27.22, 42.04, 1.48)
    color("OLED glass", "#101418")
    # Portrait UI: big layer number, divider and action label in the 17.5 x 35 active area.
    for n,(x,y,w,h) in enumerate([(-.6,7,1.4,9),(-2.2,14.6,1.6,1.4),          # layer "1"
                                    (-7,3.6,14,.35),                            # divider
                                    (-7,-.5,11,1.1),(-7,-3.5,8,1.1),(-7,-6.5,12,1.1),(-7,-9.5,6,1.1)]):
        name = f"OLED pixels {n}"
        box(name, gx+x, gy+y, 14.58+plate_raise, w, h, .02)
        color(name, "#e9f1ff")

    step("solid.cylinder", body_name="Volume knob", base=[knob_x,knob_y,knob_z], diameter=24, height=13.5)
    step("solid.fillet", body="Volume knob", radius=1.2, edges=[[knob_x+12,knob_y,knob_z+13.5]])
    # Straight knurl: 60 grooves on the lower 10 mm, smooth band at the top.
    step("solid.cylinder", name="Knurl groove", base=[knob_x+12.15,knob_y,knob_z-.1], diameter=.9, height=10.1,
         operation="cut", targets=["Volume knob"])
    step("solid.pattern.circular", features=["Knurl groove"], axis={"origin":[knob_x,knob_y,0],"dir":[0,0,1]}, count=60)
    step("solid.cylinder", base=[knob_x,knob_y,knob_z-.1], diameter=6.1, height=13.4, operation="cut",
         targets=["Volume knob"])
    # Recess for the M7 bushing (to z 21.1) so the knob clears it.
    step("solid.cylinder", base=[knob_x,knob_y,knob_z-.1], diameter=8, height=5.2, operation="cut",
         targets=["Volume knob"])
    color("Volume knob", "#3b3d42")

    # Underside fasteners: M2x10 button heads recessed in the tray, nuts above the PCB.
    for i,(x,y) in enumerate(model["mounts"],1):
        head = f"M2 screw {i}"
        step("solid.cylinder", body_name=head, base=[x,y,1.2+screw_drop], diameter=3.5, height=1.3)
        step("solid.cylinder", base=[x,y,2.5+screw_drop], diameter=2.0, height=10, operation="join", targets=[head])
        color(head, "#5a5d62")
        nut = f"M2 nut {i}"
        step("solid.cylinder", body_name=nut, base=[x,y,pcb_z+1.6+(8 if exploded else 0)], diameter=4.6, height=1.6)
        step("solid.cylinder", base=[x,y,pcb_z+1.5+(8 if exploded else 0)], diameter=2.0, height=2.2,
             operation="cut", targets=[nut])
        color(nut, "#5a5d62")

    Path("Exploded.json" if exploded else "Assembled.json").write_text(json.dumps(dict(commands=commands), indent=2))
