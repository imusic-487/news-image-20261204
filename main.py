#!/usr/bin/env python3
"""news-image-20261204: draw 'The World in One Day - Friday 4 December 2026'.

Pure Python 3.13 standard library only (zlib/struct/os). No network, no
randomness, no timestamps: every run writes byte-identical entry.png.
The image is a newspaper front page: masthead + date, three lead stories,
a markets bar chart, four columns of short headlines, and a footer with
sources, a date check and a CONFIRMED/CLAIM legend.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 bits, '#' = ink.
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
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)
INK = (17, 17, 17)
RED = (178, 34, 34)
BLUE = (18, 64, 120)
GREEN = (20, 110, 60)
GREY = (110, 105, 95)
LIGHT = (232, 226, 210)
DARKBAR = (30, 30, 30)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def text(self, x, y, s, scale, color):
        """Draw uppercase ASCII text; returns width in pixels."""
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def centre(self, y, s, scale, color):
        self.text((self.w - self.text_w(s, scale)) // 2, y, s, scale, color)

    def wrap(self, s, max_chars):
        words = s.split()
        lines, cur = [], ""
        for wd in words:
            nxt = (cur + " " + wd).strip()
            if len(nxt) <= max_chars:
                cur = nxt
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def png_bytes(canvas):
    raw = b"".join(
        b"\x00" + bytes(canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3])
        for y in range(canvas.h))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))

# ---------------------------------------------------------------- stories
# (headline, source) — every item was checked against a named public source
# on 4 Dec 2026. Headlines are kept under ~38 chars so each fits two lines.
# Leads are the three biggest stories of the day.
LEADS = [
    ("TRUMP IN ARIZONA TODAY: SPEAKS AT TSMC CHIP PLANT GROUNDBREAKING, "
     "THEN KEYNOTES THE REAGAN DEFENSE FORUM", "AP / WHITE HOUSE"),
    ("BITCOIN CRASHES 12% TO $52K: TWO-YEAR LOW AFTER NSA POST-QUANTUM "
     "ENCRYPTION WARNING RATTLES CRYPTO", "REUTERS"),
    ("HUANG GRILLED IN SENATE: NVIDIA CHIEF FACES CHINA "
     "CHIP-SMUGGLING QUESTIONS", "REUTERS"),
]

# (section, headline, source, flag)  flag: "" = CONFIRMED, "CLAIM" = unconfirmed
COLUMNS = [
    ("WORLD", [
        ("KIM IN BEIJING FOR FIRST STATE VISIT", "AIR MEDIA", ""),
        ("RUBIO: UKRAINE WAR MAY SPILL OVER", "AIR MEDIA", ""),
        ("KYIV MALL STRIKE KILLS FOUR", "REUTERS", ""),
        ("RUSSIA SUMMONS FRENCH, BRITISH ENVOYS", "NEWS-WORLD", ""),
        ("EISENKOT BID TO OUST NETANYAHU BACK ON", "REUTERS", ""),
        ("ISRAEL APPROVES LIMITED GAZA FORCE", "AIR MEDIA", ""),
        ("UN REPORT: ISRAEL CRIMES IN LEBANON", "AIR MEDIA", ""),
        ("SETTLERS SET FIRE TO CHURCHES", "AIR MEDIA", ""),
        ("UAE QUITS SUDAN QUAD", "JAGRAN JOSH", ""),
        ("UN SEEKS $2.8BN FOR HORN OF AFRICA", "JAGRAN JOSH", ""),
        ("SYRIAN NAVAL CHIEF KILLED IN DRILL", "DUMPLING", ""),
    ]),
    ("DISASTER", [
        ("DRC-UGANDA RIFT HITS JOINT OPERATIONS", "DUMPLING", ""),
        ("PAPUA VIOLENCE KILLS 38", "DUMPLING", ""),
        ("MYANMAR BUS CRASH KILLS AT LEAST 24", "AIR MEDIA", ""),
        ("MIGRANT BOAT CAPSIZES OFF MAURITANIA", "AIR MEDIA", ""),
        ("6.8 QUAKE RATTLES SOUTHERN MEXICO", "AIR MEDIA", ""),
        ("5.5 QUAKE IN TURKEY'S CORUM", "JAGRAN JOSH", ""),
        ("NEPAL: 3,915 MISSING DECLARED DEAD", "AIR MEDIA", ""),
        ("AMAZON CRIME REACHES 423 TOWNS", "DUMPLING", ""),
        ("ECUADOR JOURNALIST MURDERED", "NEWS-WORLD", ""),
        ("RECORD EL NINO TO PEAK IN DEC-JAN", "BBC / WMO", ""),
        ("WARMING MADE EL NINO 6.5X LIKELIER", "BEYOND2C", "CLAIM"),
    ]),
    ("POLITICS", [
        ("SENATE SEES PATH TO AVOID SHUTDOWN", "REUTERS", ""),
        ("SENATE PASSES EPSTEIN BILL", "REUTERS", ""),
        ("VANCE LAYS OUT EARLY 2028 PITCH", "REUTERS", ""),
        ("SENATE DEMOCRATS RE-ELECT SCHUMER", "REUTERS", ""),
        ("MUSK PLEDGES SPACEX SHARES FOR US KIDS", "REUTERS", ""),
        ("TRUMP SECURES 300TH JUDGE", "REUTERS", ""),
        ("BIG TECH WARNS ON ENCRYPTION", "REUTERS", ""),
        ("COURT CLEARS FORT HOOD EXECUTION", "AIR MEDIA", ""),
        ("2ND OREGON DAIRY WORKER HAS H5N1", "DUMPLING", ""),
        ("WISCONSIN INFANT DIES OF MEASLES", "DUMPLING", ""),
        ("INDIA PASSES WOMEN'S RESERVE BILLS", "JAGRAN JOSH", ""),
    ]),
    ("SPORT & LIFE", [
        ("INDIA GDP GROWS 7.9% IN Q2", "JAGRAN JOSH", ""),
        ("SENSEX 83,367; NIFTY 25,648", "JAGRAN JOSH", ""),
        ("CAT 2026 ANSWER KEY RELEASED", "JAGRAN JOSH", ""),
        ("DR NAYAK TAKES CHARGE OF DRDO", "JAGRAN JOSH", ""),
        ("ADB GIVES BANGLADESH $350M FOR SCHOOLS", "JAGRAN JOSH", ""),
        ("KOREA USES STOCK FUND, FIRST IN 18 YRS", "ARGUS", ""),
        ("INDIAAI LAUNCHES AI CANCER PROGRAMME", "JAGRAN JOSH", ""),
        ("GUKESH DRAWS GAME 7, TRAILS 2.5-4.5", "JAGRAN JOSH", ""),
        ("ABHISHEK SMASHES 140 OFF 52 BALLS", "MYKHEL", ""),
        ("ATIQA MIR WINS FIA RISING STARS", "JAGRAN JOSH", ""),
        ("INDIAN BOXERS REACH WORLD CUP FINALS", "JAGRAN JOSH", ""),
    ]),
]

MARKETS = [
    ("BITCOIN", "-12%", -12.0, RED),
    ("GOLD", "+2.4%", 2.4, GREEN),
    ("WTI OIL", "-3%", -3.0, RED),
    ("S&P 500", "+0.06%", 0.06, GREEN),
]


def draw():
    c = Canvas(W, H, PAPER)
    # top black bar
    c.rect(0, 0, W, 10, INK)
    # masthead
    c.centre(26, "THE WORLD IN ONE DAY", 4, INK)
    c.rect(32, 66, W - 64, 4, RED)
    # date banner — the day this image sums up
    c.rect(32, 78, W - 64, 52, DARKBAR)
    c.centre(88, "FRIDAY 4 DECEMBER 2026", 3, (255, 255, 255))
    c.centre(138, "47 STORIES FROM AROUND THE WORLD  -  ALL DATED 4 DECEMBER 2026",
             1, GREY)
    # ---- leads: three boxes
    ly, lh = 162, 128
    lw = (W - 64 - 2 * 12) // 3
    for i, (headline, src) in enumerate(LEADS):
        x = 32 + i * (lw + 12)
        c.rect(x, ly, lw, lh, (255, 255, 255))
        c.rect(x, ly, lw, 4, RED if i != 1 else BLUE)
        c.rect(x, ly + lh - 2, lw, 2, LIGHT)
        yy = ly + 14
        for ln in c.wrap(headline, 24)[:5]:
            c.text(x + 12, yy, ln, 2, INK)
            yy += 16
        c.text(x + 12, ly + lh - 20, "SOURCE: " + src, 1, RED if i != 1 else BLUE)
    # ---- markets bar chart
    my = 300
    c.rect(32, my, W - 64, 3, INK)
    c.text(32, my + 12, "MARKETS  -  3 DEC CLOSE, REPORTED 4 DEC:", 2, INK)
    bx, by = 32, my + 40
    bw = (W - 64) // 4
    for j, (name, pct, val, col) in enumerate(MARKETS):
        x = bx + j * bw
        c.text(x + 6, by, name + " " + pct, 2, col)
        bar_w = int(abs(val) / 12.0 * (bw - 12))
        c.rect(x + 6, by + 20, max(4, bar_w), 16, col)
    c.text(32, by + 40, "CRYPTO MARKET -8.2% TO $1.91TN  -  SILVER +3.4%  -  10-YR YIELD 5.08%",
           1, GREY)
    # ---- columns
    cy = 396
    c.rect(32, cy - 8, W - 64, 3, INK)
    col_w = (W - 64 - 3 * 16) // 4
    for i, (section, stories) in enumerate(COLUMNS):
        x = 32 + i * (col_w + 16)
        c.rect(x, cy, col_w, 26, BLUE if i % 2 == 0 else RED)
        c.text(x + 8, cy + 6, section, 2, (255, 255, 255))
        yy = cy + 38
        for (headline, src, flag) in stories:
            lines = c.wrap(headline, 19)
            for ln in lines[:2]:
                c.text(x + 2, yy, ln, 2, INK)
                yy += 15
            tag = src
            if flag:
                tag += "  [" + flag + "]"
            c.text(x + 2, yy, tag, 1, RED if flag else GREY)
            yy += 10
            c.rect(x, yy, col_w, 1, LIGHT)
            yy += 4
    # ---- footer
    fy = 962
    c.rect(32, fy, W - 64, 3, INK)
    c.text(32, fy + 12,
           "DATE CHECK: EVERY STORY HAPPENED OR WAS FIRST REPORTED ON 4 DEC 2026",
           1, INK)
    c.text(32, fy + 24,
           "(OR IS A 4 DEC EVENT, E.G. TRUMP IN ARIZONA). ALASKA'S 7.4 QUAKE WAS 30 NOV",
           1, INK)
    c.text(32, fy + 36,
           "AND IS NOT SHOWN AS 4 DEC NEWS. CONFIRMED = NAMED SOURCE. CLAIM = UNCONFIRMED.",
           1, INK)
    c.text(32, fy + 48,
           "SOURCES: REUTERS, AP, BBC/WMO, JAGRAN JOSH, MYKHEL, DUMPLING, AIR MEDIA, ARGUS, BEYOND2C.",
           1, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
