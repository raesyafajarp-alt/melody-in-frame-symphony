#!/usr/bin/env python3
"""Melody in Frame: Show Your SYMPHONY Prelude Notes.

Renders one 1024x1024 PNG of a neatly framed "Your Melody" card for the
SYMPHONY Prelude competition: eight notes on a five-line staff plus the
entrant's Melody No. (No. 042).

Standard library only (zlib + struct for a hand-written PNG encoder).
No Pillow, no network, no external files. Deterministic output.

Usage: python3 main.py
Writes entry.png to $MAKEFUN_OUTPUT_DIR (when set), /output/entry.png,
and out/entry.png (relative to the working directory).
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- canvas
W, H = 1024, 1024

BG_TOP = (13, 27, 43)      # deep navy
BG_BOTTOM = (19, 42, 68)   # slightly lighter navy
PANEL = (22, 44, 66)       # card panel
PANEL_EDGE = (38, 68, 96)
GOLD = (217, 164, 65)
GOLD_LIGHT = (232, 194, 104)
WHITE = (245, 247, 250)
SOFT = (143, 163, 184)     # muted blue-grey for staff lines / small text
STAFF = (160, 178, 198)
TILE_A = (28, 54, 82)
TILE_B = (33, 62, 94)
NOTE = (255, 255, 255)

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, x0); y0 = max(0, y0)
    x1 = min(W, x1); y1 = min(H, y1)
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def hline(x0, x1, y, c, t=1):
    for dy in range(t):
        for x in range(x0, x1 + 1):
            px(x, y + dy, c)


def vline(x, y0, y1, c, t=1):
    for dx in range(t):
        for y in range(y0, y1 + 1):
            px(x + dx, y, c)


def fill_ellipse(cx, cy, rx, ry, c, rot_deg=0):
    """Filled ellipse, optionally rotated (degrees, clockwise positive)."""
    import math
    th = math.radians(rot_deg)
    co, si = math.cos(th), math.sin(th)
    for dy in range(-ry - 2, ry + 3):
        for dx in range(-rx - 2, rx + 3):
            # inverse-rotate the offset, then test the ellipse equation
            ox = dx * co + dy * si
            oy = -dx * si + dy * co
            if (ox * ox) / (rx * rx) + (oy * oy) / (ry * ry) <= 1.0:
                px(cx + dx, cy + dy, c)


def fill_round_rect(x0, y0, x1, y1, r, c):
    fill_rect(x0 + r, y0, x1 - r, y1, c)
    fill_rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        fill_ellipse(cx, cy, r, r, c)


def stroke_round_rect(x0, y0, x1, y1, r, c, t=2):
    import math
    # straight edges
    fill_rect(x0 + r, y0, x1 - r, y0 + t, c)
    fill_rect(x0 + r, y1 - t, x1 - r, y1, c)
    fill_rect(x0, y0 + r, x0 + t, y1 - r, c)
    fill_rect(x1 - t, y0 + r, x1, y1 - r, c)
    # corner arcs
    for cx, cy, a0 in ((x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270),
                       (x0 + r, y1 - r, 90), (x1 - r, y1 - r, 0)):
        for deg in range(a0, a0 + 91, 2):
            rad = math.radians(deg)
            for k in range(t):
                px(int(round(cx + (r - k) * math.cos(rad))),
                   int(round(cy + (r - k) * math.sin(rad))), c)


# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '1' = ink.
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
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(cx + col * scale, y + row * scale,
                              cx + (col + 1) * scale, y + (row + 1) * scale, c)
        cx += 6 * scale


def draw_text_centered(cx, y, s, scale, c):
    draw_text(cx - text_width(s, scale) // 2, y, s, scale, c)


# ------------------------------------------------------------ PNG writer
def png_bytes():
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


# ------------------------------------------------------------------ art
def draw_note_glyph(cx, cy, s, c):
    """Small decorative eighth note, scale s (head radius ~ 6*s)."""
    fill_ellipse(cx, cy, 6 * s, 4 * s, c, rot_deg=-18)
    vline(cx + 5 * s, cy - 14 * s, cy, c, t=2 * s)
    # flag: little triangle at the top of the stem
    for k in range(7 * s):
        hline(cx + 5 * s, cx + 5 * s + (7 * s - k) // 2, cy - 14 * s + k, c)


def main():
    # background: vertical gradient
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
        fill_rect(0, y, W, y + 1, c)

    # outer double frame (gold)
    stroke_round_rect(20, 20, W - 20, H - 20, 26, GOLD, t=3)
    stroke_round_rect(34, 34, W - 34, H - 34, 18, GOLD_LIGHT, t=1)

    # inner card panel
    fill_round_rect(52, 52, W - 52, H - 52, 16, PANEL)
    stroke_round_rect(52, 52, W - 52, H - 52, 16, PANEL_EDGE, t=2)

    # corner decorative notes (subtle, secondary)
    for cx, cy, s in ((92, 96, 1), (W - 92, 96, 1),
                      (92, H - 96, 1), (W - 92, H - 96, 1)):
        draw_note_glyph(cx, cy, s, (90, 110, 135))

    # ---- header
    draw_text_centered(W // 2, 92, "SYMPHONY PRELUDE", 3, GOLD_LIGHT)
    draw_text_centered(W // 2, 138, "YOUR MELODY", 8, WHITE)
    # gold divider under the title
    hline(W // 2 - 130, W // 2 + 130, 212, GOLD, t=3)
    hline(W // 2 - 60, W // 2 + 60, 220, GOLD_LIGHT, t=2)

    # ---- Melody No. badge (the Pass number, big and unmissable)
    fill_round_rect(232, 240, W - 232, 318, 14, (16, 34, 54))
    stroke_round_rect(232, 240, W - 232, 318, 14, GOLD, t=3)
    draw_text_centered(W // 2, 262, "MELODY NO. 042", 6, GOLD_LIGHT)

    # ---- staff + eight notes
    # Treble staff: 5 lines, 26 px apart; bottom line E4 = y 544.
    # Diatonic step = 13 px. Pitch steps above E4:
    #   C5=5, D5=6, E5=7, G5=9, A5=10.
    STAFF_TOP = 440
    STEP = 13
    BOTTOM = 544
    staff_x0, staff_x1 = 110, 914
    for k in range(5):
        hline(staff_x0, staff_x1, STAFF_TOP + k * 26, STAFF, t=3)

    notes = ["C5", "D5", "E5", "G5", "A5", "G5", "E5", "C5"]
    steps = {"C5": 5, "D5": 6, "E5": 7, "G5": 9, "A5": 10}
    xs = [180 + i * 95 for i in range(8)]  # 180 .. 845

    for i, name in enumerate(notes):
        cx = xs[i]
        cy = BOTTOM - steps[name] * STEP
        # ledger line for A5 (above the staff)
        if name == "A5":
            hline(cx - 24, cx + 24, cy, STAFF, t=3)
        # note number above the stem (scale 3: legible at a glance)
        draw_text_centered(cx, cy - 90, str(i + 1), 3, GOLD_LIGHT)
        # stem (up) + filled head, tilted like a real note
        vline(cx + 12, cy - 52, cy - 2, NOTE, t=4)
        fill_ellipse(cx, cy, 15, 10, NOTE, rot_deg=-18)
        # note name label below the staff
        draw_text_centered(cx, 566, name, 3, WHITE)

    # staff caption
    draw_text_centered(W // 2, 612, "EIGHT NOTES - ONE MELODY", 3, SOFT)

    # ---- note tiles: the same eight notes as a tidy sequence strip
    tile_y0, tile_y1 = 668, 800
    tile_w, gap = 88, 12
    total = 8 * tile_w + 7 * gap
    tx = (W - total) // 2
    for i, name in enumerate(notes):
        x0 = tx + i * (tile_w + gap)
        x1 = x0 + tile_w
        fill_round_rect(x0, tile_y0, x1, tile_y1, 10,
                        TILE_A if i % 2 == 0 else TILE_B)
        stroke_round_rect(x0, tile_y0, x1, tile_y1, 10, PANEL_EDGE, t=2)
        draw_text_centered((x0 + x1) // 2, tile_y0 + 14, str(i + 1), 2, GOLD_LIGHT)
        draw_text_centered((x0 + x1) // 2 - 8, tile_y0 + 46, name[0], 6, WHITE)
        draw_text((x0 + x1) // 2 + 16, tile_y0 + 58, name[1], 3, GOLD_LIGHT)
        # tiny stem+head motif at the tile foot
        fill_ellipse((x0 + x1) // 2, tile_y1 - 22, 7, 5, GOLD, rot_deg=-18)
        vline((x0 + x1) // 2 + 6, tile_y1 - 44, tile_y1 - 22, GOLD, t=2)

    # ---- footer
    draw_text_centered(W // 2, 848, "PRELUDE PASS  -  EIGHT NOTES", 3, GOLD_LIGHT)
    draw_text_centered(W // 2, 896, "SYMPHONY-OPUS.PAGES.DEV", 2, SOFT)

    data = png_bytes()

    targets = []
    out_env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_env:
        targets.append(os.path.join(out_env, "entry.png"))
    targets.append("/output/entry.png")
    targets.append(os.path.join("out", "entry.png"))

    for path in targets:
        d = os.path.dirname(path)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        print("wrote %s (%d bytes)" % (path, len(data)))

    print("image: %dx%d PNG, %d bytes" % (W, H, len(data)))


if __name__ == "__main__":
    main()
