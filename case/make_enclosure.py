import json
from pathlib import Path

# Case coordinates: x = PCB x - 30, y = 97 - PCB y, z up from the bottom of the tray.
# Flush-plate design: the plate drops inside the tray rim, top faces level, no top fasteners.
# Four M2x10 screws from underneath go through the tray posts and the PCB into M2x3 heat-set inserts in
# bosses under the plate, so the same screws clamp tray, PCB and plate together.

commands = []
def step(command, **params):
    commands.append(dict(command=command, params=params))

def box(name, x, y, z, length, width, height, operation="new", target=None):
    params = dict(corner=[x,y,z], length=length, width=width, height=height,
                  operation=operation, name=name)
    if target:
        params["targets"] = [target]
    else:
        params["body_name"] = name
    step("solid.box", **params)

def cylinder(name, x, y, z, diameter, height, operation, target):
    step("solid.cylinder", base=[x,y,z], diameter=diameter, height=height,
         operation=operation, targets=[target], name=name)

def rounded(name, low, high, z, height, radius, knob_radius):
    """Rounded rectangle: `radius` on three corners, `knob_radius` on the bottom-right (knob) corner."""
    (x, y), (right, top) = low, high
    box(name, x, y, z, right-x, top-y, height)
    mid = z + height/2
    step("solid.fillet", body=name, radius=knob_radius, edges=[[right,y,mid]])
    step("solid.fillet", body=name, radius=radius, edges=[[x,y,mid],[x,top,mid],[right,top,mid]])

TOP = 14.6          # tray rim and plate top
PLATE = 1.5         # MX plate thickness
FLOOR = 2.0
WALL = 2.5
outer = ((-10.5,-7.0), (114.0,72.6))
R, KNOB_R = 4.0, 17.0   # knob corner concentric-ish with the 24 mm knob at (92, 10)
inner = ((outer[0][0]+WALL, outer[0][1]+WALL), (outer[1][0]-WALL, outer[1][1]-WALL))
gap = .25
plate = ((inner[0][0]+gap, inner[0][1]+gap), (inner[1][0]-gap, inner[1][1]-gap))
knob = (92.0, 10.0)
glass = (92.0, 25.0+42.34/2, 27.52, 42.34)   # 1.54" SSD1309 glass 27.22 x 42.04 + 0.15 per side
mounts = [(2.5,64.5),(56,64),(3,3),(69.5,3)]

rounded("Tray", *outer, 0, TOP, R, KNOB_R)
step("solid.fillet", body="Tray", radius=.8, edges=[[40,outer[0][1],TOP]])
step("solid.chamfer", body="Tray", distance=1.2, edges=[[40,outer[0][1],0]])
rounded("Cavity", *inner, FLOOR, TOP, R-WALL, KNOB_R-WALL)
step("solid.combine", target="Tray", tools=["Cavity"], operation="cut")
# USB-C on the top edge: a slot sized for the plug shell (8.4 x 2.6) with clearance.
box("USB-C slot", 78.3-5.25, inner[1][1]-.5, 1.4, 10.5, WALL+1, 4.6, "cut", "Tray")
for i,(x,y) in enumerate(mounts,1):
    cylinder(f"PCB post {i}", x, y, FLOOR-.1, 5.6, 8-FLOOR+.1, "join", "Tray")
    cylinder(f"M2 clearance {i}", x, y, -.1, 2.4, 8.2, "cut", "Tray")
    cylinder(f"Screw head counterbore {i}", x, y, -.1, 4.4, 2.6, "cut", "Tray")
# Pin holes under the RP2040-Zero BOOT/RESET buttons (module buttons face the floor, U1 at PCB (108.3,41.75)).
for name,(x,y) in [("Button 1",(73.73,51.0)),("Button 2",(82.87,51.0))]:
    cylinder(f"{name} pin hole", x, y, -.1, 2.0, FLOOR+.2, "cut", "Tray")
    cylinder(f"{name} pin lead-in", x, y, -.1, 3.6, .9, "cut", "Tray")
for i,(x,y) in enumerate([(-5.5,-2),(-5.5,67.5),(108.5,67.5),(96,-1)],1):
    cylinder(f"Foot recess {i}", x, y, -.1, 8, .9, "cut", "Tray")

rounded("Plate", *plate, TOP-PLATE, PLATE, R-WALL-gap, KNOB_R-WALL-gap)
for row in range(3):
    for col in range(4):
        x, y = 7.46+col*19.05, 50.92-row*19.05
        i = row*4+col+1
        box(f"MX opening {i}", x-7, y-7, TOP-PLATE-.1, 14, 14, PLATE+.2, "cut", "Plate")
        box(f"RGB aperture {i}", x-1.75, y+8.23, TOP-PLATE-.1, 3.5, 1.5, PLATE+.2, "cut", "Plate")
# Insert bosses: from the plate down to the PCB top (9.6), 3.2 mm hole for an M2x3 insert (OD 3.5-3.6),
# 1.4 mm of plate left above. The bottom pair is cut flat next to the bottom-row switch housings (y 5.82).
PCB_TOP, INSERT_HOLE, HOLE_TOP = 9.6, 3.2, 13.2
for i,(x,y) in enumerate(mounts,1):
    cylinder(f"Insert boss {i}", x, y, PCB_TOP+.05, 5.6, TOP-PLATE-PCB_TOP+.05, "join", "Plate")
    if y < 10:
        box(f"Boss flat {i}", x-3, 5.5, PCB_TOP, 6, 1, TOP-PLATE-PCB_TOP, "cut", "Plate")
    cylinder(f"Insert hole {i}", x, y, PCB_TOP, INSERT_HOLE, HOLE_TOP-PCB_TOP, "cut", "Plate")
gx, gy, gw, gh = glass
box("OLED glass aperture", gx-gw/2, gy-gh/2, TOP-PLATE-.1, gw, gh, PLATE+.2, "cut", "Plate")
box("Encoder clearance", knob[0]-6.15, knob[1]-6.15, TOP-PLATE-.1, 12.3, 12.3, PLATE+.2, "cut", "Plate")

step("appearance.assign", bodies=["Tray"], color="#202124")
step("appearance.assign", bodies=["Plate"], color="#2b2c30")

if __name__ == "__main__":
    Path("Enclosure.json").write_text(json.dumps(dict(commands=commands), indent=2))
