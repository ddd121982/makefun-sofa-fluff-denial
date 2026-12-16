#!/usr/bin/env python3
"""Sofa Fluff Denial: Pairwise Image Judge — make.fun entry.

Editorial-cartoon gag, no text: a golden retriever sits bolt upright
and proud in the middle of a burgundy sofa whose cushion has burst.
White fluff is everywhere — sofa arms, rug, floor, the dog's head —
two cushion springs poke out, and the dog looks sideways with raised
brows, one paw raised mid-gesture, denying everything.

Variants considered:
1. Dog asleep on the wreckage (rejected: denial needs the proud pose).
2. Dog holding a cushion chunk in its mouth (rejected: guilt, not
   denial; the face must stay innocent).
3. Upright, sideways glance, paw raised like a witness swearing an
   oath (picked: the pose itself is the joke).

Pure-stdlib rasterizer; writes /output/entry.png (1024x1024, < 1 MiB).
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
WALL = (214, 226, 205)
WALL_D = (196, 212, 186)
FLOOR = (176, 138, 98)
FLOOR_D = (158, 122, 84)
RUG = (96, 122, 140)
RUG_D = (82, 106, 124)
SOFA = (138, 52, 64)
SOFA_D = (112, 40, 52)
SOFA_L = (162, 70, 82)
FLUFF = (253, 251, 246)
FLUFF_S = (230, 224, 210)
GOLD = (226, 170, 88)
GOLD_D = (198, 138, 60)
GOLD_L = (240, 196, 122)
CREAM = (252, 236, 204)
DARK = (46, 36, 30)
PINK = (222, 150, 148)
SPRING = (120, 124, 132)

buf = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        seg = bytes(color) * (min(W, x1) - max(0, x0))
        buf[row + max(0, x0) * 3: row + max(0, x0) * 3 + len(seg)] = seg


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, color)


def rrect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color)


def disc(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        t = s / steps
        disc(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
             width // 2, color)


def fluff_cluster(cx, cy, scale, rng):
    # Revised after first render: shadow puffs first, then bright puffs
    # offset up-left, so each cluster reads as lit stuffing, not snow.
    for _ in range(7):
        ox = rng.randint(-scale, scale)
        oy = rng.randint(-scale // 2, scale // 2)
        r = rng.randint(scale // 2, scale)
        disc(cx + ox, cy + oy + 4, r, FLUFF_S)
    for _ in range(7):
        ox = rng.randint(-scale, scale)
        oy = rng.randint(-scale // 2, scale // 2)
        r = rng.randint(scale // 2, scale)
        disc(cx + ox - 3, cy + oy - 3, r, FLUFF)


def spring(cx, top, bottom):
    pts = []
    turns = 5
    for i in range(61):
        t = i / 60
        x = cx + int(26 * math.sin(t * turns * 2 * math.pi))
        y = int(top + (bottom - top) * t)
        pts.append((x, y))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        thick_line(x0, y0, x1, y1, 7, SPRING)


def draw():
    rng = random.Random(20261216)
    # Room: wall, skirting, floorboards, rug.
    rect(0, 0, W, 700, WALL)
    rect(0, 660, W, 700, WALL_D)
    rect(0, 700, W, H, FLOOR)
    for i in range(6):
        rect(0, 700 + i * 56, W, 704 + i * 56, FLOOR_D)
    ellipse(512, 905, 430, 105, RUG)
    ellipse(512, 905, 380, 86, RUG_D)
    ellipse(512, 905, 330, 68, RUG)
    # Framed picture knocked crooked on the wall.
    for x in range(120, 300):
        for y in range(110, 250):
            tilt = (x - 210) // 9
            put(x, y + tilt, (120, 92, 60))
    for x in range(138, 282):
        for y in range(128, 232):
            tilt = (x - 210) // 9
            put(x, y + tilt, (240, 236, 220))
    ellipse(210, 172, 52, 30, (150, 180, 190))

    # Sofa: back, arms, base, legs.
    rrect(112, 330, 912, 640, 46, SOFA_D)
    rrect(132, 350, 892, 620, 40, SOFA)
    # Back cushions, left and right of the dog.
    rrect(160, 380, 400, 590, 34, SOFA_L)
    rrect(624, 380, 864, 590, 34, SOFA_L)
    # Torn middle: dark crater the dog sits in.
    ellipse(512, 590, 190, 105, SOFA_D)
    ellipse(512, 600, 160, 84, (88, 30, 40))
    # Seat base and arms over the crater edges.
    rrect(120, 600, 904, 760, 30, SOFA)
    rrect(88, 470, 216, 770, 42, SOFA)
    rrect(808, 470, 936, 770, 42, SOFA)
    rrect(104, 486, 200, 560, 30, SOFA_L)
    rrect(824, 486, 920, 560, 30, SOFA_L)
    rect(150, 760, 186, 806, (70, 48, 34))
    rect(838, 760, 874, 806, (70, 48, 34))
    # Springs escaping the crater, both sides of the dog.
    spring(356, 470, 610)
    spring(668, 455, 600)

    # Dog tail curled out to the right, before the body.
    for t in range(41):
        a = t / 40 * math.pi * 1.15
        x = 640 + int(120 * math.sin(a))
        y = 690 - int(46 * math.cos(a)) + t
        disc(x, y, 30 - t // 3, GOLD_D)
    # Body: upright chest, haunches spread in the crater.
    ellipse(512, 640, 150, 150, GOLD)
    ellipse(400, 720, 92, 62, GOLD_D)
    ellipse(624, 720, 92, 62, GOLD_D)
    ellipse(512, 665, 104, 118, GOLD_L)
    ellipse(512, 690, 76, 92, CREAM)
    # Hind paws planted wide, toes showing.
    for cx in (372, 652):
        ellipse(cx, 772, 62, 30, GOLD_L)
        for toe in (-34, -12, 12, 34):
            thick_line(cx + toe, 756, cx + toe, 782, 5, GOLD_D)
    # Left front leg straight down, paw flat: the innocent anchor.
    rrect(438, 610, 492, 770, 24, GOLD)
    ellipse(465, 778, 44, 24, GOLD_L)
    for toe in (-22, 0, 22):
        thick_line(465 + toe, 764, 465 + toe, 788, 5, GOLD_D)
    # Right front leg raised, paw up like a witness taking an oath.
    thick_line(575, 620, 668, 540, 52, GOLD)
    ellipse(686, 516, 40, 48, GOLD_L)
    for toe in (-26, -9, 9, 26):
        disc(686 + toe, 472 - abs(toe) // 3, 13, GOLD_L)
    ellipse(686, 528, 20, 16, PINK)
    for toe in (-26, -9, 9, 26):
        disc(686 + toe, 486 - abs(toe) // 3, 8, PINK)

    # Head: ears first, then skull, muzzle, sideways guilty glance.
    ellipse(404, 360, 52, 118, GOLD_D)
    ellipse(620, 360, 52, 118, GOLD_D)
    ellipse(512, 352, 128, 118, GOLD)
    ellipse(512, 300, 96, 62, GOLD_L)
    ellipse(512, 420, 78, 58, CREAM)
    ellipse(512, 392, 34, 24, DARK)          # nose
    ellipse(500, 384, 11, 7, (120, 110, 104))
    thick_line(512, 414, 512, 438, 6, DARK)  # mouth line
    thick_line(512, 438, 478, 452, 6, DARK)  # flat, unimpressed mouth
    thick_line(512, 438, 546, 452, 6, DARK)
    # Eyes looking hard to the viewer's left: "wasn't me."
    for cx in (458, 566):
        ellipse(cx, 338, 27, 30, (255, 255, 255))
        disc(cx - 13, 340, 13, DARK)
        disc(cx - 17, 334, 4, (255, 255, 255))
    # Raised brows, higher on the side away from the glance.
    thick_line(428, 292, 486, 278, 10, GOLD_D)
    thick_line(538, 272, 596, 284, 10, GOLD_D)
    # Collar with a tag, still perfectly neat.
    for x in range(428, 597):
        t = (x - 512) / 84
        y = int(478 + 26 * (1 - t * t))
        disc(x, y, 13, (52, 96, 140))
    disc(512, 522, 17, (232, 196, 92))
    disc(512, 522, 7, (196, 156, 58))

    # Fluff: crater rim, arms, rug, floor — and one puff on the head.
    for cx, cy, s in [(300, 615, 34), (724, 640, 34), (356, 690, 28),
                      (150, 500, 34), (874, 496, 36),
                      (250, 640, 28), (790, 660, 26)]:
        fluff_cluster(cx, cy, s, rng)
    for _ in range(26):
        cx = rng.randint(90, 934)
        cy = rng.randint(790, 985)
        fluff_cluster(cx, cy, rng.randint(16, 34), rng)
    for _ in range(10):
        # Keep the dog's face, chest and raised paw clear of stray fluff.
        cx = rng.choice([rng.randint(140, 330), rng.randint(730, 884)])
        cy = rng.randint(400, 560)
        fluff_cluster(cx, cy, rng.randint(12, 24), rng)
    fluff_cluster(512, 232, 30, rng)   # the tell-tale puff on his head
    fluff_cluster(600, 300, 18, rng)   # and one on his ear


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    assert len(png) < 1048576, f"PNG too large: {len(png)}"
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    try:
        os.makedirs("/output", exist_ok=True)
        out_path = "/output/entry.png"
    except OSError:
        os.makedirs("./output", exist_ok=True)
        out_path = "./output/entry.png"
    size = write_png(out_path)
    print(f"wrote {out_path}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
