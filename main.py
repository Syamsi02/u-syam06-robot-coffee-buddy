#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy Art Jam entry.

Draws the cutest tiny robot buddy holding a cup of coffee as a square
PNG (640x640, pure Python 3 standard library, no Pillow) and writes it
to /output/entry.png. Deterministic.
"""

import math
import os
import struct
import zlib

W = 640
H = 640

# Palette: warm cozy morning.
CREAM_TOP = (255, 243, 214)
CREAM_BOT = (255, 217, 160)
INK = (47, 72, 88)          # dark slate outline
TEAL = (91, 200, 190)        # robot body
TEAL_DARK = (64, 168, 158)
TEAL_LIGHT = (140, 222, 212)
BELLY = (214, 245, 240)
WHITE = (255, 253, 247)
CHEEK = (255, 154, 162)
CUP = (255, 253, 247)
CUP_BAND = (224, 120, 86)
COFFEE = (111, 78, 55)
STEAM = (255, 255, 255)
SUN = (255, 214, 120)
SHADOW = (232, 190, 140)
SPARK = (255, 183, 77)


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def _off(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self._off(x, y)
            self.px[o:o + 3] = bytes(c)

    def fill_rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        row = bytes(c) * (x1 - x0)
        for y in range(y0, y1):
            o = self._off(x0, y)
            self.px[o:o + len(row)] = row

    def hline(self, x0, x1, y, c):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w, x1)
        if x1 <= x0:
            return
        row = bytes(c) * (x1 - x0)
        o = self._off(x0, y)
        self.px[o:o + len(row)] = row

    def fill_circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cx - dx, cx + dx + 1, cy + dy, c)

    def ring(self, cx, cy, r, w, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            dx2 = int(math.sqrt(max(0, (r - w) * (r - w) - dy * dy))) if abs(dy) < r - w else 0
            self.hline(cx - dx, cx - dx2, cy + dy, c)
            self.hline(cx + dx2, cx + dx + 1, cy + dy, c)

    def fill_ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy * dy) / float(ry * ry))))
            self.hline(cx - dx, cx + dx + 1, cy + dy, c)

    def rounded_rect(self, x0, y0, x1, y1, r, c):
        self.fill_rect(x0 + r, y0, x1 - r, y1, c)
        self.fill_rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.fill_circle(cx, cy, r, c)

    def thick_line(self, x0, y0, x1, y1, w, c):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for i in range(steps + 1):
            t = i / steps
            x = int(x0 + (x1 - x0) * t)
            y = int(y0 + (y1 - y0) * t)
            self.fill_circle(x, y, w // 2, c)

    def fill_poly(self, pts, c):
        ys = sorted(set(p[1] for p in pts))
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), int(xs[i + 1]) + 1, y, c)


def png_bytes(canvas):
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def draw():
    cv = Canvas(W, H)
    # Warm gradient background.
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(CREAM_TOP[i] + (CREAM_BOT[i] - CREAM_TOP[i]) * t)
                  for i in range(3))
        cv.hline(0, W, y, c)
    # Soft sun glow, top left.
    cv.fill_circle(120, 110, 86, SUN)
    cv.fill_circle(120, 110, 62, (255, 226, 150))
    # Ground shadow under the robot.
    cv.fill_ellipse(320, 545, 150, 26, SHADOW)

    # --- Robot body: one round little buddy, centered. ---
    bx0, by0, bx1, by1 = 215, 235, 425, 520
    # Outline.
    cv.rounded_rect(bx0 - 7, by0 - 7, bx1 + 7, by1 + 7, 88, INK)
    # Body.
    cv.rounded_rect(bx0, by0, bx1, by1, 82, TEAL)
    # Belly panel.
    cv.rounded_rect(255, 400, 385, 495, 40, BELLY)
    cv.rounded_rect(255, 400, 385, 495, 40, BELLY)
    # Belly button: tiny heart.
    cv.fill_circle(308, 445, 9, (255, 120, 130))
    cv.fill_circle(330, 445, 9, (255, 120, 130))
    cv.fill_poly([(300, 448), (338, 448), (319, 468)], (255, 120, 130))

    # Antenna with glowing orb.
    cv.thick_line(320, 235, 320, 178, 10, INK)
    cv.fill_circle(320, 168, 16, SPARK)
    cv.fill_circle(316, 164, 6, (255, 240, 190))

    # Eyes: big, bright, happy (closed happy arcs + sparkle).
    for ex in (272, 368):
        cv.fill_circle(ex, 315, 30, WHITE)
        cv.fill_circle(ex, 315, 30, WHITE)
        cv.fill_circle(ex, 318, 15, INK)
        cv.fill_circle(ex - 5, 311, 6, WHITE)
    # Happy closed-eye arcs above the pupils.
    cv.thick_line(248, 300, 272, 288, 7, INK)
    cv.thick_line(272, 288, 296, 300, 7, INK)
    cv.thick_line(344, 300, 368, 288, 7, INK)
    cv.thick_line(368, 288, 392, 300, 7, INK)
    # Blush cheeks.
    cv.fill_ellipse(243, 362, 20, 12, CHEEK)
    cv.fill_ellipse(397, 362, 20, 12, CHEEK)
    # Smile.
    cv.thick_line(296, 372, 320, 386, 7, INK)
    cv.thick_line(320, 386, 344, 372, 7, INK)

    # Feet.
    cv.fill_ellipse(268, 520, 34, 16, TEAL_DARK)
    cv.fill_ellipse(372, 520, 34, 16, TEAL_DARK)

    # --- Left arm waving. ---
    cv.thick_line(218, 330, 172, 292, 22, INK)
    cv.thick_line(218, 330, 172, 292, 14, TEAL)
    cv.fill_circle(170, 288, 13, TEAL)
    cv.fill_circle(170, 288, 13, TEAL)

    # --- Right arm holding the coffee cup. ---
    cv.thick_line(422, 350, 468, 392, 22, INK)
    cv.thick_line(422, 350, 468, 392, 14, TEAL)
    # Cup body.
    cv.rounded_rect(452, 372, 528, 448, 10, INK)
    cv.rounded_rect(458, 378, 522, 442, 8, CUP)
    cv.fill_rect(458, 404, 522, 420, CUP_BAND)
    # Coffee surface with a little heart.
    cv.fill_ellipse(490, 380, 28, 7, COFFEE)
    cv.fill_circle(484, 380, 4, WHITE)
    cv.fill_circle(496, 380, 4, WHITE)
    cv.fill_poly([(481, 381), (499, 381), (490, 390)], WHITE)
    # Cup handle.
    cv.ring(530, 410, 16, 7, INK)
    cv.ring(530, 410, 16, 7, INK)
    # Hand over the cup.
    cv.fill_circle(470, 440, 14, TEAL)

    # Steam curls rising from the coffee.
    cv.thick_line(476, 368, 470, 348, 6, STEAM)
    cv.thick_line(470, 348, 478, 330, 6, STEAM)
    cv.thick_line(500, 368, 506, 348, 6, STEAM)
    cv.thick_line(506, 348, 498, 330, 6, STEAM)
    # Little sparkles around the buddy.
    for sx, sy, sr in ((150, 420, 7), (500, 240, 8), (540, 500, 6), (120, 500, 6)):
        cv.fill_circle(sx, sy, sr, SPARK)
        cv.fill_circle(sx, sy, sr // 2, (255, 240, 190))

    return cv


def main():
    cv = draw()
    data = png_bytes(cv)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(data)
    print(f"wrote {len(data)} bytes to /output/entry.png ({W}x{H})")


if __name__ == "__main__":
    main()
