# Macropad 4x3

A 12-key RGB macropad with a screen that tells you what every key does, and a big knob. One circuit board, three cases.

| 1. Standard | 2. Glow | 3. Magnetic |
| --- | --- | --- |
| ![Standard edition](docs/images/standard.jpg) | ![Glow edition, lit](docs/images/glow.jpg) | ![Magnetic edition, lit](docs/images/magnetic.jpg) |
| 3D printed, two parts | Printed base and inset top, full-height glowing ring | Steel plates on a tall glowing ring, gasket mounted, no screws |
| Easiest and cheapest | 12.6 mm of light, screw mount | 12.6 mm of light, soft typing feel |
| Metal base and top optional | Four screws and heat-set inserts | Metal base and top included |

> **Rev 5 is an unbuilt prototype.** The images are CAD renders with simulated lighting. Use the matching PCB, case and firmware. The direct RP2040 needs controlled reflow. [Controller checks](docs/rev5.md) · [Previous module build](https://github.com/MattSG/macropad-4x3/tree/5f18163)

**Magnetic · home assembly** · [£70.79–£131.79 estimated plus $9.66 for both coated plates](docs/pricing.md), before delivery and additional taxes. Includes four spare bare PCBs.

[Controls](#use-it) · [Build guide](#build-it) · [Parts](#parts) · [Order and print](#order-and-print) · [Source files](#repo-layout)

- **12 hot-swap keys** (Kailh sockets, 3-pin or 5-pin MX switches) with per-key RGB
- **1.54" OLED** with a live key legend for the active layer, plus a settings menu
- **24 mm knob**: turn, tap and hold are all configurable
- **Edge lighting** (editions 2 and 3): 18 side-firing LEDs, controlled separately from the keys
- **Vial firmware**: remap keys, knob and macros from the browser, no compiling
- **USB-C** on the back edge, RP2040 inside

## Use it

Out of the box (Windows shortcuts):

| | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| **Row 1** | Undo | Redo | Copy | Paste |
| **Row 2** | Snip | Task view | Desktop | Lock |
| **Row 3** | Previous | Play/pause | Next | Mic mute |

**Knob:** turn for volume, tap to mute, hold for the FN layer, hold about 0.7 s and release for the settings menu.

<img src="docs/images/oled-demo.gif" align="right" height="360" alt="The OLED in the emulator">

While the knob is held (FN):

| | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| **Row 1** | Files | Calculator | Task manager | MACRO layer on/off |
| **Row 2** | Record 1 | Play 1 | Record 2 | Play 2 |
| **Row 3** | Menu | Lights on/off | Clipboard | Bootloader |

The screen always lists the keys of the layer you are on, so there is nothing to memorise.
The MACRO layer sends F13–F24, for binding in OBS, Discord, AutoHotkey and so on.

**Edge lights** have their own cards in the settings menu: off, match the keys, solid, breathe or spin, plus hue and level.

**Change anything:** open [vial.rocks](https://vial.rocks) in Chrome or Edge with the pad plugged in. If it asks to
unlock, hold the top-left key and the knob. More in [docs/firmware.md](docs/firmware.md).

<br clear="right">

## Build it

| Glow · screw mount | Magnetic · gasket mount |
| --- | --- |
| ![Glow edition, exploded](docs/images/glow-exploded.jpg) | ![Magnetic edition, exploded](docs/images/magnetic-exploded.jpg) |
| Four screws and heat-set inserts clamp the printed parts together. | The **16 silver bars** are magnets, eight per face. The **nine orange pads** support the top plate. |

The exploded views separate the parts to show where they fit. In the magnetic case, the bars sit in pockets in the translucent ring and the pads sit on its shorter posts.

1. Choose an edition above. Check the [parts list](#parts) and [order the matching files](#order-and-print).
2. Follow the [assembly guide](docs/assembly.md) through board inspection, [first power](docs/power.md#first-board-test) and [flashing](docs/firmware.md#flash).
3. Fit the display and encoder. Continue with the [screw-mounted case](docs/assembly.md#7-join-the-board-and-the-top) or the [magnetic case](docs/magnetic.md).

| Switch side | Controller side |
| --- | --- |
| ![Populated board with MX switches and encoder](docs/images/pcb-top.jpg) | ![Board, underside with sockets and RP2040](docs/images/pcb-bottom.jpg) |

## Parts

Numbers are per macropad. Spreadsheet: [`Macropad-bom.csv`](production/board/Macropad-bom.csv).

### Every edition

| Qty | Part | Notes |
| --: | --- | --- |
| 1 | PCB | 4 layers, 1.6 mm: [`Macropad-gerbers.zip`](production/board/Macropad-gerbers.zip) |
| 1 | RP2040 | Factory fitted with flash, USB-C, regulator and support parts |
| 1 | Waveshare 1.54" OLED module (SSD1309, 128 x 64) | |
| 1 | Alps EC11E15244G1 encoder | 20 mm D-shaft, with push switch |
| 12 | Kailh MX hot-swap socket, CPG151101S11 (LCSC C2803348) | |
| 12 | MX switches, 3-pin or 5-pin | |
| 12 | 1u keycaps | XDA modelled. Check switch housings and wide skirts before buying a full set. |
| 1 | Knob, 24 mm, for a 6 mm D-shaft | 8.5 mm diameter × 5 mm deep recess, 3 mm skirt gap |
| 4 | 8 mm stick-on rubber feet, at least 2 mm tall | |
| 5 | Thin stranded wires, about 60 mm (30 AWG) | OLED to PCB |
| 3 | 25, 12 and 10 mm lengths of 3 × 2.4 mm extra-soft insulating foam strips | Captive OLED mount |

### Small parts on the board

The table covers the lighting and matrix. Include the [controller parts](docs/rev5.md) and use the complete [placement lists](docs/pcba.md) for assembly.

| Qty | Ref | Part | Package | Editions |
| --: | --- | --- | --- | --- |
| 12 | LED1–LED12 | OPSCO SK6812MINI-012 (LCSC C2886570) | 3.7 x 3.5 mm | All |
| 12 | D1–D12 | 1N4148W | SOD-123 | All |
| 13 | C1–C12, C14 | 100 nF ceramic | 0603 | All |
| 1 | C13 | 47 µF 10 V X5R ceramic | 1206 | All |
| 2 | C34, C35 | Panasonic 10TPE330M, 330 µF 10 V polymer, **polarised** | 7343 | All |
| 1 | C33 | 1 µF X5R ceramic, ≥10 V | 0603 | All |
| 1 | R4 | 100 kΩ 1% current limit | 0603 | All |
| 1 | R5 | 47 kΩ enable pull-down | 0603 | All |
| 1 | U3 | TPS2553DBVR, active high | SOT-23-6 | All |
| 1 | R1 | 330 Ω | 0603 | All |
| 2 | R2, R3 | 4.7 kΩ (leave out if your OLED module already has I²C pull-ups) | 0603 | All |
| 1 | F1 | 1.5 A resettable fuse, SL1206150 | 1206 | All |
| 1 | U2 | SN74AHCT1G125DBVR | SOT-23-5 | All |
| 18 | LED13–LED30 | OPSCO SK6812SIDE-A-S, side-firing (LCSC C5378737) | 4.0 x 1.6 mm | 2 and 3 |
| 18 | C15–C32 | 100 nF ceramic | 0603 | 2 and 3 |

### Case hardware

| Qty | Part | Editions |
| --: | --- | --- |
| 4 | M2 x 3 mm brass heat-set insert, 3.5 mm outside diameter | 1 and 2 |
| 4 | M2 x 10 mm button-head screw, ISO 7380. No longer, or it pushes through the top | 1 and 2, printed base |
| 4 | M2 x 12 mm countersunk socket screw, ISO 10642 | 1, metal base |
| 16 | Neodymium bar magnet, 10 x 3 x 2 mm, N52, magnetised through the 2 mm side | 3 |
| – | Soft foam strip, 2 mm thick, 3 mm wide, about 60 mm | 3 |
| – | Polyimide (Kapton) tape | Any metal base |

**Tools:** soldering iron with a fine tip, solder, flux, tweezers, 1.3 mm hex key (M2 button and countersunk heads), flush cutters, wire
strippers, multimeter. Use the matching stencil and controlled reflow for the controller and LEDs, or order double-sided assembly.

## Order and print

**PCB.** Upload [`Macropad-gerbers.zip`](production/board/Macropad-gerbers.zip) to JLCPCB or similar: 4 layers, 1.6 mm, with In1 for power and In2 for ground. Check the stack-up and [assembly instructions](docs/pcba.md) before ordering.

**Case.** Print one folder. PLA or PETG, 0.2 mm layers. Files are saved in print orientation.

| Edition | Print | Metal |
| --- | --- | --- |
| [1. Standard](production/edition-1-standard) | `Body.3mf`, `Top.3mf` | – |
| [2. Glow](production/edition-2-glow) | Opaque `Base.3mf` and `Top.3mf`, full-height `Band.3mf` in **natural or clear** PETG or PLA | – |
| [3. Magnetic](production/edition-3-magnetic) | `Ring.3mf` in **natural or clear** PETG or PLA | [`Top-plate`](production/panels) and [`Base-plate-magnetic`](production/panels) |

Use the [Standard assembly pack](production/board/pcba-standard) for edition 1 and the [edge lighting pack](production/board/pcba-edge) for editions 2 and 3. Check [placement and stencil instructions](docs/pcba.md) before uploading.

<details>
<summary>Optional steel and FR4 panels for Standard</summary>

### Metal panels for Standard

Swap the printed floor, the printed face, or both. Print the `...-for-metal-plate.3mf` file in place of the normal part.

| Panel | Order | Print instead of | Adds |
| --- | --- | --- | --- |
| Base | [`Base-plate`](production/panels), 2 mm steel | `Body.3mf` | About 130 g, so it stays put |
| Top | [`Top-plate`](production/panels), 1.5 mm steel | `Top.3mf` | Metal face, about 60 g |
| Top, budget | [`Top-plate-fr4-gerbers.zip`](production/panels/Top-plate-fr4-gerbers.zip), a bare circuit board | `Top.3mf` | Any PCB colour, very cheap |

![Metal base and top with the printed frames between them](docs/images/panels-exploded.jpg)

Order settings for JLCPCB's sheet metal service, countersinks, threads and fitting: **[docs/sheet-metal.md](docs/sheet-metal.md)**.

</details>

## Repo layout

| Folder | Contents |
| --- | --- |
| [`production/`](production) | Everything to order, print and flash |
| &nbsp;&nbsp;`board/`, `firmware/` | Shared Gerbers, schematic and UF2 files, plus separate Standard and edge-lighting assembly packs |
| &nbsp;&nbsp;`edition-1-standard/`, `edition-2-glow/`, `edition-3-magnetic/` | 3MF files to print |
| &nbsp;&nbsp;`panels/` | Metal and circuit-board plates: STEP, DXF, order drawing |
| [`docs/`](docs) | [Assembly](docs/assembly.md), [magnetic edition](docs/magnetic.md), [sheet metal](docs/sheet-metal.md), [firmware](docs/firmware.md), [hardware notes](docs/hardware.md) |
| [`pcb/`](pcb) | KiCad 10 project |
| [`case/`](case) | SolidCraft models and the scripts that build them |
| [`firmware/`](firmware) | QMK/Vial keyboard, OLED emulator, font and icon tools |
