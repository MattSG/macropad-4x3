// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
//
// Keyboard-level behaviour: OLED screens (boot splash, key legend, menu, screensaver), the on-screen
// settings menu driven by the knob, knob modes, dynamic macro status and per-layer key lighting.
#include QMK_KEYBOARD_H
#include <stdio.h>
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

static const char *const layer_names[] = {"BASE", "MACRO", "FN", "EXTRA"};
static bool     menu_open;
static bool     menu_editing;
static uint8_t  menu_item;
static int8_t   menu_slide;          // direction of the last move, for the card slide-in
static uint16_t menu_slide_time;
static uint16_t knob_hold_timer;
static bool     knob_hold_used;
static int8_t   dm_recording;        // dynamic macro being recorded: 1, -1 (slot 2) or 0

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
    keyboard_post_init_user();
}

// ---------------------------------------------------------------- dynamic macros (FN row 2)

#ifdef DYNAMIC_MACRO_ENABLE
bool dynamic_macro_record_start_kb(int8_t direction) {
    dm_recording = direction;
    return dynamic_macro_record_start_user(direction);
}
bool dynamic_macro_record_end_kb(int8_t direction) {
    dm_recording = 0;
    return dynamic_macro_record_end_user(direction);
}
// The knob is how you get back to FN to stop recording; keep it out of the macro.
bool dynamic_macro_valid_key_kb(uint16_t keycode, keyrecord_t *record) {
    return record->event.key.row != 3 && dynamic_macro_valid_key_user(keycode, record);
}
#endif

// ---------------------------------------------------------------- key names for the OLED legend

static const struct {
    uint16_t    keycode;
    const char *name;
} shortcut_names[] = {
    {C(KC_Z), "UNDO"},       {C(KC_Y), "REDO"},     {C(KC_C), "COPY"},       {C(KC_V), "PASTE"},
    {C(KC_X), "CUT"},        {C(KC_A), "ALL"},      {C(KC_S), "SAVE"},       {C(KC_F), "FIND"},
    {G(S(KC_S)), "SNIP"},    {G(KC_TAB), "TASKS"},  {G(KC_D), "DESKTOP"},    {G(KC_L), "LOCK"},
    {G(A(KC_K)), "MIC"},     {G(KC_E), "FILES"},    {C(S(KC_ESC)), "TASK MGR"}, {G(KC_V), "CLIPBOARD"},
    {G(KC_DOT), "EMOJI"},    {C(S(KC_T)), "REOPEN"}, {G(KC_SPC), "KB LANG"}, {C(KC_EQL), "ZOOM +"},
    {C(KC_MINS), "ZOOM -"},
};

