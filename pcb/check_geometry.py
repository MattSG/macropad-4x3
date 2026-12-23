"""Check saved KiCad 10 polygons exported by check_routes.py. Requires Shapely 2."""
import json
import sys
from pathlib import Path
import shapely as sh
from shapely.geometry import Point, LineString, Polygon

data = json.loads(Path(sys.argv[1]).read_text())
assert len(data["outline"]) == 1
edge = Polygon(data["outline"][0]).boundary
pads = [(ref, layer, Polygon(poly).buffer(0))
        for ref, _, layer, _, parts in data["pads"] for poly in parts]
tracks = [(net, layer, Point(a) if layer == -1 else LineString([a, b]), width)
          for net, layer, a, b, width in data["tracks"]]

def margin(kind, shapes, minimum):
    value = min(g.distance(edge) for g in shapes)
    print(f"{kind} edge margin {value:.4f} mm")
    assert value >= minimum - .002  # contour tessellation

margin("pad", (g for _, _, g in pads), .60)
margin("track", (g.buffer(w/2) for _, l, g, w in tracks if l != -1), .72)
margin("via", (g.buffer(w/2) for _, l, g, w in tracks if l == -1), .80)

gaps = [(g.distance(h), a, b) for a, l, g in pads for b, m, h in pads if a < b and l == m]
hand = [r for r in gaps if any(s.startswith(("SW", "ENC", "J1")) for s in r[1:])]
print("Smallest inter-part pad gaps, all and hand assembly", min(gaps), min(hand))
assert min(gaps)[0] >= .40 and min(hand)[0] >= .70

# KiCad does not apply pad-to-via rules on a shared net, so check the drills here.
# U1's ground pad is the only pad that may contain vias.
vias = [(net, g) for net, layer, g, _ in tracks if layer == -1]
drilled = [(round(g.distance(Polygon(poly).buffer(0)) - .15, 3), ref, num, net)
           for ref, num, _, _, parts in data["pads"] if (ref, num) != ("U1", "57")
           for poly in parts for net, g in vias]
print("Smallest via drill to pad gap", min(drilled))
assert min(drilled)[0] >= .10, [d for d in drilled if d[0] < .10]
thermal = sh.union_all([Polygon(poly) for ref, num, _, _, parts in data["pads"]
                        if (ref, num) == ("U1", "57") for poly in parts])
assert sum(net == "/GND" and thermal.contains(g) for net, g in vias) >= 7
assert sum(net == "/+5V_LED" and g.distance(Point(126.55, 42.925)) < 1 for net, g in vias) >= 3

# KiCad 10 layer IDs. Remove only each signal's own via antipads from
# the centreline test. Any other void or plane boundary is a failure.
planes = {}
for net, layer, parts in data["zones"]:
    if layer in (4, 6):
        assert len(parts) == 1, (layer, net, len(parts))
        planes[layer, net] = Polygon(parts[0]).buffer(0)
        print(layer, net, round(planes[layer, net].area, 2), "mm²")
for key in [(4, "/+5V_LED"), (4, "/+1V1"), (4, "/GND"), (6, "/GND")]:
    assert planes[key].geom_type == "Polygon"
assert planes[6, "/GND"].buffer(-.10).geom_type == "Polygon"
for sig in ("/USB_P", "/USB_N", "/DM", "/DP", "/CLK", "/IO0", "/IO1",
            "/IO2", "/IO3", "/CS", "/XIN", "/XOUT", "/XTAL"):
    holes = sh.union_all([g.buffer(w/2 + .21) for n, l, g, w in tracks if n == sig and l == -1])
    lines = [(l, g) for n, l, g, w in tracks if n == sig and l != -1]
    assert lines, sig
    for layer, line in lines:
        ground = planes[{0: 4, 2: 6}[layer], "/GND"]
        gap = line.difference(ground).difference(holes)
        assert gap.length < .002, (sig, layer, gap)
print("Reference centreline checks passed")
