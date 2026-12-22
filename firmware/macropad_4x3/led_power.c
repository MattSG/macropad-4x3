// SPDX-License-Identifier: GPL-2.0-or-later
#include QMK_KEYBOARD_H
#include "usb_device_state.h"
#include "ws2812.h"
#include "led_budget.h"

// Allow the current-limited rail to charge the Rev 4.1 reservoir before data.
#define LED_SETTLE_MS 40
static volatile uint32_t enabled_at;
static volatile bool rail_enabled;

// Rev 4: U3 is normally off via R5. GP29 is the module's fourth left pin.
void notify_usb_device_state_change_kb(struct usb_device_state state) {
    bool enable = state.configure_state == USB_DEVICE_STATE_CONFIGURED;
    rail_enabled = false;
    gpio_write_pin(GP29, enable);
    gpio_set_pin_output(GP29);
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
    limit_led_frame((uint8_t *)ws2812_leds, sizeof(saved));
    __real_ws2812_flush();
    memcpy(ws2812_leds, saved, sizeof(saved));
}
