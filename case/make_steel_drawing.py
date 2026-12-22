"""Order drawing for the steel base plate -> production/option-steel-base/Steel-plate.pdf. Uses Edge to print the SVG."""
import runpy, subprocess, tempfile
from pathlib import Path

m = runpy.run_path("make_enclosure.py")
(x0, y0), (x1, y1) = m["outer"]
W, H, R, K = x1-x0, y1-y0, m["R"], m["KNOB_R"]
notch, depth = m["USB_W"], m["INNER"]
CSK = m["STEEL_CSK"]
# Seen from underneath with the USB edge at the top: X runs from the case's right side, Y from its front.
holes = [("A", x1-x, y-y0) for x, y in m["mounts"]] + [("B", x1-x, y-y0) for _, (x, y) in m["buttons"]]
holes = [(f"{kind}{sum(h[0] == kind for h in holes[:i+1])}", x, y) for i, (kind, x, y) in enumerate(holes)]
n0 = x1 - m["USB_X"] - notch/2

S, OX, OY = 1.25, 34, 36          # drawing scale and where the plate's top-left corner sits on the A4 page
px = lambda x: OX + x*S
py = lambda y: OY + (H-y)*S
out = []
line = lambda a, b, c, d, w=.18, extra="": out.append(f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="#000" stroke-width="{w}" {extra}/>')
def text(x, y, s, size=3, anchor="start", extra=""):
    out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" {extra}>{s}</text>')
ARROWS = 'marker-start="url(#a)" marker-end="url(#a)"'
def hdim(a, b, frm, y, label):
    for x in (a, b): line(px(x), frm, px(x), y-1.5 if y < frm else y+1.5, .1)
    line(px(a), y, px(b), y, .13, ARROWS); text(px((a+b)/2), y-1, label, anchor="middle")
def vdim(a, b, frm, x, label):
    for y in (a, b): line(frm, py(y), x-1.5 if x < frm else x+1.5, py(y), .1)
    line(x, py(a), x, py(b), .13, ARROWS)
    cy = py((a+b)/2); text(x-1, cy, label, anchor="middle", extra=f'transform="rotate(-90 {x-1:.2f} {cy:.2f})"')

arc = lambda r, x, y: f"A{r*S} {r*S} 0 0 1 {px(x):.3f} {py(y):.3f}"
to = lambda x, y: f"L{px(x):.3f} {py(y):.3f}"
out.append(f'<path fill="#eef0f2" stroke="#000" stroke-width=".4" d="M{px(R)} {py(H)} {to(n0,H)} {to(n0,H-depth)} {to(n0+notch,H-depth)} {to(n0+notch,H)} '
           f'{to(W-R,H)} {arc(R,W,H-R)} {to(W,R)} {arc(R,W-R,0)} {to(K,0)} {arc(K,0,K)} {to(0,H-R)} {arc(R,R,H)}Z"/>')
for tag, x, y in holes:
    for d in ((CSK, 2.4) if tag[0] == "A" else (2.5,)):
        out.append(f'<circle cx="{px(x):.3f}" cy="{py(y):.3f}" r="{d/2*S}" fill="#fff" stroke="#000" stroke-width=".3"/>')
    line(px(x)-4.5, py(y), px(x)+4.5, py(y), .1); line(px(x), py(y)-4.5, px(x), py(y)+4.5, .1)
    text(px(x)+3.5, py(y)-2.5, tag, 3.4, extra='font-weight="bold"')
hdim(0, W, py(H), OY-15, f"{W:.1f}")
hdim(0, n0, py(H), OY-7, f"{n0:.1f}"); hdim(n0, n0+notch, py(H), OY-7, f"{notch:.1f}")
vdim(0, H, px(0), OX-10, f"{H:.1f}")
vdim(H-depth, H, px(n0+notch), px(n0+notch)+9, "")
text(px(n0+notch)+11, py(H-depth)+.5, f"{depth:.2f}")
text(px(K*.3)-2, py(K*.3)+3, f"R{K:.0f}", anchor="end"); text(px(W)+1.5, py(H)-.5, f"3 x R{R:.0f}")
line(px(0), py(0)+5, px(0), py(0)+13, .1); line(px(0)-13, py(0), px(0)-5, py(0), .1)
text(px(0)+1.5, py(0)+12, "0,0"); text(px(W/2), py(H/2)+1, "UNDERSIDE (countersink side)", 4, "middle", 'fill="#777"')

# Section through a countersunk hole, 6:1
cx, cy, s, t = 236, 52, 6, m["FLOOR"]
half, big, wide = 1.2*s, CSK/2*s, 5*s
d = (CSK-2.4)/2*s
for g in (-1, 1):
    out.append(f'<path fill="url(#h)" stroke="#000" stroke-width=".35" d="M{cx+g*wide} {cy} L{cx+g*half} {cy} L{cx+g*half} {cy+t*s-d} L{cx+g*big} {cy+t*s} L{cx+g*wide} {cy+t*s}"/>')
line(cx, cy-4, cx, cy+t*s+5, .1, 'stroke-dasharray="3 1 .6 1"')
line(cx-half, cy-3, cx+half, cy-3, .13, ARROWS); text(cx, cy-5, "&#216;2.4 THRU", anchor="middle")
line(cx-big, cy+t*s+4, cx+big, cy+t*s+4, .13, ARROWS); text(cx, cy+t*s+9, f"&#216;{CSK} x 90&#176; (underside)", anchor="middle")
line(cx+wide+3, cy, cx+wide+3, cy+t*s, .13, ARROWS); text(cx+wide+5, cy+t*s/2+1, f"{t:.1f}")
text(cx, cy-12, "HOLES A, SECTION 6:1", 3.2, "middle", 'font-weight="bold"')

tx, ty = 208, 88
text(tx, ty-3, "HOLE TABLE (from 0,0)", 3.2, extra='font-weight="bold"')
for i, row in enumerate([("Hole", "X", "Y", "Size")] + [(tag, f"{x:.2f}", f"{y:.2f}", f"&#216;2.4 thru, csk &#216;{CSK} x 90&#176;" if tag[0] == "A" else "&#216;2.5 thru") for tag, x, y in holes]):
    for dx, cell in zip((1, 12, 28, 42), row): text(tx+dx, ty+4+i*5, cell, 2.9)
    line(tx, ty+5.5+i*5, tx+78, ty+5.5+i*5, .1)
for i, note in enumerate((
        "MATERIAL: cold rolled steel, 2.0 mm. Flat part, no bends.",
        "NO THREADS: nothing is tapped and no inserts are pressed in.",
        "COUNTERSINKS: 4, all on the underside (the side drawn here).",
        f"  An M2 ISO 10642 screw head must sit flush or below; &#216;{CSK} +0.2/0 after coating.",
        "FINISH: black powder coat, both sides. Holes A must still pass an M2 screw.",
        "EDGES: deburr and break all sharp edges, 0.2 to 0.4 mm.",
        "TOLERANCES: cut profile and holes &#177;0.1 mm, everything else &#177;0.2 mm.",
        "Units: mm. If this drawing and Steel-plate.step disagree, ask before cutting.")):
    text(34, 158+i*5, note, 3.1)
out.append('<rect x="200" y="172" width="87" height="26" fill="none" stroke="#000" stroke-width=".35"/>')
text(203, 179, "Macropad 4x3: steel base plate", 4.2, extra='font-weight="bold"')
text(203, 185.5, "Steel-plate.pdf / .step / .dxf   Qty 1"); text(203, 191.5, "Scale 1.25:1 on A4, view from underneath")
out.append('<rect x="10" y="10" width="277" height="190" fill="none" stroke="#000" stroke-width=".5"/>')
html = ('<style>@page{size:297mm 210mm;margin:0}body{margin:0}svg{display:block;width:297mm;height:209.5mm;font-family:Arial}</style>'
        '<svg viewBox="0 0 297 209.5"><defs><marker id="a" viewBox="0 0 10 6" refX="10" refY="3" markerWidth="14" markerHeight="8" orient="auto-start-reverse">'
        '<path d="M0 0 10 3 0 6z"/></marker><pattern id="h" width="2" height="2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<line x1="0" y1="0" x2="0" y2="2" stroke="#000" stroke-width=".2"/></pattern></defs>' + "".join(out) + "</svg>")
page = Path(tempfile.mkdtemp())/"plate.html"; page.write_text(html, encoding="utf8")
target = Path("../production/option-steel-base/Steel-plate.pdf").resolve()
edge = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
subprocess.run([edge, "--headless", "--disable-gpu", f"--user-data-dir={page.parent/'profile'}", f"--print-to-pdf={target}", "--no-pdf-header-footer",
                page.as_uri()], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
