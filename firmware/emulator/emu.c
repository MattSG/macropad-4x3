// PC emulator for the macropad's OLED: runs the real QMK oled_driver.c plus the keyboard's
// macropad_4x3.c and keymap.c, decodes the SSD1306 command/data stream into a 128x64 panel and
// writes frames for a scripted demo. Usage: emu <out.raw> <captions.txt>
#include <stdio.h>
#include "quantum.h"
#include "i2c_master.h"

uint32_t      emu_ms;
layer_state_t layer_state, default_layer_state = 1;
static bool   matrix[MATRIX_ROWS][MATRIX_COLS];
static uint32_t last_activity, eeprom;
extern const uint16_t keymaps[][MATRIX_ROWS][MATRIX_COLS], encoder_map[][NUM_ENCODERS][NUM_DIRECTIONS];
static uint16_t knob_map[4][2]; // the encoder map as Vial keeps it in EEPROM: [layer][0 = cw, 1 = ccw]

// ------------------------------------------------------------ SSD1306 panel
static uint8_t gddram[8][128];
static uint8_t col_lo, col_hi = 127, page_lo, page_hi = 7, col, page, contrast = 0x7f;
static bool    display_on, inverted, seg_remap, com_reverse;
static uint8_t pending[8], pending_len, pending_need;

static void command(uint8_t c) {
    if (pending_need) {
        pending[pending_len++] = c;
        if (pending_len < pending_need) return;
        switch (pending[0]) {
            case 0x21: col_lo = pending[1], col_hi = pending[2], col = col_lo; break;
            case 0x22: page_lo = pending[1] & 7, page_hi = pending[2] & 7, page = page_lo; break;
            case 0x81: contrast = pending[1]; break;
        }
        pending_need = 0;
        return;
    }
    static const uint8_t arg_count[256] = {[0x20] = 1, [0x21] = 2, [0x22] = 2, [0x81] = 1, [0x8D] = 1, [0xA8] = 1, [0xD3] = 1, [0xD5] = 1,
                                           [0xD9] = 1, [0xDA] = 1, [0xDB] = 1, [0x26] = 6, [0x27] = 6, [0x29] = 5, [0x2A] = 5, [0xA3] = 2};
    if (arg_count[c]) {
        pending[0] = c, pending_len = 1, pending_need = arg_count[c] + 1;
        return;
    }
    if (c == 0xAE) display_on = false;
    if (c == 0xAF) display_on = true;
    if (c == 0xA6) inverted = false;
    if (c == 0xA7) inverted = true;
    if (c == 0xA0) seg_remap = false;
    if (c == 0xA1) seg_remap = true;
    if (c == 0xC0) com_reverse = false;
    if (c == 0xC8) com_reverse = true;
}

static void data(uint8_t d) {
    gddram[page][col] = d;
    if (++col > col_hi) {
        col = col_lo;
        if (++page > page_hi) page = page_lo;
    }
}

void         i2c_init(void) {}
i2c_status_t i2c_transmit(uint8_t a, const uint8_t *d, uint16_t n, uint16_t t) {
    bool is_data = d[0] == 0x40;
    for (uint16_t i = 1; i < n; i++) is_data ? data(d[i]) : command(d[i]);
    return 0;
}
i2c_status_t i2c_transmit_P(uint8_t a, const uint8_t *d, uint16_t n, uint16_t t) { return i2c_transmit(a, d, n, t); }
i2c_status_t i2c_write_register(uint8_t a, uint8_t reg, const uint8_t *d, uint16_t n, uint16_t t) {
    for (uint16_t i = 0; i < n; i++) reg == 0x40 ? data(d[i]) : command(d[i]);
    return 0;
}

// Pixel as the glass shows it (physical 128 x 64), brightness 0-255.
static uint8_t panel_pixel(int x, int y) {
    if (!display_on) return 0;
    int c = seg_remap ? 127 - x : x, r = com_reverse ? 63 - y : y;
    bool on = (gddram[r / 8][c] >> (r % 8)) & 1;
    return (on ^ inverted) ? 90 + contrast * 165 / 255 : 0;
}

