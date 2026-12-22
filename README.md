# Macropad 4×4 · Rev 6 layout study

> **Unrouted prototype. Do not order or flash.** The inherited production files, firmware, magnetic plates and assembly instructions are for the [preserved 4×3 revision](https://github.com/MattSG/macropad-4x3/tree/rev5-direct).

![16-key face with a separate OLED and dial column](docs/images/rev6-face.jpg)

Sixteen hot-swap MX keys sit on a 19.05 mm square grid. The 1.54-inch vertical OLED and 24 mm push dial share a centreline. The lower-right corner follows the dial. The display is blank until the 16-key firmware is ready.

![Printed case layout with the edge diffuser](docs/images/rev6-angle.jpg)

## Inspect the design

- [KiCad project](pcb/Macropad-4x4.kicad_pro) · [Placement](pcb/Macropad-4x4.kicad_pcb) · [Schematic](pcb/Macropad-4x4.kicad_sch)
- [SolidCraft assembly](case/Rev6.sc) · [Populated PCB STEP](case/Rev6.step)
- The printed enclosure measures 135.50 × 99.46 × 14.60 mm without feet or controls. The PCB measures 105 × 86.05 mm.
- GP15 carries the fourth row. The knob retains its separate push input. The LED chain runs through LED1–12, LED31–34 and then the optional edge LEDs LED13–30. C55–58 decouple the added key LEDs.

## Validation and open work

The 162 electrical footprints pass the pin check. The board-derived schematic passes ERC and matches the placement. KiCad reports **414 unconnected items**. Copper routing, planes, signal and current checks, firmware, LED budget, magnetic mount and manufacturing outputs remain open.

Both printed-case clearance fixtures show only the expected switch clips and insert contacts. The display still uses provisional foam supports. Check cable clearance, printed tolerances and physical fit on a prototype.

## Rebuild the study

Use KiCad 10 Python for the PCB scripts. The placement generator resets the board and should only be used to restart the study. Run the schematic generator from the pcb directory. For CAD, export the PCB STEP with a 30 × 97 mm user origin, then run the enclosure, assembly and fit scripts from the case directory. Run SolidCraft on CheckGlow.json and CheckOpaque.json. Render the two views from the repository root with `python docs/make_images.py rev6-face`.
