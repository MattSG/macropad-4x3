#!/bin/sh
# Build and run the OLED emulator, then make oled-demo.mp4. Needs QMK MSYS gcc, uv and ffmpeg.
# Usage: QMK_HOME=~/qmk_firmware ./build.sh
set -e
cd "$(dirname "$0")"
QMK_HOME=${QMK_HOME:-$HOME/qmk_firmware}
KB=../macropad_4x4
export PATH="/c/QMK_MSYS/mingw64/bin:$PATH"
GCC=${GCC:-gcc}
"$GCC" -O1 -Wall -Wno-unused-function -o emu.exe -include "$KB/config.h" -DOLED_ENABLE -DOLED_TRANSPORT_I2C -DDYNAMIC_MACRO_ENABLE -DDYNAMIC_KEYMAP_ENABLE -DQMK_KEYBOARD_H='"macropad_4x4.h"' \
    -Istubs -I"$KB" -I"$QMK_HOME/drivers/oled" -I"$QMK_HOME/quantum" \
    emu.c "$QMK_HOME/drivers/oled/oled_driver.c" "$KB/macropad_4x4.c" "$KB/keymaps/default/keymap.c" -lm
./emu.exe frames.raw captions.txt
uv run -q --no-project --with pillow python -I make_video.py frames.raw captions.txt oled-demo.mp4
rm -f frames.raw captions.txt emu.exe
