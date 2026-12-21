// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
//
// Keyboard-level behaviour: OLED screens (boot splash, bongo cat / info home, menu, screensaver), the on-screen
// settings menu driven by the knob, knob modes, and per-layer key lighting.
#include QMK_KEYBOARD_H
#include <stdio.h>
#include <math.h>
#include "macropad_4x3.h"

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

static void menu_label(uint8_t item, char *out) {
    switch (item) {
        case M_RGB: snprintf(out, 11, "RGB    %s", rgb_matrix_is_enabled() ? " ON" : "OFF"); break;
        case M_EFFECT: snprintf(out, 11, "EFFECT %3d", rgb_matrix_get_mode()); break;
        case M_BRIGHT: snprintf(out, 11, "BRIGHT %3d", rgb_matrix_get_val()); break;
        case M_HUE: snprintf(out, 11, "HUE    %3d", rgb_matrix_get_hue()); break;
        case M_SAT: snprintf(out, 11, "SAT    %3d", rgb_matrix_get_sat()); break;
        case M_SPEED: snprintf(out, 11, "SPEED  %3d", rgb_matrix_get_speed()); break;
        case M_OLED: snprintf(out, 11, "OLED   %3d", cfg.oled_level * 17); break;
        case M_KNOB: snprintf(out, 11, "KNOB  %4s", knob_mode_names[cfg.knob_mode]); break;
        case M_REVERSE: snprintf(out, 11, "DIR    %s", cfg.knob_reverse ? "REV" : "FWD"); break;
        case M_FLIP: snprintf(out, 11, "FLIP   %s", cfg.oled_flip ? " ON" : "OFF"); break;
        case M_HOME: snprintf(out, 11, "HOME  %4s", cfg.home_info ? "INFO" : "CAT"); break;
        case M_DEFAULT: snprintf(out, 11, "START %4s", get_highest_layer(default_layer_state) ? "CTRL" : "BASE"); break;
        case M_BOOT: snprintf(out, 11, "BOOTLOADER"); break;
        default: snprintf(out, 11, "EXIT"); break;
    }
}

