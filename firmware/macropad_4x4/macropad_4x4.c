// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
//
// Keyboard-level behaviour: OLED screens (boot splash, key legend, menu, screensaver), the on-screen
// settings menu driven by the knob, knob presets, dynamic macro status and per-layer key lighting.
#include QMK_KEYBOARD_H
#include <stdio.h>
#include <string.h>
#include "macropad_4x4.h"
#ifdef RGB_MATRIX_ENABLE
#    include "lib/lib8tion/lib8tion.h"
#endif
#ifdef OLED_ENABLE
#    include "bitmaps.h"
#    include "fonts.h"
#endif

// ---------------------------------------------------------------- persistent settings

typedef union {
    uint32_t raw;
    struct {
        bool    knob_reverse : 1;
        bool    oled_flip : 1;
        uint8_t oled_level : 4; // brightness = level * 17
        uint8_t edge_mode : 3;  // enum edge_modes
        uint8_t edge_level : 4; // 0-15, scaled to RGB_MATRIX_MAXIMUM_BRIGHTNESS
        uint8_t edge_hue : 8;
    };
} kb_config_t;

static kb_config_t cfg;

// Edge lights: the 18 side-firing LEDs after the 16 key LEDs, with their own mode, hue and brightness.
// "Match" leaves them to the key effect.
enum edge_modes { EDGE_OFF, EDGE_MATCH, EDGE_SOLID, EDGE_BREATHE, EDGE_SPIN, EDGE_MODES };
static const char *const edge_names[] = {"Off", "Match", "Solid", "Breathe", "Spin"};

static void edge_adjust(uint16_t keycode) {
    switch (keycode) {
        case EDGE_MODE: cfg.edge_mode = (cfg.edge_mode + 1) % EDGE_MODES; break;
        case EDGE_HUE: cfg.edge_hue += 16; break;
        case EDGE_UP: cfg.edge_level = MIN(cfg.edge_level + 1, 15); break;
        case EDGE_DOWN: cfg.edge_level = MAX(cfg.edge_level - 1, 0); break;
    }
    eeconfig_update_kb(cfg.raw);
}

// Knob turns are ordinary keycodes in the encoder map, per layer and editable in Vial. The KNOB menu
// card writes one of these presets into BASE's entry of that same map.
static const struct {
    const char *name;
    uint16_t    ccw, cw;
} knob_presets[] = {
    {"Vol", KC_VOLD, KC_VOLU},             {"Scroll", MS_WHLD, MS_WHLU}, {"Track", KC_MPRV, KC_MNXT},
    {"Zoom", C(KC_MINS), C(KC_EQL)},       {"Screen", KC_BRID, KC_BRIU}, {"Light", RM_VALD, RM_VALU},
    {"Edge", EDGE_DOWN, EDGE_UP},
};

static uint16_t knob_keycode(uint8_t layer, bool clockwise) {
    return keymap_key_to_keycode(layer, (keypos_t){.row = clockwise ? KEYLOC_ENCODER_CW : KEYLOC_ENCODER_CCW, .col = 0});
}

// Index of the preset matching a pair of turn keycodes, or -1 for a custom pair.
static int8_t knob_preset(uint16_t ccw, uint16_t cw) {
    for (uint8_t i = 0; i < ARRAY_SIZE(knob_presets); i++) {
        if (knob_presets[i].ccw == ccw && knob_presets[i].cw == cw) return i;
    }
    return -1;
}

void eeconfig_init_kb(void) {
    cfg.raw          = 0;
    cfg.oled_level   = 6;
    cfg.edge_mode    = EDGE_SPIN;
    cfg.edge_level   = 10;
    cfg.edge_hue     = 150;
    eeconfig_update_kb(cfg.raw);
    eeconfig_init_user();
}

// ---------------------------------------------------------------- state

static const char *const layer_names[] = {"Base", "Macro", "Fn", "Extra"};
static bool     menu_open;
static bool     menu_editing;
static uint8_t  menu_item;
static int8_t   menu_slide;          // direction of the last move, for the card slide-in
static uint16_t menu_slide_time;
static uint16_t knob_hold_timer;
static bool     knob_hold_used;
static char     knob_action[11];     // what the knob last sent, shown briefly on the home screen
static uint16_t knob_action_time;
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
    return record->event.key.row != 4 && dynamic_macro_valid_key_user(keycode, record);
}
#endif

