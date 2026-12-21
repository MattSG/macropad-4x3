// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
#include QMK_KEYBOARD_H

enum layers { BASE, FN, MACRO, EXTRA };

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
    // Hold the knob: apps and system, RGB, MACRO layer toggle, menu, bootloader.
    [FN] = LAYOUT(
        G(KC_E),      KC_CALC,  TASKMGR,  TG(MACRO),
        G(KC_V),      G(KC_DOT), C(S(KC_T)), G(KC_SPC),
        KC_MENU_OPEN, RM_TOGG,  RM_NEXT,  QK_BOOT,
        _______
    ),
    // F13-F24 for app-specific bindings (OBS, Discord, AutoHotkey, ...); knob-hold + top-right key toggles it.
    [MACRO] = LAYOUT(
        KC_F13,  KC_F14,  KC_F15,  KC_F16,
        KC_F17,  KC_F18,  KC_F19,  KC_F20,
        KC_F21,  KC_F22,  KC_F23,  KC_F24,
        KNOB
    ),
    // Spare layer for VIA/Vial or your own keymap.
    [EXTRA] = LAYOUT(
        _______, _______, _______, _______,
        _______, _______, _______, _______,
        _______, _______, _______, _______,
        _______
    ),
};
