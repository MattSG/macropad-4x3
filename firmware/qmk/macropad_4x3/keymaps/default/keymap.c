// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
#include QMK_KEYBOARD_H

enum layers { BASE, FN, CTRL, EXTRA };

// Knob: tap = mute, hold = FN layer, hold ~0.7 s alone and release = OLED menu.
// Turning follows the knob mode set in the menu (volume by default); with the knob held it sets RGB brightness.
#define KNOB LT(FN, KC_MUTE)

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    // F13-F24: bind them to anything in your apps (OBS, Discord, AutoHotkey, ...).
    [BASE] = LAYOUT(
        KC_F13,  KC_F14,  KC_F15,  KC_F16,
        KC_F17,  KC_F18,  KC_F19,  KC_F20,
        KC_F21,  KC_F22,  KC_F23,  KC_F24,
        KNOB
    ),
    // Hold the knob: media, RGB, layer toggle, menu and bootloader.
    [FN] = LAYOUT(
        KC_MPRV, KC_MPLY, KC_MNXT, TG(CTRL),
        RM_TOGG, RM_PREV, RM_NEXT, RM_HUEU,
        KC_MENU_OPEN, KC_MSTP, _______, QK_BOOT,
        _______
    ),
    // Ctrl+F13-F24, toggled with knob-hold + top-right key.
    [CTRL] = LAYOUT(
        C(KC_F13), C(KC_F14), C(KC_F15), C(KC_F16),
        C(KC_F17), C(KC_F18), C(KC_F19), C(KC_F20),
        C(KC_F21), C(KC_F22), C(KC_F23), C(KC_F24),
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
