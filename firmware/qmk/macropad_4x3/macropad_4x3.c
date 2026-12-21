// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
//
// Keyboard-level behaviour: OLED screens (boot splash, bongo cat / info home, menu, screensaver), the on-screen
// settings menu driven by the knob, knob modes, and per-layer key lighting.
#include QMK_KEYBOARD_H
#include <stdio.h>
#include <math.h>
#include "macropad_4x3.h"
#ifdef OLED_ENABLE
#    include "bitmaps.h"
#    include "glcdfont.c" // QMK's 6x8 font, for text at any pixel position and at 2x
#endif

// ---------------------------------------------------------------- persistent settings

typedef union {
    uint32_t raw;
    struct {
        uint8_t knob_mode : 3;
        bool    knob_reverse : 1;
        bool    oled_flip : 1;
        uint8_t oled_level : 4; // brightness = level * 17
        bool    home_info : 1;  // home screen: false = bongo cat, true = info/dial
    };
} kb_config_t;

static kb_config_t cfg;

enum knob_modes { KNOB_VOLUME, KNOB_SCROLL, KNOB_TRACK, KNOB_ZOOM, KNOB_SCREEN, KNOB_MODE_COUNT };
static const char *const knob_mode_names[] = {"VOL", "SCRL", "TRCK", "ZOOM", "SCRN"};
static const uint16_t knob_mode_codes[][2] = {
    // {counter-clockwise, clockwise}
    {KC_VOLD, KC_VOLU}, {MS_WHLD, MS_WHLU}, {KC_MPRV, KC_MNXT}, {C(KC_MINS), C(KC_EQL)}, {KC_BRID, KC_BRIU},
};

void eeconfig_init_kb(void) {
    cfg.raw          = 0;
    cfg.knob_mode    = KNOB_VOLUME;
    cfg.oled_level   = 6;
    eeconfig_update_kb(cfg.raw);
    eeconfig_init_user();
}

// ---------------------------------------------------------------- state

static const char *const layer_names[] = {"BASE", "FN", "CTRL", "EXTRA"};
static char     last_action[11] = "READY";
static int16_t  knob_position;       // virtual dial angle, 30 detents per turn
static uint32_t key_count;
static uint8_t  history[30];         // key presses per 2 s bucket, last minute
static uint32_t history_bucket;      // bucket index of history[0]
static bool     menu_open;
static bool     menu_editing;
static uint8_t  menu_item;
static int8_t   menu_slide;          // direction of the last move, for the card slide-in
static uint16_t menu_slide_time;
static uint8_t  cat_paw;             // paw last brought down: 1 left, 2 right
static uint32_t cat_paw_time;
static uint16_t knob_hold_timer;
static bool     knob_hold_used;

static void advance_history(void) {
    uint32_t now = timer_read32() / 2000;
    for (; history_bucket < now; history_bucket++) {
        memmove(history + 1, history, sizeof(history) - 1);
        history[0] = 0;
    }
}

static void note_keypress(void) {
    advance_history();
    if (history[0] < 255) history[0]++;
    key_count++;
    cat_paw      = cat_paw == 1 ? 2 : 1;
    cat_paw_time = timer_read32();
}

void keyboard_pre_init_kb(void) {
    // SSD1309 RES#: hold low briefly, then release before oled_init() runs.
    gpio_set_pin_output(OLED_RESET_PIN);
    gpio_write_pin_low(OLED_RESET_PIN);
    wait_ms(10);
    gpio_write_pin_high(OLED_RESET_PIN);
    keyboard_pre_init_user();
}

void keyboard_post_init_kb(void) {
    cfg.raw = eeconfig_read_kb();
    if (cfg.knob_mode >= KNOB_MODE_COUNT) cfg.knob_mode = KNOB_VOLUME;
    if (cfg.oled_level == 0) cfg.oled_level = 6;
#ifdef OLED_ENABLE
    oled_set_brightness(cfg.oled_level * 17);
#endif
    history_bucket = timer_read32() / 2000;
    keyboard_post_init_user();
}

// ---------------------------------------------------------------- key names for the OLED

