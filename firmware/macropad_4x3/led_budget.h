// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
#include <stdint.h>
#include <stddef.h>

// Conservative Type-C CC windows in millivolts. A second live line, ADC
// overrange, an open cable or any guard-band value falls back to USB default.
static inline uint8_t cc_tier(uint16_t a, uint16_t b) {
    if (a > 150 && b > 150) return 0;
    uint16_t mv = a > b ? a : b;
    if (mv >= 1350 && mv <= 2150) return 2;
    if (mv >= 720 && mv <= 1180) return 1;
    return 0;
}
#define LED_PWM_SUM (150u * 255u / 12u)
static inline void limit_led_tier(uint8_t *pixels, size_t n, uint8_t tier) {
    uint32_t sum = 0;
    uint32_t budget = tier == 2 ? 90u * 255u : tier == 1 ? 750u * 255u / 12u : LED_PWM_SUM;
    for (size_t i = 0; i < n; ++i) {
        if (!tier && pixels[i] > 80) pixels[i] = 80;
        sum += pixels[i];
    }
    if (sum <= budget) return;
    for (size_t i = 0; i < n; ++i) pixels[i] = pixels[i] * budget / sum;
}
static inline void limit_led_frame(uint8_t *pixels, size_t n) {
    limit_led_tier(pixels,n,0);
}
