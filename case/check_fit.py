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
    save("Check"+name,case,parts+add_strips(case)+["Left OLED spring","Right OLED spring","Upper right OLED spring","OLED module PCB","Volume knob"])
