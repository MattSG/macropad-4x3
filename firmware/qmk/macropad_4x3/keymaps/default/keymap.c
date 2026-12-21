// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
#include QMK_KEYBOARD_H

// Knob: tap = mute, hold = FN layer, hold ~0.7 s alone and release = OLED menu.
// Turning follows the knob mode set in the menu (volume by default); with the knob held it sets RGB brightness.
#define KNOB LT(FN, KC_MUTE)
#define MICMUTE G(A(KC_K))   // Windows 11 / Teams: toggle microphone
#define SNIP    G(S(KC_S))   // Snipping Tool region capture
#define TASKMGR C(S(KC_ESC))

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    // Everyday utility (Windows): editing, window/desktop, media + mic.
    [BASE] = LAYOUT(
        C(KC_Z),  C(KC_Y),   C(KC_C),   C(KC_V),
        SNIP,     G(KC_TAB), G(KC_D),   G(KC_L),
        KC_MPRV,  KC_MPLY,   KC_MNXT,   MICMUTE,
        KNOB
    ),
    // F13-F24 for app-specific bindings (OBS, Discord, AutoHotkey, ...); knob-hold + top-right key toggles it.
    [MACRO] = LAYOUT(
        KC_F13,  KC_F14,  KC_F15,  KC_F16,
        KC_F17,  KC_F18,  KC_F19,  KC_F20,
        KC_F21,  KC_F22,  KC_F23,  KC_F24,
        KNOB
    ),
    // Hold the knob: apps, MACRO layer toggle; record/play two keystroke macros (REC again stops);
    // menu, lights, clipboard history, bootloader.
    [FN] = LAYOUT(
        G(KC_E),      KC_CALC,  TASKMGR,  TG(MACRO),
        DM_REC1,      DM_PLY1,  DM_REC2,  DM_PLY2,
        KC_MENU_OPEN, RM_TOGG,  G(KC_V),  QK_BOOT,
        _______
    ),
    // Spare layer for your own keys (Vial).
    [EXTRA] = LAYOUT(
        _______, _______, _______, _______,
        _______, _______, _______, _______,
        _______, _______, _______, _______,
        _______
    ),
};