// Short name (max 10 chars) for any keycode, so the legend follows remaps made in Vial.
static void describe(uint16_t keycode, char *out) {
    for (uint8_t i = 0; i < ARRAY_SIZE(shortcut_names); i++) {
        if (shortcut_names[i].keycode == keycode) {
            snprintf(out, 11, "%s", shortcut_names[i].name);
            return;
        }
    }
    char mods[6] = "";
    if (IS_QK_MODS(keycode)) {
        uint8_t m = QK_MODS_GET_MODS(keycode);
        snprintf(mods, sizeof(mods), "%s%s%s%s+", m & MOD_LCTL ? "C" : "", m & MOD_LSFT ? "S" : "", m & MOD_LALT ? "A" : "", m & MOD_LGUI ? "G" : "");
        keycode = QK_MODS_GET_BASIC_KEYCODE(keycode);
    }
    if (IS_QK_LAYER_TAP(keycode)) keycode = QK_LAYER_TAP_GET_TAP_KEYCODE(keycode);
    char        base[12] = "";
    const char *name    = NULL;
    switch (keycode) {
        case KC_NO: name = "-"; break;
        case KC_A ... KC_Z: snprintf(base, sizeof(base), "%c", 'A' + keycode - KC_A); break;
        case KC_1 ... KC_9: snprintf(base, sizeof(base), "%c", '1' + keycode - KC_1); break;
        case KC_0: name = "0"; break;
        case KC_F1 ... KC_F12: snprintf(base, sizeof(base), "F%d", 1 + keycode - KC_F1); break;
        case KC_F13 ... KC_F24: snprintf(base, sizeof(base), "F%d", 13 + keycode - KC_F13); break;
        case KC_ENT: name = "ENTER"; break;
        case KC_ESC: name = "ESC"; break;
        case KC_BSPC: name = "BKSP"; break;
        case KC_TAB: name = "TAB"; break;
        case KC_SPC: name = "SPACE"; break;
        case KC_DEL: name = "DEL"; break;
        case KC_HOME: name = "HOME"; break;
        case KC_END: name = "END"; break;
        case KC_PGUP: name = "PG UP"; break;
        case KC_PGDN: name = "PG DN"; break;
        case KC_UP: name = "UP"; break;
        case KC_DOWN: name = "DOWN"; break;
        case KC_LEFT: name = "LEFT"; break;
        case KC_RGHT: name = "RIGHT"; break;
        case KC_VOLU: name = "VOL +"; break;
        case KC_VOLD: name = "VOL -"; break;
        case KC_MUTE: name = "MUTE"; break;
        case KC_MPLY: name = "PLAY"; break;
        case KC_MNXT: name = "NEXT"; break;
        case KC_MPRV: name = "PREV"; break;
        case KC_MSTP: name = "STOP"; break;
        case KC_CALC: name = "CALC"; break;
        case KC_BRIU: name = "SCRN +"; break;
        case KC_BRID: name = "SCRN -"; break;
        case MS_WHLU: name = "SCRL UP"; break;
        case MS_WHLD: name = "SCRL DN"; break;
        case QK_BOOT: name = "BOOT"; break;
        case KC_MENU_OPEN: name = "MENU"; break;
        case QK_RGB_MATRIX_TOGGLE: name = "LIGHTS"; break;
        case QK_RGB_MATRIX_MODE_NEXT: name = "EFFECT"; break;
        case QK_RGB_MATRIX_ON ... QK_RGB_MATRIX_OFF:
        case QK_RGB_MATRIX_MODE_PREVIOUS ... QK_RGB_MATRIX_SPEED_DOWN: name = "RGB"; break;
        case QK_DYNAMIC_MACRO_RECORD_START_1: name = "REC 1"; break;
        case QK_DYNAMIC_MACRO_RECORD_START_2: name = "REC 2"; break;
        case QK_DYNAMIC_MACRO_RECORD_STOP: name = "STOP REC"; break;
        case QK_DYNAMIC_MACRO_PLAY_1: name = "PLAY 1"; break;
        case QK_DYNAMIC_MACRO_PLAY_2: name = "PLAY 2"; break;
        case QK_MACRO ... QK_MACRO_MAX: snprintf(base, sizeof(base), "MACRO %u", (keycode - QK_MACRO) & 31u); break;
        case QK_MOMENTARY ... QK_MOMENTARY_MAX: snprintf(base, sizeof(base), "MO %s", layer_names[keycode & 3]); break;
        case QK_TOGGLE_LAYER ... QK_TOGGLE_LAYER_MAX: snprintf(base, sizeof(base), "TG %s", layer_names[keycode & 3]); break;
        case QK_TO ... QK_TO_MAX: snprintf(base, sizeof(base), "TO %s", layer_names[keycode & 3]); break;
        default: snprintf(base, sizeof(base), "%04X", keycode); break;
    }
    if (snprintf(out, 11, "%s%s", mods, name ? name : base) > 10) out[9] = '~'; // mark a cut name
}

// ---------------------------------------------------------------- menu

enum menu_items { M_RGB, M_EFFECT, M_BRIGHT, M_HUE, M_SAT, M_SPEED, M_OLED, M_KNOB, M_REVERSE, M_FLIP, M_DEFAULT, M_BOOT, M_EXIT, M_COUNT };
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
        case M_DEFAULT: c.name = "START", c.icon = icon_layer, snprintf(c.value, 6, "%s", get_highest_layer(default_layer_state) ? "MACRO" : "BASE"); break;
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
        case M_DEFAULT: set_single_persistent_default_layer(get_highest_layer(default_layer_state) ? BASE : MACRO); break;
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
    return true;
}

