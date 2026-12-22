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

The [project rules](../pcb/Macropad.kicad_pro) enforce 0.40 mm copper-to-edge clearance and 0.15 mm minimum connection width. Default routing clearance is 0.20 mm with a 0.15 mm global floor for dense footprints. The [custom rules](../pcb/Macropad.kicad_dru) keep tracks and vias 0.70 mm from the edge and cover annular rings, drilled holes, the fused trunk, LED feeds and USB width and vias. KiCad does not apply pad-to-via rules within one net, so [`check_geometry.py`](../pcb/check_geometry.py) checks drill clearance on every solder pad except U1’s exposed ground pad. It also enforces 0.72 mm track and 0.80 mm via margins to the routed edge.

| 1: signals + ground fill | 2: LED power, 1.1 V and local ground |
| --- | --- |
| ![](images/layer-1-top.svg) | ![](images/layer-2-5v.svg) |
| **3: ground** | **4: signals + ground fill** |
| ![](images/layer-3-gnd.svg) | ![](images/layer-4-bottom.svg) |

### Ground return paths

In2 is one ground polygon. It stays connected after a geometric 0.10 mm inward offset. The outer ground pours are divided by routing and connected through ground vias. In1 has three separate connected pours. A 92.4 mm² ground area beneath the front-side flash and oscillator traces keeps them clear of the split between the LED and 1.1 V supplies.

USB data stays on B.Cu at 0.18 mm width without vias. The geometry check follows the centrelines of USB, QSPI and crystal traces against the adjacent ground layer, excluding their own via clearances. It does not establish differential impedance, eye margin or EMI. Confirm the stack-up with the fabricator. Test enumeration in both orientations and flash reads during LED switching.

| Measured minimum | Distance |
| --- | ---: |
| Track to routed edge, at the top-left mounting hole | 0.724 mm |
| Via copper to edge | 0.800 mm |
| Pad to edge | 0.600 mm |
| Via drill to solder pad, excluding the U1 ground pad | 0.130 mm |
| Different component pads on one side, C53 to J2 | 0.420 mm |
| Including a hand-fitted socket, encoder or harness pad, J1 to Y1 | 0.760 mm |

Reflow C53 with USB-C and inspect the gap before fitting the harness. J1 ground now has thermal relief. U1 retains its direct ground connection. Seven 0.30 mm vias tie its centre pad to the ground plane. They sit in the channels between the four paste windows and are open on the pad side. The 1.1 V plane they pass through keeps its 0.55 mm minimum width. Pad spacing excludes component overhangs and iron-tip access.

### Current paths

Specify 35 µm finished outer copper. The two USB-C VBUS escapes are 0.34 mm wide. After they join, the path to F1 is 0.60 mm on top and 0.56 mm below. F1 to U3 is 0.52 mm. U3 feeds the switched plane through 0.60 mm copper and three vias. The 0.15 mm VBUS traces serve the regulator and protection taps. They do not carry the LED load.

