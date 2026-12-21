# SK6812MINI-012 land pattern per OPSCO datasheet section 6 (top view), rotated 180 deg to keep
# this footprint's pin order (1 DIN top-left, 2 VDD bottom-left, 3 DOUT bottom-right, 4 GND top-right).
import pcbnew as p
PADS = {  # number: (x0, y0, x1, y1) in footprint mm, KiCad y-down
    "1": (-2.15, -1.3, -0.85, -0.4),   # DIN 1.3 x 0.9
    "2": (-2.15,  0.1,  0.05,  1.3),   # VDD 2.2 x 1.2
    "3": ( 0.65,  0.0,  2.15,  1.3),   # DOUT 1.5 x 1.3
    "4": (-0.25, -1.3,  2.15, -0.5),   # GND 2.4 x 0.8
}
b = p.LoadBoard("Macropad.kicad_pcb")
for f in b.GetFootprints():
    if not f.GetReference().startswith("LED"):
        continue
    assert f.GetOrientationDegrees() == 0, f.GetReference()
    for pad in f.Pads():
        x0, y0, x1, y1 = PADS[pad.GetNumber()]
        pad.SetSize(p.F_Cu, p.VECTOR2I(p.FromMM(x1-x0), p.FromMM(y1-y0)))
        pad.SetFPRelativePosition(p.VECTOR2I(p.FromMM((x0+x1)/2), p.FromMM((y0+y1)/2)))
p.SaveBoard("Macropad.kicad_pcb", b)
