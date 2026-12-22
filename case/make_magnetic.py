"""Magnetic gasket case: one tall translucent ring between two steel plates, no screws.

Axial rod magnets in the ring's posts pull the base plate up and the top plate down. The top plate, with the switches and PCB
hanging from it, does not touch the ring: it sits on foam pads and can move 0.5 mm. Same PCB, same heights as the
screwed case. Writes Magnetic.json (parts and exports) and MagneticAssembled.json / MagneticExploded.json.
"""
import json, runpy
from pathlib import Path

m = runpy.run_path("make_enclosure.py")
commands = m["commands"]
step, box, cylinder, outline, cut, join, export, save, dxf = (m[k] for k in "step box cylinder outline cut join export save dxf".split())
(X0, Y0), (X1, Y1) = m["outer"]
TOP, PLATE, WALL, BASE = m["TOP"], 1.5, m["WALL"], 2.0
FIT = m["PLATE_IN"]-WALL          # gap round the top plate, so it can move without rubbing
ROD_D, ROD_H, BORE, ROOF = 3.0, 10.0, 3.3, .4
MAG_TOP = TOP-PLATE-.5            # 0.5 mm below the top plate; this is also the travel stop
FOAM, FOAM_GAP = 2.0, 1.5         # soft foam, squashed from 2 to 1.5 mm
FOAM_TOP = TOP-PLATE-FOAM_GAP
USB_X, USB_W = m["USB_X"], m["USB_W"]
USB_TOP = 10.2                     # taller than on the screwed case: the socket moves with the plate

# Posts stand between the edge LEDs. (side, position along that side)
magnets = [("F", 3.5), ("F", 36.8), ("F", 69), ("B", 5), ("B", 54.7), ("B", 105), ("L", 33.2), ("R", 13.5)]
pads = [("F", 20.2), ("F", 53.2), ("F", 94), ("B", 22.5), ("B", 38.5), ("B", 69), ("B", 94), ("L", 16.3), ("L", 56)]
pins = [(-6, 56), (94, -2.7)]   # 1.75 mm filament pins line the ring up with the base

def side_box(side, at, length, near, far):
    """x, y, dx, dy of a block of `length` centred at `at`, from `near` to `far` mm inside the outer face."""
    a = at-length/2
    return {"F": (a, Y0+near, length, far-near), "B": (a, Y1-far, length, far-near),
            "L": (X0+near, a, far-near, length), "R": (X1-far, a, far-near, length)}[side]

def block(name, side, at, length, near, far, z0, z1, operation="new", target=None):
    x, y, dx, dy = side_box(side, at, length, near, far)
    box(name, x, y, z0, dx, dy, z1-z0, operation, target)

# how far posts reach in from the outer face, and where the magnet starts (the back has the least room)
REACH = {"F": 6.4, "B": 4.4, "L": 6.4, "R": 8.0}
# Rear posts are shallower to clear the PCB. The blind bore opens at the base.
def post_reach(side, at):
    if side == "B":
        return 4.35 if at == 105 else 5.3  # OLED edge at 4.63 mm
    return REACH[side]

def rod_position(side, at):
    inset = post_reach(side, at) - 2.2 if side == "B" else 4.1
    return side_box(side, at, 0, inset, inset)[:2]

ROD_TOP = MAG_TOP - ROOF
assert ROD_TOP - ROD_H >= BASE + .19

