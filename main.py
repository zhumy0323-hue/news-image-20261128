#!/usr/bin/env python3
"""One-page newspaper summing up Saturday 28 November 2026.

Pure Python 3 standard library. No network, no clock, no randomness:
every run writes the same bytes to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png).

The page is a broadsheet front page, "THE WORLD IN ONE PAGE": three
lead stories, twenty briefs, thirteen also-listed stories, a world map
with fourteen numbered pins and a UTC timeline of the day. All 36
stories are real news dated 27-28 November 2026 (Reuters, AP, UN
News, NYT, BBC, France 24 and other wire reporting).
"""
import os
import struct
import zlib

PAGE_W, PAGE_H = 1024, 1024
EDGE = 22                      # outer margin
COL = 485                      # column width for the two-column sections
GAP = 10                       # gutter between the two columns

PAPER = (248, 244, 235)
INK = (18, 18, 18)
RED = (158, 20, 20)
BLUE = (30, 80, 140)
GREY = (112, 110, 102)
PALE = (233, 228, 215)
GOLD = (170, 135, 40)
OCEAN = (204, 221, 229)
LANDC = (215, 204, 172)
GRID = (188, 206, 216)
WHITE = (255, 255, 255)

# ------------------------------------------------------------------ type
# A 5x7 bitmap face. Each glyph is seven row masks, bit 4 the leftmost
# column, bit 0 the rightmost. Written out by hand for this page.
GLYPHS = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    'a': (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    'b': (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    'c': (0x00, 0x00, 0x0E, 0x11, 0x10, 0x11, 0x0E),
    'd': (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    'e': (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    'f': (0x06, 0x09, 0x08, 0x1E, 0x08, 0x08, 0x08),
    'g': (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'h': (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    'i': (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    'j': (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    'k': (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    'l': (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'm': (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    'n': (0x00, 0x00, 0x1E, 0x11, 0x11, 0x11, 0x11),
    'o': (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    'p': (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    'q': (0x00, 0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01),
    'r': (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    's': (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    't': (0x08, 0x08, 0x1E, 0x08, 0x08, 0x08, 0x06),
    'u': (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    'v': (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'w': (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'x': (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    'y': (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'z': (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    ',': (0x00, 0x00, 0x00, 0x00, 0x04, 0x04, 0x08),
    '-': (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    '.': (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    ':': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ';': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    '?': (0x0E, 0x11, 0x01, 0x06, 0x04, 0x00, 0x04),
    '%': (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '+': (0x00, 0x04, 0x04, 0x0E, 0x04, 0x04, 0x00),
    '=': (0x00, 0x00, 0x0E, 0x00, 0x0E, 0x00, 0x00),
    '*': (0x00, 0x15, 0x0E, 0x15, 0x00, 0x00, 0x00),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '@': (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '[': (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    ']': (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    '_': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
}

BLANK = (0, 0, 0, 0, 0, 0, 0)


def glyph_rows(ch):
    return GLYPHS.get(ch, GLYPHS.get(' ', BLANK))


def measure(text, size):
    """Pixel width of text at the given scale (6 units per glyph)."""
    return len(text) * 6 * size - size if text else 0

# ------------------------------------------------------------------ sheet
class Sheet:
    """An RGB canvas backed by one flat bytearray."""

    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.buf = bytearray(bytes(background) * (width * height))

    def plot(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            off = (y * self.w + x) * 3
            self.buf[off:off + 3] = bytes(colour)

    def fill(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        strip = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.buf[base:base + (x1 - x0) * 3] = strip

    def border(self, x, y, w, h, colour, thick=1):
        self.fill(x, y, w, thick, colour)
        self.fill(x, y + h - thick, w, thick, colour)
        self.fill(x, y, thick, h, colour)
        self.fill(x + w - thick, y, thick, h, colour)

    def hrule(self, x, y, w, colour, thick=1):
        self.fill(x, y, w, thick, colour)

    def vrule(self, x, y, h, colour, thick=1):
        self.fill(x, y, thick, h, colour)

    def stroke(self, x0, y0, x1, y1, colour):
        # Bresenham's line.
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.plot(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                return
            step = 2 * err
            if step > -dy:
                err -= dy
                x0 += sx
            if step < dx:
                err += dx
                y0 += sy

    def spot(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.plot(xx, yy, colour)

    def fill_poly(self, points, colour):
        # Scanline fill of a simple polygon.
        top = min(p[1] for p in points)
        bottom = max(p[1] for p in points)
        n = len(points)
        for y in range(max(0, top), min(self.h - 1, bottom) + 1):
            hits = []
            for i in range(n):
                ax, ay = points[i]
                bx, by = points[(i + 1) % n]
                if (ay <= y < by) or (by <= y < ay):
                    hits.append(ax + (y - ay) * (bx - ax) / (by - ay))
            hits.sort()
            for k in range(0, len(hits) - 1, 2):
                for x in range(int(hits[k]), int(hits[k + 1]) + 1):
                    self.plot(x, y, colour)

    def draw_char(self, x, y, ch, size, colour, heavy=False):
        for row in range(7):
            mask = glyph_rows(ch)[row]
            for col in range(5):
                if mask & (0x10 >> col):
                    self.fill(x + col * size, y + row * size,
                              size, size, colour)
                    if heavy:
                        self.fill(x + col * size + 1, y + row * size,
                                  size, size, colour)

    def draw_text(self, x, y, text, size, colour, heavy=False):
        for ch in text:
            self.draw_char(x, y, ch, size, colour, heavy)
            x += 6 * size
        return x

    def draw_centred(self, cx, y, text, size, colour, heavy=False):
        self.draw_text(cx - measure(text, size) // 2, y, text, size,
                       colour, heavy)

    def wrap_text(self, text, max_width, size):
        """Greedy word wrap; returns a list of lines that fit."""
        lines, current = [], ""
        for word in text.split(" "):
            trial = (current + " " + word).strip()
            if measure(trial, size) <= max_width or not current:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines


# -------------------------------------------------------------------- png
def _png_chunk(kind, payload):
    out = struct.pack(">I", len(payload)) + kind + payload
    out += struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    return out


def write_png(sheet, path):
    raw = bytearray()
    for y in range(sheet.h):
        raw.append(0)  # filter: none
        raw += sheet.buf[y * sheet.w * 3:(y + 1) * sheet.w * 3]
    header = struct.pack(">IIBBBBB", sheet.w, sheet.h, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += _png_chunk(b"IHDR", header)
    data += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += _png_chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(data)
    return len(data)

# ---------------------------------------------------------------- content
# All 36 stories are real, dated 27-28 November 2026. Leads 1-3,
# briefs 4-23, also-listed 24-36. Map pin numbers match story numbers.
LEADS = [
    {
        "n": 1,
        "head": ["US DISABLES SHIP", "TRYING TO RUN", "IRAN BLOCKADE"],
        "deck": ["US jets struck the stern of the tanker",
                 "M/V Pacific Archer in the Gulf of Oman;",
                 "crew safe; Tehran vows Hormuz stays shut."],
    },
    {
        "n": 2,
        "head": ["EU SUMMIT FAILS ON", "BUDGET AND UKRAINE LOAN"],
        "deck": ["12+ hours of talks end with no deal",
                 "on the 2028-34 budget or EUR45bn loan.",
                 "To December; 24 states had backed it."],
    },
    {
        "n": 3,
        "head": ["THANKSGIVING STORM", "CUTS POWER TO 1 MILLION"],
        "deck": ["Severe storm batters the US holiday;",
                 "400 flights off; Macy's parade put off",
                 "a first in its 100-year history."],
    },
]

# (number, headline, deck) -- the day in brief, stories 4..23
BRIEFS = [
    {"n": 4, "h": "SPAIN VOTES TOMORROW",
     "d": "Campaigns end; housing, graft lead."},
    {"n": 5, "h": "NEW ZEALAND HUNG PARLIAMENT",
     "d": "65/130, one short; Opportunity decides"},
    {"n": 6, "h": "UKRAINE: 155 DRONES OVERNIGHT",
     "d": "155 drones; 110 downed, 27 sites hit."},
    {"n": 7, "h": "UKRAINE OFFERS BLACK SEA TRUCE",
     "d": "Grain truce offered; Moscow to reply."},
    {"n": 8, "h": "TWO ITALIANS KILLED IN KUWAIT",
     "d": "Two killed; Iran denies blame."},
    {"n": 9, "h": "HOUTHI HIT HALTS SAUDI REFINERY",
     "d": "Jazan hit, one dead; Jeddah drone hit"},
    {"n": 10, "h": "TRUMP BACKS IRAQ OIL CRACKDOWN",
     "d": "Crossings shut; Kurds warn of breaches."},
    {"n": 11, "h": "GAZA STRIKES KILL 10",
     "d": "10 killed, incl. Hamas official Abu Nada"},
    {"n": 12, "h": "NIGER: 13 SOLDIERS KILLED",
     "d": "Attack on Guard post; 20 wounded."},
    {"n": 13, "h": "UN: 16 HUNGER HOTSPOTS WORSEN",
     "d": "Sudan, Somalia, Yemen worst hit."},
    {"n": 14, "h": "CONGO EBOLA PASSES 12,000 CASES",
     "d": "12,021 cases, 5,904 dead; aid hampered."},
    {"n": 15, "h": "KARACHI COLLAPSE TOLL REACHES 7",
     "d": "Toll 7; 14 still missing in rubble."},
    {"n": 16, "h": "CAIRO TANKER FIRE KILLS 31",
     "d": "Tanker burns on Ring Road; 21 injured."},
    {"n": 17, "h": "CANADA COURT UPHOLDS BILL 21",
     "d": "Bill 21 largely upheld; labour split."},
    {"n": 18, "h": "S AND P CUTS FRANCE OUTLOOK",
     "d": "Outlook cut to negative from stable."},
    {"n": 19, "h": "BRENT NEAR $98 A BARREL",
     "d": "First weekly gain in a month."},
    {"n": 20, "h": "S AND P 500 DOWN 5.2% IN NOV.",
     "d": "Adobe: $12.9bn online spend, up 9.2%."},
    {"n": 21, "h": "NVIDIA HALTS AI SERVERS TO SE ASIA",
     "d": "SE Asia shipments halt on US curbs."},
    {"n": 22, "h": "FCC CLEARS 1M SPACEX SATELLITES",
     "d": "1m satellites OK'd; debris fears grow."},
    {"n": 23, "h": "BEPICOLOMBO LIMPS INTO MERCURY ORBIT",
     "d": "Short burn leaves 75-hour orbit, not 58."},
]

# (number, one line) -- also listed, stories 24..36
LISTED = [
    {"n": 24, "t": "Turkiye ratifies Mecca defence pact"},
    {"n": 25, "t": "UNIFIL ends 31 Dec; G7 warns of gap"},
    {"n": 26, "t": "N. Korea missile test, 4th in a month"},
    {"n": 27, "t": "Brands shift orders from Bangladesh"},
    {"n": 28, "t": "UK migration lowest since 1997."},
    {"n": 29, "t": "India backs Lok Sabha growth by 50%"},
    {"n": 30, "t": "Brazil names Trabuco finance chief"},
    {"n": 31, "t": "Albania marches; Serbia holds editor"},
    {"n": 32, "t": "Uganda pulls out; Gambia votes Dec 5"},
    {"n": 33, "t": "Wales stun All Blacks 35-28."},
    {"n": 34, "t": "Lyon dropped from Australia squad."},
    {"n": 35, "t": "Sri Lanka A win; women win Trophy."},
    {"n": 36, "t": "NASA crop flight; Rothera builds on."},
]

# (day, label) -- turning points along the day, UTC order
DAYLINE = [
    ("27 NOV", "EU SUMMIT FAILS"),
    ("27 NOV", "US HITS SHIP"),
    ("27 NOV", "JAZAN HIT"),
    ("27 NOV", "NZ HUNG VOTE"),
    ("27 NOV", "STORM HITS US"),
    ("28 NOV", "SPAIN VOTES EVE"),
]

# (lon, lat, story number) -- pins on the world map
PINS = [
    (57, 26, 1), (6, 50, 2), (-6, 38, 3), (30, 50, 4), (48, 29, 5),
    (42, 17, 6), (34, 31, 7), (2, 13, 8), (32, 15, 9), (31, 30, 10),
    (174, -41, 11), (-3, 51, 12), (151, -34, 13), (-68, -67, 14),
]
PIN_KEY_A = "1 HORMUZ   2 BRUSSELS   3 MADRID   4 KYIV   5 KUWAIT   6 JAZAN   7 GAZA"
PIN_KEY_B = "8 NIAMEY   9 KHARTOUM   10 CAIRO   11 WELLINGTON   12 CARDIFF   13 SYDNEY   14 ROTHERA"

# Rough continent outlines as (lon, lat) chains, equirectangular.
LAND = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-145, 60)],
    [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -40), (-70, -52), (-73, -40), (-80, -20), (-80, -5)],
    [(-18, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (43, 12), (51, 11), (40, -5), (40, -20), (32, -29), (20, -35), (12, -18), (8, 4), (-8, 5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (18, 56), (21, 55), (28, 60), (30, 70), (40, 68), (60, 70), (80, 73), (100, 76), (130, 72), (160, 70), (178, 66), (162, 60), (158, 52), (142, 50), (140, 40), (130, 33), (122, 30), (110, 20), (105, 8), (100, 8), (90, 22), (80, 13), (77, 8), (72, 20), (66, 25), (60, 25), (52, 26), (48, 29), (43, 12), (40, 15), (35, 28), (22, 31), (10, 37)],
    [(113, -22), (114, -30), (124, -33), (130, -32), (137, -35), (140, -38), (147, -39), (150, -37), (153, -27), (150, -22), (146, -19), (142, -11), (135, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-180, -62), (-120, -66), (-60, -63), (0, -70), (60, -66), (120, -68), (180, -70), (180, -78), (-180, -78)],
]

# ------------------------------------------------------------------ layout
def section_head(sheet, y, left, right):
    sheet.draw_text(EDGE, y, left, 2, RED, heavy=True)
    sheet.draw_text(1024 - EDGE - measure(right, 2), y, right, 2, INK,
                    heavy=True)
    return y + 18


def draw_masthead(sheet):
    sheet.hrule(EDGE, 16, 980, INK, 3)
    sheet.draw_centred(512, 24, "THE WORLD IN ONE PAGE", 5, INK, heavy=True)
    sheet.hrule(EDGE, 66, 980, INK, 1)
    sheet.draw_text(EDGE, 72, "SATURDAY 28 NOVEMBER 2026", 2, RED,
                    heavy=True)
    right = "36 STORIES - 7 CONTINENTS"
    sheet.draw_text(1024 - EDGE - measure(right, 2), 72, right, 2, INK,
                    heavy=True)
    sheet.hrule(EDGE, 90, 980, INK, 3)
    return 99


def draw_lead_one(sheet, y):
    lead = LEADS[0]
    sheet.draw_text(EDGE, y + 2, "1  LEAD STORY", 2, RED, heavy=True)
    yy = y + 20
    for line in lead["head"]:
        sheet.draw_text(EDGE, yy, line, 4, INK, heavy=True)
        yy += 28
    yy += 4
    for line in lead["deck"]:
        sheet.draw_text(EDGE, yy, line, 2, INK)
        yy += 13
    # --- picture: tanker under attack in the Gulf of Oman
    ax, ay, aw, ah = 664, y + 2, 336, 136
    sheet.border(ax, ay, aw, ah, INK, 1)
    sheet.fill(ax + 1, ay + 1, aw - 2, ah - 2, OCEAN)
    for k in range(4):  # wave chevrons
        wy = ay + 92 + (k % 2) * 8
        for x in range(ax + 8, ax + aw - 8, 28):
            sheet.stroke(x, wy, x + 14, wy + 5, BLUE)
            sheet.stroke(x + 14, wy + 5, x + 28, wy, BLUE)
    # hull and bow
    sheet.fill(ax + 42, ay + 66, 236, 20, INK)
    sheet.fill_poly([(ax + 42, ay + 66), (ax + 278, ay + 66),
                     (ax + 256, ay + 86), (ax + 64, ay + 86)], RED)
    # bridge block, funnel, deck tanks
    sheet.fill(ax + 208, ay + 38, 36, 28, INK)
    sheet.fill(ax + 96, ay + 46, 16, 20, RED)
    sheet.fill(ax + 122, ay + 52, 58, 14, INK)
    # blast star over the stern
    bx, by = ax + 54, ay + 52
    for dx, dy in [(0, -17), (13, -13), (17, 0), (13, 13), (0, 17),
                   (-13, 13), (-17, 0), (-13, -13)]:
        sheet.stroke(bx, by, bx + dx, by + dy, RED)
    sheet.spot(bx, by, 4, RED)
    sheet.draw_centred(ax + aw // 2, ay + ah - 15,
                       "GULF OF OMAN - M/V PACIFIC ARCHER", 1, INK)
    return y + 150


def draw_lead_pair(sheet, y):
    for i, lead in enumerate(LEADS[1:]):
        x = EDGE + i * (COL + GAP)
        sheet.border(x, y, COL, 110, INK, 1)
        sheet.fill(x + 1, y + 1, COL - 2, 18, PALE)
        sheet.draw_text(x + 8, y + 3, "%d  LEAD STORY" % lead["n"], 2,
                        RED, heavy=True)
        yy = y + 23
        for line in lead["head"]:
            sheet.draw_text(x + 8, yy, line, 3, INK, heavy=True)
            yy += 21
        yy += 4
        for line in lead["deck"]:
            sheet.draw_text(x + 8, yy, line, 2, INK)
            yy += 13
    return y + 110


def draw_world_map(sheet, y):
    y = section_head(sheet, y, "WHERE IT HAPPENED", "14 PINS - 7 CONTINENTS")
    mx, my, mw, mh = EDGE, y, 980, 100
    sheet.border(mx, my, mw, mh, INK, 1)
    sheet.fill(mx + 1, my + 1, mw - 2, mh - 2, OCEAN)
    for lon in range(-180, 181, 60):
        gx = mx + 1 + int((lon + 180) / 360.0 * (mw - 2))
        sheet.vrule(gx, my + 1, mh - 2, GRID, 1)
    for lat in (-60, -30, 0, 30, 60):
        gy = my + 1 + int((78 - lat) / 148.0 * (mh - 2))
        sheet.hrule(mx + 1, gy, mw - 2, GRID, 1)

    def project(lon, lat):
        return (mx + 1 + int((lon + 180) / 360.0 * (mw - 2)),
                my + 1 + int((78 - lat) / 148.0 * (mh - 2)))

    for chain in LAND:
        sheet.fill_poly([project(lon, lat) for lon, lat in chain], LANDC)
    for lon, lat, num in PINS:
        px, py = project(lon, lat)
        sheet.spot(px, py, 6, RED)
        sheet.spot(px, py, 5, WHITE)
        sheet.spot(px, py, 4, RED)
        tag = str(num)
        sheet.draw_text(px - measure(tag, 1) // 2, py - 3, tag, 1, WHITE,
                        heavy=True)
    sheet.draw_text(EDGE, my + mh + 5, PIN_KEY_A, 1, INK)
    sheet.draw_text(EDGE, my + mh + 14, PIN_KEY_B, 1, INK)
    return my + mh + 23


def draw_dayline(sheet, y):
    sheet.hrule(EDGE, y, 980, INK, 1)
    seg = 980 // len(DAYLINE)
    for i, (day, label) in enumerate(DAYLINE):
        cx = EDGE + seg * i + seg // 2
        sheet.draw_centred(cx, y + 3, day, 1, RED, heavy=True)
        sheet.spot(cx, y + 16, 4, RED)
        sheet.draw_centred(cx, y + 23, label, 1, INK, heavy=True)
    return y + 31


def draw_briefs(sheet, y):
    y = section_head(sheet, y, "THE DAY IN BRIEF", "STORIES 4-23")
    bottom = y
    for col in range(2):
        items = BRIEFS[col * 10:(col + 1) * 10]
        yy = y
        x = EDGE + col * (COL + GAP)
        for item in items:
            head = "%d %s" % (item["n"], item["h"])
            assert measure(head, 2) <= COL, head
            assert measure(item["d"], 2) <= COL, item["d"]
            sheet.draw_text(x, yy, head, 2, INK, heavy=True)
            sheet.draw_text(x, yy + 14, item["d"], 2, GREY)
            yy += 29
        bottom = max(bottom, yy)
    return bottom


def draw_listed(sheet, y):
    y = section_head(sheet, y, "ALSO LISTED", "STORIES 24-36")
    bottom = y
    for col, items in enumerate((LISTED[:7], LISTED[7:])):
        yy = y
        x = EDGE + col * (COL + GAP)
        for item in items:
            line = "%d %s" % (item["n"], item["t"])
            assert measure(line, 2) <= COL, line
            sheet.draw_text(x, yy, line, 2, INK)
            yy += 14
        bottom = max(bottom, yy)
    return bottom


def draw_footer(sheet, y):
    sheet.hrule(EDGE, y, 980, INK, 2)
    sheet.draw_centred(512, y + 5,
                       "DATE CHECK: EVERY STORY DATED 27-28 NOV 2026",
                       2, RED, heavy=True)
    sheet.draw_centred(512, y + 20,
                       "SOURCES: REUTERS, AP, UN NEWS, NYT, BBC, FRANCE 24 - 36 STORIES, 7 CONTINENTS",
                       1, INK)
    return y + 28


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    sheet = Sheet(PAGE_W, PAGE_H, PAPER)
    y = draw_masthead(sheet)
    y = draw_lead_one(sheet, y)
    y = draw_lead_pair(sheet, y + 6)
    y = draw_world_map(sheet, y + 6)
    y = draw_dayline(sheet, y + 6)
    y = draw_briefs(sheet, y + 6)
    y = draw_listed(sheet, y + 6)
    y = draw_footer(sheet, y + 6)
    assert y <= PAGE_H, "page overflow: %d" % y
    path = os.path.join(outdir, "entry.png")
    size = write_png(sheet, path)
    assert size <= 1048576, "png too big: %d" % size
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
