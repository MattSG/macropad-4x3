# Macropad 4x3

A 12-key RGB macropad with a screen that tells you what every key does, and a big knob.

![Mock-up of the macropad with its edge lights on](docs/images/glow.jpg)

- **12 MX keys**, 3-pin or 5-pin switches, with per-key RGB
- **Edge lighting**: 18 side-firing LEDs behind a translucent band, controlled separately from the keys
- **1.54" OLED** showing a live key legend for the active layer, plus a settings menu
- **24 mm knob**: turn, tap and hold are all configurable
- **Vial firmware**: remap keys, knob and macros from the browser, no compiling
- **Printed three-part case**, no visible screws on top, brass inserts underneath, optional steel base
- **USB-C** on the back edge, RP2040 inside

> **Status: not built yet.** Board rev 2 passes all electrical and design-rule checks and the firmware runs in an
> emulator, but nobody has assembled one. The pictures are renders, not photos. Expect to adjust something on the first
> build, and order the minimum board quantity.

| | |
| --- | --- |
| ![Lights off](docs/images/hero.jpg) | ![Top view](docs/images/top-down.jpg) |
| ![Board, top side with assembly notes](docs/images/pcb-top-bare.jpg) | ![Underside: screws, feet and button holes](docs/images/bottom.jpg) |
| ![Board, underside with the RP2040-Zero](docs/images/pcb-bottom.jpg) | ![OLED screens](firmware/emulator/oled-screens.png) |

## Contents

[What you need](#what-you-need) · [Order and print](#order-and-print) · [Build it](#build-it) · [Use it](#use-it) ·
[Repo layout](#repo-layout) · [Assembly guide](docs/assembly.md) · [Steel base](docs/steel-base.md) · [Firmware](docs/firmware.md) · [Hardware notes](docs/hardware.md)

## What you need

![Exploded view: keycaps, knob, top with OLED, switches, PCB, translucent band, base, screws, feet](docs/images/exploded.jpg)

### Main parts

| Qty | Part | Notes |
| --: | --- | --- |
| 1 | PCB | 4-layer, 1.6 mm: [`Macropad-gerbers.zip`](production/Macropad-gerbers.zip) |
| 1 | Waveshare RP2040-Zero | The version **without** pin headers |
| 1 | Waveshare 1.54" OLED module (SSD1309, 128 x 64) | |
| 1 | Alps EC11E15244G1 encoder | 20 mm D-shaft, with push switch |
| 12 | MX switches, 3-pin or 5-pin | Soldered, not hot-swap |
| 12 | 1u keycaps | Drawn with XDA; any MX profile fits |
| 1 | Knob, 24 mm, for a 6 mm D-shaft | Needs an 8 mm recess underneath to clear the encoder nut thread |

### Hardware

| Qty | Part | Notes |
| --: | --- | --- |
| 4 | M2 x 3 mm brass heat-set insert, 3.5 mm outside diameter | Go into the top part, 3.2 mm holes |
| 4 | M2 x 10 mm button-head screw (ISO 7380) | M2 x 0.4 thread. No longer than 10 mm, or it pushes through the top |
| 4 | 8 mm stick-on rubber feet, at least 2 mm tall | Sit in 0.9 mm recesses |
| 1 | Base, band and top, 3D printed | See [Case](#order-and-print) |
| 5 | Thin stranded wires, about 60 mm (30 AWG) | OLED to PCB |
| – | Thin double-sided tape or a little glue | Holds the OLED under the top |

### Board components

| Qty | Ref | Part | Package |
| --: | --- | --- | --- |
| 12 | LED1–LED12 | OPSCO SK6812MINI-012 (LCSC C2886570) | 3.7 x 3.5 mm |
| 12 | D1–D12 | 1N4148W | SOD-123 |
| 18 | LED13–LED30 | OPSCO SK6812SIDE-A-S, side-firing (LCSC C5378737) | 4.0 x 1.6 mm |
| 31 | C1–C12, C14–C32 | 100 nF ceramic | 0603 |
| 1 | C13 | 4.7 µF 10 V ceramic | 1206 |
| 1 | R1 | 330 Ω | 0603 |
| 2 | R2, R3 | 4.7 kΩ (leave out if your OLED module already has I²C pull-ups) | 0603 |
| 1 | F1 | 0.5 A resettable fuse, 1206L050 | 1206 |
| 1 | U2 | SN74AHCT1G125DBVR | SOT-23-5 |

The same list as a spreadsheet: [`Macropad-bom.csv`](production/Macropad-bom.csv).

### Tools

Soldering iron with a fine tip, solder, flux, tweezers, 1.3 mm hex key (M2 button head), flush cutters, wire strippers, multimeter.
Hot air or a hot plate makes the LEDs much easier.

## Order and print

**PCB.** Upload [`Macropad-gerbers.zip`](production/Macropad-gerbers.zip) to JLCPCB or similar: 4 layers, 1.6 mm,
any colour, everything else default.

**Case.** 0.2 mm layers, no supports. The files are saved in print orientation.

| Part | Material | Size |
| --- | --- | --- |
| [`Base.3mf`](production/Base.3mf) | Opaque PLA or PETG | 124.5 x 79.6 x 8 mm |
| [`Band.3mf`](production/Band.3mf) | **Translucent**: natural or clear PETG or PLA | 124.5 x 79.6 x 5.5 mm |
| [`Top.3mf`](production/Top.3mf) | Opaque PLA or PETG | 124.5 x 79.6 x 5.4 mm |

**Optional steel base.** A 2 mm laser-cut plate replaces the printed floor and adds about 130 g. The files, order settings for
JLCPCB's sheet metal service and fitting steps are in [docs/steel-base.md](docs/steel-base.md).

| | |
| --- | --- |
| ![Steel plate, printed frame and countersunk screws](docs/images/steel-base.jpg) | ![Underside with flush screws](docs/images/steel-underside.jpg) |

## Build it

The [assembly guide](docs/assembly.md) has every step with pictures. In short:

1. Solder the small parts on both sides, then the RP2040-Zero.
2. Flash it and check that it works **before** the switches go on.
3. Melt the four inserts into the top part.
4. Prepare the OLED module, wire it and fix it under the top part.
5. Fit the encoder and switches, and solder them.
6. Stack base, band and top, four screws from below, then feet, keycaps and knob.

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

## Repo layout

| Folder | Contents |
| --- | --- |
| [`production/`](production) | Everything to order, print and flash: Gerbers, BOM, 3MF, UF2, schematic PDF, steel base option |
| [`pcb/`](pcb) | KiCad 10 project |
| [`case/`](case) | SolidCraft case and assembly, STEP exports, the scripts that build them |
| [`firmware/`](firmware) | QMK/Vial keyboard, OLED emulator, font and icon tools |
| [`docs/`](docs) | Guides and images |