// ------------------------------------------------------------ QMK stand-ins
uint8_t get_highest_layer(layer_state_t s) {
    for (int l = 31; l >= 0; l--)
        if ((s >> l) & 1) return l;
    return 0;
}
void     set_single_persistent_default_layer(uint8_t l) { default_layer_state = 1u << l; }
uint16_t keymap_key_to_keycode(uint8_t l, keypos_t k) { return k.row >= KEYLOC_ENCODER_CCW ? knob_map[l][k.row == KEYLOC_ENCODER_CCW] : keymaps[l][k.row][k.col]; }
void     dynamic_keymap_set_encoder(uint8_t l, uint8_t e, bool cw, uint16_t kc) { knob_map[l][!cw] = kc; }
bool     matrix_is_on(uint8_t r, uint8_t c) { return matrix[r][c]; }
uint32_t last_input_activity_elapsed(void) { return emu_ms - last_activity; }
led_t    host_keyboard_led_state(void) { return (led_t){0}; }
void     reset_keyboard(void) { puts("reset_keyboard()"); }
uint32_t eeconfig_read_kb(void) { return eeprom; }
void     eeconfig_update_kb(uint32_t v) { eeprom = v; }
void     eeconfig_init_user(void) {}
void     keyboard_pre_init_user(void) {}
void     keyboard_post_init_user(void) {}
bool     process_record_user(uint16_t k, keyrecord_t *r) { return true; }
bool     pre_process_record_user(uint16_t k, keyrecord_t *r) { return true; }
oled_rotation_t oled_init_user(oled_rotation_t r) { return r; }
bool     oled_task_user(void) { return true; }
bool     dynamic_macro_record_start_user(int8_t d) { return true; }
bool     dynamic_macro_record_end_user(int8_t d) { return true; }
bool     dynamic_macro_valid_key_user(uint16_t k, keyrecord_t *r) { return true; }
uint8_t  layer_switch_get_layer(keypos_t k) { // highest active layer with a non-transparent key here
    for (int l = 31; l > 0; l--)
        if (((layer_state | default_layer_state) >> l & 1) && keymap_key_to_keycode(l, k) != KC_TRNS) return l;
    return 0;
}

static bool    rgb_on = true;
static uint8_t rgb_mode = 3, rgb_hue = 150, rgb_sat = 220, rgb_val = 64, rgb_speed = 64;
#define CLAMP_ADD(v, d, hi) v = (uint8_t)MAX(0, MIN((int)(hi), (int)(v) + (d)))
bool    rgb_matrix_is_enabled(void) { return rgb_on; }
uint8_t rgb_matrix_get_mode(void) { return rgb_mode; }
uint8_t rgb_matrix_get_hue(void) { return rgb_hue; }
uint8_t rgb_matrix_get_sat(void) { return rgb_sat; }
uint8_t rgb_matrix_get_val(void) { return rgb_val; }
uint8_t rgb_matrix_get_speed(void) { return rgb_speed; }
void    rgb_matrix_toggle(void) { rgb_on = !rgb_on; }
void    rgb_matrix_step(void) { rgb_mode = rgb_mode % 14 + 1; }
void    rgb_matrix_step_reverse(void) { rgb_mode = rgb_mode == 1 ? 14 : rgb_mode - 1; }
void    rgb_matrix_increase_val(void) { CLAMP_ADD(rgb_val, 16, RGB_MATRIX_MAXIMUM_BRIGHTNESS); }
void    rgb_matrix_decrease_val(void) { CLAMP_ADD(rgb_val, -16, 255); }
void    rgb_matrix_increase_hue(void) { rgb_hue += 8; }
void    rgb_matrix_decrease_hue(void) { rgb_hue -= 8; }
void    rgb_matrix_increase_sat(void) { CLAMP_ADD(rgb_sat, 16, 255); }
void    rgb_matrix_decrease_sat(void) { CLAMP_ADD(rgb_sat, -16, 255); }
void    rgb_matrix_increase_speed(void) { CLAMP_ADD(rgb_speed, 16, 255); }
void    rgb_matrix_decrease_speed(void) { CLAMP_ADD(rgb_speed, -16, 255); }

void keyboard_pre_init_kb(void);
void keyboard_post_init_kb(void);
void eeconfig_init_kb(void);
bool process_record_kb(uint16_t keycode, keyrecord_t *record);
bool pre_process_record_kb(uint16_t keycode, keyrecord_t *record);
bool dynamic_macro_record_start_kb(int8_t direction), dynamic_macro_record_end_kb(int8_t direction);

// ------------------------------------------------------------ demo script
static FILE *frames, *captions;
static uint32_t next_frame, frame_count;

