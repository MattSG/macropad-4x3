import json
from pathlib import Path

# One printed case, with a separate diffuser or a continuous opaque wall.
# Case coordinates: x = PCB x - 30, y = 97 - PCB y, z up from the underside of the base.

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
R = 4.0
knob = (92.0, 10.0)
glass = (92.0, 28.0+42.34/2, 27.52, 42.34)   # 1.54" SSD1309 glass 27.22 x 42.04 + 0.15 per side
# The right pair bypasses the PCB and bears directly on the insert bosses.
# The rear edge clears the 6 mm boss behind the OLED. Mirror it about
# the key field and centre the corner arc on the encoder shaft.
KEY_X, KEY_Y, PITCH = 7.46, 60.445, 19.05
rear = 81.6
front = round(2*(KEY_Y-1.5*PITCH)-rear, 2)
KNOB_R = round(knob[1]-front, 2)
right = knob[0]+KNOB_R
side_gap = right-(glass[0]+glass[2]/2)
outer = ((round(KEY_X-9-side_gap,2),front),(right,rear))
assert glass[0] == knob[0]
PINS = [(-7.36,56),(94,front+4.3)]
OUTBOARD = [(108.5,19.8),(109,75)]
mounts = [(2.5,74.025),(56,73.525),(3,-6.525),(69.5,-6.525)] + OUTBOARD

def outline(name, inset, z, top):
    """The case outline moved in by `inset`, from z to top."""
    (x, y), (right, back) = outer
    rounded(name, (x+inset, y+inset), (right-inset, back+(2 if name in ("Ring","Ring inside","Base plate","Top plate") else 0)-inset), z, top-z, max(R-inset, .4), KNOB_R-inset)

def cut(target, tool):
    step("solid.combine", target=target, tools=[tool], operation="cut")

def join(target, tool):
    step("solid.combine", target=target, tools=[tool], operation="join")

# USB-C on the back edge. The socket sits roughly 2 mm inside the wall, so the opening takes the cable's plastic grip
# (12.35 x 6.5 at most by the USB-C spec), centred on the socket at z 6.35.
USB_X, USB_Z, USB_W, USB_H = 82.4, 6.35, 13.0, 7.2
back = outer[1][1]
# Pin holes under the S1 BOOT and S2 RESET buttons on B.Cu.
buttons = [("Button 1",(74.0,73.525)),("Button 2",(74.3,58.975))]
STEEL_KEY = 14.1        # switch openings in the steel top plate: powder coat takes them back to about 14.0
feet = [(-6,-8),(-6,72),(99,74),(96,-7)]

def base(name):
    outline(name, 0, 0, FLOOR)
    step("solid.chamfer", body=name, distance=1.2, edges=[[40,outer[0][1],0]])
    for i,(x,y) in enumerate(mounts,1):
        height = PCB_TOP+.05 if (x,y) in OUTBOARD else 8
        cylinder(f"{name} post {i}", x, y, FLOOR-.1, 5.6, height-FLOOR+.1, "join", name)
        cylinder(f"{name} M2 clearance {i}", x, y, -.1, 2.4, height+.2, "cut", name)
    for i,(x,y) in enumerate(mounts,1):
        cylinder(f"{name} screw head counterbore {i}", x, y, -.1, 4.4, 2.6, "cut", name)
    for label,(x,y) in buttons:
        cylinder(f"{name} {label} pin hole", x, y, -.1, 2.0, FLOOR+.2, "cut", name)
        cylinder(f"{name} {label} pin lead-in", x, y, -.1, 3.6, .9, "cut", name)
    for i,(x,y) in enumerate(feet,1):
        cylinder(f"{name} foot recess {i}", x, y, -.1, 8, .9, "cut", name)

def band(split=True):
    # Rigid perimeter seats between edge LEDs.
    outline("Band", 0, FLOOR, TOP)
    step("solid.fillet", body="Band", radius=.8, edges=[[40,outer[0][1],TOP]])
    outline("Band inside", WALL, FLOOR-1, TOP+1)
    cut("Band", "Band inside")
    x0,y0 = outer[0]
    x1,y1 = outer[1]
    seats = [(x-2.7,y0+WALL-.1,5.4,4) for x in (20.2,53.2,94)]
    seats += [(x-2.7,y1-4.4,5.4,2) for x in (22.5,38.5,69,94)]
    seats += [(x0+WALL-.1,y-2.7,4,5.4) for y in (16.3,56)]
    seats.append((x1-8,10.8,5.6,5.4))
    for i,(x,y,w,d) in enumerate(seats,1):
        box(f"Plate seat {i}",x,y,FLOOR,w,d,TOP-PLATE-FLOOR,"join","Band")
    for i,(x,y) in enumerate(PINS if split else [],1):
        cylinder(f"Locator {i}",x,y,FLOOR-.1,2,1.8,"join","Base")
        cylinder(f"Locator socket {i}",x,y,FLOOR-.1,2.5,2.2,"cut","Band")
    box("USB-C opening", USB_X-USB_W/2, back-WALL-.5, FLOOR-1, USB_W, WALL+1, USB_Z+USB_H/2-FLOOR+1, "cut", "Band")

gx, gy, gw, gh = glass
PLATE_IN = WALL+.3          # the steel top plate is this far inside the outer face, all round

