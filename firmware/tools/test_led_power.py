"""Compile the production USB hook and DMA wrapper against small host stubs."""
from pathlib import Path
import subprocess
import tempfile

src = Path(__file__).resolve().parents[1] / "macropad_4x3"
with tempfile.TemporaryDirectory() as d:
    tmp = Path(d)
    for header in ("usb_device_state.h", "ws2812.h"):
        (tmp / header).touch()
    (tmp / "mock.h").write_text(r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#define RGB_MATRIX_LED_COUNT 30
#define GP29 29
enum { INIT, USB_DEVICE_STATE_CONFIGURED, SUSPEND };
struct usb_device_state { int configure_state; };
typedef struct { uint8_t g,r,b; } ws2812_led_t;
static uint32_t now;
static int state, sends, callbacks;
static bool en;
static void gpio_write_pin(int pin,bool value) { assert(pin==29); en=value; }
static void gpio_set_pin_output(int pin) { assert(pin==29); }
static uint32_t timer_read32(void) { return now; }
static uint32_t timer_elapsed32(uint32_t t) { return now-t; }
static int usb_device_state_get_configure_state(void) { return state; }
static void notify_usb_device_state_change_user(struct usb_device_state s) {
    assert(s.configure_state==state); callbacks++;
}
""")
    (tmp / "test.c").write_text(r"""
#define QMK_KEYBOARD_H "mock.h"
#include "led_power.c"
ws2812_led_t ws2812_leds[30];
void __real_ws2812_flush(void) {
    assert(en && state==USB_DEVICE_STATE_CONFIGURED);
    for (int i=0;i<30;i++) {
        assert(ws2812_leds[i].r==35 && ws2812_leds[i].g==35 && ws2812_leds[i].b==35);
    }
    sends++;
}
static void change(int s) {
    state=s;
    notify_usb_device_state_change_kb((struct usb_device_state){s});
    assert(en==(s==USB_DEVICE_STATE_CONFIGURED));
}
static void check(int expected) {
    __wrap_ws2812_flush();
    assert(sends==expected);
    for (size_t i=0;i<sizeof(ws2812_leds);i++) assert(((uint8_t*)ws2812_leds)[i]==255);
}
int main(void) {
    memset(ws2812_leds,255,sizeof(ws2812_leds));
    check(0); change(INIT); check(0);
    now=UINT32_MAX-20; change(USB_DEVICE_STATE_CONFIGURED);
    now+=39; check(0); now++; check(1);
    change(SUSPEND); now+=100; check(1);
    change(USB_DEVICE_STATE_CONFIGURED); now+=10; check(1);
    change(INIT); now+=50; check(1);
    change(USB_DEVICE_STATE_CONFIGURED); now+=40; check(2);
    change(SUSPEND); change(USB_DEVICE_STATE_CONFIGURED);
    now+=39; check(2); now++; check(3);
    assert(callbacks==8);
}
""")
    exe = tmp / "test.exe"
    subprocess.run(["gcc","-Wall","-Werror","-I",src,"-I",tmp,tmp/"test.c","-o",exe],check=True)
    subprocess.run([exe],check=True)
    print("USB events, startup guard, timer wrap, frame limit and source restoration passed")
