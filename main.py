#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint.

Stdlib-only illustration: a focused Shiba Inu in a teal apron and cap leans
over the cafe counter, tongue-tip out in concentration, pouring a thin milk
stream from a steel pitcher into a big ceramic cup where a cream heart is
blooming in the coffee. Writes entry.png (1024x1024, under 1 MiB).
"""
import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def _blend(self, x, y, color, alpha):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            if alpha >= 1.0:
                self.px[i:i + 3] = bytes(color)
            else:
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - alpha) + color[k] * alpha)

    def gradient(self, top, bottom, y0=0, y1=H):
        for y in range(y0, y1):
            t = (y - y0) / max(1, y1 - y0 - 1)
            c = bytes(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
            start = y * W * 3
            self.px[start:start + W * 3] = c * W

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(max(0, y0), min(H, y1)):
            for x in range(max(0, x0), min(W, x1)):
                self._blend(x, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0, angle=0.0):
        if rx <= 0 or ry <= 0:  # degenerate radii would divide by zero below
            return
        ca, sa = math.cos(angle), math.sin(angle)
        reach = int(math.hypot(rx, ry)) + 2
        for y in range(int(cy - reach), int(cy + reach + 1)):
            for x in range(int(cx - reach), int(cx + reach + 1)):
                dx, dy = x - cx, y - cy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                if u * u + v * v <= 1.0:
                    self._blend(x, y, color, alpha)

    def ring(self, cx, cy, rx, ry, thick, color, alpha=1.0, a0=0.0, a1=math.tau):
        reach = int(max(rx, ry) + thick) + 2
        for y in range(int(cy - reach), int(cy + reach + 1)):
            for x in range(int(cx - reach), int(cx + reach + 1)):
                dx, dy = (x - cx) / rx, (y - cy) / ry
                d = math.hypot(dx, dy)
                ang = math.atan2(dy, dx) % math.tau
                lo, hi = a0 % math.tau, a1 % math.tau
                inside = lo <= ang <= hi if lo <= hi else (ang >= lo or ang <= hi)
                if inside and abs(d - 1.0) * min(rx, ry) <= thick:
                    self._blend(x, y, color, alpha)

    def polygon(self, pts, color, alpha=1.0):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
            nodes = []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                for x in range(max(0, int(a)), min(W, int(b) + 1)):
                    self._blend(x, y, color, alpha)

    def capsule(self, x1, y1, x2, y2, r, color, alpha=1.0):
        dx, dy = x2 - x1, y2 - y1
        length2 = dx * dx + dy * dy or 1
        for y in range(int(min(y1, y2) - r - 2), int(max(y1, y2) + r + 3)):
            for x in range(int(min(x1, x2) - r - 2), int(max(x1, x2) + r + 3)):
                t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
                if math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) <= r:
                    self._blend(x, y, color, alpha)

    def curve(self, pts, r, color, alpha=1.0):
        for a, b in zip(pts, pts[1:]):
            self.capsule(a[0], a[1], b[0], b[1], r, color, alpha)

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        if len(png) > 1048576:
            raise ValueError(f"entry.png is {len(png)} bytes, over the 1 MiB gate")
        with open(path, "wb") as fh:
            fh.write(png)
        return len(png)


INK = (70, 42, 30)
SHIBA = (232, 140, 64)
SHIBA_D = (198, 104, 42)
CREAM = (255, 240, 218)
TEAL = (38, 128, 128)
TEAL_D = (26, 96, 100)
COFFEE = (110, 62, 32)
COFFEE_D = (84, 44, 22)
STEEL = (196, 206, 214)
STEEL_D = (140, 154, 166)


def heart(c, cx, cy, s, color):
    c.ellipse(cx - 34 * s, cy - 22 * s, 38 * s, 36 * s, color)
    c.ellipse(cx + 34 * s, cy - 22 * s, 38 * s, 36 * s, color)
    c.polygon([(cx - 66 * s, cy - 8 * s), (cx + 66 * s, cy - 8 * s), (cx, cy + 78 * s)], color)


def draw():
    c = Canvas()
    # Cosy cafe: warm wall, menu-board shapes (blank), shelf of cups, lamps.
    c.gradient((252, 224, 186), (240, 196, 150), 0, 905)
    for x, y, r in ((120, 120, 60), (920, 90, 74), (860, 330, 46), (90, 420, 52), (520, 90, 40)):
        c.ellipse(x, y, r, r, (255, 244, 210), 0.45)                       # bokeh
    c.rect(56, 84, 330, 330, (84, 62, 50))                                  # blank board
    c.rect(72, 100, 314, 314, (66, 84, 78))
    for i, y in enumerate((150, 205, 260)):                                 # chalk squiggles, no words
        pts = [(100 + t, y + 7 * math.sin(t / 16 + i)) for t in range(0, 150 - i * 34, 12)]
        c.curve(pts, 4, (240, 240, 225), 0.75)
    heart(c, 262, 262, 0.42, (240, 240, 225))
    c.rect(620, 300, 980, 318, (146, 96, 60))                               # shelf
    for x, col in ((665, (205, 80, 70)), (755, (70, 140, 150)), (845, (240, 190, 80)), (925, (150, 110, 190))):
        c.polygon([(x - 34, 300), (x + 34, 300), (x + 26, 244), (x - 26, 244)], col)
        c.ring(x + 42, 272, 17, 20, 7, col, 1.0, -0.45 * math.pi, 0.45 * math.pi)
    for x in (430, 800):                                                    # pendant lamps
        c.capsule(x, 0, x, 92, 5, INK)
        c.polygon([(x - 58, 150), (x + 58, 150), (x + 26, 90), (x - 26, 90)], (52, 52, 58))
        c.ellipse(x, 158, 34, 18, (255, 220, 130))
        c.ellipse(x, 185, 95, 70, (255, 232, 165), 0.28)


    # Body in shirt + apron, behind the counter.
    c.ellipse(385, 760, 235, 275, INK)
    c.ellipse(385, 755, 223, 263, (250, 248, 242))                          # shirt
    c.polygon([(268, 585), (502, 585), (545, 1024), (225, 1024)], TEAL)    # apron
    c.polygon([(268, 585), (502, 585), (512, 700), (258, 700)], TEAL_D)
    c.capsule(300, 585, 338, 470, 17, TEAL_D)                               # straps
    c.capsule(470, 585, 432, 470, 17, TEAL_D)
    c.rect(325, 800, 445, 905, TEAL_D)                                      # pocket
    c.rect(325, 800, 445, 818, (255, 255, 255), 0.25)
    heart(c, 385, 660, 0.5, (255, 240, 218))                                # apron emblem
    # Bow tie at the throat: a professional.
    c.polygon([(385, 545), (318, 512), (318, 580)], (205, 62, 62))
    c.polygon([(385, 545), (452, 512), (452, 580)], (205, 62, 62))
    c.ellipse(385, 546, 20, 20, (165, 40, 44))

    # Left paw braced on the counter; right arm reaches to the pitcher.
    c.curve([(250, 690), (205, 795), (208, 905)], 52, INK)
    c.curve([(250, 690), (205, 795), (208, 905)], 44, SHIBA)
    c.ellipse(208, 922, 62, 36, INK)
    c.ellipse(208, 916, 55, 30, CREAM)
    c.curve([(500, 665), (600, 640), (655, 600)], 52, INK)
    c.curve([(500, 665), (600, 640), (655, 600)], 44, SHIBA)

    # Head: classic Shiba wedge, cream cheeks, eyes locked on the pour.
    c.polygon([(238, 300), (262, 108), (385, 238)], INK)                    # ears
    c.polygon([(252, 284), (272, 142), (368, 240)], SHIBA)
    c.polygon([(272, 262), (284, 180), (344, 238)], (250, 190, 170))
    c.polygon([(532, 300), (510, 108), (388, 238)], INK)
    c.polygon([(518, 284), (500, 142), (405, 240)], SHIBA)
    c.polygon([(498, 262), (488, 180), (428, 238)], (250, 190, 170))
    c.ellipse(385, 392, 202, 188, INK)
    c.ellipse(385, 388, 190, 176, SHIBA)
    c.ellipse(300, 478, 105, 88, CREAM)                                     # cream cheeks
    c.ellipse(470, 478, 105, 88, CREAM)
    c.ellipse(385, 512, 92, 74, CREAM)                                      # muzzle
    c.ellipse(300, 318, 30, 17, CREAM, 1.0, -0.35)                          # brow spots
    c.ellipse(470, 318, 30, 17, CREAM, 1.0, 0.35)
    for ex in (302, 468):                                                   # focused eyes, down-right
        c.ellipse(ex, 392, 40, 46, (255, 255, 255))
        c.ellipse(ex + 15, 408, 24, 30, (52, 32, 22))
        c.ellipse(ex + 7, 392, 9, 11, (255, 255, 255))
        c.ring(ex, 392, 40, 46, 5, INK)
        c.capsule(ex - 42, 338, ex + 38, 352, 10, INK)                      # determined brows
    c.ellipse(402, 492, 34, 25, (40, 28, 26))                               # nose, aimed at cup
    c.ellipse(390, 483, 11, 8, (255, 255, 255), 0.75)
    c.capsule(402, 516, 402, 536, 6, INK)
    c.ring(378, 532, 26, 20, 6, INK, 1.0, 0.1 * math.pi, 0.95 * math.pi)
    c.ellipse(428, 552, 20, 30, (244, 140, 150), 1.0, 0.35)                 # tongue tip: concentration!
    c.capsule(428, 532, 436, 566, 4, (214, 100, 112))
    c.ellipse(255, 462, 34, 22, (248, 150, 130), 0.65)                      # blush
    c.ellipse(518, 462, 34, 22, (248, 150, 130), 0.65)
    # Barista cap, worn at a jaunty professional angle.
    c.polygon([(252, 268), (292, 168), (486, 150), (532, 252), (470, 292), (310, 300)], TEAL)
    c.polygon([(252, 268), (532, 252), (470, 292), (310, 300)], TEAL_D)
    c.ellipse(560, 268, 78, 24, TEAL_D, 1.0, 0.18)                          # brim
    heart(c, 392, 222, 0.45, CREAM)

    # Counter front.
    c.gradient((150, 96, 58), (112, 68, 40), 905, H)
    c.rect(0, 892, W, 910, (96, 58, 34))
    for x in range(70, W, 130):
        c.rect(x, 925, x + 6, H, (92, 56, 34), 0.55)

    # The cup: big ceramic, foreground right, saucer beneath.
    c.ellipse(745, 930, 238, 40, (70, 40, 26), 0.35)                       # shadow
    c.ellipse(745, 922, 225, 38, (238, 240, 244))
    c.ellipse(745, 916, 225, 38, (255, 255, 255))
    c.ring(958, 800, 62, 78, 20, INK, 1.0, -0.5 * math.pi, 0.5 * math.pi)   # handle
    c.ring(958, 800, 62, 78, 13, (255, 255, 255), 1.0, -0.5 * math.pi, 0.5 * math.pi)
    c.polygon([(545, 700), (945, 700), (905, 905), (590, 905)], INK)
    c.polygon([(556, 708), (934, 708), (897, 894), (598, 894)], (255, 255, 255))
    c.polygon([(556, 708), (640, 708), (660, 894), (598, 894)], (214, 232, 238), 0.8)  # glaze
    heart(c, 745, 815, 0.62, (226, 96, 96))                                 # cup emblem
    # Coffee surface seen from slightly above, heart blooming in cream.
    c.ellipse(745, 708, 196, 58, INK)
    c.ellipse(745, 706, 188, 52, COFFEE)
    c.ellipse(745, 706, 150, 40, COFFEE_D, 0.65)
    heart(c, 745, 700, 0.78, (255, 243, 222))
    c.ring(745, 706, 168, 46, 5, (255, 243, 222), 0.55)
    for x in (640, 850):                                                    # steam
        pts = [(x + 22 * math.sin(t / 40), 655 - t) for t in range(0, 125, 16)]
        c.curve(pts, 7, (255, 255, 255), 0.7)

    # Steel milk pitcher, tilted mid-pour, gripped by the paw.
    c.ring(612, 545, 52, 62, 15, STEEL_D, 1.0, 0.45 * math.pi, 1.45 * math.pi)  # handle
    c.polygon([(618, 470), (792, 512), (748, 660), (612, 622)], INK)
    c.polygon([(628, 482), (780, 520), (742, 646), (622, 612)], STEEL)
    c.polygon([(628, 482), (690, 496), (668, 628), (622, 612)], (255, 255, 255), 0.55)
    c.ellipse(705, 500, 82, 30, STEEL_D, 1.0, 0.24)                         # open top
    c.ellipse(705, 498, 70, 24, (255, 250, 240), 1.0, 0.24)                # milk inside
    c.polygon([(770, 512), (828, 548), (782, 560)], STEEL)                 # spout lip
    c.ellipse(648, 606, 58, 44, INK)                                       # gripping paw
    c.ellipse(648, 602, 51, 38, SHIBA)
    for dx in (-26, 0, 26):
        c.capsule(648 + dx, 578, 648 + dx, 606, 5, INK, 0.55)
    # The pour: one thin, brave, perfectly aimed stream into the heart.
    c.curve([(812, 556), (790, 615), (762, 672)], 9, (255, 250, 240))
    c.curve([(812, 556), (790, 615), (762, 672)], 4, (255, 255, 255))
    c.ellipse(758, 682, 20, 9, (255, 250, 240), 0.9)
    for x, y, r in ((700, 668, 7), (822, 660, 6), (672, 700, 5)):
        c.ellipse(x, y, r, r, (255, 250, 240), 0.9)                        # happy splashes
    return c


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR") or "/output"
    os.makedirs(out, exist_ok=True)
    size = draw().save(os.path.join(out, "entry.png"))
    print(f"entry.png {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
