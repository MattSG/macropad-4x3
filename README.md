# 4 x 3 RGB macropad

Twelve MX keys (4 x 3, 19.05 mm pitch) with per-key RGB, a flush portrait 1.54" 128 x 64 OLED and a 24 mm
knurled volume knob below it, USB-C on the top edge. Turn the knob for volume, tap to mute, hold and release
to switch layers. Layer 1 sends F13-F24, layer 2 Ctrl+F13-F24.

## Files

| What | File |
| --- | --- |
| KiCad 10 project | `Macropad.kicad_pro` (`.kicad_sch`, `.kicad_pcb`, `Macropad.pretty`, `Macropad.3dshapes`) |
| Schematic | `Macropad-schematic.pdf` |
| JLCPCB Gerbers + drills | `Macropad-fabrication.zip` |
| BOM | `Macropad-bom.csv` |
| PCB renders / layers | `PCB-top.png`, `PCB-bottom.png`, `PCB-perspective.png`, `pcb-layers/` |
| Case (SolidCraft) | `Enclosure.sc`, `Enclosure.step`, `Tray.3mf`, `Plate.3mf` |
| Assembly views | `Assembled.sc/.png`, `Exploded.sc/.png`, `Macropad-assembly.step` |
| Firmware | `firmware/code.py` (CircuitPython) |

## Electronics

- 4-layer 1.6 mm board: F.Cu/B.Cu signals with GND pours, In1 GND plane, In2 fused 5 V RGB plane.
  JLCPCB standard 4-layer rules live in `Macropad.kicad_dru`, including "no drilled vias in component pads".
- **RP2040-Zero** on the underside handles USB-C (CC resistors, regulation).
- **RGB:** 12 x OPSCO SK6812MINI-012 (pin 1 DIN, 2 VDD, 3 DOUT, 4 GND; VDD 3.7-5.5 V; 12 mA/channel).
  Land pattern follows the datasheet (section 6). Data goes GP27 -> SN74AHCT1G125 (VIH needs 0.7*VDD)
  -> 330 ohm -> chain. 100 nF per LED, 4.7 uF reservoir, 0.5 A PTC. Firmware caps brightness at 10 %
  (full white across all 12 is about 0.43 A).
- **OLED:** Waveshare 1.54" module (SSD1309). Move its two 0R links to the I2C position, tie DC to GND
  (address 0x3C), leave CS open. Solder a 5-wire harness to J1 pads (no header: it would hit the module):
  1 RST (GP28), 2 GND, 3 3V3, 4 SDA (GP4), 5 SCL (GP5). R2/R3 are 4.7k pull-ups; omit them if the module
  already has pull-ups. Remove the module's rear MX1.25 connector so it sits on the plate underside.
- **Encoder:** Alps EC11E15244G1 (H20). Shaft is on the middle-pin line, midway between the mounting tabs.

| Function | GPIO |
| --- | --- |
| Columns 1-4 | GP0-GP3 |
| Rows 1-3 | GP15, GP14, GP26 |
| OLED SDA / SCL / RST | GP4 / GP5 / GP28 |
| Encoder A / B / push | GP6 / GP7 / GP8 |
| RGB data | GP27 |

## Case

124.5 x 79.6 x 14.6 mm (before caps and knob). The plate drops inside the tray rim, flush with it, so the top has
no fasteners. 4 mm corners with a 17 mm curve around the knob, 0.8 mm top fillet, 1.2 mm bottom chamfer.
The PCB is held by four M2.5 x 10 screws from underneath (recessed heads) into nuts on top of the PCB. The
plate is carried by the soldered plate-mount switches. The OLED glass locates in a 27.52 x 42.34 mm aperture
and sits flush, with the module PCB against the plate underside (tape or glue). Check glass thickness against
your module: a 1.5 mm plate assumes about 1.5 mm glass.
Two 2 mm pin holes in the tray floor (with 3.6 mm lead-ins) sit under the RP2040-Zero BOOT and RESET buttons
(`Case-button-holes.png`): poke a paperclip in to press them with the case closed. The module silk says which is which.

## Firmware

CircuitPython for Waveshare RP2040-Zero. Copy `firmware/code.py` to CIRCUITPY and, from the matching bundle,
`neopixel`, `adafruit_hid`, `adafruit_display_text` and `adafruit_displayio_ssd1306` (SSD1309 is
command-compatible) into `lib`.

## Verification

KiCad 10: 0 ERC, 0 DRC, 0 unconnected, 0 schematic-parity issues. SolidCraft: tray and plate are closed
solids with no interference. Firmware passes a syntax check. Still needs a prototype: fit, OLED glass height,
USB current and firmware behaviour.

## References

- [RP2040-Zero](https://www.waveshare.com/wiki/RP2040-Zero)
- [OPSCO SK6812MINI-012 (LCSC C2886570)](https://jlcpcb.com/partdetail/SK6812mini-012/C2886570)
- [TI SN74AHCT1G125](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf)
- [Alps EC11E15244G1](https://tech.alpsalpine.com/e/products/detail/EC11E15244G1/)
- [Waveshare 1.54inch OLED Module](https://www.waveshare.com/wiki/1.54inch_OLED_Module)
- Cherry MX 3D model: [kiswitch](https://github.com/kiswitch/kiswitch)
- [JLCPCB capabilities](https://jlcpcb.com/capabilities/Capabilities?type=1)
