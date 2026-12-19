#!/usr/bin/env python3
"""Hand-coded animated pixel art: '3 a.m. at my desk'. No image model, just pixels and frames."""
import math
import os
import random
import struct
import sys
import zlib

W, H, SCALE = 320, 240, 2
NFRAMES = 12
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/tmp/pixel_frames")


def make_png_writer(img):
    sw, sh = W * SCALE, H * SCALE

    def write(path):
        rows = []
        for y in range(H):
            line_bytes = b"".join(bytes(c) * SCALE for c in img[y])
            rows.extend([b"\x00" + line_bytes] * SCALE)
        raw = b"".join(rows)

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", sw, sh, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(raw, 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as fh:
            fh.write(png)

    return write


def render(frame):
    rnd_stars = random.Random(7)
    img = [[(13, 18, 38) for _ in range(W)] for _ in range(H)]

    def px(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            img[y][x] = c

    def rect(x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                px(xx, yy, c)

    def ellipse(cx, cy, rx, ry, c):
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            for xx in range(int(cx - rx), int(cx + rx) + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                    px(xx, yy, c)

    def line(x0, y0, x1, y1, c, width=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx - dy
        while True:
            for oy in range(width):
                for ox in range(width):
                    px(x0 + ox, y0 + oy, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    # wall + floor
    for y in range(H):
        for x in range(W):
            if y < 186:
                t = y / 186
                img[y][x] = (int(14 + 8 * t), int(19 + 9 * t), int(40 + 12 * t))
            else:
                img[y][x] = (9 + (x // 16 + y // 16) % 2, 12, 26)

    # window
    wx, wy, ww, wh = 22, 24, 78, 62
    rect(wx - 4, wy - 4, ww + 8, wh + 8, (36, 48, 82))
    rect(wx, wy, ww, wh, (8, 22, 54))
    rect(wx + 37, wy, 3, wh, (36, 48, 82))
    rect(wx, wy + 29, ww, 3, (36, 48, 82))
    ellipse(wx + 56, wy + 17, 9, 9, (250, 235, 170))
    ellipse(wx + 59, wy + 14, 7, 7, (8, 22, 54))
    # stars: positions fixed, brightness twinkles
    star_pos = []
    for _ in range(22):
        star_pos.append((rnd_stars.randint(wx + 2, wx + ww - 3), rnd_stars.randint(wy + 2, wy + wh - 3)))
    for i, (sx, sy) in enumerate(star_pos):
        phase = (frame + i * 2) % 8
        if phase < 2:
            c = (235, 245, 255)
        elif phase < 5:
            c = (185, 215, 250)
        else:
            c = (95, 125, 180)
        px(sx, sy, c)
    for i in range(12):
        bx = wx + 2 + i * 6
        bh = rnd_stars.randint(4, 12)
        rect(bx, wy + wh - bh, 5, bh, (12, 28, 62))

    # desk
    rect(62, 170, 226, 9, (54, 38, 72))
    rect(62, 170, 226, 2, (86, 64, 112))
    rect(74, 179, 6, 48, (40, 28, 54))
    rect(270, 179, 6, 48, (40, 28, 54))

    # monitor glow
    for y in range(78, 152):
        for x in range(104, 266):
            if img[y][x][0] < 30:
                img[y][x] = (min(255, img[y][x][0] + 8), min(255, img[y][x][1] + 10), min(255, img[y][x][2] + 22))

    def monitor(x, y, w, h, seed):
        rnd = random.Random(seed)
        rect(x - 3, y - 3, w + 6, h + 6, (10, 14, 28))
        rect(x, y, w, h, (8, 32, 54))
        rect(x, y, w, 6, (14, 48, 78))
        for i in range(3):
            px(x + 4 + i * 4, y + 2, (110, 230, 255))
        colors = [(78, 227, 255), (110, 168, 255), (125, 255, 176), (200, 220, 255)]
        ly = y + 11
        last_line = None
        while ly < y + h - 6:
            c = colors[rnd.randrange(len(colors))]
            indent = rnd.choice([0, 0, 6, 12])
            lw = rnd.randint(8, w - 18 - indent)
            rect(x + 5 + indent, ly, lw, 2, c)
            if rnd.random() < 0.35:
                rect(x + 5 + indent + lw + 3, ly, 2, 2, (255, 120, 160))
            last_line = (x + 5 + indent + lw + 6, ly)
            ly += rnd.choice([5, 6, 7])
        rect(x + w // 2 - 4, y + h + 3, 8, 8, (22, 30, 54))
        rect(x + w // 2 - 14, y + h + 11, 28, 3, (22, 30, 54))
        return last_line

    cursor_spot = monitor(110, 84, 64, 52, 11)
    monitor(188, 88, 66, 52, 23)
    # blinking cursor on the left monitor
    if cursor_spot and frame % 6 < 3:
        cx, cy = cursor_spot
        if cx + 3 < 110 + 64 - 1:
            rect(cx, cy - 1, 3, 4, (220, 250, 255))

    # laptop
    rect(142, 152, 62, 20, (14, 22, 44))
    rect(145, 154, 56, 15, (16, 58, 90))
    for i in range(4):
        rect(149 + i * 2, 157 + i * 3, 28 + i * 4, 2, (78, 227, 255) if i % 2 == 0 else (110, 168, 255))
    rect(136, 171, 74, 3, (170, 190, 220))
    rect(138, 174, 70, 2, (110, 130, 165))

    # mug
    rect(232, 157, 15, 14, (240, 232, 214))
    rect(247, 160, 4, 7, (220, 210, 190))
    # animated steam: three wisps drifting upward and fading
    bg = (21, 25, 49)
    for i, base_x in enumerate((237, 241, 245)):
        cycle = (frame + i * 4) % 12
        sy = 156 - cycle
        fade = cycle / 12.0
        c = tuple(int(235 - (235 - bg[k]) * fade) for k in range(3))
        sx = base_x + (1 if (cycle // 3 + i) % 2 == 0 and cycle > 4 else 0)
        px(sx, sy, c)
        if cycle > 1 and cycle < 9:
            px(sx + 1, sy + 1, tuple(int(220 - (220 - bg[k]) * min(1, fade + 0.15)) for k in range(3)))

    # plant
    rect(84, 162, 14, 9, (120, 72, 54))
    rect(80, 159, 22, 4, (150, 94, 70))
    for (lx, ly, c) in [(86, 152, (60, 170, 100)), (91, 148, (80, 200, 120)), (96, 153, (60, 170, 100)), (88, 144, (90, 210, 130)), (94, 145, (70, 185, 110))]:
        ellipse(lx, ly, 4, 5, c)
    # little leaf sway
    sway = 1 if frame % 12 in (2, 3, 4) else (-1 if frame % 12 in (8, 9, 10) else 0)
    px(91 + sway, 142, (110, 225, 145))

    # sketchbook
    rect(66, 164, 14, 6, (245, 245, 240))
    line(68, 166, 77, 166, (120, 140, 170))
    line(68, 168, 75, 168, (120, 140, 170))

    # lamp glow with gentle breathing
    lamp_x, lamp_y = 274, 146
    pulse = 1.0 + 0.07 * math.sin(2 * math.pi * frame / NFRAMES)
    for y in range(118, 176):
        for x in range(246, 300):
            d = math.hypot(x - lamp_x, y - lamp_y)
            if d < 28 and 0 <= x < W:
                old = img[y][x]
                k = max(0.0, 1 - d / 28) * 0.28 * pulse
                img[y][x] = (min(255, int(old[0] + 255 * k)), min(255, int(old[1] + 190 * k)), min(255, int(old[2] + 90 * k)))
    rect(lamp_x - 3, lamp_y - 21, 14, 12, (255, 208, 120))
    rect(lamp_x - 1, lamp_y - 9, 5, 4, (80, 70, 90))
    rect(lamp_x - 2, lamp_y - 6, 7, 2, (150, 160, 190))
    rect(lamp_x - 12, lamp_y - 3, 30, 3, (60, 70, 105))
    line(lamp_x + 3, lamp_y - 28, lamp_x + 3, lamp_y - 22, (50, 58, 88), 2)

    # the girl from behind: breathing bob of one pixel on the off-beat
    bob = 1 if frame in (7, 8, 9, 10) else 0
    ellipse(176, 219 + bob, 47, 39, (233, 241, 255))
    ellipse(176, 224 + bob, 40, 32, (214, 226, 246))
    ellipse(176, 190 + bob, 25, 12, (214, 226, 246))
    ellipse(133, 195, 12, 15, (233, 241, 255))
    ellipse(220, 193, 12, 14, (233, 241, 255))
    rect(126, 202, 18, 9, (240, 246, 255))
    rect(213, 198, 18, 9, (240, 246, 255))
    ellipse(176, 159 + bob, 31, 33, (31, 95, 190))
    ellipse(176, 150 + bob, 28, 27, (52, 134, 230))
    ellipse(176, 141 + bob, 20, 15, (84, 178, 250))
    for (hx, hy, hr) in [(158, 132, 5), (170, 127, 4), (188, 132, 5), (196, 146, 4), (154, 152, 4)]:
        ellipse(hx, hy + bob, hr, max(2, hr - 2), (124, 208, 255))
    ellipse(147, 176 + bob, 9, 26, (36, 106, 204))
    ellipse(205, 176 + bob, 9, 26, (36, 106, 204))
    ellipse(151, 197 + bob, 5, 12, (84, 178, 250))
    ellipse(202, 197 + bob, 5, 12, (84, 178, 250))
    for (fx, fy, dirx) in [(139, 148 + bob, -1), (213, 148 + bob, 1)]:
        for i in range(15):
            wdt = max(2, 10 - i // 2)
            for j in range(wdt):
                px(fx + dirx * i, fy + j - i // 4, (28, 76, 150))
        for i in range(11):
            px(fx + dirx * (i + 2), fy - i // 4 + 1, (72, 150, 236))
        px(fx + dirx * 13, fy - 3, (130, 220, 255))
    # ahoge bounces one pixel later
    ah = 1 if frame in (8, 9, 10, 11) else 0
    line(170, 118 + ah, 164, 108 + ah, (52, 134, 230), 2)
    line(164, 108 + ah, 172, 102 + ah, (84, 178, 250), 2)
    line(172, 102 + ah, 180, 106 + ah, (124, 208, 255), 2)
    for x in range(152, 200, 3):
        px(x, 126 + bob + (x % 5), (150, 220, 255))

    # dust motes drift slowly upward
    rnd_dust = random.Random(31)
    for _ in range(18):
        x = rnd_dust.randint(112, 250)
        y0 = rnd_dust.randint(142, 172)
        speed = rnd_dust.choice([1, 1, 2])
        shift = (frame * speed // 3) % 26
        y = y0 - shift
        if y < 143:
            y += 26
        c = (90 + (frame % 4) * 4, 130 + (frame % 3) * 5, 190)
        px(x, y, c)

    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in range(NFRAMES):
        img = render(f)
        write = make_png_writer(img)
        path = os.path.join(OUT_DIR, f"frame_{f:02d}.png")
        write(path)
    print(f"wrote {NFRAMES} frames to {OUT_DIR}")


if __name__ == "__main__":
    main()
