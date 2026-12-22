import json
from pathlib import Path

# Case coordinates: x = PCB x - 30, y = 97 - PCB y, z up from the underside of the base.
# Three printed parts stacked like a sandwich: black base, translucent band, black top. The edge LEDs sit on the
# underside of the PCB and shine into the band. Four M2x10 screws from underneath go through the base posts and
# the PCB into M2x3 heat-set inserts in bosses under the top, so the same screws clamp everything.
# The band is a plain ring: lips on the base and the top reach just inside it to line the parts up.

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

TOP = 14.6          # overall height
PLATE = 1.5         # MX plate thickness
FLOOR = 2.0
WALL = 2.5
BAND_LOW, BAND_HIGH = 4.5, 10.0     # translucent band; the LEDs are centred at z 7
LIP, LIP_GAP, LIP_HEIGHT = .8, .15, .8  # locating lips inside the band
outer = ((-10.5,-7.0), (114.0,72.6))
R, KNOB_R = 4.0, 17.0   # knob corner concentric-ish with the 24 mm knob at (92, 10)
knob = (92.0, 10.0)
glass = (92.0, 25.0+42.34/2, 27.52, 42.34)   # 1.54" SSD1309 glass 27.22 x 42.04 + 0.15 per side
mounts = [(2.5,64.5),(56,64),(3,3),(69.5,3)]

def outline(name, inset, z, top):
    """The case outline moved in by `inset`, from z to top."""
    (x, y), (right, back) = outer
    rounded(name, (x+inset, y+inset), (right-inset, back-inset), z, top-z, max(R-inset, .4), KNOB_R-inset)

def cut(target, tool):
    step("solid.combine", target=target, tools=[tool], operation="cut")

def join(target, tool):
    step("solid.combine", target=target, tools=[tool], operation="join")

INNER = WALL+LIP_GAP+LIP    # inside of the lips and of the walls that carry them

# USB-C on the back edge. The socket sits 4.4 mm inside the wall, so the opening takes the cable's plastic grip
# (12.35 x 6.5 at most by the USB-C spec), centred on the socket at z 4.45.
USB_X, USB_Z, USB_W, USB_H = 79.8, 4.45, 13.0, 7.2
back = outer[1][1]
# Pin holes under the RP2040-Zero BOOT/RESET buttons (module buttons face the floor, U1 at PCB (109.8,41.75)).
buttons = [("Button 1",(75.23,51.0)),("Button 2",(84.37,51.0))]
STEEL_CSK = 4.6         # ISO 10642 M2 heads are 3.7-4.1 across: they end up flush or just below
feet = [(-5.5,-2),(-5.5,67.5),(108.5,67.5),(96,-1)]

def base(name):
    outline(name, 0, 0, BAND_LOW)
    step("solid.chamfer", body=name, distance=1.2, edges=[[40,outer[0][1],0]])
    outline(f"{name} lip", WALL+LIP_GAP, FLOOR, BAND_LOW+LIP_HEIGHT)
    join(name, f"{name} lip")
    outline(f"{name} cavity", INNER, FLOOR, TOP)
    cut(name, f"{name} cavity")
    box(f"{name} USB-C opening", USB_X-USB_W/2, back-INNER-.5, USB_Z-USB_H/2, USB_W, INNER+1, USB_H, "cut", name)
    for i,(x,y) in enumerate(mounts,1):
        cylinder(f"{name} post {i}", x, y, FLOOR-.1, 5.6, 8-FLOOR+.1, "join", name)
        cylinder(f"{name} M2 clearance {i}", x, y, -.1, 2.4, 8.2, "cut", name)

base("Base")
for i,(x,y) in enumerate(mounts,1):
    cylinder(f"Screw head counterbore {i}", x, y, -.1, 4.4, 2.6, "cut", "Base")
for name,(x,y) in buttons:
    cylinder(f"{name} pin hole", x, y, -.1, 2.0, FLOOR+.2, "cut", "Base")
    cylinder(f"{name} pin lead-in", x, y, -.1, 3.6, .9, "cut", "Base")
for i,(x,y) in enumerate(feet,1):
    cylinder(f"Foot recess {i}", x, y, -.1, 8, .9, "cut", "Base")

outline("Band", 0, BAND_LOW, BAND_HIGH)
outline("Band inside", WALL, BAND_LOW-1, BAND_HIGH+1)
cut("Band", "Band inside")
box("USB-C notch", USB_X-USB_W/2, back-WALL-.5, BAND_LOW-1, USB_W, WALL+1, USB_Z+USB_H/2-BAND_LOW+1, "cut", "Band")

outline("Top", 0, BAND_HIGH, TOP)
step("solid.fillet", body="Top", radius=.8, edges=[[40,outer[0][1],TOP]])
outline("Top lip", WALL+LIP_GAP, BAND_HIGH-LIP_HEIGHT, TOP-PLATE)
join("Top", "Top lip")
outline("Top cavity", INNER, BAND_HIGH-LIP_HEIGHT-.1, TOP-PLATE)
cut("Top", "Top cavity")
for row in range(3):
    for col in range(4):
        x, y = 7.46+col*19.05, 50.92-row*19.05
        i = row*4+col+1
        box(f"MX opening {i}", x-7, y-7, TOP-PLATE-.1, 14, 14, PLATE+.2, "cut", "Top")
        box(f"RGB aperture {i}", x-1.75, y+8.23, TOP-PLATE-.1, 3.5, 1.5, PLATE+.2, "cut", "Top")
