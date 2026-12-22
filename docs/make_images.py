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


def path_trace(name, commands, target, yaw, pitch, distance, size=(1600, 1000), ground=True, background=(255, 255, 255), exposure=.45, png=None):
    if not png and not wanted(name):
        return
    setup = dict(camera=dict(target=target, yaw=yaw, pitch=pitch, distance=distance, fov=.42),
                 job=dict(method="gpu_path"), exposure_ev=exposure, background=list(background))
    last = (dict(command="render.stage.ground", params=dict(name="shot", margin_fraction=8, reflectance_linear=[.85]*3, set=setup))
            if ground else dict(command="render.settings.set", params=dict(name="shot", set=setup)))
    script = ROOT / "case/shot.json"      # next to the files the assembly script inserts
    script.write_text(json.dumps(dict(commands=commands + [last])))
    run(CLI, "render", script, "--setup", "shot", "--out", TMP / "shot.png", "--width", size[0], "--height", size[1],
        "--overwrite", "--timeout", 300, cwd=ROOT / "case")
    script.unlink()
    if png:
        (TMP / "shot.png").replace(png)
    else:
        run("ffmpeg", "-loglevel", "error", "-y", "-i", TMP / "shot.png", "-q:v", 3, OUT / f"{name}.jpg")


def script(name):
    commands = json.loads((ROOT / f"case/{name}.json").read_text())["commands"]
    for c in commands:      # the path tracer only takes opaque colours: show the band as milky plastic
        if c["command"] == "appearance.assign" and c["params"].pop("opacity", 1) < 1:
            c["params"]["color"] = "#e4eef4"
    return [c for c in commands if not c["command"].startswith(("file.export", "inspect."))]


def paint(body, color):
    return dict(command="appearance.assign", params=dict(bodies=[body], color=color))


def fastener(name, family, length, x, y, z):
    return dict(command="parts.fastener", params=dict(family=family, size="M2", length=length, point=[x, y, z], direction=[0, 0, -1], name=name))


assembled, exploded = script("Assembled"), script("Exploded")
path_trace("hero", assembled, [54, 32, 6], -.36, .95, 285)
path_trace("exploded", exploded, [54, 31, 41], -.5, .42, 425, (1400, 1200), ground=False)
path_trace("top-down", assembled, [58, 35, 6], -1e-3, 1.5, 290)
# From below the path tracer's lights are all on the wrong side, so use the viewport renderer.
for name, model in (("bottom", "Assembled"), ("steel-underside", "SteelBase")):
    if wanted(name):
        run(CLI, "snapshot", ROOT / f"case/{model}.sc", "--out", TMP / "below.png", "--width", 1600, "--height", 1000, "--no-grid", "--no-axes",
            "--quality", "fine", "--transparent", "--camera", json.dumps(dict(target=[52, 33, 6], yaw=-.36, pitch=-.95, distance=285, fov=.42)))
        run("ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=0xdddddd:s=1600x1000", "-i", TMP / "below.png", "-filter_complex",
            "overlay", "-frames:v", 1, "-q:v", 3, OUT / f"{name}.jpg")
path_trace("top-print", [dict(command="file.insert_mesh", params=dict(path=str(ROOT / "production/Top.3mf"), name="Top")), paint("Top", "#6d7480")],
           [52, 33, 2], -.36, .8, 260)

path_trace("magnetic", script("MagneticAssembled"), [54, 32, 6], -.36, .8, 285)
path_trace("magnetic-exploded", script("MagneticExploded"), [54, 31, 41], -.5, .42, 425, (1400, 1200), ground=False)

# Lit edge band: the assembled case in a dark room, plus a mask of the band that is tinted and blurred over it.
if wanted("glow"):
    from PIL import Image, ImageChops, ImageFilter
    view = ([54, 32, 6], -.36, .7, 275)
    path_trace("", assembled, *view, png=TMP / "room.png", exposure=-3)
    names = {b for c in assembled if c["command"] == "appearance.assign" for b in c["params"]["bodies"]}
    mask = [paint(b, "#000000") for b in sorted(names - {"Band"})] + [paint("Band", "#ffffff")]
    path_trace("", assembled + mask, *view, png=TMP / "mask.png", ground=False, background=(0, 0, 0))
    room, lit = Image.open(TMP / "room.png").convert("RGB"), Image.open(TMP / "mask.png").convert("L")
    hue = Image.linear_gradient("L").rotate(90).resize(room.size).point(lambda v: 128 + v * 110 // 255)
    full = Image.new("L", room.size, 255)
    tint = Image.merge("HSV", (hue, full.point(lambda v: 205), full)).convert("RGB")
    glow = ImageChops.multiply(tint, Image.merge("RGB", [lit] * 3))
    for radius, scale in ((6, 1), (25, 1.4), (70, 2.5)):
        room = ImageChops.add(room, glow.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: v / scale))
    ImageChops.add(room, glow).save(OUT / "glow.jpg", quality=88)

# Steel base option, exploded from below: plate, printed frame, screws.
mounts = [(2.5, 64.5), (56, 64), (3, 3), (69.5, 3)]
steel = script("SteelBase") + [dict(command="solid.move", params=dict(bodies=["Base frame"], translate=[0, 0, 22]))]
steel += [fastener(f"Screw {i}", "countersunk_socket_screw", 12, x, y, -16) for i, (x, y) in enumerate(mounts)]
path_trace("steel-base", steel, [52, 32, 6], -.45, .5, 290, ground=False)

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
for name, side, fitted in (("pcb-top-bare", "top", "-"), ("pcb-bottom-bare", "bottom", "-"), ("pcb-top-smd", "top", SMD), ("pcb-bottom-smd", "bottom", SMD), ("pcb-bottom", "bottom", SMD + ",U1")):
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
