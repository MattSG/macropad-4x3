# Move ENC1 2.5 mm toward the bottom edge; drag the track ends that land on its pads.
import pcbnew as p
b = p.LoadBoard("Macropad.kicad_pcb")
d = p.VECTOR2I(0, p.FromMM(2.5))
f = b.FindFootprintByReference("ENC1")
pads = {(q.GetPosition().x, q.GetPosition().y) for q in f.Pads()}
f.Move(d)
for t in b.GetTracks():
    if isinstance(t, p.PCB_VIA):
        continue
    for get, set_ in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
        v = get()
        if (v.x, v.y) in pads:
            set_(v + d)
p.SaveBoard("Macropad.kicad_pcb", b)

# Re-square the three dragged tracks to horizontal + 45 deg.
b = p.LoadBoard("Macropad.kicad_pcb")
xy = lambda x, y: p.VECTOR2I(p.FromMM(x), p.FromMM(y))
fix = {(104.0, 82.0, 114.5, 84.5): (112, 82), (104.0, 87.0, 114.5, 89.5): (112, 87), (120.0, 87.0, 129.0, 89.5): (126.5, 87)}
for t in list(b.GetTracks()):
    if isinstance(t, p.PCB_VIA):
        continue
    key = tuple(round(p.ToMM(v), 2) for v in (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y))
    if key in fix:
        corner = xy(*fix[key])
        n = p.PCB_TRACK(b); n.SetLayer(t.GetLayer()); n.SetWidth(t.GetWidth()); n.SetNet(t.GetNet())
        n.SetStart(corner); n.SetEnd(t.GetEnd()); t.SetEnd(corner); b.Add(n)
p.SaveBoard("Macropad.kicad_pcb", b)