// ---------------------------------------------------------------- key names for the OLED legend

static const struct {
    uint16_t    keycode;
    const char *name;
} shortcut_names[] = {
    {C(KC_Z), "Undo"},       {C(KC_Y), "Redo"},     {C(KC_C), "Copy"},       {C(KC_V), "Paste"},
    {C(KC_X), "Cut"},        {C(KC_A), "Select all"},      {C(KC_S), "Save"},       {C(KC_F), "Find"},
    {G(S(KC_S)), "Snip"},    {G(KC_TAB), "Tasks"},  {G(KC_D), "Desk"},    {G(KC_L), "Lock"},
    {G(A(KC_K)), "Mic"},     {G(KC_E), "Files"},    {C(S(KC_ESC)), "Tasks"}, {G(KC_V), "Clip"},
    {G(KC_DOT), "Emoji"},    {C(S(KC_T)), "Reopen"}, {G(KC_SPC), "Language"}, {C(KC_EQL), "Zoom +"},
    {C(KC_MINS), "Zoom -"},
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
        case KC_ENT: name = "Enter"; break;
        case KC_ESC: name = "Esc"; break;
        case KC_BSPC: name = "Backspace"; break;
        case KC_TAB: name = "Tab"; break;
        case KC_SPC: name = "Space"; break;
        case KC_DEL: name = "Delete"; break;
        case KC_HOME: name = "Home"; break;
        case KC_END: name = "End"; break;
        case KC_PGUP: name = "PgUp"; break;
        case KC_PGDN: name = "PgDn"; break;
        case KC_UP: name = "Up"; break;
        case KC_DOWN: name = "Down"; break;
        case KC_LEFT: name = "Left"; break;
        case KC_RGHT: name = "Right"; break;
        case KC_VOLU: name = "Vol +"; break;
        case KC_VOLD: name = "Vol -"; break;
        case KC_MUTE: name = "Mute"; break;
        case KC_MPLY: name = "Play"; break;
        case KC_MNXT: name = "Next"; break;
        case KC_MPRV: name = "Prev"; break;
        case KC_MSTP: name = "Stop"; break;
        case KC_CALC: name = "Calc"; break;
        case KC_BRIU: name = "Screen +"; break;
        case KC_BRID: name = "Screen -"; break;
        case MS_WHLU: name = "Scroll up"; break;
        case MS_WHLD: name = "Scroll dn"; break;
        case QK_BOOT: name = "Boot"; break;
        case KC_MENU_OPEN: name = "Menu"; break;
        case EDGE_MODE: name = "Edge mode"; break;
        case EDGE_HUE: name = "Edge hue"; break;
        case EDGE_UP: name = "Edge +"; break;
        case EDGE_DOWN: name = "Edge -"; break;
        case QK_RGB_MATRIX_TOGGLE: name = "Lights"; break;
        case QK_RGB_MATRIX_MODE_NEXT: name = "Effect"; break;
        case QK_RGB_MATRIX_VALUE_UP: name = "Light +"; break;
        case QK_RGB_MATRIX_VALUE_DOWN: name = "Light -"; break;
        case QK_RGB_MATRIX_ON ... QK_RGB_MATRIX_OFF:
        case QK_RGB_MATRIX_MODE_PREVIOUS ... QK_RGB_MATRIX_SATURATION_DOWN:
        case QK_RGB_MATRIX_SPEED_UP ... QK_RGB_MATRIX_SPEED_DOWN: name = "RGB"; break;
        case QK_DYNAMIC_MACRO_RECORD_START_1: name = "Rec 1"; break;
        case QK_DYNAMIC_MACRO_RECORD_START_2: name = "Rec 2"; break;
        case QK_DYNAMIC_MACRO_RECORD_STOP: name = "Stop rec"; break;
        case QK_DYNAMIC_MACRO_PLAY_1: name = "Play 1"; break;
        case QK_DYNAMIC_MACRO_PLAY_2: name = "Play 2"; break;
        case QK_MACRO ... QK_MACRO_MAX: snprintf(base, sizeof(base), "Macro %u", (keycode - QK_MACRO) & 31u); break;
        case QK_MOMENTARY ... QK_MOMENTARY_MAX: snprintf(base, sizeof(base), "MO %s", layer_names[keycode & 3]); break;
        case QK_TOGGLE_LAYER ... QK_TOGGLE_LAYER_MAX: snprintf(base, sizeof(base), "TG %s", layer_names[keycode & 3]); break;
        case QK_TO ... QK_TO_MAX: snprintf(base, sizeof(base), "TO %s", layer_names[keycode & 3]); break;
        default: snprintf(base, sizeof(base), "%04X", keycode); break;
    }
    if (snprintf(out, 11, "%s%s", mods, name ? name : base) > 10) out[9] = '~'; // mark a cut name
}

