from pathlib import Path
import sys
import pcbnew as p

path = Path(sys.argv[1]).resolve()
board = p.LoadBoard(str(path))
inner = next(zone for zone in board.Zones() if zone.GetLayer() == p.In1_Cu)
for layer, label in ((p.F_Cu, "Front GND pour"), (p.B_Cu, "Back GND pour")):
    for old in list(board.Zones()):
        if old.GetLayer() == layer and old.GetZoneName() == label:
            board.Remove(old)
    zone = p.ZONE(board)
    zone.SetLayer(layer)
    zone.SetNet(board.FindNet("/GND"))
    zone.SetZoneName(label)
    zone.SetLocalClearance(p.FromMM(.25))
    zone.SetPadConnection(p.ZONE_CONNECTION_THERMAL)
    zone.SetThermalReliefGap(p.FromMM(.25))
    zone.SetThermalReliefSpokeWidth(p.FromMM(.25))
    zone.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
    outline = inner.Outline().COutline(0)
    polygon = zone.Outline()
    polygon.NewOutline()
    for i in range(outline.PointCount()):
        pt = outline.CPoint(i)
        polygon.Append(pt.x, pt.y)
    board.Add(zone)
board.BuildConnectivity()
p.ZONE_FILLER(board).Fill(board.Zones())
for zone in board.Zones():
    zone.CalculateFilledArea()
    print(zone.GetZoneName(), zone.GetLayerName(), zone.GetNetname(),
          f"{zone.GetFilledArea() / p.FromMM(1)**2:.1f} mm²")
p.SaveBoard(str(path), board)