# Insert bosses: from the plate down to the PCB top (9.6), 3.2 mm hole for an M2x3 insert (OD 3.5-3.6),
# 1.4 mm of plate left above. The bottom pair is cut flat next to the bottom-row switch housings (y 5.82).
PCB_TOP, INSERT_HOLE, HOLE_TOP = 9.6, 3.2, 13.2
for i,(x,y) in enumerate(mounts,1):
    cylinder(f"Insert boss {i}", x, y, PCB_TOP+.05, 6, TOP-PLATE-PCB_TOP+.05, "join", "Top")
    if y < 10:
        box(f"Boss flat {i}", x-3.1, 5.35, PCB_TOP, 6.2, 1, TOP-PLATE-PCB_TOP, "cut", "Top")
    cylinder(f"Insert hole {i}", x, y, PCB_TOP, INSERT_HOLE, HOLE_TOP-PCB_TOP, "cut", "Top")
gx, gy, gw, gh = glass
box("OLED glass aperture", gx-gw/2, gy-gh/2, TOP-PLATE-.1, gw, gh, PLATE+.2, "cut", "Top")
box("Encoder clearance", knob[0]-6.15, knob[1]-6.15, TOP-PLATE-.1, 12.3, 12.3, PLATE+.2, "cut", "Top")

# Room for the OLED module (37.5 x 43) where it comes close to the right wall.
box("OLED module pocket", 110, gy-22, BAND_HIGH-LIP_HEIGHT-.1, 1.1, 44.5, TOP-PLATE-BAND_HIGH+LIP_HEIGHT+.1, "cut", "Top")

for body, colour, opacity in (("Base","#202124",1), ("Band","#dff3ff",.55), ("Top","#2b2c30",1)):
    step("appearance.assign", bodies=[body], color=colour, opacity=opacity)

def save(name):
    Path(f"{name}.json").write_text(json.dumps(dict(commands=commands), indent=2))

def export(body, file):
    step("file.export", path=str((Path("../production")/file).resolve()), bodies=[body])

if __name__ == "__main__":
    save("Enclosure")
    # Prints.json: the same parts turned the way they print (top face down) and written to production/*.3mf.
    step("solid.move", bodies=["Band"], translate=[0,0,-BAND_LOW])
    step("solid.move", bodies=["Top"], axis=[1,0,0], angle=180, origin=[0,(outer[0][1]+outer[1][1])/2,TOP/2])
    for body in ("Base", "Band", "Top"):
        export(body, f"{body}.3mf")
    save("Prints")

    # SteelBase.json: optional heavy base. A 2 mm laser-cut steel plate takes the place of the printed floor, and a
    # printed frame carries the wall, lip and posts. Everything above z 2 is the same. Screws are countersunk M2x12
    # here, flush with the underside. No threads in the steel: they stay in the brass inserts.
    commands.clear()
    outline("Steel plate", 0, 0, FLOOR)
    box("Steel USB-C notch", USB_X-USB_W/2, back-INNER, -1, USB_W, INNER+1, FLOOR+2, "cut", "Steel plate")
    for i,(x,y) in enumerate(mounts,1):
        cylinder(f"Steel screw hole {i}", x, y, -1, 2.4, FLOOR+2, "cut", "Steel plate")
    for name,(x,y) in buttons:
        cylinder(f"Steel {name} hole", x, y, -1, 2.5, FLOOR+2, "cut", "Steel plate")
    step("appearance.assign", bodies=["Steel plate"], color="#aeb4bb")
    # The DXF is the plain cut profile seen from underneath, so it is written before the countersinks go in.
    step("file.export_view_dxf", path=str(Path("../production/option-steel-base/Steel-plate.dxf").resolve()),
         camera=dict(target=[0,0,0], yaw=0, pitch=-1.5707963, distance=300, fov=0), curves="arcs", zero="origin")
    for i,(x,y) in enumerate(mounts,1):
        step("solid.cone", name=f"Steel countersink {i}", base=[x,y,0], diameter=STEEL_CSK, top_diameter=2.4,
             height=(STEEL_CSK-2.4)/2, operation="cut", targets=["Steel plate"])     # 90 degrees, underside
    export("Steel plate", "option-steel-base/Steel-plate.step")
    base("Base frame")
    for i,(x,y) in enumerate(mounts,1):       # tie each post to the nearest wall, below the edge lights
        low, high = (y, back-1) if y > 30 else (outer[0][1]+1, y)
        box(f"Post arm {i}", x-2.8, low, FLOOR, 5.6, high-low, BAND_LOW-FLOOR, "join", "Base frame")
        cylinder(f"Arm clearance {i}", x, y, -.1, 2.4, 8.2, "cut", "Base frame")
    box("Floor cut", -20, -20, -1, 150, 110, FLOOR+1, "cut", "Base frame")
    step("appearance.assign", bodies=["Base frame"], color="#202124")
    export("Base frame", "option-steel-base/Base-frame.3mf")
    save("SteelBase")
