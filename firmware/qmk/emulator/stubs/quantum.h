// Just enough of QMK for macropad_4x3.c and keymap.c to build on a PC.
#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>
#include "keycodes.h"
#include "progmem.h"
#include "timer.h"
#include "wait.h"
#include "gpio.h"
#include "oled_driver.h"

#define MATRIX_ROWS 4
#define MATRIX_COLS 4
#define RGB_MATRIX_MAXIMUM_BRIGHTNESS 96
#define RGB_MATRIX_EFFECT_MAX 15
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#define MAX(a, b) ((a) > (b) ? (a) : (b))
#include "compiler_support.h"
#define _______ KC_TRNS
#define XXXXXXX KC_NO
#define MOD_LCTL 0x01
#define MOD_LSFT 0x02
#define MOD_LALT 0x04
#define MOD_LGUI 0x08
#define QK_LCTL 0x0100
#define QK_LSFT 0x0200
#define QK_LALT 0x0400
#define QK_LGUI 0x0800
#define C(kc) (QK_LCTL | (kc))
#define S(kc) (QK_LSFT | (kc))
#define A(kc) (QK_LALT | (kc))
#define G(kc) (QK_LGUI | (kc))
#define LT(layer, kc) (QK_LAYER_TAP | (((layer) & 0xF) << 8) | ((kc) & 0xFF))
#define TG(layer) (QK_TOGGLE_LAYER | ((layer) & 0x1F))
#define QK_MODS_GET_MODS(kc) (((kc) >> 8) & 0x1F)
#define QK_MODS_GET_BASIC_KEYCODE(kc) ((kc) & 0xFF)
#define QK_LAYER_TAP_GET_TAP_KEYCODE(kc) ((kc) & 0xFF)
#define QK_TOGGLE_LAYER_GET_LAYER(kc) ((kc) & 0x1F)
#define LAYOUT(k00, k01, k02, k03, k10, k11, k12, k13, k20, k21, k22, k23, knob) \
    {{k00, k01, k02, k03}, {k10, k11, k12, k13}, {k20, k21, k22, k23}, {knob, KC_NO, KC_NO, KC_NO}}

typedef enum { TICK_EVENT, KEY_EVENT, ENCODER_CW_EVENT, ENCODER_CCW_EVENT } keyevent_type_t;
typedef struct { uint8_t col, row; } keypos_t;
typedef struct { keypos_t key; uint8_t type; bool pressed; uint16_t time; } keyevent_t;
typedef struct { bool interrupted; uint8_t count; } tap_t;
typedef struct { keyevent_t event; tap_t tap; } keyrecord_t;
#define KEYLOC_ENCODER_CW 253
#define KEYLOC_ENCODER_CCW 252
#define IS_ENCODEREVENT(e) ((e).type == ENCODER_CW_EVENT || (e).type == ENCODER_CCW_EVENT)
#define NUM_ENCODERS 1
#define NUM_DIRECTIONS 2
#define ENCODER_CCW_CW(ccw, cw) {(cw), (ccw)}
typedef struct { uint8_t r, g, b; } rgb_t;
typedef union { uint8_t raw; struct { bool num_lock : 1, caps_lock : 1; }; } led_t;
typedef uint32_t layer_state_t;

extern layer_state_t layer_state, default_layer_state;
uint8_t  get_highest_layer(layer_state_t state);
#define IS_LAYER_ON(l) ((layer_state >> (l)) & 1)
void     set_single_persistent_default_layer(uint8_t layer);
uint16_t keymap_key_to_keycode(uint8_t layer, keypos_t key);
bool     matrix_is_on(uint8_t row, uint8_t col);
uint32_t last_input_activity_elapsed(void);
led_t    host_keyboard_led_state(void);
void     reset_keyboard(void);
uint32_t eeconfig_read_kb(void);
void     eeconfig_update_kb(uint32_t v);
void     eeconfig_init_user(void);
void     keyboard_pre_init_user(void);
void     keyboard_post_init_user(void);
bool     process_record_user(uint16_t keycode, keyrecord_t *record);
bool     pre_process_record_user(uint16_t keycode, keyrecord_t *record);
void     dynamic_keymap_set_encoder(uint8_t layer, uint8_t encoder, bool clockwise, uint16_t keycode);
uint8_t  layer_switch_get_layer(keypos_t key);
bool     dynamic_macro_record_start_user(int8_t direction), dynamic_macro_record_end_user(int8_t direction);
bool     dynamic_macro_valid_key_user(uint16_t keycode, keyrecord_t *record);
bool     rgb_matrix_is_enabled(void);
uint8_t  rgb_matrix_get_mode(void), rgb_matrix_get_hue(void), rgb_matrix_get_sat(void), rgb_matrix_get_val(void), rgb_matrix_get_speed(void);
void     rgb_matrix_toggle(void), rgb_matrix_step(void), rgb_matrix_step_reverse(void);
void     rgb_matrix_increase_val(void), rgb_matrix_decrease_val(void), rgb_matrix_increase_hue(void), rgb_matrix_decrease_hue(void);
void     rgb_matrix_increase_sat(void), rgb_matrix_decrease_sat(void), rgb_matrix_increase_speed(void), rgb_matrix_decrease_speed(void);
