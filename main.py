#!/usr/bin/env python3
"""Koran 29 November 2026 — make.fun bounty news-image-20261129.

Draws one newspaper front page (1024x1024 PNG) summing up Sunday 29 November
2026 world news: Spain votes (lead), Taiwan's nuclear referendum, the Gulf
missile exchange, the California quake, and the OPEC+ meeting.

Stdlib only (no Pillow, no network). Deterministic: two runs write identical
bytes. Writes to $MAKEFUN_OUTPUT_DIR/entry.png (fallback: out/entry.png).
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (25, 25, 25)
RED = (168, 35, 26)
BLUE = (29, 78, 121)
GRAY = (96, 92, 82)
LIGHT = (233, 227, 213)
WHITE = (255, 255, 255)
GOLD = (176, 132, 32)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = ink. Authored fresh for this entry.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    ":": (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    ";": (".....", "..#..", ".....", ".....", ".....", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "\u2014": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", "..#..", ".#..."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "\u2022": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def fill_rect(x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = color


def rect_outline(x, y, w, h, color, t=2):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def line(x0, y0, x1, y1, color, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        fill_rect(x0 - t // 2, y0 - t // 2, t, t, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)


def ellipse_outline(cx, cy, a, b, deg, color):
    import math
    rad = math.radians(deg)
    co, si = math.cos(rad), math.sin(rad)
    for t in range(0, 360, 4):
        th = math.radians(t)
        px = a * math.cos(th)
        py = b * math.sin(th)
        x = int(cx + px * co - py * si)
        y = int(cy + px * si + py * co)
        fill_rect(x, y, 2, 2, color)


# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color):
    s = s.upper()  # font holds capitals only; body renders as caps
    for ci, ch in enumerate(s):
        glyph = FONT.get(ch, FONT["?"])
        ox = x + ci * 6 * scale
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "#":
                    fill_rect(ox + c * scale, y + r * scale, scale, scale, color)


def draw_center(x0, x1, y, s, scale, color):
    draw_text(x0 + (x1 - x0 - text_w(s, scale)) // 2, y, s, scale, color)


def wrap(s, scale, max_w):
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- icons
def icon_ballot(x, y, s):
    # ballot box + paper with a check mark, paper just above the slot
    fill_rect(x + 8, y + s - 34, s - 16, 34, WHITE)
    rect_outline(x + 8, y + s - 34, s - 16, 34, INK, 3)
    fill_rect(x + s // 2 - 16, y + s - 34, 32, 4, INK)
    fill_rect(x + 22, y + s - 72, 34, 32, WHITE)
    rect_outline(x + 22, y + s - 72, 34, 32, INK, 2)
    line(x + 28, y + s - 56, x + 36, y + s - 48, RED, 3)
    line(x + 36, y + s - 48, x + 50, y + s - 66, RED, 3)


def icon_atom(x, y, s):
    cx, cy = x + s // 2, y + s // 2
    for deg in (0, 60, 120):
        ellipse_outline(cx, cy, s // 2 - 4, s // 5, deg, BLUE)
    fill_circle(cx, cy, 5, RED)


def icon_missile(x, y, s):
    # rocket climbing, flame below
    line(x + 12, y + s - 8, x + s // 2, y + 6, INK, 4)
    line(x + s - 12, y + s - 8, x + s // 2, y + 6, INK, 4)
    fill_rect(x + s // 2 - 8, y + 10, 16, s - 26, INK)
    fill_rect(x + 6, y + s - 22, 12, 12, RED)
    fill_rect(x + s - 18, y + s - 22, 12, 12, RED)
    line(x + s // 2, y + s - 12, x + s // 2 - 8, y + s - 2, GOLD, 3)
    line(x + s // 2, y + s - 12, x + s // 2 + 8, y + s - 2, GOLD, 3)


def icon_quake(x, y, s):
    line(x + 4, y + s // 2, x + s // 4, y + s // 2, INK, 3)
    line(x + s // 4, y + s // 2, x + s // 3, y + 8, RED, 3)
    line(x + s // 3, y + 8, x + s // 2, y + s - 8, RED, 3)
    line(x + s // 2, y + s - 8, x + 2 * s // 3, y + 10, RED, 3)
    line(x + 2 * s // 3, y + 10, x + 5 * s // 6, y + s // 2, RED, 3)
    line(x + 5 * s // 6, y + s // 2, x + s - 4, y + s // 2, INK, 3)


def icon_barrel(x, y, s):
    fill_rect(x + 10, y + 12, s - 20, s - 24, BLUE)
    rect_outline(x + 10, y + 12, s - 20, s - 24, INK, 3)
    fill_rect(x + 10, y + s // 3, s - 20, 4, INK)
    fill_rect(x + 10, y + 2 * s // 3, s - 20, 4, INK)
    draw_text(x + s // 2 - 6, y + s // 2 - 10, "$", 3, WHITE)


# ---------------------------------------------------------------- layout
def draw_page():
    fill_rect(0, 0, W, H, PAPER)
    rect_outline(14, 14, W - 28, H - 28, INK, 3)

    # Masthead
    draw_center(34, 990, 34, "THE WORLD IN ONE DAY", 8, INK)
    fill_rect(60, 112, 904, 3, INK)
    fill_rect(60, 119, 904, 2, INK)
    draw_center(34, 990, 134, "SUNDAY 29 NOVEMBER 2026", 5, RED)
    draw_center(34, 990, 176, "FIVE STORIES FROM AROUND THE WORLD", 3, GRAY)
    fill_rect(60, 206, 904, 3, INK)

    # Lead story: Spain votes
    draw_text(40, 226, "EUROPE  \u2022  THE LEAD STORY", 3, RED)
    draw_text(40, 258, "SPAIN VOTES", 13, INK)
    lead = ("Spaniards vote today in a snap election. Polls put the "
            "conservative People's Party ahead. A PP-Vox majority would "
            "end eight years of Pedro Sanchez.")
    ly = 372
    for ln in wrap(lead, 3, 700):
        draw_text(40, ly, ln, 3, INK)
        ly += 26
    icon_ballot(830, 360, 120)

    fill_rect(60, 512, 904, 3, INK)

    # Grid 2x2
    cells = [
        ("ASIA  \u2022  ENERGY", "Taiwan votes", "nuclear power back",
         "Referendum passes 62% to 38%. KMT holds Taipei; DPP gains in local polls.",
         icon_atom),
        ("GULF  \u2022  CONFLICT", "Missiles over", "the Gulf",
         "Iran fires at Bahrain and Kuwait; U.S. forces intercept most. Ceasefire in tatters.",
         icon_missile),
        ("AMERICAS  \u2022  SCIENCE", "Quake shakes", "Los Angeles",
         "Magnitude 5.0 off Manhattan Beach; dozens of aftershocks, no major damage.",
         icon_quake),
        ("MARKETS  \u2022  ENERGY", "OPEC+ meets as", "oil nears $96",
         "Ministers gather today with Gulf tensions lifting crude near $96 a barrel.",
         icon_barrel),
    ]
    origins = [(40, 536), (524, 536), (40, 736), (524, 736)]
    for (kicker, h1, h2, body, icon), (cx, cy) in zip(cells, origins):
        draw_text(cx, cy, kicker, 2, RED)
        icon(cx + 396, cy - 4, 64)
        draw_text(cx, cy + 26, h1, 4, INK)
        draw_text(cx, cy + 58, h2, 4, INK)
        by = cy + 102
        for ln in wrap(body, 3, 440):
            draw_text(cx, by, ln, 3, GRAY)
            by += 24

    fill_rect(60, 946, 904, 2, INK)
    draw_center(34, 990, 960, "SUNDAY 29 NOVEMBER 2026  \u2022  AS REPORTED", 2, GRAY)


def write_png(path):
    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    draw_page()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    print(f"wrote {path} ({size} bytes)")


if __name__ == "__main__":
    main()
