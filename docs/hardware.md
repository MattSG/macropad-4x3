# Hardware notes

[Schematic (PDF)](../production/Macropad-schematic.pdf)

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

## Case

Three parts clamped by the same four screws: base, translucent band, top. Lips on the base and top line up the band.

| Height from the underside | |
| --- | --- |
| 0–4.5 mm | Base wall (floor 2 mm) |
| 4.5–10 mm | Band. The edge LEDs are centred at 7 mm |
| 8–9.6 mm | PCB, on posts |
| 10–14.6 mm | Top (1.5 mm plate, the MX clip thickness) |

### Fasteners

| | Standard base | Steel base |
| --- | --- | --- |
| Screw | M2 x 10 button head, ISO 7380 | M2 x 12 countersunk, ISO 10642 |
| Thread | M2 x 0.4 | M2 x 0.4 |
| Head seat | 4.4 mm counterbore, 2.5 mm deep | 4.6 mm x 90° countersink |
| Thread in the insert | 2.85 mm (7 turns) | 2.35 mm (6 turns) |
| Room beyond the screw tip | 0.7 mm | 1.2 mm |

Screw length matters: a screw 1 mm longer than listed bottoms out on the standard base and marks the visible face.
Tighten by hand only.

### Fits and tolerances

| Feature | Design size | Notes |
| --- | --- | --- |
| Insert hole | 3.2 mm +0.1/0, 3.55 mm deep | For a 3.5 mm insert. Boss is 6 mm: 1.4 mm wall |
| Plastic above the insert hole | 1.4 mm | Do not push the insert deeper than flush |
| Screw clearance hole | 2.4 mm | In base, posts and steel plate |
| Lip to band | 0.15 mm per side | If the band is tight, sand its inside |
| Switch opening | 14.0 x 14.0 mm | Cherry's size. If your printer makes small holes, scale compensation matters here |
| OLED window | 27.52 x 42.34 mm | Glass + 0.15 mm per side, glass about 1.5 mm thick |
| USB-C opening | 13 x 7.2 mm | Fits a plug body up to 12.35 x 6.5 mm |
| BOOT and RESET holes | 2 mm (2.5 mm in steel) | Paperclip |

Print the top first and test an insert, a switch and the glass before printing the rest.

## Checked

- KiCad: 0 ERC, 0 DRC, 0 unconnected, 0 schematic mismatches
- Case: parts, board and hardware checked for collisions in CAD, except the final steel plate
- Firmware: QMK lint clean, both builds compile, screens and menu run in the emulator

**Only a prototype can check:** print fit, OLED glass height, real USB current, brightness and evenness of the edge band.

## Regenerate

```sh
cd case && python make_assembly.py      # writes the SolidCraft scripts (also runs make_enclosure.py)
python make_enclosure.py && python make_steel_drawing.py   # case scripts, steel plate drawing
cd .. && python docs/make_images.py     # images in docs/images
```

## Datasheets

[RP2040-Zero](https://www.waveshare.com/wiki/RP2040-Zero) ·
[SK6812MINI-012](https://jlcpcb.com/partdetail/SK6812mini-012/C2886570) ·
[SK6812SIDE-A-S](https://www.lcsc.com/product-detail/C5378737.html) ·
[SN74AHCT1G125](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf) ·
[EC11E15244G1](https://tech.alpsalpine.com/e/products/detail/EC11E15244G1/) ·
[1.54" OLED module](https://www.waveshare.com/wiki/1.54inch_OLED_Module) ·
[JLCPCB rules](https://jlcpcb.com/capabilities/Capabilities?type=1)

Switch 3D model: [kiswitch](https://github.com/kiswitch/kiswitch).
