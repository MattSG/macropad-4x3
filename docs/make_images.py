"""Regenerate docs/images from the case, board and emulator output. Run from the repo root (Windows).

Needs SolidCraft, KiCad 10 and ffmpeg. case/make_assembly.py must have been run first (it writes the .json scripts).
Usage: python docs/make_images.py [name ...]   (no names = everything)
"""
import glob, json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/images"
TMP = Path(tempfile.mkdtemp())
CLI = sorted(glob.glob(os.environ["LOCALAPPDATA"] + "/SolidCraft/*/cli/*/solidcraft-cli.exe"))[-1]
KICAD = "C:/Program Files/KiCad/10.0/bin/"
want = set(sys.argv[1:])


def run(*cmd, **kw):
    subprocess.run([str(c) for c in cmd], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, **kw)


def wanted(name):
    if want and name not in want:
        return False
    print(name)
    return True


def path_trace(name, commands, target, yaw, pitch, distance, size=(1600, 1000), ground=True):
    if not wanted(name):
        return
    setup = dict(camera=dict(target=target, yaw=yaw, pitch=pitch, distance=distance, fov=.42),
                 job=dict(method="gpu_path"), exposure_ev=.45, background=[255, 255, 255])
    last = (dict(command="render.stage.ground", params=dict(name="shot", margin_fraction=8, reflectance_linear=[.85]*3, set=setup))
            if ground else dict(command="render.settings.set", params=dict(name="shot", set=setup)))
    script = ROOT / "case/shot.json"      # next to the files the assembly script inserts
    script.write_text(json.dumps(dict(commands=commands + [last])))
    run(CLI, "render", script, "--setup", "shot", "--out", TMP / "shot.png", "--width", size[0], "--height", size[1],
        "--overwrite", "--timeout", 300, cwd=ROOT / "case")
    script.unlink()
    run("ffmpeg", "-loglevel", "error", "-y", "-i", TMP / "shot.png", "-q:v", 3, OUT / f"{name}.jpg")


def script(name):
    return json.loads((ROOT / f"case/{name}.json").read_text())["commands"]


assembled, exploded = script("Assembled"), script("Exploded")
path_trace("hero", assembled, [54, 32, 6], -.36, .95, 285)
path_trace("exploded", exploded, [54, 31, 38], -.5, .42, 340, (1400, 1200), ground=False)
path_trace("top-down", assembled, [58, 35, 6], -1e-3, 1.5, 290)
if wanted("bottom"):   # the path tracer's lights are all above, so use the viewport renderer
    run(CLI, "snapshot", ROOT / "case/Assembled.sc", "--out", OUT / "bottom.png", "--width", 1600, "--height", 1000, "--no-grid", "--no-axes",
        "--quality", "fine", "--transparent", "--camera", json.dumps(dict(target=[58, 35, 6], yaw=-.36, pitch=-.95, distance=285, fov=.42)))
    run("ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=0xdddddd:s=1600x1000", "-i", OUT / "bottom.png", "-filter_complex",
        "overlay", "-frames:v", 1, "-q:v", 3, OUT / "bottom.jpg")
    (OUT / "bottom.png").unlink()
plate = [dict(command="file.insert_mesh", params=dict(path=str(ROOT / "production/Plate.3mf"), name="Plate")),
         dict(command="appearance.assign", params=dict(bodies=["Plate"], color="#6d7480"))]
path_trace("plate-print", plate, [0, 0, 2], -.36, .8, 260)

# Board renders at each assembly stage: hide the 3D models that are not fitted yet.
STAGE = r"""
import pcbnew, sys
board = pcbnew.LoadBoard("Macropad.kicad_pcb"); fitted = sys.argv[2].split(",")
for f in board.GetFootprints():
    ref = f.GetReference()
    if ref not in fitted and ref.rstrip("0123456789") not in fitted: f.Models().clear()
pcbnew.SaveBoard(sys.argv[1], board)
"""
SMD = "C,R,D,LED,F,U2"
for name, side, fitted in (("pcb-top-smd", "top", SMD), ("pcb-bottom-smd", "bottom", SMD), ("pcb-bottom", "bottom", SMD + ",U1")):
    if not wanted(name):
        continue
    stage = ROOT / "pcb/stage.kicad_pcb"  # must sit beside the footprint models
    (TMP / "stage.py").write_text(STAGE)
    run(KICAD + "python.exe", TMP / "stage.py", stage, fitted, cwd=ROOT / "pcb", stderr=subprocess.DEVNULL)
    run(KICAD + "kicad-cli.exe", "pcb", "render", "--quality", "high", "--background", "opaque", "--side", side, "--zoom", 1.35,
        "-w", 1600, "-h", 1100, "-o", TMP / "pcb.png", stage, stderr=subprocess.DEVNULL)
    run("ffmpeg", "-loglevel", "error", "-y", "-i", TMP / "pcb.png", "-q:v", 3, OUT / f"{name}.jpg")
    for f in (ROOT / "pcb").glob("stage.*"):
        f.unlink()

for name, layer in (("layer-1-top", "F.Cu"), ("layer-2-gnd", "In1.Cu"), ("layer-3-5v", "In2.Cu"), ("layer-4-bottom", "B.Cu")):
    if wanted(name):
        run(KICAD + "kicad-cli.exe", "pcb", "export", "svg", "--layers", layer + ",Edge.Cuts", "--mode-single", "--page-size-mode", 2,
            "--exclude-drawing-sheet", "-o", OUT / f"{name}.svg", ROOT / "pcb/Macropad.kicad_pcb", stderr=subprocess.DEVNULL)

if wanted("oled-demo"):
    run("ffmpeg", "-loglevel", "error", "-y", "-t", 40, "-i", ROOT / "firmware/emulator/oled-demo.mp4", "-filter_complex",
        "fps=10,scale=-1:480:flags=neighbor,split[a][b];[a]palettegen=max_colors=16[p];[b][p]paletteuse=dither=none", OUT / "oled-demo.gif")