static void run(uint32_t ms) {
    for (uint32_t end = emu_ms + ms; emu_ms < end; emu_ms++) {
        oled_task();
        if (emu_ms >= next_frame) {
            next_frame += 40; // 25 fps
            uint8_t img[128 * 64];
            for (int y = 0; y < 64; y++)
                for (int x = 0; x < 128; x++) img[y * 128 + x] = panel_pixel(x, y);
            fwrite(img, 1, sizeof(img), frames);
            frame_count++;
        }
    }
}
static void skip(uint32_t ms) { // fast-forward without frames
    for (uint32_t end = emu_ms + ms; emu_ms < end; emu_ms++) oled_task();
    next_frame = emu_ms;
}
static void caption(const char *text) { fprintf(captions, "%u %s\n", (unsigned)frame_count, text); }

static void activity(void) {
    last_activity = emu_ms;
    oled_on();
}
static void key_event(uint8_t row, uint8_t col, bool pressed, uint8_t taps) {
    if (row < 3) matrix[row][col] = pressed;
    activity();
    uint16_t    kc = keymaps[get_highest_layer(layer_state | default_layer_state)][row][col];
    if (kc == KC_TRNS) kc = keymaps[0][row][col];
    keyrecord_t r  = {.event = {.key = {.row = row, .col = col}, .type = KEY_EVENT, .pressed = pressed}, .tap = {.count = taps}};
    if (!process_record_kb(kc, &r)) return;
    // The bits of QMK's action layer the demo needs.
    if (IS_QK_LAYER_TAP(kc) && !taps) pressed ? (layer_state |= 1u << ((kc >> 8) & 0xF)) : (layer_state &= ~(1u << ((kc >> 8) & 0xF)));
    if (IS_QK_TOGGLE_LAYER(kc) && pressed) layer_state ^= 1u << (kc & 0x1F);
    static int8_t recording; // QMK's dynamic macros start and stop on the REC key's release
    if ((kc == DM_REC1 || kc == DM_REC2) && !pressed) {
        recording ? dynamic_macro_record_end_kb(recording) : dynamic_macro_record_start_kb(kc == DM_REC1 ? 1 : -1);
        recording = recording ? 0 : kc == DM_REC1 ? 1 : -1;
    }
}
static void tap(uint8_t row, uint8_t col, uint32_t hold) {
    bool knob = row == 3;
    if (!knob) key_event(row, col, true, 0);
    run(hold);
    if (knob) key_event(row, col, true, 1); // LT tap resolves on release
    key_event(row, col, false, knob);
    run(120);
}
static void knob_hold_begin(void) { run(200), key_event(3, 0, true, 0); } // after TAPPING_TERM
static void knob_hold_end(void) { key_event(3, 0, false, 0); }
static void turn(int detents, uint32_t gap) {
    for (int i = 0; i < abs(detents); i++) {
        activity();
        for (int pressed = 1; pressed >= 0; pressed--) { // as QMK's encoder map: one key event pair per detent
            bool        cw = detents > 0;
            keyrecord_t r  = {.event = {.key = {.row = cw ? KEYLOC_ENCODER_CW : KEYLOC_ENCODER_CCW}, .type = cw ? ENCODER_CW_EVENT : ENCODER_CCW_EVENT, .pressed = pressed}};
            if (!pre_process_record_kb(0, &r)) continue;
            uint16_t kc = keymap_key_to_keycode(layer_switch_get_layer(r.event.key), r.event.key);
            if (!process_record_kb(kc, &r) || !pressed) continue;
            if (kc == RM_VALU) rgb_matrix_increase_val();
            if (kc == RM_VALD) rgb_matrix_decrease_val();
        }
        run(gap);
    }
}
static void knob_push(void) { tap(3, 0, 90); }

