"""Run in KiCad 10 Python after refilling and saving. Pass a JSON path to export geometry."""
from pathlib import Path
import json
import sys
import pcbnew as p

b = p.LoadBoard(str(Path(__file__).with_name("Macropad-4x4.kicad_pcb")))
mm = p.ToMM

def polygons(shape):
    result = []
    for i in range(shape.OutlineCount()):
        contour = shape.COutline(i)
        result.append([mm(contour.CPoint(j)) for j in range(contour.PointCount())])
    return result

edge = p.SHAPE_POLY_SET()
assert b.GetBoardPolygonOutlines(edge, False)
data = dict(outline=polygons(edge), zones=[], pads=[], tracks=[])
for zone in b.Zones():
    if zone.GetMinThickness() < 100000:  # generated teardrops
        continue
    for layer in zone.GetLayerSet().Seq():
        data["zones"].append([zone.GetNetname(), layer, polygons(zone.GetFilledPolysList(layer))])

for part in b.GetFootprints():
    for pad in part.Pads():
        for layer in (p.F_Cu, p.B_Cu):
            if not pad.IsOnLayer(layer):
                continue
            shape = p.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(shape, layer, 0, 2000, p.ERROR_OUTSIDE)
            data["pads"].append([part.GetReference(), pad.GetNumber(), layer, pad.GetNetname(), polygons(shape)])

# Verify the actual trunks, including the connector necks. Separate low-current
# regulator and protection taps share the VBUS net but have different loads.
graph = {}
for item in b.GetTracks():
    via = item.GetClass() == "PCB_VIA"
    net = item.GetNetname()
    layer = -1 if via else item.GetLayer()
    a, c = mm(item.GetStart()), mm(item.GetEnd())
    width = mm(item.GetWidth(p.F_Cu) if via else item.GetWidth())
    data["tracks"].append([net, layer, a, c, width])
    if via:
        assert mm(item.GetDrillValue()) == .30
        assert width >= .56
    if net in ("/USB_N", "/USB_P", "/DM", "/DP"):
        assert layer == p.B_Cu and width == .18
    if net in ("/VBUS", "/FUSED", "/+5V_LED"):
        start = (p.F_Cu if via else layer, a)
        stop = (p.B_Cu if via else layer, c)
        for u, v in ((start, stop), (stop, start)):
            graph.setdefault((net, u), []).append((v, width, via))

def path(net, start, end, minimum):
    todo = [(p.B_Cu, start)]
    visited = set()
    while todo:
        point = todo.pop()
        if point in visited:
            continue
        visited.add(point)
        if point == end:
            return
        for target, width, via in graph.get((net, point), []):
            if via or width >= minimum:
                todo.append(target)
    raise AssertionError((net, start, end, minimum))

for x in (109.95, 114.85):
    path("/VBUS", (x, 27.02), (p.B_Cu, (125.65, 32.075)), .34)
path("/VBUS", (115.5, 28.275), (p.B_Cu, (125.65, 32.075)), .56)
path("/FUSED", (125.65, 34.875), (p.B_Cu, (124.7625, 41.975)), .52)
path("/+5V_LED", (127.0375, 41.925), (p.F_Cu, (126.55, 42.925)), .60)
print("Power feed, via sizes and USB topology passed")
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(json.dumps(data))
