# 4.7k I2C pull-ups to 3V3 beside J1 (the Waveshare module's own pull-ups are undocumented).
import pcbnew as p
b = p.LoadBoard("Macropad.kicad_pcb")
xy = lambda x, y: p.VECTOR2I(p.FromMM(x), p.FromMM(y))
lib = "C:/Program Files/KiCad/10.0/share/kicad/footprints/Resistor_SMD.pretty"
def resistor(ref, x, y, top, bottom):
    f = p.FootprintLoad(lib, "R_0603_1608Metric")
    f.SetFPID(p.LIB_ID("Resistor_SMD", "R_0603_1608Metric"))
    f.SetReference(ref); f.SetValue("4.7k")
    for fl in f.GetFields():
        if fl.GetName() == "Footprint":
            fl.SetText("Resistor_SMD:R_0603_1608Metric")
    f.SetPosition(xy(x, y)); f.SetOrientationDegrees(270)   # pad 1 on top
    for q in f.Pads():
        q.SetNet(b.FindNet(top if q.GetNumber() == "1" else bottom))
    f.Reference().SetVisible(False)   # no room for silk between J1 and the pads
    b.Add(f)
    return {q.GetNumber(): (round(p.ToMM(q.GetPosition().x), 3), round(p.ToMM(q.GetPosition().y), 3)) for q in f.Pads()}
r2 = resistor("R2", 117.6, 66.81, "/+3V3", "/SDA")
r3 = resistor("R3", 119.6, 68.1, "/+3V3", "/SCL")
print(r2, r3)
def track(n, pts, w=.25):
    for a, c in zip(pts, pts[1:]):
        t = p.PCB_TRACK(b); t.SetLayer(p.F_Cu); t.SetWidth(p.FromMM(w)); t.SetNet(b.FindNet(n))
        t.SetStart(xy(*a)); t.SetEnd(xy(*c)); b.Add(t)
track("/+3V3", [(115, 65.54), (r2["1"][0], 65.54), r2["1"]], .3)
track("/+3V3", [(r2["1"][0], 65.54), (r3["1"][0], 65.54), r3["1"]], .3)
track("/SDA", [r2["2"], (r2["2"][0], 68.08), (115, 68.08)])
track("/SCL", [r3["2"], (r3["2"][0], 70.62), (115, 70.62)])
p.SaveBoard("Macropad.kicad_pcb", b)