static void describe(uint16_t keycode, char *out) {
    bool ctrl = false;
    if (IS_QK_MODS(keycode)) {
        ctrl    = QK_MODS_GET_MODS(keycode) & MOD_LCTL;
        keycode = QK_MODS_GET_BASIC_KEYCODE(keycode);
    }
    if (IS_QK_LAYER_TAP(keycode)) keycode = QK_LAYER_TAP_GET_TAP_KEYCODE(keycode);
    const char *name = NULL;
    switch (keycode) {
        case KC_VOLU: name = "VOL +"; break;
        case KC_VOLD: name = "VOL -"; break;
        case KC_MUTE: name = "MUTE"; break;
        case KC_MPLY: name = "PLAY"; break;
        case KC_MNXT: name = "NEXT"; break;
        case KC_MPRV: name = "PREV"; break;
        case KC_MSTP: name = "STOP"; break;
        case KC_BRIU: name = "SCRN +"; break;
        case KC_BRID: name = "SCRN -"; break;
        case MS_WHLU: name = "SCRL UP"; break;
        case MS_WHLD: name = "SCRL DN"; break;
        case KC_EQL: name = ctrl ? "ZOOM +" : "="; break;
        case KC_MINS: name = ctrl ? "ZOOM -" : "-"; break;
        case QK_BOOT: name = "BOOT"; break;
        case QK_RGB_MATRIX_TOGGLE ... QK_RGB_MATRIX_SPEED_DOWN: name = "RGB"; break;
        case QK_TOGGLE_LAYER ... QK_TOGGLE_LAYER_MAX: name = "LAYER"; break;
    }
    if (name) {
        snprintf(out, 11, "%s", name);
    } else if (keycode >= KC_F13 && keycode <= KC_F24) {
        snprintf(out, 11, "%sF%d", ctrl ? "CTRL+" : "", 13 + keycode - KC_F13);
    } else {
        snprintf(out, 11, "0x%04X", keycode);
    }
}

// ---------------------------------------------------------------- menu

enum menu_items { M_RGB, M_EFFECT, M_BRIGHT, M_HUE, M_SAT, M_SPEED, M_OLED, M_KNOB, M_REVERSE, M_FLIP, M_HOME, M_DEFAULT, M_BOOT, M_EXIT, M_COUNT };
static bool menu_item_is_value(uint8_t item) {
    return item == M_EFFECT || item == M_BRIGHT || item == M_HUE || item == M_SAT || item == M_SPEED || item == M_OLED || item == M_KNOB;
}

static void open_menu(bool open) {
    menu_open    = open;
    menu_editing = false;
    if (open) menu_item = 0;
#ifdef OLED_ENABLE
    oled_clear();
#endif
}

// One menu card: name, short value (big text), optional slider 0-255 (-1 = none), hint, icon.
typedef struct {
    const char    *name, *hint;
    char           value[6];
    int16_t        slider;
    const uint8_t *icon;
} menu_card_t;

