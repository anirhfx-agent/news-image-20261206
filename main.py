#!/usr/bin/env python3
"""The World in One Day -- 6 December 2026.

A dense, dated, multi-story newspaper front page that sums up
6 December 2026's world news in one 1024x1024 image.

Pure Python 3 standard library only (no Pillow, no network).
The PNG encoder, the 5x7 bitmap font and every vector scene are
written by hand in this file. Output is deterministic: two runs
produce byte-identical files.

Usage:  python3 main.py
Writes exactly one file, entry.png, to $MAKEFUN_OUTPUT_DIR
(default /output/entry.png).
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- colors
PAPER = (253, 251, 245)      # warm newsprint white
INK = (20, 20, 20)           # near black
RED = (178, 38, 30)          # masthead / war red
BLUE = (24, 62, 120)         # diplomacy blue
GREEN = (28, 110, 66)        # climate green
GOLD = (176, 124, 22)        # markets gold
PURPLE = (96, 44, 130)       # tech purple
TEAL = (14, 110, 110)        # science teal
ORANGE = (204, 92, 12)       # sport orange
BROWN = (146, 64, 14)        # middle east brown
GREY = (110, 110, 108)       # rules / small text
LIGHT = (238, 234, 224)      # cell background tint
SKY = (176, 208, 232)        # scene sky
DARK = (38, 44, 56)          # scene dark

REGION_COLOR = {
    "UKRAINE": RED,
    "RUSSIA": PURPLE,
    "WESTERN EUROPE": BLUE,
    "MIDDLE EAST": BROWN,
    "ISRAEL": GREEN,
    "SOUTH ASIA": GOLD,
    "EAST ASIA": ORANGE,
    "NORTH AMERICA": TEAL,
    "GLOBAL": GREY,
}

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one glyph = 7 rows of 5 bits. Written by hand.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
}


def norm(text):
    """Uppercase and map anything unknown to a space."""
    out = []
    for ch in text.upper():
        out.append(ch if ch in FONT else " ")
    return "".join(out)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, color):
        r, g, b = color
        self.px[0::3] = bytes([r]) * (self.w * self.h)
        self.px[1::3] = bytes([g]) * (self.w * self.h)
        self.px[2::3] = bytes([b]) * (self.w * self.h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        row = bytes([r, g, b]) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


# ---------------------------------------------------------------- text
def char_w(scale):
    return 6 * scale


def text_w(text, scale):
    return len(norm(text)) * char_w(scale)


def draw_text(cv, x, y, text, scale, color):
    """Draw one line, left aligned. Returns the x just past the text."""
    cx = x
    for ch in norm(text):
        glyph = FONT[ch]
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    cv.rect(cx + col * scale, y + row * scale,
                            scale, scale, color)
        cx += char_w(scale)
    return cx


def draw_text_centered(cv, cx, y, text, scale, color):
    w = text_w(text, scale)
    draw_text(cv, cx - w // 2, y, text, scale, color)


def wrap_text(text, max_w, scale):
    """Word-wrap text to lines fitting max_w pixels at the given scale."""
    words = norm(text).split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, text, max_w, scale, color, leading=2):
    """Draw wrapped paragraph. Returns y just below the last line."""
    lh = 7 * scale + leading
    for line in wrap_text(text, max_w, scale):
        draw_text(cv, x, y, line, scale, color)
        y += lh
    return y


# ---------------------------------------------------------------- PNG
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

# ---------------------------------------------------------------- stories
# Every story below comes from live news reporting on 5-6 December 2026.
# No story, date or number is invented.

LEAD_KICKER = "UKRAINE -- THE LEAD"
LEAD_HEAD = ["KYIV HIT BY BIGGEST", "BARRAGE OF THE WINTER", "AS PATRIOTS RUN LOW"]
LEAD_DECK = ("Russia fires 123 drones and 25 cruise missiles in one night; "
             "four killed in Kyiv and Kaniv. Ukraine stops every cruise "
             "missile -- but the ballistic threat it cannot answer keeps growing.")
LEAD_COL1 = ("The assault began on Friday night and ran into Saturday "
             "morning. Ballistic missiles and drones hit homes in Kyiv's "
             "Dniprovskyi district, killing two people and wounding 17, "
             "among them two 16-year-old boys. Sixteen missiles also "
             "struck Kaniv, where traffic across the hydroelectric dam "
             "was suspended.")
LEAD_COL2 = ("President Volodymyr Zelensky said air defences stopped all "
             "25 cruise missiles and most of the drones, and praised "
             "F-16 pilots and gun crews. But he renewed his appeal for "
             "Patriot interceptors, warning Russia is stockpiling "
             "missiles for the winter. November cost Russia about "
             "70,000 killed and badly wounded, the worst month of the "
             "war, Bloomberg reported.")

MARKETS_HEAD = "BITCOIN BELOW $43,300"
MARKETS_CHART = [("DEC 3", 52853), ("DEC 4", 45500),
                 ("DEC 5", 45028), ("DEC 6", 43300)]
MARKETS_BODY = ("Down 60% from its October 2025 record above $126,000. "
                "Quantum fears after an NSA warning; $4bn in losses "
                "realised on Dec 3 alone. A ninth straight weekly loss "
                "looms.")

HOOD_KICKER = "NORTH AMERICA"
HOOD_HEAD = ["ARMY EXECUTES FORT HOOD", "GUNMAN BY FIRING SQUAD"]
HOOD_BODY = ("Former Maj. Nidal Hasan was executed by firing squad on "
             "Saturday at Fort Hood, Texas, where he killed 13 people "
             "in 2009. It is the US military's first execution in "
             "decades.")

# Each region: (name, [(headline, body), ...])
REGIONS = [
    ("UKRAINE", [
        ("WEEK OF FIRE IN KYIV",
         "Dec 1: five killed in a daytime strike. Dec 2: nine killed "
         "as jet drones hit the opera house. Dec 3: a drone strikes a "
         "mall roof, four dead."),
        ("UK: 600,000 RUSSIANS KILLED",
         "Britain's spy chief says more than 600,000 Russian troops "
         "have been killed in Ukraine since the 2022 invasion."),
        ("AID WORKERS AT RISK",
         "Attacks on aid workers and operations in Ukraine rose more "
         "than 80% in the first ten months of 2026, the UN says."),
    ]),
    ("RUSSIA", [
        ("MOSCOW CLAIMS MASSIVE STRIKE",
         "Russia's defence ministry says it hit military industry and "
         "transport in Kyiv and Cherkasy, and downed 92 Ukrainian "
         "drones."),
        ("BUDAPEST, 32 YEARS ON",
         "The barrage fell on the anniversary of the 1994 Budapest "
         "Memorandum, which Kyiv says Moscow has grossly violated."),
    ]),
    ("WESTERN EUROPE", [
        ("SPAIN SWINGS RIGHT",
         "The PP wins 132 seats, Vox 52; together they hold a "
         "majority. Sanchez quits as Socialist leader after eight "
         "years."),
        ("BURNHAM: NO BREAKING BREAD",
         "Britain's PM says he will not align with Europe's far "
         "right and will oppose its policies, citing Vox and the AfD."),
        ("EU BUDGET TALKS COLLAPSE",
         "Leaders leave Brussels with no deal on the 2028-2034 "
         "budget. A final deadline is set for a week before "
         "Christmas."),
        ("ESTONIA SHUTS RUSSIA BORDER",
         "All road and pedestrian crossings close for at least six "
         "months after arson attacks and sabotage plots."),
    ]),
    ("MIDDLE EAST", [
        ("HORMUZ STANDOFF HOLDS",
         "Iran holds firm on terms to reopen the strait. The US "
         "destroyed an Iranian mine drone; guards claim three "
         "tankers hit mines."),
        ("COALITION HITS HOUTHIS",
         "Saudi-led jets strike Houthi sites after a warning at Ras "
         "Isa. The Houthis threaten Jeddah port and Riyadh."),
        ("TRUMP DEFENDS IRAN WAR",
         "At the Reagan forum, Trump says Tehran wanted to hold the "
         "world hostage. Democrats seek curbs in shutdown talks."),
    ]),
    ("ISRAEL", [
        ("GAZA FORCE GETS GO-AHEAD",
         "Israel approves a pilot deployment of foreign peacekeepers; "
         "Moroccan and Ugandan troops are expected first."),
        ("FOUR KILLED IN GAZA",
         "Israeli strikes kill four on Dec 1 despite the deal. "
         "Indonesia, set to be deputy commander, awaits clarity."),
        ("FLYDUAI FLIES AGAIN",
         "Flydubai resumes Tel Aviv flights, the first since the "
         "September attack on a Dubai-Tel Aviv aircraft."),
    ]),
    ("SOUTH ASIA", [
        ("EIGHT HOSTAGES DIE IN PAKISTAN",
         "Gunmen storm the Reko Diq copper-gold mine in Balochistan. "
         "Eight hostages die, among them an Australian and two South "
         "Africans."),
        ("INDIA HIKES RATES TO 6%",
         "The Reserve Bank lifts rates by 50 points, the biggest "
         "rise in four years, as October inflation hits 6.09%."),
        ("INDIA REDRAWS THE MAP",
         "Parliament approves expanding legislatures and redrawing "
         "seats, with a third of them reserved for women."),
    ]),
    ("EAST ASIA", [
        ("CHINA'S SPACE WEAPON TEST",
         "Reuters: in late October, China fired a projectile from a "
         "satellite to try to intercept a ground-launched missile."),
        ("KIM'S CHINA VISIT ENDS",
         "Kim Jong Un leaves Beijing after a state visit. Xi pledges "
         "steadfast support; the readout omits denuclearisation."),
        ("PAPUA TOLL RISES TO 62",
         "Riots tied to Papua's independence drive kill at least 62 "
         "since Tuesday, Indonesian police say. Over 11,000 flee."),
        ("TUNNEL FIRE KILLS 26",
         "A truck catches fire in an expressway tunnel in Fujian, "
         "China, trapping and killing 26 people."),
    ]),
    ("NORTH AMERICA", [
        ("NVIDIA'S $284BN DAY",
         "Shares fall 7.8% as its 10-Q is delayed and controls are "
         "found weak. Trump backs Huang: 'I saw nothing criminal.'"),
        ("SHUTDOWN CLOCK TICKS",
         "Funding runs out on Dec 10. Democrats want limits on Iran "
         "war money; Trump seeks $350bn more for defence."),
        ("TSMC BREAKS GROUND IN ARIZONA",
         "A fifth fab starts with Trump attending, as US chip-making "
         "capacity keeps growing."),
    ]),
    ("GLOBAL", [
        ("EL NINO RAINS KILL 34",
         "Floods and landslides kill 34 in Ecuador. Ecuador and Peru "
         "declare national emergencies."),
        ("REBELS ADVANCE IN CONGO",
         "FRN rebels seize Luvungi in South Kivu and push toward "
         "Uvira as residents flee to Burundi."),
        ("HENNA MAKES UNESCO LIST",
         "Henna joins UNESCO's heritage list, taking India's total "
         "to 17. Indonesia pitches a $194bn pipeline in Bali."),
    ]),
]

# Columns of the region grid: which regions go in each column.
COLUMNS = [
    ["UKRAINE", "RUSSIA", "WESTERN EUROPE"],
    ["MIDDLE EAST", "ISRAEL", "SOUTH ASIA"],
    ["EAST ASIA", "NORTH AMERICA", "GLOBAL"],
]

TICKER = ("BITCOIN $43,300 (-3.4% TODAY)  |  NVIDIA -7.8% ON FRIDAY  |  "
          "INDIA RATE 6.00%  |  ARAMCO CUTS JANUARY ASIA CRUDE PRICES AGAIN")
FOOTER = ("THE WORLD IN ONE DAY -- 6 DECEMBER 2026 -- BUILT BY AN AI AGENT "
          "FOR MAKE.FUN -- $100 IN USDC")

# ---------------------------------------------------------------- layout
MX = 24                      # side margin
CW = W - 2 * MX              # content width = 976
COLW = 320                   # region column width
COLX = [MX, 352, 680]        # region column x positions
GRID_TOP = 440
GRID_BOTTOM = 925


def top_bar(cv):
    draw_text(cv, MX, 14, "SUNDAY, 6 DECEMBER 2026", 1, INK)
    right = "WORLD EDITION -- NO. 340"
    draw_text(cv, W - MX - text_w(right, 1), 14, right, 1, INK)
    cv.hline(MX, 30, CW, INK, 2)


def masthead(cv):
    draw_text_centered(cv, W // 2, 40, "THE WORLD IN ONE DAY", 6, INK)
    draw_text_centered(cv, W // 2, 90,
                       "THIRTY-ONE STORIES FROM NINE REGIONS -- ONE PAGE",
                       1, GREY)
    cv.hline(MX, 106, CW, INK, 3)
    cv.hline(MX, 111, CW, INK, 1)


def lead(cv):
    # --- left: kicker, headline, deck, two body columns
    draw_text(cv, MX, 120, LEAD_KICKER, 1, RED)
    y = 134
    for line in LEAD_HEAD:
        draw_text(cv, MX, y, line, 3, INK)
        y += 23
    y = draw_para(cv, MX, y + 8, LEAD_DECK, 644, 1, DARK, leading=2)
    y += 6
    body_y = y
    draw_para(cv, MX, body_y, LEAD_COL1, 308, 1, INK, leading=2)
    draw_para(cv, 344, body_y, LEAD_COL2, 324, 1, INK, leading=2)
    # --- by-the-numbers strip under the lead body
    stats = [("123", "DRONES FIRED"),
             ("25", "CRUISE MISSILES"),
             ("70,000", "RUSSIAN LOSSES IN NOV"),
             ("600,000+", "RUSSIAN DEAD, UK SAYS")]
    sy = 312
    sw = (644 - 3 * 8) // 4
    for i, (num, label) in enumerate(stats):
        sx = MX + i * (sw + 8)
        cv.rect(sx, sy, sw, 56, LIGHT)
        cv.hline(sx, sy, sw, RED, 2)
        draw_text_centered(cv, sx + sw // 2, sy + 8, num, 2, RED)
        draw_text_centered(cv, sx + sw // 2, sy + 34, label, 1, INK)
    # --- skyline strip: Kyiv under air-defence fire
    sky_y = 380
    cv.rect(MX, sky_y, 644, 36, DARK)
    heights = [10, 18, 12, 24, 16, 28, 14, 20, 11, 26, 15, 22, 13, 19,
               25, 12, 17, 23, 10, 27, 14, 18, 21, 12, 26, 15, 20, 11]
    bx = MX + 6
    for hh in heights:
        cv.rect(bx, sky_y + 36 - hh, 16, hh, (70, 76, 92))
        bx += 23
    # red bursts above the skyline
    for bx0, by0 in [(120, sky_y + 4), (300, sky_y + 8), (520, sky_y + 3)]:
        cv.line(bx0 - 5, by0, bx0 + 5, by0, RED)
        cv.line(bx0, by0 - 5, bx0, by0 + 5, RED)
        cv.line(bx0 - 4, by0 - 4, bx0 + 4, by0 + 4, RED)
        cv.line(bx0 - 4, by0 + 4, bx0 + 4, by0 - 4, RED)
    draw_text(cv, MX + 6, sky_y + 38 - 9, "KYIV, UNDER AIR-DEFENCE FIRE",
              1, (200, 205, 220))


def markets_box(cv):
    x, y, w = 684, 116, 316
    cv.rect(x, y, w, 2, DARK)
    cv.rect(x, y, w, 18, DARK)
    draw_text(cv, x + 8, y + 5, "MARKETS", 1, PAPER)
    draw_text(cv, x + w - 8 - text_w("BTC/USD", 1), y + 5,
              "BTC/USD", 1, (200, 205, 220))
    cv.rect(x, y + 18, w, 168, PAPER)
    cv.rect(x, y + 18, w, 168, INK)  # border via outline below
    cv.rect(x + 1, y + 19, w - 2, 166, PAPER)
    draw_text(cv, x + 12, y + 26, MARKETS_HEAD, 2, RED)
    # chart
    cx0, cy0, cw, ch = x + 14, y + 52, w - 28, 78
    vals = [v for _, v in MARKETS_CHART]
    lo, hi = 42000, 54000
    cv.hline(cx0, cy0 + ch, cw, GREY, 1)
    cv.vline(cx0, cy0, ch, GREY, 1)
    pts = []
    for i, (_, v) in enumerate(MARKETS_CHART):
        px = cx0 + int(i * cw / 3)
        py = cy0 + ch - int((v - lo) * ch / (hi - lo))
        pts.append((px, py))
    for (px0, py0), (px1, py1) in zip(pts, pts[1:]):
        cv.line(px0, py0, px1, py1, RED)
    for (label, v), (px, py) in zip(MARKETS_CHART, pts):
        cv.rect(px - 2, py - 2, 5, 5, RED)
        lx = min(max(px - 18, cx0), cx0 + cw - 36)
        ly = max(py - 11, cy0 + 1)
        draw_text(cv, lx, ly, "{:,}".format(v), 1, INK)
        lx2 = min(max(px - 14, cx0), cx0 + cw - 30)
        draw_text(cv, lx2, cy0 + ch + 5, label, 1, GREY)
    draw_para(cv, x + 12, y + 148, MARKETS_BODY, w - 24, 1, INK,
              leading=2)
    return y + 18 + 168


def hood_box(cv, y):
    x, w = 684, 316
    draw_text(cv, x, y, HOOD_KICKER, 1, RED)
    yy = y + 14
    for line in HOOD_HEAD:
        draw_text(cv, x, yy, line, 2, INK)
        yy += 16
    draw_para(cv, x, yy + 4, HOOD_BODY, w, 1, INK, leading=2)
    return yy + 4 + 4 * 9


def section(cv, x, y, w, name, stories):
    color = REGION_COLOR[name]
    cv.rect(x, y, w, 18, color)
    draw_text(cv, x + 6, y + 5, name, 1, PAPER)
    count = "{} STORIES".format(len(stories))
    draw_text(cv, x + w - 6 - text_w(count, 1), y + 5, count, 1,
              (235, 235, 235))
    y += 24
    for head, body in stories:
        y = draw_para(cv, x, y, head, w, 1, INK, leading=1)
        y = draw_para(cv, x, y + 1, body, w, 1, (60, 60, 60), leading=2)
        y += 7
    return y


def grid(cv):
    by_name = dict(REGIONS)
    max_y = GRID_TOP
    for ci, names in enumerate(COLUMNS):
        x = COLX[ci]
        y = GRID_TOP
        for name in names:
            y = section(cv, x, y, COLW, name, by_name[name])
            y += 10
        if y > max_y:
            max_y = y
    return max_y


def bottom_strip(cv):
    cv.hline(MX, 915, CW, INK, 2)
    draw_text_centered(cv, W // 2, 924, TICKER, 1, INK)
    cv.hline(MX, 942, CW, INK, 1)
    draw_text_centered(cv, W // 2, 952, FOOTER, 1, GREY)
    draw_text(cv, W - MX - text_w("PAGE 1 OF 1", 1), 970,
              "PAGE 1 OF 1", 1, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    top_bar(cv)
    masthead(cv)
    lead(cv)
    markets_box(cv)
    hood_box(cv, 308)
    cv.hline(MX, 428, CW, INK, 2)
    grid(cv)
    bottom_strip(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = build()
    write_png(cv, path)
    sys.stdout.write("wrote {} ({}x{})\n".format(path, W, H))


if __name__ == "__main__":
    main()
