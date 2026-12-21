# Hand fixes around the SK6812MINI-012 datasheet pads (no autorouting). Coordinates are explicit.
import pcbnew as p
b = p.LoadBoard("Macropad.kicad_pcb")
mm = lambda v: round(p.ToMM(v), 2)
xy = lambda x, y: p.VECTOR2I(p.FromMM(x), p.FromMM(y))
net = lambda n: b.FindNet(n)

ALL = list(b.GetTracks())
doomed = []
def find(netname, a, c=None, via=False):
    for t in ALL:
        if any(t is d for d in doomed):
            continue
        if t.GetNetname() != netname or isinstance(t, p.PCB_VIA) != via:
            continue
        s, e = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
        if via and s == a:
            return t
        if not via and {s, e} == {a, c}:
            return t
    raise SystemExit(f"not found {netname} {a} {c}")

def rm(netname, a, c=None, via=False):
    doomed.append(find(netname, a, c, via))

def track(netname, pts, layer=p.F_Cu, width=.25):
    for a, c in zip(pts, pts[1:]):
        t = p.PCB_TRACK(b); t.SetLayer(layer); t.SetWidth(p.FromMM(width)); t.SetNet(net(netname))
        t.SetStart(xy(*a)); t.SetEnd(xy(*c)); b.Add(t)

def via(netname, x, y):
    v = p.PCB_VIA(b); v.SetPosition(xy(x, y));
    v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetWidth(p.FromMM(.6)); v.SetDrill(p.FromMM(.3)); v.SetNet(net(netname))
    b.Add(v)

# LED1: RGB_SHIFT no longer threads between the LED pads; it goes round U2 and H1 on B.Cu.
rm("/RGB_SHIFT", (33.59, 36.99), (38.02, 36.99))
rm("/RGB_SHIFT", (33.59, 36.99), via=True); rm("/RGB_SHIFT", (38.02, 36.99), via=True)
rm("/RGB_SHIFT", (33.86, 37.95), (33.59, 37.68)); rm("/RGB_SHIFT", (33.59, 37.68), (33.59, 36.99))
rm("/RGB_SHIFT", (38.84, 36.99), (38.02, 36.99)); rm("/RGB_SHIFT", (40.83, 35.0), (38.84, 36.99))
track("/RGB_SHIFT", [(33.86, 37.95), (32.8, 37.95), (32.8, 35.15), (34.45, 33.5), (40.83, 33.5), (40.83, 35.0)], p.B_Cu)
# LED1: U2 pad 3 ground via sat inside the VDD pad; move it below the LED.
rm("/GND", (37.13, 37.95), via=True); rm("/GND", (36.14, 37.95), (37.13, 37.95))
track("/GND", [(36.14, 38.09), (36.9, 38.85), (36.9, 39.0)], p.B_Cu, .3); via("/GND", 36.9, 39.0)

# LED5 / LED9: approach DIN from above instead of grazing the GND pad.
rm("/RGB4", (42.43, 49.65), (36.81, 55.27)); rm("/RGB4", (35.71, 55.27), (36.81, 55.27))
track("/RGB4", [(42.43, 49.65), (41.61, 49.65), (35.96, 55.30)])
rm("/RGB8", (44.72, 66.42), (36.81, 74.33)); rm("/RGB8", (35.71, 74.33), (36.81, 74.33))
track("/RGB8", [(44.72, 66.42), (43.89, 66.42), (35.96, 74.35)])

# LED6: +5V via landed in the DOUT pad; C6 gets its own via above its +5V pad.
rm("/+5V_LED", (57.23, 56.15), via=True); rm("/+5V_LED", (57.23, 56.15), (60.27, 56.15))
track("/+5V_LED", [(60.275, 56.15), (60.275, 54.9)], width=.35); via("/+5V_LED", 60.275, 54.9)

# LED8: leave DOUT straight down, then under the VDD pad (old diagonal clipped its corner).
rm("/RGB8", (96.36, 57.02), (95.26, 57.02)); rm("/RGB8", (95.26, 57.02), (94.45, 57.83))
track("/RGB8", [(96.36, 57.02), (96.36, 57.83), (94.45, 57.83)])

# LED4: DOUT via sat on the pad edge; move it 2.2 mm right and extend the B.Cu run.
rm("/RGB4", (96.36, 37.98), (95.26, 37.98)); rm("/RGB4", (95.26, 37.98), via=True)
rm("/RGB4", (95.26, 37.98), (93.45, 37.98))
track("/RGB4", [(96.36, 37.98), (97.46, 37.98)]); via("/RGB4", 97.46, 37.98)
track("/RGB4", [(97.46, 37.98), (93.45, 37.98)], p.B_Cu)

# Every LED: the GND via at (+0.65, -0.88) is now inside the bigger GND pad; move it above the pad.
# (+2.75 would land on the B.Cu column tracks.)
for i in range(1, 13):
    f = b.FindFootprintByReference(f"LED{i}")
    cx, cy = mm(f.GetPosition().x), mm(f.GetPosition().y)
    old = (round(cx + .65, 2), round(cy - .88, 2))
    try:
        find("/GND", old, via=True)
    except SystemExit:
        try:
            old = (round(cx + .65, 2), round(cy - .87, 2)); find("/GND", old, via=True)
        except SystemExit:
            print("LED", i, "no in-pad GND via"); continue
    pad = (round(cx + 1.75, 2), old[1])
    rm("/GND", old, via=True); rm("/GND", pad, old)
    gx = cx - .1 if i == 8 else cx + .95   # LED8: KEY4's via sits above the right half of the pad
    top = (round(gx, 2), round(cy - 2.2, 2))
    track("/GND", [(round(gx, 2), round(cy - .9, 2)), top], width=.3); via("/GND", *top)

for t in doomed:
    b.Remove(t)
# Remove teardrop zones; they are rebuilt from the via settings on refill.
for z in list(b.Zones()):
    if z.IsTeardropArea():
        b.Remove(z)
p.SaveBoard("Macropad.kicad_pcb", b)
