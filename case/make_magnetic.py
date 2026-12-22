"""Magnetic gasket case: one tall translucent ring between two steel plates, no screws.

Axial rod magnets in the ring's posts pull the base plate up and the top plate down. The top plate, with the switches and PCB
hanging from it, does not touch the ring: it sits on silicone O-rings and can move 0.5 mm. Same PCB, same heights as the
screwed case. Writes Magnetic.json (parts and exports) and MagneticAssembled.json / MagneticExploded.json.
"""
import json, runpy
from pathlib import Path

m = runpy.run_path("make_enclosure.py")
commands = m["commands"]
step, box, cylinder, outline, cut, join, export, save, dxf = (m[k] for k in "step box cylinder outline cut join export save dxf".split())
(X0, Y0), (X1, Y1) = m["outer"]
Y1 += m["MAG_EXTRA"]
TOP, PLATE, WALL, BASE = m["TOP"], 1.5, m["WALL"], 2.0
FIT = m["PLATE_IN"]-WALL          # gap round the top plate, so it can move without rubbing
ROD_D, ROD_H, BORE, ROOF = 4.0, 10.0, 4.3, .2
MAG_TOP = TOP-PLATE-.5            # 0.5 mm below the top plate; this is also the travel stop
SEAT = TOP-PLATE-1.7
TABS, TAB = m["TABS"], m["TAB"]
USB_X, USB_W = m["USB_X"], m["USB_W"]
USB_TOP = 10.2                     # taller than on the screwed case: the socket moves with the plate

# Posts stand between the edge LEDs. (side, position along that side)
magnets = [("F", 3.5), ("F", 36.8), ("F", 69), ("B", 5), ("B", 54.7), ("B", 105), ("L", 33.2), ("R", 13.5)]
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
REACH = {"F": 6.4, "B": 6.4, "L": 6.4, "R": 8.0}
# Similar face overlap on every side, with at least 0.55 mm of inner wall.
def rod_position(side, at):
    inset = 4.2 if side == "R" else 3.7
    return side_box(side, at, 0, inset, inset)[:2]

ROD_TOP = MAG_TOP - ROOF
assert ROD_TOP - ROD_H >= BASE + .39

def parts():
    outline("Ring", 0, BASE, TOP, m["MAG_EXTRA"])
    step("solid.fillet", body="Ring", radius=.8, edges=[[40, Y0, TOP]])
    outline("Ring inside", WALL, BASE-1, TOP+1, m["MAG_EXTRA"])
    cut("Ring", "Ring inside")
    for i, (side, at) in enumerate(magnets, 1):
        reach = REACH[side]
        block(f"Magnet post {i}", side, at, 5.6, WALL-.1, reach, BASE, MAG_TOP, "join", "Ring")
        x, y = rod_position(side, at)
        cylinder(f"Pole opening {i}", x, y, BASE-.1, 3.4, MAG_TOP-BASE+.2, "cut", "Ring")
        cylinder(f"Rod bore {i}", x, y, BASE-.1, BORE, ROD_TOP-BASE+.1, "cut", "Ring")
    for i,(side,at) in enumerate(TABS,1):
        block(f"Seat {i}",side,at,5.4,WALL-.1,6.4,BASE,SEAT-.6,"join","Ring")
        block(f"Bearing {i}",side,at,1.8,WALL-.1,6.4,SEAT-.65,SEAT,"join","Ring")
        for near,far in ((WALL-.1,3.25),(5.95,6.4)):
            block(f"Guide {i} {near}",side,at,5.4,near,far,SEAT-.65,SEAT+.6,"join","Ring")
    for side,at in [("F",94),("L",56)]:
        block(f"Locator {side}",side,at,5.4,WALL-.1,6.4,BASE,6.9,"join","Ring")
    box("Ring USB-C opening", USB_X-USB_W/2, Y1-WALL-.5, BASE-1, USB_W, WALL+1, USB_TOP-BASE+1, "cut", "Ring")
    box("Nail notch", X0+1.2, 41, SEAT, WALL, 11, TOP, "cut", "Ring")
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
        for i,(side,at) in enumerate(TABS,1):
            # Rounded band around the tab. Resting envelope, not an elastomer simulation.
            body = f"O-ring {i}"
            y = Y0+4.6 if side=="F" else Y1-4.6
            z = TOP-PLATE+up
            x = at-TAB/2
            box(body,x-1.7,y-.89,z-1.7,TAB+3.4,1.78,PLATE+3.4)
            step("solid.fillet",body=body,radius=1.69,
                 edges=[[xx,y,zz] for xx in (x-1.7,x+TAB+1.7) for zz in (z-1.7,z+PLATE+1.7)])
            box(body+" inside",x,y-1,z,TAB,2,PLATE,"cut",body)
            step("solid.fillet",body=body,radius=.81,
                 edges=[[at,yy,zz] for yy in (y-.89,y+.89) for zz in (z-1.7,z,z+PLATE,z+PLATE+1.7)])
            step("appearance.assign",bodies=[body],color="#43484c")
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
