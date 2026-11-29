#!/usr/bin/env python3
# Deterministic newspaper front-page renderer, standard library only.
# Produces a 1024x1024 PNG at $OUTPUT_DIR/entry.png (default /output).
# Every glyph is kept as seven separate 5-bit row masks.
import os
import struct
import zlib, binascii
from pathlib import Path
_GLYPHS = {
    'A': (14, 17, 17, 31, 17, 17, 17),
    'B': (30, 17, 17, 30, 17, 17, 30),
    'C': (14, 17, 16, 16, 16, 17, 14),
    'D': (30, 17, 17, 17, 17, 17, 30),
    'E': (31, 16, 16, 30, 16, 16, 31),
    'F': (31, 16, 16, 30, 16, 16, 16),
    'G': (14, 17, 16, 23, 17, 17, 15),
    'H': (17, 17, 17, 31, 17, 17, 17),
    'I': (14, 4, 4, 4, 4, 4, 14),
    'J': (7, 2, 2, 2, 2, 18, 12),
    'K': (17, 18, 20, 24, 20, 18, 17),
    'L': (16, 16, 16, 16, 16, 16, 31),
    'M': (17, 27, 21, 21, 17, 17, 17),
    'N': (17, 25, 21, 19, 17, 17, 17),
    'O': (14, 17, 17, 17, 17, 17, 14),
    'P': (30, 17, 17, 30, 16, 16, 16),
    'Q': (14, 17, 17, 17, 21, 18, 13),
    'R': (30, 17, 17, 30, 20, 18, 17),
    'S': (15, 16, 16, 14, 1, 1, 30),
    'T': (31, 4, 4, 4, 4, 4, 4),
    'U': (17, 17, 17, 17, 17, 17, 14),
    'V': (17, 17, 17, 17, 17, 10, 4),
    'W': (17, 17, 17, 21, 21, 27, 17),
    'X': (17, 17, 10, 4, 10, 17, 17),
    'Y': (17, 17, 10, 4, 4, 4, 4),
    'Z': (31, 1, 2, 4, 8, 16, 31),
    '0': (14, 17, 19, 21, 25, 17, 14),
    '1': (4, 12, 4, 4, 4, 4, 14),
    '2': (14, 17, 1, 6, 8, 16, 31),
    '3': (30, 1, 1, 14, 1, 1, 30),
    '4': (2, 6, 10, 18, 31, 2, 2),
    '5': (31, 16, 30, 1, 1, 17, 14),
    '6': (6, 8, 16, 30, 17, 17, 14),
    '7': (31, 1, 2, 4, 8, 8, 8),
    '8': (14, 17, 17, 14, 17, 17, 14),
    '9': (14, 17, 17, 15, 1, 2, 12),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 12, 12),
    ',': (0, 0, 0, 0, 12, 4, 8),
    '-': (0, 0, 0, 14, 0, 0, 0),
    '%': (25, 26, 2, 4, 8, 11, 19),
    '(': (2, 4, 8, 8, 8, 4, 2),
    ')': (8, 4, 2, 2, 2, 4, 8),
    '/': (1, 2, 2, 4, 8, 8, 16),
    "'": (4, 4, 8, 0, 0, 0, 0),
    ':': (0, 12, 0, 0, 0, 12, 0),
    ';': (0, 12, 0, 12, 4, 8, 0),
    '!': (4, 4, 4, 4, 4, 0, 4),
    '?': (14, 17, 1, 2, 4, 0, 4),
    '+': (0, 4, 4, 31, 4, 4, 0),
    '=': (0, 0, 31, 0, 31, 0, 0),
    '$': (4, 15, 20, 14, 5, 30, 4),
}
def _chunk(tag, data):
    block = tag + data
    head = len(data).to_bytes(4, "big")
    tail = (binascii.crc32(block) & 0xFFFFFFFF).to_bytes(4, "big")
    return head + block + tail
