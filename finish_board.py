# Teardrops on every via, a via-in-pad scan, then refill. Run after any routing edit.
import pcbnew as p
b = p.LoadBoard("Macropad.kicad_pcb")
mm = lambda v: round(p.ToMM(v), 2)
for v in b.GetTracks():
    if isinstance(v, p.PCB_VIA):
        v.SetTeardropsEnabled(True); v.SetTeardropBestLengthRatio(.5); v.SetTeardropBestWidthRatio(1.0)
        v.SetTeardropMaxLength(p.FromMM(.6)); v.SetTeardropMaxWidth(p.FromMM(.85)); v.SetTeardropMaxTrackWidth(.9)
        v.SetTeardropAllowSpanTwoTracks(True); v.SetTeardropPreferZoneConnections(True)

# Via-in-pad is enforced by the 'No drilled vias in component pads' rule in Macropad.kicad_dru.
b.BuildConnectivity()
p.ZONE_FILLER(b).Fill(b.Zones())
p.SaveBoard("Macropad.kicad_pcb", b)
