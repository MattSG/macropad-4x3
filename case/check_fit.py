"""Generate clearance test fixtures after make_enclosure.py and make_assembly.py."""
import json
from pathlib import Path

def read(name):
    return json.loads(Path(name + ".json").read_text())["commands"]

def cmd(op, **params):
    return dict(command=op, params=params)

def save(name, commands, bodies):
    commands = commands + [cmd("inspect.interference", bodies=bodies, against="*")]
    Path(name + ".json").write_text(json.dumps(dict(commands=commands), indent=2))

# Optional strips occupy only the three uninterrupted webs between MX columns.
def add_strips(scene):
    names = []
    for i in range(3):
        names.append(f"Plate foam {i+1}")
        scene.append(cmd("solid.box",body_name=names[-1],corner=[16.985+19.05*i-1.25,-2.525,9.6],
                         length=2.5,width=69.05,height=3.5))
    return names

assembly = read("Assembled")
start = next(i for i,c in enumerate(assembly) if c["command"] == "file.insert_step")
stop = next(i for i,c in enumerate(assembly) if c["command"] == "parts.fastener")
for name,parts in [("Opaque",["Base","Top"]),("Glow",["Base","Band","Top"])]:
    case = read(name)
    case = case[:next((i for i,c in enumerate(case) if c["command"] == "file.export"),len(case))]
    case += assembly[start:]
    # SolidCraft names the six generated fastener solids Body1 through Body6.
    parts += [f"Body{i}" for i in range(1,7)]
    save("Check"+name,case,parts+add_strips(case)+["Left OLED spring","Right OLED spring","OLED module PCB","Volume knob"])

# Relative motion: lift the steel floor to simulate 0.5 mm gasket travel.
# No feet, alignment pins or magnets in this shell-to-electronics check.
mag = read("MagneticAssembled")
mag = mag[:next(i for i,c in enumerate(mag) if c["params"].get("body_name","").startswith("Magnet 1 "))]
mag += assembly[start:stop]
mag.append(cmd("solid.move",bodies=["Base plate","Ring"],translate=[0,0,.5]))
mag.append(cmd("solid.move",bodies=["Volume knob"],translate=[0,0,-.8]))
# Bounding volumes for a connector-less display and a single layer of wires.
# Actual module features must stay inside these limits. Split at the wire exit.
for name,corner,size in [("OLED rear allowance",[80.2,47,10.15],[18.6,18,1.35]),
                         ("OLED rear left",[80.2,41,10.15],[1.8,6,1.35]),
                         ("OLED rear right",[86.5,41,10.15],[12.3,6,1.35]),
                         ("Wire allowance",[82,34,10.1],[4.5,12.9,1.15])]:
    mag.append(cmd("solid.box",body_name=name,corner=corner,length=size[0],width=size[1],height=size[2]))
save("CheckTravel",mag,add_strips(mag)+["Base plate","Ring","Volume knob","OLED rear allowance","OLED rear left","OLED rear right","Wire allowance"])

# Repeat the travel test with 0.2 mm less headroom and 0.1 mm taller
# wiring and rear electronics. Keep top surfaces against the display.
for item in mag:
    params = item["params"]
    if params.get("body_name") in ("OLED rear allowance","OLED rear left","OLED rear right","Wire allowance"):
        params["corner"][2] -= .3
        params["height"] += .3
save("CheckTolerance",mag,["OLED rear allowance","OLED rear left","OLED rear right","Wire allowance"])

# Check the wrap on both faces with the caps and encoder fully pressed.
# The rigid rest envelope is inappropriate for the compressed bearing face.
loaded = read("MagneticAssembled")[:-1]
loaded.append(cmd("solid.move", bodies=[f"Keycap {i}" for i in range(1,17)], translate=[0,0,-4]))
loaded.append(cmd("solid.move", bodies=["Volume knob"], translate=[0,0,-.8]))
save("CheckRings",loaded,[f"O-ring {i}" for i in range(1,7)] + add_strips(loaded))
