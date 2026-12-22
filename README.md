# Macropad 4x3

Twelve hot-swap MX keys, an OLED key legend and a programmable dial. One four-layer USB-C board fits both mounts.

[Print files](#order-and-print) · [Parts](#parts) · [Assembly](#build-it) · [Controls](#use-it) · [PCB layers and checks](docs/hardware.md#layers)

| Printed · keys only | Printed · edge RGB | Magnetic · edge RGB |
| --- | --- | --- |
| ![Opaque body](docs/images/opaque.jpg) | ![Full-height diffuser](docs/images/glow.jpg) | ![Magnetic gasket mount](docs/images/magnetic.jpg) |
| Print the top and one-piece body | Print the same top with a separate base and translucent ring | Print the ring and fit eight rods between two steel plates |

**Skipping edge lighting?** Leave LED13–LED30 and C15–C32 empty. All twelve key LEDs still work. The opaque printed body includes the wall. The magnetic mount always needs its structural ring.

> **Rev 5 is an unbuilt prototype.** The images are CAD renders with simulated lighting. Use the matching PCB, case and firmware. The direct RP2040 needs controlled reflow. [Controller checks](docs/rev5.md)

**Magnetic · home assembly** · [£61.30–£122.30 estimated plus six O-rings, eight N52 rods and two coated plates](docs/pricing.md), before delivery and additional taxes. Includes four spare bare PCBs.

[PCB review](docs/hardware.md#ground-return-paths) · [Power limits and first test](docs/power.md) · [Source files](#repo-layout)

- **12 hot-swap keys** (Kailh sockets, 3-pin or 5-pin MX switches) with per-key RGB
- **1.54" OLED** with a live key legend for the active layer, plus a settings menu
- **24 mm knob**: turn, tap and hold are all configurable
- **Edge lighting** (optional): 18 side-firing LEDs, controlled separately from the keys
- **Vial firmware**: remap keys, knob and macros from the browser, no compiling
- **USB-C** on the back edge, RP2040 inside

<details>
<summary>See both mounts with the LEDs off</summary>

| Printed with diffuser | Magnetic with steel plates |
| --- | --- |
| ![Printed case with the diffuser unlit](docs/images/glow-off.jpg) | ![Magnetic case with the diffuser unlit](docs/images/magnetic-off.jpg) |

</details>

## Use it

![Top view showing the twelve switches, OLED key legend and volume dial](docs/images/top-down.jpg)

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

| Printed · screw mount | Magnetic · gasket mount |
| --- | --- |
| ![Printed mount, exploded](docs/images/glow-exploded.jpg) | ![Magnetic mount, exploded](docs/images/magnetic-exploded.jpg) |
| Six screws and six heat-set inserts clamp the printed parts together. | **Eight upright Ø4 × 10 mm N52 magnets** hold both plates. Six replaceable O-rings support the switch plate. |

<details>
<summary>Magnetic mount · how the eight rods fit</summary>

![Eight cylindrical magnets aligned with the bores under the ring](docs/images/magnetic-rods.jpg)

Insert one axially magnetised rod into each large bore from underneath. The two smaller holes take filament alignment pins. Slip the six rings over the steel tabs before seating the plate. [Assembly and retention test](docs/magnetic.md#build).

</details>

1. Choose a mount above. Check the [parts list](#parts) and [order the matching files](#order-and-print).
2. Follow the [assembly guide](docs/assembly.md) through board inspection, [first power](docs/power.md#first-board-test) and [flashing](docs/firmware.md#flash).
3. Fit the display and encoder. Continue with the [screw-mounted case](docs/assembly.md#7-join-the-board-and-the-top) or the [magnetic case](docs/magnetic.md).

| Switch side | Controller side |
| --- | --- |
| ![Populated board with MX switches and encoder](docs/images/pcb-top.jpg) | ![Board, underside with sockets and RP2040](docs/images/pcb-bottom.jpg) |

<details>
<summary>Assembly close-ups · reflow, sockets and the printed case</summary>

| Key side after reflow | Controller side with sockets fitted |
| --- | --- |
| ![Key LEDs and capacitors before switches](docs/images/pcb-top-smd.jpg) | ![Controller, side LEDs and hot-swap sockets](docs/images/pcb-bottom-smd.jpg) |
| **Printed top · six insert bosses** | **Printed base · screws and button access** |
| ![Printed top face down](docs/images/top-print.jpg) | ![Underside with screw heads and button holes](docs/images/bottom.jpg) |

The edge RGB build is shown. For keys only, leave the perimeter LEDs and their capacitors off. Fit the sockets by hand after both reflow passes.

</details>

## Parts

Numbers are per macropad. Spreadsheet: [`Macropad-bom.csv`](production/board/Macropad-bom.csv).

### Shared parts

| Qty | Part | Notes |
| --: | --- | --- |
| 1 | PCB | 4 layers, 1.6 mm: [`Macropad-gerbers.zip`](production/board/Macropad-gerbers.zip) |
| 1 | RP2040 | Reflow with flash, USB-C, regulator and support parts |
| 1 | Waveshare 1.54" OLED module (SSD1309, 128 x 64) | |
| 1 | Alps EC11E15244G1 encoder | 20 mm D-shaft, with push switch |
| 12 | Kailh MX hot-swap socket, CPG151101S11 (LCSC C2803348) | |
| 12 | MX switches, 3-pin or 5-pin | |
| 12 | 1u keycaps | XDA modelled. Check switch housings and wide skirts before buying a full set. |
| 1 | Knob, 24 mm, for a 6 mm D-shaft | 8.5 mm diameter × 5 mm deep recess, 3 mm skirt gap |
| 4 | 8 mm stick-on rubber feet, at least 2 mm tall | |
| 5 | Thin stranded wires, about 60 mm (30 AWG) | OLED to PCB |
| 3 | 25, 12 and 10 mm lengths of 3 × 2.4 mm extra-soft insulating foam strips | Captive OLED mount |

<details>
<summary>Lighting, protection and switch matrix parts</summary>

The table covers the lighting and matrix. Include the [controller parts](docs/rev5.md) and use the complete [placement lists](docs/pcba.md) for assembly.

| Qty | Ref | Part | Package | Use |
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
| 18 | LED13–LED30 | OPSCO SK6812SIDE-A-S, side-firing (LCSC C5378737) | 4.0 x 1.6 mm | Edge lighting |
| 18 | C15–C32 | 100 nF ceramic | 0603 | Edge lighting |

</details>

### Case hardware

| Qty | Part | Use |
| --: | --- | --- |
| 6 | M2 x 3 mm brass heat-set insert, 3.5 mm outside diameter | Printed |
| 6 | M2 x 10 mm button-head screw, ISO 7380. No longer, or it pushes through the top | Printed |
| 2 | Alignment pins cut from 1.75 mm filament, 5 mm long | Magnetic |
| 8 | N52 neodymium cylinder, Ø4 × 10 mm, axially magnetised (poles on the flat ends) | Magnetic |
| 6 | [AS568-010 silicone O-ring](https://www.canyoncomponents.com/product/si40tr20-or-010), 6.07 mm ID × 1.78 mm section, 40 Shore A | Magnetic |
| 3 | [Optional plate foam](docs/assembly.md#optional-plate-foam), 2.5 × 50 × 3 mm each | Either mount |
| – | Polyimide (Kapton) tape | Any metal base |

**Tools:** soldering iron with a fine tip, solder, flux, tweezers, 1.3 mm hex key (M2 button heads), flush cutters, wire
strippers, multimeter. Use the matching stencil and controlled reflow for the controller and LEDs, or order double-sided assembly.

## Order and print

**PCB.** Upload [`Macropad-gerbers.zip`](production/board/Macropad-gerbers.zip) to JLCPCB or similar: 4 layers, 1.6 mm, with 35 µm finished outer copper, power and local ground on In1, and ground on In2. Check the stack-up and [assembly instructions](docs/pcba.md) before ordering.

**Choose one row.** Print in PLA or PETG, base down and printed top face down. The printed case is 131 × 79.6 mm. Use a matching six-screw set. The earlier four-screw parts are narrower. Magnetic is 124.5 × 82.1 mm. Use the matching ring and both revised plates together.

| Mount and lighting | Print | Steel |
| --- | --- | --- |
| [Printed, keys only](production/printed) | `Top.3mf` + `Body.3mf` (wall included) | None |
| [Printed, edge RGB](production/printed) | `Top.3mf` + `Base.3mf` + translucent `Band.3mf` | None |
| [Magnetic](production/magnetic) | `Ring.3mf` with eight rod bores, translucent for RGB or opaque for keys only | [Top-plate and Base-plate-magnetic](docs/sheet-metal.md) |

Use [keys only](production/board/pcba-keys) or [edge RGB](production/board/pcba-edge) for the BOM, placements and stencil. Both use the same Gerbers and firmware. [Assembly notes](docs/pcba.md).

## PCB layout

| Front · key side | Back · controller side |
| --- | --- |
| ![Front copper and ground fill](docs/images/layer-1-top.svg) | ![Back copper and ground fill](docs/images/layer-4-bottom.svg) |
| **Inner 1 · LED power, core power and local ground** | **Inner 2 · ground reference** |
| ![In1 copper](docs/images/layer-2-5v.svg) | ![In2 ground](docs/images/layer-3-gnd.svg) |

The closest trace is 0.451 mm from the board edge. The USB data routes stay on the bottom over ground. See the [four copper layers and layout checks](docs/hardware.md#layers) before changing the stack-up.

## Under the switches

| Bare PCB · key side | Bare PCB · controller side |
| --- | --- |
| ![MSG maker mark, Halo ring and hidden details](docs/images/pcb-top-bare.jpg) | ![Socket footprints and assembly markings](docs/images/pcb-bottom-bare.jpg) |

Look under the display for the ring and targeting reticle. The angled **MSG** monogram sits by the encoder. The bottom edge carries the wake-up message.

## Repo layout

| Folder | Contents |
| --- | --- |
| [`production/`](production) | Everything to order, print and flash |
| &nbsp;&nbsp;`board/`, `firmware/` | Shared Gerbers, schematic and UF2 files, plus separate keys-only and edge-lighting assembly packs |
| &nbsp;&nbsp;`printed/`, `magnetic/` | 3MF files to print |
| &nbsp;&nbsp;`panels/` | Steel plates: STEP, DXF, order drawing |
| [`docs/`](docs) | [Assembly](docs/assembly.md), [magnetic mount](docs/magnetic.md), [sheet metal](docs/sheet-metal.md), [firmware](docs/firmware.md), [hardware notes](docs/hardware.md) |
| [`pcb/`](pcb) | KiCad 10 project |
| [`case/`](case) | SolidCraft models and the scripts that build them |
| [`firmware/`](firmware) | QMK/Vial keyboard, OLED emulator, font and icon tools |
