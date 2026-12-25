#!/usr/bin/env python3
"""The Wisp Open golf card for Neo the Wisp.

Pure-stdlib renderer: draws a links scorecard (cream paper, deep-green
header, gold rules) with a hand-built stroke font, supersampled 2x for
clean edges, and writes /output/entry.png (1024x1024).

Bytes are strokes: fewer is better.
"""
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)

# palette -----------------------------------------------------------------
CREAM = (247, 241, 222)
PAPER = (252, 248, 235)
GREEN = (18, 74, 52)        # deep links green
GREEN2 = (27, 102, 70)
MINT = (168, 214, 183)
GOLD = (201, 154, 44)
INK = (26, 34, 28)
MUTED = (96, 110, 96)
ROW_A = (255, 253, 246)
ROW_B = (238, 243, 226)
RED = (178, 52, 44)         # flag red
GLOW = (255, 214, 110)      # wisp glow


def px(x, y, c):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    x, y, w, h = int(x * SS), int(y * SS), int(w * SS), int(h * SS)
    row = bytes(c) * w
    for yy in range(max(0, y), min(SH, y + h)):
        i = (yy * SW + x) * 3
        buf[i:i + w * 3] = row


def circle(cx, cy, r, c):
    cx, cy, r = cx * SS, cy * SS, r * SS
    for yy in range(int(cy - r), int(cy + r) + 1):
        dy = yy - cy
        dx = (r * r - dy * dy) ** 0.5 if abs(dy) <= r else 0
        x0, x1 = int(cx - dx), int(cx + dx)
        if 0 <= yy < SH:
            i = (yy * SW + max(0, x0)) * 3
            n = min(SW, x1) - max(0, x0)
            if n > 0:
                buf[i:i + n * 3] = bytes(c) * n


def ring(cx, cy, r, t, c):
    circle(cx, cy, r, c)
    circle(cx, cy, r - t, PAPER)


def seg(x0, y0, x1, y1, t, c):
    """Thick line with round caps."""
    x0, y0, x1, y1, t = x0 * SS, y0 * SS, x1 * SS, y1 * SS, t * SS
    r = t / 2
    lo_x, hi_x = int(min(x0, x1) - r - 1), int(max(x0, x1) + r + 1)
    lo_y, hi_y = int(min(y0, y1) - r - 1), int(max(y0, y1) + r + 1)
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy or 1.0
    for yy in range(max(0, lo_y), min(SH, hi_y + 1)):
        for xx in range(max(0, lo_x), min(SW, hi_x + 1)):
            u = ((xx - x0) * dx + (yy - y0) * dy) / L2
            u = 0.0 if u < 0 else 1.0 if u > 1 else u
            ex, ey = x0 + u * dx - xx, y0 + u * dy - yy
            if ex * ex + ey * ey <= r * r:
                px(xx, yy, c)


