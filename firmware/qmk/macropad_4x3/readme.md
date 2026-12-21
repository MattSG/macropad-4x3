# Macropad 4x3

4x3 MX macropad with per-key RGB (SK6812MINI-012), EC11 knob and 1.54" SSD1309 OLED, on a Waveshare RP2040-Zero.

* Hardware: https://github.com/MattSG/macropad-4x3

Build (copy this folder to `qmk_firmware/keyboards/macropad_4x3` first):

    qmk compile -kb macropad_4x3 -km default

Bootloader: double-tap RESET through the tray pin hole, hold BOOT while plugging in, hold the top-left key
while plugging in (bootmagic), or knob-hold + bottom-right key (`QK_BOOT`).
