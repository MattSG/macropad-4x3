// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
#include QMK_KEYBOARD_H

// Knob: tap = mute, hold = FN layer, hold ~0.7 s alone and release = OLED menu.
// Turning is set per layer in encoder_map below: volume, or RGB brightness while the knob is held.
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
        KC_LEFT, KC_DOWN, KC_UP, KC_RGHT,
        KNOB
    ),
    // F13-F24 for app-specific bindings (OBS, Discord, AutoHotkey, ...); knob-hold + top-right key toggles it.
    [MACRO] = LAYOUT(
        KC_F13,  KC_F14,  KC_F15,  KC_F16,
        KC_F17,  KC_F18,  KC_F19,  KC_F20,
        KC_F21,  KC_F22,  KC_F23,  KC_F24,
        KC_HOME, KC_PGDN, KC_PGUP, KC_END,
        KNOB
    ),
    // Hold the knob: apps, MACRO layer toggle; record/play two keystroke macros (REC again stops);
    // menu, lights, clipboard history, bootloader.
    [FN] = LAYOUT(
        G(KC_E),      KC_CALC,  TASKMGR,  TG(MACRO),
        DM_REC1,      DM_PLY1,  DM_REC2,  DM_PLY2,
        KC_MENU_OPEN, RM_TOGG,  G(KC_V),  EDGE_MODE,
        EDGE_HUE, EDGE_DOWN, EDGE_UP, QK_BOOT,
        _______
    ),
    // Spare layer for your own keys (Vial).
    [EXTRA] = LAYOUT(
        _______, _______, _______, _______,
        _______, _______, _______, _______,
        _______, _______, _______, _______,
        _______, _______, _______, _______,
        _______
    ),
};

// Knob turn per layer: {counter-clockwise, clockwise}. Transparent layers use BASE's.
const uint16_t PROGMEM encoder_map[][NUM_ENCODERS][NUM_DIRECTIONS] = {
    [BASE]  = {ENCODER_CCW_CW(KC_VOLD, KC_VOLU)},
    [MACRO] = {ENCODER_CCW_CW(_______, _______)},
    [FN]    = {ENCODER_CCW_CW(RM_VALD, RM_VALU)},
    [EXTRA] = {ENCODER_CCW_CW(_______, _______)},
};
