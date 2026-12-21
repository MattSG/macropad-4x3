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

- **RGB:** GP27 → SN74AHCT1G125 (3.3 V to 5 V) → 330 Ω → 12 LEDs in a chain. 100 nF at each LED, 4.7 µF at the supply, 0.5 A
  resettable fuse. The firmware caps brightness at 96/255, about 0.27 A for full white.
- **OLED:** SSD1309 on I²C at address 0x3C, 400 kHz.
- **Encoder:** the push switch is read as an ordinary key.

## Layers

Hand-placed routing. Clearances and drills follow JLCPCB's standard 4-layer rules ([`Macropad.kicad_dru`](../pcb/Macropad.kicad_dru)),
with no vias in component pads. The nearest copper to the board edge is 0.95 mm away (0.3 mm needed).

| 1: signals + ground fill | 2: solid ground |
| --- | --- |
| ![](images/layer-1-top.svg) | ![](images/layer-2-gnd.svg) |
| **3: 5 V for the LEDs** | **4: signals + ground fill** |
| ![](images/layer-3-5v.svg) | ![](images/layer-4-bottom.svg) |

Traces cut the ground fill on the outer layers into islands. That is fine because layer 2 is an unbroken ground plane, and every
island is tied to it with at least two vias.

## Case

- The plate drops inside the tray rim, flush, so there are no fasteners on top.
- Four M2 x 10 screws pass through the tray and PCB into M2 heat-set inserts in bosses under the plate.
- OLED window 27.52 x 42.34 mm, for glass about 1.5 mm thick.

## Checked

- KiCad: 0 ERC, 0 DRC, 0 unconnected, 0 schematic mismatches
- Case: tray and plate do not collide with each other
- Firmware: QMK lint clean, both builds compile, screens and menu run in the emulator

**Only a prototype can check:** print fit, OLED glass height, real USB current, LED brightness through the plate.

## Regenerate

```sh
cd case && python make_assembly.py      # writes the SolidCraft scripts (also runs make_enclosure.py)
cd .. && python docs/make_images.py     # images in docs/images
```

## Datasheets

[RP2040-Zero](https://www.waveshare.com/wiki/RP2040-Zero) ·
[SK6812MINI-012](https://jlcpcb.com/partdetail/SK6812mini-012/C2886570) ·
[SN74AHCT1G125](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf) ·
[EC11E15244G1](https://tech.alpsalpine.com/e/products/detail/EC11E15244G1/) ·
[1.54" OLED module](https://www.waveshare.com/wiki/1.54inch_OLED_Module) ·
[JLCPCB rules](https://jlcpcb.com/capabilities/Capabilities?type=1)

Switch 3D model: [kiswitch](https://github.com/kiswitch/kiswitch).
