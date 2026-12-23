// SPDX-License-Identifier: GPL-2.0-or-later
#include QMK_KEYBOARD_H
#include "usb_device_state.h"
#include "ws2812.h"
#include "led_budget.h"
#include "analog.h"

// Allow the current-limited rail to charge the LED reservoir before data.
#define LED_SETTLE_MS 40
static volatile uint32_t enabled_at;
static volatile bool rail_enabled;

static volatile uint8_t tier;
static uint8_t candidate;
static uint32_t stable_since, sampled;

static void select_limit(uint8_t level) {
    // External pull-downs guarantee the low limit in reset and BOOTSEL.
    gpio_write_pin(GP1, level == 2);
    gpio_write_pin(GP0, level >= 1);
    gpio_set_pin_output(GP0);
    gpio_set_pin_output(GP1);
    tier = level;
}
void notify_usb_device_state_change_kb(struct usb_device_state state) {
    bool enable = state.configure_state == USB_DEVICE_STATE_CONFIGURED;
    rail_enabled = false;
    select_limit(0);
    candidate = 0;
    gpio_write_pin(GP2, enable);
    gpio_set_pin_output(GP2);
    if (enable) {
        enabled_at = timer_read32();
        rail_enabled = true;
    }
    notify_usb_device_state_change_user(state);
}

// The RP2040 vendor driver copies the frame into its DMA buffer synchronously.
// Limit at the last possible point, including indicators and Vial direct writes.
// Restore source pixels for effects which update only part of a frame.
extern ws2812_led_t ws2812_leds[RGB_MATRIX_LED_COUNT];
void __real_ws2812_flush(void);
void __wrap_ws2812_flush(void) {
    if (!rail_enabled || usb_device_state_get_configure_state() != USB_DEVICE_STATE_CONFIGURED ||
        timer_elapsed32(enabled_at) < LED_SETTLE_MS) return;
    _Static_assert(sizeof(ws2812_led_t) == 3, "RGB only");
    ws2812_led_t saved[RGB_MATRIX_LED_COUNT];
    memcpy(saved, ws2812_leds, sizeof(saved));
    limit_led_tier((uint8_t *)ws2812_leds, sizeof(saved), tier);
    __real_ws2812_flush();
    memcpy(ws2812_leds, saved, sizeof(saved));
}

static uint16_t cc_mv(pin_t pin) {
    (void)analogReadPin(pin); // settle after changing ADC channel
    return (uint32_t)analogReadPin(pin) * 3300u / 4095u;
}

void led_power_task(void) {
    if (!rail_enabled || timer_elapsed32(enabled_at) < LED_SETTLE_MS || timer_elapsed32(sampled) < 5) return;
    sampled = timer_read32();
    uint16_t a = cc_mv(GP26), b = cc_mv(GP27);
    uint8_t next = cc_tier(a,b);
    if (!rail_enabled) return;
    if (next != candidate) {
        candidate = next;
        stable_since = sampled;
    }
    if (next < tier) {
        select_limit(next);
        __wrap_ws2812_flush(); // replace the latched high-current frame immediately
    } else if (next > tier && timer_elapsed32(stable_since) >= 150) {
        select_limit(next);
    }
}
