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
    # A long lens keeps raised keycaps and dial registered to their plate openings.
    overhead = name in ("top-down","rev6-face")
    setup = dict(camera=dict(target=target, yaw=yaw, pitch=pitch,
                             distance=distance*4 if overhead else distance, fov=.1065 if overhead else .42),
                 job=dict(method="gpu_path"), exposure_ev=exposure, background=list(background))
    last = (dict(command="render.stage.ground", params=dict(name="shot", margin_fraction=8, reflectance_linear=[.85]*3, set=setup))
            if ground else dict(command="render.settings.set", params=dict(name="shot", set=setup)))
    script = ROOT / f"case/shot-{os.getpid()}.json"      # next to the files the assembly script inserts
    script.write_text(json.dumps(dict(commands=commands + [last])))
    run(CLI, "render", script, "--setup", "shot", "--out", TMP / "shot.png", "--width", size[0], "--height", size[1],
        "--overwrite", "--timeout", 300, cwd=ROOT / "case")
    script.unlink()
    if png:
        (TMP / "shot.png").replace(png)
    else:
        run("ffmpeg", "-loglevel", "error", "-y", "-i", TMP / "shot.png", "-q:v", 3, OUT / f"{name}.jpg")


def snapshot(name, model, size, background, **camera):
    """Viewport renderer: no cast shadows, which turn to camouflage in exploded views and point the wrong way from below."""
    run(CLI, "snapshot", model, "--out", TMP / "view.png", "--width", size[0], "--height", size[1], "--no-grid", "--no-axes",
        "--quality", "fine", "--transparent", "--camera", json.dumps(dict(camera, fov=.42)))
    run("ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color={background}:s={size[0]}x{size[1]}", "-i", TMP / "view.png",
        "-filter_complex", "overlay", "-frames:v", 1, "-q:v", 3, OUT / f"{name}.jpg")


def exploded(name, commands, **camera):
    if not wanted(name):
        return
    job, model = ROOT / f"case/shot-{os.getpid()}.json", TMP / "exploded.sc"      # the script sits next to the files it inserts
    job.write_text(json.dumps(dict(commands=commands)))
    run(CLI, "run", job, "--save", model, cwd=ROOT / "case")
    job.unlink()
    snapshot(name, model, (1400, 1200), "white", **camera)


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


def lit(name, scene, body, view):
    """The scene in a dark room with `body` glowing: a mask of that body, tinted and blurred over the picture. A mock-up."""
    if not wanted(name):
        return
    from PIL import Image, ImageChops, ImageFilter
    path_trace("", scene, *view, png=TMP / "room.png", exposure=-3)
    names = {b for c in scene if c["command"] == "appearance.assign" for b in c["params"]["bodies"]}
    mask = [paint(b, "#000000") for b in sorted(names - {body})] + [paint(body, "#ffffff")]
    path_trace("", scene + mask, *view, png=TMP / "mask.png", ground=False, background=(0, 0, 0))
    room, light = Image.open(TMP / "room.png").convert("RGB"), Image.open(TMP / "mask.png").convert("L")
    hue = Image.linear_gradient("L").rotate(90).resize(room.size).point(lambda v: 128 + v * 110 // 255)
    full = Image.new("L", room.size, 255)
    tint = Image.merge("HSV", (hue, full.point(lambda v: 205), full)).convert("RGB")
    glow = ImageChops.multiply(tint, Image.merge("RGB", [light] * 3))
    for radius, scale in ((6, 1), (25, 1.4), (70, 2.5)):
        room = ImageChops.add(room, glow.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: v / scale))
    ImageChops.add(room, glow).save(OUT / f"{name}.jpg", quality=88)


def move(body, z):
    return dict(command="solid.move", params=dict(bodies=[body], translate=[0, 0, z]))


HERO = ([54, 32, 6], -.36, .75, 296)
glow = script("Assembled")
if "rev6-face" in want:
    want.add("rev6-angle")
    path_trace("rev6-face",glow,[52.11,31.87,6],-.001,1.5707,333)
    path_trace("rev6-angle",glow,[52.11,31.87,6],-.36,.77,315)
    sys.exit()