static menu_card_t menu_card(uint8_t item) {
    menu_card_t c = {.slider = -1, .hint = menu_item_is_value(item) ? (menu_editing ? "push: save" : "push: edit") : "push: swap"};
    switch (item) {
        case M_RGB: c.name = "LIGHTS", c.icon = icon_lights, snprintf(c.value, 6, "%s", rgb_matrix_is_enabled() ? "ON" : "OFF"); break;
        case M_EFFECT:
            c.name = "EFFECT", c.icon = icon_effect, snprintf(c.value, 6, "%d", rgb_matrix_get_mode());
            c.slider = (rgb_matrix_get_mode() - 1) * 255 / MAX(RGB_MATRIX_EFFECT_MAX - 2, 1);
            break;
        case M_BRIGHT:
            c.name = "BRIGHTNESS", c.icon = icon_bright, c.slider = rgb_matrix_get_val() * 255 / RGB_MATRIX_MAXIMUM_BRIGHTNESS;
            snprintf(c.value, 6, "%d%%", rgb_matrix_get_val() * 100 / RGB_MATRIX_MAXIMUM_BRIGHTNESS);
            break;
        case M_HUE: c.name = "HUE", c.icon = icon_hue, c.slider = rgb_matrix_get_hue(), snprintf(c.value, 6, "%d", rgb_matrix_get_hue() * 360 / 256); break;
        case M_SAT: c.name = "SATURATION", c.icon = icon_sat, c.slider = rgb_matrix_get_sat(), snprintf(c.value, 6, "%d%%", rgb_matrix_get_sat() * 100 / 255); break;
        case M_SPEED: c.name = "SPEED", c.icon = icon_speed, c.slider = rgb_matrix_get_speed(), snprintf(c.value, 6, "%d%%", rgb_matrix_get_speed() * 100 / 255); break;
        case M_OLED: c.name = "SCREEN", c.icon = icon_screen, c.slider = cfg.oled_level * 17, snprintf(c.value, 6, "%d%%", cfg.oled_level * 100 / 15); break;
        case M_KNOB:
            c.name = "KNOB MODE", c.icon = icon_knob, snprintf(c.value, 6, "%s", knob_mode_names[cfg.knob_mode]);
            c.slider = cfg.knob_mode * 255 / (KNOB_MODE_COUNT - 1);
            break;
        case M_REVERSE: c.name = "KNOB DIR", c.icon = icon_dir, snprintf(c.value, 6, "%s", cfg.knob_reverse ? "REV" : "FWD"); break;
        case M_FLIP: c.name = "FLIP", c.icon = icon_flip, snprintf(c.value, 6, "%s", cfg.oled_flip ? "ON" : "OFF"); break;
        case M_HOME: c.name = "HOME", c.icon = icon_home, snprintf(c.value, 6, "%s", cfg.home_info ? "INFO" : "CAT"); break;
        case M_DEFAULT: c.name = "START", c.icon = icon_layer, snprintf(c.value, 6, "%s", get_highest_layer(default_layer_state) ? "CTRL" : "BASE"); break;
        case M_BOOT:
            c.name = "BOOTLOADER", c.icon = icon_boot, c.hint = menu_editing ? "push again" : "push: flash";
            snprintf(c.value, 6, "%s", menu_editing ? "SURE?" : "");
            break;
        default: c.name = "EXIT", c.icon = icon_exit, c.hint = "push: close", c.value[0] = 0; break;
    }
    return c;
}

static void menu_adjust(int8_t step) {
    switch (menu_item) {
        case M_BOOT: menu_editing = false; break; // turning cancels the confirm
        case M_EFFECT: step > 0 ? rgb_matrix_step() : rgb_matrix_step_reverse(); break;
        case M_BRIGHT: step > 0 ? rgb_matrix_increase_val() : rgb_matrix_decrease_val(); break;
        case M_HUE: step > 0 ? rgb_matrix_increase_hue() : rgb_matrix_decrease_hue(); break;
        case M_SAT: step > 0 ? rgb_matrix_increase_sat() : rgb_matrix_decrease_sat(); break;
        case M_SPEED: step > 0 ? rgb_matrix_increase_speed() : rgb_matrix_decrease_speed(); break;
        case M_OLED:
            cfg.oled_level = step > 0 ? MIN(cfg.oled_level + 1, 15) : MAX(cfg.oled_level - 1, 1);
#ifdef OLED_ENABLE
            oled_set_brightness(cfg.oled_level * 17);
#endif
            eeconfig_update_kb(cfg.raw);
            break;
        case M_KNOB:
            cfg.knob_mode = (cfg.knob_mode + KNOB_MODE_COUNT + step) % KNOB_MODE_COUNT;
            eeconfig_update_kb(cfg.raw);
            break;
    }
}

