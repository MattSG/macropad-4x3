"""Cut three optional plate dampers. All coordinates in mm."""
from pathlib import Path

out = Path(__file__).resolve().parents[1] / "production" / "plate-foam"
out.mkdir(exist_ok=True)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="25mm" height="80mm" viewBox="0 0 25 80">']
dxf = ["0","SECTION","2","HEADER","9","$INSUNITS","70","4","0","ENDSEC","0","SECTION","2","ENTITIES"]
for x in (5,11,17):
    svg.append(f'<rect x="{x}" y="5" width="2.5" height="69.05" fill="none" stroke="black" stroke-width=".1"/>')
    corners = [(x,5),(x+2.5,5),(x+2.5,74.05),(x,74.05)]
    for (a,b),(c,d) in zip(corners,corners[1:]+corners[:1]):
        dxf.extend(["0","LINE","8","0","10",str(a),"20",str(b),"11",str(c),"21",str(d)])
(out / "Plate-foam.svg").write_text(chr(10).join(svg+["</svg>",""]))
(out / "Plate-foam.dxf").write_text(chr(10).join(dxf+["0","ENDSEC","0","EOF",""]))
