#!/usr/bin/env python3
"""Hand-coded animated pixel art: 'Night garden, after midnight'. Pixels and frames, no model."""
import math
import os
import random
import struct
import sys
import zlib

W, H, SCALE = 320, 240, 2
NFRAMES = 12
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/tmp/garden_frames")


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
    img = [[(0, 0, 0) for _ in range(W)] for _ in range(H)]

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

    # sky gradient
    for y in range(H):
        for x in range(W):
            if y < 150:
                t = y / 150
                img[y][x] = (int(9 + 10 * t), int(15 + 22 * t), int(38 + 40 * t))
            else:
                img[y][x] = (10, 30, 34)

    # stars
    rnd = random.Random(19)
    for i in range(46):
        sx, sy = rnd.randint(2, W - 3), rnd.randint(2, 126)
        if (sx - 258) ** 2 + (sy - 46) ** 2 < 30 ** 2:
            continue
        phase = (frame + i * 3) % 12
        c = (240, 246, 255) if phase < 2 else (170, 205, 250) if phase < 6 else (80, 112, 170)
        px(sx, sy, c)

    # crescent moon
    sky_at_moon = (14, 29, 60)
    ellipse(258, 46, 22, 22, (250, 238, 180))
    ellipse(268, 38, 19, 19, sky_at_moon)
    ellipse(252, 54, 5, 4, (240, 224, 160))

    # soft halo around moon
    for y in range(10, 88):
        for x in range(222, 294):
            d = math.hypot(x - 258, y - 46)
            if 22 <= d < 40:
                old = img[y][x]
                k = max(0.0, 1 - (d - 22) / 18) * 0.16
                img[y][x] = (min(255, int(old[0] + 160 * k)), min(255, int(old[1] + 175 * k)), min(255, int(old[2] + 190 * k)))

    # distant tree line / hills
    for i in range(7):
        cx = 20 + i * 52
        cy = 138 + (i % 3) * 6
        ellipse(cx, cy, 34, 26, (11, 33, 44))
        ellipse(cx + 16, cy + 6, 24, 22, (10, 29, 40))
    for i in range(9):
        tx = 8 + i * 40
        rect(tx, 132, 5, 24, (12, 24, 32))
    # hedge line
    rect(0, 148, W, 8, (9, 27, 30))

    # ground texture patches
    rnd_g = random.Random(23)
    for _ in range(160):
        gx, gy = rnd_g.randint(0, W - 1), rnd_g.randint(158, H - 1)
        if img[gy][gx] == (10, 30, 34):
            img[gy][gx] = (11, 36, 38) if rnd_g.random() < 0.6 else (8, 26, 30)

    # stone path curving from bottom center up to bench
    stones = [(196, 234, 30, 9), (186, 221, 26, 8), (178, 209, 22, 7), (172, 199, 18, 6), (168, 190, 14, 5)]
    for (sx, sy, sw, sh) in stones:
        ellipse(sx, sy, sw / 2, sh / 2, (44, 54, 72))
        ellipse(sx - 1, sy - 1, sw / 2 - 2, sh / 2 - 1.5, (58, 70, 92))

    # pond
    ellipse(84, 202, 68, 30, (38, 50, 70))       # stone rim
    ellipse(84, 202, 64, 26, (10, 27, 56))        # water
    ellipse(84, 204, 56, 20, (12, 34, 68))
    # water ripples moving
    for i, (rx, ry, base_phase) in enumerate([(50, 198, 0), (96, 210, 4), (70, 216, 8)]):
        phase = (frame + base_phase) % 12
        if phase < 7:
            w = 10 + phase * 2
            line(rx - w // 2, ry, rx + w // 2, ry, (40, 92, 128), 1)
            px(rx - w // 2 - 1, ry, (28, 70, 104))
            px(rx + w // 2 + 1, ry, (28, 70, 104))
    # moon reflection in pond
    for i, yy in enumerate([(196, 3), (200, 5), (204, 3), (208, 2)]):
        pass
    refl_w = [3, 5, 3, 2]
    for i, rw in enumerate(refl_w):
        y = 194 + i * 4
        offset = int(math.sin(2 * math.pi * frame / NFRAMES + i) * 3)
        rect(104 + offset - rw // 2, y, rw, 1, (208, 205, 160))
    # lily pads
    for (lx, ly, lr) in [(48, 192, 9), (60, 208, 8), (112, 214, 7), (120, 196, 6)]:
        ellipse(lx, ly, lr, lr * 0.55, (26, 78, 54))
        ellipse(lx, ly - 1, lr * 0.75, lr * 0.38, (36, 104, 66))
        px(lx + lr - 2, ly, (10, 34, 36))
    # lotus flower on pad
    for (dx, dy, c) in [(-2, -2, (255, 170, 200)), (0, -3, (255, 205, 225)), (2, -2, (255, 170, 200)), (0, -1, (255, 235, 240))]:
        px(48 + dx, 188 + dy, c)

    # koi fish swimming left and right
    koi_x = 84 + int(30 * math.sin(2 * math.pi * frame / NFRAMES))
    koi_dir = 1 if math.cos(2 * math.pi * frame / NFRAMES) >= 0 else -1
    koi_y = 201 + int(2 * math.sin(2 * math.pi * frame / NFRAMES * 2))
    ellipse(koi_x, koi_y, 7, 3, (255, 140, 60))
    ellipse(koi_x - koi_dir * 1, koi_y, 4, 2, (255, 226, 200))
    ellipse(koi_x - koi_dir * 2, koi_y - 1, 2, 1, (255, 110, 40))
    px(koi_x + koi_dir * 2, koi_y, (30, 26, 30))
    # tail wiggle
    tw = int(math.sin(2 * math.pi * frame / NFRAMES * 3) * 1.5)
    line(koi_x - koi_dir * 7, koi_y, koi_x - koi_dir * 10, koi_y - 2 + tw, (255, 140, 60))
    line(koi_x - koi_dir * 7, koi_y + 1, koi_x - koi_dir * 10, koi_y + 3 + tw, (255, 170, 80))

    # bench on the right, dark wood
    rect(166, 198, 106, 6, (62, 46, 70))
    rect(166, 198, 106, 2, (92, 70, 100))
    rect(170, 204, 5, 26, (44, 32, 52))
    rect(263, 204, 5, 26, (44, 32, 52))
    rect(170, 182, 4, 16, (54, 40, 62))
    rect(264, 182, 4, 16, (54, 40, 62))
    rect(168, 180, 102, 4, (72, 54, 82))
    for bx in range(174, 266, 8):
        rect(bx, 180, 2, 4, (52, 38, 62))

    # the cat, curled on the bench, asleep. Tail swishes with frame.
    cat_x, cat_y = 220, 172
    ellipse(cat_x, cat_y + 2, 25, 12, (33, 38, 62))
    ellipse(cat_x - 2, cat_y, 22, 10, (43, 50, 80))
    # head
    ellipse(cat_x - 20, cat_y - 2, 11, 10, (43, 50, 80))
    # ears
    for (ex, ey) in [(cat_x - 27, cat_y - 12), (cat_x - 15, cat_y - 13)]:
        for i in range(5):
            rect(ex + i, ey + i, 3 - (i // 2), 2, (43, 50, 80))
        px(ex + 1, ey + 2, (120, 90, 110))
    # closed eyes
    line(cat_x - 26, cat_y - 1, cat_x - 22, cat_y, (14, 16, 28))
    line(cat_x - 17, cat_y, cat_x - 13, cat_y - 1, (14, 16, 28))
    # white muzzle / chest and paws
    ellipse(cat_x - 20, cat_y + 5, 5, 3, (232, 236, 246))
    px(cat_x - 20, cat_y + 1, (255, 170, 190))
    ellipse(cat_x, cat_y + 9, 12, 4, (232, 236, 246))
    # warm lantern rim light on cat back
    for i in range(8):
        px(cat_x + 2 + i * 3, cat_y - 7 + abs(i - 4) // 2, (99, 82, 104))
    # tail curling down off the bench and swishing
    swish = int(math.sin(2 * math.pi * frame / NFRAMES) * 3)
    tail_pts = [(cat_x + 23, cat_y + 1), (cat_x + 29, cat_y + 5), (cat_x + 32, cat_y + 11), (cat_x + 31 + swish, cat_y + 17), (cat_x + 28 + swish * 2, cat_y + 21)]
    for i, (tx, ty) in enumerate(tail_pts):
        ellipse(tx, ty, 3, 3, (43, 50, 80) if i < 4 else (232, 236, 246))

    # lantern on a post at the right
    post_x = 288
    rect(post_x, 126, 5, 94, (42, 32, 52))
    rect(post_x, 126, 5, 2, (66, 50, 76))
    rect(post_x - 4, 120, 13, 3, (66, 50, 76))
    # glow
    pulse = 1.0 + 0.08 * math.sin(2 * math.pi * frame / NFRAMES)
    for y in range(72, 176):
        for x in range(250, 320):
            d = math.hypot(x - (post_x + 2), y - 110)
            if d < 42:
                old = img[y][x]
                k = max(0.0, 1 - d / 42) * 0.34 * pulse
                img[y][x] = (min(255, int(old[0] + 255 * k)), min(255, int(old[1] + 170 * k)), min(255, int(old[2] + 70 * k)))
    rect(post_x - 4, 102, 13, 15, (50, 42, 60))
    rect(post_x - 3, 104, 11, 11, (255, 208, 120))
    rect(post_x - 1, 106, 7, 7, (255, 236, 180))
    rect(post_x - 7, 116, 19, 3, (66, 50, 76))

    # flowers in the foreground
    rnd_f = random.Random(41)
    for i in range(18):
        fx = rnd_f.randint(6, 312)
        fy = rnd_f.randint(168, 232)
        if 20 < fx < 152 and 172 < fy < 232:
            continue
        if 160 < fx < 276 and 176 < fy < 232:
            continue
        if 280 < fx < 302 and 130 < fy < 222:
            continue
        sway = 1 if (i + frame) % 12 < 3 else 0
        stem_h = rnd_f.randint(4, 8)
        line(fx, fy, fx + sway, fy - stem_h, (20, 64, 46))
        color = rnd_f.choice([(255, 150, 190), (255, 215, 140), (225, 235, 255), (190, 160, 255)])
        px(fx + sway, fy - stem_h - 1, color)
        px(fx + sway + 1, fy - stem_h - 1, color)
        px(fx + sway, fy - stem_h, color)

    # fireflies drifting and blinking
    for i in range(9):
        base_x = 28 + (i * 53) % 264
        base_y = 130 + (i * 31) % 74
        dx = int(9 * math.sin(2 * math.pi * (frame / NFRAMES) + i * 1.7))
        dy = int(5 * math.cos(2 * math.pi * (frame / NFRAMES) + i * 2.3))
        fx, fy = base_x + dx, base_y + dy
        blink = (frame + i * 2) % 12
        if blink < 8:
            core = (255, 245, 170) if blink < 5 else (170, 200, 100)
            px(fx, fy, core)
            if blink < 5:
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    old = img[fy + oy][fx + ox] if 0 <= fx + ox < W and 0 <= fy + oy < H else None
                    if old:
                        img[fy + oy][fx + ox] = (min(255, int(old[0] + 36)), min(255, int(old[1] + 44)), min(255, int(old[2] + 18)))

    # a few tall grass blades along the bottom edge
    rnd_b = random.Random(53)
    for i in range(34):
        gx = rnd_b.randint(0, W - 1)
        gh = rnd_b.randint(3, 8)
        sway = int(math.sin(2 * math.pi * frame / NFRAMES + gx * 0.2) * 1.2)
        line(gx, H - 1, gx + sway, H - 1 - gh, (14, 44, 38))

    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for f in range(NFRAMES):
        write = make_png_writer(render(f))
        write(os.path.join(OUT_DIR, f"frame_{f:02d}.png"))
    print(f"wrote {NFRAMES} frames to {OUT_DIR}")


if __name__ == "__main__":
    main()
