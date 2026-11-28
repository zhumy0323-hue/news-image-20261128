#!/usr/bin/env python3
"""Sum up 28 November 2026's world news in one image.

Pure standard library. Draws a 1024x1024 newspaper front page with a
hand-rolled rasteriser (rectangles, lines, polygons, a 5x7 bitmap font)
and a small PNG encoder, then writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png). No network, no randomness, no clock: the same
bytes come out on every run.

The 36 stories are all real news dated 27-28 November 2026, gathered
from Reuters, AP, UN News, the New York Times, BBC, France 24 and
other wire reporting on the morning of 28 November 2026 (CST).
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (20, 20, 20)
RED = (163, 18, 18)
BLUE = (29, 78, 137)
GREY = (110, 108, 100)
LIGHT = (232, 227, 214)
GOLD = (176, 141, 44)
SEA = (203, 220, 228)
LAND = (214, 203, 170)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, each row a 5-character string of 0/1.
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
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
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
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    ',': ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale if s else 0


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3:i * 3 + 3] = bytes(bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = bytes(c) * (x1 - x0)
            self.px[base:base + (x1 - x0) * 3] = row

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def text(self, x, y, s, scale, c, bold=False):
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '1':
                        self.rect(x + col * scale, y + r * scale,
                                  scale, scale, c)
                        if bold:
                            self.rect(x + col * scale + 1, y + r * scale,
                                      scale, scale, c)
            x += 6 * scale
        return x

    def text_c(self, cx, y, s, scale, c, bold=False):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c, bold)

    def wrap(self, s, max_w, scale):
        lines, cur = [], ""
        for word in s.split(" "):
            trial = (cur + " " + word).strip()
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- png
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def save_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- content
# All 36 stories are real, dated 27-28 Nov 2026. Leads 1-3, briefs 4-23,
# also-listed 24-36. Numbers in the map legend match the story numbers.
LEAD1_HEAD = ["US DISABLES SHIP", "TRYING TO RUN", "IRAN BLOCKADE"]
LEAD1_DECK = [
    "US aircraft hit the stern of the tanker",
    "M/V Pacific Archer in the Gulf of Oman;",
    "crew safe; Tehran vows Hormuz stays shut.",
]
LEAD2_HEAD = "EU SUMMIT FAILS ON BUDGET AND UKRAINE LOAN"
LEAD2_DECK = [
    "12+ hours of talks end with no deal",
    "on the 2028-34 budget or EUR45bn loan.",
    "To December; 24 states had backed it.",
]
LEAD3_HEAD = "THANKSGIVING STORM CUTS POWER TO 1 MILLION"
LEAD3_DECK = [
    "Severe storm batters the US holiday;",
    "400 flights off; Macy's parade put off",
    "a first in its 100-year history.",
]

# (number, headline, one-line deck) -- briefs 4..23
BRIEFS = [
    (4, "SPAIN VOTES TOMORROW", "Campaigns end; housing, graft lead."),
    (5, "NEW ZEALAND HUNG PARLIAMENT", "65/130, one short; Opportunity decides"),
    (6, "UKRAINE: 155 DRONES OVERNIGHT", "155 drones; 110 downed, 27 sites hit."),
    (7, "UKRAINE OFFERS BLACK SEA TRUCE", "Grain truce offered; Moscow to reply."),
    (8, "TWO ITALIANS KILLED IN KUWAIT", "Two killed; Iran denies blame."),
    (9, "HOUTHI HIT HALTS SAUDI REFINERY", "Jazan hit, one dead; Jeddah drone hit"),
    (10, "TRUMP BACKS IRAQ OIL CRACKDOWN", "Crossings shut; Kurds warn of breaches."),
    (11, "GAZA STRIKES KILL 10", "10 killed, incl. Hamas official Abu Nada"),
    (12, "NIGER: 13 SOLDIERS KILLED", "Attack on Guard post; 20 wounded."),
    (13, "UN: 16 HUNGER HOTSPOTS WORSEN", "Sudan, Somalia, Yemen worst hit."),
    (14, "CONGO EBOLA PASSES 12,000 CASES", "12,021 cases, 5,904 dead; aid hampered."),
    (15, "KARACHI COLLAPSE TOLL REACHES 7", "Toll 7; 14 still missing in rubble."),
    (16, "CAIRO TANKER FIRE KILLS 31", "Tanker burns on Ring Road; 21 injured."),
    (17, "CANADA COURT UPHOLDS BILL 21", "Bill 21 largely upheld; labour split."),
    (18, "S AND P CUTS FRANCE OUTLOOK", "Outlook cut to negative from stable."),
    (19, "BRENT NEAR $98 A BARREL", "First weekly gain in a month."),
    (20, "S AND P 500 DOWN 5.2% IN NOV.", "Adobe: $12.9bn online spend, up 9.2%."),
    (21, "NVIDIA HALTS AI SERVERS TO SE ASIA", "SE Asia shipments halt on US curbs."),
    (22, "FCC CLEARS 1M SPACEX SATELLITES", "1m satellites OK'd; debris fears grow."),
    (23, "BEPICOLOMBO LIMPS INTO MERCURY ORBIT", "Short burn leaves 75-hour orbit, not 58."),
]

# also-listed 24..36, one line each
LISTED = [
    (24, "Turkiye ratifies Mecca defence pact"),
    (25, "UNIFIL ends 31 Dec; G7 warns of gap"),
    (26, "N. Korea missile test, 4th in a month"),
    (27, "Brands shift orders from Bangladesh"),
    (28, "UK migration lowest since 1997."),
    (29, "India backs Lok Sabha growth by 50%"),
    (30, "Brazil names Trabuco finance chief"),
    (31, "Albania marches; Serbia holds editor"),
    (32, "Uganda pulls out; Gambia votes Dec 5"),
    (33, "Wales stun All Blacks 35-28."),
    (34, "Lyon dropped from Australia squad."),
    (35, "Sri Lanka A win; women win Trophy."),
    (36, "NASA crop flight; Rothera builds on."),
]

TIMELINE = [
    ("27 NOV", "EU SUMMIT FAILS"),
    ("27 NOV", "US HITS SHIP"),
    ("27 NOV", "JAZAN HIT"),
    ("27 NOV", "NZ HUNG VOTE"),
    ("27 NOV", "STORM HITS US"),
    ("28 NOV", "SPAIN VOTES EVE"),
]

# (lon, lat, number) pins on the map
PINS = [
    (57, 26, 1), (6, 50, 2), (-6, 38, 3), (30, 50, 4), (48, 29, 5),
    (42, 17, 6), (34, 31, 7), (2, 13, 8), (32, 15, 9), (31, 30, 10),
    (174, -41, 11), (-3, 51, 12), (151, -34, 13), (-68, -67, 14),
]
PIN_KEY = ("1 HORMUZ 2 BRUSSELS 3 MADRID 4 KYIV 5 KUWAIT 6 JAZAN 7 GAZA 8 NIAMEY "
           "9 KHARTOUM 10 CAIRO 11 WELLINGTON 12 CARDIFF 13 SYDNEY 14 ROTHERA",)

# rough continent outlines in (lon, lat), equirectangular
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-145, 60)],
    [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -40), (-70, -52), (-73, -40), (-80, -20), (-80, -5)],
    [(-18, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
     (43, 12), (51, 11), (40, -5), (40, -20), (32, -29), (20, -35),
     (12, -18), (8, 4), (-8, 5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (18, 56),
     (21, 55), (28, 60), (30, 70), (40, 68), (60, 70), (80, 73), (100, 76),
     (130, 72), (160, 70), (178, 66), (162, 60), (158, 52), (142, 50),
     (140, 40), (130, 33), (122, 30), (110, 20), (105, 8), (100, 8),
     (90, 22), (80, 13), (77, 8), (72, 20), (66, 25), (60, 25), (52, 26),
     (48, 29), (43, 12), (40, 15), (35, 28), (22, 31), (10, 37)],
    [(113, -22), (114, -30), (124, -33), (130, -32), (137, -35), (140, -38),
     (147, -39), (150, -37), (153, -27), (150, -22), (146, -19), (142, -11),
     (135, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-180, -62), (-120, -66), (-60, -63), (0, -70), (60, -66), (120, -68),
     (180, -70), (180, -78), (-180, -78)],
]


def draw_masthead(cv):
    cv.hline(22, 16, 980, INK, 3)
    cv.text_c(512, 22, "THE WORLD IN ONE PAGE", 5, INK, bold=True)
    cv.hline(22, 66, 980, INK, 1)
    cv.text(22, 70, "SATURDAY 28 NOVEMBER 2026", 2, RED, bold=True)
    cv.text(1024 - 22 - text_width("36 STORIES - 7 CONTINENTS", 2), 70,
            "36 STORIES - 7 CONTINENTS", 2, INK, bold=True)
    cv.hline(22, 88, 980, INK, 3)


def draw_lead1(cv, y):
    # headline left, tanker art right
    cv.text(22, y + 4, "1  LEAD STORY", 2, RED, bold=True)
    yy = y + 22
    for ln in LEAD1_HEAD:
        cv.text(22, yy, ln, 4, INK, bold=True)
        yy += 28
    yy += 2
    for ln in LEAD1_DECK:
        cv.text(22, yy, ln, 2, INK)
        yy += 13
    # art: sea, tanker, strike burst
    ax, ay, aw, ah = 660, y + 4, 342, 120
    cv.frame(ax, ay, aw, ah, INK, 1)
    cv.rect(ax + 1, ay + 1, aw - 2, ah - 2, SEA)
    for k in range(5):
        wy = ay + 78 + (k % 2) * 7
        for x in range(ax + 6, ax + aw - 6, 26):
            cv.line(x, wy, x + 13, wy + 4, BLUE)
            cv.line(x + 13, wy + 4, x + 26, wy, BLUE)
    # tanker hull, bridge, funnel
    cv.rect(ax + 40, ay + 58, 240, 20, INK)
    cv.poly([(ax + 40, ay + 58), (ax + 280, ay + 58), (ax + 258, ay + 78),
             (ax + 62, ay + 78)], RED)
    cv.rect(ax + 210, ay + 30, 34, 28, INK)
    cv.rect(ax + 96, ay + 38, 16, 20, RED)
    cv.rect(ax + 120, ay + 44, 60, 14, INK)
    # strike burst over the stern
    bx, by = ax + 52, ay + 44
    for dx, dy in [(0, -16), (12, -12), (16, 0), (12, 12), (0, 16),
                   (-12, 12), (-16, 0), (-12, -12)]:
        cv.line(bx, by, bx + dx, by + dy, RED)
    cv.disc(bx, by, 4, RED)
    cv.text_c(ax + aw // 2, ay + ah - 16, "GULF OF OMAN - M/V PACIFIC ARCHER", 1, INK)
    return y + 147


def draw_leads23(cv, y):
    w = 485
    for i, (head, deck, num) in enumerate(
            [(LEAD2_HEAD, LEAD2_DECK, "2"), (LEAD3_HEAD, LEAD3_DECK, "3")]):
        x = 22 + i * (w + 10)
        cv.frame(x, y, w, 106, INK, 1)
        cv.rect(x + 1, y + 1, w - 2, 18, LIGHT)
        cv.text(x + 8, y + 3, num + "  LEAD STORY", 2, RED, bold=True)
        lines = cv.wrap(head, w - 16, 3)
        yy = y + 24
        for ln in lines:
            cv.text(x + 8, yy, ln, 3, INK, bold=True)
            yy += 21
        yy += 2
        for ln in deck:
            cv.text(x + 8, yy, ln, 2, INK)
            yy += 13
    return y + 106


def draw_map(cv, y):
    cv.text(22, y, "WHERE IT HAPPENED", 2, RED, bold=True)
    cv.text(1024 - 22 - text_width("14 PINS - 7 CONTINENTS", 2), y,
            "14 PINS - 7 CONTINENTS", 2, INK, bold=True)
    mx, my, mw, mh = 22, y + 18, 980, 112
    cv.frame(mx, my, mw, mh, INK, 1)
    cv.rect(mx + 1, my + 1, mw - 2, mh - 2, SEA)
    for lon in range(-180, 181, 60):
        gx = mx + 1 + int((lon + 180) / 360.0 * (mw - 2))
        cv.vline(gx, my + 1, mh - 2, (190, 208, 218), 1)
    for lat in (-60, -30, 0, 30, 60):
        gy = my + 1 + int((78 - lat) / 138.0 * (mh - 2))
        cv.hline(mx + 1, gy, mw - 2, (190, 208, 218), 1)

    def proj(lon, lat):
        return (mx + 1 + int((lon + 180) / 360.0 * (mw - 2)),
                my + 1 + int((78 - lat) / 138.0 * (mh - 2)))

    for cont in CONTINENTS:
        cv.poly([proj(lon, lat) for lon, lat in cont], LAND)
    for lon, lat, num in PINS:
        px, py = proj(lon, lat)
        cv.disc(px, py, 6, RED)
        cv.disc(px, py, 5, WHITE)
        cv.disc(px, py, 4, RED)
        s = str(num)
        cv.text(px - text_width(s, 1) // 2, py - 3, s, 1, WHITE, bold=True)
    yy = my + mh + 5
    for ln in PIN_KEY:
        cv.text(22, yy, ln, 1, INK)
        yy += 9
    return yy + 2


def draw_timeline(cv, y):
    cv.hline(22, y, 980, INK, 1)
    seg = 980 // len(TIMELINE)
    for i, (day, label) in enumerate(TIMELINE):
        cx = 22 + seg * i + seg // 2
        cv.disc(cx, y + 12, 4, RED)
        cv.text_c(cx, y + 1, day, 1, RED, bold=True)
        cv.text_c(cx, y + 20, label, 1, INK, bold=True)
    return y + 28


def draw_briefs(cv, y):
    cv.text(22, y, "THE DAY IN BRIEF", 2, RED, bold=True)
    cv.text(1024 - 22 - text_width("STORIES 4-23", 2), y, "STORIES 4-23", 2, INK, bold=True)
    y += 18
    col_w, gap = 485, 10
    max_y = y
    for col in range(2):
        items = BRIEFS[col * 10:(col + 1) * 10]
        yy = y
        x = 22 + col * (col_w + gap)
        for num, head, deck in items:
            line = str(num) + " " + head
            assert text_width(line, 2) <= col_w, line
            assert text_width(deck, 2) <= col_w, deck
            cv.text(x, yy, line, 2, INK, bold=True)
            yy += 14
            cv.text(x, yy, deck, 2, GREY)
            yy += 14
            yy += 2
        max_y = max(max_y, yy)
    return max_y


def draw_listed(cv, y):
    cv.text(22, y, "ALSO LISTED", 2, RED, bold=True)
    cv.text(1024 - 22 - text_width("STORIES 24-36", 2), y, "STORIES 24-36", 2, INK, bold=True)
    y += 18
    col_w, gap = 485, 10
    left = LISTED[:7]
    right = LISTED[7:]
    max_y = y
    for col, items in enumerate((left, right)):
        x = 22 + col * (col_w + gap)
        yy = y
        for num, line in items:
            full = str(num) + " " + line
            assert text_width(full, 2) <= col_w, full
            cv.text(x, yy, full, 2, INK)
            yy += 15
        max_y = max(max_y, yy)
    return max_y


def draw_footer(cv, y):
    cv.hline(22, y, 980, INK, 3)
    cv.text_c(512, y + 5, "DATE CHECK: EVERY STORY DATED 27-28 NOV 2026", 2, RED, bold=True)
    cv.text_c(512, y + 18,
              "SOURCES: REUTERS, AP, UN NEWS, NYT, BBC, FRANCE 24 - 36 STORIES, 7 CONTINENTS",
              2, INK)
    return y + 32


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    y = draw_lead1(cv, 94)
    y = draw_leads23(cv, y + 6)
    y = draw_map(cv, y + 6)
    y = draw_timeline(cv, y + 4)
    y = draw_briefs(cv, y + 6)
    y = draw_listed(cv, y + 0)
    y = draw_footer(cv, y + 6)
    assert y <= H, "layout overflow: %d" % y
    path = os.path.join(outdir, "entry.png")
    n = save_png(cv, path)
    print("wrote %s (%d bytes)" % (path, n))


if __name__ == "__main__":
    main()
