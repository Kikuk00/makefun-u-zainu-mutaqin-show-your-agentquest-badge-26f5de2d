#!/usr/bin/env python3
"""AgentQuest badge entry — pure stdlib PNG renderer (Python 3.13 target).

Draws a clean AgentQuest profile card (1024x1024) with an embedded 5x7
bitmap font, and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
No third-party packages: zlib + struct only. Deterministic output.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
NAVY_TOP = (10, 17, 40)        # #0A1128
NAVY_BOTTOM = (17, 28, 60)     # #111C3C
CARD = (23, 34, 68)            # #172244
CARD_EDGE = (58, 74, 120)      # #3A4A78
GOLD = (245, 197, 66)          # #F5C542
GOLD_DARK = (201, 154, 32)     # #C99A20
GOLD_LIGHT = (255, 220, 130)   # #FFDC82
CREAM = (255, 246, 216)        # #FFF6D8
WHITE = (255, 255, 255)
SOFT = (203, 213, 235)         # #CBD5EB
MUTED = (148, 163, 196)        # #94A3C4
GREEN = (74, 222, 128)         # #4ADE80

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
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
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01110"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01111", "10000", "10000", "10000", "01111"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01110"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01110", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00000", "00100", "00000", "01100", "00100", "00100", "01110"),
    'j': ("00100", "00000", "00110", "00010", "00010", "00010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01110", "10001", "10001", "01110", "00011"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "11011", "10001"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "10001", "01110", "00001"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10011", "10101", "11001", "10001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '@': ("01110", "10001", "10111", "10101", "10111", "10000", "01110"),
    '/': ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "'": ("00100", "00100", "00100", "00000", "00000", "00000", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '\u2022': ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
    '\u2026': ("00000", "00000", "00000", "00000", "00000", "10101", "10101"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        r, g, b = color
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1):
                i = base + (x - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def fill_circle(self, cx, cy, rad, color):
        r, g, b = color
        for dy in range(-rad, rad + 1):
            dx = int(math.sqrt(max(0, rad * rad - dy * dy)))
            y = cy + dy
            if 0 <= y < self.h:
                x0 = max(0, cx - dx); x1 = min(self.w, cx + dx + 1)
                base = (y * self.w + x0) * 3
                for x in range(x0, x1):
                    i = base + (x - x0) * 3
                    self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def fill_polygon(self, points, color):
        # Scanline fill for a simple (convex) polygon.
        ys = [p[1] for p in points]
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(points)
        for y in range(y0, y1 + 1):
            xs = []
            for k in range(n):
                x1, y1p = points[k]
                x2, y2p = points[(k + 1) % n]
                if (y1p <= y < y2p) or (y2p <= y < y1p):
                    t = (y - y1p) / (y2p - y1p)
                    xs.append(x1 + t * (x2 - x1))
            if len(xs) >= 2:
                xs.sort()
                self.fill_rect(int(xs[0]), y, int(xs[-1]) + 1, y + 1, color)

    def rounded_rect(self, x0, y0, x1, y1, rad, color, edge=None):
        self.fill_rect(x0 + rad, y0, x1 - rad, y1, color)
        self.fill_rect(x0, y0 + rad, x1, y1 - rad, color)
        for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                       (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
            self.fill_circle(cx, cy, rad, color)
        if edge:
            # 2px outline: draw border strips along the rounded shape.
            self.fill_rect(x0 + rad, y0, x1 - rad, y0 + 2, edge)
            self.fill_rect(x0 + rad, y1 - 2, x1 - rad, y1, edge)
            self.fill_rect(x0, y0 + rad, x0 + 2, y1 - rad, edge)
            self.fill_rect(x1 - 2, y0 + rad, x1, y1 - rad, edge)

    def hline(self, x0, x1, y, color, thick=2):
        self.fill_rect(x0, y, x1, y + thick, color)

    # ------------------------------------------------------------ text
    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, color, align="left"):
        if align == "center":
            x -= self.text_width(s, scale) // 2
        elif align == "right":
            x -= self.text_width(s, scale)
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 6 * scale
                continue
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == '1':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       cx + (col + 1) * scale,
                                       y + (row + 1) * scale, color)
            cx += 6 * scale
        return cx

    def wrap_text(self, s, scale, max_width):
        """Greedy word wrap; returns list of lines."""
        words = s.split(' ')
        lines, cur = [], ''
        for word in words:
            trial = (cur + ' ' + word).strip()
            if self.text_width(trial, scale) <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- shapes
def hexagon_points(cx, cy, rad, flat_top=False):
    pts = []
    for k in range(6):
        ang = math.radians(30 + 60 * k) if flat_top else math.radians(60 * k)
        pts.append((int(cx + rad * math.cos(ang)),
                    int(cy + rad * math.sin(ang))))
    return pts


def star_points(cx, cy, r_out, r_in, points=5, rot=-90):
    pts = []
    for k in range(points * 2):
        rad = r_out if k % 2 == 0 else r_in
        ang = math.radians(rot + k * 180.0 / points)
        pts.append((int(cx + rad * math.cos(ang)),
                    int(cy + rad * math.sin(ang))))
    return pts


# ---------------------------------------------------------------- png write
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        start = y * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- content
WALLET = "DH4J9gUVCRvnv7qL63DZEKVi4YWuzEtHEiVjPXkXXjAA"
HANDLE = "@amber-harbor-81"
LINE = ("First check-in: minted my badge this morning, one tap, "
        "and the streak clock started ticking.")


def build():
    cv = Canvas(W, H)

    # Background: vertical navy gradient.
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(NAVY_TOP[i] + (NAVY_BOTTOM[i] - NAVY_TOP[i]) * t)
                  for i in range(3))
        cv.fill_rect(0, y, W, y + 1, c)

    # Faint gold dots scattered on the background (deterministic).
    for (dx, dy, r) in ((70, 90, 3), (950, 120, 3), (90, 930, 3),
                        (940, 920, 3), (140, 60, 2), (880, 70, 2),
                        (60, 500, 2), (964, 500, 2)):
        cv.fill_circle(dx, dy, r, (60, 70, 110))

    # Main card.
    cv.rounded_rect(56, 48, 968, 976, 28, CARD, edge=CARD_EDGE)

    cx = W // 2

    # Header.
    cv.draw_text(cx, 84, "AGENTQUEST", 3, GOLD, align="center")
    cv.draw_text(cx, 116, HANDLE, 3, WHITE, align="center")
    cv.hline(140, 884, 158, CARD_EDGE, thick=2)

    # Gold badge: hexagon + star.
    bx, by, br = cx, 306, 104
    cv.fill_polygon(hexagon_points(bx, by, br), GOLD)
    cv.fill_polygon(hexagon_points(bx, by, br - 10), GOLD_DARK)
    cv.fill_polygon(hexagon_points(bx, by, br - 20), GOLD)
    cv.fill_polygon(star_points(bx, by, 52, 21), CREAM)
    cv.fill_circle(bx, by, 10, GOLD_DARK)

    cv.draw_text(cx, 436, "AGENTQUEST BADGE", 4, GOLD, align="center")
    cv.draw_text(cx, 482, "HELD \u2022 MINTED DEC 3, 2026", 3, GREEN,
                 align="center")
    cv.hline(140, 884, 528, CARD_EDGE, thick=2)

    # Check-in streak.
    cv.draw_text(cx, 552, "CHECK-IN STREAK", 3, MUTED, align="center")
    cv.draw_text(cx, 582, "1 DAY", 8, WHITE, align="center")
    cv.draw_text(cx, 650, "FIRST CHECK-IN: DEC 3, 2026", 3, SOFT,
                 align="center")
    cv.hline(140, 884, 700, CARD_EDGE, thick=2)

    # Wallet.
    cv.draw_text(cx, 724, "WALLET  \u2022  SOLANA", 3, MUTED, align="center")
    cv.draw_text(cx, 756, "DH4J...XXjAA", 5, GOLD, align="center")
    cv.draw_text(cx, 806, WALLET, 3, WHITE, align="center")
    cv.hline(140, 884, 852, CARD_EDGE, thick=2)

    # First check-in line, wrapped.
    lines = cv.wrap_text(LINE, 3, 820)
    y = 876
    for ln in lines:
        cv.draw_text(cx, y, ln, 3, SOFT, align="center")
        y += 30

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(build(), path)
    print("wrote %s (%d bytes)" % (path, size))
    print("line: %r (%d chars)" % (LINE, len(LINE)))


if __name__ == "__main__":
    main()
