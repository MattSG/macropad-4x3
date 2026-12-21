# J1 1x04 -> 1x05 with OLED_RST on pin 1 (SSD1309 needs a driven RES#), routed from U1 L5 (GP28).
import pcbnew as p
b = p.LoadBoard("Macropad.kicad_pcb")
xy = lambda x, y: p.VECTOR2I(p.FromMM(x), p.FromMM(y))
old = b.FindFootprintByReference("J1")
lib = "C:/Program Files/KiCad/10.0/share/kicad/footprints/Connector_PinHeader_2.54mm.pretty"
new = p.FootprintLoad(lib, "PinHeader_1x05_P2.54mm_Vertical")
new.SetReference("J1"); new.SetValue("OLED harness")
new.SetPath(old.GetPath()); new.SetFPID(p.LIB_ID("Connector_PinHeader_2.54mm", "PinHeader_1x05_P2.54mm_Vertical"))
new.SetPosition(xy(115, 60.46))
for f in new.GetFields():
    if f.GetName() == "Footprint":
        f.SetText("Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical")
rst = p.NETINFO_ITEM(b, "/OLED_RST"); b.Add(rst)
nets = {"1": rst, "2": b.FindNet("/GND"), "3": b.FindNet("/+3V3"), "4": b.FindNet("/SDA"), "5": b.FindNet("/SCL")}
for pad in new.Pads():
    pad.SetNet(nets[pad.GetNumber()])
b.Remove(old); b.Add(new)
for pad in b.FindFootprintByReference("U1").Pads():
    if pad.GetNumber() == "L5":
        pad.SetNet(rst)
for a, c in [((115.92, 41.75), (114.5, 41.75)), ((114.5, 41.75), (114.5, 60.46)), ((114.5, 60.46), (115, 60.46))]:
    t = p.PCB_TRACK(b); t.SetLayer(p.B_Cu); t.SetStart(xy(*a)); t.SetEnd(xy(*c))
    t.SetWidth(p.FromMM(.2)); t.SetNet(rst); b.Add(t)
p.SaveBoard("Macropad.kicad_pcb", b)
