#!/usr/bin/env python3
"""Hand-coded animated pixel art: 'Rainy window, late at night'. Pixels and frames, no model."""
import math
import os
import random
import struct
import sys
import zlib

W, H, SCALE = 320, 240, 2
NFRAMES = 12
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/tmp/rain_frames")
GLASS = (24, 20, 272, 158)  # x, y, w, h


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
    rnd = random.Random(29)
    img = [[(20, 17, 32) for _ in range(W)] for _ in range(H)]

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

    def glow(cx, cy, radius, color, strength):
        for y in range(max(0, int(cy - radius)), min(H, int(cy + radius) + 1)):
            for x in range(max(0, int(cx - radius)), min(W, int(cx + radius) + 1)):
                d = math.hypot(x - cx, y - cy)
                if d < radius:
                    k = max(0.0, 1 - d / radius) * strength
                    old = img[y][x]
                    img[y][x] = (min(255, int(old[0] + color[0] * k)),
                                 min(255, int(old[1] + color[1] * k)),
                                 min(255, int(old[2] + color[2] * k)))

    # interior wall with faint boards
    rect(0, 0, W, H, (20, 17, 32))
    for bx in range(0, W, 16):
        rect(bx, 0, 1, 182, (24, 20, 38))
    rect(0, 196, W, 44, (16, 14, 27))

    gx, gy, gw, gh = GLASS
    gx2, gy2 = gx + gw, gy + gh

    # sky gradient inside glass
    for y in range(gy, gy2):
        t = (y - gy) / gh
        c = (int(8 + 20 * t), int(14 + 32 * t), int(38 + 48 * t))
        rect(gx, y, gw, 1, c)

    # distant warm bokeh / street lights (before buildings)
    for (bx, by, br, strength) in [(76, 112, 15, 0.22), (152, 104, 12, 0.16), (244, 120, 18, 0.18)]:
        glow(bx, by, br, (255, 200, 110), strength)

    # buildings across the street
    buildings = [(24, 132, 52, 46, (11, 24, 48)), (78, 116, 46, 62, (13, 27, 52)),
                 (126, 138, 44, 40, (10, 22, 45)), (172, 122, 58, 56, (12, 25, 50)),
                 (232, 134, 64, 44, (11, 24, 47))]
    for (bx, by, bw, bh, c) in buildings:
        rect(bx, by, bw, bh, c)
        rect(bx, by, bw, 1, (24, 42, 76))
    # roof edges / antennas
    line(100, 116, 100, 106, (18, 32, 58))
    line(97, 108, 103, 108, (18, 32, 58))
    line(252, 134, 252, 126, (18, 32, 58))

    # tiny warm windows in the buildings, some blink slowly
    lit = [(30, 142, 0), (40, 154, 3), (54, 142, 6), (86, 126, 1), (98, 148, 5), (112, 138, 8),
           (132, 148, 2), (142, 158, 7), (182, 132, 4), (196, 152, 0), (214, 134, 9), (226, 164, 3),
           (242, 144, 6), (262, 154, 1), (280, 142, 8)]
    for i, (wx, wy, phase) in enumerate(lit):
        if (frame + phase) % 12 in (0, 1):
            c = (140, 108, 64)
        else:
            c = (252, 206, 122) if i % 3 else (255, 178, 96)
        rect(wx, wy, 4, 5, c)
        rect(wx, wy, 4, 1, c)
        # faint frame line
        px(wx + 1, wy + 2, (80, 60, 46))

    # rooftop cat silhouette on the building at 172..230
    cat_on_roof = (204, 122)
    cx0, cy0 = cat_on_roof
    ellipse(cx0, cy0 - 4, 4, 6, (7, 12, 28))
    ellipse(cx0, cy0 - 10, 4, 4, (7, 12, 28))
    px(cx0 - 4, cy0 - 13, (7, 12, 28)); px(cx0 - 3, cy0 - 12, (7, 12, 28))
    px(cx0 + 4, cy0 - 13, (7, 12, 28)); px(cx0 + 3, cy0 - 12, (7, 12, 28))
    swish = int(math.sin(2 * math.pi * frame / NFRAMES) * 2)
    line(cx0 + 4, cy0, cx0 + 7 + swish, cy0 + 1, (7, 12, 28), 2)
    # little warm rim from the window light
    px(cx0 - 4, cy0 - 8, (74, 66, 78))
    px(cx0 + 4, cy0 - 6, (60, 56, 72))

    # rain outside: diagonal streaks moving down-left
    for i in range(54):
        rx0 = (i * 37 + 11) % (gw + 20) + gx - 10
        ry0 = (i * 53 + frame * 14) % (gh + 10) + gy - 4
        length = 4 + (i % 3)
        for k in range(length):
            x = rx0 - k // 2
            y = ry0 + k
            if gx + 1 <= x < gx2 - 1 and gy + 1 <= y < gy2 - 1:
                if (i + k) % 4 == 0:
                    c = (140, 188, 240)
                elif (i + k) % 4 == 1:
                    c = (96, 144, 208)
                else:
                    c = (58, 96, 150)
                px(x, y, c)

    # glass mist/fog near the bottom of the window
    for y in range(gy2 - 26, gy2):
        t = (y - (gy2 - 26)) / 26
        for x in range(gx, gx2):
            old = img[y][x]
            k = 0.10 * t
            img[y][x] = (min(255, int(old[0] + 120 * k)), min(255, int(old[1] + 140 * k)), min(255, int(old[2] + 170 * k)))

    # droplets sliding down the glass
    drops = [(46, 0, 1), (78, 42, 2), (116, 76, 1), (148, 18, 2), (188, 64, 1), (224, 102, 2), (264, 30, 1), (284, 84, 2)]
    for j, (dx_base, offset, speed) in enumerate(drops):
        travel = gh - 14
        pos = (offset + frame * speed * 5) % travel
        dy = gy + 4 + pos
        # faint wet trail above the drop
        for k in range(1, 8):
            y = int(dy) - k * 2
            if gy + 1 < y < gy2 - 1:
                old = img[y][dx_base + (k % 2)]
                img[y][dx_base + (k % 2)] = (min(255, int(old[0] + 40)), min(255, int(old[1] + 60)), min(255, int(old[2] + 80)))
        # the droplet body
        for (ox, oy, c) in [(-1, -2, (120, 175, 235)), (0, -2, (175, 220, 255)), (1, -2, (110, 160, 220)),
                            (-1, -1, (150, 200, 250)), (0, -1, (225, 245, 255)), (1, -1, (140, 190, 245)),
                            (-1, 0, (100, 150, 214)), (0, 0, (150, 205, 250)), (1, 0, (90, 140, 205))]:
            px(dx_base + ox, int(dy) + oy, c)
        # tiny droplet tail
        px(dx_base, int(dy) + 1, (110, 160, 220))

    # small beads of water on the glass (static with tiny twinkle)
    beads = [(58, 52), (92, 88), (132, 44), (170, 120), (210, 58), (250, 104), (278, 68), (104, 138),
             (162, 76), (238, 32), (194, 152), (138, 108), (66, 122), (286, 140), (48, 92)]
    for i, (bx, by) in enumerate(beads):
        c = (140, 190, 245) if (frame + i) % 7 else (200, 232, 255)
        px(bx, by, c)
        px(bx + 1, by + 1, (90, 140, 205))

    # window frame (inner border and bars)
    frame_col = (52, 38, 62)
    hi_col = (82, 62, 96)
    rect(18, 14, 284, 6, frame_col); rect(18, 14, 284, 1, hi_col)
    rect(18, 174, 284, 6, frame_col); rect(18, 174, 284, 1, hi_col)
    rect(18, 14, 6, 166, frame_col); rect(18, 14, 1, 166, hi_col)
    rect(296, 14, 6, 166, frame_col); rect(296, 14, 1, 166, hi_col)
    rect(158, 20, 4, 154, frame_col); rect(158, 20, 1, 154, hi_col)
    rect(24, 95, 272, 4, frame_col); rect(24, 95, 272, 1, hi_col)
    # little latch
    rect(154, 108, 12, 5, (92, 80, 104))
    rect(156, 110, 8, 2, (130, 116, 140))

    # sill
    rect(8, 180, 304, 16, (62, 44, 64))
    rect(8, 180, 304, 2, (104, 78, 104))
    rect(8, 192, 304, 4, (38, 28, 46))
    rect(0, 196, W, 2, (10, 9, 18))

    # candle on far right of sill with warm glow
    cx_candle = 284
    flick = 1 if frame in (2, 3, 7) else 0
    rect(cx_candle - 2, 162, 8, 18, (236, 224, 196))
    rect(cx_candle - 2, 162, 8, 2, (255, 246, 224))
    rect(cx_candle - 1, 156 + flick, 2, 5, (255, 196, 100))
    px(cx_candle, 154 + flick, (255, 238, 170))
    glow(cx_candle, 158, 28, (255, 176, 86), 0.25)

    # sleeping cat on the sill (left-center)
    cat_x, cat_y = 92, 168
    bob = 1 if frame in (8, 9, 10, 11) else 0
    # body curled
    ellipse(cat_x, cat_y + 4 + bob, 27, 12, (56, 64, 94))
    ellipse(cat_x - 2, cat_y + 2 + bob, 23, 10, (70, 80, 114))
    # warm rim on back from candle side
    for i in range(12):
        px(cat_x + 3 + i * 2, cat_y - 6 + bob + abs(i - 6) // 3, (116, 106, 124))
    # head
    ellipse(cat_x - 20, cat_y - 2 + bob, 12, 11, (70, 80, 114))
    # ears
    for ex, ey in [(cat_x - 28, cat_y - 13), (cat_x - 15, cat_y - 14)]:
        for i in range(5):
            rect(ex + i, ey + i + bob, max(1, 4 - (i // 2)), 2, (70, 80, 114))
        px(ex + 1, ey + 2 + bob, (150, 112, 132))
    # closed eyes and tiny nose
    line(cat_x - 26, cat_y - 2 + bob, cat_x - 22, cat_y - 1 + bob, (22, 24, 38))
    line(cat_x - 18, cat_y - 1 + bob, cat_x - 14, cat_y - 2 + bob, (22, 24, 38))
    ellipse(cat_x - 20, cat_y + 4 + bob, 6, 3, (236, 240, 250))
    px(cat_x - 20, cat_y + 1 + bob, (255, 170, 190))
    # front paws tucked
    ellipse(cat_x + 2, cat_y + 11 + bob, 14, 4, (236, 240, 250))
    line(cat_x - 2, cat_y + 11 + bob, cat_x + 2, cat_y + 11 + bob, (160, 168, 190))
    # tail curled over the edge with a lazy swish
    tw = int(math.sin(2 * math.pi * frame / NFRAMES) * 1.5)
    tail = [(cat_x + 25, cat_y + 2 + bob), (cat_x + 29, cat_y + 8 + bob), (cat_x + 27 + tw, cat_y + 13),
            (cat_x + 21 + tw, cat_y + 14)]
    for i, (tx, ty) in enumerate(tail):
        ellipse(tx, ty, 3, 3, (70, 80, 114) if i < 3 else (236, 240, 250))

    # mug of tea on the sill (right)
    mug_x, mug_y = 222, 158
    rect(mug_x, mug_y, 18, 20, (232, 228, 214))
    rect(mug_x, mug_y, 18, 3, (250, 246, 232))
    rect(mug_x + 2, mug_y + 8, 14, 2, (82, 130, 190))
    rect(mug_x + 3, mug_y + 8, 3, 2, (121, 231, 255))
    # handle
    line(mug_x + 18, mug_y + 4, mug_x + 22, mug_y + 6, (220, 214, 198), 2)
    line(mug_x + 22, mug_y + 6, mug_x + 22, mug_y + 13, (220, 214, 198), 2)
    line(mug_x + 22, mug_y + 13, mug_x + 18, mug_y + 15, (220, 214, 198), 2)
    # small warm rim
    for x in range(mug_x, mug_x + 18, 2):
        px(x, mug_y, (255, 244, 214))
    # animated steam wisps
    bg = (54, 40, 58)
    for i, base_x in enumerate((mug_x + 4, mug_x + 9, mug_x + 14)):
        cycle = (frame + i * 4) % 12
        sy = mug_y - 3 - cycle
        fade = cycle / 12.0
        c = tuple(int(232 - (232 - bg[k]) * fade) for k in range(3))
        sx = base_x + (1 if ((cycle // 3 + i) % 2 == 0 and cycle > 4) else 0)
        px(sx, sy, c)
        if 1 < cycle < 9:
            px(sx + 1, sy + 1, tuple(int(215 - (215 - bg[k]) * min(1, fade + 0.15)) for k in range(3)))

    # small notebook on the sill next to the cat
    rect(126, 172, 22, 8, (94, 70, 96))
    rect(126, 172, 22, 1, (130, 100, 130))
    rect(129, 175, 16, 1, (236, 228, 214))

    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in range(NFRAMES):
        make_png_writer(render(f))(os.path.join(OUT_DIR, f"frame_{f:02d}.png"))
    print(f"wrote {NFRAMES} frames to {OUT_DIR}")


if __name__ == "__main__":
    main()