int main(int argc, char **argv) {
    frames   = fopen(argv[1], "wb");
    captions = fopen(argv[2], "w");
    memcpy(knob_map, encoder_map, sizeof(knob_map));
    eeconfig_init_kb();
    keyboard_pre_init_kb();
    oled_init(OLED_ROTATION_0);
    keyboard_post_init_kb();

    caption("Power on: boot splash");
    run(2200);
    caption("Home: every key's action, pressed key inverted");
    static const uint8_t keys[][2] = {{0, 0}, {1, 1}, {2, 3}, {0, 2}, {1, 2}, {2, 0}};
    for (int i = 0; i < 6; i++) tap(keys[i][0], keys[i][1], 260);
    run(600);
    caption("BASE keys: undo, redo, copy, paste...");
    tap(0, 0, 300), run(300), tap(0, 2, 300), run(300), tap(0, 3, 300), run(300);
    caption("...snip, task view, desktop, lock");
    tap(1, 0, 300), run(300), tap(1, 1, 300), run(300), tap(1, 2, 300), run(300);
    caption("...media and mic mute");
    tap(2, 1, 300), run(300), tap(2, 3, 300), run(700);
    caption("Turn the knob: volume");
    turn(6, 120), turn(-3, 120), run(400);
    caption("Tap the knob: mute");
    knob_push(), run(700);
    caption("Hold the knob: FN key legend, turn for RGB");
    knob_hold_begin(), run(1200), turn(-2, 300), turn(2, 300), run(600), knob_hold_end(), run(600);
    caption("Hold knob alone, release: menu");
    knob_hold_begin(), run(700), knob_hold_end(), run(900);
    caption("Turn to scroll the menu");
    turn(12, 220), turn(-12, 140), run(400);
    caption("RGB on/off");
    knob_push(), run(500), knob_push(), run(500);
    caption("Effect: push to edit, turn, push to save");
    turn(1, 300), knob_push(), run(400), turn(3, 350), run(800), knob_push(), run(400);
    caption("Brightness, hue, saturation, speed");
    turn(1, 300), knob_push(), turn(-2, 300), turn(1, 300), knob_push(), run(300);
    turn(1, 300), knob_push(), turn(4, 200), knob_push(), run(300);
    turn(1, 300), turn(1, 300), run(300);
    caption("Edge lights: own mode, hue and level");
    turn(1, 400), knob_push(), turn(-1, 600), turn(-1, 600), turn(2, 500), knob_push(), run(400);
    turn(1, 300), knob_push(), turn(5, 200), knob_push(), run(300);
    turn(1, 300), knob_push(), turn(-3, 250), turn(3, 200), knob_push(), run(300);
    caption("OLED brightness");
    turn(1, 300), knob_push(), turn(-3, 250), turn(3, 250), knob_push(), run(400);
    caption("Knob turn: presets (any keys in Vial)");
    turn(1, 300), knob_push(), turn(7, 600), turn(1, 600), knob_push(), run(500);
    caption("Knob direction: forward / reversed");
    turn(1, 300), knob_push(), run(600), knob_push(), run(500);
    caption("Flip the screen 180 degrees");
    turn(1, 300), knob_push(), run(1500), knob_push(), run(800);
    caption("Start-up layer: BASE or MACRO");
    turn(1, 300), knob_push(), run(700), knob_push(), run(500);
    caption("Bootloader asks first; turning cancels");
    turn(1, 400), run(300), knob_push(), run(1200), turn(1, 500), run(300);
    caption("Exit");
    turn(1, 400), run(500), knob_push(), run(600);
    caption("Knob turn is now Scroll");
    tap(0, 0, 250), tap(1, 2, 250), tap(2, 1, 250);
    turn(4, 150), turn(-3, 150), run(500);
    caption("Knob set to undo / redo in Vial");
    dynamic_keymap_set_encoder(0, 0, false, C(KC_Z)), dynamic_keymap_set_encoder(0, 0, true, C(KC_Y));
    run(700), turn(-3, 400), turn(2, 400), run(1000);
    knob_hold_begin(), run(700), knob_hold_end(), run(300), turn(10, 100), run(1500), tap(0, 0, 100), run(300);
    caption("Knob + top-right key: MACRO layer (F13-F24)");
    knob_hold_begin(), tap(0, 3, 200), knob_hold_end(), run(300);
    tap(0, 1, 300), tap(1, 3, 300), run(800);
    caption("Knob + REC 1: record a macro (keys go red)");
    knob_hold_begin(), tap(1, 0, 250), knob_hold_end(), run(400);
    tap(0, 0, 250), tap(0, 1, 250), tap(0, 3, 250), run(500);
    caption("Knob + REC 1 again stops; PLAY 1 replays it");
    knob_hold_begin(), tap(1, 0, 250), run(400), tap(1, 1, 300), knob_hold_end(), run(800);
    caption("Idle 30 s: starfield (screen off at 2 min)");
    skip(30000), run(4000);
    caption("Any key wakes it");
    tap(1, 0, 300), run(1500);
    fclose(frames);
    fclose(captions);
    return 0;
}
