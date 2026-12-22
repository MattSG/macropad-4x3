from make_enclosure import commands, box, step, save, colour
from pathlib import Path

# HRO TYPE-C-31-M-12 nominal mating envelope. No contacts or mounting stakes.
commands.clear()
box("Shell", -4.47, -3.675, 0, 8.94, 7.35, 3.16)
step("solid.fillet", body="Shell", radius=1.48, edges=[[x,0,z] for x in (-4.47,4.47) for z in (0,3.16)])
box("Mouth", -4.18, -3.8, .25, 8.36, 6.5, 2.66, "cut", "Shell")
box("Tongue", -3.2, -2.6, 1.24, 6.4, 5.5, .68, "join", "Shell")
colour("Shell", "#a8a8a8")
step("file.export", path=str(Path("../pcb/HRO-envelope.step").resolve()), bodies=["Shell"])
save("HRO")