def parts():
    outline("Ring", 0, BASE, TOP)
    step("solid.fillet", body="Ring", radius=.8, edges=[[40, Y0, TOP]])
    outline("Ring inside", WALL, BASE-1, TOP+1)
    cut("Ring", "Ring inside")
    for i, (side, at) in enumerate(magnets, 1):
        reach = post_reach(side, at)
        block(f"Magnet post {i}", side, at, 5.6, WALL-.1, reach, BASE, MAG_TOP, "join", "Ring")
        x, y = rod_position(side, at)
        cylinder(f"Rod bore {i}", x, y, BASE-.1, BORE, ROD_TOP-BASE+.1, "cut", "Ring")
    for i, (side, at) in enumerate(pads, 1):
        block(f"Foam post {i}", side, at, 5.4, WALL-.1, REACH[side], BASE, FOAM_TOP, "join", "Ring")
    box("Ring USB-C opening", USB_X-USB_W/2, Y1-WALL-.5, BASE-1, USB_W, WALL+1, USB_TOP-BASE+1, "cut", "Ring")
    box("Nail notch", X0+1.2, 41, FOAM_TOP, WALL, 11, TOP, "cut", "Ring")
    for i, (x, y) in enumerate(pins, 1):
        cylinder(f"Pin hole {i}", x, y, BASE-.1, 1.9, 4.1, "cut", "Ring")

    m["top_plate"]("Top plate")
    m["base_plate"]("Base plate")
    for i, (x, y) in enumerate(pins, 1):
        cylinder(f"Base pin hole {i}", x, y, -1, 2.0, BASE+2, "cut", "Base plate")
    for body, colour in (("Ring", "#e4eef4"), ("Top plate", "#2b2c30"), ("Base plate", "#aeb4bb")):
        step("appearance.assign", bodies=[body], color=colour)

if __name__ == "__main__":
    commands.clear()
    parts()
    step("solid.move", bodies=["Ring"], translate=[0,0,-BASE])
    export("Ring", "magnetic/Ring.3mf")
    step("solid.move", bodies=["Ring"], translate=[0,0,BASE])
    export("Base plate", "panels/Base-plate-magnetic.step")
    save("Magnetic")

    commands.clear()
    m["base_plate"]("Base plate")
    for i, (x, y) in enumerate(pins, 1):
        cylinder(f"Base pin hole {i}", x, y, -1, 2.0, BASE+2, "cut", "Base plate")
    dxf("panels/Base-plate-magnetic.dxf", True)
    save("MagneticBase")

    # Assembled and exploded: borrow keycaps, knob, OLED and PCB from the screwed case's assembly scripts.
    for name in ("Assembled", "Exploded"):
        commands.clear()
        parts()
        up, down = (57, -14) if name == "Exploded" else (0, 0)
        for i, (side, at) in enumerate(magnets, 1):
            x, y = rod_position(side, at)
            body = f"Magnet {i} rod"
            step("solid.cylinder", body_name=body, base=[x,y,4 if up else ROD_TOP-ROD_H],
                 diameter=ROD_D, height=ROD_H)
            step("appearance.assign", bodies=[body], color="#aab3c0")
        for i, (side, at) in enumerate(pads, 1):
            z = FOAM_TOP + (up and 33)
            block(f"Foam {i}", side, at, 5.2, WALL+FIT+.1, REACH[side]-.1, z, z+FOAM_GAP)
            step("appearance.assign", bodies=[f"Foam {i}"], color="#d0762c")
        if up:
            step("solid.move", bodies=["Top plate"], translate=[0, 0, up])
            step("solid.move", bodies=["Ring"], translate=[0, 0, 18])
            step("solid.move", bodies=["Base plate"], translate=[0, 0, down])
        shared = json.loads(Path(f"{name}.json").read_text())["commands"]
        start = next(i for i, c in enumerate(shared) if c["command"] == "file.insert_step")
        end = next(i for i, c in enumerate(shared) if c["command"] == "parts.fastener")
        commands += shared[start:end]
        feet = [c for c in shared if c["command"] == "solid.cylinder" and str(c["params"].get("body_name", "")).startswith("Rubber foot")]
        for c in feet:
            c["params"]["base"][2] -= .8     # no recesses here
            commands.append(c)
            step("appearance.assign", bodies=[c["params"]["body_name"]], color="#2a2a2a")
        if not up:
            step("inspect.interference", bodies=["Ring", "Top plate", "Base plate"], against="*")
        save("Magnetic"+name)
