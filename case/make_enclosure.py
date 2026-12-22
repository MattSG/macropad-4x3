import json
from pathlib import Path

# Editions 1 (standard) and 2 (glow): printed case held by four M2x10 screws from underneath, which go through the
# base posts and the PCB into M2x3 heat-set inserts in bosses under the top. Edition 3 is in make_magnetic.py.
#   Glow:     black base, translucent band, black top. The edge LEDs under the PCB shine into the band.
#   Standard: floor and wall are one black part, "Body", and the edge LEDs are left off the board.
# Standard can swap the printed floor or face for a sheet metal panel.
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
ARM_TOP, BAND_HIGH = 4.5, 10.0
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
# (12.35 x 6.5 at most by the USB-C spec), centred on the socket at z 6.35.
USB_X, USB_Z, USB_W, USB_H = 82.4, 6.35, 13.0, 7.2
back = outer[1][1]
# Pin holes under the S1 BOOT and S2 RESET buttons on B.Cu.
buttons = [("Button 1",(74.0,64.0)),("Button 2",(74.3,49.45))]
STEEL_CSK = 4.6         # ISO 10642 M2 heads are 3.7-4.1 across: they end up flush or just below
STEEL_KEY = 14.1        # switch openings in the steel top plate: powder coat takes them back to about 14.0
feet = [(-5.5,-2),(-5.5,67.5),(108.5,67.5),(96,-1)]

def base(name, high=FLOOR, framed=False):
    """Floor, wall and posts. high=BAND_HIGH takes the band in as well; framed leaves out the floor for a steel panel."""
    outline(name, 0, 0, high)
    step("solid.chamfer", body=name, distance=1.2, edges=[[40,outer[0][1],0]])
    if high == BAND_HIGH:                               # room for the lip on the top
        outline(f"{name} cavity", INNER, FLOOR, TOP)
        cut(name, f"{name} cavity")
        outline(f"{name} rebate", WALL, BAND_HIGH-LIP_HEIGHT-.1, TOP)
        cut(name, f"{name} rebate")
        box(f"{name} USB-C opening", USB_X-USB_W/2, back-INNER-.5, USB_Z-USB_H/2, USB_W, INNER+1, USB_H, "cut", name)
    for i,(x,y) in enumerate(mounts,1):
        cylinder(f"{name} post {i}", x, y, FLOOR-.1, 5.6, 8-FLOOR+.1, "join", name)
        if framed:                                      # tie each post to the nearest wall, below the edge lights
            wall, far = (y, back-1) if y > 30 else (outer[0][1]+1, y)
            box(f"{name} post arm {i}", x-2.8, wall, FLOOR, 5.6, far-wall, ARM_TOP-FLOOR, "join", name)
        cylinder(f"{name} M2 clearance {i}", x, y, -.1, 2.4, 8.2, "cut", name)
    if framed:
        box(f"{name} floor cut", -20, -20, -1, 150, 110, FLOOR+1, "cut", name)
        return
    for i,(x,y) in enumerate(mounts,1):
        cylinder(f"{name} screw head counterbore {i}", x, y, -.1, 4.4, 2.6, "cut", name)
    for label,(x,y) in buttons:
        cylinder(f"{name} {label} pin hole", x, y, -.1, 2.0, FLOOR+.2, "cut", name)
        cylinder(f"{name} {label} pin lead-in", x, y, -.1, 3.6, .9, "cut", name)
    for i,(x,y) in enumerate(feet,1):
        cylinder(f"{name} foot recess {i}", x, y, -.1, 8, .9, "cut", name)

def band():
    # Rigid seats between edge LEDs, at the magnetic case's gasket locations.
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
    for i,(x,y) in enumerate([(-6,56),(94,-2.7)],1):
        cylinder(f"Locator {i}",x,y,FLOOR-.1,2,1.8,"join","Base")
        cylinder(f"Locator socket {i}",x,y,FLOOR-.1,2.5,2.2,"cut","Band")
    box("USB-C opening", USB_X-USB_W/2, back-WALL-.5, FLOOR-1, USB_W, WALL+1, USB_Z+USB_H/2-FLOOR+1, "cut", "Band")

