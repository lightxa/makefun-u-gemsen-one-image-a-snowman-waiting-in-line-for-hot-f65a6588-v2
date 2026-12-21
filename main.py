#!/usr/bin/env python3
"""One Image: A Snowman Waiting in Line for Hot Coffee.

Stdlib-only procedural drawing. Renders at 2x and box-downsamples to a
clean 1024x1024 PNG. Scene: the snowman has reached the front of the
coffee queue wearing oversized red oven mitts, ready to safely receive
the steaming cup, while a trail of melt puddles marks his long wait.
"""
import math
import os
import struct
import sys
import zlib

SS = 2
W = H = 1024 * SS


def C(hexs):
    return (int(hexs[0:2], 16), int(hexs[2:4], 16), int(hexs[4:6], 16))


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rows = [bytearray(w * 3) for _ in range(h)]

    def span(self, y, x0, x1, col, alpha=1.0):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(round(x0)))
        x1 = min(self.w - 1, int(round(x1)))
        if x1 < x0:
            return
        row = self.rows[y]
        r, g, b = col
        if alpha >= 0.999:
            row[x0 * 3:(x1 + 1) * 3] = bytes((r, g, b)) * (x1 - x0 + 1)
        else:
            ia = 1.0 - alpha
            for x in range(x0, x1 + 1):
                i = x * 3
                row[i] = int(row[i] * ia + r * alpha)
                row[i + 1] = int(row[i + 1] * ia + g * alpha)
                row[i + 2] = int(row[i + 2] * ia + b * alpha)

    def rect(self, x0, y0, x1, y1, col, alpha=1.0):
        for y in range(int(y0 * SS), int(y1 * SS) + 1):
            self.span(y, x0 * SS, x1 * SS, col, alpha)

    def ellipse(self, cx, cy, rx, ry, col, alpha=1.0):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        y0, y1 = int(cy - ry), int(cy + ry)
        for y in range(y0, y1 + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, col, alpha)

    def circle(self, cx, cy, r, col, alpha=1.0):
        self.ellipse(cx, cy, r, r, col, alpha)

    def poly(self, pts, col, alpha=1.0):
        p = [(x * SS, y * SS) for x, y in pts]
        ys = [q[1] for q in p]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(p)
            for i in range(n):
                x1, y1 = p[i]
                x2, y2 = p[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, xs[i], xs[i + 1], col, alpha)

    def capsule(self, x1, y1, x2, y2, width, col, alpha=1.0):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(2, int(dist / max(2.0, width * 0.35)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                        width / 2, col, alpha)

    def polyline(self, pts, width, col, alpha=1.0):
        for a, b in zip(pts, pts[1:]):
            self.capsule(a[0], a[1], b[0], b[1], width, col, alpha)

    def rrect(self, x0, y0, x1, y1, rad, col, alpha=1.0):
        self.rect(x0 + rad, y0, x1 - rad, y1, col, alpha)
        self.rect(x0, y0 + rad, x1, y1 - rad, col, alpha)
        for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                       (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
            self.circle(cx, cy, rad, col, alpha)

    def outline_ellipse(self, cx, cy, rx, ry, width, col, alpha=1.0):
        pts = [(cx + rx * math.cos(a), cy + ry * math.sin(a))
               for a in [i * math.pi / 48 for i in range(97)]]
        self.polyline(pts, width, col, alpha)


# 5x7 bitmap letters needed for the cafe sign
FONT = {
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    ' ': ["00000"] * 7,
}


def draw_text(cv, text, cx, cy, scale, col):
    w = len(text) * 6 * scale - scale
    x = cx - w / 2
    for ch in text:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    cv.rect(x + gx * scale, cy + gy * scale,
                            x + (gx + 1) * scale - 1,
                            cy + (gy + 1) * scale - 1, col)
        x += 6 * scale


def steam(cv, cx, cy, height, col, alpha, width=9):
    pts = []
    for i in range(25):
        t = i / 24
        pts.append((cx + 16 * math.sin(t * math.pi * 2.2), cy - height * t))
    cv.polyline(pts, width, col, alpha)


def person(cv, cx, base, coat, hat, skin, scarf, scale=1.0, giggle=False):
    s = scale
    # boots and coat
    cv.ellipse(cx - 26 * s, base - 4 * s, 30 * s, 11 * s, C("3a2e39"))
    cv.ellipse(cx + 28 * s, base - 4 * s, 30 * s, 11 * s, C("3a2e39"))
    cv.poly([(cx - 52 * s, base - 8 * s), (cx - 40 * s, base - 190 * s),
             (cx + 40 * s, base - 190 * s), (cx + 52 * s, base - 8 * s)], coat)
    cv.capsule(cx, base - 185 * s, cx, base - 30 * s, 7 * s, C("000000"), 0.18)
    for i in range(3):
        cv.circle(cx, base - (150 - i * 42) * s, 6 * s, C("fff3d6"))
    # arms hanging, mittens
    cv.capsule(cx - 42 * s, base - 175 * s, cx - 62 * s, base - 85 * s, 26 * s, coat)
    cv.capsule(cx + 42 * s, base - 175 * s, cx + 62 * s, base - 85 * s, 26 * s, coat)
    cv.circle(cx - 64 * s, base - 78 * s, 16 * s, hat)
    cv.circle(cx + 64 * s, base - 78 * s, 16 * s, hat)
    # head, beanie, scarf
    hy = base - 235 * s
    cv.circle(cx, hy, 44 * s, skin)
    cv.ellipse(cx, hy - 30 * s, 46 * s, 28 * s, hat)
    cv.circle(cx, hy, 44 * s, skin)
    cv.rrect(cx - 48 * s, hy - 40 * s, cx + 48 * s, hy - 18 * s, 9 * s, hat)
    cv.circle(cx, hy - 62 * s, 13 * s, C("fff3d6"))
    cv.rrect(cx - 40 * s, hy + 34 * s, cx + 40 * s, hy + 58 * s, 11 * s, scarf)
    cv.rrect(cx + 14 * s, hy + 52 * s, cx + 38 * s, hy + 105 * s, 8 * s, scarf)
    # face looking right toward the snowman
    cv.circle(cx + 12 * s, hy + 2 * s, 5 * s, C("2b2230"))
    cv.circle(cx + 32 * s, hy + 2 * s, 5 * s, C("2b2230"))
    cv.ellipse(cx + 22 * s, hy + 20 * s, 11 * s, 7 * s, C("f2a18c"), 0.8)
    smile = [(cx + (10 + i * 3) * s, hy + (16 + 6 * math.sin(i / 7 * math.pi)) * s)
             for i in range(8)]
    cv.polyline(smile, 4.5 * s, C("7a3b2e"))


def oven_mitt(cv, cx, cy, angle_deg, flip=1):
    """Big quilted red oven mitt, thumb on the inner side."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)

    def rot(x, y):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)

    body = [rot(x, y) for x, y in
            [(-34, 58), (-40, -6), (-30, -52), (0, -66), (30, -52),
             (40, -6), (34, 58)]]
    cv.poly(body, C("d63a2f"))
    thumb = rot(flip * 44, 6)
    cv.circle(thumb[0], thumb[1], 21, C("d63a2f"))
    cv.circle(thumb[0], thumb[1], 21, C("000000"), 0.0)
    # quilt lines
    for off in (-38, -8, 22):
        p1, p2 = rot(-34, off), rot(34, off + 10)
        cv.capsule(p1[0], p1[1], p2[0], p2[1], 5, C("a82a21"), 0.75)
    # cuff
    cuff = [rot(x, y) for x, y in [(-38, 52), (38, 52), (40, 82), (-40, 82)]]
    cv.poly(cuff, C("f6e3c5"))
    for off in (-24, -8, 8, 24):
        p1, p2 = rot(off, 54), rot(off, 80)
        cv.capsule(p1[0], p1[1], p2[0], p2[1], 4, C("d9b98a"))


def draw():
    cv = Canvas(W, H)
    # warm cafe wall gradient
    top, mid, bot = C("f7d9ae"), C("f3bd8d"), C("e79a6b")
    for y in range(0, int(852 * SS)):
        t = y / (852 * SS)
        a, b = (top, mid) if t < 0.55 else (mid, bot)
        tt = t / 0.55 if t < 0.55 else (t - 0.55) / 0.45
        col = tuple(int(a[i] + (b[i] - a[i]) * tt) for i in range(3))
        cv.span(y, 0, W - 1, col)
    # floor
    cv.rect(0, 852, 1024, 1024, C("8a5a3b"))
    for i, y in enumerate(range(852, 1024, 44)):
        cv.rect(0, y, 1024, y + 5, C("6f452a"))
        for x in range((i * 173) % 320, 1024, 320):
            cv.rect(x, y, x + 5, y + 44, C("6f452a"))
    cv.rect(0, 844, 1024, 854, C("5d3a24"))

    # string lights
    pts = [(x, 46 + 26 * math.sin(x / 1024 * math.pi * 3)) for x in range(0, 1025, 32)]
    cv.polyline(pts, 4, C("5d3a24"))
    bulb_cols = [C("ffd166"), C("ef6f6c"), C("7fc8a9"), C("ffd166"), C("6cb4d6")]
    for i, x in enumerate(range(56, 1024, 92)):
        y = 46 + 26 * math.sin(x / 1024 * math.pi * 3)
        cv.circle(x, y + 20, 26, bulb_cols[i % 5], 0.25)
        cv.circle(x, y + 20, 11, bulb_cols[i % 5])

    # sign above counter
    cv.rrect(668, 104, 996, 232, 18, C("3c2a33"))
    cv.rrect(682, 118, 982, 218, 12, C("4a3540"))
    draw_text(cv, "HOT", 832, 126, 8, C("ffd166"))
    draw_text(cv, "COFFEE", 832, 186, 5, C("fff3d6"))

    # window: cold blue night and falling snow outside
    cv.rrect(52, 142, 292, 432, 16, C("5d3a24"))
    cv.rrect(66, 156, 278, 418, 10, C("274b73"))
    cv.circle(228, 208, 26, C("f6e3c5"))
    cv.circle(218, 200, 22, C("274b73"))
    import random as _r
    _rng = _r.Random(7)
    for _ in range(46):
        cv.circle(_rng.uniform(78, 266), _rng.uniform(168, 404),
                  _rng.uniform(2.5, 5), C("ffffff"), 0.9)
    cv.ellipse(120, 424, 90, 26, C("e8f7ff"))
    cv.ellipse(240, 428, 80, 22, C("dceef8"))
    cv.rect(166, 156, 178, 418, C("5d3a24"))
    cv.rect(66, 280, 278, 292, C("5d3a24"))
    cv.rrect(40, 428, 304, 448, 8, C("6f452a"))

    # hanging lamp over queue
    cv.capsule(392, 0, 392, 108, 6, C("3c2a33"))
    cv.poly([(344, 158), (440, 158), (414, 106), (370, 106)], C("2e6f6a"))
    cv.circle(392, 168, 46, C("ffd166"), 0.30)
    cv.circle(392, 160, 15, C("ffe9a8"))

    # melt puddle trail showing the long wait
    for (x, y, rx) in [(110, 962, 54), (238, 972, 64), (356, 960, 70)]:
        cv.ellipse(x, y, rx, 15, C("bfe3f2"), 0.85)
        cv.ellipse(x - rx * 0.3, y - 4, rx * 0.4, 6, C("e8f7ff"), 0.9)

    # queue behind: two bundled customers
    person(cv, 118, 928, C("5b7fb8"), C("2e4a7a"), C("f2c49b"), C("ffd166"),
           scale=1.12)
    person(cv, 262, 936, C("c96f4a"), C("7a3b2e"), C("c98a5e"), C("2e6f6a"),
           scale=1.22, giggle=True)

    # ---- counter (right) ----
    cv.rect(706, 560, 1024, 952, C("2e6f6a"))
    for x in range(736, 1024, 58):
        cv.rect(x, 584, x + 6, 928, C("25625d"))
    cv.rrect(688, 532, 1024, 574, 10, C("6f452a"))
    cv.rect(688, 532, 1024, 546, C("8a5a3b"))

    # barista behind counter
    bx, by = 902, 430
    cv.poly([(bx - 62, 560), (bx - 48, 470), (bx + 48, 470), (bx + 62, 560)],
            C("f6e3c5"))
    cv.poly([(bx - 34, 560), (bx - 28, 486), (bx + 28, 486), (bx + 34, 560)],
            C("7a4a2e"))
    cv.circle(bx, by, 46, C("8a5a3b"))
    cv.ellipse(bx, by - 30, 48, 26, C("2b2230"))
    cv.rrect(bx - 50, by - 44, bx + 50, by - 24, 9, C("d63a2f"))
    cv.circle(bx - 16, by + 2, 5, C("2b2230"))
    cv.circle(bx + 14, by + 2, 5, C("2b2230"))
    smile = [(bx - 14 + i * 3.5, by + 18 + 7 * math.sin(i / 8 * math.pi))
             for i in range(9)]
    cv.polyline(smile, 5, C("2b2230"))
    cv.ellipse(bx - 30, by + 16, 10, 6, C("e88a6b"), 0.8)
    cv.ellipse(bx + 30, by + 16, 10, 6, C("e88a6b"), 0.8)
    # barista arm presenting the cup
    cv.capsule(bx - 50, 500, 820, 528, 30, C("f6e3c5"))
    cv.circle(818, 530, 17, C("8a5a3b"))

    # the steaming takeaway cup on the counter edge
    cupx, cupy = 778, 446
    steam(cv, cupx - 16, cupy - 8, 108, C("ffffff"), 0.85, 10)
    steam(cv, cupx + 18, cupy - 8, 128, C("ffffff"), 0.7, 9)
    cv.poly([(cupx - 34, cupy), (cupx + 34, cupy),
             (cupx + 26, cupy + 82), (cupx - 26, cupy + 82)], C("fff8ec"))
    cv.rrect(cupx - 38, cupy - 16, cupx + 38, cupy + 4, 8, C("3c2a33"))
    cv.poly([(cupx - 31, cupy + 26), (cupx + 31, cupy + 26),
             (cupx + 28, cupy + 60), (cupx - 28, cupy + 60)], C("c96f4a"))
    cv.circle(cupx, cupy + 43, 12, C("fff3d6"))
    cv.ellipse(cupx, cupy + 43, 6, 9, C("6f452a"))

    # ---- snowman, front of the queue ----
    sx = 472
    cv.ellipse(sx, 914, 168, 26, C("a8d8ee"), 0.95)      # melt puddle
    cv.ellipse(sx - 60, 906, 62, 12, C("e8f7ff"), 0.9)
    # stick arms reaching toward the cup (behind body mitts drawn later)
    cv.polyline([(sx + 78, 612), (sx + 150, 560), (sx + 196, 500)], 13, C("6f452a"))
    cv.polyline([(sx + 84, 664), (sx + 158, 648), (sx + 206, 616)], 13, C("6f452a"))
    cv.polyline([(sx - 92, 620), (sx - 158, 676), (sx - 188, 736)], 13, C("6f452a"))
    # body: three snowballs with soft blue shading
    for (cy, r) in [(788, 142), (626, 108), (466, 92)]:
        cv.circle(sx, cy, r, C("ffffff"))
        cv.ellipse(sx + r * 0.52, cy + r * 0.42, r * 0.48, r * 0.52,
                   C("dceef8"), 0.38)
        cv.ellipse(sx - r * 0.34, cy - r * 0.38, r * 0.42, r * 0.34,
                   C("ffffff"), 0.9)
        cv.outline_ellipse(sx, cy, r, r, 5, C("b9d6e8"), 0.9)
    # coal buttons
    for cy in (592, 640, 688):
        cv.circle(sx - 6, cy, 10, C("2b2230"))
    # scarf
    cv.rrect(sx - 78, 532, sx + 80, 574, 20, C("d63a2f"))
    for x in range(sx - 60, sx + 70, 26):
        cv.rect(x, 534, x + 10, 572, C("a82a21"))
    cv.poly([(sx - 66, 566), (sx - 26, 566), (sx - 34, 668), (sx - 76, 652)],
            C("d63a2f"))
    for i in range(4):
        cv.capsule(sx - 74 + i * 12, 654, sx - 76 + i * 12, 680, 5, C("a82a21"))
    # face: eyes locked on the cup, hopeful brows, open grin
    cv.circle(sx + 8, 448, 11, C("2b2230"))
    cv.circle(sx + 52, 448, 11, C("2b2230"))
    cv.circle(sx + 12, 444, 4, C("ffffff"))
    cv.circle(sx + 56, 444, 4, C("ffffff"))
    cv.polyline([(sx - 10, 420), (sx + 2, 408), (sx + 16, 406), (sx + 26, 414)], 7, C("2b2230"))
    cv.polyline([(sx + 36, 414), (sx + 48, 404), (sx + 60, 406), (sx + 70, 416)], 7, C("2b2230"))
    # open hopeful mouth
    cv.ellipse(sx + 28, 514, 20, 15, C("7a3b2e"))
    cv.ellipse(sx + 28, 520, 13, 8, C("e88a9b"))
    cv.ellipse(sx - 44, 492, 17, 11, C("f6a8a0"), 0.85)
    cv.ellipse(sx + 76, 494, 15, 10, C("f6a8a0"), 0.85)
    # a melt drip sliding down his cheek
    cv.ellipse(sx + 84, 530, 7, 13, C("a8d8ee"))
    cv.circle(sx + 84, 548, 6, C("a8d8ee"))
    # earmuffs
    band = [(sx + 84 * math.cos(math.pi + i * math.pi / 24),
             466 + 98 * math.sin(math.pi + i * math.pi / 24)) for i in range(25)]
    cv.polyline(band, 10, C("2e6f6a"))
    cv.circle(sx - 84, 462, 26, C("2e6f6a"))
    cv.circle(sx + 86, 462, 26, C("2e6f6a"))
    cv.circle(sx - 84, 462, 15, C("7fc8a9"))
    cv.circle(sx + 86, 462, 15, C("7fc8a9"))
    # carrot nose drooping slightly from the heat
    cv.poly([(sx + 26, 462), (sx + 118, 486), (sx + 24, 484)], C("f07f2e"))
    cv.polyline([(sx + 52, 470), (sx + 50, 482)], 5, C("c75f1a"))
    cv.polyline([(sx + 78, 478), (sx + 76, 488)], 5, C("c75f1a"))


    # the oven mitts, raised and ready for the hot cup
    oven_mitt(cv, sx + 212, 478, -18, flip=-1)
    oven_mitt(cv, sx + 224, 604, 14, flip=-1)
    # small drip from the lower mitt cuff
    cv.ellipse(sx + 206, 700, 6, 11, C("a8d8ee"))

    return cv


def encode_png(cv):
    # box downsample SS x SS to 1024x1024
    out = bytearray()
    for y in range(1024):
        out.append(0)
        r0, r1 = cv.rows[y * SS], cv.rows[y * SS + 1]
        for x in range(1024):
            i = x * SS * 3
            for ch in range(3):
                out.append((r0[i + ch] + r0[i + 3 + ch] +
                            r1[i + ch] + r1[i + 3 + ch] + 2) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(out), 9)) +
            chunk(b"IEND", b""))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    data = encode_png(draw())
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, 1024x1024")


if __name__ == "__main__":
    main()
