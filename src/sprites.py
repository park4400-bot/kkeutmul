"""Draw the 32x32 pixel desserts in code and write them as PNG files (no packages needed)."""
import struct
import sys
import zlib
from pathlib import Path

INK, WHITE, CREAM, PINK = "#4a1420", "#ffffff", "#fff3df", "#ffb9c4"
RED, DRED, SEED, LEAF, DLEAF = "#e0263f", "#a8102c", "#ffdc8a", "#4f9a3c", "#2f6b2b"
GOLD, TAN, BROWN, DBROWN, COCOA = "#f0bb62", "#d9923f", "#a75f24", "#74391a", "#54291a"
PLATE, GLASS = "#dfe6ee", "#d9ecf5"


class Art:
    def __init__(self, width=32, height=32):
        self.w, self.h = width, height
        self.g = [[None] * width for _ in range(height)]

    def dot(self, x, y, color, on=None):
        """Paint one pixel; with on, only where that colour (or one of them) already is."""
        if 0 <= x < self.w and 0 <= y < self.h and (on is None or self.g[y][x] in on):
            self.g[y][x] = color
        return self

    def dots(self, points, color, on=None):
        for x, y in points:
            self.dot(x, y, color, on)
        return self

    def rect(self, x0, y0, x1, y1, color, on=None):
        return self.dots([(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)], color, on)

    def ell(self, cx, cy, rx, ry, color, on=None):
        return self.dots([(x, y) for y in range(self.h) for x in range(self.w)
                          if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1], color, on)

    def poly(self, pts, color, on=None):
        for y in range(self.h):
            xs = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= y + .5) != (y1 <= y + .5):
                    xs.append(x0 + (y + .5 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                self.dots([(x, y) for x in range(self.w) if a <= x + .5 <= b], color, on)
        return self

    def berry(self, x, y, big=False):
        """Whole strawberry with its crown, centred on x, top at y."""
        r = 3.3 if big else 2.4
        self.ell(x, y + r, r, r - .2, RED).poly([(x - r + .6, y + r), (x + r + .4, y + r), (x + .5, y + r * 2.5)], RED)
        self.dots([(x + int(r), y + i) for i in range(2, int(2 * r))] + [(x + int(r) - 1, y + int(2 * r) - 1)], DRED, {RED})
        self.dots([(x - 1, y + 3), (x + 1, y + 4)] + ([(x - 1, y + 6), (x + 1, y + 7)] if big else []), SEED, {RED})
        return self.dots([(x - 1, y), (x, y), (x + 1, y), (x, y - 1), (x - 2, y + 1), (x + 2, y + 1)], LEAF)

    def line(self):
        """Dark outline around everything drawn so far."""
        edge = [(x, y) for y in range(self.h) for x in range(self.w) if self.g[y][x] is None and any(
            0 <= x + a < self.w and 0 <= y + b < self.h and self.g[y + b][x + a] not in (None, INK) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        return self.dots(edge, INK)

    def plate(self, y=27, rx=14):
        return self.ell(15.5, y, rx, 2.6, WHITE).rect(0, y + 1, 31, y + 3, PLATE, {WHITE})

    def bowl(self, y, color, shade, rx=12):
        self.dots([(x, yy) for yy in range(y, self.h) for x in range(self.w) if ((x - 15.5) / rx) ** 2 + ((yy - y) / 10) ** 2 <= 1], color)
        self.rect(11, y + 9, 20, y + 11, color)
        return self.dots([(x, yy) for yy in range(y, 32) for x in range(int(15.5 + rx * .45), 32)], shade, {color})

    def glass(self, color, top=9, bottom=28):
        self.poly([(8, top), (24, top), (22, bottom + 1), (10, bottom + 1)], color)
        return self.rect(10, top + 2, 10, bottom - 3, WHITE, {color})

    def png(self, scale=1):
        raw = b"".join((b"\0" + b"".join((bytes.fromhex(c[1:]) + b"\xff" if c else b"\0" * 4) * scale for c in row)) * scale for row in self.g)
        chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w * scale, self.h * scale, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def strawberry():
    a = Art().plate()
    a.rect(5, 13, 26, 26, GOLD).rect(5, 24, 26, 26, TAN).rect(5, 17, 26, 21, CREAM).rect(4, 11, 27, 14, WHITE)
    for x in (6, 11, 16, 21):
        a.dots([(x + i, 15) for i in range(3)] + [(x + 1, 16)], WHITE)
        a.rect(x + 1, 18, x + 3, 20, RED).dot(x + 2, 19, PINK)
    return a.berry(9, 5).berry(16, 4).berry(23, 5).line()


def bungeo():
    a = Art().poly([(21, 15), (30, 7), (28, 15), (30, 24), (21, 17)], GOLD).ell(13, 16, 11.5, 7.5, GOLD)
    a.poly([(10, 9), (19, 9), (17, 5), (12, 6)], TAN)
    a.dots([(x, y) for y in range(20, 26) for x in range(32)], TAN, {GOLD})
    for x in range(12, 23, 4):
        for y in range(11, 22, 4):
            a.dots([(x, y), (x + 1, y + 1), (x + 1, y + 2), (x, y + 3)], BROWN, {GOLD, TAN})
            a.dots([(x + 2, y + 2), (x + 3, y + 3), (x + 3, y)], BROWN, {GOLD, TAN})
    a.dots([(9, y) for y in range(11, 22)] + [(10, 10), (10, 22)], BROWN, {GOLD, TAN})
    a.rect(4, 13, 6, 15, WHITE).dots([(5, 14)], INK).dots([(2, 18), (3, 18), (4, 19)], BROWN)
    return a.dots([(25, 13), (26, 12), (27, 11), (25, 16), (26, 16), (27, 16), (25, 18), (26, 19), (27, 20)], BROWN, {GOLD, TAN}).line()


def hotteok():  # flat griddled disc, syrup leaking, held in folded paper
    a = Art().ell(15.5, 14, 13, 11.5, TAN).ell(15, 13, 11.5, 10, GOLD)
    for x, y, rx, ry in ((9, 9, 3.5, 2), (19, 7, 4, 2), (14, 14, 4.5, 2.5), (23, 13, 2.5, 3), (7, 16, 2, 2)):
        a.ell(x, y, rx, ry, BROWN, {GOLD, TAN}).ell(x, y, rx - 1.2, ry - .9, TAN, {BROWN})
    a.poly([(19, 15), (27, 16), (25, 21), (21, 25), (17, 21)], DBROWN).dots([(20, 17), (23, 18), (21, 20), (25, 17), (19, 20)], SEED).dots([(22, 16), (24, 20)], LEAF)
    a.poly([(1, 18), (16, 24), (31, 20), (26, 31), (6, 31)], WHITE)
    return a.poly([(16, 24), (31, 20), (26, 31), (18, 31)], PLATE, {WHITE}).line()


def sweetpotato():
    a = Art().poly([(2, 12), (10, 6), (22, 8), (30, 17), (25, 25), (12, 25), (4, 20)], "#8d3350")
    a.poly([(3, 18), (28, 20), (25, 25), (12, 25)], "#6a2139", {"#8d3350"})
    a.poly([(9, 11), (20, 10), (25, 16), (20, 21), (11, 19)], "#ffc23d").poly([(11, 13), (19, 12), (22, 16), (18, 18), (13, 17)], "#ffdd70")
    a.dots([(6, 13), (5, 16), (26, 22), (14, 23), (20, 23)], "#c0688a", {"#8d3350", "#6a2139"})
    return a.line().dots([(13, 5), (14, 4), (13, 3), (14, 2), (20, 6), (21, 5), (20, 4), (21, 3)], "#c98f97")


def stollen():
    a = Art().plate()
    a.poly([(3, 19), (9, 10), (23, 8), (29, 13), (29, 24), (26, 27), (5, 27)], TAN)
    a.poly([(3, 19), (9, 10), (23, 8), (29, 13), (18, 15), (14, 20), (6, 20)], WHITE)
    a.ell(22, 20, 7.5, 7, BROWN).ell(22, 20, 6, 5.6, GOLD)
    a.dots([(19, 17), (20, 17), (25, 21), (19, 23)], RED).dots([(23, 17), (18, 20), (24, 24)], COCOA).dots([(25, 18), (21, 23)], LEAF)
    a.ell(22, 20, 2, 1.7, CREAM)
    return a.dots([(9, 15), (12, 12), (16, 11), (7, 18), (20, 10), (13, 17)], PLATE, {WHITE}).line()


def patjuk():
    a = Art().bowl(14, WHITE, PLATE, 13).ell(15.5, 14, 13, 4.5, WHITE).ell(15.5, 14, 11, 3.4, "#7c2a2c")
    a.dots([(8, 14), (12, 16), (21, 12), (23, 15), (17, 16), (13, 12)], "#a8484a", {"#7c2a2c"})
    for x, y in ((11, 13), (17, 13), (21, 14)):
        a.ell(x, y, 1.7, 1.4, WHITE)
    return a.rect(4, 19, 27, 19, "#6c8fb8", {WHITE, PLATE}).line().dots([(11, 7), (12, 6), (11, 5), (12, 4), (19, 7), (20, 6), (19, 5), (20, 4)], "#c98f97")


def vinchaud():
    a = Art().poly([(6, 9), (24, 9), (22, 28), (8, 28)], GLASS).poly([(7, 12), (23, 12), (21, 27), (9, 27)], "#9c1638")
    a.rect(24, 14, 27, 15, GLASS).rect(27, 15, 28, 21, GLASS).rect(23, 21, 27, 22, GLASS)
    a.rect(7, 12, 23, 13, "#c92f52", {"#9c1638"}).ell(13, 13, 4.5, 4.5, "#ff9a2e").ell(13, 13, 3.2, 3.2, "#ffc766")
    a.dots([(13, y) for y in range(10, 17)] + [(x, 13) for x in range(10, 17)], "#ff9a2e")
    a.poly([(18, 2), (20, 2), (20, 15), (18, 15)], BROWN).dots([(19, y) for y in range(3, 13, 2)], DBROWN)
    return a.dots([(9, 18), (9, 19), (9, 20), (10, 23)], "#e0637f").line()


def gyul():  # mandarin mochi cut in half
    a = Art().ell(11, 16, 9.5, 9, "#ff9526").ell(8, 13, 3, 2, "#ffbe5c").dots([(10, 7), (11, 7), (11, 6)], DLEAF).poly([(11, 7), (18, 3), (19, 6), (13, 9)], LEAF)
    a.ell(21, 20, 9.5, 9, CREAM).ell(21, 20, 7.8, 7.4, WHITE).ell(21, 20, 6.5, 6.2, "#ffa63a")
    for i in range(-6, 7):
        a.dots([(21 + i, 20), (21, 20 + i), (21 + i, 20 + i), (21 + i, 20 - i)], "#ffe0a6", {"#ffa63a"})
    return a.line()


def mugwort():  # mugwort rice cakes in bean powder
    a = Art().plate()
    for x, y in ((3, 17), (16, 17), (9, 8)):
        a.rect(x, y, x + 12, y + 9, "#6f9a4a").rect(x, y, x + 12, y + 2, "#94bd68").rect(x + 10, y + 3, x + 12, y + 9, "#527a35")
        a.dots([(x + 2, y + 1), (x + 5, y), (x + 8, y + 1), (x + 3, y + 5), (x + 7, y + 7), (x + 11, y + 1), (x + 6, y + 4)], "#f0d68e")
        a.dots([(x + 4, y + 7), (x + 8, y + 4)], "#3f6128").rect(x, y + 9, x + 12, y + 9, INK)
    a.poly([(14, 7), (11, 2), (16, 4), (19, 1), (19, 7)], LEAF)
    return a.line()


def blossom():  # cherry blossom latte
    a = Art().glass("#ffc9d6").rect(8, 9, 23, 13, WHITE, {"#ffc9d6"}).rect(8, 22, 23, 28, "#f592ae", {"#ffc9d6", WHITE})
    a.ell(15.5, 9, 8, 3, WHITE)
    for dx, dy in ((0, -3), (3, -1), (2, 3), (-2, 3), (-3, -1)):
        a.ell(15 + dx, 7 + dy, 2, 2, "#ff9cb8")
    return a.dots([(15, 7), (14, 7), (16, 7), (15, 6), (15, 8)], "#ffe28a").dots([(12, 18), (18, 16), (19, 20), (14, 25)], "#ff7fa3").line()


def choux():  # custard cream latte with vanilla specks
    a = Art().glass("#f6e7cf").rect(8, 19, 23, 28, "#b9783f", {"#f6e7cf", WHITE}).rect(8, 9, 23, 14, "#ffdf7e", {"#f6e7cf", WHITE})
    a.ell(15.5, 8, 8.5, 4, "#ffdf7e").ell(13, 6, 4, 2, "#fff0b8")
    a.dots([(11, 8), (15, 5), (18, 8), (20, 10), (13, 11), (16, 9), (21, 7)], DBROWN)
    a.dots([(11, 18), (14, 19), (17, 18), (20, 19), (12, 20), (18, 20)], "#dcae74").rect(10, 16, 10, 25, WHITE)
    return a.line()


def hwajeon():  # pan-fried rice cakes with azalea petals
    a = Art().plate(25, 15)
    for x, y in ((9, 19), (23, 19), (16, 10)):
        a.ell(x, y, 7.6, 5.8, INK).ell(x, y, 6.8, 5, "#f3d9a4").ell(x, y, 5.8, 4.1, "#fffaf0")
        for dx, dy in ((0, -2), (3, -1), (2, 2), (-2, 2), (-3, -1)):
            a.rect(x + dx - 1, y + dy, x + dx, y + dy + (dy < 0), "#e8559a")
        a.dots([(x, y), (x - 1, y)], "#ffe28a").dots([(x + 4, y + 2), (x + 5, y + 1)], LEAF)
    return a.line()


def odi():  # mulberry drink with two berries beside it
    a = Art().poly([(4, 8), (20, 8), (18, 29), (6, 29)], GLASS).poly([(5, 12), (19, 12), (17, 28), (7, 28)], "#5b2a6b")
    a.rect(5, 12, 19, 13, "#8a4b9c", {"#5b2a6b"}).rect(7, 16, 7, 24, "#8a4b9c").rect(13, 1, 14, 14, WHITE).dots([(13, 3), (14, 6), (13, 9)], RED)
    a.rect(9, 15, 12, 18, "#a97fb8").rect(13, 20, 16, 23, "#8f62a0")
    for x, y in ((22, 20), (27, 16)):
        a.ell(x, y + 3, 4, 6.5, "#35183f")
        a.dots([(i, j) for j in range(y - 3, y + 10) for i in range(x - 4, x + 5) if i % 3 == (j // 2) % 3 and j % 2 == 0], "#8a4b9c", {"#35183f"})
        a.dots([(x, y - 4), (x, y - 5), (x + 1, y - 6)], LEAF)
    return a.line()


def aengdu():  # cherries floating in a hwachae bowl
    a = Art().bowl(16, WHITE, PLATE, 13).ell(15.5, 16, 13, 5, WHITE).ell(15.5, 16, 11, 3.8, "#ff9aa8")
    for x, y in ((9, 15), (15, 17), (21, 15), (12, 12), (18, 12), (15, 8)):
        a.ell(x, y, 3.1, 3, INK).ell(x, y, 2.5, 2.5, RED).dots([(x - 1, y - 1)], WHITE).dots([(x + 1, y + 1)], DRED)
    a.poly([(15, 6), (18, 1), (24, 1), (21, 6)], LEAF).dots([(18, 4), (20, 3), (21, 2)], DLEAF)
    return a.rect(4, 21, 27, 21, "#e79aa5", {WHITE, PLATE}).line()


def sanddalgi():  # raspberry tart
    a = Art().poly([(3, 18), (29, 18), (25, 28), (7, 28)], GOLD)
    for x in range(5, 28, 3):
        a.rect(x, 18, x, 28, TAN, {GOLD})
    a.rect(2, 16, 29, 18, TAN).rect(4, 14, 27, 16, CREAM)
    for x, y in ((8, 11), (23, 11), (15.5, 8)):
        a.ell(x, y, 4.9, 5, INK).ell(x, y, 4.3, 4.4, "#d6245a")
        a.dots([(i, j) for j in range(32) for i in range(32) if j % 3 != 0 and (i + (j // 3 % 2) * 2) % 4 == 0], "#ff7d9f", {"#d6245a"})
        a.dots([(i, j) for j in range(0, 32, 3) for i in range(32)], "#a3123f", {"#d6245a"})
    return a.dots([(15, 3), (16, 3), (14, 2), (17, 2), (15, 2)], LEAF).line()


def bingsu():
    a = Art().ell(15.5, 15, 11, 9.5, WHITE).poly([(9, 9), (15, 2), (22, 9)], WHITE)
    a.dots([(8, 13), (11, 9), (13, 12), (20, 9), (22, 13), (9, 16), (17, 13), (24, 16)], "#cfe3f2")
    a.ell(15.5, 7, 5.5, 3.5, "#7c2a2c").dots([(12, 7), (15, 6), (18, 8), (16, 9), (14, 4)], "#b05457", {"#7c2a2c"})
    a.rect(6, 13, 9, 15, CREAM).rect(21, 12, 24, 14, "#8fb96a").rect(13, 13, 16, 15, PINK).ell(15.5, 3, 2, 2, RED).dot(16, 1, LEAF)
    return a.bowl(17, "#5b8fc4", "#3f6f9f", 12).rect(3, 17, 28, 17, WHITE).line()


def peach():  # peach cake with slices
    a = Art().plate().rect(5, 16, 26, 26, CREAM).rect(5, 24, 26, 26, GOLD).rect(5, 19, 26, 21, "#ffb37a").rect(4, 14, 27, 16, WHITE)
    a.ell(15.5, 9, 7.5, 6, "#ffae8f").ell(18, 8, 5, 4.5, "#ff8a86", {"#ffae8f"})
    a.dots([(15, y) for y in range(4, 12)], "#e56a6f").poly([(16, 4), (23, 0), (24, 4), (18, 5)], LEAF)
    return a.ell(6, 13, 2.5, 2, "#ffc08a").ell(25, 13, 2.5, 2, "#ffc08a").line()


def watermelon():
    a = Art().poly([(1, 10), (31, 10), (28, 19), (22, 25), (10, 25), (4, 19)], DLEAF)
    a.poly([(3, 10), (29, 10), (26, 18), (21, 23), (11, 23), (6, 18)], "#dff0c0").poly([(5, 10), (27, 10), (24, 17), (20, 21), (12, 21), (8, 17)], "#f2394c")
    a.rect(5, 10, 26, 10, "#ff6c78", {"#f2394c"}).dots([(9, 13), (9, 14), (14, 12), (14, 13), (19, 12), (19, 13), (23, 13), (23, 14), (12, 17), (12, 18), (17, 17), (17, 18), (21, 16)], INK)
    return a.dots([(5, 20), (6, 21), (10, 24), (16, 24), (21, 24), (25, 21)], "#7dbb56", {DLEAF}).line()


def melon():  # half melon filled with ice and balls
    a = Art().ell(15.5, 12, 11, 8, WHITE)
    for x, y in ((10, 9), (16, 6), (21, 10), (15, 11)):
        a.ell(x, y, 3.2, 3, "#a9d86e").dot(x - 1, y - 1, "#dcf3b4")
    a.bowl(16, "#b6c98a", "#94ab66", 13).rect(2, 16, 29, 17, "#e5f2bd")
    a.dots([(x, y) for y in range(19, 30) for x in range(32) if (x + y) % 5 == 0 or (x - y) % 6 == 0], "#eef3d6", {"#b6c98a", "#94ab66"})
    return a.rect(25, 3, 25, 8, LEAF).dots([(24, 3), (23, 2)], LEAF).line()


def fig():
    a = Art().poly([(10, 2), (13, 2), (20, 13), (19, 24), (12, 27), (4, 24), (3, 14)], "#6b3a72").poly([(13, 4), (20, 13), (19, 24), (14, 26)], "#4d2655", {"#6b3a72"})
    a.dots([(7, 13), (6, 16), (6, 19), (8, 11)], "#9a6aa3")
    a.ell(21, 20, 9.5, 9, "#7d4a82").ell(21, 20, 8.3, 7.8, "#f6e3c3").ell(21, 20, 6.5, 6, "#d8485c").ell(21, 20, 2.5, 2.3, "#f2a59c")
    a.dots([(17, 17), (20, 15), (24, 17), (26, 20), (24, 24), (20, 25), (17, 22), (22, 18), (19, 20)], SEED, {"#d8485c", "#f2a59c"})
    return a.line()


def bam():  # mont blanc
    a = Art().plate().rect(6, 23, 25, 26, GOLD).rect(6, 25, 25, 26, TAN).poly([(5, 23), (11, 9), (20, 9), (27, 23)], "#c9945c")
    for y in (11, 14, 17, 20):
        a.dots([(x, y + (x % 4 == 0)) for x in range(32)], "#9a6636", {"#c9945c"})
        a.dots([(x, y + 1) for x in range(0, 32, 3)], "#e6bd88", {"#c9945c"})
    a.ell(15.5, 6, 5, 4.2, "#7a3d1c").rect(12, 8, 19, 10, GOLD, {"#7a3d1c"}).dots([(13, 4), (14, 3)], "#b8713f").dot(15, 1, "#7a3d1c")
    return a.line()


def grapes():  # grape tart
    a = Art().poly([(3, 18), (29, 18), (25, 28), (7, 28)], GOLD)
    for x in range(5, 28, 3):
        a.rect(x, 18, x, 28, TAN, {GOLD})
    a.rect(2, 16, 29, 18, TAN).rect(4, 14, 27, 16, CREAM)
    for x, y in ((6, 13), (12, 13), (19, 13), (25, 13), (9, 8), (16, 8), (22, 8), (16, 4)):
        a.ell(x, y, 3.7, 3.6, INK).ell(x, y, 3, 3, "#6b3fa0").dots([(x - 1, y - 1)], "#c9a8ec").dots([(x + 1, y + 1), (x + 2, y)], "#4a2675")
    return a.poly([(17, 3), (20, 0), (25, 1), (22, 4)], LEAF).line()


def hobak():  # spiced latte, cream on top, small pumpkin beside it
    a = Art().poly([(3, 11), (19, 11), (17, 29), (5, 29)], WHITE).poly([(4, 16), (18, 16), (17, 25), (5, 25)], "#f08a2c")
    a.ell(11, 9, 8, 4, CREAM).ell(11, 5, 5, 3.5, CREAM).dots([(8, 7), (12, 5), (14, 9), (10, 3), (6, 10), (11, 9)], BROWN)
    a.ell(11, 20.5, 3.4, 2.8, "#ffd9a8").rect(11, 18, 11, 23, "#f08a2c")
    a.ell(23, 23, 7.5, 6.2, INK).ell(23, 23, 6.8, 5.5, "#f08a2c")
    a.dots([(x, y) for x in (20, 23, 26) for y in range(18, 29)], "#c9661a", {"#f08a2c"})
    return a.rect(22, 15, 23, 17, DLEAF).dots([(24, 15), (25, 14)], LEAF).line()


def mogwa():  # quince tea with slices
    a = Art().poly([(4, 9), (23, 9), (21, 27), (6, 27)], GLASS).poly([(5, 13), (22, 13), (20, 26), (7, 26)], "#f3bf3f")
    a.rect(23, 13, 27, 14, GLASS).rect(27, 14, 28, 20, GLASS).rect(22, 20, 27, 21, GLASS).ell(14, 29, 11, 1.6, WHITE)
    for x, y in ((10, 16), (17, 19)):
        a.ell(x, y, 4, 3.8, "#e39a1c").ell(x, y, 3.1, 2.9, "#fff0a8").dots([(x, y), (x - 1, y - 1), (x + 1, y - 1), (x, y + 1)], BROWN)
    return a.line().dots([(10, 6), (11, 5), (10, 4), (11, 3), (16, 6), (17, 5), (16, 4), (17, 3)], "#c98f97")


def meringue():  # roll slice: thin white shell, cream, berries
    a = Art().plate().ell(15.5, 15, 12.5, 11, "#f3dcb4").ell(15.5, 15, 11.3, 9.8, WHITE)
    a.dots([(8, 9), (11, 6), (20, 5), (25, 11), (5, 16), (26, 19)], "#fff8e8")
    for x, y in ((10, 9), (20, 9), (15, 16)):  # halved strawberries, points down
        a.poly([(x - 3.5, y), (x + 4.5, y), (x + .5, y + 7.5)], RED).rect(x - 2, y - 1, x + 2, y, RED)
        a.poly([(x - 1.2, y + .5), (x + 2.2, y + .5), (x + .5, y + 4.5)], PINK).dots([(x - 1, y - 2), (x, y - 2), (x + 1, y - 2)], LEAF)
    a.dots([(6, 17), (7, 19), (9, 21), (24, 18), (23, 20), (21, 22)], "#f3dcb4")
    return a.line()


def dujjonku():  # cocoa marshmallow ball, cut: pistachio and kadaif
    a = Art().ell(11, 15, 9.5, 9, COCOA).ell(8, 11, 3, 2, "#7d4630").dots([(12, 9), (6, 16), (10, 19), (14, 13)], "#7d4630")
    a.ell(20, 19, 10, 9.3, COCOA).ell(20, 19, 8, 7.3, "#8a5038").ell(20, 19, 6.6, 6, "#9db648")
    return a.dots([(x, y) for y in range(13, 26) for x in range(13, 28) if (x * 3 + y * 5) % 7 in (0, 3)], "#e9c56a", {"#9db648"}).dots([(17, 17), (22, 21), (20, 15), (24, 18)], "#6b8a2c").line()


def fruitmochi():  # mochi cut open around a strawberry, a whole one behind
    a = Art().plate(27, 15).ell(23, 19, 7.5, 7, INK).ell(23, 19, 7, 6.4, WHITE).dots([(20, 15), (21, 14)], PLATE).ell(25, 21, 3, 2, "#ffe3ea")
    a.ell(12, 17, 10.5, 10, INK).ell(12, 17, 9.8, 9.2, WHITE).ell(12, 17, 7.8, 7.4, "#8c3b43").ell(12, 17, 6.2, 6, RED)
    a.poly([(12, 12), (16, 17), (12, 22), (8, 17)], PINK).poly([(12, 14), (14, 17), (12, 20), (10, 17)], WHITE)
    return a.dots([(7, 15), (17, 15), (8, 20), (16, 20)], SEED, {RED}).line()


def pizzaseolgi():  # white rice cake with pizza topping
    a = Art().plate().poly([(3, 13), (28, 13), (28, 26), (3, 26)], WHITE).rect(3, 23, 28, 26, PLATE)
    a.dots([(x, y) for y in range(17, 26, 3) for x in range(5 + y % 2, 28, 4)], "#eadfd6").poly([(5, 7), (26, 7), (29, 14), (2, 14)], "#ffd257")
    a.rect(3, 13, 28, 14, RED).dots([(4, 15), (5, 15), (10, 15), (11, 15), (11, 16), (19, 15), (20, 15), (25, 15), (25, 16), (26, 15)], "#ffd257")
    for x, y in ((9, 9), (17, 11), (23, 9)):
        a.ell(x, y, 2.4, 1.5, "#d2483c")
    return a.dots([(13, 9), (14, 9), (12, 11), (21, 11), (6, 12), (26, 12)], LEAF).dots([(19, 8), (14, 12), (5, 10), (24, 12)], WHITE).line()


def ube():  # purple yam layer cake
    a = Art().plate().rect(5, 13, 26, 26, "#8a5cc2").rect(5, 17, 26, 18, "#f1e6ff").rect(5, 22, 26, 23, "#f1e6ff").rect(4, 11, 27, 14, "#b892e6")
    a.dots([(7, 15), (8, 15), (7, 16), (14, 15), (15, 15), (22, 15), (23, 15), (23, 16)], "#b892e6").rect(22, 15, 26, 26, "#6d42a3", {"#8a5cc2"})
    a.ell(15.5, 8, 5.5, 3.6, "#f1e6ff").ell(15.5, 5, 3, 2.4, "#f1e6ff")
    return a.dots([(13, 8), (17, 6), (19, 9), (15, 4), (7, 12), (24, 12), (20, 12), (10, 12)], "#6d42a3").line()


def yangzhi():  # mango sago with pomelo in a glass
    a = Art().poly([(5, 9), (27, 9), (23, 28), (9, 28)], GLASS).poly([(6, 12), (26, 12), (22, 27), (10, 27)], "#ffc63d")
    a.rect(6, 12, 26, 15, CREAM, {"#ffc63d"}).dots([(x, y) for y in range(17, 27, 3) for x in range(8 + y % 2 * 2, 25, 4)], WHITE, {"#ffc63d"})
    for x, y in ((9, 8), (15, 6), (21, 8)):
        a.rect(x - 2, y, x + 2, y + 4, "#ff9f1c").rect(x - 2, y, x + 1, y + 1, "#ffc04d")
    return a.dots([(12, 11), (13, 10), (18, 10), (19, 11), (24, 11)], "#ff7f86").poly([(18, 5), (21, 1), (25, 2), (22, 6)], LEAF).line()


def changeok():  # pumpkin injeolmi in yellow cake crumbs
    a = Art().plate()
    for x, y in ((3, 17), (17, 17), (10, 8)):
        a.rect(x, y, x + 11, y + 9, INK).rect(x + 1, y, x + 10, y + 8, "#f7a928").rect(x, y + 1, x + 11, y + 7, "#f7a928")
        a.rect(x + 1, y, x + 10, y + 2, "#ffd35c").rect(x + 9, y + 3, x + 11, y + 7, "#d9851b")
        a.dots([(x + i, y + j) for i, j in ((1, 4), (3, 3), (5, 5), (7, 3), (4, 7), (8, 6), (2, 6), (10, 4))], "#ffe9a3").dots([(x + 3, y + 1), (x + 7, y), (x + 9, y + 2)], "#fff3c9")
    return a.line()


def buttertteok():  # glossy baked rice cakes, one pulled open
    a = Art().plate()
    for x, y in ((3, 17), (16, 18), (9, 8)):
        a.rect(x + 1, y, x + 12, y + 8, INK).rect(x + 1, y, x + 11, y + 7, TAN).rect(x, y + 1, x + 12, y + 6, TAN).rect(x + 1, y, x + 11, y + 2, GOLD)
        a.rect(x + 2, y + 1, x + 5, y + 1, "#fff0b8").rect(x, y + 6, x + 12, y + 7, BROWN, {TAN}).dots([(x + 8, y + 3), (x + 4, y + 4), (x + 10, y + 5)], BROWN)
    return a.rect(13, 5, 18, 7, "#ffe169").rect(13, 5, 18, 5, "#fff6c2").line()


def dubai():
    a = Art().poly([(3, 9), (20, 4), (29, 20), (11, 27)], COCOA)
    for p in ([(5, 10), (11, 8), (14, 13), (8, 15)], [(13, 8), (19, 6), (22, 11), (16, 13)], [(9, 17), (15, 15), (18, 20), (12, 22)]):
        a.poly(p, "#7d4630")
    a.poly([(17, 15), (25, 12), (30, 20), (11, 28), (9, 24), (19, 20)], "#9db648")
    return a.dots([(x, y) for y in range(12, 29) for x in range(32) if (x * 3 + y * 5) % 7 in (0, 3)], "#e9c56a", {"#9db648"}).poly([(11, 26), (30, 19), (30, 21), (12, 29)], COCOA).line()


def tiramisu():
    a = Art().plate().rect(4, 9, 27, 26, CREAM).rect(4, 9, 27, 11, COCOA).rect(4, 15, 27, 17, TAN).rect(4, 21, 27, 23, TAN)
    a.dots([(x, 12) for x in range(5, 27, 3)] + [(x, 17) for x in range(4, 28, 2)] + [(x, 23) for x in range(4, 28, 2)], BROWN)
    return a.dots([(8, 10), (14, 9), (20, 10), (25, 9)], "#7d4630").poly([(15, 8), (12, 3), (17, 4), (21, 3), (18, 8)], LEAF).line()


def saltbread():
    a = Art().poly([(2, 21), (7, 12), (15, 8), (24, 11), (30, 20), (26, 24), (16, 22), (6, 25)], GOLD)
    a.poly([(2, 21), (30, 20), (26, 24), (16, 22), (6, 25)], TAN, {GOLD})
    for x in (9, 14, 19, 24):
        a.dots([(x, y) for y in range(8, 24)] + [(x + 1, y) for y in range(14, 24)], BROWN, {GOLD, TAN})
    return a.rect(12, 11, 13, 11, WHITE).rect(16, 10, 17, 11, WHITE).rect(20, 13, 21, 13, WHITE).dots([(7, 15), (17, 14), (11, 14), (22, 16)], WHITE).line()


def macaron():
    a = Art()
    for y, c, d in ((4, "#ff9db0", "#e0708a"), (17, "#9bd0a0", "#6aa873")):
        a.ell(15.5, y + 4, 11, 4.6, c).rect(0, y + 5, 31, y + 12, None, {c}).rect(5, y + 5, 26, y + 5, d).rect(6, y + 6, 25, y + 7, CREAM)
        a.rect(5, y + 8, 26, y + 8, d).rect(5, y + 9, 26, y + 10, c).dots([(9, y + 2), (10, y + 1), (11, y + 1)], WHITE)
    return a.line()


def eggtart():
    a = Art().poly([(3, 14), (29, 14), (25, 26), (7, 26)], GOLD)
    for x in range(5, 28, 3):
        a.rect(x, 14, x, 26, TAN, {GOLD})
    a.ell(15.5, 13, 13, 5.5, TAN).ell(15.5, 13, 11, 4.2, "#ffd23f")
    return a.ell(12, 12, 3, 1.5, DBROWN).ell(19, 14, 2.5, 1.2, BROWN).dots([(17, 11), (8, 14), (22, 12)], BROWN).dots([(14, 15), (15, 15)], "#fff0a8").line()


def financier():
    a = Art()
    for y, c, d in ((6, GOLD, TAN), (17, TAN, BROWN)):
        a.poly([(5, y + 2), (8, y), (28, y), (30, y + 2), (26, y + 10), (2, y + 10)], d).poly([(7, y + 2), (26, y + 2), (23, y + 7), (5, y + 7)], c)
        a.dots([(10, y + 4), (15, y + 5), (20, y + 3)], CREAM)
    return a.line()


def croffle():
    a = Art().ell(15.5, 17, 13, 10, TAN)
    a.dots([(x, y) for y in range(32) for x in range(32) if (x + y) % 6 < 2 or (x - y) % 6 < 2], GOLD, {TAN})
    a.dots([(x, y) for y in range(20, 32) for x in range(32)], BROWN, {TAN}).ell(15.5, 10, 5.5, 5, WHITE).ell(17, 12, 4, 2.5, CREAM, {WHITE})
    return a.dots([(14, 4), (15, 4), (16, 5), (11, 15), (11, 16), (20, 15), (20, 16), (20, 17)], DBROWN).line()


def pudding():
    a = Art().plate().poly([(9, 10), (23, 10), (27, 26), (5, 26)], "#ffd766").poly([(18, 10), (23, 10), (27, 26), (21, 26)], "#f0b840", {"#ffd766"})
    a.ell(15.5, 10, 7.5, 2.5, BROWN).dots([(9, 12), (9, 13), (13, 12), (13, 13), (13, 14), (18, 12), (22, 12), (22, 13), (22, 14), (22, 15)], BROWN)
    return a.ell(15.5, 6, 3, 2.5, WHITE).ell(16, 3, 1.8, 1.8, RED).line().dots([(17, 1), (18, 0)], LEAF)


def yakgwa():
    a = Art()
    for i in range(8):
        import math
        a.ell(15.5 + 8.5 * math.cos(i * math.pi / 4), 16 + 8.5 * math.sin(i * math.pi / 4), 4.5, 4.5, BROWN)
    a.ell(15.5, 16, 9.5, 9.5, TAN).ell(15.5, 16, 7, 7, BROWN)
    for i in range(8):
        a.ell(15.5 + 4.5 * math.cos(i * math.pi / 4), 16 + 4.5 * math.sin(i * math.pi / 4), 1.5, 1.5, GOLD)
    return a.ell(15.5, 16, 1.8, 1.8, CREAM).dots([(8, 8), (9, 7), (22, 7)], GOLD).line()


def tanghulu():
    a = Art().dots([(4 + i, 29 - i) for i in range(25)] + [(5 + i, 29 - i) for i in range(25)], GOLD)
    for x, y, c, d in ((10, 23, RED, DRED), (16, 17, "#a3cf4f", "#6f9a2c"), (22, 11, RED, DRED)):
        a.ell(x, y, 4.6, 4.6, d).ell(x - .6, y - .6, 3.9, 3.9, c).dots([(x - 2, y - 2), (x - 1, y - 3), (x - 2, y - 1)], WHITE)
    return a.line()


def gelato():
    a = Art().poly([(8, 16), (24, 16), (16, 31)], GOLD)
    a.dots([(x, y) for y in range(16, 32) for x in range(32) if (x + y) % 4 == 0 or (x - y) % 4 == 0], TAN, {GOLD})
    a.ell(10.5, 12, 5.5, 5, "#a8dcc0").ell(20.5, 12, 5.5, 5, PINK).ell(15.5, 6, 5.5, 4.8, CREAM)
    return a.dots([(9, 10), (19, 10), (13, 4)], WHITE).dots([(12, 13), (9, 14), (11, 11), (17, 7), (15, 5)], COCOA).line()


def slice_of(body, band, top):
    """Side view of a cake wedge on a plate: layers of body with two bands of cream, and a topping colour."""
    a = Art().plate().poly([(4, 13), (28, 13), (28, 26), (4, 26)], body).rect(4, 17, 28, 18, band).rect(4, 22, 28, 23, band)
    return a.poly([(4, 13), (22, 6), (28, 9), (28, 13)], top)


def drink(body, low=None):
    """Tall glass with ice and a straw."""
    a = Art().dots([(20 + n // 4, 12 - n) for n in range(12)] + [(21 + n // 4, 12 - n) for n in range(12)], RED).glass(body)
    if low:
        a.rect(8, 20, 24, 28, low, {body, WHITE})
    return a


def cone(a):
    a.poly([(9, 17), (23, 17), (16, 32)], GOLD)
    return a.dots([(x, y) for y in range(17, 32) for x in range(32) if (x + y) % 4 == 0 or (x - y) % 4 == 0], TAN, {GOLD})


def mango():  # half mango cut into cubes
    a = Art().plate().ell(15.5, 17, 13, 9.5, "#f08a1d").ell(15.5, 15, 11.5, 8, "#ffc02e")
    a.dots([(x, y) for y in range(32) for x in range(32) if x % 5 == 0 or y % 5 == 1], "#ef9a1a", {"#ffc02e"})
    return a.dots([(x, y) for y in range(7, 23, 5) for x in range(7, 27, 5)], "#fff0a8", {"#ffc02e"}).poly([(16, 6), (21, 1), (27, 2), (22, 7)], LEAF).line()


def hwachae():  # fruit punch: watermelon balls, kiwi, ice
    a = Art().bowl(15, GLASS, "#bcd9e8", 14).ell(15.5, 15, 14, 5.5, GLASS).ell(15.5, 15, 12, 4.3, "#ff8fa0")
    for x, y, c, d in ((8, 14, RED, DRED), (16, 11, RED, DRED), (23, 15, RED, DRED), (12, 17, "#a3cf4f", "#6f9a2c"), (19, 17, "#ffc63d", "#ef9a1a")):
        a.ell(x, y, 3.2, 3.1, d).ell(x - .5, y - .5, 2.4, 2.3, c).dot(x - 1, y - 2, WHITE)
    return a.rect(11, 10, 13, 12, WHITE).rect(20, 11, 22, 13, WHITE).dots([(12, 17)], DBROWN).line()


def misugaru():  # roasted grain drink
    a = Art().glass("#d8b98a").rect(8, 9, 24, 11, "#efdcb8", {"#d8b98a", WHITE}).rect(12, 7, 16, 11, GLASS).rect(18, 8, 21, 12, GLASS)
    return a.dots([(11, 17), (15, 15), (19, 18), (13, 22), (18, 24), (20, 14), (16, 20), (12, 26)], "#a9824f").dots([(12, 7), (18, 8)], WHITE).line()


def hotchoco():  # mug with marshmallows
    a = Art().rect(23, 14, 29, 24, RED).rect(23, 17, 26, 21, None).rect(5, 11, 23, 28, RED).rect(19, 12, 23, 28, DRED).ell(14, 11, 9.5, 3.5, WHITE).ell(14, 11, 8, 2.5, BROWN)
    for x, y in ((9, 7), (15, 6), (12, 9)):
        a.rect(x, y, x + 4, y + 3, WHITE).rect(x, y + 3, x + 4, y + 3, PINK)
    return a.dots([(11, 3), (12, 2), (11, 1), (18, 3), (19, 2), (18, 1)], PLATE).rect(8, 17, 8, 24, "#ff7f8f").line()


def steamedbun():  # split bun with red bean, one whole behind
    a = Art().ell(22, 12, 9, 7.5, WHITE).poly([(20, 6), (22, 3), (25, 6)], WHITE).dots([(22, 6), (21, 8), (24, 8)], PLATE)
    a.ell(12, 20, 11, 9, CREAM).ell(12, 19, 10.5, 8, WHITE).ell(12, 21, 7.5, 5.5, "#6b2430").dots([(9, 20), (13, 19), (15, 22), (11, 23)], "#a04a58")
    return a.line().dots([(5, 3), (6, 2), (5, 1), (10, 4), (11, 3), (10, 2)], "#d9a7ae")


def eggbread():  # long bread with an egg on top
    a = Art().poly([(3, 15), (7, 9), (25, 9), (29, 15), (28, 25), (4, 25)], GOLD).rect(3, 20, 29, 25, TAN, {GOLD}).ell(16, 14, 10, 5, WHITE).ell(16, 13.5, 4.6, 3.2, "#ffbe2e")
    return a.dots([(14, 12), (15, 12)], "#fff0a8").dots([(9, 15), (22, 12), (21, 16), (11, 11)], LEAF).rect(6, 22, 26, 22, BROWN).line()


def icecream():  # soft serve
    a = cone(Art()).ell(16, 15, 8.5, 3.4, CREAM).ell(16, 11, 6.8, 3, CREAM).ell(16, 7, 4.8, 2.6, CREAM).poly([(13, 6), (19, 6), (17, 0)], CREAM)
    return a.dots([(x, 17) for x in range(9, 24)] + [(x, 13) for x in range(11, 24)] + [(x, 9) for x in range(13, 21)], "#e8cda4", {CREAM}).dots([(12, 14), (13, 10), (15, 6)], WHITE).line()


def yogurtice():  # cup with honeycomb and fruit
    a = Art().poly([(5, 17), (27, 17), (24, 30), (8, 30)], PINK).rect(20, 17, 27, 30, "#e79aa5", {PINK}).ell(16, 15, 10.5, 4, WHITE).ell(15, 10, 7, 4, WHITE).ell(15, 5.5, 3.6, 3, WHITE)
    a.dots([(x, 12) for x in range(9, 22)] + [(x, 8) for x in range(12, 19)], PLATE, {WHITE}).poly([(19, 6), (27, 4), (28, 13), (21, 14)], "#f4a71d")
    a.dots([(22, 7), (25, 7), (23, 10), (26, 10)], BROWN).berry(9, 11)
    return a.line()


def sorbet():  # three scoops of fruit ice in a stemmed glass
    a = Art().poly([(5, 15), (27, 15), (19, 23), (13, 23)], GLASS).rect(15, 23, 17, 28, GLASS).rect(10, 28, 22, 29, GLASS)
    for x, y, c, d in ((10, 12, "#ffd84d", "#f0b62a"), (21, 12, "#ff9db0", "#e0708a"), (15.5, 7, "#ffa63a", "#e07f1c")):
        a.ell(x, y, 5.6, 5.2, d).ell(x - .6, y - .6, 4.7, 4.3, c).dots([(int(x) - 2, int(y) - 3), (int(x) + 1, int(y) - 1)], WHITE)
    return a.poly([(17, 3), (21, 0), (22, 4)], LEAF).line()


def affogato():  # ice cream with espresso poured over
    a = Art().poly([(4, 13), (28, 13), (23, 28), (9, 28)], GLASS).poly([(6, 19), (26, 19), (22, 27), (10, 27)], DBROWN)
    a.ell(16, 13, 8.5, 7.5, CREAM).poly([(10, 8), (16, 5), (23, 9), (22, 14), (20, 12), (18, 17), (15, 12), (12, 15)], BROWN, {CREAM})
    return a.dots([(13, 7), (14, 7)], WHITE).rect(9, 21, 9, 23, "#a75f24").line()


def smoothie():  # thick berry drink with a dome of fruit
    a = drink("#c95bb0", "#a63f93").ell(15.5, 9, 8.5, 2.5, "#eaa6dc").dots([(12, 14), (18, 16), (14, 19), (20, 24), (13, 25)], "#eaa6dc")
    return a.ell(11, 7, 2.3, 2.3, "#5a5fb8").ell(15, 6, 2.3, 2.3, "#5a5fb8").dots([(11, 6), (15, 5)], "#a8b4ee").line()


def ade():  # lemon ade with bubbles
    a = drink("#fff2a0", "#ffdc4d").rect(11, 11, 14, 14, WHITE).rect(17, 13, 20, 16, WHITE).ell(9, 9, 5.5, 5.5, "#ffd21f").ell(9, 9, 4, 4, "#fff2a0")
    a.dots([(9, y) for y in range(6, 13)] + [(x, 9) for x in range(6, 13)], "#ffd21f")
    return a.dots([(13, 19), (18, 21), (15, 24), (20, 25), (12, 26)], WHITE).poly([(14, 8), (18, 4), (20, 8)], LEAF).line()


def icedtea():
    a = drink("#d97a2b", "#b9571c").rect(11, 11, 14, 14, "#f7c48c").rect(17, 12, 20, 15, "#f7c48c").rect(13, 17, 16, 20, "#f0a865")
    return a.poly([(4, 8), (12, 4), (13, 12)], "#ffae8f").dots([(6, 8), (9, 7), (11, 8)], "#e56a6f").line()


def milktea():  # with tapioca pearls
    a = Art().dots([(17 + n // 5, 12 - n) for n in range(13)] + [(18 + n // 5, 12 - n) for n in range(13)], DBROWN).glass("#d7a878").rect(7, 7, 25, 9, WHITE)
    a.rect(8, 10, 24, 12, "#ecd0ae", {"#d7a878", WHITE})
    return a.dots([(x + d, y + e) for x, y in ((11, 21), (15, 22), (19, 21), (12, 25), (16, 26), (20, 25)) for d in (0, 1) for e in (0, 1)], COCOA).line()


def corn():  # corn cream cake with a cob on top
    a = Art().plate().rect(5, 17, 26, 26, "#ffe58a").rect(5, 21, 26, 22, WHITE).rect(5, 16, 26, 17, WHITE).ell(15.5, 10, 11, 5, "#ffcb2e")
    a.dots([(x, y) for y in range(5, 16, 2) for x in range(5 + y // 2 % 2, 28, 3)], "#e59d12", {"#ffcb2e"})
    return a.poly([(18, 5), (28, 3), (30, 12), (20, 15)], LEAF).dots([(22, 7), (25, 8), (23, 11), (27, 6)], DLEAF).line()


def cherrycake():  # cherry pie slice, two cherries
    a = slice_of("#b0142f", "#8a0d24", GOLD).rect(4, 24, 28, 26, TAN).dots([(x, 11) for x in range(10, 28, 4)], BROWN)
    a.dots([(11, 5), (12, 4), (13, 3), (14, 2), (18, 5), (17, 4), (16, 3), (15, 2)], DLEAF)
    for x in (10, 19):
        a.ell(x, 8, 3.6, 3.4, DRED).ell(x - .5, 7.5, 2.8, 2.6, RED).dot(x - 2, 6, WHITE)
    return a.line()


def berrycake():
    a = slice_of(CREAM, "#7a78cf", WHITE)
    for x, y in ((10, 9), (15, 7), (20, 5), (24, 8), (18, 9)):
        a.ell(x, y, 2.8, 2.7, "#454a9e").dots([(x - 1, y - 1)], "#a8b4ee").dot(x, y, "#2e3273")
    return a.line()


def lemoncake():  # lemon tart with a slice
    a = Art().poly([(3, 17), (29, 17), (25, 27), (7, 27)], GOLD)
    for x in range(5, 28, 3):
        a.rect(x, 17, x, 27, TAN, {GOLD})
    a.ell(15.5, 16, 13, 5, TAN).ell(15.5, 16, 11, 3.8, "#ffe14d").ell(17, 9, 7, 7, "#ffcf1f").ell(17, 9, 5.5, 5.5, "#fff6bd")
    for i in range(-5, 6):
        a.dots([(17 + i, 9), (17, 9 + i), (17 + i, 9 + i), (17 + i, 9 - i)], "#ffdc3d", {"#fff6bd"})
    return a.line()


def greentea():
    a = slice_of("#8fb657", "#f4f6e0", "#5f8a33").dots([(12, 11), (17, 9), (22, 8), (25, 11)], "#a9cc74")
    return a.ell(21, 5, 4, 3, WHITE).poly([(20, 4), (23, 0), (26, 3)], LEAF).line()


def waffle():  # square waffle, butter and syrup
    a = Art().plate().poly([(5, 8), (26, 8), (28, 25), (3, 25)], GOLD)
    for n in range(4):
        for m in range(4):
            a.rect(6 + n * 5, 10 + m * 4, 8 + n * 5, 11 + m * 4, BROWN, {GOLD})
    return a.poly([(9, 8), (24, 8), (25, 16), (22, 21), (20, 15), (15, 18), (12, 13)], "#c46a1a").rect(12, 6, 18, 11, "#ffe58a").rect(12, 10, 18, 11, "#f0c64a").dot(13, 7, WHITE).line()


def pancakes():
    a = Art().plate()
    for y in (22, 17, 12):
        a.ell(15.5, y, 12, 4.4, TAN).ell(15.5, y - 1.5, 12, 3.8, GOLD)
    a.ell(15.5, 9.5, 8, 2.8, "#b9571c").rect(8, 10, 10, 18, "#b9571c").rect(20, 10, 21, 21, "#b9571c")
    return a.rect(13, 5, 18, 9, "#ffe58a").rect(13, 8, 18, 9, "#f0c64a").line()


def frenchtoast():  # two thick slices, sugar and a strawberry
    a = Art().plate()
    for x, y in ((8, 7), (4, 14)):
        a.rect(x, y, x + 19, y + 11, BROWN).rect(x + 1, y + 1, x + 18, y + 9, GOLD).dots([(x + 4, y + 3), (x + 9, y + 5), (x + 14, y + 3), (x + 6, y + 7), (x + 12, y + 8)], TAN)
        a.dots([(x + 3, y + 1), (x + 7, y + 2), (x + 11, y + 1), (x + 16, y + 2), (x + 15, y + 6)], WHITE)
    return a.berry(23, 15, True).line()


def crepe():  # rolled paper cone with cream and berries
    a = Art().ell(15, 11, 10, 7, GOLD).ell(15, 10, 8, 5, WHITE).poly([(5, 11), (26, 11), (17, 32), (14, 32)], GOLD).poly([(16, 11), (26, 11), (17, 32)], "#ffe0a6")
    a.dots([(9, 15), (12, 20), (13, 25), (20, 16), (18, 22)], TAN).poly([(10, 20), (22, 20), (17, 32), (14, 32)], PINK)
    return a.berry(11, 3, True).berry(19, 5, True).line()


def donut():
    a = Art().ell(15.5, 17, 13.5, 11, TAN).ell(15.5, 14.5, 13.5, 10.5, PINK)
    a.dots([(3, 19), (4, 20), (9, 24), (10, 24), (18, 25), (19, 25), (26, 21), (27, 20)], PINK).ell(15.5, 14.5, 4.8, 3.6, INK).ell(15.5, 15.5, 3.8, 2.6, CREAM)
    for n, (x, y) in enumerate(((7, 11), (11, 7), (17, 6), (23, 9), (25, 14), (22, 20), (15, 22), (8, 19), (6, 15), (20, 12), (11, 17))):
        a.rect(x, y, x + 1, y, (RED, "#ffd23f", WHITE, "#5b8fc4")[n % 4])
    return a.line()


def cookies():
    a = Art().ell(21, 11, 9, 8.5, TAN).ell(12, 19, 11, 10.5, GOLD).dots([(20, 22), (19, 24), (17, 26), (21, 19)], TAN)
    for x, y in ((7, 15), (13, 13), (17, 19), (10, 21), (14, 25), (6, 21)):
        a.rect(x, y, x + 2, y + 1, DBROWN).dot(x, y, BROWN)
    return a.rect(20, 6, 22, 7, DBROWN).rect(25, 11, 26, 12, DBROWN).line()


def applepie():  # lattice pie with a small apple
    a = Art().poly([(3, 17), (29, 17), (25, 27), (7, 27)], TAN).ell(15.5, 16, 13.5, 6, GOLD).ell(15.5, 16, 11, 4.3, "#e59d32")
    a.dots([(x, y) for y in range(32) for x in range(32) if (x + y * 2) % 8 < 2 or (x - y * 2) % 8 < 2], "#ffdf9c", {"#e59d32"})
    a.ell(20, 7, 5, 4.8, RED).dots([(18, 5), (18, 6)], WHITE).dots([(20, 2), (20, 1)], DBROWN).poly([(21, 2), (25, 0), (25, 3)], LEAF)
    return a.line()


def deli():  # flower-shaped bread and a corn-shaped one
    a = Art()
    for dx, dy in ((0, -5), (5, -2), (3, 4), (-3, 4), (-5, -2)):
        a.ell(11 + dx, 12 + dy, 4.2, 4.2, GOLD)
    a.ell(11, 12, 5, 5, GOLD).ell(11, 12, 2.6, 2.6, BROWN).dots([(11, 7), (16, 10), (14, 16), (8, 16), (6, 10)], TAN)
    a.ell(21, 23, 9, 5.5, TAN).ell(21, 22, 8.5, 4.6, GOLD).dots([(x, y) for y in range(18, 28, 2) for x in range(13 + y // 2 % 2, 30, 3)], BROWN, {GOLD})
    return a.line()


def cheesecake():
    a = Art().plate().poly([(4, 13), (28, 13), (28, 26), (4, 26)], "#ffe9a8").rect(4, 23, 28, 26, BROWN).poly([(4, 13), (22, 6), (28, 9), (28, 13)], "#c9782b")
    return a.dots([(12, 11), (18, 9), (23, 8), (25, 11)], "#a75f24").dots([(8, 17), (15, 19), (22, 17), (25, 21)], "#f3cf74").line()


def chococake():
    a = slice_of(DBROWN, "#b98560", COCOA).poly([(4, 12), (28, 12), (28, 16), (25, 15), (22, 18), (18, 14), (13, 17), (9, 14), (6, 16)], COCOA)
    return a.dots([(12, 11), (17, 9)], "#9a6248").ell(21, 5, 3, 3, RED).dots([(20, 4)], WHITE).dots([(21, 1), (22, 0)], DLEAF).line()


def carrotcake():
    a = slice_of("#c77a35", WHITE, WHITE).dots([(7, 15), (13, 16), (20, 15), (25, 20), (9, 20), (17, 20), (12, 25), (22, 25)], "#ff9526")
    return a.poly([(13, 8), (17, 3), (21, 5), (16, 10)], "#ff8a1c").dots([(16, 6), (17, 7)], "#d9620a").poly([(19, 4), (21, 0), (25, 1), (21, 5)], LEAF).line()


def rollcake():  # cream swirl in sponge
    a = Art().plate().rect(15, 7, 28, 26, TAN).ell(13, 16.5, 11, 10.5, TAN).ell(13, 16.5, 9.5, 9, "#ffe29a").ell(13, 16.5, 7, 6.6, WHITE)
    a.ell(14, 17, 4, 3.8, "#ffe29a").ell(14.5, 17, 2.2, 2, WHITE).rect(24, 8, 28, 9, GOLD).dots([(25, 13), (26, 18), (25, 22)], BROWN)
    return a.line()


# Rows of a 3 x 5 figure, one octal digit per row.
DIGITS = {"0": "75557", "1": "26227", "2": "71747", "3": "71717", "4": "55711", "5": "74717", "6": "74757", "7": "71122", "8": "75757", "9": "75717"}


def clock():
    """Clock face of the first page, 136 x 136. app.js draws the ring and the hand on top."""
    from math import cos, pi, sin
    a, c = Art(136, 136), 67.5
    a.ell(c, c, 67, 67, INK).ell(c, c, 65, 65, "#e79aa5").ell(c, c, 62, 62, INK).ell(c, c, 61, 61, WHITE).ell(c, c, 39, 39, CREAM)
    for hour in range(1, 13):
        angle, text = hour * pi / 6, str(hour)
        left, top = round(c + 53 * sin(angle) - (len(text) * 8 - 2) / 2 + .5), round(c - 53 * cos(angle) - 5 + .5)
        for n, digit in enumerate(text):
            for y, bits in enumerate(DIGITS[digit]):
                for x in range(3):
                    if int(bits) >> (2 - x) & 1:
                        a.rect(left + n * 8 + x * 2, top + y * 2, left + n * 8 + x * 2 + 1, top + y * 2 + 1, INK)
    return a


def main():
    from desserts import ALL
    out = Path(__file__).resolve().parent / "assets/px"
    out.mkdir(parents=True, exist_ok=True)
    made = {key: globals()[key]() for key in ALL}
    for key, art in made.items():
        (out / f"{key}.png").write_bytes(art.png(4))
    (out / "clock.png").write_bytes(clock().png(4))
    (out / "icon.png").write_bytes(Art(16, 16).berry(7, 3, True).line().png(8))
    if len(sys.argv) > 1:  # contact sheet to look at them together
        sheet = Art(9 * 34, 10 * 34)
        for n, art in enumerate(made.values()):
            for y in range(32):
                for x in range(32):
                    sheet.dot(n % 9 * 34 + 1 + x, n // 9 * 34 + 1 + y, art.g[y][x])
        for row in sheet.g:
            row[:] = [c or "#ffd6da" for c in row]
        Path(sys.argv[1]).write_bytes(sheet.png(5))
    print(len(made) + 1, "pictures")


if __name__ == "__main__":
    main()
