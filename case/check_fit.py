"""Generate clearance test fixtures after make_assembly.py and make_magnetic.py."""
import json
from pathlib import Path

def read(name):
    return json.loads(Path(name + ".json").read_text())["commands"]

def cmd(op, **params):
    return dict(command=op, params=params)

def save(name, commands, bodies):
    commands = commands + [cmd("inspect.interference", bodies=bodies, against="*")]
    Path(name + ".json").write_text(json.dumps(dict(commands=commands), indent=2))

assembly = read("Assembled")
start = next(i for i,c in enumerate(assembly) if c["command"] == "file.insert_step")
stop = next(i for i,c in enumerate(assembly) if c["command"] == "parts.fastener")
for name,parts in [("Standard",["Body","Top"]),("Glow",["Base","Band","Top"]),
                   ("Panels",["Base plate","Base frame","Band","Top frame","Top plate"])]:
    case = read(name)
    case = case[:next((i for i,c in enumerate(case) if c["command"] == "file.export"),len(case))]
    case += assembly[start:stop if name=="Panels" else None]
    save("Check"+name,case,parts+["Left OLED spring","Right OLED spring","OLED module PCB","Volume knob"])

# Relative motion: lift the steel floor to simulate 0.5 mm gasket travel.
# No feet, alignment pins or magnets in this shell-to-electronics check.
mag = read("MagneticAssembled")
mag = mag[:next(i for i,c in enumerate(mag) if c["params"].get("body_name","").startswith("Magnet 1 "))]
mag += assembly[start:stop]
mag.append(cmd("solid.move",bodies=["Base plate","Ring"],translate=[0,0,.5]))
mag.append(cmd("solid.move",bodies=["Volume knob"],translate=[0,0,-.8]))
# Bounding volumes for a connector-less display and a single layer of wires.
# Actual module features must stay inside these limits. Split at the wire exit.
for name,corner,size in [("OLED rear allowance",[80.2,38,10.15],[18.6,24,1.35]),
                         ("Wire allowance",[81,26,10.1],[5,11.8,1.15])]:
    mag.append(cmd("solid.box",body_name=name,corner=corner,length=size[0],width=size[1],height=size[2]))
save("CheckTravel",mag,["Base plate","Ring","Volume knob","OLED rear allowance","Wire allowance"])

# Repeat the travel test with 0.2 mm less headroom and 0.1 mm taller
# wiring and rear electronics. Keep top surfaces against the display.
for item in mag:
    params = item["params"]
    if params.get("body_name") in ("OLED rear allowance","Wire allowance"):
        params["corner"][2] -= .3
        params["height"] += .3
save("CheckTolerance",mag,["OLED rear allowance","Wire allowance"])
