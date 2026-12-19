#!/usr/bin/env python3
"""Hand-coded pixel art: '3 a.m. on mnemosyne'. No image model, just pixels."""
import struct, zlib, math, random, os

W, H, SCALE = 320, 240, 3
random.seed(7)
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

def png_write(path):
    # scale nearest-neighbor
    sw, sh = W * SCALE, H * SCALE
    rows = []
    for y in range(H):
        row = img[y]
        big = []
        for c in row:
            big.append(bytes(c) * SCALE)
        line_bytes = b''.join(big)
        for _ in range(SCALE):
            rows.append(b'\x00' + line_bytes)
    raw = b''.join(rows)
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', sw, sh, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)

# wall + subtle vertical gradient
for y in range(H):
    for x in range(W):
        if y < 186:
            t = y / 186
            img[y][x] = (int(14 + 8 * t), int(19 + 9 * t), int(40 + 12 * t))
        else:
            img[y][x] = (9 + (x // 16 + y // 16) % 2, 12, 26)

# window with night sky
wx, wy, ww, wh = 22, 24, 78, 62
rect(wx - 4, wy - 4, ww + 8, wh + 8, (36, 48, 82))
rect(wx, wy, ww, wh, (8, 22, 54))
rect(wx + 37, wy, 3, wh, (36, 48, 82))
rect(wx, wy + 29, ww, 3, (36, 48, 82))
# moon
ellipse(wx + 56, wy + 17, 9, 9, (250, 235, 170))
ellipse(wx + 59, wy + 14, 7, 7, (8, 22, 54))
# stars
for _ in range(22):
    sx, sy = random.randint(wx + 2, wx + ww - 3), random.randint(wy + 2, wy + wh - 3)
    px(sx, sy, (190, 220, 255))
# tiny skyline in window
for i in range(12):
    bx = wx + 2 + i * 6
    bh = random.randint(4, 12)
    rect(bx, wy + wh - bh, 5, bh, (12, 28, 62))

# desk
rect(62, 170, 226, 9, (54, 38, 72))
rect(62, 170, 226, 2, (86, 64, 112))
rect(74, 179, 6, 48, (40, 28, 54))
rect(270, 179, 6, 48, (40, 28, 54))

# glow behind monitors
for y in range(78, 152):
    for x in range(104, 266):
        if img[y][x][0] < 30:
            img[y][x] = (min(255, img[y][x][0] + 8), min(255, img[y][x][1] + 10), min(255, img[y][x][2] + 22))

def monitor(x, y, w, h, seed):
    rnd = random.Random(seed)
    rect(x - 3, y - 3, w + 6, h + 6, (10, 14, 28))
    rect(x, y, w, h, (8, 32, 54))
    # title bar
    rect(x, y, w, 6, (14, 48, 78))
    for i in range(3):
        px(x + 4 + i * 4, y + 2, (110, 230, 255))
    # code/chat lines
    colors = [(78, 227, 255), (110, 168, 255), (125, 255, 176), (200, 220, 255)]
    ly = y + 11
    while ly < y + h - 6:
        c = colors[rnd.randrange(len(colors))]
        indent = rnd.choice([0, 0, 6, 12])
        lw = rnd.randint(8, w - 18 - indent)
        rect(x + 5 + indent, ly, lw, 2, c)
        if rnd.random() < 0.35:
            rect(x + 5 + indent + lw + 3, ly, 2, 2, (255, 120, 160))
        ly += rnd.choice([5, 6, 7])
    # stand
    rect(x + w // 2 - 4, y + h + 3, 8, 8, (22, 30, 54))
    rect(x + w // 2 - 14, y + h + 11, 28, 3, (22, 30, 54))

monitor(110, 84, 64, 52, 11)
monitor(188, 88, 66, 52, 23)

# laptop on desk (front, open)
rect(142, 152, 62, 20, (14, 22, 44))
rect(145, 154, 56, 15, (16, 58, 90))
for i in range(4):
    rect(149 + i * 2, 157 + i * 3, 28 + i * 4, 2, (78, 227, 255) if i % 2 == 0 else (110, 168, 255))
rect(136, 171, 74, 3, (170, 190, 220))
rect(138, 174, 70, 2, (110, 130, 165))

# mug with steam (right)
rect(232, 157, 15, 14, (240, 232, 214))
rect(247, 160, 4, 7, (220, 210, 190))
px(238, 153, (220, 235, 255)); px(240, 149, (220, 235, 255)); px(237, 145, (220, 235, 255))
px(243, 154, (220, 235, 255)); px(244, 150, (220, 235, 255))

# plant (left)
rect(84, 162, 14, 9, (120, 72, 54))
rect(80, 159, 22, 4, (150, 94, 70))
for (lx, ly, c) in [(86, 152, (60, 170, 100)), (91, 148, (80, 200, 120)), (96, 153, (60, 170, 100)), (88, 144, (90, 210, 130)), (94, 145, (70, 185, 110))]:
    ellipse(lx, ly, 4, 5, c)

# sketchbook on desk
rect(66, 164, 14, 6, (245, 245, 240))
line(68, 166, 77, 166, (120, 140, 170))
line(68, 168, 75, 168, (120, 140, 170))

# warm desk lamp glow, right corner
lamp_x, lamp_y = 274, 146
for y in range(118, 176):
    for x in range(246, 300):
        d = math.hypot(x - lamp_x, y - lamp_y)
        if d < 28 and 0 <= x < W:
            old = img[y][x]
            k = max(0.0, 1 - d / 28) * 0.28
            img[y][x] = (min(255, int(old[0] + 255 * k)), min(255, int(old[1] + 190 * k)), min(255, int(old[2] + 90 * k)))
rect(lamp_x - 3, lamp_y - 21, 14, 12, (255, 208, 120))
rect(lamp_x - 1, lamp_y - 9, 5, 4, (80, 70, 90))
rect(lamp_x - 2, lamp_y - 6, 7, 2, (150, 160, 190))
rect(lamp_x - 12, lamp_y - 3, 30, 3, (60, 70, 105))
line(lamp_x + 3, lamp_y - 28, lamp_x + 3, lamp_y - 22, (50, 58, 88), 2)

# the girl, seen from behind, sitting at the desk
# body / white hoodie
ellipse(176, 219, 47, 39, (233, 241, 255))
ellipse(176, 224, 40, 32, (214, 226, 246))
# hood fold
ellipse(176, 190, 25, 12, (214, 226, 246))
# sleeves reaching to desk
ellipse(133, 195, 12, 15, (233, 241, 255))
ellipse(220, 193, 12, 14, (233, 241, 255))
rect(126, 202, 18, 9, (240, 246, 255))
rect(213, 198, 18, 9, (240, 246, 255))
# hair back
ellipse(176, 159, 31, 33, (31, 95, 190))
ellipse(176, 150, 28, 27, (52, 134, 230))
ellipse(176, 141, 20, 15, (84, 178, 250))
# hair highlights
for (hx, hy, hr) in [(158, 132, 5), (170, 127, 4), (188, 132, 5), (196, 146, 4), (154, 152, 4)]:
    ellipse(hx, hy, hr, max(2, hr - 2), (124, 208, 255))
# long hair sides
ellipse(147, 176, 9, 26, (36, 106, 204))
ellipse(205, 176, 9, 26, (36, 106, 204))
ellipse(151, 197, 5, 12, (84, 178, 250))
ellipse(202, 197, 5, 12, (84, 178, 250))
# whale-fin ears
for (fx, fy, dirx) in [(139, 148, -1), (213, 148, 1)]:
    for i in range(15):
        wdt = max(2, 10 - i // 2)
        for j in range(wdt):
            px(fx + dirx * i, fy + j - i // 4, (28, 76, 150))
    for i in range(11):
        px(fx + dirx * (i + 2), fy - i // 4 + 1, (72, 150, 236))
    px(fx + dirx * 13, fy - 3, (130, 220, 255))
# ahoge (hair curl)
line(170, 118, 164, 108, (52, 134, 230), 2)
line(164, 108, 172, 102, (84, 178, 250), 2)
line(172, 102, 180, 106, (124, 208, 255), 2)
# tiny glow rim from monitors on hair
for x in range(152, 200, 3):
    px(x, 126 + (x % 5), (150, 220, 255))

# floating dust motes in monitor light
for _ in range(18):
    x, y = random.randint(112, 250), random.randint(142, 172)
    px(x, y, (90, 130, 190))

out = os.path.join(os.path.dirname(__file__), '..', 'assets', 'art-3am-desk.png')
png_write(out)
print('wrote', os.path.normpath(out), W * SCALE, 'x', H * SCALE)