// Knob turns: menu navigation, RGB brightness while the knob is held (FN), otherwise the knob mode.
bool encoder_update_kb(uint8_t index, bool clockwise) {
    if (!encoder_update_user(index, clockwise)) return false;
    if (cfg.knob_reverse) clockwise = !clockwise;
    int8_t step = clockwise ? 1 : -1;
    knob_hold_used = true;

    if (menu_open) {
        if (menu_editing) {
            menu_adjust(step);
        } else {
            menu_item       = (menu_item + M_COUNT + step) % M_COUNT;
            menu_slide      = step;
            menu_slide_time = timer_read();
        }
    } else if (IS_LAYER_ON(FN)) {
        clockwise ? rgb_matrix_increase_val() : rgb_matrix_decrease_val();
    } else {
        tap_code16(knob_mode_codes[cfg.knob_mode][clockwise]);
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

static void draw_splash(uint32_t t) {
    text_centre(32, 18, "MACRO", 2, true);
    text_centre(32, 38, "PAD", 2, true);
    text_centre(32, 60, "4 x 3", 1, true);
    uint8_t lit = t / 110; // keys light up one by one
    for (uint8_t k = 0; k < 12; k++) rect(6 + (k % 4) * 14, 76 + (k / 4) * 14, 11, 11, k < lit);
}

// Home: what every key does on the active layer (Vial remaps included), pressed keys inverted,
// so the pad needs no printed legends. Holding the knob shows the FN layer the same way.
static void draw_home(void) {
    uint8_t layer = get_highest_layer(layer_state | default_layer_state);
    char    buf[11];

    // Layer pill, or a blinking REC while a dynamic macro records.
    bool blink = timer_read() / 400 & 1;
    if (dm_recording) {
        snprintf(buf, sizeof(buf), "REC %d", dm_recording > 0 ? 1 : 2);
        fill(2, 1, 60, 11, blink);
        text_centre(32, 3, buf, 1, !blink);
    } else {
        fill(2, 1, 60, 11, true);
        text_centre(32, 3, layer < ARRAY_SIZE(layer_names) ? layer_names[layer] : "?", 1, false);
    }

    // What the knob turn does right now.
    snprintf(buf, sizeof(buf), "KNOB %5s", IS_LAYER_ON(FN) ? "RGB" : knob_mode_names[cfg.knob_mode]);
    fill(0, 14, 64, 8, false);
    text(2, 14, buf, 1, true);

    // The 12 keys, one row group per key row.
    for (uint8_t row = 0; row < 3; row++) {
        fill(2, 24 + row * 34, 60, 1, true);
        for (uint8_t col = 0; col < 4; col++) {
            keypos_t pos = {.row = row, .col = col};
            bool     on  = matrix_is_on(row, col);
            uint8_t  y   = 27 + row * 34 + col * 8;
            describe(keymap_key_to_keycode(layer_switch_get_layer(pos), pos), buf);
            fill(0, y - 1, 64, 8, on);
            text(2, y - 1, buf, 1, !on);
        }
    }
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
    bool           idle   = !dm_recording && last_input_activity_elapsed() > SCREENSAVER_AFTER;
    uint8_t        want   = t < 1500 ? 0 : menu_open ? 2 : idle ? 3 : 1;
    if (want != screen) {
        oled_clear();
        screen = want;
    }
    switch (screen) {
        case 0: draw_splash(t); break;
        case 1: draw_home(); break;
        case 2: draw_menu(); break;
        case 3: draw_screensaver(); break;
    }
    return false;
}
#endif

// ---------------------------------------------------------------- RGB

#ifdef RGB_MATRIX_ENABLE
// On any layer above BASE, light only the keys that do something there; all keys blue in the menu.
bool rgb_matrix_indicators_advanced_kb(uint8_t led_min, uint8_t led_max) {
    if (!rgb_matrix_indicators_advanced_user(led_min, led_max)) return false;
    if (dm_recording) { // recording a dynamic macro: all keys red
        for (uint8_t led = led_min; led < led_max; led++) rgb_matrix_set_color(led, rgb_matrix_get_val(), 0, 0);
        return false;
    }
    uint8_t layer = get_highest_layer(layer_state);
    if (layer == 0 && !menu_open) return true;
    uint8_t v      = rgb_matrix_get_val();
    rgb_t   colour = menu_open ? (rgb_t){0, v / 2, v} : layer == FN ? (rgb_t){v, v, v} : (rgb_t){v, v / 3, 0};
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
