"""Turn emulator frames (128x64 panel, 8-bit) into a portrait MP4 with captions.
Usage: make_video.py frames.raw captions.txt out.mp4 [--still N out.png]"""
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

raw, caption_file, out = sys.argv[1:4]
W, H, S = 540, 960, 5            # video size, OLED pixel scale
ROTATE = Image.Transpose.ROTATE_90  # panel is mounted portrait

captions = []
for line in open(caption_file):
    frame, text = line.rstrip("\n").split(" ", 1)
    captions.append((int(frame), text))
font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 26)
small = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 18)

data = open(raw, "rb").read()
count = len(data) // (128 * 64)
ffmpeg = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", "25", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                           "-crf", "18", out], stdin=subprocess.PIPE)
stills = {int(sys.argv[i + 1]): sys.argv[i + 2] for i in range(4, len(sys.argv), 3) if sys.argv[i] == "--still"}

for n in range(count):
    panel = Image.frombytes("L", (128, 64), data[n * 8192:(n + 1) * 8192]).transpose(ROTATE)  # 64 x 128
    frame = Image.new("RGB", (W, H), (18, 19, 22))
    d = ImageDraw.Draw(frame)
    gx, gy = (W - 64 * S) // 2, 90
    d.rounded_rectangle((gx - 22, gy - 22, gx + 64 * S + 22, gy + 128 * S + 22), 14, fill=(6, 6, 8), outline=(45, 47, 52), width=2)
    if n == 65:
        with open("../../case/oled_home.txt","w") as face:
            for row in range(128):
                print("".join("#" if panel.getpixel((col,row)) else "." for col in range(64)),file=face)
    px = panel.load()
    for y in range(128):
        for x in range(64):
            v = px[x, y]
            if v:
                d.rectangle((gx + x * S, gy + y * S, gx + x * S + S - 2, gy + y * S + S - 2), fill=(v, v, min(255, v + 12)))
    text = next((t for f, t in reversed(captions) if f <= n), "")
    d.text((W // 2, gy + 128 * S + 70), text, font=font, fill=(235, 235, 235), anchor="mm")
    d.text((W // 2, 40), "Macropad 4x4  |  QMK OLED emulator", font=small, fill=(140, 144, 150), anchor="mm")
    d.text((W // 2, H - 28), f"{n / 25:5.1f} s", font=small, fill=(90, 94, 100), anchor="mm")
    ffmpeg.stdin.write(frame.tobytes())
    if n in stills:
        frame.save(stills[n])
ffmpeg.stdin.close()
ffmpeg.wait()
print(f"{count} frames, {count / 25:.1f} s -> {out}")
