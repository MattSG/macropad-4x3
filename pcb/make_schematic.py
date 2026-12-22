from pathlib import Path
from uuid import uuid4
import json
import pcbnew as p

board = p.LoadBoard("Macropad-4x4.kicad_pcb")
q = json.dumps
root = str(uuid4())
definitions = []
items = []

def effects(size=1.27, extra=""):
    return f"(effects (font (size {size} {size})) {extra})"

def prop(name,value,x,y,extra=""):
    return f"(property {q(name)} {q(value)} (at {x} {y} 0) {effects(extra=extra)})"

def text(message,x,y):
    items.append(f'(text {q(message)} (at {x} {y} 0) {effects(1.8,"(justify left)")} (uuid {uuid4()}))')

def symbol(fp, x, y):
    ref, value = fp.GetReference(), fp.GetValue()
    in_bom = "no" if ref.startswith(("H","TP")) else "yes"
    pin_map = {}
    for pad in fp.Pads():
        if pad.GetNumber() and pad.GetNumber() != "MP":
            pin_map[pad.GetNumber()] = "" if pad.GetNetname().startswith("unconnected-") else pad.GetNetname().lstrip("/")
    pins = sorted(pin_map, key=lambda number: (not number.isdigit(), int(number) if number.isdigit() else number))
    footprint = f"{fp.GetFPID().GetLibNickname()}:{fp.GetFPID().GetLibItemName()}"
    name = f"Macropad:{ref}"
    half = 6.35
    left_count = (len(pins)+1)//2
    extent = max(2.54, 1.27*left_count)
    shape = f'(rectangle (start {-half} {extent}) (end {half} {-extent}) (stroke (width 0.254) (type default)) (fill (type background)))'
    local_pins = []
    instances = []
    uid = str(uuid4())
    fp.SetPath(p.KIID_PATH(f"/{root}/{uid}"))
    for i,pin in enumerate(pins):
        left = i < left_count
        row = i if left else i-left_count
        yy = extent-1.27-row*2.54
        px = -8.89 if left else 8.89
        angle = 0 if left else 180
        signal = pin_map[pin]
        local_pins.append(f'(pin passive line (at {px} {yy} {angle}) (length 2.54) (name "~" {effects()}) (number {q(pin)} {effects(0.9)}))')
        instances.append(f'(pin {q(pin)} (uuid {uuid4()}))')
        xx = x+px
        sy = y-yy
        if signal:
            ex = xx-5.08 if left else xx+5.08
            label_angle = 180 if left else 0
            justify = "right" if left else "left"
            items.append(f'(wire (pts (xy {xx} {sy}) (xy {ex} {sy})) (stroke (width 0) (type default)) (uuid {uuid4()}))')
            items.append(f'(label {q(signal)} (at {ex} {sy} {label_angle}) {effects(1.02,f"(justify {justify} bottom)")} (uuid {uuid4()}))')
        else:
            items.append(f'(no_connect (at {xx} {sy}) (uuid {uuid4()}))')
    reference = ''.join(c for c in ref if not c.isdigit())
    properties = prop("Reference",reference,0,extent+2.54)+prop("Value",value,0,-extent-2.54)+prop("Footprint",footprint,0,0,"(hide yes)")
    definitions.append(f'(symbol {q(name)} (pin_names (offset 0.5) hide) (in_bom {in_bom}) (on_board yes) {properties} (symbol "{ref}_0_1" {shape}) (symbol "{ref}_1_1" {" ".join(local_pins)}))')
    placement = prop("Reference",ref,x,y-extent-2.54)+prop("Value",value,x,y+extent+2.54)+prop("Footprint",footprint,x,y,"(hide yes)")
    items.append(f'(symbol (lib_id {q(name)}) (at {x} {y} 0) (unit 1) (in_bom {in_bom}) (on_board yes) (dnp no) (uuid {uid}) {placement} {" ".join(instances)} (instances (project "Macropad-4x4" (path "/{root}" (reference "{ref}") (unit 1)))))')

