// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
//
// 3x4 COL2ROW key matrix (rows GP15/GP14/GP26 driven low, columns GP0-GP3 read with pull-ups)
// plus the encoder push switch on GP8, which reads as row 3 column 0 so it can use any keycode.
#include "matrix.h"
#include "gpio.h"
#include "wait.h"

static const pin_t row_pins[] = {GP15, GP14, GP26};
static const pin_t col_pins[] = {GP0, GP1, GP2, GP3};
#define KEY_ROWS (sizeof(row_pins) / sizeof(row_pins[0]))

void matrix_init_custom(void) {
    for (uint8_t r = 0; r < KEY_ROWS; r++) gpio_set_pin_input_high(row_pins[r]);
    for (uint8_t c = 0; c < MATRIX_COLS; c++) gpio_set_pin_input_high(col_pins[c]);
    gpio_set_pin_input_high(KNOB_SWITCH_PIN);
}

bool matrix_scan_custom(matrix_row_t current_matrix[]) {
    bool changed = false;
    for (uint8_t r = 0; r < KEY_ROWS; r++) {
        gpio_set_pin_output(row_pins[r]);
        gpio_write_pin_low(row_pins[r]);
        matrix_output_select_delay();
        matrix_row_t row = 0;
        for (uint8_t c = 0; c < MATRIX_COLS; c++) {
            if (!gpio_read_pin(col_pins[c])) row |= (matrix_row_t)1 << c;
        }
        gpio_set_pin_input_high(row_pins[r]);
        matrix_output_unselect_delay(r, row != 0);
        changed |= current_matrix[r] != row;
        current_matrix[r] = row;
    }
    matrix_row_t knob = gpio_read_pin(KNOB_SWITCH_PIN) ? 0 : 1;
    changed |= current_matrix[3] != knob;
    current_matrix[3] = knob;
    return changed;
}
