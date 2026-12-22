# Hardware notes

[Schematic (PDF)](../production/board/Macropad-schematic.pdf)

## Pins

| Function | GPIO |
| --- | --- |
| Columns 1–4 | GP21, GP20, GP19, GP18 |
| Rows 1–3 | GP17, GP16, GP22 |
| OLED SDA / SCL / RST | GP4 / GP5 / GP28 |
| Encoder A / B / push | GP6 / GP7 / GP8 |
| RGB data | GP24 |
| Active-high LED rail enable | GP2 |
| Current selection Q1 / Q2 | GP0 / GP1 |
| CC1 / CC2 sense | GP26 / GP27 |

## Circuit

- **RGB:** GP24 → SN74AHCT1G125 (3.3 V to 5 V) → 330 Ω → 12 key LEDs → 18 edge LEDs, one chain. 100 nF at each LED, 47 µF ceramic and two 330 µF polymer capacitors at U3 output. F1 and the TPS2553 protect the LED branch. [Power calculations and tests](power.md).
- **OLED:** SSD1309 on I²C at address 0x3C, 400 kHz.
- **Encoder:** the push switch is read as an ordinary key.
- **Switches:** Kailh PG1511 sockets on the underside, land pattern from Kailh's KH-PS2110-07 datasheet. The pin holes are plated
  (3.05 mm) and tied to the socket pads, which anchors the pads and carries tracks through the board.

## Layers

Manual USB and power routing with grid-assisted signal routing. Clearances and drills follow JLCPCB's standard 4-layer rules ([`Macropad.kicad_dru`](../pcb/Macropad.kicad_dru)),
with no vias in component pads. The edge LEDs' data lane is the copper nearest the board edge; it runs about
0.4 mm in. JLCPCB needs 0.3 mm for a routed edge, and the design rules enforce that.

| 1: signals + ground fill | 2: switched LED power |
| --- | --- |
| ![](images/layer-1-top.svg) | ![](images/layer-2-5v.svg) |
| **3: ground** | **4: signals + ground fill** |
| ![](images/layer-3-gnd.svg) | ![](images/layer-4-bottom.svg) |

In2 is the ground reference for USB and the controller on the bottom. In1 carries switched LED power around a dedicated 1.1 V core pour under U1. Local bypass capacitors couple that plane to ground at high frequency. Vias stitch the ground pours. U1 and J1 have direct ground connections. Preheat the board when soldering the J1 ground wire.

### Ground return paths

The Rev 5 routing update adds 23 ground stitches to the outer pours. In2 uses 0.20 mm clearance and 0.15 mm minimum copper width. Seven vias near U1 moved to separate overlapping clearances. After refilling, In2 has one connected polygon. The outer ground fills gained about 217 mm² combined against the first Rev 5 layout. These are KiCad fill areas before subtracting drills.

Some nearby holes share a clearance opening, particularly under U1 and at the MX socket holes. Keep the isolation around signal vias and the mechanical holes. Recheck return paths when moving these parts.

## Cases

Both mounts are 124.5 × 79.6 × 14.6 mm without feet. The same 1.6 mm board sits at z = 8–9.6 mm. The switch plate spans 13.1–14.6 mm. The edge LEDs sit at about 7 mm.

| Part | Printed mount | Magnetic mount |
| --- | --- | --- |
| Floor | 2 mm printed | 2 mm steel |
| Sidewall | Integral with the floor or a separate 12.6 mm diffuser | 12.6 mm ring with magnet pockets |
| Inset top | Printed, seated on ten supports | Steel on nine foam pads |

### Printed mount fasteners

Use four M2 × 10 mm ISO 7380 button heads with M2 × 0.4 inserts. A 4.4 mm diameter counterbore seats each head 2.5 mm deep. Nominal engagement is 2.85 mm (seven turns), leaving 0.7 mm beyond the screw tip. A longer screw can damage the face. Tighten by hand.

### Fits and tolerances

| Feature | Design size | Notes |
| --- | --- | --- |
| Insert hole | 3.2 mm +0.1/0, 3.55 mm deep | For a 3.5 mm insert. Boss is 6 mm: 1.4 mm wall |
| Plastic above the insert hole | 1.4 mm | Do not push the insert deeper than flush |
| Screw clearance hole | 2.4 mm | In printed base and posts |
| Printed plate to wall | 0.30 mm per side | Dry fit before assembly |
| Glow locating pins | Ø2 × 1.7 mm into Ø2.5 × 2.1 mm | Remove first-layer flare at the holes |
| Switch opening | 14.0 x 14.0 mm (14.1 in steel, before coating) | Cherry's size. If your printer makes small holes, scale compensation matters here |
| OLED window | 27.52 x 42.34 mm | Glass + 0.15 mm per side, glass about 1.5 mm thick |
| USB-C opening | 13 mm wide, open from z = 2 to 9.95 mm (10.2 mm on Magnetic) | Fits a plug body up to 12.35 x 6.5 mm |
| Metal top plate in its recess | 0.30 mm per side | |
| Magnet pocket | 10.15 x 3.15 x 2.1 mm | For a 10 x 3 x 2 mm magnet, glued |
| Top plate travel, Magnetic | 0.5 mm | Then it stops on the magnet posts |
| BOOT and RESET holes | 2 mm (2.5 mm in steel) | Paperclip |

