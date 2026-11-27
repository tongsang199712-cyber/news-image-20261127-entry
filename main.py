#!/usr/bin/env python3
"""THE WORLD TODAY - Friday 27 November 2026.

A one-page newspaper front page summing up the day's world news,
drawn entirely in code with the Python standard library only.
Writes output/entry.png (1024x1024 PNG, deterministic: no time,
no randomness, no network).
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 230)
INK = (26, 26, 26)
NAVY = (20, 38, 78)
NAVY_LT = (43, 94, 167)
RED = (179, 38, 30)
GOLD = (217, 164, 65)
TEAL = (31, 122, 107)
SKY = (191, 224, 238)
SKY_DK = (140, 190, 215)
GREY = (107, 107, 107)
WHITE = (255, 255, 255)
CREAM = (232, 222, 196)
ORANGE = (232, 120, 30)
YELLOW = (244, 196, 66)
GREEN = (46, 125, 60)
DARK = (32, 32, 38)
SEA = (46, 110, 158)
SEA_DK = (28, 78, 122)
SMOKE = (150, 150, 150)

# ------------------------------------------------- 5x7 bitmap font ('#'=on)
# Each glyph is 7 rows of 5 characters. Lowercase included.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00000", "00110", "00010", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    'q': ("00000", "01111", "10001", "10001", "01111", "00001", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "00100", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
}

# ------------------------------------------------------------- canvas
BUF = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        BUF[i], BUF[i + 1], BUF[i + 2] = c


def rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            BUF[i], BUF[i + 1], BUF[i + 2] = c


def hline(x, y, w, c):
    rect(x, y, w, 1, c)


def vline(x, y, h, c):
    rect(x, y, 1, h, c)


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                px(xx, yy, c)


def ring(cx, cy, r_out, r_in, c):
    for yy in range(cy - r_out, cy + r_out + 1):
        for xx in range(cx - r_out, cx + r_out + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if r_in * r_in <= d <= r_out * r_out:
                px(xx, yy, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(cy - ry, cy + ry + 1):
        for xx in range(cx - rx, cx + rx + 1):
            if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                px(xx, yy, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def thick_line(x0, y0, x1, y1, t, c):
    for k in range(-(t // 2), t // 2 + 1):
        line(x0 + k, y0, x1 + k, y1, c)


def poly(points, c):
    """Scanline fill of a simple polygon."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                px(x, y, c)