static void menu_select(void) {
    if (menu_item_is_value(menu_item)) {
        menu_editing = !menu_editing;
        return;
    }
    if (menu_item == M_BOOT && !menu_editing) {
        menu_editing = true; // ask first
        return;
    }
    switch (menu_item) {
        case M_RGB: rgb_matrix_toggle(); break;
        case M_REVERSE:
            cfg.knob_reverse = !cfg.knob_reverse;
            eeconfig_update_kb(cfg.raw);
            break;
        case M_FLIP:
            cfg.oled_flip = !cfg.oled_flip;
            eeconfig_update_kb(cfg.raw);
#ifdef OLED_ENABLE
            oled_init(cfg.oled_flip ? OLED_ROTATION_270 : OLED_ROTATION_90);
            oled_set_brightness(cfg.oled_level * 17);
#endif
            break;
        case M_HOME:
            cfg.home_info = !cfg.home_info;
            eeconfig_update_kb(cfg.raw);
            break;
        case M_DEFAULT: set_single_persistent_default_layer(get_highest_layer(default_layer_state) ? 0 : 2); break;
        case M_BOOT: reset_keyboard(); break;
        case M_EXIT: open_menu(false); break;
    }
}

// ---------------------------------------------------------------- input

bool process_record_kb(uint16_t keycode, keyrecord_t *record) {
    bool knob_key = record->event.key.row == 3 && record->event.key.col == 0;

    // The menu is modal: knob push selects, any other key closes it. Releases pass through so
    // layer keys held when it opened still let go.
    if (menu_open) {
        if (!record->event.pressed) return true;
        knob_key ? menu_select() : open_menu(false);
        return false;
    }

    if (!process_record_user(keycode, record)) return false;

    if (keycode == KC_MENU_OPEN) {
        if (record->event.pressed) open_menu(true);
        return false;
    }

    // Hold the knob on its own for ~0.7 s and let go: open the menu.
    if (knob_key && IS_QK_LAYER_TAP(keycode) && !record->tap.count) {
        if (record->event.pressed) {
            knob_hold_timer = timer_read();
            knob_hold_used  = false;
        } else if (!knob_hold_used && timer_elapsed(knob_hold_timer) > 500) {
            open_menu(true);
        }
    } else if (record->event.pressed) {
        knob_hold_used = true;
    }

    if (record->event.pressed && (!IS_QK_LAYER_TAP(keycode) || record->tap.count)) {
        describe(keycode, last_action);
        note_keypress();
    }
    return true;
}

// Knob turns: menu navigation, RGB brightness while the knob is held (FN), otherwise the knob mode.
bool encoder_update_kb(uint8_t index, bool clockwise) {
    if (!encoder_update_user(index, clockwise)) return false;
    if (cfg.knob_reverse) clockwise = !clockwise;
    int8_t step = clockwise ? 1 : -1;
    knob_position += step;
    knob_hold_used = true;

    if (menu_open) {
        if (menu_editing) {
            menu_adjust(step);
        } else {
            menu_item       = (menu_item + M_COUNT + step) % M_COUNT;
            menu_slide      = step;
            menu_slide_time = timer_read();
        }
    } else if (IS_LAYER_ON(1)) {
        clockwise ? rgb_matrix_increase_val() : rgb_matrix_decrease_val();
        snprintf(last_action, sizeof(last_action), "RGB %3d", rgb_matrix_get_val());
    } else {
        uint16_t code = knob_mode_codes[cfg.knob_mode][clockwise];
        tap_code16(code);
        describe(code, last_action);
    }
    return false;
}

// ---------------------------------------------------------------- OLED

#ifdef OLED_ENABLE
#    define SCREENSAVER_AFTER 30000

oled_rotation_t oled_init_kb(oled_rotation_t rotation) {
    cfg.raw = eeconfig_read_kb();
    return oled_init_user(cfg.oled_flip ? OLED_ROTATION_270 : OLED_ROTATION_90);
}

static void rect(uint8_t x, uint8_t y, uint8_t w, uint8_t h, bool filled) {
    for (uint8_t i = 0; i < w; i++) {
        for (uint8_t j = 0; j < h; j++) {
            oled_write_pixel(x + i, y + j, filled || i == 0 || j == 0 || i == w - 1 || j == h - 1);
        }
    }
}

static void fill(int x, int y, int w, int h, bool on) {
    for (int i = MAX(x, 0); i < x + w && i < 64; i++) {
        for (int j = MAX(y, 0); j < y + h && j < 128; j++) oled_write_pixel(i, j, on);
    }
}

