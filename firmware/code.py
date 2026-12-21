"""USB HID firmware for the Waveshare RP2040-Zero macropad."""
import time

import board
import busio
import displayio
import keypad
import neopixel
import rotaryio
import terminalio
import usb_hid
from adafruit_display_text.label import Label
from adafruit_displayio_ssd1306 import SSD1306  # SSD1309 is command-compatible
from adafruit_hid.consumer_control import ConsumerControl
from adafruit_hid.consumer_control_code import ConsumerControlCode
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode
from i2cdisplaybus import I2CDisplayBus

KEYS = (
    Keycode.F13, Keycode.F14, Keycode.F15, Keycode.F16,
    Keycode.F17, Keycode.F18, Keycode.F19, Keycode.F20,
    Keycode.F21, Keycode.F22, Keycode.F23, Keycode.F24,
)
PALETTES = ((80, 67, 50), (58, 72, 90))
OLED_IDLE_SECONDS = 45
LAYER_HOLD_SECONDS = 0.55

matrix = keypad.KeyMatrix(
    row_pins=(board.GP15, board.GP14, board.GP26),
    column_pins=(board.GP0, board.GP1, board.GP2, board.GP3),
    columns_to_anodes=True,
    interval=0.01,
    debounce_threshold=2,
)
button = keypad.Keys((board.GP8,), value_when_pressed=False, pull=True,
                     interval=0.01, debounce_threshold=2)
encoder = rotaryio.IncrementalEncoder(board.GP6, board.GP7, divisor=2)
keyboard = Keyboard(usb_hid.devices)
media = ConsumerControl(usb_hid.devices)
pixels = neopixel.NeoPixel(board.GP27, 12, brightness=0.10,
                          auto_write=False, pixel_order=neopixel.GRB)

displayio.release_displays()
oled = None
status = None
i2c = busio.I2C(board.GP5, board.GP4, frequency=100_000)
try:
    # Waveshare 1.54" SSD1309: I2C mode (0R links moved), DC tied low for 0x3C, RES# driven by GP28.
    oled = SSD1306(I2CDisplayBus(i2c, device_address=0x3C, reset=board.GP28),
                   width=128, height=64)
    oled.rotation = 90
    view = displayio.Group()
    view.append(Label(terminalio.FONT, text="LAYER", x=8, y=15))
    status = Label(terminalio.FONT, text="01", x=8, y=42, scale=2)
    view.append(status)
    oled.root_group = view
    oled.brightness = 0.35
except (OSError, RuntimeError, ValueError) as error:
    print("OLED unavailable:", error)
    oled = None

layer = 0
position = encoder.position
button_down = None
held = [False] * len(KEYS)
last_activity = time.monotonic()
sleeping = False

def paint():
    for index, pressed in enumerate(held):
        pixels[index] = (180, 180, 180) if pressed else PALETTES[layer]
    pixels.show()

def indicate(text, now):
    global last_activity, sleeping
    last_activity = now
    if oled:
        if sleeping:
            oled.wake()
        status.text = f"{layer + 1:02}\n{text}"
    sleeping = False

paint()
while True:
    now = time.monotonic()
    event = matrix.events.get()
    dirty = False
    while event is not None:
        index = event.key_number
        held[index] = event.pressed
        if event.pressed:
            if layer:
                keyboard.send(Keycode.CONTROL, KEYS[index])
            else:
                keyboard.send(KEYS[index])
            indicate(f"F{13 + index}", now)
        dirty = True
        event = matrix.events.get()
    if matrix.events.overflowed:
        matrix.events.clear()
        held[:] = [False] * len(KEYS)
        dirty = True

    event = button.events.get()
    if event is not None:
        if event.pressed:
            button_down = now
        elif button_down is not None:
            if now - button_down >= LAYER_HOLD_SECONDS:
                layer = 1 - layer
                dirty = True
                indicate("LAYER", now)
            else:
                media.send(ConsumerControlCode.MUTE)
                indicate("MUTE", now)
            button_down = None

    current = encoder.position
    if current != position:
        clockwise = current > position
        usage = (ConsumerControlCode.VOLUME_INCREMENT if clockwise
                 else ConsumerControlCode.VOLUME_DECREMENT)
        for _ in range(min(abs(current - position), 12)):
            media.send(usage)
        position = current
        indicate("VOL+" if clockwise else "VOL-", now)

    if dirty:
        paint()
    if oled and not sleeping and now - last_activity > OLED_IDLE_SECONDS:
        oled.sleep()
        sleeping = True
    time.sleep(0.005)