by_ref = {fp.GetReference():fp for fp in board.GetFootprints()}
for row in range(4):
    for column in range(4):
        i=row*4+column+1
        bx, by=15.24+column*142.24,17.78+row*76.2
        if row==3: bx,by=599.44+column*142.24,17.78
        text(f"Key {i:02}   /   row {row+1} column {column+1}",bx,by)
        for ref, dx, dy in [(f"SW{i}",33.02,16.51),(f"D{i}",99.06,16.51),
                            (f"LED{i if i<=12 else i+18}",33.02,45.72),(f"C{i if i<=12 else i+42}",99.06,45.72)]:
            symbol(by_ref[ref],bx+dx,by+dy)
text("USB-C controller / OLED / volume",15.24,251.46)
text("RGB level shift and supply protection",269.24,251.46)
for ref,x,y in [("U1",55.88,294.64),("J1",132.08,275.59),("ENC1",205.74,275.59),
                ("U2",304.8,275.59),("R1",378.46,275.59),("R2",378.46,307.34),("R3",378.46,339.09),("F1",452.12,275.59),
                ("C13",452.12,307.34),("C14",304.8,307.34),
                ("U3",551.18,275.59),("C33",551.18,307.34),("R4",632.46,275.59),("R5",632.46,307.34),
                ("C34",718.82,275.59),("C35",718.82,307.34)]:
    symbol(by_ref[ref],x,y)
text("GP2 enables U3 after USB configuration. GP0 and GP1 select parallel ILIM resistors. FAULT is open drain, unused.", 269.24, 364.49)
for i in range(1,5):
    symbol(by_ref[f"H{i}"],50.8*i,355.6)
text("Edge lights: side-firing LEDs on the underside, chained on from LED34",15.24,383.54)
for i in range(18):
    x, y = 48.26+(i%9)*88.9, 408.94+(i//9)*50.8
    symbol(by_ref[f"LED{13+i}"],x,y)
    symbol(by_ref[f"C{15+i}"],x,y+22.86)

text("Direct controller support / USB-C / current selection",15.24,510.54)
extra = ["J2","U4","U5","U6","U7","Y1","S1","S2","Q1","Q2","TP1","TP2","TP3"] + [f"R{i}" for i in range(6,20)] + [f"C{i}" for i in range(36,55)]
for i, ref in enumerate(extra):
    symbol(by_ref[ref],50.8+(i%10)*88.9,541.02+(i//10)*48.26)
top=f'(kicad_sch (version 20250114) (generator "eeschema") (uuid {root}) (paper "A0") (title_block (title "4x4 RGB USB-C Macropad"))'
Path("Macropad-4x4.kicad_sch").write_text(top+'\n(lib_symbols\n'+'\n'.join(definitions)+')\n'+'\n'.join(items)+'\n(sheet_instances (path "/" (page "1")))\n)\n',encoding="utf-8")
library = [definition.replace('"Macropad:', '"', 1) for definition in definitions]
Path("Macropad.kicad_sym").write_text(
    '(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor")\n'
    + '\n'.join(library) + '\n)\n', encoding="utf-8"
)
Path("sym-lib-table").write_text(
    '(sym_lib_table (version 7) (lib (name "Macropad")(type "KiCad")'
    '(uri "${KIPRJMOD}/Macropad.kicad_sym")(options "")(descr "Macropad symbols")))\n'
)
for name, signal in list(board.GetNetsByName().items()):
    name = str(name)
    if name and not name.startswith(("/", "unconnected-")):
        signal.SetNetname("/" + name)
for ref, pin in [(r,a.GetNumber()) for r,f in by_ref.items() for a in f.Pads() if a.GetNumber() and a.GetNumber()!="MP" and not a.GetNetname()]:
    name = f"unconnected-({ref}-Pad{pin})"
    signal = board.FindNet(name)
    if signal is None:
        signal = p.NETINFO_ITEM(board,name)
        board.Add(signal)
    for pad in by_ref[ref].Pads():
        if pad.GetNumber() == pin:
            pad.SetNet(signal)
p.SaveBoard("Macropad-4x4.kicad_pcb",board)