static void menu_adjust(int8_t step) {
    switch (menu_item) {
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
            menu_item = (menu_item + M_COUNT + step) % M_COUNT;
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
    oled_set_cursor(1, 3);
    oled_write_P(PSTR("MACROPAD"), false);
    oled_set_cursor(3, 5);
    oled_write_P(PSTR("4 x 3"), false);
    uint8_t lit = t / 110; // keys light up one by one
    for (uint8_t k = 0; k < 12; k++) {
        rect(6 + (k % 4) * 14, 64 + (k / 4) * 14, 11, 11, k < lit);
    }
}

static void draw_home(void) {
    uint8_t layer = get_highest_layer(layer_state | default_layer_state);
    char    buf[11];

    // Title bar: layer name, caps lock flag.
    snprintf(buf, sizeof(buf), " %-6s %c ", layer < ARRAY_SIZE(layer_names) ? layer_names[layer] : "?", host_keyboard_led_state().caps_lock ? 'A' : ' ');
    oled_set_cursor(0, 0);
    oled_write(buf, true);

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

// ---- Bongo cat (original pixel art): paws drum with each key press, blinks, naps when idle.

static void arc(int cx, int cy, int rx, int ry, int from, int to) {
    for (int a = from; a <= to; a += 3) {
        float r = a * (float)M_PI / 180;
        oled_write_pixel(cx + lroundf(rx * cosf(r)), cy - lroundf(ry * sinf(r)), true);
    }
}

static void draw_paw(int x, bool down) {
    if (down) {
        arc(x, 61, 6, 2, 0, 360); // flat on the desk
        line(x - 9, 57, x - 11, 55), line(x - 7, 55, x - 8, 53), line(x + 9, 57, x + 11, 55), line(x + 7, 55, x + 8, 53);
    } else {
        arc(x, 55, 4, 4, 0, 360); // raised
    }
}

static void draw_cat_home(void) {
    uint8_t  layer = get_highest_layer(layer_state | default_layer_state);
    uint32_t now   = timer_read32();
    char     buf[11];

    snprintf(buf, sizeof(buf), " %-6s %c ", layer < ARRAY_SIZE(layer_names) ? layer_names[layer] : "?", host_keyboard_led_state().caps_lock ? 'A' : ' ');
    oled_set_cursor(0, 0);
    oled_write(buf, true);

    for (uint8_t y = 16; y < 94; y++) {
        for (uint8_t x = 0; x < 64; x++) oled_write_pixel(x, y, false);
    }
    bool asleep = last_input_activity_elapsed() > 10000;
    oled_set_cursor(6, 1);
    if (asleep) {
        uint8_t phase = (now / 600) % 3;
        oled_write(phase == 0 ? "z   " : phase == 1 ? "z Z " : " Z z", false);
    } else {
        oled_write("    ", false);
    }

    // Head, ears, body sides.
    arc(32, 46, 19, 15, 0, 180);
    line(13, 46, 10, 64), line(51, 46, 54, 64);
    line(16, 37, 18, 24), line(18, 24, 26, 33);
    line(48, 37, 46, 24), line(46, 24, 38, 33);
    // Face: eyes shut while asleep or blinking.
    if (asleep || (now / 100) % 40 == 0) {
        line(23, 46, 27, 46), line(37, 46, 41, 46);
    } else {
        rect(24, 45, 2, 3, true), rect(38, 45, 2, 3, true);
    }
    oled_write_pixel(30, 51, true), oled_write_pixel(31, 52, true), oled_write_pixel(32, 51, true);
    oled_write_pixel(33, 52, true), oled_write_pixel(34, 51, true);

    bool drumming = now - cat_paw_time < 140;
    draw_paw(18, drumming && cat_paw == 1);
    draw_paw(46, drumming && cat_paw == 2);

    // Desk, and a tiny macropad on it that shows the keys you hold.
    line(0, 64, 63, 64), line(0, 65, 63, 65);
    rect(7, 69, 50, 17, false);
    for (uint8_t row = 0; row < 3; row++) {
        for (uint8_t col = 0; col < 4; col++) rect(10 + col * 11, 71 + row * 4, 9, 3, matrix_is_on(row, col));
    }

    uint16_t per_minute = 0;
    advance_history();
    for (uint8_t i = 0; i < 30; i++) per_minute += history[i];
    snprintf(buf, sizeof(buf), "%-10s", last_action);
    oled_set_cursor(0, 12);
    oled_write(buf, false);
    snprintf(buf, sizeof(buf), "KEYS%6lu", (unsigned long)key_count);
    oled_set_cursor(0, 13);
    oled_write(buf, false);
    snprintf(buf, sizeof(buf), "KPM %6u", per_minute);
    oled_set_cursor(0, 14);
    oled_write(buf, false);
    snprintf(buf, sizeof(buf), "KNOB  %4s", knob_mode_names[cfg.knob_mode]);
    oled_set_cursor(0, 15);
    oled_write(buf, false);
}

static void draw_menu(void) {
    char buf[11];
    oled_set_cursor(0, 0);
    oled_write_P(PSTR("   MENU   "), true);
    for (uint8_t i = 0; i < M_COUNT; i++) {
        menu_label(i, buf);
        oled_set_cursor(0, 1 + i);
        bool selected = i == menu_item;
        // While editing, the selected row blinks.
        bool invert = selected && (!menu_editing || (timer_read() / 250) % 2);
        snprintf(buf + strlen(buf), 11 - strlen(buf), "%*s", (int)(10 - strlen(buf)), "");
        oled_write(buf, invert);
    }
    oled_set_cursor(0, 15);
    oled_write_P(menu_editing ? PSTR("TURN  PUSH") : PSTR("TURN  PICK"), false);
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
