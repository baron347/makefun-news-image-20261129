#!/usr/bin/env python3
"""news-image-20261129: "Sum up 29 November's world news in one image".

Deterministic program (Python 3.13 standard library only, no network, no
clock, no randomness). Renders a 1024x1024 PNG poster of the 36 verified
stories of 29 November 2026 (00:00-23:59 UTC) and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Run twice -> byte-identical output (pure function of the constants below).

Content: researched 30 Nov 2026 from Reuters / AP / BBC / AFP / Al Jazeera.
Every story below is dated 29 Nov 2026 UTC; stories from other days were
deliberately excluded and are listed in the DATE CHECK footer of the image.
Labels: CONFIRMED = verified by a primary source; CLAIM = one party's claim,
not independently verified.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
BG = (11, 29, 51)        # deep navy
PANEL = (18, 41, 63)     # panel navy
PANEL2 = (23, 52, 79)    # lighter panel
GOLD = (242, 183, 5)
WHITE = (244, 246, 248)
MUTED = (165, 190, 212)
SKY = (127, 179, 213)
GREEN = (46, 204, 113)   # CONFIRMED
RED = (231, 76, 60)      # CLAIM
LAND = (58, 110, 138)
SEA = (13, 38, 64)
INK = (8, 20, 36)

# ------------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows, 5 bits each (MSB = left pixel). Lowercase maps to upper.
_FONT = {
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
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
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
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    '-': (0, 0, 0, 0x0E, 0, 0, 0),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '+': (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    '%': (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '?': (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '"': (0x0A, 0x0A, 0, 0, 0, 0, 0),
    '*': (0, 0x15, 0x0E, 0x15, 0, 0, 0),
    '_': (0, 0, 0, 0, 0, 0, 0x1F),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    '@': (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
}


def glyph(ch):
    return _FONT.get(ch.upper(), _FONT['?'])


def text_width(s, scale):
    return len(s) * 6 * scale - scale  # 5 px glyph + 1 px gap, per char


def wrap(s, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    lines, cur = [], ''
    for word in s.split(' '):
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + ' ' + word).strip()
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas ---
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(yy * self.w + x1) * 3] = bytes(c) * (x1 - x0)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r:
                    self.set(cx + dx, cy + dy, c)

    def ring(self, cx, cy, r, c):
        for a in range(360):
            import math
            x = cx + int(round(r * math.cos(math.radians(a))))
            y = cy + int(round(r * math.sin(math.radians(a))))
            self.set(x, y, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)


# -------------------------------------------------------------- PNG encoding --
def _chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', ihdr)
           + _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
           + _chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ------------------------------------------------------------------- content --
# 6 LEAD stories: (number badge, headline, detail, UTC time, tag)
LEADS = [
    ("1", "SPAIN: PP WINS, VOX ENTERS POWER",
     "PP 132 + Vox 52 = 184 seats, past the 176 majority. Sanchez concedes; "
     "turnout 79.5%.",
     "21:00 UTC", "CONFIRMED"),
    ("2", "ISRAEL OKS FOREIGN FORCE FOR GAZA",
     "Pilot force approved to disarm Hamas. Status of Forces deal signed; "
     "troops from January.",
     "EVENING UTC", "CONFIRMED"),
    ("3", "PAKISTAN SENDS TROOPS TO SAUDI",
     "First deployment under the Mecca defence pact with Saudi Arabia and "
     "Turkiye.",
     "19:09 UTC", "CONFIRMED"),
    ("4", "RUSSIA FIRES 140 DRONES AT UKRAINE",
     "4 killed, 20+ hurt in overnight strikes - as Zelensky offers a "
     "contact-line truce.",
     "OVERNIGHT UTC", "CONFIRMED"),
    ("5", "HOUTHIS HIT SAUDI, OFFER TRUCE",
     "Claimed strikes on Saudi gas plants and Jeddah port; truce offer "
     "via Oman.",
     "15:25 UTC", "CLAIM"),
    ("6", "OPEC+ FAILS ON 2027 QUOTAS",
     "No 2027 targets set; decision pushed to June 2027 as Brent heads "
     "for a 20% fall.",
     "DAY UTC", "CONFIRMED"),
]

# All 36 stories: (number, one-line title, tag) - tag C=CONFIRMED, K=CLAIM.
STORIES = [
    (1, "SPAIN VOTES: PP WINS, VOX KINGMAKER", "C"),
    (2, "SWISS EASE ARMS EXPORT RULES", "C"),
    (3, "NETANYAHU-EISENKOT TALKS FAIL", "C"),
    (4, "US CONGRESS RACES FUNDING DEADLINE", "C"),
    (5, "ISRAEL OKS GAZA STABILISATION FORCE", "C"),
    (6, "PAKISTAN TROOPS TO SAUDI ARABIA", "C"),
    (7, "HOUTHIS CLAIM SAUDI GAS ATTACKS", "K"),
    (8, "HOUTHI CEASEFIRE OFFER VIA OMAN", "K"),
    (9, "JORDAN UPHOLDS DEATH SENTENCES", "C"),
    (10, "RUSSIA FIRES 140 DRONES AT UKRAINE", "C"),
    (11, "RUSSIA CLAIMS 1,017 DRONES DOWNED", "K"),
    (12, "UKRAINE HITS RUSSIA'S RUBICON UNIT", "K"),
    (13, "ZELENSKY OPEN TO CONTACT-LINE TRUCE", "C"),
    (14, "KREMLIN BLAMES EUROPE FOR PEACE STALL", "C"),
    (15, "KYIV WARNS OF POWER, WATER OUTAGES", "C"),
    (16, "OPEC+ DELAYS 2027 QUOTAS TO JUNE", "C"),
    (17, "TRUMP BACKS NVIDIA'S HUANG", "C"),
    (18, "TRUMP SHRUGS OFF IRAN STARLINK CLAIM", "C"),
    (19, "SHENZHOU-23 UNDOCKS, HEADS HOME", "C"),
    (20, "SPACEX LAUNCHES NASA CRS-25 CARGO", "C"),
    (21, "FRANCE BEAT SOUTH AFRICA 40-34", "C"),
    (22, "ANTONELLI WINS QATAR GP", "C"),
    (23, "ITALY WIN FOURTH STRAIGHT DAVIS CUP", "C"),
    (24, "ARSENAL 2-2 MAN CITY, TIMBER LEVELS", "C"),
    (25, "BRENTFORD ROUT MAN UTD 4-0", "C"),
    (26, "ALBANIA PROTESTS TURN VIOLENT, 12 HURT", "C"),
    (27, "2,000 MIGRANTS REACH CRETE BY BOAT", "C"),
    (28, "CANARY CROSSING SURVIVOR SPEAKS", "C"),
    (29, "CHILE HOLDS 14 FRENCH ATHLETES", "C"),
    (30, "HONG KONG WAREHOUSE FIRE, NO DEAD", "C"),
    (31, "LA AFTERSHOCKS PASS 100", "C"),
    (32, "MACY'S PARADE DO-OVER DRAWS CROWDS", "C"),
    (33, "THANKSGIVING TRAVEL HIT BY STORMS", "C"),
    (34, "HARRY STYLES FAN HURT IN BALCONY FALL", "C"),
    (35, "GOOGLE HALTS 'ILLEGAL' BELGIUM DATACENTRE", "C"),
    (36, "NEVIS EYES BITCOIN TYCOON; ICC VETTING", "C"),
]

# World map: 72 cols (lon -180..+180, 5 deg each) x 36 rows (lat +90..-60).
# '#' = land. Rough equirectangular silhouette, drawn from the atlas.
MAP = [
    "........................................................................",
    "...................###..########......####...####......####.............",
    "............########....#########.....#####...###.....#####.............",
    "...######..############..#######......###.........######################",
    "...######.##############..#####........####.############################",
    "...######.###############..####.......##################################",
    "....#####.################.....###...###################################",
    ".....#####################.........#####################################",
    "..........################.........#####################################",
    "...........###############.........########..#####################......",
    "...........#############..........#########.#####################.......",
    "...........############...........############.....##############.......",
    "............##########............###.########.....##########.###.......",
    "............#########.............###########################...........",
    ".............########.............##############.#####.###..............",
    "..............########............##############..####.###..............",
    "...............#####............################..###..###..............",
    ".................####...........###############....#...###..............",
    "..................###...........###############........###..#...........",
    "....................##...........##############........#####............",
    "....................###...........###########..........######...........",
    "....................###...........###########..........#######..........",
    "....................###...........###########...........#########.......",
    "....................###..............########.................#####.....",
    "....................####.............##########............########.....",
    ".....................###..............#########............########.....",
    ".....................####.............#####.##............#########.....",
    "......................###.............#####...............#########.....",
    "......................###..............####................########..###",
    "......................###..............###.................#######...###",
    ".....................###....................................######...##.",
    ".....................###.............................................##.",
    ".....................##.................................................",
    ".....................##.................................................",
    ".....................##.................................................",
    "........................................................................",
]

# Map pins: (label, lon, lat, lead_number or None, label_dx, label_dy)
PINS = [
    ("MADRID", -3.7, 40.4, "1", 9, -5),
    ("GAZA", 34.5, 31.5, "2", 9, 8),
    ("RIYADH", 46.7, 24.6, "3", 9, -5),
    ("JEDDAH", 39.2, 21.5, "5", -14, 8),
    ("KYIV", 30.5, 50.4, "4", 9, -12),
    ("VIENNA", 16.4, 48.2, "6", -14, -5),
    ("HONG KONG", 114.2, 22.3, None, 0, 0),
    ("TIRANA", 19.8, 41.3, None, 0, 0),
    ("LOS ANGELES", -118.2, 34.0, None, 0, 0),
    ("CRETE", 25.0, 35.2, None, 0, 0),
    ("CAPE CANAVERAL", -80.6, 28.4, None, 0, 0),
    ("BEIJING", 116.4, 39.9, None, 0, 0),
]

# Timeline markers: (hour UTC, label, below_line)
TIMELINE = [
    (2, "140 DRONES", True),
    (9.6, "HK FIRE", False),
    (11, "SWISS VOTE", False),
    (15.4, "SHENZHOU-23", False),
    (15.8, "SPACEX CRS-25", True),
    (18.9, "FRANCE 40-34", False),
    (21, "SPAIN", False),
    (22, "ISF GAZA", True),
]

DATE_CHECK = [
    "LA MAIN QUAKE 28 NOV - TAIWAN VOTE 28 NOV - BLACK FRIDAY 27 NOV - DUTERTE TRIAL 30 NOV",
    "SANCHEZ QUITS PSOE 30 NOV - TUEN MUN FIRE 28 NOV - TRUMP TARIFFS 25 NOV - MIKE LOVE DIES 28 NOV",
]


# ------------------------------------------------------------------ rendering -
def render():
    cv = Canvas(W, H, BG)
    cv.rect(0, 0, W, 8, GOLD)

    # ---- header ------------------------------------------------------
    cv.text(24, 22, "29 NOVEMBER 2026", 4, GOLD)
    cv.text(24, 62, "THE WORLD IN ONE IMAGE", 2, WHITE)
    right = "36 STORIES  -  ONE DAY  -  ALL DATED 29 NOV 2026 UTC"
    cv.text(W - 24 - text_width(right, 1), 30, right, 1, SKY)
    right2 = "SOURCES: REUTERS / AP / BBC / AFP / AL JAZEERA"
    cv.text(W - 24 - text_width(right2, 1), 48, right2, 1, MUTED)
    cv.hline(24, 92, W - 48, GOLD)

    # ---- leads -------------------------------------------------------
    cv.text(24, 100, "TOP 6 - THE DAY'S BIGGEST STORIES", 2, GOLD)
    cw, ch, gap = 320, 128, 8
    x0, y0 = 24, 122
    for i, (num, head, detail, when, tag) in enumerate(LEADS):
        cx = x0 + (i % 3) * (cw + gap)
        cy = y0 + (i // 3) * (ch + gap)
        cv.rect(cx, cy, cw, ch, PANEL)
        cv.rect(cx, cy, cw, 3, GOLD)
        # number badge
        cv.rect(cx + 10, cy + 12, 26, 26, GOLD)
        cv.text(cx + 18, cy + 18, num, 2, INK)
        # tag
        tcol = GREEN if tag == "CONFIRMED" else RED
        tlabel = "CONFIRMED" if tag == "CONFIRMED" else "CLAIM"
        tw = text_width(tlabel, 1)
        cv.rect(cx + cw - 10 - tw - 8, cy + 14, tw + 8, 18, tcol)
        cv.text(cx + cw - 10 - tw - 4, cy + 18, tlabel, 1, INK)
        # headline (max 2 lines) + detail (max 2 lines)
        lines = wrap(head, 25)
        ly = cy + 46
        for ln in lines[:2]:
            cv.text(cx + 10, ly, ln, 2, WHITE)
            ly += 17
        dlines = wrap(detail, 44)
        dy = ly + 4
        for ln in dlines[:2]:
            cv.text(cx + 10, dy, ln, 1, MUTED)
            dy += 11
        cv.text(cx + 10, cy + ch - 18, when, 1, SKY)

    # ---- world map ---------------------------------------------------
    map_y = 392
    cv.text(24, map_y, "WHERE IT HAPPENED - WORLD MAP, 29 NOV 2026 (UTC)", 2, GOLD)
    mx, my, mw, mh = 24, map_y + 26, 620, 180
    cv.rect(mx, my, mw, mh, SEA)
    cell_w, cell_h = mw / 72.0, mh / 36.0
    for r, row in enumerate(MAP):
        for c, ch in enumerate(row):
            if ch == '#':
                cv.rect(mx + int(c * cell_w), my + int(r * cell_h),
                        max(2, int(cell_w)), max(2, int(cell_h)), LAND)
    # pins
    for label, lon, lat, lead, dx, dy in PINS:
        px = mx + int((lon + 180.0) / 360.0 * mw)
        py = my + int((90.0 - lat) / 150.0 * mh)
        col = GOLD if lead else SKY
        cv.ring(px, py, 7, col)
        cv.circle(px, py, 3, RED if lead else WHITE)
        if lead:
            cv.text(px + dx, py + dy, lead, 1, GOLD)
    # map legend (right of map)
    lx = mx + mw + 20
    cv.text(lx, my + 6, "PIN KEY", 2, WHITE)
    cv.circle(lx + 8, my + 40, 3, RED)
    cv.text(lx + 20, my + 34, "1-6 = TOP STORY", 1, MUTED)
    cv.circle(lx + 8, my + 62, 3, WHITE)
    cv.text(lx + 20, my + 56, "WHITE = OTHER STORY", 1, MUTED)
    cv.text(lx, my + 84, "1 MADRID  2 GAZA", 1, SKY)
    cv.text(lx, my + 100, "3 RIYADH  4 KYIV", 1, SKY)
    cv.text(lx, my + 116, "5 JEDDAH  6 VIENNA", 1, SKY)
    cv.text(lx, my + 140, "MAP: EQUIRECTANGULAR", 1, MUTED)
    cv.text(lx, my + 156, "PINS ARE APPROXIMATE", 1, MUTED)

    # ---- timeline ----------------------------------------------------
    tl_y = 610
    cv.text(24, tl_y, "THE DAY IN UTC - 00:00 TO 24:00", 1, GOLD)
    tx0, tx1, ty = 24, W - 24, tl_y + 20
    cv.hline(tx0, ty, tx1 - tx0, PANEL2)
    for h in range(0, 25, 4):
        x = tx0 + int(h / 24.0 * (tx1 - tx0))
        cv.vline(x, ty - 4, 9, GOLD)
        lab = "%02d:00" % h
        cv.text(x - text_width(lab, 1) // 2, ty + 8, lab, 1, MUTED)
    for hour, label, below in TIMELINE:
        x = tx0 + int(hour / 24.0 * (tx1 - tx0))
        cv.circle(x, ty, 4, GOLD)
        if below:
            cv.text(x - text_width(label, 1) // 2, ty + 18, label, 1, WHITE)
        else:
            cv.text(x - text_width(label, 1) // 2, ty - 18, label, 1, WHITE)

    # ---- all 36 stories ---------------------------------------------
    st_y = 664
    cv.text(24, st_y, "ALL 36 STORIES - NUMBERED", 2, GOLD)
    cv.text(W - 24 - text_width("GREEN DOT = CONFIRMED - RED DOT = CLAIM", 1),
            st_y + 4, "GREEN DOT = CONFIRMED - RED DOT = CLAIM", 1, MUTED)
    col_w = (W - 48) // 2
    row_h = 15
    for i, (num, title, tag) in enumerate(STORIES):
        col = i // 18
        row = i % 18
        x = 24 + col * col_w
        y = st_y + 26 + row * row_h
        cv.text(x, y, "%02d" % num, 1, GOLD)
        cv.text(x + 24, y, title, 1, WHITE)
        dot = GREEN if tag == "C" else RED
        cv.circle(x + col_w - 14, y + 4, 4, dot)

    # ---- footer: date check -----------------------------------------
    ft_y = 966
    cv.rect(0, ft_y - 6, W, 2, GOLD)
    cv.text(24, ft_y + 4, "DATE CHECK - LEFT OUT ON PURPOSE (NOT 29 NOV 2026):", 1, GOLD)
    fy = ft_y + 18
    for line in DATE_CHECK:
        cv.text(24, fy, line, 1, MUTED)
        fy += 12
    cv.text(24, fy + 4,
            "ALL 36 STORIES ABOVE ARE DATED 29 NOV 2026 UTC. CLAIM = ONE PARTY'S CLAIM, NOT VERIFIED.",
            1, SKY)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    for r in MAP:
        assert len(r) == 72, "map row length %d" % len(r)
    assert len(MAP) == 36
    assert len(STORIES) == 36 and len(LEADS) == 6
    cv = render()
    path = os.path.join(outdir, "entry.png")
    n = write_png(path, cv)
    if n > 1048576:
        print("picture cap: entry.png is %d bytes (max 1048576)" % n,
              file=sys.stderr)
        sys.exit(1)
    print("wrote %s (%d bytes, %dx%d)" % (path, n, W, H))


if __name__ == "__main__":
    main()
