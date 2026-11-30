"""Front page: the world in one day, Sunday 29 November 2026.

Pure standard library. Draws the whole page itself: a small vector
stroke font (embedded as data below), filled shapes, a seat hemicycle,
and a hand-rolled PNG encoder (zlib + struct). No third-party code,
no network, no clock, no randomness -- two runs write identical bytes.

Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
Canvas 1024 x 1024, RGB.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
CARD = (255, 253, 245)
INK = (20, 20, 20)
GREY = (110, 108, 100)
LINE = (60, 58, 52)
RED = (176, 32, 32)
BLUE = (31, 78, 156)
GREEN = (46, 125, 50)
GOLD = (217, 164, 0)
SKY = (214, 230, 242)
SAND = (238, 226, 200)
TEAL = (18, 110, 110)
ORANGE = (198, 102, 20)
DARKBLUE = (24, 52, 96)
LIGHTGREY = (232, 230, 224)

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            row = bytes(c) * (x1 - x0)
            self.px[i:i + (x1 - x0) * 3] = row

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def disc(self, cx, cy, r, c):
        if r <= 0:
            self.set(cx, cy, c)
            return
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def line(self, x0, y0, x1, y1, c, w=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        r = max(0, (w - 1) // 2)
        while True:
            self.disc(x0, y0, r, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def polyline(self, pts, c, w=1):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], c, w)

    def circle(self, cx, cy, r, c, w=1):
        n = max(24, int(2 * math.pi * r))
        pts = []
        for i in range(n + 1):
            a = 2 * math.pi * i / n
            pts.append((int(round(cx + r * math.cos(a))),
                        int(round(cy + r * math.sin(a)))))
        self.polyline(pts, c, w)

    def triangle(self, ax, ay, bx, by, cx, cy, c):
        # scanline fill
        ys = sorted([(ay, ax), (by, bx), (cy, cx)])
        (y0, x0), (y1, x1), (y2, x2) = ys
        def interp(y, ya, xa, yb, xb):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(int(y0), int(y2) + 1):
            if y < y1:
                xa = interp(y, y0, x0, y1, x1)
                xb = interp(y, y0, x0, y2, x2)
            else:
                xa = interp(y, y1, x1, y2, x2)
                xb = interp(y, y0, x0, y2, x2)
            self.fill_rect(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, 1, c)

# ---------------------------------------------------------------- PNG encode
def png_bytes(c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw += c.px[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))

# ---------------------------------------------------------------- stroke font
# Glyphs on a 5 x 7 grid (x 0..4, y 0..6). Each glyph: strokes separated
# by "/", each stroke a run of two-digit "xy" points. A lone point is a dot.
def _g(raw):
    out = []
    for st in raw.split("/"):
        pts = [(int(t[0]), int(t[1])) for t in st.split()]
        out.append(pts)
    return out

FONT_RAW = {
    "A": "06 20 46/14 34",
    "B": "00 06/00 30 41 42 33/03 33 44 45 36 06",
    "C": "41 30 10 01 05 16 36 45",
    "D": "00 06 36 45 41 30 00",
    "E": "40 00 06 46/03 33",
    "F": "40 00 06/03 33",
    "G": "41 30 10 01 05 16 36 45 43 23",
    "H": "00 06/40 46/03 43",
    "I": "20 26/10 30/16 36",
    "J": "40 45 36 16 05/10 40",
    "K": "00 06/40 03 46",
    "L": "00 06 46",
    "M": "06 00 23 40 46",
    "N": "06 00 46 40",
    "O": "10 30 41 45 36 16 05 01 10",
    "P": "06 00 30 41 42 33 03",
    "Q": "10 30 41 45 36 16 05 01 10/34 46",
    "R": "06 00 30 41 42 33 03/23 46",
    "S": "41 30 10 01 02 13 33 44 45 36 16 05",
    "T": "00 40/20 26",
    "U": "00 05 16 36 45 40",
    "V": "00 26 40",
    "W": "00 16 23 36 40",
    "X": "00 46/40 06",
    "Y": "00 23 40/23 26",
    "Z": "00 40 06 46",
    "0": "10 30 41 45 36 16 05 01 10",
    "1": "11 20 26/06 46",
    "2": "01 10 30 41 42 06 46",
    "3": "01 10 30 41 42 33/33 44 45 36 16 05",
    "4": "00 03 43/30 36",
    "5": "40 00 03/03 33 44 45 36 16 05",
    "6": "40 30 10 01 05 16 36 45 44 33 03",
    "7": "00 40 26",
    "8": "10 30 41 42 33 13 02 01 10/13 33 44 45 36 16 05 04 13",
    "9": "13 33 44 45 36 16 05 01 10 30 41 42 33/43 46 36",
    ".": "26",
    ",": "25 26 16",
    ":": "21/25",
    ";": "21/25 26 16",
    "!": "20 24/26",
    "?": "11 20 30 41 42 33 23/25",
    "'": "20 21",
    '"': "10 12/30 32",
    "-": "03 43",
    "(": "30 21 25 36",
    ")": "10 21 25 16",
    "/": "40 06",
    "%": "00 01/45 46/40 06",
    "+": "21 25/03 43",
    "=": "02 42/04 44",
    "$": "20 26/41 30 10 01 02 13 33 44 45 36 16 05",
    "*": "20 26/02 44/42 04",
    "_": "06 46",
    ">": "01 33 05",
    "<": "41 03 45",
}
FONT = {k: _g(v) for k, v in FONT_RAW.items()}
ADV = 6.0  # grid advance per character, in font units

def text_w(s, sc):
    return len(s) * ADV * sc - sc

def draw_text(c, x, y, s, sc, color, align="left"):
    """Draw text; (x, y) is the top-left of the cap box (y = cap top)."""
    w = text_w(s, sc)
    if align == "center":
        x = x - w / 2
    elif align == "right":
        x = x - w
    lw = max(1, int(round(sc * 0.8)))
    cx = x
    for ch in s:
        if ch != " ":
            for stroke in FONT.get(ch, ()):
                pts = [(int(round(cx + px * sc)), int(round(y + py * sc)))
                       for px, py in stroke]
                if len(pts) == 1:
                    c.disc(pts[0][0], pts[0][1], max(0, (lw - 1) // 2), color)
                else:
                    c.polyline(pts, color, lw)
        cx += ADV * sc
    return w

def wrap(s, sc, max_w):
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, sc) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- scenes
# Each scene draws a small pictogram inside (x, y, w, h).

def scene_hormuz(c, x, y, w, h):
    c.fill_rect(x, y, w, h, SKY)
    c.fill_rect(x, y + h - 16, w, 16, BLUE)          # sea
    c.line(x, y + h - 11, x + w, y + h - 11, (255, 255, 255), 1)
    c.fill_rect(x + 40, y + 22, 110, 14, INK)       # tanker hull
    c.fill_rect(x + 120, y + 8, 26, 14, INK)        # bridge
    c.fill_rect(x + 52, y + 12, 12, 10, RED)        # funnel
    c.fill_rect(x + 70, y + 12, 12, 10, GOLD)
    c.disc(x + 185, y + 14, 6, INK)                 # mine
    for a in range(0, 360, 45):
        r = math.radians(a)
        c.line(x + 185, y + 14, int(x + 185 + 10 * math.cos(r)),
               int(y + 14 + 10 * math.sin(r)), INK, 1)
    c.line(x + 178, y + 30, x + 192, y + 30, RED, 2)

def scene_ukraine(c, x, y, w, h):
    c.fill_rect(x, y, w, h, DARKBLUE)
    for sx, sy in [(30, 12), (90, 8), (150, 14), (200, 9)]:
        c.disc(x + sx, y + sy, 1, (255, 255, 255))
    cx, cy = x + w // 2, y + h // 2 + 4
    c.fill_rect(cx - 22, cy - 4, 44, 8, (200, 200, 200))   # drone body
    for dx, dy in [(-30, -8), (30, -8), (-30, 8), (30, 8)]:
        c.line(cx, cy, cx + dx, cy + dy, (200, 200, 200), 2)
        c.disc(cx + dx, cy + dy, 4, (220, 220, 220))
        c.line(cx + dx - 8, cy + dy, cx + dx + 8, cy + dy, (240, 240, 240), 1)
    c.disc(cx, cy - 8, 3, RED)

def scene_zelensky(c, x, y, w, h):
    c.fill_rect(x, y, w, h, SAND)
    c.fill_rect(x, y, w, h // 2, (66, 120, 200))    # flag blue
    c.fill_rect(x, y + h // 2, w, h - h // 2, (240, 200, 40))  # flag yellow
    cx, cy = x + w // 2, y + h // 2
    c.disc(cx, cy - 10, 9, INK)                     # mic head
    c.line(cx, cy - 1, cx, cy + 18, INK, 4)
    c.fill_rect(cx - 12, cy + 16, 24, 4, INK)

def scene_shenzhou(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (20, 26, 48))
    for sx, sy in [(20, 10), (70, 6), (130, 12), (190, 8), (215, 16)]:
        c.disc(x + sx, y + sy, 1, (255, 255, 255))
    cx = x + w // 2
    c.circle(cx, y + 14, 26, (255, 255, 255), 2)    # parachute arc
    c.line(cx - 26, y + 14, cx, y + 14, (255, 255, 255), 2)
    for dx in (-18, -9, 0, 9, 18):
        c.line(cx + dx, y + 14, cx, y + 34, (255, 255, 255), 1)
    c.fill_rect(cx - 10, y + 34, 20, 12, (240, 200, 40))  # capsule
    c.fill_rect(x, y + h - 6, w, 6, (120, 90, 50))

def scene_swiss(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (240, 240, 238))
    c.fill_rect(x + 18, y + 16, 52, 30, RED)        # flag
    c.fill_rect(x + 40, y + 22, 8, 18, (255, 255, 255))
    c.fill_rect(x + 34, y + 28, 20, 8, (255, 255, 255))
    c.fill_rect(x + 110, y + 24, 70, 8, INK)        # ballot slot
    c.fill_rect(x + 118, y + 32, 54, 14, (200, 200, 200))
    c.line(x + 150, y + 6, x + 158, y + 18, GREEN, 3)
    c.line(x + 158, y + 18, x + 172, y + 2, GREEN, 3)
    draw_text(c, x + 104, y + 8, "54.3%", 1.4, INK)

def scene_davis(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (30, 110, 60))
    c.fill_rect(x, y + h - 8, w, 8, (200, 160, 90))
    cx = x + w // 2 - 20
    c.disc(cx, y + 18, 12, (210, 230, 60))          # tennis ball
    c.circle(cx, y + 18, 12, INK, 1)
    c.line(cx - 8, y + 8, cx - 2, y + 28, INK, 1)
    c.line(cx + 8, y + 8, cx + 2, y + 28, INK, 1)
    tx = x + w // 2 + 34
    c.fill_rect(tx - 14, y + 10, 28, 16, GOLD)      # cup
    c.circle(tx - 14, y + 18, 7, GOLD, 2)
    c.circle(tx + 14, y + 18, 7, GOLD, 2)
    c.fill_rect(tx - 3, y + 26, 6, 8, GOLD)
    c.fill_rect(tx - 10, y + 34, 20, 4, GOLD)

def scene_qatar(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (40, 40, 46))
    for i in range(8):
        c.fill_rect(x + 8 + i * 12, y + 4, 6, 6,
                    (255, 255, 255) if i % 2 == 0 else INK)
        c.fill_rect(x + 8 + i * 12, y + 10, 6, 6,
                    INK if i % 2 == 0 else (255, 255, 255))
    cx, cy = x + w // 2, y + h // 2 + 6
    c.fill_rect(cx - 52, cy - 8, 104, 12, RED)      # car body
    c.fill_rect(cx - 18, cy - 18, 36, 12, RED)
    c.fill_rect(cx + 44, cy - 18, 8, 16, RED)       # wing
    c.disc(cx - 32, cy + 6, 8, INK)
    c.disc(cx + 32, cy + 6, 8, INK)
    c.disc(cx - 32, cy + 6, 3, (200, 200, 200))
    c.disc(cx + 32, cy + 6, 3, (200, 200, 200))

def scene_kohlu(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (60, 48, 36))
    c.triangle(x + 60, y + 6, x + 20, y + h - 4, x + 100, y + h - 4, INK)
    c.triangle(x + 150, y + 10, x + 130, y + h - 4, x + 180, y + h - 4, (30, 26, 22))
    c.fill_rect(x + 176, y + 8, 6, h - 12, (150, 120, 70))  # timber
    c.fill_rect(x + 190, y + 8, 6, h - 12, (150, 120, 70))
    c.disc(x + 188, y + 30, 3, GOLD)               # lamp
    c.disc(x + 30, y + 16, 2, GOLD)
    c.disc(x + 210, y + 40, 2, GOLD)

def scene_sudan(c, x, y, w, h):
    c.fill_rect(x, y, w, h, SAND)
    c.disc(x + 190, y + 12, 10, GOLD)              # sun
    c.fill_rect(x, y + h - 10, w, 10, (150, 110, 60))
    for tx in (30, 90, 150):
        c.triangle(x + tx, y + 18, x + tx - 22, y + h - 10,
                   x + tx + 22, y + h - 10, (120, 70, 40))
    c.fill_rect(x + 96, y + 30, 8, h - 40, (90, 50, 30))

def scene_crete(c, x, y, w, h):
    c.fill_rect(x, y, w, h, SKY)
    c.fill_rect(x, y + h - 14, w, 14, BLUE)
    c.line(x, y + h - 9, x + w, y + h - 9, (255, 255, 255), 1)
    cx = x + w // 2
    c.triangle(cx - 6, y + 6, cx - 6, y + 34, cx + 22, y + 34, (255, 255, 255))
    c.line(cx - 6, y + 6, cx - 6, y + 36, INK, 2)
    c.fill_rect(cx - 46, y + 34, 96, 10, INK)      # boat hull
    c.fill_rect(cx - 46, y + 34, 96, 3, RED)
    for i in range(5):
        c.disc(x + 20 + i * 14, y + h - 5, 2, (255, 255, 255))

def scene_bangladesh(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (210, 210, 205))
    cx, cy = x + w // 2, y + h // 2 + 4
    c.fill_rect(cx - 24, cy - 6, 48, 26, INK)      # padlock body
    c.circle(cx, cy - 6, 14, INK, 3)
    c.disc(cx, cy + 6, 4, GOLD)
    c.fill_rect(cx - 2, cy + 6, 4, 8, GOLD)
    for dx in (-70, -50, 70, 50):
        c.disc(cx + dx, y + 14, 4, GREY)
        c.fill_rect(cx + dx - 3, y + 18, 6, 22, GREY)

def scene_cygnus(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (16, 22, 44))
    for sx, sy in [(24, 10), (80, 8), (140, 12), (200, 9), (170, 30)]:
        c.disc(x + sx, y + sy, 1, (255, 255, 255))
    cx = x + w // 2
    c.fill_rect(cx - 12, y + 10, 24, 28, (210, 210, 210))  # capsule
    c.fill_rect(cx - 20, y + 16, 8, 12, BLUE)
    c.fill_rect(cx + 12, y + 16, 8, 12, BLUE)
    c.disc(cx, y + 24, 4, GOLD)
    c.circle(cx + 60, y + 34, 14, (120, 160, 220), 2)     # earth arc
    c.fill_rect(cx - 60, y + 40, 120, 2, (200, 200, 200))

def scene_gaza(c, x, y, w, h):
    c.fill_rect(x, y, w, h, SAND)
    c.fill_rect(x, y + h - 12, w, 12, (150, 110, 60))
    cx = x + w // 2
    c.fill_rect(cx - 70, y + 20, 60, 16, (255, 255, 255))  # tents
    c.triangle(cx - 70, y + 20, cx - 40, y + 4, cx - 10, y + 20, (230, 230, 230))
    c.fill_rect(cx + 10, y + 20, 60, 16, (255, 255, 255))
    c.triangle(cx + 10, y + 20, cx + 40, y + 4, cx + 70, y + 20, (230, 230, 230))
    c.fill_rect(cx - 6, y + 6, 12, 30, BLUE)       # flag post
    c.fill_rect(cx + 6, y + 6, 22, 8, BLUE)
    c.fill_rect(cx + 6, y + 14, 22, 8, (255, 255, 255))

SCENES = {
    "hormuz": scene_hormuz, "ukraine": scene_ukraine,
    "zelensky": scene_zelensky, "shenzhou": scene_shenzhou,
    "swiss": scene_swiss, "davis": scene_davis, "qatar": scene_qatar,
    "kohlu": scene_kohlu, "sudan": scene_sudan, "crete": scene_crete,
    "bangladesh": scene_bangladesh, "cygnus": scene_cygnus,
    "gaza": scene_gaza,
}

BADGE_COLORS = {
    "OFFICIAL": (18, 110, 60), "CONFIRMED": BLUE,
    "REPORTED": (90, 88, 80), "CLAIM": ORANGE,
}

# (scene, headline, body, badge, source)
CARDS = [
    ("hormuz", "MINES HIT TANKERS IN HORMUZ",
     "IRGC CLAIMS 3 TANKERS STRUCK; US DENIES, LANE CLEAR",
     "CLAIM", "IRGC / US"),
    ("zelensky", "ZELENSKY: CEASEFIRE ON THE LINE",
     "KYIV OFFERS BIG COMPROMISE; TRUMP SEES PROGRESS",
     "REPORTED", "AL JAZEERA"),
    ("shenzhou", "SHENZHOU-23 LANDS SAFELY",
     "LANDS 21:21 UTC; ALI FIRST FOREIGNER ON TIANGONG",
     "OFFICIAL", "CMSA"),
    ("swiss", "SWISS BACK TRADE DEAL 54.3%",
     "YES WINS REFERENDUM; TURNOUT 48%; 36 PARTNER NATIONS",
     "OFFICIAL", "SWISS GOVT"),
    ("davis", "ITALY LIFT DAVIS CUP 2-1",
     "MUSETTI AND VAVASSORI BEAT ALCARAZ PAIR 6-2, 7-5",
     "OFFICIAL", "DAVIS CUP"),
    ("qatar", "ANTONELLI WINS QATAR GP",
     "10TH WIN OF 2026; RUSSELL 2ND, PIASTRI 3RD",
     "OFFICIAL", "F1"),
    ("kohlu", "11 MINERS KILLED IN KOHLU",
     "11 COAL MINERS KILLED IN KOHLU, BALOCHISTAN",
     "REPORTED", "OFFICIALS"),
    ("sudan", "14 CIVILIANS KILLED IN SUDAN",
     "ATTACK IN WEST KORDOFAN; AID GROUPS CONDEMN",
     "REPORTED", "AID GROUPS"),
    ("crete", "CRETE: 2,000 ARRIVE IN A DAY",
     "MIGRANT BOATS REACH GREEK ISLAND IN 24 HOURS",
     "REPORTED", "COAST GUARD"),
    ("bangladesh", "BANGLADESH LOCKDOWN: 2 DEAD",
     "LOCKDOWN BRINGS CLASHES; 2 KILLED, POLICE SAY",
     "REPORTED", "POLICE"),
    ("cygnus", "CYGNUS XL DOCKS WITH SUPPLIES",
     "CARGO SHIP DOCKS 15:47 UTC WITH 11,000 LB ABOARD",
     "OFFICIAL", "NASA"),
    ("gaza", "GAZA FORCE PILOT APPROVED",
     "ISRAEL BACKS PILOT DEPLOYMENT OF STABILIZATION FORCE",
     "REPORTED", "ISRAEL GOVT"),
]

# (headline, source) -- 18 more stories
ALSO = [
    ("1,246 DRONES DOWNED", "MOSCOW"),
    ("PAKISTAN TROOPS TO SAUDI", "AP"),
    ("UNITY TALKS END IN ISRAEL", "HAARETZ"),
    ("SPACEX DENIES IRAN CLAIM", "SPACEX"),
    ("MEASLES DEATHS AT RECORD LOW", "WHO"),
    ("FALKLANDS OIL BID REJECTED", "ITLOS"),
    ("KIM TO VISIT CHINA", "KCNA"),
    ("CONGRESS FACES DEC 11 DEADLINE", "AP"),
    ("BLACK FRIDAY SALES $13.1BN", "ADOBE"),
    ("ARSENAL 2-2 MAN CITY, VAR ROW", "SKY"),
    ("BEACH BOYS' MIKE LOVE DIES, 85", "AP"),
    ("OPEC+ MEETS, BRENT NEAR $96", "OPEC"),
    ("THANKSGIVING RUSH: 3M+ FLY", "TSA"),
    ("BBC STREAMING LEVY PLAN", "TELEGRAPH"),
    ("EBOLA TOLL PASSES 6,000", "WHO"),
    ("TRUMP TOKEN WLFI HALVES", "MARKETS"),
    ("HUNGER GAMES TOPS BOX OFFICE", "AP"),
    ("NEWHAM TEEN MURDER CHARGE", "GUARDIAN"),
]

# ---------------------------------------------------------------- layout
def draw_badge(c, x, y, label):
    col = BADGE_COLORS[label]
    w = int(text_w(label, 1.4)) + 10
    c.fill_rect(x, y, w, 15, col)
    draw_text(c, x + 5, y + 2, label, 1.4, (255, 255, 255))
    return w

def draw_card(c, x, y, w, h, card):
    scene, headline, body, badge, source = card
    c.fill_rect(x, y, w, h, CARD)
    c.rect(x, y, w, h, LINE, 1)
    SCENES[scene](c, x + 5, y + 5, w - 10, 48)
    hy = y + 58
    for i, ln in enumerate(wrap(headline, 2, w - 12)):
        draw_text(c, x + 6, hy + i * 17, ln, 2, INK)
    by = hy + 36
    for i, ln in enumerate(wrap(body, 1.3, w - 12)):
        draw_text(c, x + 6, by + i * 14, ln, 1.3, (60, 58, 52))
    bw = draw_badge(c, x + 6, y + h - 19, badge)
    draw_text(c, x + w - 6, y + h - 18, source, 1.4, GREY, align="right")

def draw_lead(c):
    x0, y0, x1 = 20, 102, 1004
    c.fill_rect(x0, y0, x1 - x0, 198, CARD)
    c.rect(x0, y0, x1 - x0, 198, LINE, 1)
    # left column
    lx = 36
    draw_text(c, lx, y0 + 10, "LEAD - MADRID", 2, RED)
    draw_text(c, lx, y0 + 32, "RIGHT WINS SPAIN", 5, INK)
    draw_text(c, lx, y0 + 72, "SANCHEZ CONCEDES", 5, INK)
    sub = ("SANCHEZ PHONED FEIJOO TO CONCEDE BEFORE 23:00, ENDING "
           "EIGHT YEARS OF SOCIALIST RULE. TURNOUT 79.5%. CONGRESS SITS 23 DEC.")
    for i, ln in enumerate(wrap(sub, 2, 524)):
        draw_text(c, lx, y0 + 118 + i * 18, ln, 2, (60, 58, 52))
    draw_text(c, lx, y0 + 176, "PP 132 + VOX 52 + UPN 2 = 186 OF 350", 1.8, INK)
    # right column: seat hemicycle, 350 seats
    cx, cy = 784, 262
    counts = [("PP", 132, BLUE), ("VOX", 52, GREEN), ("UPN", 2, GOLD),
              ("PSOE", 116, RED), ("OTHERS", 48, (150, 148, 140))]
    arcs = [50, 60, 70, 80, 90]            # seats per arc, inner to outer
    radii = [42, 57, 72, 87, 102]
    flat = []
    for name, n, col in counts:
        flat.extend([col] * n)
    idx = 0
    for arc_n, r in zip(arcs, radii):
        for k in range(arc_n):
            a = math.pi * (1 - (k + 0.5) / arc_n)   # 180 -> 0 deg
            px = int(round(cx + r * math.cos(a)))
            py = int(round(cy - r * math.sin(a)))
            c.disc(px, py, 3, flat[idx])
            idx += 1
    # seat bar
    bx, bw, by = 600, 368, 272
    pos = bx
    for name, n, col in counts:
        seg = int(round(bw * n / 350))
        c.fill_rect(pos, by, seg, 10, col)
        pos += seg
    c.rect(bx, by, bw, 10, LINE, 1)
    mx = bx + int(round(bw * 176 / 350))
    c.line(mx, by - 3, mx, by + 13, (255, 255, 255), 2)
    draw_text(c, 784, by + 16, "PP 132 - VOX 52 - UPN 2 - PSOE 116 - MAJORITY 176",
              1.4, INK, align="center")

def build():
    c = Canvas(W, H, PAPER)
    # masthead
    draw_text(c, 512, 12, "THE WORLD IN ONE DAY", 6, INK, align="center")
    draw_text(c, 512, 62, "SUNDAY 29 NOVEMBER 2026", 3, INK, align="center")
    c.fill_rect(20, 92, 984, 3, INK)
    c.fill_rect(20, 97, 984, 1, INK)
    draw_lead(c)
    # timeline strip
    tl = ("08:00 POLLS OPEN - 15:47 CYGNUS DOCKS - 19:00 POLLS CLOSE - "
          "21:21 SHENZHOU LANDS - 22:00 SANCHEZ CONCEDES")
    draw_text(c, 512, 306, tl, 1.5, (60, 58, 52), align="center")
    c.fill_rect(20, 326, 984, 1, LINE)
    # cards
    draw_text(c, 20, 332, "THE WORLD IN PICTURES - 12 STORIES", 2, INK)
    cw, ch, gx, gy = 240, 142, 8, 5
    for i, card in enumerate(CARDS):
        row, col = divmod(i, 4)
        draw_card(c, 20 + col * (cw + gx), 352 + row * (ch + gy), cw, ch, card)
    # also today
    ay = 352 + 3 * ch + 2 * gy + 6
    draw_text(c, 20, ay, "ALSO TODAY - 18 MORE", 2, INK)
    c.fill_rect(20, ay + 20, 984, 1, LINE)
    col_w = 320
    for i, (head, src) in enumerate(ALSO):
        col, row = divmod(i, 6)
        ix = 20 + col * (col_w + 12)
        iy = ay + 26 + row * 20
        c.fill_rect(ix, iy + 3, 6, 6, RED)
        draw_text(c, ix + 12, iy, head + " - " + src, 1.4, INK)
    # footer
    fy = ay + 26 + 6 * 20 + 6
    c.fill_rect(20, fy, 984, 1, LINE)
    draw_text(c, 20, fy + 8,
              "DATE CHECK: THIS PAGE IS SUNDAY 29 NOVEMBER 2026 ONLY.",
              1.5, INK)
    draw_text(c, 20, fy + 26,
              "NOT SATURDAY'S NEWS: TAIWAN'S NUCLEAR VOTE AND THE LOS ANGELES "
              "M5.0 QUAKE (28 NOV) ARE LEFT OUT.", 1.5, INK)
    draw_text(c, 20, fy + 44,
              "BADGES: OFFICIAL = AUTHORITY CONFIRMED - CONFIRMED = TWO SOURCES "
              "- REPORTED = AS REPORTED - CLAIM = UNVERIFIED", 1.4, GREY)
    draw_text(c, 512, fy + 62,
              "DRAWN FROM REPORTS BY EFE, BBC, AL JAZEERA, AP, REUTERS - 29 NOV 2026",
              1.4, GREY, align="center")
    return c

def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)

if __name__ == "__main__":
    main()