At 1.5 A the 0.52 mm trunk gives about 10 °C rise using the external-trace [IPC-2221 approximation in TI’s layout guide](https://www.ti.com/lit/an/snva766/snva766.pdf). At 0.8 A per contact the 0.34 mm escapes give about 5 °C. Unequal sharing matters. One escape carrying 1.5 A gives about 21 °C under the same model. A 1.6 mm through via with 0.30 mm bore and assumed 20 µm barrel plating gives about 1.46 mΩ or 2.2 mV at 1.5 A. Verify plating, actual sharing, fuse and switch temperature and far-end voltage under load. These estimates exclude connector resistance, thermal coupling and enclosure heating. [Bench procedure](power.md#first-board-test).

Some nearby holes share a clearance opening, particularly under U1 and at the MX socket holes. Keep the isolation around signal vias and the mechanical holes. Recheck return paths when moving these parts.

## Cases

Without feet both mounts measure 127.50 × 91.46 × 14.6 mm. The same 1.6 mm board sits at z = 8–9.6 mm. The switch plate spans 13.1–14.6 mm. The edge LEDs sit at about 7 mm.

| Part | Printed mount | Magnetic mount |
| --- | --- | --- |
| Floor | 2 mm printed | 2 mm steel |
| Sidewall | Integral with the floor or a separate 12.6 mm diffuser | 12.6 mm ring with eight stepped bores |
| Inset top | Printed, seated on ten supports | Steel on six AS568-010 silicone O-rings |

### Printed mount fasteners

Use six M2 × 10 mm ISO 7380 button heads with M2 × 0.4 inserts. A 4.4 mm diameter counterbore seats each head 2.5 mm deep. Nominal engagement is 2.85 mm (seven turns), leaving 0.7 mm beyond the screw tip. A longer screw can damage the face. Tighten by hand. Four posts rise to 8 mm under the PCB. Two more rise to 9.65 mm outside the board and meet the bosses directly. The rear boss clears the OLED board by 0.53 mm in Y. Check the display fits before installing it.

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
| Magnet bore | Ø4.3 × 10.4 mm with Ø3.4 mm pole opening | Ø4 × 10 mm N52 axial rod, inserted from below |
| Top plate travel, Magnetic | 0.5 mm | Then it stops on the magnet posts |
| BOOT and RESET holes | 2 mm (2.5 mm in steel) | Paperclip |

Print the top first and test an insert, a switch and the glass before printing the rest.

### Face alignment

The OLED aperture and dial share X = 92 mm in case coordinates. The R23.86 corner and inset R21.06 plate arc share the shaft centre (92, 10). With 18 mm caps, the key field has 17.68 mm clear front and rear. The left key edge and right OLED window edge each have 10.10 mm to the outside wall. The USB socket is recessed, so check the cable grip fits the 13 mm opening before closing the case.

## Display fit

The plate traps the 37.5 × 43 mm OLED board against three 2.4 mm foam strips, compressed about 21%. Allow 1.6 mm for the module PCB and 1.5 mm for the glass. The 1.9 mm gap below the display has space for the harness with the connector removed.

The travel fixture tests a 1.35 mm rear-component allowance over an 18.6 × 24 mm central region and a 5 × 11.8 × 1.15 mm wire channel near J1. These are clearance gauges. Measure the actual rear assembly, solder tails, leads and insulation, including features outside those regions. Never force the glass into place.

The modelled MX housing has about 0.71 mm clearance to the LED. Test one switch from each intended family, both locating pegs and the full stroke. Inspect the solder fillets at SW4 and S2. Set the knob 3 mm above the face with an 8.5 mm diameter recess at least 5 mm deep. Travel checks use 0.8 mm of encoder motion and 0.5 mm of gasket travel.

## Tolerance checks for Rev 5

The 12 modelled switch-to-LED minimum distances are all 0.706 mm. A combined 0.4 mm encroachment from placement and housing variation would leave 0.306 mm. This is a fit criterion for a sample, not a universal MX tolerance. At full gasket stroke the two 4.3 mm capacitor envelopes leave 1.115 mm to the steel before any extra allowance. The selected Panasonic bodies are 3.8 mm tall.

The OLED rear and harness gauges also clear with 0.30 mm extra intrusion toward the PCB. That covers a scenario with 0.20 mm less gap and 0.10 mm taller features **inside the specified footprints only**. Foam stock of 2.3–2.5 mm and a measured gap of 1.7–2.1 mm imply 8.7–32% compression. Actual preload depends on the foam. Dry-fit before soldering the leads. Check the module stays seated when inverted, the PCB stays flat and the glass carries no clamp load.

## Checked

- KiCad: 0 ERC, 0 DRC, 0 unconnected, 0 schematic mismatches
- Cases: both printed configurations checked against the fully populated board. Each shows 24 switch clip contacts and six heat-set insert overlaps. Magnetic shows the same clip contacts. No other intersections in these fixtures. The full-stroke and expanded OLED clearance gauges both report zero intersections.
- Firmware: both builds compiled. Both UF2 driver tables point to the current limiter. Host tests exercise 130,000 frames.

**Only a prototype can check:** print fit, OLED glass height, real USB current, brightness and evenness of the edge band.

## Regenerate

```sh
kicad-cli pcb drc pcb/Macropad.kicad_pcb --refill-zones --save-board --schematic-parity --all-track-errors -o drc.rpt
"C:/Program Files/KiCad/10.0/bin/python.exe" pcb/check_pins.py
"C:/Program Files/KiCad/10.0/bin/python.exe" pcb/check_routes.py geometry.json
python pcb/check_geometry.py geometry.json       # Python with Shapely 2
kicad-cli pcb export step --force --user-origin 30x97mm -o case/Macropad-assembly.step pcb/Macropad.kicad_pcb
"C:/Program Files/KiCad/10.0/bin/python.exe" pcb/export_board.py
cd case
python make_assembly.py && python make_magnetic.py && python make_enclosure.py   # writes the SolidCraft scripts (.json)
solidcraft-cli run Glow.json --save Glow.sc     # likewise GlowPrints, Opaque, TopPlate,
                                                # Magnetic, MagneticBase, Assembled, MagneticAssembled; exports go to production/
python check_fit.py  # run CheckOpaque, CheckGlow, CheckTravel, CheckRings and CheckTolerance JSON with --results
python make_panel_drawings.py                   # order drawings
cd .. && python docs/make_images.py             # images in docs/images (needs Pillow)
```

## Controller circuit

| Parts | What to verify before ordering |
| --- | --- |
| [U1 RP2040](https://jlcpcb.com/partdetail/C2040) | QFN-56, 7 mm, 0.4 mm pitch. Exposed pad 57 and TESTEN 19 go to ground. IOVDD, ADC_AVDD, USB_VDD and VREG_VIN use 3.3 V. VREG_VOUT 45 supplies DVDD 23 and 50. C36–44 are 100 nF, C45–46 are 1 µF. Seven vias connect the centre pad to ground. Inspect the pad by X-ray. |
| [U4 W25Q16JVSSIQ](https://jlcpcb.com/partdetail/C131025) | 2 MiB, 3.3 V, 208 mil SOIC-8. CS, IO1, IO2, ground, IO0, CLK, IO3, VCC in pin order. C47 bypass, R10 pull-up, S1 through R9 for BOOTSEL. S2 resets RUN with R11 and C54. TP1/2/3 are SWCLK, SWDIO and ground. |
| [Y1 Abracon ABM8-272-T3](https://abracon.com/datasheets/ABM8-272-T3.pdf) | 12 MHz, 10 pF load, 3225. R8 is 1 kΩ. C48/C49 are 15 pF each, assuming 2.5 pF stray. Check frequency and oscillator startup across voltage and temperature. |
| [U5 AP2112K-3.3](https://www.diodes.com/datasheet/download/AP2112.pdf) | SOT-23-5. IN and EN on VBUS, 2 ground, 4 open, 5 output. C50 and C51 1 µF. Check effective capacitance under bias and regulator temperature with OLED lit. |
| [J2 HRO TYPE-C-31-M-12](https://www.krhro.com/Product-Details/726.html) | Both D+ pads join, both D− pads join. R6/R7 are 27 Ω near U1. Separate 5.1 kΩ Rd on each CC, 10 kΩ series into each ADC. SBU open, shield grounded. The local STEP is an 8.94 × 7.35 × 3.16 mm shell approximation without pins or stakes. |
| [U6/U7 USBLC6-2SC6](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) | ST SOT-23-6. Channels 1/6 and 3/4 protect data and CC respectively on the two packages. Pin 2 ground and pin 5 VBUS. C52/C53 bypass. |
| [U3 TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) | DBV active high. Input, ground, enable, unused open-drain fault, ILIM, output. Q1/Q2 are 2N7002 with gate, source, drain on 1, 2, 3. See [power](power.md). |

Compare with the [Raspberry Pi reference design](https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf) and [pin list](#pins). Run KiCad 10 Python on `pcb/check_pins.py` to compare every electrical footprint with the expected pad nets, including the key matrix, both LED types and NC pads. The schematic is generated from the board with passive pins. ERC alone cannot validate pin function.

## Sourcing and release checks

The [Abracon crystal](https://jlcpcb.com/partdetail/AbraconLlc-ABM8_272T3/C20625731) is approved for RP2040. Use [Murata C0G capacitors](https://jlcpcb.com/partdetail/MurataElectronics-GJM1555C1H150JB01D/C88877) and [UNI-ROYAL 56 kΩ](https://www.lcsc.com/product-detail/C25796.html) for R17. The BOM uses catalogue IDs for each factory placement. Verify live quantities and preview both sides before paying. The exact side emitters, hot-swap sockets, tactile switch height, connector stakes and crystal specification deserve particular attention. Similar-looking parts can have different pinouts. The panel and printed parts are revision-specific.

Bench-test both cable orientations, flash boot and recovery, SWD, the crystal, all keys and encoder directions, display reset, USB suspend and the [power transitions](power.md). Check the actual stack-up and USB impedance with the fabricator. KiCad clearance checks do not measure signal integrity or prove USB compliance.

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