Print the top first and test an insert, a switch and the glass before printing the rest.

## Display fit

The plate traps the 37.5 × 43 mm OLED board against three 2.4 mm foam strips, compressed about 21%. Allow 1.6 mm for the module PCB and 1.5 mm for the glass. The 1.9 mm gap below the display has space for the harness with the connector removed.

The travel fixture tests a 1.35 mm rear-component allowance over an 18.6 × 24 mm central region and a 5 × 11.8 × 1.15 mm wire channel near J1. These are clearance gauges. Measure the actual rear assembly, solder tails, leads and insulation, including features outside those regions. Never force the glass into place.

The modelled MX housing has about 0.71 mm clearance to the LED. Test one switch from each intended family, both locating pegs and the full stroke. Inspect the solder fillets at SW4 and S2. Set the knob 3 mm above the face with an 8.5 mm diameter recess at least 5 mm deep. Travel checks use 0.8 mm of encoder motion and 0.5 mm of gasket travel.

## Tolerance checks for Rev 5

The 12 modelled switch-to-LED minimum distances are all 0.706 mm. A combined 0.4 mm encroachment from placement and housing variation would leave 0.306 mm. This is a fit criterion for a sample, not a universal MX tolerance. At full gasket stroke the two 4.3 mm capacitor envelopes leave 1.115 mm to the steel before any extra allowance. The selected Panasonic bodies are 3.8 mm tall.

The OLED rear and harness gauges also clear with 0.30 mm extra intrusion toward the PCB. That covers a scenario with 0.20 mm less gap and 0.10 mm taller features **inside the specified footprints only**. Foam stock of 2.3–2.5 mm and a measured gap of 1.7–2.1 mm imply 8.7–32% compression. Actual preload depends on the foam. Dry-fit before soldering the leads. Check the module stays seated when inverted, the PCB stays flat and the glass carries no clamp load.

## Checked

- KiCad: 0 ERC, 0 DRC, 0 unconnected, 0 schematic mismatches
- Cases: both printed configurations checked against the fully populated board. Each shows 24 switch clip contacts and four heat-set insert overlaps. Magnetic shows the same clip contacts. No other intersections in these fixtures. The full-stroke and expanded OLED clearance gauges both report zero intersections.
- Firmware: both builds compiled. Both UF2 driver tables point to the current limiter. Host tests exercise 130,000 frames.

**Only a prototype can check:** print fit, OLED glass height, real USB current, brightness and evenness of the edge band.

## Regenerate

```sh
kicad-cli pcb export step --force --user-origin 30x97mm -o case/Macropad-assembly.step pcb/Macropad.kicad_pcb
"C:/Program Files/KiCad/10.0/bin/python.exe" pcb/export_board.py
cd case
python make_assembly.py && python make_magnetic.py && python make_enclosure.py   # writes the SolidCraft scripts (.json)
solidcraft-cli run Glow.json --save Glow.sc     # likewise GlowPrints, Opaque, TopPlate,
                                                # Magnetic, MagneticBase, Assembled, MagneticAssembled; exports go to production/
python check_fit.py  # run CheckOpaque, CheckGlow, CheckTravel and CheckTolerance JSON with --results
python make_panel_drawings.py                   # order drawings
cd .. && python docs/make_images.py             # images in docs/images (needs Pillow)
```

## Datasheets

[RP2040 hardware guide](https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf) ·
[SK6812MINI-012](https://jlcpcb.com/partdetail/SK6812mini-012/C2886570) ·
[SK6812SIDE-A-S](https://www.lcsc.com/product-detail/C5378737.html) ·
[SN74AHCT1G125](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf) ·
[Kailh PG1511 socket](https://atta.szlcsc.com/upload/public/pdf/source/20221101/4EDD6C60B6ADE24F38491FFDD9B635E1.pdf) ·
[EC11E15244G1](https://tech.alpsalpine.com/e/products/detail/EC11E15244G1/) ·
[1.54" OLED module](https://www.waveshare.com/wiki/1.54inch_OLED_Module) ·
[JLCPCB rules](https://jlcpcb.com/capabilities/Capabilities?type=1)

Switch 3D model: [kiswitch](https://github.com/kiswitch/kiswitch).
