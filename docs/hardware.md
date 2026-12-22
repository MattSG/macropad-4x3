# Hardware notes

[Schematic (PDF)](../production/board/Macropad-schematic.pdf)

## Pins

| Function | GPIO |
| --- | --- |
| Columns 1–4 | GP0–GP3 |
| Rows 1–3 | GP15, GP14, GP26 |
| OLED SDA / SCL / RST | GP4 / GP5 / GP28 |
| Encoder A / B / push | GP6 / GP7 / GP8 |
| RGB data | GP27 |

## Circuit

- **RGB:** GP27 → SN74AHCT1G125 (3.3 V to 5 V) → 330 Ω → 12 key LEDs → 18 edge LEDs, one chain. 100 nF at each LED, 4.7 µF at the supply, 0.5 A
  resettable fuse. The firmware caps brightness at 80/255, about 0.34 A for all 30 at full white (estimate).
- **OLED:** SSD1309 on I²C at address 0x3C, 400 kHz.
- **Encoder:** the push switch is read as an ordinary key.
- **Switches:** Kailh PG1511 sockets on the underside, land pattern from Kailh's KH-PS2110-07 datasheet. The pin holes are plated
  (3.05 mm) and tied to the socket pads, which anchors the pads and carries tracks through the board.

## Layers

Hand-placed routing. Clearances and drills follow JLCPCB's standard 4-layer rules ([`Macropad.kicad_dru`](../pcb/Macropad.kicad_dru)),
with no vias in component pads. The edge LEDs' data lane is the copper nearest the board edge; it runs about
0.4 mm in. JLCPCB needs 0.3 mm for a routed edge, and the design rules enforce that.

| 1: signals + ground fill | 2: solid ground |
| --- | --- |
| ![](images/layer-1-top.svg) | ![](images/layer-2-gnd.svg) |
| **3: 5 V for the LEDs** | **4: signals + ground fill** |
| ![](images/layer-3-5v.svg) | ![](images/layer-4-bottom.svg) |

Traces cut the ground fill on the outer layers into islands. On a 2-layer board that would be bad practice. Here layer 2 is an unbroken
ground plane, so return current flows directly under each trace, and vias tie the islands down to that plane.

## Cases

All three editions are 124.5 x 79.6 x 14.6 mm without feet, and hold the board at the same height: PCB from 8 to 9.6 mm, 1.5 mm plate
from 13.1 to 14.6 mm.

| Height from the underside | Edition 1 | Edition 2 | Edition 3 |
| --- | --- | --- | --- |
| 0–2 mm | Floor | Floor | Steel base plate |
| 2–4.5 mm | Body | Base wall | Ring |
| 4.5–10 mm | Body | Light band | Ring |
| 10–14.6 mm | Top | Top | Ring, with the steel top plate inside it |

The edge LEDs are centred at about 7 mm.

### Fasteners (editions 1 and 2)

| | Printed base | Metal base |
| --- | --- | --- |
| Screw | M2 x 10 button head, ISO 7380 | M2 x 12 countersunk, ISO 10642 |
| Thread | M2 x 0.4 | M2 x 0.4 |
| Head seat | 4.4 mm counterbore, 2.5 mm deep | 4.6 mm x 90° countersink |
| Thread in the insert | 2.85 mm (7 turns) | 2.35 mm (6 turns) |
| Room beyond the screw tip | 0.7 mm | 1.2 mm |

Screw length matters: a screw 1 mm longer than listed bottoms out on the printed base and marks the visible face.
Tighten by hand only.

### Fits and tolerances

| Feature | Design size | Notes |
| --- | --- | --- |
| Insert hole | 3.2 mm +0.1/0, 3.55 mm deep | For a 3.5 mm insert. Boss is 6 mm: 1.4 mm wall |
| Plastic above the insert hole | 1.4 mm | Do not push the insert deeper than flush |
| Screw clearance hole | 2.4 mm | In base, posts and metal base |
| Lip to band | 0.15 mm per side | If the band is tight, sand its inside |
| Switch opening | 14.0 x 14.0 mm (14.1 in steel, before coating) | Cherry's size. If your printer makes small holes, scale compensation matters here |
| OLED window | 27.52 x 42.34 mm | Glass + 0.15 mm per side, glass about 1.5 mm thick |
| USB-C opening | 13 x 7.2 mm (13 x 6.5 above the base plate in edition 3) | Fits a plug body up to 12.35 x 6.5 mm |
| Metal top plate in its recess | 0.15 mm per side (0.3 mm in edition 3) | |
| Magnet pocket | 10.15 x 3.15 x 2.1 mm | For a 10 x 3 x 2 mm magnet, glued |
| Top plate travel, edition 3 | 0.5 mm | Then it stops on the magnet posts |
| BOOT and RESET holes | 2 mm (2.5 mm in steel) | Paperclip |

Print the top first and test an insert, a switch and the glass before printing the rest.

## Checked

- KiCad: 0 ERC, 0 DRC, 0 unconnected, 0 schematic mismatches
- Cases: all three editions and the metal panels checked for collisions against the board in CAD
- Firmware: QMK lint clean, both builds compile, screens and menu run in the emulator

**Only a prototype can check:** print fit, OLED glass height, real USB current, brightness and evenness of the edge band.

## Regenerate

```sh
cd case
python make_assembly.py && python make_magnetic.py && python make_enclosure.py   # writes the SolidCraft scripts (.json)
solidcraft-cli run Glow.json --save Glow.sc     # likewise GlowPrints, Standard, BasePlate, TopPlate, Panels, PanelPrints,
                                                # Magnetic, MagneticBase, Assembled, MagneticAssembled; exports go to production/
python make_panel_drawings.py                   # order drawings
cd ../pcb && "C:/Program Files/KiCad/10.0/bin/python.exe" make_top_plate.py      # circuit-board top plate
cd .. && python docs/make_images.py             # images in docs/images (needs Pillow)
```

## Datasheets

[RP2040-Zero](https://www.waveshare.com/wiki/RP2040-Zero) ·
[SK6812MINI-012](https://jlcpcb.com/partdetail/SK6812mini-012/C2886570) ·
[SK6812SIDE-A-S](https://www.lcsc.com/product-detail/C5378737.html) ·
[SN74AHCT1G125](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf) ·
[Kailh PG1511 socket](https://atta.szlcsc.com/upload/public/pdf/source/20221101/4EDD6C60B6ADE24F38491FFDD9B635E1.pdf) ·
[EC11E15244G1](https://tech.alpsalpine.com/e/products/detail/EC11E15244G1/) ·
[1.54" OLED module](https://www.waveshare.com/wiki/1.54inch_OLED_Module) ·
[JLCPCB rules](https://jlcpcb.com/capabilities/Capabilities?type=1)

Switch 3D model: [kiswitch](https://github.com/kiswitch/kiswitch).