magnetic = script("MagneticAssembled")
opaque = [c for c in script("Opaque") if c["command"] != "file.export"]
opaque += glow[next(i for i,c in enumerate(glow) if c["command"] == "file.insert_step"):]
path_trace("opaque", opaque, *HERO)
lit("glow", glow, "Band", HERO)
lit("magnetic", magnetic, "Ring", HERO)
path_trace("glow-off", glow, *HERO)
path_trace("magnetic-off", magnetic, *HERO)
path_trace("top-down", glow, [52.10, 31.87, 6], -1e-3, 1.5707, 318)
EXPLODED = dict(target=[54, 31, 41], yaw=-.5, pitch=.42, distance=425)
exploded("glow-exploded", script("Exploded"), **EXPLODED)
exploded("magnetic-exploded", script("MagneticExploded"), **EXPLODED)
if wanted("plate-foam") or wanted("plate-rings"):
    # Isolate the finished steel plate with the fitted loops for both assembly views.
    plate = script("TopPlate")
    start = next(i for i,c in enumerate(magnetic) if c["params"].get("body_name") == "O-ring 1")
    stop = next(i for i,c in enumerate(magnetic) if c["command"] == "file.insert_step")
    plate += magnetic[start:stop]
    plate.append(paint("Top plate", "#626b76"))
    exploded("plate-rings",plate,target=[52,34,14],yaw=-.14,pitch=1.14,distance=348)
    for i in range(3):
        strip = f"Optional strip {i+1}"
        plate += [dict(command="solid.box", params=dict(body_name=strip,
                  corner=[16.985+19.05*i-1.25,7,10.1], length=2.5,width=50,height=3)),
                  paint(strip, "#3faaa0")]
    exploded("plate-foam",plate,target=[52,34,13],yaw=-.14,pitch=-1.05,distance=348)
if wanted("magnetic-rods"):
    # View from below. Keep the actual bore positions and show each rod before insertion.
    ring = [dict(command="file.insert_mesh", params=dict(
        path=str(ROOT / "production/magnetic/Ring.3mf"), name="Ring")), paint("Ring", "#89969e")]
    rods = [c["params"] for c in magnetic if c["params"].get("body_name", "").startswith("Magnet ")]
    assert len(rods) == 8
    for rod in rods:
        ring.append(dict(command="solid.cylinder", params=dict(rod, base=rod["base"][:2]+[-15])))
        ring.append(paint(rod["body_name"], "#485364"))
    exploded("magnetic-rods", ring, target=[52,33,0], yaw=-.28, pitch=-.85, distance=320)
path_trace("top-print", [dict(command="file.insert_mesh", params=dict(path=str(ROOT / "production/printed/Top.3mf"), name="Top")),
                         paint("Top", "#6d7480")], [52, 33, 2], -.36, .8, 295)
for name, model in (("bottom", "Assembled"),):
    if wanted(name):
        snapshot(name, ROOT / f"case/{model}.sc", (1600, 1000), "0xdddddd", target=[52, 33, 6], yaw=-.36, pitch=-.95, distance=310)

# Board renders at each assembly stage: hide the 3D models that are not fitted yet.
STAGE = r"""
import pcbnew, sys
board = pcbnew.LoadBoard("Macropad.kicad_pcb"); fitted = sys.argv[2].split(",")
for f in board.GetFootprints():
    ref = f.GetReference()
    kind = ref.rstrip("0123456789")
    if ref in ("R2", "R3") and "PULLUPS" not in fitted:
        f.Models().clear()
    elif kind == "SW" and "SOCKET" in fitted:
        socket = [m for m in f.Models() if "PG1511" in m.m_Filename]
        f.Models().clear()
        for m in socket: f.Models().push_back(m)
    elif ref not in fitted and kind not in fitted:
        f.Models().clear()
    elif ref in fitted or kind in fitted:
        assert len(f.Models()), "Missing 3D model for " + ref
pcbnew.SaveBoard(sys.argv[1], board)
"""
SMD = "C,R,D,LED,F,U,Q,Y,S,J2"
for name, side, fitted in (("pcb-top-bare", "top", "-"), ("pcb-bottom-bare", "bottom", "-"), ("pcb-top-smd", "top", SMD), ("pcb-bottom-smd", "bottom", SMD), ("pcb-bottom", "bottom", SMD + ",SOCKET"), ("pcb-top", "top", SMD + ",SW,ENC")):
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

for name, layer in (("layer-1-top", "F.Cu"), ("layer-2-5v", "In1.Cu"), ("layer-3-gnd", "In2.Cu"), ("layer-4-bottom", "B.Cu")):
    if wanted(name):
        run(KICAD + "kicad-cli.exe", "pcb", "export", "svg", "--layers", layer + ",Edge.Cuts", "--mode-single", "--page-size-mode", 2,
            "--exclude-drawing-sheet", "-o", OUT / f"{name}.svg", ROOT / "pcb/Macropad.kicad_pcb", stderr=subprocess.DEVNULL)

if wanted("oled-demo"):
    run("ffmpeg", "-loglevel", "error", "-y", "-t", 40, "-i", ROOT / "firmware/emulator/oled-demo.mp4", "-filter_complex",
        "fps=10,scale=-1:480:flags=neighbor,split[a][b];[a]palettegen=max_colors=16[p];[b][p]paletteuse=dither=none", OUT / "oled-demo.gif")