// ---------------------------------------------------------------- menu

enum menu_items { M_RGB, M_EFFECT, M_BRIGHT, M_HUE, M_SAT, M_SPEED, M_EDGE, M_EDGE_HUE, M_EDGE_LEVEL, M_OLED,
#ifdef DYNAMIC_KEYMAP_ENABLE
                  M_KNOB, // needs the keymap in EEPROM (Vial build)
#endif
                  M_REVERSE, M_FLIP, M_DEFAULT, M_BOOT, M_EXIT, M_COUNT };
static bool menu_item_is_value(uint8_t item) {
    return item >= M_EFFECT && item < M_REVERSE;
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
    char           value[8];
    int16_t        slider;
    const uint8_t *icon;
} menu_card_t;

static menu_card_t menu_card(uint8_t item) {
    menu_card_t c = {.slider = -1, .hint = menu_item_is_value(item) ? (menu_editing ? "Push to save" : "Push to edit") : "Push to swap"};
    switch (item) {
        case M_RGB: c.name = "Lights", c.icon = icon_lights, snprintf(c.value, sizeof(c.value), "%s", rgb_matrix_is_enabled() ? "On" : "Off"); break;
        case M_EFFECT:
            c.name = "Effect", c.icon = icon_effect, snprintf(c.value, sizeof(c.value), "%d", rgb_matrix_get_mode());
            c.slider = (rgb_matrix_get_mode() - 1) * 255 / MAX(RGB_MATRIX_EFFECT_MAX - 2, 1);
            break;
        case M_BRIGHT:
            c.name = "Brightness", c.icon = icon_bright, c.slider = rgb_matrix_get_val() * 255 / RGB_MATRIX_MAXIMUM_BRIGHTNESS;
            snprintf(c.value, sizeof(c.value), "%d%%", rgb_matrix_get_val() * 100 / RGB_MATRIX_MAXIMUM_BRIGHTNESS);
            break;
        case M_HUE: c.name = "Hue", c.icon = icon_hue, c.slider = rgb_matrix_get_hue(), snprintf(c.value, sizeof(c.value), "%d", rgb_matrix_get_hue() * 360 / 256); break;
        case M_SAT: c.name = "Saturation", c.icon = icon_sat, c.slider = rgb_matrix_get_sat(), snprintf(c.value, sizeof(c.value), "%d%%", rgb_matrix_get_sat() * 100 / 255); break;
        case M_SPEED: c.name = "Speed", c.icon = icon_speed, c.slider = rgb_matrix_get_speed(), snprintf(c.value, sizeof(c.value), "%d%%", rgb_matrix_get_speed() * 100 / 255); break;
        case M_EDGE: c.name = "Edge lights", c.icon = icon_effect, c.slider = cfg.edge_mode * 255 / (EDGE_MODES - 1), snprintf(c.value, sizeof(c.value), "%s", edge_names[cfg.edge_mode % EDGE_MODES]); break;
        case M_EDGE_HUE: c.name = "Edge hue", c.icon = icon_hue, c.slider = cfg.edge_hue, snprintf(c.value, sizeof(c.value), "%d", cfg.edge_hue * 360 / 256); break;
        case M_EDGE_LEVEL: c.name = "Edge level", c.icon = icon_bright, c.slider = cfg.edge_level * 17, snprintf(c.value, sizeof(c.value), "%d%%", cfg.edge_level * 100 / 15); break;
        case M_OLED: c.name = "Screen", c.icon = icon_screen, c.slider = cfg.oled_level * 17, snprintf(c.value, sizeof(c.value), "%d%%", cfg.oled_level * 100 / 15); break;
#ifdef DYNAMIC_KEYMAP_ENABLE
        case M_KNOB: {
            int8_t preset = knob_preset(knob_keycode(BASE, false), knob_keycode(BASE, true));
            c.name = "Knob turn", c.icon = icon_knob, snprintf(c.value, sizeof(c.value), "%s", preset < 0 ? "Custom" : knob_presets[preset].name);
            if (preset >= 0) c.slider = preset * 255 / (ARRAY_SIZE(knob_presets) - 1);
            break;
        }
#endif
        case M_REVERSE: c.name = "Knob dir", c.icon = icon_dir, snprintf(c.value, sizeof(c.value), "%s", cfg.knob_reverse ? "Rev" : "Fwd"); break;
        case M_FLIP: c.name = "Flip", c.icon = icon_flip, snprintf(c.value, sizeof(c.value), "%s", cfg.oled_flip ? "On" : "Off"); break;
        case M_DEFAULT: c.name = "Start layer", c.icon = icon_layer, snprintf(c.value, sizeof(c.value), "%s", get_highest_layer(default_layer_state) ? "Macro" : "Base"); break;
        case M_BOOT:
            c.name = "Boot", c.icon = icon_boot, c.hint = menu_editing ? "Push again" : "Push to flash";
            snprintf(c.value, sizeof(c.value), "%s", menu_editing ? "Sure?" : "");
            break;
        default: c.name = "Exit", c.icon = icon_exit, c.hint = "Push to close", c.value[0] = 0; break;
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
        case M_EDGE:
            cfg.edge_mode = (cfg.edge_mode + EDGE_MODES + step) % EDGE_MODES;
            eeconfig_update_kb(cfg.raw);
            break;
        case M_EDGE_HUE:
            cfg.edge_hue += step * 8;
            eeconfig_update_kb(cfg.raw);
            break;
        case M_EDGE_LEVEL: edge_adjust(step > 0 ? EDGE_UP : EDGE_DOWN); break;
        case M_OLED:
            cfg.oled_level = step > 0 ? MIN(cfg.oled_level + 1, 15) : MAX(cfg.oled_level - 1, 1);
#ifdef OLED_ENABLE
            oled_set_brightness(cfg.oled_level * 17);
#endif
            eeconfig_update_kb(cfg.raw);
            break;
#ifdef DYNAMIC_KEYMAP_ENABLE
        case M_KNOB: { // a custom pair (-1) steps to the first or last preset
            int8_t count = ARRAY_SIZE(knob_presets), preset = knob_preset(knob_keycode(BASE, false), knob_keycode(BASE, true));
            preset       = preset < 0 ? (step > 0 ? 0 : count - 1) : (preset + count + step) % count;
            dynamic_keymap_set_encoder(BASE, 0, false, knob_presets[preset].ccw);
            dynamic_keymap_set_encoder(BASE, 0, true, knob_presets[preset].cw);
            break;
        }
#endif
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

// "Knob dir" = Rev: swap the direction before the keymap lookup, so it applies to every layer and the menu.
bool pre_process_record_kb(uint16_t keycode, keyrecord_t *record) {
    if (cfg.knob_reverse && IS_ENCODEREVENT(record->event)) {
        bool cw               = record->event.type == ENCODER_CW_EVENT;
        record->event.type    = cw ? ENCODER_CCW_EVENT : ENCODER_CW_EVENT;
        record->event.key.row = cw ? KEYLOC_ENCODER_CCW : KEYLOC_ENCODER_CW;
        keycode               = keymap_key_to_keycode(layer_switch_get_layer(record->event.key), record->event.key);
    }
    return pre_process_record_user(keycode, record);
}

static void menu_turn(int8_t step) {
    if (menu_editing) {
        menu_adjust(step);
    } else {
        menu_item       = (menu_item + M_COUNT + step) % M_COUNT;
        menu_slide      = step;
        menu_slide_time = timer_read();
    }
}

bool process_record_kb(uint16_t keycode, keyrecord_t *record) {
    bool knob_key  = record->event.key.row == 4 && record->event.key.col == 0;
    bool knob_turn = IS_ENCODEREVENT(record->event);

    // The menu is modal: the knob turns and selects, any other key closes it. Releases pass through so
    // layer keys held when it opened still let go.
    if (menu_open) {
        if (!record->event.pressed) return true;
        if (knob_turn) {
            menu_turn(record->event.type == ENCODER_CW_EVENT ? 1 : -1);
            return false;
        }
        knob_key ? menu_select() : open_menu(false);
        return false;
    }

    if (!process_record_user(keycode, record)) return false;

    if (keycode == KC_MENU_OPEN) {
        if (record->event.pressed) open_menu(true);
        return false;
    }
    if (keycode >= EDGE_MODE && keycode <= EDGE_DOWN && record->event.pressed) edge_adjust(keycode);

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

    if (record->event.pressed && (knob_turn || (knob_key && (!IS_QK_LAYER_TAP(keycode) || record->tap.count)))) {
        describe(keycode, knob_action);
        knob_action_time = timer_read();
    }
    return true;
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

// Proportional text; y is the top of the capitals. Only the glyphs' own pixels are drawn.
static void text(int x, int y, const char *str, const font_t *font, bool on) {
    for (; *str; str++) {
        if (*str < 32 || *str > 126) continue;
        const glyph_t *g      = &font->glyphs[*str - 32];
        uint8_t        stride = (g->w + 7) / 8;
        for (uint8_t row = 0; row < g->h; row++) {
            for (uint8_t col = 0; col < g->w; col++) {
                if (font->bits[g->offset + row * stride + col / 8] >> (7 - col % 8) & 1) fill(x + g->x + col, y + g->y + row, 1, 1, on);
            }
        }
        x += g->advance;
    }
}
static int text_width(const char *str, const font_t *font) {
    int w = 0;
    for (; *str; str++) w += *str < 32 || *str > 126 ? 0 : font->glyphs[*str - 32].advance;
    return w;
}
static void text_centre(int cx, int y, const char *str, const font_t *font, bool on) { text(cx - text_width(str, font) / 2, y, str, font, on); }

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
    text_centre(32, 16, "Macro", &font_big, true);
    text_centre(32, 36, "Pad", &font_big, true);
    text_centre(32, 58, "4 x 4", &font_small, true);
    uint8_t lit = t / 110; // keys light up one by one
    for (uint8_t k = 0; k < 16; k++) rect(6 + (k % 4) * 14, 72 + (k / 4) * 14, 11, 11, k < lit);
}

// Home: what every key does on the active layer (Vial remaps included), pressed keys inverted,
// so the pad needs no printed legends. Holding the knob shows the FN layer the same way.
static void draw_home(bool force) {
    // Redraw only on a change (or once a second, to pick up Vial edits): a full redraw resends the whole screen.
    static uint32_t last, last_time;
    bool            acting = knob_action[0] && timer_elapsed(knob_action_time) < 800;
    uint32_t        state  = (layer_state | default_layer_state) << 24 | (uint32_t)(dm_recording & 3) << 22 | (uint32_t)(dm_recording && (timer_read() / 400 & 1)) << 21;
    for (uint8_t k = 0; k < 16; k++) state |= (uint32_t)matrix_is_on(k / 4, k % 4) << k;
    if (!acting) knob_action[0] = 0;
    if (!force && !acting && state == last && timer_elapsed32(last_time) < 1000) return;
    last      = acting ? ~state : state; // always redraw once the action name expires
    last_time = timer_read32();

    char buf[11];
    fill(0, 0, 64, 128, false);

    // Header: layer and what turning the knob does; for a moment after a turn or click, what it just sent.
    // Blinks REC while a dynamic macro records.
    if (dm_recording) {
        bool blink = timer_read() / 400 & 1;
        snprintf(buf, sizeof(buf), "Rec %d", dm_recording > 0 ? 1 : 2);
        fill(0, 0, 64, 11, blink);
        text_centre(32, 2, buf, &font_bold, !blink);
    } else {
        fill(0, 0, 64, 11, true);
        if (acting) {
            text_centre(32, 2, knob_action, &font_bold, false);
        } else {
            uint8_t layer  = get_highest_layer(layer_state | default_layer_state);
            uint8_t turn   = layer_switch_get_layer((keypos_t){.row = KEYLOC_ENCODER_CW, .col = 0});
            int8_t  preset = knob_preset(knob_keycode(turn, false), knob_keycode(turn, true));
            text(1, 2, layer < ARRAY_SIZE(layer_names) ? layer_names[layer] : "?", &font_bold, false);
            if (preset >= 0) text(64 - text_width(knob_presets[preset].name, &font_small), 2, knob_presets[preset].name, &font_small, false);
        }
    }

    // The 16 keys, one group per key row.
    for (uint8_t row = 0; row < 4; row++) {
        for (uint8_t col = 0; col < 4; col++) {
            keypos_t pos = {.row = row, .col = col};
            uint8_t x = (row / 2) * 32;
            uint8_t y = 15 + (row % 2) * 57 + col * 13;
            describe(keymap_key_to_keycode(layer_switch_get_layer(pos), pos), buf);
            // Two columns of eight, read down each column in physical row order.
            for (int i = strlen(buf); i > 0 && text_width(buf, &font_small) > 30; --i) buf[i-1] = 0;
            if (matrix_is_on(row, col)) fill(x, y - 1, 32, 12, true);
            text(x + 1, y, buf, &font_small, !matrix_is_on(row, col));
        }
    }
}

// Settings as a carousel of cards: icon, name, big value, slider, hint; cards slide in as you turn.
static void draw_menu(void) {
    fill(0, 0, 64, 128, false);
    text_centre(32, 0, "Settings", &font_bold, true);
    for (uint8_t i = 0; i < M_COUNT; i++) { // position dots
        int x = 32 - M_COUNT * 2 + i * 4;
        i == menu_item ? fill(x, 11, 3, 3, true) : fill(x + 1, 12, 1, 1, true);
    }

    uint16_t elapsed = timer_elapsed(menu_slide_time);
    int      ox      = elapsed < 160 ? menu_slide * (160 - elapsed) * 48 / 160 : 0;
    menu_card_t c    = menu_card(menu_item);

    bitmap(20 + ox, 22, c.icon, ICON_SIZE, ICON_SIZE);
    if (!menu_editing) { // neighbours hint
        text(1, 30, "<", &font_small, true);
        text(57, 30, ">", &font_small, true);
    }
    text_centre(32 + ox, 54, c.name, &font_bold, true);

    if (c.value[0]) {
        bool          big  = text_width(c.value, &font_big) <= 60;
        const font_t *font = big ? &font_big : &font_bold;
        if (menu_editing) fill(0, 66, 64, 20, true);
        text_centre(32 + (menu_editing ? 0 : ox), big ? 69 : 72, c.value, font, !menu_editing);
    }
    if (c.slider >= 0) {
        rect(6, 94, 52, 6, false);
        fill(7, 95, MIN(c.slider, 255) * 50 / 255, 4, true);
    }
    text_centre(32, 116, c.hint, &font_small, true);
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
    bool           fresh  = want != screen;
    if (fresh) {
        oled_clear();
        screen = want;
    }
    switch (screen) {
        case 0: draw_splash(t); break;
        case 1: draw_home(fresh); break;
        case 2: draw_menu(); break;
        case 3: draw_screensaver(); break;
    }
    return false;
}
#endif

// ---------------------------------------------------------------- RGB

#ifdef RGB_MATRIX_ENABLE
#    define EDGE_FIRST 16

static void draw_edge(uint8_t led_min, uint8_t led_max) {
    if (cfg.edge_mode == EDGE_MATCH) return;
    uint8_t level = cfg.edge_mode == EDGE_OFF ? 0 : cfg.edge_level * RGB_MATRIX_MAXIMUM_BRIGHTNESS / 15;
    if (cfg.edge_mode == EDGE_BREATHE) level = scale8(level, sin8(timer_read32() / 16));
    for (uint8_t led = MAX(led_min, EDGE_FIRST); led < led_max; led++) {
        uint8_t turn   = cfg.edge_mode == EDGE_SPIN ? (led - EDGE_FIRST) * 256 / (RGB_MATRIX_LED_COUNT - EDGE_FIRST) - timer_read32() / 16 : 0;
        rgb_t   colour = hsv_to_rgb((hsv_t){cfg.edge_hue + turn, 255, level});
        rgb_matrix_set_color(led, colour.r, colour.g, colour.b);
    }
}

// On any layer above BASE, light only the keys that do something there; all keys blue in the menu.
bool rgb_matrix_indicators_advanced_kb(uint8_t led_min, uint8_t led_max) {
    draw_edge(led_min, led_max);
    if (!rgb_matrix_indicators_advanced_user(led_min, led_max)) return false;
    if (dm_recording) { // recording a dynamic macro: everything red
        for (uint8_t led = led_min; led < led_max; led++) rgb_matrix_set_color(led, rgb_matrix_get_val(), 0, 0);
        return false;
    }
    uint8_t layer = get_highest_layer(layer_state);
    if (layer == 0 && !menu_open) return true;
    uint8_t v      = rgb_matrix_get_val();
    rgb_t   colour = menu_open ? (rgb_t){0, v / 2, v} : layer == FN ? (rgb_t){v, v, v} : (rgb_t){v, v / 3, 0};
    for (uint8_t row = 0; row < 4; row++) {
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
