"""Generate the Rev 6 placement study from the Rev 5 donor. KiCad 10 Python."""
import sys
import pcbnew as p
from pathlib import Path
root=Path(__file__).resolve().parent
import re
target=root/'Macropad-4x4.kicad_pcb'
if target.exists() and '--replace-placement' not in sys.argv:
    raise SystemExit('Refusing to overwrite the layout. Use --replace-placement only to reset to the unrouted study.')
src=(root/'Macropad.kicad_pcb').read_text(encoding='utf8')
target.write_text(re.sub(r'(?ms)^\t\((segment|arc|via|zone|gr_\w+(?!\w))\n.*?^\t\)\n',lambda m:m.group() if '"Edge.Cuts"' in m.group() else '',src),encoding='utf8')
import uuid
s=target.read_text(encoding='utf8')
for fp in re.findall(r'(?ms)^\t\(footprint .*?^\t\)\n',s):
    match=re.search(r'property "Reference" "(SW|D|C|LED)(9|10|11|12)"',fp)
    if not match:continue
    prefix,num=match.groups()
    new=prefix+str(int(num)+dict(SW=4,D=4,C=46,LED=22)[prefix])
    copy=re.sub(r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}',lambda m:str(uuid.uuid4()),fp)
    copy=copy.replace('"'+prefix+num+'"','"'+new+'"')
    s=s[:s.rindex(')')]+copy+')\n'
target.write_text(s,encoding='utf8')
b=p.LoadBoard(str(target))
assert not list(b.GetTracks()) and not list(b.Zones())
parts={f.GetReference():f for f in b.GetFootprints()}

def move(obj,dy):
    obj.Move(p.VECTOR2I_MM(0,dy))
half=9.525
for d in list(b.GetDrawings()):
    if isinstance(d,p.PCB_TEXT):
        text=d.GetText()
        if text.startswith("MACROPAD"):
            d.SetText("MACROPAD 4x4  rev 6")
            move(d,half)
        elif text.startswith("Wake me"):
            move(d,half)
        elif re.fullmatch(r"K[0-9]+",text):
            move(d,-half)
            if int(text[1:])>=9:
                label=p.PCB_TEXT(b)
                label.SetText("K"+str(int(text[1:])+4))
                label.SetLayer(d.GetLayer())
                label.SetPosition(d.GetPosition()+p.VECTOR2I_MM(0,19.05))
                label.SetTextSize(d.GetTextSize())
                label.SetTextThickness(d.GetTextThickness())
                b.Add(label)
    if d.GetLayer()!=p.Edge_Cuts:
        continue
    elif abs(p.ToMM(d.GetEnd().y-d.GetStart().y))>30:
        for pt,setter in [(d.GetStart(),d.SetStart),(d.GetEnd(),d.SetEnd)]:
            setter(pt+p.VECTOR2I_MM(0,half if p.ToMM(pt.y)>60 else -half))
    else:
        move(d,half if p.ToMM(d.GetStart().y)>60 else -half)
for ref,f in parts.items():
    if ref in ('ENC1','J1'):continue
    lower=ref in [pfx+str(base+i) for pfx,base in [("SW",13),("D",13),("C",55),("LED",31)] for i in range(4)] or ref in ('H3','H4') or ref in ['LED'+str(i) for i in range(16,26)] or ref in ['C'+str(i) for i in range(18,28)]
    move(f,half if lower else -half)
for ref in ("LED16","C18"):move(parts[ref],-6)
def wire(ref,num,net):
    n=b.FindNet('/'+net)
    if not n:
        n=p.NETINFO_ITEM(b,'/'+net)
        b.Add(n)
    for pad in parts[ref].Pads():
        if pad.GetNumber()==str(num):pad.SetNet(n)
for i in range(4):
    wire('SW'+str(13+i),2,'KEY'+str(13+i))
    wire('D'+str(13+i),2,'KEY'+str(13+i))
    wire('D'+str(13+i),1,'ROW3')
    wire('LED'+str(31+i),1,'RGB'+str(12 if i==0 else 30+i))
    wire('LED'+str(31+i),3,'RGB'+str(31+i))
wire('LED13',1,'RGB34')
wire('U1',18,'ROW3')  # GP15
p.SaveBoard(str(root/'Macropad-4x4.kicad_pcb'),b)
