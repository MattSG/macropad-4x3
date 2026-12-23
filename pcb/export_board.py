"""Run with KiCad 10 Python. Generate rev 6 fab and small-part PCBA files."""
import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import pcbnew as p

src = Path(__file__).resolve().with_name("Macropad-4x4.kicad_pcb")
out = src.parents[1] / "production" / "board"
cli = Path(sys.executable).with_name("kicad-cli.exe")
def run(*args):
    subprocess.run([cli, *args], check=True)

def write(path, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        csv.writer(f).writerows(rows)

def pack(path, files):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(files):
            z.write(f, f.name)

def export(tmp):
    fab = tmp / "fab"
    fab.mkdir()
    layers = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"
    run("pcb","export","gerbers","-l",layers,"-o",str(fab)+"/",src)
    run("pcb","export","drill","--excellon-separate-th","-o",str(fab)+"/",src)
    assert len(list(fab.iterdir())) == 14
    pack(out/"Macropad-gerbers.zip", fab.iterdir())
    run("sch","export","pdf","-o",out/"Macropad-schematic.pdf",src.with_suffix(".kicad_sch"))
    run("pcb","export","pos","--format","csv","--units","mm","-o",tmp/"pos.csv",src)
    with (tmp/"pos.csv").open() as f:
        positions = {r["Ref"]:r for r in csv.DictReader(f)}
    # Both packs populate the same copper. Keys-only must be a complete prefix.
    layout = p.LoadBoard(str(src))
    previous=0
    for i in [*range(1,13), *range(31,35), *range(13,31)]:
        led = layout.FindFootprintByReference(f"LED{i}")
        nets = {pad.GetNetname() for pad in led.Pads()}
        assert f"/RGB{previous}" in nets and (i == 30 or f"/RGB{i}" in nets), (i,nets)
        previous=i
    for edition, edge in [("keys",False),("edge",True)]:
        folder = out / ("pcba-" + edition)
        folder.mkdir(exist_ok=True)
        board = p.LoadBoard(str(src))
        refs = set()
        for fp in board.GetFootprints():
            ref = fp.GetReference()
            # Sockets and optional module pull-ups are hand-fitted.
            fit = ref.startswith(("C","D","LED","R","F")) or ref.startswith(("U","Q","Y")) or ref in ("S1","S2","J2")
            fit &= ref not in ("R2","R3")
            if not edge:
                fit &= ref not in {f"LED{i}" for i in range(13,31)} | {f"C{i}" for i in range(15,33)}
            if fit:
                refs.add(ref)
            else:
                for pad in fp.Pads():
                    layerset = pad.GetLayerSet()
                    for layer in (p.F_Paste,p.B_Paste):
                        layerset.RemoveLayer(layer)
                    pad.SetLayerSet(layerset)
        assert len(refs) == (139 if edge else 103),len(refs)
        cpl = [["Designator","Mid X","Mid Y","Layer","Rotation"]]
        groups = {}
        for ref in sorted(refs):
            r=positions[ref]
            cpl.append([ref,r["PosX"],r["PosY"],r["Side"].capitalize(),r["Rot"]])
            key = (r["Val"],r["Package"])
            groups.setdefault(key,[]).append(ref)
        bom = [["Comment","Designator","Footprint","LCSC Part #"]]
        for (val,package),names in groups.items():
            code = {
                "SK6812MINI-012":"C2886570", "SK6812SIDE-A-S":"C5378737",
                "330u 10V polymer":"C347552", "100n":"C1525" if "0402" in package else "C14663", "47u 10V":"C96123", "1u 10V":"C15849",
                "1N4148W":"C81598", "1.5A PTC":"C70165",
                "RP2040":"C2040", "W25Q16JVSSIQ":"C131025", "AP2112K-3.3":"C51118",
                "TYPE-C-31-M-12":"C165948", "USBLC6-2SC6":"C7519", "2N7002":"C350313",
                "PTS810":"C116501", "12MHz CL10pF":"C20625731",
                "27R":"C25100", "1k":"C11702", "10k":"C25744", "5.1k 1%":"C25905",
                "33k 1%":"C25779", "56k 1%":"C25796", "15p":"C88877", "1u":"C52923",
                "330R":"C23138", "100k 1%":"C25803", "47k":"C25792" if "0402" in package else "C25819",
                "SN74AHCT1G125DBVR":"C7484", "TPS2553DBVR":"C55266",
            }[val]
            bom.append([val,",".join(names),package,code])
        write(folder/"BOM.csv",bom)
        write(folder/"CPL.csv",cpl)
        d = tmp / edition
        d.mkdir()
        stage = tmp / (edition+".kicad_pcb")
        p.SaveBoard(str(stage),board)
        run("pcb","export","gerbers","-l","F.Paste,B.Paste,Edge.Cuts","-o",str(d)+"/",stage)
        pack(folder/"stencil.zip",d.iterdir())

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        export(Path(temp))