gx, gy, gw, gh = glass
PLATE_IN = WALL+.3          # the steel top plate is this far inside the outer face, all round
LEDGE = 1.5                 # thickness of the ledge that carries it

def plate_openings(target, key=14.0):
    """Switches, RGB windows, OLED glass and encoder, through the top 1.5 mm."""
    z, h = TOP-PLATE-.1, PLATE+.2
    for row in range(3):
        for col in range(4):
            x, y = 7.46+col*19.05, 50.92-row*19.05
            i = row*4+col+1
            box(f"{target} MX opening {i}", x-key/2, y-key/2, z, key, key, h, "cut", target)
            box(f"{target} RGB aperture {i}", x-1.75, y+8.23, z, 3.5, 1.5, h, "cut", target)
    box(f"{target} OLED glass aperture", gx-gw/2, gy-gh/2, z, gw, gh, h, "cut", target)
    box(f"{target} encoder clearance", knob[0]-6.15, knob[1]-6.15, z, 12.3, 12.3, h, "cut", target)

# Insert bosses: from the plate down to the PCB top (9.6), 3.2 mm hole for an M2x3 insert (OD 3.5-3.6),
# 1.4 mm of plate left above. The bottom pair is cut flat next to the bottom-row switch housings (y 5.82).
PCB_TOP, INSERT_HOLE, HOLE_TOP = 9.6, 3.2, 13.2

def top(name, framed=False):
    """The top part. framed leaves out the 1.5 mm face: a steel plate is bonded onto a ledge and the bosses instead."""
    outline(name, 0, BAND_HIGH, TOP)
    step("solid.fillet", body=name, radius=.8, edges=[[40,outer[0][1],TOP]])
    outline(f"{name} lip", WALL+LIP_GAP, BAND_HIGH-LIP_HEIGHT, TOP-PLATE)
    join(name, f"{name} lip")
    under = TOP-PLATE-(LEDGE if framed else 0)
    outline(f"{name} cavity", INNER, BAND_HIGH-LIP_HEIGHT-.1, under)
    cut(name, f"{name} cavity")
    box(f"{name} USB lip relief", USB_X-USB_W/2, back-INNER-.5, 9, USB_W, INNER+1, 1.1, "cut", name)
    if framed:
        outline(f"{name} ledge opening", PLATE_IN+2.5, under-.1, TOP+1)
        cut(name, f"{name} ledge opening")
        outline(f"{name} plate recess", PLATE_IN-.15, TOP-PLATE, TOP+1)
        cut(name, f"{name} plate recess")
        box(f"{name} OLED module clearance", 73, gy-22.2, BAND_HIGH-LIP_HEIGHT-.1, 37.4, 44.5, TOP-PLATE-BAND_HIGH+LIP_HEIGHT+.1, "cut", name)
    # Room for the OLED module (37.5 x 43) where it comes close to the right wall.
    box(f"{name} OLED module pocket", 110, gy-22, BAND_HIGH-LIP_HEIGHT-.1, 1.1, 44.5, TOP-PLATE-BAND_HIGH+LIP_HEIGHT+.1, "cut", name)
    bosses(name, framed)