def encode_png(rgb, width, height):
    stride = 3 * width
    raw = bytearray(height * (stride + 1))
    for r in range(height):
        at = r * (stride + 1)
        raw[at] = 0
        raw[at + 1:at + 1 + stride] = rgb[r * stride:(r + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 9)
    parts = [_chunk(b"IHDR", ihdr), _chunk(b"IDAT", idat), _chunk(b"IEND", b"")]
    return b"\x89PNG\r\n\x1a\n" + b"".join(parts)
class Canvas:
    def __init__(self, width, height, bg):
        self.width = width
        self.height = height
        self.pix = bytearray(bytes(bg) * (width * height))
    def set(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            index = 3 * (x + y * self.width)
            self.pix[index:index + 3] = bytes(colour)
    def rect(self, x, y, w, h, colour):
        right = min(self.width, x + w)
        bottom = min(self.height, y + h)
        left = x if x > 0 else 0
        top = y if y > 0 else 0
        span = bytes(colour) * (right - left)
        row = top
        while row < bottom:
            start = 3 * (row * self.width + left)
            self.pix[start:start + len(span)] = span
            row += 1
    def line(self, x0, y0, x1, y1, colour):
        dx = x1 - x0
        dy = y1 - y0
        sx = 1 if dx >= 0 else -1
        sy = 1 if dy >= 0 else -1
        adx = abs(dx)
        ady = -abs(dy)
        e = adx + ady
        cx, cy = x0, y0
        while (cx, cy) != (x1, y1):
            self.set(cx, cy, colour)
            twice = e << 1
            if twice >= ady:
                e += ady
                cx += sx
            if twice <= adx:
                e += adx
                cy += sy
        self.set(cx, cy, colour)
    def thick_line(self, x0, y0, x1, y1, w, colour):
        for d in range(w):
            self.line(x0, y0 + d, x1, y1 + d, colour)
    def disc(self, cx, cy, r, colour):
        limit = r * r
        for k in range(2 * r + 1):
            yy = cy - r + k
            dy = yy - cy
            for j in range(2 * r + 1):
                xx = cx - r + j
                if (xx - cx) ** 2 + dy * dy <= limit:
                    self.set(xx, yy, colour)
    def tri(self, cx, y_top, half, h, colour):
        for i in range(h):
            w = half * (h - i) // h
            w = w if w >= 1 else 1
            self.rect(cx - w, y_top + i, 2 * w, 1, colour)
    def char(self, x, y, ch, scale, colour):
        rows = _GLYPHS.get(ch) or _GLYPHS[" "]
        for r, bits in enumerate(rows):
            for col in range(5):
                if bits & (1 << (4 - col)):
                    self.rect(x + col * scale, y + r * scale, scale, scale, colour)
    def text(self, x, y, s, scale, colour):
        cursor = x
        for ch in s.upper():
            self.char(cursor, y, ch, scale, colour)
            cursor += 6 * scale
        return cursor
    def text_width(self, s, scale):
        return 6 * scale * len(s) - scale
    def centred(self, y, s, scale, colour):
        left = (self.width - self.text_width(s, scale)) // 2
        self.text(left, y, s, scale, colour)
def wrap(text, max_chars):
    words = text.split()
    result = []
    acc = ""
    idx = 0
    while idx < len(words):
        piece = words[idx]
        joined = acc + " " + piece if acc else piece
        if len(joined) <= max_chars:
            acc = joined
        else:
            if acc:
                result.append(acc)
            acc = piece
        idx += 1
    if acc:
        result.append(acc)
    return result
WIDTH, HEIGHT = 1024, 1024
_PALETTE = {
    "INK": (22, 22, 22),
    "PAPER": (247, 242, 231),
    "NAVY": (18, 38, 66),
    "BLUE": (38, 84, 140),
    "RED": (178, 34, 34),
    "ORANGE": (214, 106, 32),
    "GOLD": (201, 162, 39),
    "GREEN": (46, 125, 72),
    "GREY": (110, 110, 108),
    "WHITE": (255, 255, 255),
    "RULE": (200, 198, 190),
    "CARD": (255, 255, 255),
    "SKY": (16, 32, 58),
    "SEA": (232, 238, 244),
    "LAND": (190, 200, 190),
}
INK, PAPER, NAVY, BLUE, RED, ORANGE, GOLD, GREEN, GREY, WHITE, RULE, CARD, SKY, SEA, LAND = (
    _PALETTE["INK"], _PALETTE["PAPER"], _PALETTE["NAVY"], _PALETTE["BLUE"],
    _PALETTE["RED"], _PALETTE["ORANGE"], _PALETTE["GOLD"], _PALETTE["GREEN"],
    _PALETTE["GREY"], _PALETTE["WHITE"], _PALETTE["RULE"], _PALETTE["CARD"],
    _PALETTE["SKY"], _PALETTE["SEA"], _PALETTE["LAND"],
)
REGION_COL = dict((
    ("GLOBAL", (110, 110, 108)),
    ("OCEANIA", (120, 70, 140)),
    ("NORTH AMERICA", (18, 38, 66)),
    ("SOUTH AMERICA", (0, 128, 128)),
    ("AFRICA", (201, 162, 39)),
    ("EUROPE", (46, 125, 72)),
    ("MIDDLE EAST", (178, 34, 34)),
    ("ASIA", (38, 84, 140)),
))
MID = [
    ["EUROPE", "1,246 DRONES DOWNED; 9 KILLED"],
    ["EUROPE", "UKRAINE HITS 40 SITES IN 50 DAYS"],
    ["MIDDLE EAST", "US DISABLES TANKER IN GULF OF OMAN"],
    ["MIDDLE EAST", "HOUTHIS, SAUDIS TRADE MISSILE FIRE"],
    ["GLOBAL", "WALL STREET REBOUNDS; S+P +1.6%"],
    ["GLOBAL", "SANOFI TO BUY INSMED FOR $41BN"],
    ["ASIA", "TAIWAN VOTES; DPP BEST IN A DECADE"],
    ["OCEANIA", "LABOR LOSES VICTORIA AFTER 12 YEARS"],
    ["AFRICA", "CULT PASTOR GUILTY OVER 123 DEATHS"],
    ["NORTH AMERICA", "CANADA UPHOLDS QUEBEC SYMBOLS BAN"],
]
LIST = [
    "EU BUDGET STALLS; 45BN UKRAINE AID DEFERRED",
    "N. KOREA HACKERS LAUNDER $6.3BN CRYPTO HAUL",
    "UK NET MIGRATION FALLS TO 77,000",
    "MAGNITUDE 5 QUAKE HITS LOS ANGELES COAST",
    "13 NIGER GUARDS KILLED IN ANTI-TERROR ATTACK",
    "UGANDA BEGINS FIRST MRNA EBOLA VACCINE TRIAL",
    "EL NINO FLOODS HIT PERU AND ECUADOR",
    "400+ MIGRANTS RESCUED OFF GREECE IN A DAY",
    "9 UKRAINIAN CHILDREN COME HOME",
    "KIM PROMISES MORE NUCLEAR ARMS",
    "IT OUTAGE HITS BELGIAN TRAIN STATIONS",
    "FALKLANDS OIL DRILLING BID REJECTED",
    "TWO US JETS CLIP AT WASHINGTON AIRPORT",
    "NY SENATE LEADER STEWART-COUSINS DIES AT 76",
    "US FORCES REPEL DRONES AT RAF BASE",
    "TRUMP UNSURE IF PUTIN JOINS FLORIDA G20",
    "ERDOGAN RATIFIES SAUDI-PAKISTAN DEFENCE PACT",
    "HEGSETH MEETS INTERIM LEADERS IN CARACAS",
    "BITCOIN SLIPS BACK BELOW $60,000",
    "MYANMAR STRIKES KILL DOZENS AT WEDDING",
]
DOTS = [
    [-3.7, 40.4, -24, 10],
    [71.2, 34.9, 0, 0],
    [34.5, 31.5, -8, 16],
    [30.5, 50.5, -18, 4],
    [36.0, 45.0, 16, -6],
    [59.0, 24.0, 12, 12],
    [46.7, 24.6, -14, -8],
    [-74.0, 40.7, -12, 10],
    [2.35, 48.85, 14, -18],
    [121.5, 25.0, 0, 0],
    [145.0, -37.8, 0, 0],
    [39.7, -4.05, 0, 0],
    [-75.7, 45.4, 12, -8],
]
MARKETS = [
    ["S+P", 1.60], ["NAS", 2.31], ["FTSE", 0.84], ["BRENT", 0.22],
    ["GOLD", 2.91], ["SILVER", 7.81], ["GAS", -4.57], ["BOV", -0.13],
]
_FOOTERS = [
    "DATE CHECK: ALL STORIES FIRST REPORTED SATURDAY 28 NOVEMBER 2026",
    "SOURCES: AP / REUTERS / BLOOMBERG / BBC / GUARDIAN - 28 NOV 2026",
]
FOOTER1, FOOTER2 = _FOOTERS
ICON_KIND = dict(zip(range(4, 14), [
    "drone", "strike", "ship", "flame", "market",
    "cpi", "treaty", "court", "court", "court",
]))
def _paint_strike(c, x, y, w, h):
    cx = x + w // 2
    cy = y + h // 2
    for ox, oy in ((0, -12), (-14, -8), (14, -8), (-16, 6), (16, 6)):
        c.line(cx, cy, cx + ox, cy + oy, ORANGE)
    c.disc(cx, cy, 8, RED)
    c.disc(cx, cy, 4, GOLD)
def _paint_treaty(c, x, y, w, h):
    cx = x + w // 2
    c.rect(x + 90, y + 6, 52, 24, GREEN)
    c.rect(x + 30, y + 6, 52, 24, BLUE)
    for px, py, pw in ((x + 36, y + 12, 40), (x + 96, y + 12, 40),
                       (x + 36, y + 18, 28), (x + 96, y + 18, 28)):
        c.rect(px, py, pw, 2, WHITE)
    c.disc(cx, y + h - 8, 9, RED)
    c.line(cx - 1, y + h - 4, cx + 5, y + h - 12, WHITE)
    c.line(cx - 4, y + h - 8, cx - 1, y + h - 4, WHITE)
def _paint_court(c, x, y, w, h):
    cx = x + w // 2
    c.tri(cx, y + 2, 30, 10, NAVY)
    for px in (x + 6, cx - 4, x + w - 14):
        c.rect(px, y + 14, 8, h - 18, NAVY)
    c.rect(x, y + h - 4, w, 4, NAVY)
def _paint_drone(c, x, y, w, h):
    cx = x + w // 2
    cy = y + h // 2
    c.line(x + w - 8, y + 8, x + 8, y + h - 8, INK)
    c.line(x + 8, y + 8, x + w - 8, y + h - 8, INK)
    c.disc(cx, cy, 7, RED)
    c.disc(cx, cy, 3, WHITE)
def _paint_cpi(c, x, y, w, h):
    for i, bh in enumerate((10, 18, 14, 24)):
        c.rect(x + 10 + i * 16, y + h - 4 - bh, 10, bh, GREEN)
def _paint_market(c, x, y, w, h):
    span = w - 16
    c.rect(x + 8, y + 12, w - 16, h - 12, BLUE)
    for i in range(5):
        col = WHITE if i % 2 else RED
        c.rect(x + 8 + i * span // 5, y + 4, span // 5, 8, col)
    c.rect(x + 22, y + 20, 20, 10, WHITE)
def _paint_flame(c, x, y, w, h):
    mid = x + w // 2
    for top, half, tall, col in ((y + 2, 12, 22, ORANGE),
                                 (y + 12, 7, 14, RED),
                                 (y + 20, 4, 8, GOLD)):
        c.tri(mid, top, half, tall, col)
    c.rect(x + 20, y + h - 6, w - 40, 6, INK)
def _paint_ship(c, x, y, w, h):
    for rx, ry, rw, rh, col in (
            (x, y + h - 12, w, 12, BLUE),
            (x + 30, y + h - 30, w - 60, 18, RED),
            (x + 60, y + 8, 8, h - 38, INK)):
        c.rect(rx, ry, rw, rh, col)
    c.tri(x + 64, y + 2, 16, 10, WHITE)
    c.rect(x + 90, y + h - 40, 30, 10, WHITE)
def _paint_fallback(c, x, y, w, h):
    c.rect(x, y, w, h, colour=GREY)
_ICONS = dict((
    ("drone", _paint_drone),
    ("cpi", _paint_cpi),
    ("market", _paint_market),
    ("flame", _paint_flame),
    ("ship", _paint_ship),
    ("strike", _paint_strike),
    ("treaty", _paint_treaty),
    ("court", _paint_court),
))
def draw_icon(c, kind, x, y, w, h):
    painter = _ICONS.get(kind, _paint_fallback)
    painter(c, x, y, w, h)
def draw_ballot(c, x, y, w, h):
    X, Y, W, H = x, y, w, h
    c.rect(X, Y, W, H, WHITE)
    c.rect(X, Y + H - 18, W, 18, (210, 205, 195))
    c.rect(X + 90, Y + 40, 140, 44, NAVY)
    c.rect(X + 110, Y + 36, 100, 6, INK)
    c.rect(X + 130, Y + 6, 60, 32, WHITE)
    for ry in (Y + 6, Y + 35):
        c.rect(X + 130, ry, 60, 3, RED)
    c.line(X + 240, Y + 46, X + 252, Y + 58, RED)
    c.line(X + 252, Y + 58, X + 272, Y + 30, RED)
    for bx in (X + 20, X + 240):
        c.rect(bx, Y + H - 30, 60, 8, RED)
        c.rect(bx, Y + H - 20, 60, 8, GOLD)
    c.rect(X, Y + H - 6, W, 6, RED)
def draw_school(c, x, y, w, h):
    X, Y, W, H = x, y, w, h
    c.rect(X, Y, W, H, WHITE)
    c.rect(X, Y + H - 18, W, 18, (210, 205, 195))
    c.rect(X + 70, Y + 44, 180, 42, GREY)
    c.tri(X + 160, Y + 22, 100, 22, NAVY)
    for wx in (X + 80, X + 130, X + 180):
        c.rect(wx, Y + 54, 24, 20, WHITE)
    c.rect(X + 150, Y + 66, 20, 20, NAVY)
    cx = X + 260
    cy = Y + 22
    for dx, dy in ((-22, -8), (-8, -16), (8, -16), (20, -6),
                   (-24, 6), (24, 6), (-10, 12), (10, 12)):
        c.line(cx, cy, cx + dx, cy + dy, ORANGE)
    c.disc(X + 40, Y + 16, 6, GREY)
    c.disc(cx, cy, 9, RED)
    c.disc(cx, cy, 4, GOLD)
    c.disc(X + 52, Y + 10, 4, GREY)
    c.rect(X, Y + H - 6, W, 6, RED)
def draw_clinic(c, x, y, w, h):
    X, Y, W, H = x, y, w, h
    c.rect(X, Y, W, H, WHITE)
    c.rect(X, Y + H - 18, W, 18, (210, 205, 195))
    c.rect(X + 70, Y + 40, 180, 46, BLUE)
    c.rect(X + 150, Y + 48, 20, 34, WHITE)
    c.rect(X + 140, Y + 58, 40, 14, WHITE)
    c.rect(X + 152, Y + 50, 16, 30, RED)
    c.rect(X + 142, Y + 60, 36, 10, RED)
    for wx in (X + 84, X + 210):
        c.rect(wx, Y + 56, 20, 16, WHITE)
    cx = X + 268
    cy = Y + 24
    for dx, dy in ((-20, -8), (-8, -14), (8, -14), (18, -6),
                   (-22, 6), (22, 6), (-10, 10), (10, 10)):
        c.line(cx, cy, cx + dx, cy + dy, ORANGE)
    c.rect(X, Y + H - 6, W, 6, RED)
    c.disc(cx, cy, 8, RED)
    c.disc(cx, cy, 4, GOLD)
HEAD = [
    [20, draw_ballot, ["1. SPAIN VOTES IN", "SNAP ELECTION",
                       "RIGHT LEADS POLLS; SANCHEZ FACES DEFEAT"]],
    [352, draw_school, ["2. BLAST BESIDE", "AFGHAN SCHOOL",
                        "10 PUPILS KILLED, 110 HURT IN KUNAR"]],
    [684, draw_clinic, ["3. ISRAEL KILLS 2", "MSF STAFF IN GAZA",
                        "CLINIC HIT; 6 DEAD AT NASSER HOSPITAL"]],
]
def _draw_masthead(c):
    c.rect(20, 70, WIDTH - 40, 4, RED)
    c.centred(12, "SATURDAY 28 NOVEMBER 2026", 3, INK)
    c.centred(48, "33 STORIES - 8 REGIONS - ONE DAY", 2, RED)
    c.centred(82, "EUROPE 9 - MIDDLE EAST 4 - ASIA 5 - AFRICA 3 - NORTH AMERICA 4 - SOUTH AMERICA 3 - OCEANIA 1 - GLOBAL 4", 1, INK)
    c.centred(140, "THE DAY IN BRIEF - SPAIN VOTES - SCHOOL BLAST - GAZA CLINIC - 1,246 DRONES - WALL ST REBOUNDS", 1, GREY)
    c.rect(20, 100, WIDTH - 40, 30, NAVY)
    c.centred(108, "S+P 7,297 +1.6% - NASDAQ +2.3% - GOLD $3,668 +2.9% - BTC BELOW $60K", 2, WHITE)
def _draw_headlines(c):
    top = 158
    wide = 320
    for hx, painter, captions in HEAD:
        painter(c, hx, top, wide, 104)
        for dy, cap, sc, col in ((112, captions[0], 2, INK),
                                 (134, captions[1], 2, INK),
                                 (156, captions[2], 1, GREY)):
            c.text(hx, top + dy, cap, sc, col)
def _draw_markets(c):
    c.text(20, 330, "FRIDAY'S MARKETS - % CHANGE ON THE DAY", 1, NAVY)
    floor = 378
    for i, (code, pct) in enumerate(MARKETS):
        col = GREEN if pct >= 0 else RED
        bh = 4 + int(abs(pct) * 2.5)
        gx = 20 + i * 123
        c.rect(gx + 52, floor - bh, 18, bh, col)
        label = ("+" if pct >= 0 else "") + ("%.2f" % pct) + "%"
        lx = gx + (123 - c.text_width(label, 1)) // 2
        c.text(lx, floor - bh - 9, label, 1, INK)
        nx = gx + (123 - c.text_width(code, 1)) // 2
        c.text(nx, floor + 4, code, 1, GREY)
def _draw_middle_cards(c):
    cw, ch = 190, 118
    for i, (region, text) in enumerate(MID):
        col = i % 5
        row = i // 5
        x = 20 + col * (cw + 8)
        y = 396 + row * (ch + 10)
        num = 4 + i
        accent = REGION_COL[region]
        c.rect(x, y, cw, ch, CARD)
        c.rect(x, y, cw, 2, accent)
        c.rect(x, y + 6, 24, 20, NAVY)
        c.text(x + (24 - c.text_width(str(num), 2)) // 2, y + 10, str(num), 2, WHITE)
        c.text(x + cw - 4 - c.text_width(region, 1), y + 10, region, 1, accent)
        draw_icon(c, ICON_KIND[num], x + 8, y + 32, cw - 16, 34)
        ly = y + 72
        for line in wrap(text, 28)[:3]:
            c.text(x + 6, ly, line, 1, INK)
            ly += 10
def _draw_map(c, by):
    mx, my, mw2, mh2 = 32, by + 34, 276, 210
    c.rect(20, by, 300, 290, CARD)
    c.rect(20, by, 300, 2, NAVY)
    head = "WHERE IT HAPPENED"
    c.text(32, by + 10, head, 2, NAVY)
    landmasses = [[28, 32, 66, 45], [104, 24, 56, 53], [170, 40, 76, 45],
                  [190, 104, 48, 30], [38, 104, 38, 38]]
    c.rect(mx, my, mw2, mh2, SEA)
    for box in landmasses:
        c.rect(mx + box[0], my + box[1], box[2], box[3], LAND)
    c.text(32, by + 256, "DOTS 1-13 MARK THE TOP STORIES", 1, GREY)
    for i, (lon, lat, ox, oy) in enumerate(DOTS):
        dx = mx + int((lon + 180) / 360.0 * mw2) + ox
        dy = my + int((90 - lat) / 180.0 * mh2) + oy
        num = 1 + i
        c.rect(dx - 7, dy - 7, 14, 14, RED)
        c.text(dx - c.text_width(str(num), 1) // 2, dy - 4, str(num), 1, WHITE)
def _draw_list(c, by):
    for x, start, stop in [[336, 0, 10], [688, 10, len(LIST)]]:
        ly = by + 6
        for j in range(start, stop):
            text = LIST[j]
            num = 14 + j
            for line in wrap(str(num) + ". " + text, 48)[:2]:
                c.text(x, ly, line, 1, INK)
                ly = ly + 11
            ly = ly + 4
def render():
    canvas = Canvas(WIDTH, HEIGHT, PAPER)
    _draw_masthead(canvas)
    _draw_headlines(canvas)
    _draw_markets(canvas)
    _draw_middle_cards(canvas)
    _draw_map(canvas, 654)
    _draw_list(canvas, 654)
    canvas.rect(20, 956, WIDTH - 40, 2, RULE)
    canvas.text(20, 970, FOOTER1, 1, RED)
    canvas.text(20, 988, FOOTER2, 1, GREY)
    return bytes(canvas.pix)
def main():
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    blob = encode_png(render(), WIDTH, HEIGHT)
    dest = out_dir / "entry.png"
    dest.write_bytes(blob)
    print("Wrote %d bytes to %s (%dx%d)" % (len(blob), dest, WIDTH, HEIGHT))
if __name__ == '__main__':
    main()