// Text at any pixel position, scale 1 (6 x 8) or 2 (12 x 16). Only lit pixels are drawn, unless `on` is false.
static void text(int x, int y, const char *str, uint8_t scale, bool on) {
    for (; *str; str++, x += 6 * scale) {
        for (uint8_t col = 0; col < 6; col++) {
            uint8_t bits = pgm_read_byte(&font[(uint8_t)*str * OLED_FONT_WIDTH + col]);
            for (uint8_t row = 0; row < 8; row++) {
                if (bits >> row & 1) fill(x + col * scale, y + row * scale, scale, scale, on);
            }
        }
    }
}
static int  text_width(const char *str, uint8_t scale) { return strlen(str) ? strlen(str) * 6 * scale - scale : 0; }
static void text_centre(int cx, int y, const char *str, uint8_t scale, bool on) { text(cx - text_width(str, scale) / 2, y, str, scale, on); }

// Row-major MSB-first bitmap; writes every pixel so it replaces what was under it.
static void bitmap(int x, int y, const uint8_t *data, uint8_t w, uint8_t h) {
    for (uint8_t j = 0; j < h; j++) {
        for (uint8_t i = 0; i < w; i++) {
            if (x + i < 0 || x + i >= 64 || y + j >= 128) continue;
            oled_write_pixel(x + i, y + j, pgm_read_byte(&data[j * (w / 8) + i / 8]) >> (7 - i % 8) & 1);
        }
    }
}

static void line(int x0, int y0, int x1, int y1) {
    int dx = abs(x1 - x0), dy = -abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1, err = dx + dy;
    for (;;) {
        oled_write_pixel(x0, y0, true);
        if (x0 == x1 && y0 == y1) break;
        int e2 = 2 * err;
        if (e2 >= dy) err += dy, x0 += sx;
        if (e2 <= dx) err += dx, y0 += sy;
    }
}

// Knob dial: ring of ticks with a pointer that turns with the knob (30 detents per turn).
static void draw_dial(uint8_t cx, uint8_t cy) {
    for (uint8_t y = cy - 12; y <= cy + 12; y++) {
        for (uint8_t x = cx - 12; x <= cx + 12; x++) oled_write_pixel(x, y, false);
    }
    for (uint8_t i = 0; i < 12; i++) {
        float a = i * (float)M_PI / 6;
        oled_write_pixel(cx + lroundf(11 * sinf(a)), cy - lroundf(11 * cosf(a)), true);
    }
    float a = knob_position * 2 * (float)M_PI / 30;
    line(cx, cy, cx + lroundf(8 * sinf(a)), cy - lroundf(8 * cosf(a)));
    rect(cx - 1, cy - 1, 3, 3, true);
}

static void draw_splash(uint32_t t) {
    text_centre(32, 18, "MACRO", 2, true);
    text_centre(32, 38, "PAD", 2, true);
    text_centre(32, 60, "4 x 3", 1, true);
    uint8_t lit = t / 110; // keys light up one by one
    for (uint8_t k = 0; k < 12; k++) rect(6 + (k % 4) * 14, 76 + (k / 4) * 14, 11, 11, k < lit);
}

