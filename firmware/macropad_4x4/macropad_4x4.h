// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include "quantum.h"

// FN sits above MACRO so the knob still reaches FN (and the MACRO toggle) while MACRO is on.
enum macropad_layers { BASE, MACRO, FN, EXTRA };

enum macropad_keycodes {
    KC_MENU_OPEN = QK_KB_0, // open the OLED settings menu
    EDGE_MODE,              // edge lights: next mode, next hue, brighter, dimmer
    EDGE_HUE,
    EDGE_UP,
    EDGE_DOWN,
};