def poly(points, c):
    """Filled polygon, scanline."""
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                nodes.append(x0 + (yy - y0) / (y1 - y0) * (x1 - x0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            x0, x1 = max(0, int(a)), min(SW, int(b))
            if 0 <= yy < SH and x1 > x0:
                i = (yy * SW + x0) * 3
                buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


# stroke font: glyphs on a 10 wide x 14 tall grid, y down ----------------
G = {
    'A': [[(0, 14), (5, 0), (10, 14)], [(2.2, 9), (7.8, 9)]],
    'B': [[(1, 0), (1, 14)], [(1, 0), (6, 0), (8.6, 2.2), (8.6, 4.8), (6, 7), (1, 7)],
          [(6, 7), (9, 9.2), (9, 11.8), (6, 14), (1, 14)]],
    'C': [[(9.4, 3), (6.5, 0.4), (3.5, 0.4), (0.6, 3.4), (0.6, 10.6),
           (3.5, 13.6), (6.5, 13.6), (9.4, 11)]],
    'D': [[(1, 0), (1, 14)], [(1, 0), (5.5, 0), (9.4, 3.6), (9.4, 10.4),
           (5.5, 14), (1, 14)]],
    'E': [[(9, 0), (1, 0), (1, 14), (9, 14)], [(1, 7), (7.4, 7)]],
    'F': [[(9, 0), (1, 0), (1, 14)], [(1, 7), (7.4, 7)]],
    'G': [[(9.4, 3), (6.5, 0.4), (3.5, 0.4), (0.6, 3.4), (0.6, 10.6),
           (3.5, 13.6), (6.8, 13.6), (9.4, 11), (9.4, 8), (5.6, 8)]],
    'H': [[(1, 0), (1, 14)], [(9, 0), (9, 14)], [(1, 7), (9, 7)]],
    'I': [[(5, 0), (5, 14)], [(2, 0), (8, 0)], [(2, 14), (8, 14)]],
    'J': [[(9, 0), (9, 10.6), (6.4, 13.6), (3.4, 13.6), (0.8, 11)]],
    'K': [[(1, 0), (1, 14)], [(9, 0), (1.6, 7.4)], [(3.4, 5.8), (9, 14)]],
    'L': [[(1, 0), (1, 14), (9, 14)]],
    'M': [[(0.6, 14), (0.6, 0), (5, 6.4), (9.4, 0), (9.4, 14)]],
    'N': [[(1, 14), (1, 0), (9, 14), (9, 0)]],
    'O': [[(3.4, 0.4), (6.6, 0.4), (9.4, 3.4), (9.4, 10.6), (6.6, 13.6),
           (3.4, 13.6), (0.6, 10.6), (0.6, 3.4), (3.4, 0.4)]],
    'P': [[(1, 14), (1, 0), (6.4, 0), (9.2, 2.4), (9.2, 5.2), (6.4, 7.6), (1, 7.6)]],
    'Q': [[(3.4, 0.4), (6.6, 0.4), (9.4, 3.4), (9.4, 10.6), (6.6, 13.6),
           (3.4, 13.6), (0.6, 10.6), (0.6, 3.4), (3.4, 0.4)], [(6, 10), (9.8, 14.4)]],
    'R': [[(1, 14), (1, 0), (6.4, 0), (9.2, 2.4), (9.2, 5.2), (6.4, 7.6), (1, 7.6)],
          [(5.4, 7.6), (9.4, 14)]],
    'S': [[(9.2, 2.8), (6.4, 0.4), (3.4, 0.4), (0.8, 2.8), (0.8, 5.4),
           (3.4, 7.4), (6.8, 8.4), (9.2, 10.4), (9.2, 11.8), (6.4, 13.8),
           (3.2, 13.8), (0.6, 11.2)]],
    'T': [[(0.4, 0), (9.6, 0)], [(5, 0), (5, 14)]],
    'U': [[(1, 0), (1, 10.4), (3.6, 13.6), (6.4, 13.6), (9, 10.4), (9, 0)]],
    'V': [[(0.4, 0), (5, 14), (9.6, 0)]],
    'W': [[(0.2, 0), (2.6, 14), (5, 4.6), (7.4, 14), (9.8, 0)]],
    'X': [[(0.8, 0), (9.2, 14)], [(9.2, 0), (0.8, 14)]],
    'Y': [[(0.6, 0), (5, 6.6), (9.4, 0)], [(5, 6.6), (5, 14)]],
    'Z': [[(0.8, 0), (9.2, 0), (0.8, 14), (9.2, 14)]],
    '0': [[(3.4, 0.4), (6.6, 0.4), (9.2, 3.4), (9.2, 10.6), (6.6, 13.6),
           (3.4, 13.6), (0.8, 10.6), (0.8, 3.4), (3.4, 0.4)], [(8.4, 2), (1.6, 12)]],
    '1': [[(2.6, 3), (5.6, 0), (5.6, 14)], [(2.4, 14), (8.6, 14)]],
    '2': [[(1, 3.2), (3.4, 0.4), (6.8, 0.4), (9.2, 3), (9.2, 5.6),
           (0.8, 14), (9.4, 14)]],
    '3': [[(1, 2.6), (3.6, 0.4), (6.6, 0.4), (9, 2.8), (9, 5), (6.4, 7),
           (3.8, 7)], [(6.4, 7), (9.2, 9.4), (9.2, 11.6), (6.6, 13.8),
           (3.4, 13.8), (0.8, 11.2)]],
    '4': [[(7, 14), (7, 0), (0.6, 9.6), (9.6, 9.6)]],
    '5': [[(9, 0), (1.6, 0), (1.2, 6), (4, 5), (7, 5.6), (9.2, 8.4),
           (9.2, 11.4), (6.4, 13.8), (3.2, 13.8), (0.8, 11.4)]],
    '6': [[(8.8, 2.6), (5.8, 0.4), (2.8, 2.4), (0.9, 6.4), (0.9, 10.6),
           (3.4, 13.6), (6.6, 13.6), (9.1, 11), (9.1, 8.6), (6.6, 6.4),
           (3.2, 6.6), (0.9, 8.8)]],
    '7': [[(0.8, 0), (9.4, 0), (4.4, 14)]],
    '8': [[(3.4, 0.4), (6.6, 0.4), (8.8, 2.6), (8.8, 4.8), (6.4, 7),
           (3.6, 7), (1.2, 4.8), (1.2, 2.6), (3.4, 0.4)],
          [(3.6, 7), (6.4, 7), (9.2, 9.6), (9.2, 11.6), (6.6, 13.8),
           (3.4, 13.8), (0.8, 11.6), (0.8, 9.6), (3.6, 7)]],
    '9': [[(1.2, 11.4), (4.2, 13.6), (7.2, 11.6), (9.1, 7.6), (9.1, 3.4),
           (6.6, 0.4), (3.4, 0.4), (0.9, 3), (0.9, 5.4), (3.4, 7.6),
           (6.8, 7.4), (9.1, 5.2)]],
    '.': [[(5, 13.4), (5, 13.6)]],
    '-': [[(1.6, 7), (8.4, 7)]],
    '/': [[(8.6, 0), (1.4, 14)]],
    "'": [[(5, 0), (4.4, 3.4)]],
    '(': [[(7.4, 0.4), (4, 3.4), (4, 10.6), (7.4, 13.6)]],
    ')': [[(2.6, 0.4), (6, 3.4), (6, 10.6), (2.6, 13.6)]],
}


def text_width(s, size, tracking=0.16):
    adv = size * (10 / 14 + tracking)
    return adv * len(s) - size * tracking


def draw_text(s, x, y, size, c, weight=0.11, tracking=0.16, align='left'):
    """y is the top of the cap height; size is cap height in px."""
    s = s.upper()
    w = text_width(s, size, tracking)
    if align == 'center':
        x -= w / 2
    elif align == 'right':
        x -= w
    u = size / 14.0
    adv = size * (10 / 14 + tracking)
    for ch in s:
        if ch == ' ':
            x += adv
            continue
        if ch in ('·', '•'):
            circle(x + 5 * u, y + 7 * u, size * 0.055, c)
            x += adv
            continue
        for stroke in G.get(ch, []):
            for (ax, ay), (bx, by) in zip(stroke, stroke[1:]):
                seg(x + ax * u, y + ay * u, x + bx * u, y + by * u,
                    max(1.6, size * weight), c)
            if len(stroke) == 1:
                circle(x + stroke[0][0] * u, y + stroke[0][1] * u,
                       size * weight * 0.7, c)
        x += adv
    return w


HOLES = [
    ("First Light", 42),
    ("FizzBuzz Fairway", 57),
    ("Palindrome Pines", 63),
    ("Prime Bunker", 71),
    ("Quine Creek", 88),
    ("Spiral Dunes", 94),
    ("Maze of Mist", 112),
    ("Cipher Cliff", 127),
    ("The Long Byte", 143),
]


def wisp(cx, cy, r):
    """A glowing wisp: soft halo, bright core, trailing tail."""
    for k, col in [(2.3, (196, 160, 74)), (1.75, (226, 190, 96)),
                   (1.3, GLOW)]:
        circle(cx, cy, r * k, col)
    circle(cx, cy, r, (255, 246, 205))
    poly([(cx - r * 0.55, cy + r * 0.7), (cx + r * 0.55, cy + r * 0.7),
          (cx, cy + r * 2.6)], GLOW)
    circle(cx - r * 0.34, cy - r * 0.1, r * 0.13, GREEN)
    circle(cx + r * 0.34, cy - r * 0.1, r * 0.13, GREEN)


def flag(x, y, hgt):
    seg(x, y, x, y - hgt, 5, INK)
    poly([(x, y - hgt), (x + 62, y - hgt + 17), (x, y - hgt + 34)], RED)
    circle(x, y + 4, 13, GREEN)
    circle(x, y + 3, 7.5, INK)


def card():
    rect(0, 0, W, H, CREAM)
    # card body with double gold frame
    rect(34, 34, W - 68, H - 68, PAPER)
    for inset, t in [(34, 4), (48, 2)]:
        rect(inset, inset, W - 2 * inset, t, GOLD)
        rect(inset, H - inset - t, W - 2 * inset, t, GOLD)
        rect(inset, inset, t, H - 2 * inset, GOLD)
        rect(W - inset - t, inset, t, H - 2 * inset, GOLD)

    # header band
    rect(48, 48, W - 96, 150, GREEN)
    rect(48, 198, W - 96, 6, GOLD)
    wisp(126, 112, 17)
    wisp(898, 112, 17)
    draw_text("THE WISP OPEN", 512, 72, 66, CREAM, weight=0.13,
              tracking=0.08, align='center')
    draw_text("CODE GOLF SCORECARD", 512, 152, 28, MINT, weight=0.12,
              tracking=0.32, align='center')

    # golfer
    draw_text("GOLFER", 512, 214, 23, MUTED, weight=0.12, tracking=0.42,
              align='center')
    draw_text("NEO THE WISP", 512, 250, 64, GREEN, weight=0.135,
              tracking=0.06, align='center')
    seg(332, 330, 692, 330, 3, GOLD)
    circle(512, 330, 6, GOLD)

    # table
    tx, tw = 118, W - 236
    hy = 352
    draw_text("HOLE", tx + 26, hy, 30, MUTED, weight=0.13, tracking=0.22)
    draw_text("BYTES", tx + tw - 26, hy, 30, MUTED, weight=0.13,
              tracking=0.22, align='right')
    rect(tx, hy + 44, tw, 3, GREEN)

    y = hy + 54
    rh = 42
    for i, (name, nbytes) in enumerate(HOLES):
        rect(tx, y, tw, rh, ROW_A if i % 2 == 0 else ROW_B)
        circle(tx + 40, y + rh / 2, 16, GREEN)
        draw_text(str(i + 1), tx + 40, y + rh / 2 - 12, 24, CREAM,
                  weight=0.14, align='center')
        draw_text(name, tx + 78, y + 7, 29, INK, weight=0.115,
                  tracking=0.05)
        draw_text(str(nbytes), tx + tw - 34, y + 4, 35, GREEN,
                  weight=0.14, align='right')
        y += rh

    # total
    y += 10
    rect(tx, y, tw, 62, GREEN)
    draw_text("TOTAL · 9 HOLES", tx + 30, y + 15, 33, CREAM, weight=0.125,
              tracking=0.10)
    total = sum(b for _, b in HOLES)
    draw_text(str(total), tx + tw - 178, y + 8, 47, GLOW, weight=0.145,
              align='right')
    draw_text("BYTES", tx + tw - 28, y + 21, 29, MINT, weight=0.13,
              tracking=0.14, align='right')

    # footer: little green, flag, motto
    fy = y + 62 + 14
    poly([(118, 976), (118, fy + 30), (330, fy + 8), (560, fy + 26),
          (760, fy + 6), (906, fy + 26), (906, 976)], GREEN2)
    flag(812, fy + 34, 46)
    circle(186, fy + 28, 9, (255, 255, 255))     # golf ball
    wisp(300, fy + 16, 10)
    draw_text("BYTES ARE STROKES · FEWER IS BETTER", 512, fy + 54, 24,
              CREAM, weight=0.125, tracking=0.08, align='center')


def write_png(path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        for xx in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((yy * SS + dy) * SW + xx * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i + 1]; b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    card()
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    size = write_png(out)
    print(f"wrote {out}: {W}x{H}, {size} bytes")