def bosses(name, framed=False):
    for i,(x,y) in enumerate(mounts,1):
        cylinder(f"{name} insert boss {i}", x, y, PCB_TOP+.05, 6, TOP-PLATE-PCB_TOP-.05+(0 if framed else .1), "join", name)
        if framed:
            wall, far = (y, back-WALL) if y > 30 else (outer[0][1]+WALL, y)
            box(f"{name} boss arm {i}", x-3, wall, BAND_HIGH, 6, far-wall, TOP-PLATE-BAND_HIGH, "join", name)
        if y < 10:
            box(f"{name} boss flat {i}", x-3.1, 5.35, PCB_TOP, 6.2, 1, TOP-PLATE-PCB_TOP, "cut", name)
        cylinder(f"{name} insert hole {i}", x, y, PCB_TOP, INSERT_HOLE, HOLE_TOP-PCB_TOP, "cut", name)
    if not framed:
        plate_openings(name)

def base_plate(name, countersunk):
    """2 mm sheet metal base. countersunk: for the screwed editions. Without: held by magnets."""
    outline(name, 0, 0, FLOOR)
    # The USB shell can descend below the top of the steel at full gasket travel.
    depth = INNER if countersunk else 13.0
    box(f"{name} USB-C notch", USB_X-USB_W/2, back-depth, -1, USB_W, depth+1, FLOOR+2, "cut", name)
    for label,(x,y) in buttons:
        cylinder(f"{name} {label} hole", x, y, -1, 2.5, FLOOR+2, "cut", name)
    if countersunk:
        for i,(x,y) in enumerate(mounts,1):
            cylinder(f"{name} screw hole {i}", x, y, -1, 2.4, FLOOR+2, "cut", name)

def countersinks(name):
    for i,(x,y) in enumerate(mounts,1):
        step("solid.cone", name=f"{name} countersink {i}", base=[x,y,0], diameter=STEEL_CSK, top_diameter=2.4,
             height=(STEEL_CSK-2.4)/2, operation="cut", targets=[name])     # 90 degrees, underside

def top_plate(name):
    outline(name, PLATE_IN, TOP-PLATE, TOP)
    plate_openings(name, STEEL_KEY)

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

# The glow edition is what other scripts get when they run this one.
base("Base"); band()
outline("Top", PLATE_IN, TOP-PLATE, TOP)
bosses("Top")
colour("Base", BLACK); colour("Band", MILKY, .55); colour("Top", FACE)

if __name__ == "__main__":
    save("Glow")
    step("solid.move", bodies=["Band"], translate=[0,0,-FLOOR])
    flip("Top")
    export("Top", "edition-2-glow/Top.3mf")
    export("Base", "edition-2-glow/Base.3mf")
    export("Band", "edition-2-glow/Band.3mf")
    save("GlowPrints")

    commands.clear()
    base("Body", BAND_HIGH); top("Top")
    colour("Body", BLACK); colour("Top", FACE)
    export("Body", "edition-1-standard/Body.3mf")
    save("Standard")
    flip("Top")
    export("Top", "edition-1-standard/Top.3mf")
    save("StandardPrints")

    commands.clear()
    base_plate("Base plate", True)
    dxf("panels/Base-plate.dxf", True)      # before the countersinks, so it is only the cut line
    countersinks("Base plate"); colour("Base plate", STEEL)
    export("Base plate", "panels/Base-plate.step")
    save("BasePlate")

    commands.clear()
    top_plate("Top plate"); colour("Top plate", FACE)
    dxf("panels/Top-plate.dxf", False)
    export("Top plate", "panels/Top-plate.step")
    save("TopPlate")

    # Both panels fitted to the standard edition, and the printed frames that carry them.
    commands.clear()
    base_plate("Base plate", True); countersinks("Base plate"); base("Base frame", BAND_HIGH, framed=True)
    top("Top frame", framed=True); top_plate("Top plate")
    for body, value, opacity in (("Base plate",STEEL,1), ("Base frame",BLACK,1), ("Top frame",BLACK,1), ("Top plate",FACE,1)):
        colour(body, value, opacity)
    save("Panels")
    export("Base frame", "edition-1-standard/Body-for-metal-plate.3mf")
    flip("Top frame")
    export("Top frame", "edition-1-standard/Top-for-metal-plate.3mf")
    save("PanelPrints")
