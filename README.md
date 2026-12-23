# Macropad 4×4 · Rev 6

Sixteen hot-swappable MX keys, a 1.54-inch OLED that follows your keymap and a push dial for volume and settings. One USB-C cable powers the RP2040, key lights and optional edge lighting.

[Cases](#choose-a-case) · [Parts](#parts) · [Order and print](#order-and-print) · [Assembly](#build-it) · [First boot](#first-boot) · [Setup](#set-up-vial) · [Controls](#use-it) · [PCB layers](#pcb-layout)

[Looking for the 12-key version? Open Rev 5](https://github.com/MattSG/macropad-4x3/tree/rev5-direct). Its plates and firmware are incompatible with this board.

## Choose a case

| Printed · keys only | Printed · edge RGB | Magnetic · edge RGB |
| --- | --- | --- |
| ![Opaque body](docs/images/opaque.jpg) | ![Full-height diffuser](docs/images/glow.jpg) | ![Magnetic gasket mount](docs/images/magnetic.jpg) |
| Print the top and one-piece body | Print the same top with a separate base and translucent ring | Print the ring and fit eight rods between two steel plates |

**Skipping edge lighting?** Leave LED13–LED30 and C15–C32 empty. All sixteen key LEDs still work. The opaque printed body includes the wall. The magnetic mount always needs its structural ring.

> **Unbuilt prototype.** These are CAD renders with simulated lighting. All versions use the same Rev 6 PCB. The RP2040 and fine-pitch parts require controlled reflow. Review the [controller requirements](docs/hardware.md#controller-circuit) before ordering.

<details>
<summary>See both mounts with the LEDs off</summary>

| Printed with diffuser | Magnetic with steel plates |
| --- | --- |
| ![Printed case with the diffuser unlit](docs/images/glow-off.jpg) | ![Magnetic case with the diffuser unlit](docs/images/magnetic-off.jpg) |

</details>

## Parts

Use the complete parts list for the controller, LEDs, passives and hardware. Quantities are for one pad. [`Macropad-bom.csv`](production/board/Macropad-bom.csv).

### Shared parts

| Qty | Part | Notes |
| --: | --- | --- |
| 1 | PCB | 4 layers, 1.6 mm: [`Macropad-gerbers.zip`](production/board/Macropad-gerbers.zip) |
| 1 | RP2040 | Reflow with flash, USB-C, regulator and support parts |
| 1 | Waveshare 1.54" OLED module (SSD1309, 128 x 64) | |
| 1 | Alps EC11E15244G1 encoder | 20 mm D-shaft, with push switch |
| 16 | Kailh MX hot-swap socket, CPG151101S11 (LCSC C2803348) | |
| 16 | MX switches, 3-pin or 5-pin | |
| 16 | 1u keycaps | XDA modelled. Check switch housings and wide skirts before buying a full set. |
| 1 | Knob, 24 mm, for a 6 mm D-shaft | 8.5 mm diameter × 5 mm deep recess, 3 mm skirt gap |
| 4 | 8 mm stick-on rubber feet, at least 2 mm tall | |
| 5 | Thin stranded wires, about 60 mm (30 AWG) | OLED to PCB |
| 2 | 20 mm lengths of 3 × 2.4 mm extra-soft insulating foam strips | Captive OLED mount |

### Case hardware

| Qty | Part | Use |
| --: | --- | --- |
| 6 | M2 x 3 mm brass heat-set insert, 3.5 mm outside diameter | Printed |
| 6 | M2 x 10 mm button-head screw, ISO 7380. No longer, or it pushes through the top | Printed |
| 2 | Alignment pins cut from 1.75 mm filament, 5 mm long | Magnetic |
| 8 | N52 neodymium cylinder, Ø4 × 10 mm, axially magnetised (poles on the flat ends) | Magnetic |
| 6 | [AS568-010 silicone O-ring](https://www.canyoncomponents.com/product/si40tr20-or-010), 6.07 mm ID × 1.78 mm section, 40 Shore A | Magnetic |
| 3 | [Optional plate foam](docs/assembly.md#optional-plate-foam), 2.5 × 69.05 × 3 mm each | Either mount |
| – | Polyimide (Kapton) tape | Any metal base |

**Tools:** soldering iron with a fine tip, solder, flux, tweezers, 1.3 mm hex key (M2 button heads), flush cutters, wire
strippers, multimeter. Use the matching stencil and controlled reflow for the controller and LEDs, or order double-sided assembly.

For a magnetic build, [price both plates and the extra hardware](docs/pricing.md) before ordering.

## Order and print

**PCB.** Upload [`Macropad-gerbers.zip`](production/board/Macropad-gerbers.zip) to JLCPCB or similar: 4 layers, 1.6 mm, with 35 µm finished outer copper, power and local ground on In1, and ground on In2. Check the stack-up and [assembly instructions](docs/pcba.md) before ordering. Order individually routed boards. The copper pours approach the edge to 0.4 mm.

Use [keys only](production/board/pcba-keys) or [edge RGB](production/board/pcba-edge) for the BOM, placements and stencil. Both use the same Gerbers and firmware. [Assembly notes](docs/pcba.md).

**Choose one row.** Print in PLA or PETG, base down and printed top face down. Printed cases measure 135.50 × 99.46 mm. The magnetic frame extends 2 mm farther back for the rod magnets. Use a complete set of the new parts. Earlier plates, frames and bases have different screw or pin locations.

| Mount and lighting | Print | Steel |
| --- | --- | --- |
| [Printed, keys only](production/printed) | `Top.3mf` + `Body.3mf` (wall included) | None |
| [Printed, edge RGB](production/printed) | `Top.3mf` + `Base.3mf` + translucent `Band.3mf` | None |
| [Magnetic](production/magnetic) | `Ring.3mf` with eight rod bores, translucent for RGB or opaque for keys only | [Top-plate and Base-plate-magnetic](docs/sheet-metal.md) |

## Build it

| Printed · screw mount | Magnetic · gasket mount |
| --- | --- |
| ![Printed mount, exploded](docs/images/glow-exploded.jpg) | ![Magnetic mount, exploded](docs/images/magnetic-exploded.jpg) |
| Six screws and six heat-set inserts clamp the printed parts together. | **Eight upright Ø4 × 10 mm N52 magnets** hold both plates. Six replaceable O-rings support the switch plate. |

Follow the [assembly guide](docs/assembly.md) through steps 1–3. Reflow both faces before fitting sockets. Inspect USB-C, the controller and LED orientation under magnification.

## First boot

1. Follow the [first-power checklist](docs/power.md#first-board-test). Hold **BOOT** while connecting a current-monitored USB data cable. Release it when **RPI-RP2** appears.
2. Copy [Vial firmware](production/firmware/macropad_4x4_vial.uf2) to the drive. The pad restarts automatically. [Plain QMK](production/firmware/macropad_4x4_default.uf2) is also available.
3. Check all 16 key lights and any fitted edge LEDs. Test the sockets. The Lock key will lock Windows.

## Fit the display and close the case

1. For the printed case, fit the inserts in step 5. Both mounts need step 6 for the encoder and five-wire OLED. Set the module to I²C before fitting it.
2. Add [optional plate foam](docs/assembly.md#optional-plate-foam) before joining the PCB and plate. Support each socket from behind when fitting switches.
3. Finish the [printed case](docs/assembly.md#7-join-the-board-and-the-top) or follow the [magnetic assembly and retention test](docs/magnetic.md#build).

| Switch side | Controller side |
| --- | --- |
| ![Populated board with MX switches and encoder](docs/images/pcb-top.jpg) | ![Board, underside with sockets and RP2040](docs/images/pcb-bottom.jpg) |

<details>
<summary>Assembly views and mounting hardware</summary>

| Key side after reflow | Controller side after reflow, before sockets |
| --- | --- |
| ![Key LEDs and capacitors before switches](docs/images/pcb-top-smd.jpg) | ![Controller, side LEDs and hot-swap sockets](docs/images/pcb-bottom-smd.jpg) |
| **Printed top · six insert bosses** | **Printed base · screws and button access** |
| ![Printed top face down](docs/images/top-print.jpg) | ![Underside with screw heads and button holes](docs/images/bottom.jpg) |

| Magnetic frame and rods | Steel plate with six O-rings |
| --- | --- |
| ![Magnet bores](docs/images/magnetic-rods.jpg) | ![O-rings on plate tabs](docs/images/plate-rings.jpg) |

</details>

## Set up Vial

With Vial firmware installed, open [Vial](https://vial.rocks) in Chrome or Edge. If asked to unlock, hold the top-left key and dial together. Keep the dial’s layer-tap binding to retain FN.

[Recovery and firmware builds](docs/firmware.md) · [Troubleshooting](docs/assembly.md#something-is-wrong)

## Use it

![Top view showing the sixteen switches, OLED key legend and volume dial](docs/images/top-down.jpg)

### Default Windows shortcuts

| | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| **Row 1** | Undo | Redo | Copy | Paste |
| **Row 2** | Snip | Task view | Desktop | Lock |
| **Row 3** | Previous | Play/pause | Next | Mic mute |
| **Row 4** | Left | Down | Up | Right |

Turn the dial for volume or tap to mute. Read the OLED down the left column for rows 1–2 and down the right for rows 3–4.

<img src="docs/images/oled-demo.gif" align="right" height="360" alt="The OLED in the emulator">

### Hold the dial for FN

| | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| **Row 1** | Files | Calculator | Task manager | MACRO layer on/off |
| **Row 2** | Record 1 | Play 1 | Record 2 | Play 2 |
| **Row 3** | Menu | Lights on/off | Clipboard | Edge mode |
| **Row 4** | Edge hue | Edge dimmer | Edge brighter | Bootloader |


The MACRO layer adds Home, Page Down, Page Up and End on row 4. Its first three rows send F13–F24, for binding in OBS, Discord, AutoHotkey and so on.

**Settings** · Hold the dial for about 0.7 seconds and release. Turn to select, press to edit, turn to adjust and press to save. Any key exits. Use Flip for an inverted display and Knob dir for reversed rotation.

**Edge lights** have their own cards in the settings menu: off, match the keys, solid, breathe or spin, plus hue and level.

<br clear="right">

To record a temporary macro, hold the dial and press Record 1. Type the sequence, then use Record 1 again to stop. Play 1 replays it. Use Vial for macros that survive unplugging.

## PCB layout

| Front · key side | Back · controller side |
| --- | --- |
| ![Front copper and ground fill](docs/images/layer-1-top.svg) | ![Back copper and ground fill](docs/images/layer-4-bottom.svg) |
| **Inner 1 · LED power, core power and local ground** | **Inner 2 · ground reference** |
| ![In1 copper](docs/images/layer-2-5v.svg) | ![In2 ground](docs/images/layer-3-gnd.svg) |

The closest trace is 0.72 mm from the board edge. The USB data routes stay on the bottom over ground. See the [four copper layers and layout checks](docs/hardware.md#layers) before changing the stack-up.

<details>
<summary>Bare board and silkscreen</summary>

| Bare PCB · key side | Bare PCB · controller side |
| --- | --- |
| ![MSG maker mark, Halo ring and hidden details](docs/images/pcb-top-bare.jpg) | ![Socket footprints and assembly markings](docs/images/pcb-bottom-bare.jpg) |

Look under the display for the ring and targeting reticle. The angled **MSG** monogram sits by the encoder. The bottom edge carries the wake-up message.

</details>

## Design files

[KiCad project](pcb) · [Schematic](production/board/Macropad-schematic.pdf) · [Hardware checks and regeneration](docs/hardware.md) · [SolidCraft cases](case) · [Firmware source](firmware) · [Production files](production)
