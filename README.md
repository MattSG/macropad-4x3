# 4 x 3 RGB macropad

Twelve MX keys (4 x 3, 19.05 mm pitch) with per-key RGB, a flush portrait 1.54" 128 x 64 OLED and a 24 mm
knurled volume knob below it, USB-C on the top edge. QMK firmware: turn the knob for volume, tap to mute,
hold for the FN layer, hold and release for the OLED menu. Default keys are everyday shortcuts (undo/redo/copy/paste,
snip, task view, desktop, lock, media, mic mute); a MACRO layer sends F13-F24; two keystroke macros can be recorded
on the pad. The OLED shows what every key does on the active layer. Vial-compatible: remap keys, edit macros, tap
dance and combos in the Vial app.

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
| Firmware | `firmware/qmk/` (QMK keyboard, prebuilt UF2, OLED emulator + demo video) |

## Electronics

- 4-layer 1.6 mm board: F.Cu/B.Cu signals with GND pours, In1 GND plane, In2 fused 5 V RGB plane.
  JLCPCB standard 4-layer rules live in `Macropad.kicad_dru`, including "no drilled vias in component pads".
- **RP2040-Zero** on the underside handles USB-C (CC resistors, regulation).
- **RGB:** 12 x OPSCO SK6812MINI-012 (pin 1 DIN, 2 VDD, 3 DOUT, 4 GND; VDD 3.7-5.5 V; 12 mA/channel).
  Land pattern follows the datasheet (section 6). Data goes GP27 -> SN74AHCT1G125 (VIH needs 0.7*VDD)
  -> 330 ohm -> chain. 100 nF per LED, 4.7 uF reservoir, 0.5 A PTC. QMK caps brightness at 96/255
  (about 0.27 A full white across all 12).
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
The PCB is held by four M2 x 10 button-head screws from underneath (recessed heads) into M2 nuts on top of the PCB
(M2, not M2.5: an M2.5 nut on the two bottom holes would almost touch the bottom-row switch housings). The
plate is carried by the soldered plate-mount switches. The OLED glass locates in a 27.52 x 42.34 mm aperture
and sits flush, with the module PCB against the plate underside (tape or glue). Check glass thickness against
your module: a 1.5 mm plate assumes about 1.5 mm glass.
Two 2 mm pin holes in the tray floor (with 3.6 mm lead-ins) sit under the RP2040-Zero BOOT and RESET buttons
(`Case-button-holes.png`): poke a paperclip in to press them with the case closed. The module silk says which is which.

## Firmware (QMK)

`firmware/qmk/macropad_4x3/` is a QMK keyboard (RP2040, custom matrix so the knob push is a normal key,
WS2812 PIO driver, SSD1309 OLED on I2C0 at 400 kHz). Prebuilt: `firmware/qmk/macropad_4x3_vial.uf2` (Vial, recommended)
and `firmware/qmk/macropad_4x3_default.uf2` (plain QMK, same keymap).

Flash: double-tap RESET through the tray pin hole (or hold BOOT while plugging in, or hold the top-left key
while plugging in), then drop the UF2 on the RPI-RP2 drive. Knob-hold + bottom-right key also enters the bootloader.

| Input | Action |
| --- | --- |
| BASE row 1 | undo, redo, copy, paste |
| BASE row 2 | snip (Win+Shift+S), task view, show desktop, lock |
| BASE row 3 | previous, play/pause, next, mic mute (Win+Alt+K) |
| Knob turn | volume; per layer and per direction in Vial, or a preset from the OLED menu (vol, scroll, track, zoom, screen, light) |
| Knob tap | mute |
| Knob hold (FN) | row 1: files, calculator, task manager, MACRO toggle; row 2: REC 1, PLAY 1, REC 2, PLAY 2; row 3: menu, RGB on/off, clipboard history, bootloader; turning sets RGB brightness |
| Knob hold ~0.7 s alone, release | OLED settings menu |
| MACRO layer | F13-F24 for app-bound macros (toggle with FN + top-right, or make it the start-up layer) |
| Record a macro | FN + REC 1 (keys turn red, screen blinks REC 1), type it, FN + REC 1 again; FN + PLAY 1 replays. Slot 2 likewise. Kept until unplugged; the knob is not recorded |

