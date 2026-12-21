"""Draws the 24 x 24 OLED menu icons and writes ../macropad_4x3/bitmaps.h.
Run: uv run --with pillow python make_bitmaps.py [preview.png]"""
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

S = 8  # supersampling

# ---------------------------------------------------------------- menu icons, 24 x 24
I = 24


def icon(draw_fn):
    im = Image.new("L", (I * S, I * S), 0)
    draw_fn(ImageDraw.Draw(im), lambda *v: [c * S for c in v], S)
    return im.resize((I, I), Image.LANCZOS).point(lambda v: 255 if v > 100 else 0)


def ring(d, s, k, cx, cy, r, w=2):
    d.ellipse(s(cx - r, cy - r, cx + r, cy + r), outline=255, width=w * k)


def arrow_arc(d, s, k, cx, cy, r, start, end):
    d.arc(s(cx - r, cy - r, cx + r, cy + r), start, end, fill=255, width=2 * k)
    a = math.radians(end)
    x, y = cx + r * math.cos(a), cy + r * math.sin(a)
    t = a + math.pi / 2
    n = (math.cos(a), math.sin(a))
    d.polygon(s(x + 4 * math.cos(t), y + 4 * math.sin(t), x + 3.5 * n[0], y + 3.5 * n[1], x - 3.5 * n[0], y - 3.5 * n[1]), fill=255)


def i_lights(d, s, k):      # bulb
    ring(d, s, k, 12, 10, 7)
    d.rectangle(s(9, 17, 15, 18), fill=255), d.rectangle(s(9, 20, 15, 21), fill=255)
    d.line(s(12, 13, 12, 9), fill=255, width=k * 2)


def i_effect(d, s, k):      # sparkles
    d.polygon(s(10, 2, 12.5, 9.5, 20, 12, 12.5, 14.5, 10, 22, 7.5, 14.5, 0, 12, 7.5, 9.5), fill=255)
    d.polygon(s(19, 1, 20.2, 3.8, 23, 5, 20.2, 6.2, 19, 9, 17.8, 6.2, 15, 5, 17.8, 3.8), fill=255)


def i_bright(d, s, k):      # sun
    d.ellipse(s(7, 7, 17, 17), fill=255)
    for n in range(8):
        a = n * math.pi / 4
        d.line(s(12 + 8 * math.cos(a), 12 + 8 * math.sin(a), 12 + 11 * math.cos(a), 12 + 11 * math.sin(a)), fill=255, width=k * 2)


def i_hue(d, s, k):         # ring of swatches, filling up round the wheel
    for n in range(8):
        a = n * math.pi / 4 - math.pi / 2
        x, y, r = 12 + 8.5 * math.cos(a), 12 + 8.5 * math.sin(a), 1.2 + n * 0.3
        d.ellipse(s(x - r, y - r, x + r, y + r), fill=255)


def i_sat(d, s, k):         # half-full drop
    d.polygon(s(12, 1, 18.5, 11, 5.5, 11), outline=255, width=k * 2)
    d.ellipse(s(5, 8, 19, 22), outline=255, width=k * 2)
    d.polygon(s(12, 3, 17, 11, 7, 11), fill=0)
    d.chord(s(5, 8, 19, 22), 0, 180, fill=255)


def i_speed(d, s, k):       # gauge
    d.arc(s(1, 3, 23, 25), 180, 360, fill=255, width=k * 2)
    for n in range(5):
        a = math.pi + n * math.pi / 4
        d.line(s(12 + 7 * math.cos(a), 14 + 7 * math.sin(a), 12 + 9 * math.cos(a), 14 + 9 * math.sin(a)), fill=255, width=k)
    d.line(s(12, 14, 18, 8), fill=255, width=k * 2)
    d.ellipse(s(10, 12, 14, 16), fill=255)
    d.line(s(2, 19, 22, 19), fill=255, width=k * 2)


def i_screen(d, s, k):      # portrait OLED
    d.rounded_rectangle(s(5, 1, 19, 23), 2 * k, outline=255, width=k * 2)
    for y in (6, 10, 14):
        d.line(s(8, y, 16, y), fill=255, width=k)
    d.rectangle(s(8, 17, 12, 19), fill=255)


def i_knob(d, s, k):        # knob with notch and turn arrow
    d.ellipse(s(6, 6, 18, 18), outline=255, width=k * 2)
    d.line(s(12, 8, 12, 12), fill=255, width=k * 2)
    arrow_arc(d, s, k, 12, 12, 10.5, 200, 330)


def i_dir(d, s, k):         # clockwise / anticlockwise
    arrow_arc(d, s, k, 12, 12, 9, 200, 340)
    arrow_arc(d, s, k, 12, 12, 9, 20, 160)


def i_flip(d, s, k):        # screen rotating
    d.rounded_rectangle(s(8, 6, 16, 18), k, outline=255, width=k * 2)
    arrow_arc(d, s, k, 12, 12, 10.5, 230, 320)
    arrow_arc(d, s, k, 12, 12, 10.5, 50, 140)


def i_layer(d, s, k):       # stacked layers
    for y in (13, 8, 3):
        d.polygon(s(12, y, 22, y + 5, 12, y + 10, 2, y + 5), fill=0)
        d.line(s(12, y, 22, y + 5, 12, y + 10, 2, y + 5, 12, y), fill=255, width=k * 2)


def i_boot(d, s, k):        # download into a tray
    d.line(s(12, 1, 12, 12), fill=255, width=k * 3)
    d.polygon(s(5, 9, 19, 9, 12, 17), fill=255)
    d.line(s(2, 15, 2, 22, 22, 22, 22, 15), fill=255, width=k * 2)


def i_exit(d, s, k):        # back arrow out of a door
    d.line(s(13, 2, 21, 2, 21, 22, 13, 22), fill=255, width=k * 2)
    d.line(s(5, 12, 16, 12), fill=255, width=k * 3)
    d.polygon(s(1, 12, 8, 5, 8, 19), fill=255)


icons = {n: icon(f) for n, f in [("lights", i_lights), ("effect", i_effect), ("bright", i_bright), ("hue", i_hue),
                                  ("sat", i_sat), ("speed", i_speed), ("screen", i_screen), ("knob", i_knob),
                                  ("dir", i_dir), ("flip", i_flip), ("layer", i_layer),
                                  ("boot", i_boot), ("exit", i_exit)]}


def c_array(name, im):
    w, h = im.size
    px = im.load()
    data = [sum((1 << (7 - i)) for i in range(8) if px[xb + i, y]) for y in range(h) for xb in range(0, w, 8)]
    rows = [", ".join(f"0x{b:02X}" for b in data[i:i + 16]) for i in range(0, len(data), 16)]
    return f"static const uint8_t PROGMEM {name}[] = {{\n    " + ",\n    ".join(rows) + "\n};"


out = ["// Generated by firmware/qmk/tools/make_bitmaps.py: 24 x 24 menu icons, 1 bit, row-major, MSB first.",
       "#pragma once", "#define ICON_SIZE 24"]
out += [c_array(f"icon_{n}", im) for n, im in icons.items()]
(Path(__file__).parent.parent / "macropad_4x3" / "bitmaps.h").write_text("\n".join(out) + "\n")

if len(sys.argv) > 1:
    sheet = Image.new("L", (270, 60), 0)
    for i, im in enumerate(icons.values()):
        sheet.paste(im, ((i % 9) * 30, (i // 9) * 30))
    sheet.resize((sheet.width * 5, sheet.height * 5), Image.NEAREST).save(sys.argv[1])