static void draw_home(void) {
    uint8_t layer = get_highest_layer(layer_state | default_layer_state);
    char    buf[11];

    // Layer pill, caps lock flag.
    fill(2, 1, 60, 11, true);
    text_centre(32, 3, layer < ARRAY_SIZE(layer_names) ? layer_names[layer] : "?", 1, false);
    if (host_keyboard_led_state().caps_lock) text(54, 3, "A", 1, false);

    // Dial + knob mode + last action.
    draw_dial(13, 24);
    oled_set_cursor(5, 2);
    oled_write(knob_mode_names[cfg.knob_mode], false);
    oled_write_P(PSTR(" "), false);
    snprintf(buf, sizeof(buf), "%-10s", last_action);
    oled_set_cursor(0, 5);
    oled_write(buf, false);

    // Live key map, filled while held.
    for (uint8_t row = 0; row < 3; row++) {
        for (uint8_t col = 0; col < 4; col++) rect(2 + col * 15, 50 + row * 13, 13, 11, matrix_is_on(row, col));
    }

    // Key count + one-minute activity sparkline.
    snprintf(buf, sizeof(buf), "KEYS%6lu", (unsigned long)key_count);
    oled_set_cursor(0, 12);
    oled_write(buf, false);
    advance_history();
    uint8_t peak = 4;
    for (uint8_t i = 0; i < 30; i++) peak = MAX(peak, history[i]);
    for (uint8_t i = 0; i < 30; i++) {
        uint8_t h = (uint16_t)history[i] * 14 / peak;
        for (uint8_t y = 0; y < 14; y++) {
            oled_write_pixel(61 - i * 2, 117 - y, y < h);
            oled_write_pixel(60 - i * 2, 117 - y, false);
        }
    }
    for (uint8_t x = 1; x < 63; x++) oled_write_pixel(x, 118, true);

    // RGB brightness bar.
    uint8_t fill = rgb_matrix_is_enabled() ? (uint16_t)rgb_matrix_get_val() * 60 / RGB_MATRIX_MAXIMUM_BRIGHTNESS : 0;
    for (uint8_t x = 0; x < 62; x++) {
        for (uint8_t y = 122; y < 127; y++) oled_write_pixel(1 + x, y, y == 122 || y == 126 || x == 0 || x == 61 || x <= fill);
    }
}

// ---- Bongo cat home: the classic animation (ported from QMK keyboards/torn), tap frames alternate paws
// per key press, "ready" pose while you are typing, idle sway otherwise, naps after 10 s.

static void draw_cat_home(void) {
    uint8_t  layer = get_highest_layer(layer_state | default_layer_state);
    uint32_t now   = timer_read32();
    uint32_t since = now - cat_paw_time;
    bool     asleep = last_input_activity_elapsed() > 10000;
    char     buf[12];

    fill(0, 0, 64, 128, false);
    // Layer as a pill at the top.
    const char *name = layer < ARRAY_SIZE(layer_names) ? layer_names[layer] : "?";
    fill(2, 1, 60, 11, true);
    text_centre(32, 3, name, 1, false);
    if (host_keyboard_led_state().caps_lock) text(54, 3, "A", 1, false);

    // The cat, 64 x 32.
    static const uint8_t *const idle[] = {bongo_idle0, bongo_idle1, bongo_idle2, bongo_idle3, bongo_idle4};
    const uint8_t *frame = since < 150 && key_count ? (cat_paw == 1 ? bongo_tap1 : bongo_tap0)
                         : since < 1500 && key_count ? bongo_prep0
                         : asleep ? bongo_idle0
                         : idle[(now / 200) % 5];
    bitmap(0, 22, frame, BONGO_W, BONGO_H);
    if (asleep) { // z's drifting up from the cat
        uint8_t phase = (now / 300) % 8;
        text(30 + phase, 20 - phase, "z", 1, true);
        if (phase > 3) text(38 + phase, 16 - phase, "Z", 1, true);
    }

    // Last action, big when it fits.
    uint8_t scale = text_width(last_action, 2) <= 62 ? 2 : 1;
    text_centre(32, scale == 2 ? 64 : 68, last_action, scale, true);

    // Stats.
    uint16_t per_minute = 0;
    advance_history();
    for (uint8_t i = 0; i < 30; i++) per_minute += history[i];
    line(4, 88, 59, 88);
    text(2, 94, "KEYS", 1, true);
    snprintf(buf, sizeof(buf), "%lu", (unsigned long)key_count);
    text(62 - text_width(buf, 1), 94, buf, 1, true);
    text(2, 105, "KPM", 1, true);
    snprintf(buf, sizeof(buf), "%u", per_minute);
    text(62 - text_width(buf, 1), 105, buf, 1, true);
    text(2, 116, "KNOB", 1, true);
    text(62 - text_width(knob_mode_names[cfg.knob_mode], 1), 116, knob_mode_names[cfg.knob_mode], 1, true);
}

