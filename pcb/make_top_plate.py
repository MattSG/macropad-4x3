"""Top plate as a bare circuit board (editions 1 and 2) -> production/panels/Top-plate-fr4-gerbers.zip.

Run in this folder with KiCad's Python. Same outline and openings as the steel plate; 2 layers, no copper."""
import math, os, runpy, shutil, subprocess, sys, tempfile, zipfile
import pcbnew as p

os.chdir("../case"); m = runpy.run_path("make_enclosure.py"); os.chdir("../pcb")
mm = p.FromMM
V = lambda x, y: p.VECTOR2I(mm(x+30), mm(97-y))      # case to board coordinates
board = p.BOARD()

def add(kind, layer, *pts, w=.1, fill=False):
    g = p.PCB_SHAPE(board, kind); g.SetLayer(layer); g.SetWidth(mm(w)); g.SetFilled(fill)
    if kind == p.SHAPE_T_ARC: g.SetArcGeometry(*[V(*q) for q in pts])
    else: g.SetStart(V(*pts[0])); g.SetEnd(V(*pts[1]))
    board.Add(g)

(x0, y0), (x1, y1) = m["outer"]; i = m["PLATE_IN"]
x0, y0, x1, y1 = x0+i, y0+i, x1-i, y1-i
R, K, k = m["R"]-i, m["KNOB_R"]-i, 1-math.sqrt(.5)
for q in (((x0+R, y0), (x1-K, y0)), ((x1, y0+K), (x1, y1-R)), ((x1-R, y1), (x0+R, y1)), ((x0, y1-R), (x0, y0+R))):
    add(p.SHAPE_T_SEGMENT, p.Edge_Cuts, *q)
for q in (((x1-K, y0), (x1-K*k, y0+K*k), (x1, y0+K)), ((x1, y1-R), (x1-R*k, y1-R*k), (x1-R, y1)),
          ((x0+R, y1), (x0+R*k, y1-R*k), (x0, y1-R)), ((x0, y0+R), (x0+R*k, y0+R*k), (x0+R, y0))):
    add(p.SHAPE_T_ARC, p.Edge_Cuts, *q)
def window(x, y, w, h): add(p.SHAPE_T_RECTANGLE, p.Edge_Cuts, (x, y), (x+w, y+h))
for row in range(3):
    for col in range(4):
        x, y = 7.46+col*19.05, 50.92-row*19.05
        window(x-7, y-7, 14, 14); window(x-1.75, y+8.23, 3.5, 1.5)
gx, gy, gw, gh = m["glass"]; kx, ky = m["knob"]
window(gx-gw/2, gy-gh/2, gw, gh); window(kx-6.15, ky-6.15, 12.3, 12.3)

for n, x in enumerate((3, 8.5, 14, 19.5)): runpy.run_path("emblems.py", dict(p=p, V=lambda a, b: p.VECTOR2I(mm(a), mm(b)), mm=mm))["emblem"](board, p.F_SilkS, x+30, 97.2, 1.45, n)
if "--keep" in sys.argv: p.SaveBoard("Top-plate-fr4.kicad_pcb", board)
tmp = tempfile.mkdtemp(); src = tmp+"/Top-plate-fr4.kicad_pcb"; p.SaveBoard(src, board)
out = tmp+"/gerbers/"; os.mkdir(out)
cli = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")
subprocess.run([cli, "pcb", "export", "gerbers", "--layers", "F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts", "-o", out, src], check=True)
subprocess.run([cli, "pcb", "render", "--side", "top", "--background", "opaque", "-w", "1600", "-h", "1100", "--zoom", "1.2", "-o", tmp+"/plate.png", src], check=True)
with zipfile.ZipFile("../production/panels/Top-plate-fr4-gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(out)): z.write(out+f, f)
print(tmp+"/plate.png")
