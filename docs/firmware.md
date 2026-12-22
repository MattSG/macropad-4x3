# Firmware

QMK keyboard for the RP2040, in [`firmware/macropad_4x3`](../firmware/macropad_4x3). Two ready-made builds with the same keymap:

- [`macropad_4x3_vial.uf2`](../production/firmware/macropad_4x3_vial.uf2): recommended, configurable with Vial
- [`macropad_4x3_default.uf2`](../production/firmware/macropad_4x3_default.uf2): plain QMK

Rev 4.1 needs the 40 ms startup delay in these builds. The same firmware works on Rev 4. The [frame limiter](power.md) covers every mode including Vial direct RGB writes.

## Flash

Enter the bootloader any of these ways, then copy the UF2 to the `RPI-RP2` drive:

- Hold the knob and press the bottom-right key
- Double-tap RESET through the hole in the base
- Hold BOOT, or the top-left key, while plugging in

## Vial

Open [vial.rocks](https://vial.rocks) or the desktop app. The layout is built into the firmware, so there is nothing to load.
Unlock with the top-left key plus the knob.

You can change keys, layers, macros, tap dance, combos and lighting. The knob has three entries per layer: turn left, turn right and
click. Keep a layer-tap such as `LT(2, key)` on the click, or holding the knob will no longer reach FN and the menu.

Layers: 0 BASE, 1 MACRO, 2 FN, 3 EXTRA (empty, for you).

## Screen

![OLED screens from the emulator](../firmware/emulator/oled-screens.png)

- **Home:** layer name and knob function at the top, then all 12 keys. The names follow the live keymap, so Vial changes show up.
  After a knob turn or click the header shows what was sent.
- **Idle:** starfield after 30 s, off after 2 min.

**Settings menu** (hold the knob about 0.7 s and release): turn to pick a card, push to edit, turn, push to save. Any key leaves.
Cards: lights, effect, brightness, hue, saturation, speed, edge lights, edge hue, edge level, screen brightness, knob preset (Vial build), knob direction, flip,
start-up layer, bootloader, exit. Settings survive unplugging.

## Edge lights

For editions 2 and 3. Edition 1 uses the same firmware; set the mode to Off.

The 18 edge LEDs do not follow the key effects unless you ask them to. Set them in the menu, or put these on keys or the knob in Vial:

| Setting | Vial key | Values |
| --- | --- | --- |
| Mode | `EDGE_MODE` | Off, Match (same as the keys), Solid, Breathe, Spin |
| Hue | `EDGE_HUE` | Solid, Breathe and Spin colour |
| Level | `EDGE_UP`, `EDGE_DOWN` | Own brightness |

Turning the key brightness to 0 leaves the edge on. The lights on/off key turns off everything.

## Record a macro on the pad

Hold the knob and press **Rec 1**: the keys turn red. Type, then press **Rec 1** again. **Play 1** replays it. Slot 2 works the same.
These are lost when unplugged; for permanent macros use Vial.

## Build

Copy `firmware/macropad_4x3` into `keyboards/`, then:

```sh
qmk compile -kb macropad_4x3 -km default   # in qmk_firmware
make macropad_4x3:vial                     # in a vial-qmk checkout
```

## Emulator and assets

- [`emulator/build.sh`](../firmware/emulator/build.sh) compiles QMK's real OLED driver with this keyboard's code for the PC and records a tour
  ([video](../firmware/emulator/oled-demo.mp4)).
- `tools/make_fonts.py` packs the X11 Helvetica fonts into `fonts.h`; `tools/make_bitmaps.py` generates the menu icons.
