"""Order drawings for the sheet metal panels -> production/panels/*.pdf. Prints an SVG page with Microsoft Edge."""
import runpy, subprocess, tempfile
from pathlib import Path

m = runpy.run_path("make_enclosure.py")
mag = runpy.run_path("make_magnetic.py")
(x0, y0), (x1, y1) = m["outer"]
CSK = m["STEEL_CSK"]
ARROWS = 'marker-start="url(#a)" marker-end="url(#a)"'

COMMON = ["EDGES: deburr and break all sharp edges, 0.2 to 0.4 mm.",
          "TOLERANCES: cut profile and holes &#177;0.1 mm, everything else &#177;0.2 mm.",
          "Units: mm. If this drawing and the STEP file disagree, ask before cutting."]
MAGNETIC = "MATERIAL MUST BE MAGNETIC: no 304 stainless, no aluminium."

def sheet(name, title, t, inset, below, holes, windows, notes, notch=False, section=False):
    """holes: (tag, x, y, diameters, text). windows: (tag, x, y, w, h, text), lower-left corners. In case coordinates."""
    X0, Y0, X1, Y1 = x0+inset, y0+inset, x1-inset, y1-inset
    W, H, R, K = X1-X0, Y1-Y0, max(m["R"]-inset, .4), m["KNOB_R"]-inset
    u = (lambda x: X1-x) if below else (lambda x: x-X0)      # sheet X, from the left edge as drawn
    v = lambda y: y-Y0
    S, OX, OY = 1.25, 34, 36
    px = lambda x: OX + x*S
    py = lambda y: OY + (H-y)*S
    out = []
    line = lambda a, b, c, d, w=.18, extra="": out.append(f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="#000" stroke-width="{w}" {extra}/>')
    def text(x, y, s, size=3, anchor="start", extra=""):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" {extra}>{s}</text>')
    def hdim(a, b, frm, y, label):
        for x in (a, b): line(px(x), frm, px(x), y-1.5, .1)
        line(px(a), y, px(b), y, .13, ARROWS); text(px((a+b)/2), y-1, label, anchor="middle")
    to = lambda x, y: f"L{px(x):.3f} {py(y):.3f}"
    arc = lambda r, x, y: f"A{r*S} {r*S} 0 0 1 {px(x):.3f} {py(y):.3f}"
    left, right = (K, R) if below else (R, K)                 # bottom corners as drawn
    cutout = ""
    if notch:
        w, d = m["USB_W"], (13.0 if name == "Base-plate-magnetic" else m["INNER"])
        n = u(m["USB_X"])-w/2
        cutout = f"{to(n,H)} {to(n,H-d)} {to(n+w,H-d)} {to(n+w,H)} "
        hdim(0, n, py(H), OY-7, f"{n:.1f}"); hdim(n, n+w, py(H), OY-7, f"{w:.1f}")
        x = px(n+w)+9
        line(px(n+w), py(H-d), x+1.5, py(H-d), .1); line(x, py(H-d), x, py(H), .13, ARROWS); text(x+2, py(H-d)+.5, f"{d:.2f}")
    out.append(f'<path fill="#eef0f2" stroke="#000" stroke-width=".4" d="M{px(R)} {py(H)} {cutout}{to(W-R,H)} {arc(R,W,H-R)} {to(W,right)} {arc(right,W-right,0)} '
               f'{to(left,0)} {arc(left,0,left)} {to(0,H-R)} {arc(R,R,H)}Z"/>')
    hdim(0, W, py(H), OY-15 if notch else OY-7, f"{W:.1f}")
    for y in (0, H): line(px(0), py(y), OX-11.5, py(y), .1)
    line(OX-10, py(0), OX-10, py(H), .13, ARROWS)
    text(OX-11, py(H/2), f"{H:.1f}", anchor="middle", extra=f'transform="rotate(-90 {OX-11} {py(H/2):.2f})"')
    text(px(K*.3)-2 if below else px(W-K*.3)+2, py(K*.3)+3, f"R{K:.1f}", anchor="end" if below else "start")
    text(px(W)+1.5, py(H)-.5, f"3 x R{R:.1f}")
    line(px(0), py(0)+3, px(0), py(0)+9, .1); text(px(0)+1.5, py(0)+8, "0,0")
    rows = []
    for tag, x, y, w, h, label in windows:
        a = u(x+w) if below else u(x)
        out.append(f'<rect x="{px(a):.3f}" y="{py(v(y+h)):.3f}" width="{w*S}" height="{h*S}" fill="#fff" stroke="#000" stroke-width=".3"/>')
        if tag: text(px(a+w/2), py(v(y+h/2))+1.2, tag, 3.2, "middle", 'font-weight="bold"')
        if label: rows.append((tag, f"{a:.2f}", f"{v(y):.2f}", label))
    for tag, x, y, diameters, label in holes:
        a, b = u(x), v(y)
        for d in diameters: out.append(f'<circle cx="{px(a):.3f}" cy="{py(b):.3f}" r="{d/2*S}" fill="#fff" stroke="#000" stroke-width=".3"/>')
        line(px(a)-4.5, py(b), px(a)+4.5, py(b), .1); line(px(a), py(b)-4.5, px(a), py(b)+4.5, .1)
        text(px(a)+3.5, py(b)-2.5, tag, 3.4, extra='font-weight="bold"')
        rows.append((tag, f"{a:.2f}", f"{b:.2f}", label))
    text(px(W/2), py(0)+8, "SEEN FROM BELOW" + (" (countersink side)" if section else "") if below else "SEEN FROM ABOVE", 3.4, "middle", 'fill="#555"')

    ty = 40
    if section:             # through a countersunk hole, 6:1
        cx, cy, s = 236, 34, 6
        half, big, wide, d = 1.2*s, CSK/2*s, 5*s, (CSK-2.4)/2*s
        for g in (-1, 1):
            out.append(f'<path fill="url(#h)" stroke="#000" stroke-width=".35" d="M{cx+g*wide} {cy} L{cx+g*half} {cy} L{cx+g*half} {cy+t*s-d} L{cx+g*big} {cy+t*s} L{cx+g*wide} {cy+t*s}"/>')
        line(cx, cy-4, cx, cy+t*s+5, .1, 'stroke-dasharray="3 1 .6 1"')
        line(cx-half, cy-3, cx+half, cy-3, .13, ARROWS); text(cx, cy-5, "&#216;2.4 THRU", anchor="middle")
        line(cx-big, cy+t*s+4, cx+big, cy+t*s+4, .13, ARROWS); text(cx, cy+t*s+9, f"&#216;{CSK} x 90&#176; (underside)", anchor="middle")
        line(cx+wide+3, cy, cx+wide+3, cy+t*s, .13, ARROWS); text(cx+wide+5, cy+t*s/2+1, f"{t:.1f}")
        text(cx, cy-12, "HOLES A, SECTION 6:1", 3.2, "middle", 'font-weight="bold"')
        ty = 74
    text(206, ty-3, "CUTOUTS (from 0,0; rectangles: lower left corner)", 3, extra='font-weight="bold"')
    for i, row in enumerate([("", "X", "Y", "Size")] + rows):
        for dx, cell in zip((1, 12, 28, 42), row): text(206+dx, ty+4+i*5, cell, 2.9)
        line(206, ty+5.5+i*5, 285, ty+5.5+i*5, .1)
    notes = notes + COMMON
    for i, note in enumerate(notes): text(24, 197-(len(notes)-1-i)*4.8, note, 3.1)
    out.append('<rect x="200" y="172" width="87" height="28" fill="none" stroke="#000" stroke-width=".35"/>')
    text(203, 179, f"Macropad 4x3: {title}", 4, extra='font-weight="bold"')
    text(203, 185.5, f"{name}.step / .dxf / .pdf"); text(203, 191.5, f"{t:.1f} mm sheet. Qty 1. Scale 1.25:1 on A4")
    out.append('<rect x="10" y="10" width="277" height="190" fill="none" stroke="#000" stroke-width=".5"/>')
    html = ('<style>@page{size:297mm 210mm;margin:0}body{margin:0}svg{display:block;width:297mm;height:209.5mm;font-family:Arial}</style>'
            '<svg viewBox="0 0 297 209.5"><defs><marker id="a" viewBox="0 0 10 6" refX="10" refY="3" markerWidth="14" markerHeight="8" orient="auto-start-reverse">'
            '<path d="M0 0 10 3 0 6z"/></marker><pattern id="h" width="2" height="2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<line x1="0" y1="0" x2="0" y2="2" stroke="#000" stroke-width=".2"/></pattern></defs>' + "".join(out) + "</svg>")
    page = Path(tempfile.mkdtemp())/"plate.html"; page.write_text(html, encoding="utf8")
    target = Path(f"../production/panels/{name}.pdf").resolve()
    subprocess.run(["C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "--headless", "--disable-gpu", f"--user-data-dir={page.parent/'profile'}",
                    f"--print-to-pdf={target}", "--no-pdf-header-footer", page.as_uri()], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)

COAT = "FINISH: black powder coat, both sides."
buttons = [(f"B{i}", x, y, (2.5,), "&#216;2.5 thru") for i, (_, (x, y)) in enumerate(m["buttons"], 1)]
sheet("Base-plate", "base plate", m["FLOOR"], 0, True,
      [(f"A{i}", x, y, (CSK, 2.4), f"&#216;2.4 thru, csk &#216;{CSK} x 90&#176;") for i, (x, y) in enumerate(m["mounts"], 1)] + buttons, [],
      ["MATERIAL: cold rolled steel, 2.0 mm. Flat part, no bends.", "NO THREADS: nothing is tapped and no inserts are pressed in.",
       f"COUNTERSINKS: 4, on the underside. An M2 ISO 10642 head must sit flush or below; &#216;{CSK} +0.2/0 after coating.",
       COAT + " Holes A must still pass an M2 screw."], notch=True, section=True)
sheet("Base-plate-magnetic", "base plate, magnetic", m["FLOOR"], 0, True,
      buttons + [(f"C{i}", x, y, (2.0,), "&#216;2.0 thru") for i, (x, y) in enumerate(mag["pins"], 1)], [],
      ["MATERIAL: cold rolled steel, 2.0 mm. Flat part, no bends, no threads, no countersinks.", MAGNETIC, COAT], notch=True)
gx, gy, gw, gh = m["glass"]
kx, ky = m["knob"]
KEY = m["STEEL_KEY"]
keys = [(f"K{r*4+c+1}", 7.46+c*19.05-KEY/2, 50.92-r*19.05-KEY/2, KEY, KEY, None) for r in range(3) for c in range(4)]
keys[8] = keys[8][:5] + (f"{KEY} x {KEY}, 12 x at 19.05",)
slots = [("", 7.46+c*19.05-1.75, 50.92-r*19.05+8.23, 3.5, 1.5, None) for r in range(3) for c in range(4)]
slots[8] = ("",) + slots[8][1:5] + ("3.5 x 1.5, 12 x at 19.05",)
sheet("Top-plate", "top plate", m["PLATE"], m["PLATE_IN"], False, [],
      keys + slots + [("G", gx-gw/2, gy-gh/2, gw, gh, f"{gw:.2f} x {gh:.2f}"), ("E", kx-6.15, ky-6.15, 12.3, 12.3, "12.3 x 12.3")],
      ["MATERIAL: cold rolled steel, 1.5 mm. Flat part, no bends, no threads, no countersinks.", "FOR THE MAGNETIC EDITION it must be magnetic: no 304 stainless, no aluminium.",
       "SWITCH OPENINGS K: 13.9 to 14.1 mm square AFTER coating. The clips need 1.5 mm sheet: do not substitute 2 mm.", COAT])
