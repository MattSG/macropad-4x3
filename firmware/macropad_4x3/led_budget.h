// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once
#include <stdint.h>
#include <stddef.h>

// 150 mA nominal PWM budget at 12 mA/channel. Leave room for idle current,
// channel variation and the level shifter below the TPS2553 limit.
#define LED_PWM_SUM (150u * 255u / 12u)
static inline void limit_led_frame(uint8_t *pixels, size_t n) {
    uint32_t sum = 0;
    for (size_t i = 0; i < n; ++i) sum += pixels[i];
    if (sum <= LED_PWM_SUM) return;
    for (size_t i = 0; i < n; ++i) pixels[i] = pixels[i] * LED_PWM_SUM / sum;
}