def plate_openings(target, key=14.0):
    """Switches, RGB windows, OLED glass and encoder, through the top 1.5 mm."""
    z, h = TOP-PLATE-.1, PLATE+.2
    for row in range(4):
        for col in range(4):
            x, y = KEY_X+col*PITCH, KEY_Y-row*PITCH
            i = row*4+col+1
            box(f"{target} MX opening {i}", x-key/2, y-key/2, z, key, key, h, "cut", target)
            box(f"{target} RGB aperture {i}", x-1.75, y+8.23, z, 3.5, 1.5, h, "cut", target)
    box(f"{target} OLED glass aperture", gx-gw/2, gy-gh/2, z, gw, gh, h, "cut", target)
    box(f"{target} encoder clearance", knob[0]-6.15, knob[1]-6.15, z, 12.3, 12.3, h, "cut", target)

# Insert bosses: from the plate down to the PCB top (9.6), 3.2 mm hole for an M2x3 insert (OD 3.5-3.6),
# 1.4 mm of plate left above. The bottom pair is cut flat next to the bottom-row switch housings (bottom row).
PCB_TOP, INSERT_HOLE, HOLE_TOP = 9.6, 3.2, 13.2

def bosses(name):
    for i,(x,y) in enumerate(mounts,1):
        cylinder(f"{name} insert boss {i}", x, y, PCB_TOP+.05, 6, TOP-PLATE-PCB_TOP-.05+.1, "join", name)
        if y < 0:
            box(f"{name} boss flat {i}", x-3.1, y+2.35, PCB_TOP, 6.2, 1, TOP-PLATE-PCB_TOP, "cut", name)
        cylinder(f"{name} insert hole {i}", x, y, PCB_TOP, INSERT_HOLE, HOLE_TOP-PCB_TOP, "cut", name)
    plate_openings(name)

def base_plate(name):
    outline(name, 0, 0, FLOOR)
    # The USB shell can descend below the top of the steel at full gasket travel.
    depth = back + 2 - 69.125
    box(f"{name} USB-C notch", USB_X-USB_W/2, back+2-depth, -1, USB_W, depth+1, FLOOR+2, "cut", name)
    for label,(x,y) in buttons:
        cylinder(f"{name} {label} hole", x, y, -1, 2.5, FLOOR+2, "cut", name)

# Paired slots form edge tabs for AS568-010 rings on the steel plate only.
TABS = [("F",20.2),("F",53.2),("F",85),("B",22.5),("B",69),("B",94)]
TAB, SLOT, DEPTH, ROOT_R = 8.4, 2.6, 3.6, .5

def top_plate(name):
    outline(name, PLATE_IN, TOP-PLATE, TOP)
    plate_openings(name, STEEL_KEY)
    for i,(side,at) in enumerate(TABS,1):
        edge = outer[0][1]+PLATE_IN if side=="F" else back+2-PLATE_IN
        root = edge + (DEPTH if side=="F" else -DEPTH)
        for sign in (-1,1):
            x = at + sign*(TAB+SLOT)/2
            y = edge-1 if side=="F" else root
            box(f"Tab {i} slot {sign}",x-SLOT/2,y,TOP-PLATE-.1,SLOT,DEPTH+1,PLATE+.2,"cut",name)
            step("solid.fillet",body=name,radius=ROOT_R,
                 edges=[[x+d*SLOT/2,root,TOP-PLATE/2] for d in (-1,1)])

BLACK, FACE, MILKY, STEEL = "#202124", "#2b2c30", "#dff3ff", "#aeb4bb"
def colour(body, value, opacity=1):
    step("appearance.assign", bodies=[body], color=value, opacity=opacity)

def save(name):
    Path(f"{name}.json").write_text(json.dumps(dict(commands=commands), indent=2))

def export(body, file):
    path = (Path("../production")/file).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    step("file.export", path=str(path), bodies=[body])

def dxf(file, below):
    """Cut profile of the only body in the design, seen from below or above."""
    step("file.export_view_dxf", path=str((Path("../production")/file).resolve()), curves="arcs", zero="origin",
         camera=dict(target=[0,0,0], yaw=0 if below else -1.5707963, pitch=-1.5707963 if below else 1.5707963, distance=300, fov=0))

def flip(body):
    """Top parts print face down."""
    step("solid.move", bodies=[body], axis=[1,0,0], angle=180, origin=[0,(outer[0][1]+outer[1][1])/2,TOP/2])

def printed(split):
    base("Base")
    band(split)
    if not split:
        join("Base", "Band")
    outline("Top", PLATE_IN, TOP-PLATE, TOP)
    bosses("Top")
    colour("Base", BLACK)
    if split:
        colour("Band", MILKY, .55)
    colour("Top", FACE)

printed(True)

if __name__ == "__main__":
    save("Glow")
    step("solid.move", bodies=["Band"], translate=[0,0,-FLOOR])
    flip("Top")
    for part in ("Top", "Base", "Band"):
        export(part, f"printed/{part}.3mf")
    save("GlowPrints")

    commands.clear()
    printed(False)
    export("Base", "printed/Body.3mf")
    save("Opaque")

    commands.clear()
    top_plate("Top plate"); colour("Top plate", FACE)
    dxf("panels/Top-plate.dxf", False)
    export("Top plate", "panels/Top-plate.step")
    save("TopPlate")
