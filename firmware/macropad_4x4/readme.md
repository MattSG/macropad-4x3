# Macropad 4x4

4x4 MX macropad with per-key RGB (SK6812MINI-012), EC11 knob and 1.54" SSD1309 OLED, on a RP2040.

* Hardware: https://github.com/MattSG/macropad-4x3/tree/rev6-4x4

Build (copy this folder to `qmk_firmware/keyboards/macropad_4x4` first):

    qmk compile -kb macropad_4x4 -km default

Bootloader: double-tap RESET through the tray pin hole, hold BOOT while plugging in, hold the top-left key
while plugging in (bootmagic), or knob-hold + bottom-right key (`QK_BOOT`).