def star(cx, cy, r, c):
    """Small 5-point star via two overlapping polygons (simple diamond+)."""
    poly([(cx, cy - r), (cx + r // 3, cy - r // 3), (cx + r, cy),
          (cx + r // 3, cy + r // 3), (cx, cy + r), (cx - r // 3, cy + r // 3),
          (cx - r, cy), (cx - r // 3, cy - r // 3)], c)


# -------------------------------------------------------------- text
def char_w(scale):
    return 6 * scale


def text_w(s, scale):
    return len(s) * char_w(scale) - scale


def draw_char(x, y, ch, scale, c):
    g = FONT.get(ch)
    if g is None:
        return
    for r in range(7):
        row = g[r]
        for col in range(5):
            if row[col] == '1':
                rect(x + col * scale, y + r * scale, scale, scale, c)


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s:
        draw_char(cx, y, ch, scale, c)
        cx += char_w(scale)
    return cx


def draw_text_right(x_right, y, s, scale, c):
    draw_text(x_right - text_w(s, scale), y, s, scale, c)


def draw_text_center(x_mid, y, s, scale, c):
    draw_text(x_mid - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, max_w, scale):
    """Greedy word wrap; returns list of lines."""
    words = s.split(' ')
    lines = []
    cur = ''
    for wd in words:
        trial = wd if not cur else cur + ' ' + wd
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, scale, c, max_w, leading=None):
    if leading is None:
        leading = 7 * scale + 3
    yy = y
    for ln in wrap(s, max_w, scale):
        draw_text(x, yy, ln, scale, c)
        yy += leading
    return yy

# ------------------------------------------------------------ scenes
# Each scene draws a flat illustration inside panel (x, y, w, h).


def scene_storm(x, y, w, h):
    rect(x, y, w, h, SKY)
    # sun peeking behind cloud, top left
    circle(x + 34, y + 30, 16, YELLOW)
    # big parade balloon: red ellipse with gold band, basket below
    bx, by = x + w // 2 - 10, y + 78
    ellipse(bx, by, 74, 56, RED)
    ellipse(bx, by, 74, 56, RED)
    # gold vertical stripe (clipped by drawing a narrower ellipse)
    ellipse(bx, by, 26, 56, GOLD)
    ellipse(bx, by, 26, 56, GOLD)
    # balloon face: two eyes
    circle(bx - 24, by - 12, 6, WHITE)
    circle(bx + 24, by - 12, 6, WHITE)
    circle(bx - 24, by - 12, 3, INK)
    circle(bx + 24, by - 12, 3, INK)
    # ropes to basket
    line(bx - 34, by + 48, bx - 14, by + 84, INK)
    line(bx + 34, by + 48, bx + 14, by + 84, INK)
    rect(bx - 16, by + 84, 32, 22, (139, 90, 43))
    rect(bx - 16, by + 84, 32, 4, (110, 70, 30))
    # dark rain cloud top right
    cx, cy = x + w - 52, y + 34
    circle(cx - 26, cy, 20, (90, 98, 110))
    circle(cx, cy - 10, 24, (90, 98, 110))
    circle(cx + 26, cy, 20, (90, 98, 110))
    rect(cx - 46, cy - 2, 92, 18, (90, 98, 110))
    # rain drops
    for i, dx in enumerate((-30, -10, 10, 30)):
        line(cx + dx, cy + 22, cx + dx - 8, cy + 40, NAVY_LT)
        line(cx + dx, cy + 46, cx + dx - 8, cy + 64, NAVY_LT)
    # wind swirls bottom left
    for yy, ln in ((y + h - 46, 52), (y + h - 28, 70)):
        thick_line(x + 14, yy, x + 14 + ln, yy, 3, WHITE)
        line(x + 14 + ln, yy, x + 14 + ln - 12, yy - 8, WHITE)
    # ground
    rect(x, y + h - 12, w, 12, (110, 160, 110))
    # "100" badge on balloon (dark on gold for contrast)
    draw_text(bx - 18, by - 2, "100", 2, NAVY)


def scene_refinery(x, y, w, h):
    rect(x, y, w, h, (246, 222, 178))
    # ground
    rect(x, y + h - 22, w, 22, (120, 110, 95))
    # towers
    rect(x + 14, y + 48, 22, h - 70, (140, 140, 140))
    rect(x + 14, y + 40, 22, 8, (110, 110, 110))
    rect(x + 44, y + 62, 18, h - 84, (160, 160, 160))
    rect(x + 44, y + 54, 18, 8, (130, 130, 130))
    # tank
    ellipse(x + 84, y + h - 30, 26, 12, (180, 180, 180))
    rect(x + 58, y + h - 42, 52, 14, (180, 180, 180))
    # flame
    poly([(x + 84, y + 18), (x + 66, y + 52), (x + 76, y + 52),
          (x + 84, y + 38), (x + 92, y + 52), (x + 102, y + 52)], ORANGE)
    poly([(x + 84, y + 34), (x + 74, y + 54), (x + 94, y + 54)], YELLOW)
    # smoke
    circle(x + 84, y + 12, 9, SMOKE)
    circle(x + 96, y + 4, 7, SMOKE)
    # warning stripe
    for i in range(4):
        rect(x + 8 + i * 26, y + h - 8, 13, 6, GOLD if i % 2 == 0 else INK)


def scene_tanker_fire(x, y, w, h):
    rect(x, y, w, h, (250, 226, 200))
    # road
    rect(x, y + h - 34, w, 34, (90, 90, 95))
    rect(x, y + h - 18, w, 3, WHITE)
    # overturned tanker: tilted cylinder
    poly([(x + 18, y + h - 52), (x + 88, y + h - 66), (x + 96, y + h - 48),
          (x + 26, y + h - 34)], (200, 200, 200))
    poly([(x + 88, y + h - 66), (x + 96, y + h - 48), (x + 100, y + h - 40),
          (x + 92, y + h - 58)], (170, 170, 170))
    circle(x + 30, y + h - 40, 7, INK)
    circle(x + 78, y + h - 48, 7, INK)
    # flame above tanker
    poly([(x + 52, y + 22), (x + 38, y + 52), (x + 48, y + 52),
          (x + 56, y + 40), (x + 64, y + 52), (x + 74, y + 52)], ORANGE)
    poly([(x + 56, y + 36), (x + 48, y + 54), (x + 66, y + 54)], YELLOW)
    # smoke column
    circle(x + 56, y + 12, 8, SMOKE)
    circle(x + 66, y + 4, 6, SMOKE)
    # city blocks behind
    rect(x + w - 34, y + 30, 14, 40, (170, 160, 140))
    rect(x + w - 52, y + 44, 12, 26, (180, 172, 150))


def scene_eu(x, y, w, h):
    rect(x, y, w, h, NAVY)
    # ring of 12 gold stars
    cx, cy, r = x + w // 2, y + 40, 26
    for k in range(12):
        a = math.pi * 2 * k / 12 - math.pi / 2
        star(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), 5, GOLD)
    # building below
    rect(x + 18, y + h - 34, w - 36, 22, (200, 200, 205))
    for i in range(5):
        rect(x + 24 + i * 14, y + h - 30, 8, 8, NAVY_LT)
    rect(x + 18, y + h - 38, w - 36, 4, GOLD)
    # EU label inside the star ring
    draw_text(cx - 12, y + 33, "EU", 2, WHITE)


def scene_gaza(x, y, w, h):
    rect(x, y, w, h, SKY)
    # sun
    circle(x + w - 26, y + 22, 12, YELLOW)
    # dove: body, wing, head
    ellipse(x + 52, y + 52, 26, 14, WHITE)
    poly([(x + 34, y + 48), (x + 58, y + 34), (x + 66, y + 50)], WHITE)
    circle(x + 76, y + 42, 9, WHITE)
    poly([(x + 82, y + 40), (x + 90, y + 44), (x + 82, y + 46)], ORANGE)
    circle(x + 78, y + 40, 2, INK)
    # olive branch
    line(x + 20, y + 84, x + 92, y + 72, GREEN)
    for i, lx in enumerate((30, 46, 62, 78)):
        ellipse(x + lx, y + 82 - i, 8, 4, GREEN)
    # rubble at bottom
    rect(x, y + h - 18, w, 18, (150, 140, 125))
    rect(x + 12, y + h - 26, 18, 8, (130, 120, 105))
    rect(x + 66, y + h - 24, 14, 6, (130, 120, 105))


def scene_missile(x, y, w, h):
    rect(x, y, w, h, (24, 28, 48))
    # stars
    for sx, sy in ((14, 12), (40, 26), (96, 10), (104, 40), (70, 18), (22, 52)):
        circle(x + sx, y + sy, 2, WHITE)
    # rocket
    rx = x + w // 2
    poly([(rx, y + 16), (rx - 10, y + 38), (rx + 10, y + 38)], RED)
    rect(rx - 10, y + 38, 20, 34, WHITE)
    rect(rx - 10, y + 56, 20, 4, NAVY_LT)
    poly([(rx - 10, y + 72), (rx - 20, y + 86), (rx - 10, y + 82)], RED)
    poly([(rx + 10, y + 72), (rx + 20, y + 86), (rx + 10, y + 82)], RED)
    # flame
    poly([(rx - 7, y + 86), (rx, y + 108), (rx + 7, y + 86)], ORANGE)
    poly([(rx - 4, y + 86), (rx, y + 100), (rx + 4, y + 86)], YELLOW)
    # smoke puffs
    circle(rx - 18, y + h - 14, 9, SMOKE)
    circle(rx + 16, y + h - 10, 8, SMOKE)
    circle(rx, y + h - 16, 10, (180, 180, 180))


def scene_tariffs(x, y, w, h):
    rect(x, y, w, h, (232, 240, 244))
    # containers stacked
    rect(x + 16, y + 62, 34, 18, RED)
    rect(x + 54, y + 62, 34, 18, NAVY_LT)
    rect(x + 16, y + 42, 34, 18, GOLD)
    rect(x + 54, y + 42, 34, 18, TEAL)
    # ship hull
    poly([(x + 8, y + 82), (x + w - 8, y + 82), (x + w - 20, y + h - 8),
          (x + 20, y + h - 8)], DARK)
    rect(x + 8, y + 82, w - 16, 4, RED)
    # big percent sign
    draw_text(x + w - 52, y + 16, "%", 4, GOLD)
    # arrow up
    line(x + 14, y + 30, x + 14, y + 8, RED)
    poly([(x + 14, y + 4), (x + 8, y + 14), (x + 20, y + 14)], RED)


def scene_oilspill(x, y, w, h):
    rect(x, y, w, h, SEA)
    # waves
    for yy in (y + 30, y + 52):
        for wx in range(x + 6, x + w - 6, 22):
            line(wx, yy, wx + 11, yy - 6, WHITE)
            line(wx + 11, yy - 6, wx + 22, yy, WHITE)
    # capsized tanker, tilted
    poly([(x + 30, y + 66), (x + 92, y + 58), (x + 96, y + 76),
          (x + 34, y + 84)], (60, 60, 66))
    rect(x + 34, y + 62, 58, 5, RED)
    # oil slick
    ellipse(x + 64, y + h - 14, 46, 8, (20, 20, 26))
    ellipse(x + 64, y + h - 14, 30, 5, (40, 40, 48))
    # lifebuoy
    ring(x + w - 24, y + 22, 13, 7, WHITE)
    rect(x + w - 37, y + 15, 6, 14, RED)
    rect(x + w - 17, y + 15, 6, 14, RED)

# ------------------------------------------------------------ content
LEAD_KICKER = "UNITED STATES - WEATHER"
LEAD_HEAD = ["STORM STOPS", "THE PARADE"]
LEAD_SUB = ("Macy's Thanksgiving parade postponed to Saturday - "
            "first weather delay in 100 years")
LEAD_BODY = ("A nor'easter lashed the East Coast with 60 mph gusts, "
             "cutting power to 500,000 homes and grounding hundreds of "
             "flights as 80 million Americans travelled for Thanksgiving.")

CARDS = [
    ("BANGKOK REFINERY BLAST",
     "Explosion and fire at the Bangchak refinery injures nine, four "
     "seriously. All units shut down.",
     scene_refinery, (214, 96, 44)),
    ("CAIRO TANKER FIRE KILLS 31",
     "A fuel tanker overturned and caught fire on Cairo's Ring Road. "
     "At least 31 dead, 21 hurt; driver held.",
     scene_tanker_fire, (179, 38, 30)),
    ("EU LEADERS WEIGH HUGE BUDGET",
     "Leaders debate a near 1.6 trillion euro budget for 2028-2034 "
     "and fresh funding for Ukraine.",
     scene_eu, (20, 38, 78)),
    ("GAZA STRIKES TEST CEASEFIRE",
     "Fresh Israeli strikes kill three in Gaza City, raising fears "
     "the fragile ceasefire may unravel.",
     scene_gaza, (31, 122, 107)),
    ("KIM VOWS MORE NUCLEAR ARMS",
     "Kim Jong Un brushes off Trump's outreach and pledges to build "
     "more nuclear weapons.",
     scene_missile, (24, 28, 48)),
    ("TRUMP SETS NEW TARIFF DATES",
     "Trump confirms a timetable for new tariffs on China, India and "
     "the EU. Partners hit back.",
     scene_tariffs, (179, 38, 30)),
]

WIDE_CARD = ("OIL SPILL OFF IBIZA",
             "A diesel tanker capsized off Ibiza, killing one. Spain races "
             "to stop the slick spreading.",
             scene_oilspill)

TICKER = [
    "KUWAIT: Drone attack blamed on Iran kills two Italians; flights diverted",
    "UK: Net migration falls to near 30-year low, outside the pandemic years",
    "HONG KONG: City marks one year since the deadly tower-block fire",
]

# ------------------------------------------------------------ layout
def card(x, y, w, h, title, body, scene, accent):
    rect(x, y, w, h, WHITE)
    rect(x, y, w, 4, accent)
    # thin border
    rect(x, y, w, 1, INK)
    rect(x, y + h - 1, w, 1, INK)
    rect(x, y, 1, h, INK)
    rect(x + w - 1, y, 1, h, INK)
    # illustration panel, left
    iw = 118
    scene(x + 1, y + 5, iw - 1, h - 6)
    rect(x + iw, y, 1, h, CREAM)
    tx = x + iw + 12
    tw = w - iw - 24
    yy = para(tx, y + 14, title, 2, NAVY, tw)
    para(tx, yy + 6, body, 2, INK, tw)


def wide_card(x, y, w, h, title, body, scene):
    rect(x, y, w, h, WHITE)
    rect(x, y, w, 4, SEA_DK)
    rect(x, y, w, 1, INK)
    rect(x, y + h - 1, w, 1, INK)
    rect(x, y, 1, h, INK)
    rect(x + w - 1, y, 1, h, INK)
    iw = 200
    scene(x + 1, y + 5, iw - 1, h - 6)
    rect(x + iw, y, 1, h, CREAM)
    tx = x + iw + 14
    tw = w - iw - 28
    draw_text(tx, y + 18, title, 2, NAVY)
    para(tx, y + 48, body, 2, INK, tw)


def build():
    rect(0, 0, W, H, PAPER)
    # ---- masthead
    rect(0, 0, W, 112, NAVY)
    rect(0, 112, W, 4, GOLD)
    draw_text(24, 20, "THE WORLD TODAY", 6, WHITE)
    draw_text(24, 74, "FRIDAY 27 NOVEMBER 2026", 2, GOLD)
    draw_text_right(1000, 26, "ONE DAY,", 2, WHITE)
    draw_text_right(1000, 48, "ONE PAGE", 2, WHITE)
    draw_text_right(1000, 74, "8 STORIES - 5 REGIONS", 2, (180, 195, 220))
    # ---- lead story
    lx, ly, lw, lh = 24, 124, 976, 272
    rect(lx, ly, lw, lh, WHITE)
    rect(lx, ly, lw, 1, INK)
    rect(lx, ly + lh - 1, lw, 1, INK)
    rect(lx, ly, 1, lh, INK)
    rect(lx + lw - 1, ly, 1, lh, INK)
    rect(lx, ly, lw, 4, RED)
    draw_text(lx + 16, ly + 16, LEAD_KICKER, 2, RED)
    yy = ly + 42
    for ln in LEAD_HEAD:
        draw_text(lx + 16, yy, ln, 5, NAVY)
        yy += 39
    yy += 6
    yy = para(lx + 16, yy, LEAD_SUB, 2, INK, 600)
    para(lx + 16, yy + 8, LEAD_BODY, 2, (60, 60, 60), 600)
    # lead illustration, right
    scene_storm(lx + lw - 312, ly + 12, 296, lh - 24)
    # ---- story cards: 2 columns x 3 rows + 1 wide row
    xs = (24, 520)
    ys = (404, 538, 672)
    for i, (title, body, scene, accent) in enumerate(CARDS):
        cx = xs[i % 2]
        cy = ys[i // 2]
        card(cx, cy, 480, 126, title, body, scene, accent)
    title, body, scene = WIDE_CARD
    wide_card(24, 806, 976, 126, title, body, scene)
    # ---- ticker
    ty = 940
    rect(0, ty, W, 76, NAVY)
    rect(0, ty, W, 3, GOLD)
    yy = ty + 10
    for brief in TICKER:
        rect(24, yy + 5, 8, 8, GOLD)
        draw_text(40, yy, brief, 2, WHITE)
        yy += 22


# ------------------------------------------------------------ PNG out
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += BUF[yy * W * 3:(yy + 1) * W * 3]
    png = sig + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    build()
    path = os.path.join(outdir, "entry.png")
    n = write_png(path)
    print("wrote %s (%d bytes)" % (path, n))


if __name__ == "__main__":
    main()