Layers are BASE, MACRO, FN, EXTRA: FN sits above MACRO so holding the knob still reaches FN while MACRO is on.

OLED screens (portrait 64 x 128): boot splash; home is a **key legend**: a header with the layer and what the
knob turn does (for a moment after a turn or click, the action it just sent; a blinking Rec while recording),
then all 12 keys by name in three row groups, the pressed key inverted. Names come from the live keymap, so
keys remapped in Vial show their new action (shortcuts by name, other combos as e.g. `CS+T`, Vial macros as
`Macro n`). Holding the knob shows the FN layer. Starfield after 30 s idle, off at 2 min. Text is the X11
Helvetica bitmap font (8 px, bold, 14 px), packed into `macropad_4x3/fonts.h` by `firmware/qmk/tools/make_fonts.py`.

**Settings menu:** a card carousel, one setting per screen with a pixel icon, its name, the value in big type,
a slider for numbers and position dots; cards slide in as you turn. Push to edit (the value inverts), turn to
change, push to save; any key leaves. Cards: lights, effect, brightness, hue, saturation, speed, screen
brightness, knob turn preset (Vial build), knob direction, flip, start-up layer, bootloader (asks "SURE?" first),
exit. Settings live in EEPROM. RGB is capped at 96/255 (about 0.27 A full white, under the 0.5 A PTC).

Menu icons are generated into `macropad_4x3/bitmaps.h` by `firmware/qmk/tools/make_bitmaps.py`.

**Vial:** flash `macropad_4x3_vial.uf2` and open the Vial app (vial.rocks or desktop); the board definition is
built into the firmware, so nothing to load. Keys, layers, Vial macros, tap dance, combos and RGB (VialRGB) are
editable; the OLED menu button is the custom key MENU. Unlock combo: top-left key + knob. The knob is
fully editable per layer: turn left, turn right and click (`3,0` in the matrix). The OLED menu's knob card
writes its presets into the BASE layer of the same map and shows "Custom" for any other pair. Keep a layer-tap
such as LT(2, key) on the click if you want knob-hold to go on reaching FN and the menu.

Build: copy `firmware/qmk/macropad_4x3` to `qmk_firmware/keyboards/` and run
`qmk compile -kb macropad_4x3 -km default`; for Vial, copy it into a
[vial-qmk](https://github.com/vial-kb/vial-qmk) checkout and run `make macropad_4x3:vial`.

**Emulator:** `firmware/qmk/emulator/build.sh` compiles QMK's real `oled_driver.c` with this keyboard's code
for the PC, decodes the SSD1306 stream into a panel and renders a scripted tour to
`firmware/qmk/emulator/oled-demo.mp4` (stills in `oled-screens.png`).

## Verification

KiCad 10: 0 ERC, 0 DRC, 0 unconnected, 0 schematic-parity issues. SolidCraft: tray and plate are closed
solids with no interference; in the full assembly only expected model overlaps remain (switch clips in the plate,
stems inside the solid keycap models). QMK: lint passes, builds with 0 warnings, OLED/menu code exercised in the
emulator. Still needs a prototype: fit, OLED glass height and orientation (menu has FLIP), knob direction (menu has
DIR), USB current.

## References

- [RP2040-Zero](https://www.waveshare.com/wiki/RP2040-Zero)
- [OPSCO SK6812MINI-012 (LCSC C2886570)](https://jlcpcb.com/partdetail/SK6812mini-012/C2886570)
- [TI SN74AHCT1G125](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf)
- [Alps EC11E15244G1](https://tech.alpsalpine.com/e/products/detail/EC11E15244G1/)
- [Waveshare 1.54inch OLED Module](https://www.waveshare.com/wiki/1.54inch_OLED_Module)
- Cherry MX 3D model: [kiswitch](https://github.com/kiswitch/kiswitch)
- [JLCPCB capabilities](https://jlcpcb.com/capabilities/Capabilities?type=1)