// Settings as a carousel of cards: icon, name, big value, slider, hint; cards slide in as you turn.
static void draw_menu(void) {
    fill(0, 0, 64, 128, false);
    text_centre(32, 1, "SETTINGS", 1, true);
    for (uint8_t i = 0; i < M_COUNT; i++) { // position dots
        int x = 32 - M_COUNT * 2 + i * 4;
        i == menu_item ? fill(x, 11, 3, 3, true) : fill(x + 1, 12, 1, 1, true);
    }

    uint16_t elapsed = timer_elapsed(menu_slide_time);
    int      ox      = elapsed < 160 ? menu_slide * (160 - elapsed) * 48 / 160 : 0;
    menu_card_t c    = menu_card(menu_item);

    bitmap(20 + ox, 22, c.icon, ICON_SIZE, ICON_SIZE);
    if (!menu_editing) { // neighbours hint
        text(1, 30, "<", 1, true);
        text(58, 30, ">", 1, true);
    }
    text_centre(32 + ox, 54, c.name, 1, true);

    if (c.value[0]) {
        if (menu_editing) {
            fill(4, 66, 56, 20, true);
            text_centre(32, 68, c.value, 2, false);
        } else {
            text_centre(32 + ox, 68, c.value, 2, true);
        }
    }
    if (c.slider >= 0) {
        rect(6, 94, 52, 6, false);
        fill(7, 95, MIN(c.slider, 255) * 50 / 255, 4, true);
    }
    text_centre(32, 116, c.hint, 1, true);
}

// Drifting stars until the OLED times out.
static void draw_screensaver(void) {
    static uint8_t  star_x[24], star_y[24], star_v[24];
    static bool     seeded;
    if (!seeded) {
        for (uint8_t i = 0; i < 24; i++) star_x[i] = rand() % 64, star_y[i] = rand() % 128, star_v[i] = 1 + rand() % 3;
        seeded = true;
    }
    for (uint8_t i = 0; i < 24; i++) {
        oled_write_pixel(star_x[i], star_y[i], false);
        oled_write_pixel(star_x[i], star_y[i] - 1, false); // fast stars draw a 2 px streak
        star_y[i] += star_v[i];
        if (star_y[i] >= 128) star_y[i] = 0, star_x[i] = rand() % 64;
        oled_write_pixel(star_x[i], star_y[i], true);
        if (star_v[i] == 3) oled_write_pixel(star_x[i], star_y[i] - 1, true);
    }
}

bool oled_task_kb(void) {
    if (!oled_task_user()) return false;
    static uint8_t screen = 255;
    uint32_t       t      = timer_read32();
    uint8_t        want   = t < 1500 ? 0 : menu_open ? 2 : last_input_activity_elapsed() > SCREENSAVER_AFTER ? 3 : cfg.home_info ? 1 : 4;
    if (want != screen) {
        oled_clear();
        screen = want;
    }
    switch (screen) {
        case 0: draw_splash(t); break;
        case 1: draw_home(); break;
        case 2: draw_menu(); break;
        case 3: draw_screensaver(); break;
        case 4: draw_cat_home(); break;
    }
    return false;
}
#endif

// ---------------------------------------------------------------- RGB

#ifdef RGB_MATRIX_ENABLE
// On any layer above BASE, light only the keys that do something there; all keys blue in the menu.
bool rgb_matrix_indicators_advanced_kb(uint8_t led_min, uint8_t led_max) {
    if (!rgb_matrix_indicators_advanced_user(led_min, led_max)) return false;
    uint8_t layer = get_highest_layer(layer_state);
    if (layer == 0 && !menu_open) return true;
    uint8_t v      = rgb_matrix_get_val();
    rgb_t   colour = menu_open ? (rgb_t){0, v / 2, v} : layer == 1 ? (rgb_t){v, v, v} : (rgb_t){v, v / 3, 0};
    for (uint8_t row = 0; row < 3; row++) {
        for (uint8_t col = 0; col < 4; col++) {
            uint8_t led = g_led_config.matrix_co[row][col];
            if (led < led_min || led >= led_max) continue;
            if (menu_open || keymap_key_to_keycode(layer, (keypos_t){.row = row, .col = col}) > KC_TRNS) {
                rgb_matrix_set_color(led, colour.r, colour.g, colour.b);
            } else {
                rgb_matrix_set_color(led, 0, 0, 0);
            }
        }
    }
    return true;
}
#endif
