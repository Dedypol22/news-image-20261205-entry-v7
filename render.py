#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261205 v7.

Editorial infographic: "Saturday 5 December 2026 - The World in One Day".
29 dated stories: 11 illustrated scene cards + 18 briefs, a locator map,
a UTC timeline, a numbers strip and a date-check footer. Build-time only;
main.py ships the finished PNG. All artwork is original vector drawing.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

NAVY = (13, 27, 58)
NAVY2 = (20, 42, 84)
INK = (22, 22, 26)
PAPER = (250, 246, 236)
CREAM = (246, 238, 218)
RED = (178, 34, 52)
GOLD = (176, 124, 16)
GOLD_LT = (232, 184, 64)
TEAL = (10, 110, 108)
GREY = (92, 92, 100)
LGREY = (214, 208, 194)
WHITE = (255, 255, 255)
BLUE = (28, 84, 170)
PINK_BG = (250, 236, 239)
DARKPILL = (26, 26, 32)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def F(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), int(size))


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"


# ---------------------------------------------------------------- helpers

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, name, size, min_size, maxw, maxlines):
    s = size
    while s >= min_size:
        font = F(name, s)
        lines = wrap(d, text, font, maxw)
        if len(lines) <= maxlines:
            return font, lines, s
        s -= 1
    font = F(name, min_size)
    lines = wrap(d, text, font, maxw)[:maxlines]
    if lines:
        last = lines[-1]
        while last and d.textlength(last + "…", font=font) > maxw:
            last = last.rsplit(" ", 1)[0]
        lines[-1] = last + "…"
    return font, lines, min_size


def vgrad(d, box, top, bottom):
    x0, y0, x1, y1 = box
    span = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / span
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(x0, y), (x1, y)], fill=c)


def speckle(d, box, seed, n, color, alpha=26, rmax=2):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x = rng.randint(x0, x1)
        y = rng.randint(y0, y1)
        r = rng.randint(1, rmax)
        d.ellipse([x, y, x + r, y + r], fill=color + (alpha,) if len(color) == 3 else color)


def person(d, x, ground_y, h, color):
    """Simple standing silhouette: head + shoulders + body."""
    r = max(2, h // 6)
    d.ellipse([x - r, ground_y - h, x + r, ground_y - h + 2 * r], fill=color)
    bw = max(3, h // 3)
    d.polygon(
        [(x - bw // 2, ground_y), (x - bw // 2 + 1, ground_y - h + 2 * r),
         (x + bw // 2 - 1, ground_y - h + 2 * r), (x + bw // 2, ground_y)],
        fill=color,
    )


def sun(d, cx, cy, r, color=(255, 214, 92), rays=True):
    if rays:
        for a in range(0, 360, 30):
            rad = math.radians(a)
            d.line([(cx + int((r + 3) * math.cos(rad)), cy + int((r + 3) * math.sin(rad))),
                    (cx + int((r + 9) * math.cos(rad)), cy + int((r + 9) * math.sin(rad)))],
                   fill=color, width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def cloud(d, cx, cy, w, color=(255, 255, 255)):
    d.ellipse([cx - w // 2, cy - 6, cx + w // 2, cy + 6], fill=color)
    d.ellipse([cx - w // 4, cy - 11, cx + w // 5, cy + 3], fill=color)
    d.ellipse([cx + w // 8, cy - 9, cx + w // 2 - 4, cy + 4], fill=color)


def windows(d, box, seed, cols, rows, lit=(255, 214, 110), dark=(40, 48, 70), frac=0.45):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    cw = (x1 - x0) / cols
    ch = (y1 - y0) / rows
    for c in range(cols):
        for r in range(rows):
            wx = x0 + c * cw + cw * 0.25
            wy = y0 + r * ch + ch * 0.25
            col = lit if rng.random() < frac else dark
            d.rectangle([wx, wy, wx + cw * 0.5, wy + ch * 0.5], fill=col)


# ---------------------------------------------------------------- scenes
# Each scene draws into its own (w, h) image; rich layered editorial art.

def scene_gambia(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    vgrad(d, (0, 0, w, h), (255, 138, 52), (255, 208, 128))
    # Gambian flag stripes across the top
    bands = [(206, 17, 38), (12, 27, 140), (58, 119, 40)]
    bh = 5
    for i, c in enumerate(bands):
        y = i * (bh + 2)
        d.rectangle([0, y, w, y + bh], fill=c)
        if i < 2:
            d.rectangle([0, y + bh, w, y + bh + 2], fill=WHITE)
    sun(d, w - 52, 34, 13)
    ground = h - 16
    d.rectangle([0, ground, w, h], fill=(122, 82, 46))
    d.rectangle([0, ground, w, ground + 3], fill=(148, 104, 60))
    # IEC drum box (left)
    bx = 26
    d.rounded_rectangle([bx, ground - 26, bx + 44, ground], 3, fill=(238, 232, 220), outline=(90, 70, 50), width=1)
    d.rectangle([bx + 8, ground - 22, bx + 36, ground - 19], fill=(90, 70, 50))
    d.text((bx + 22, ground - 10), "IEC", font=F(SANS_B, 9), fill=NAVY, anchor="mm")
    # white ballot box with VOTE label and marble slot
    vx = 92
    d.rounded_rectangle([vx, ground - 34, vx + 66, ground], 4, fill=WHITE, outline=(120, 110, 96), width=1)
    d.rectangle([vx + 14, ground - 30, vx + 52, ground - 26], fill=(70, 70, 78))
    d.text((vx + 33, ground - 13), "VOTE", font=F(SANS_B, 12), fill=NAVY, anchor="mm")
    # large glossy blue marble
    mx, my, mr = vx + 92, ground - 16, 15
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(24, 84, 200), outline=(12, 48, 120), width=2)
    d.ellipse([mx - 7, my - 9, mx - 1, my - 3], fill=(190, 220, 255))
    d.ellipse([mx + 3, my + 4, mx + 8, my + 8], fill=(90, 150, 240))
    # queue of voter silhouettes
    rng = random.Random(11)
    for i in range(6):
        px = w - 118 + i * 19
        person(d, px, h - 2, 24 + rng.randint(0, 5), (52, 34, 22))
    speckle(d, (0, 20, w, ground), 7, 60, (255, 240, 210), 40)
    return im


def scene_ukraine(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    vgrad(d, (0, 0, w, h), (8, 14, 44), (28, 40, 92))
    rng = random.Random(21)
    for _ in range(70):
        x, y = rng.randint(0, w), rng.randint(0, h - 22)
        d.ellipse([x, y, x + 1, y + 1], fill=(220, 228, 255, 200))
    d.ellipse([w - 66, 8, w - 48, 26], fill=(238, 240, 226))
    d.ellipse([w - 60, 6, w - 44, 24], fill=(14, 22, 58))
    # city blocks along the bottom, one lit window
    base = h - 4
    blocks = [(0, 30, 52), (56, 20, 44), (104, 34, 60), (w - 118, 26, 56), (w - 56, 36, 52)]
    for i, (x, bh, bw) in enumerate(blocks):
        d.rectangle([x, base - bh, x + bw, base], fill=(12, 16, 36))
    d.rectangle([w - 100, base - 20, w - 93, base - 13], fill=(255, 214, 110))
    d.rectangle([18, base - 24, 24, base - 18], fill=(255, 214, 110))
    # transmission pylon centre
    cx = w // 2
    top, bot = 8, base
    lw = 4
    d.line([(cx - 20, bot), (cx - 4, top + 16)], fill=(180, 190, 215), width=3)
    d.line([(cx + 20, bot), (cx + 4, top + 16)], fill=(180, 190, 215), width=3)
    d.line([(cx - 4, top + 16), (cx, top)], fill=(180, 190, 215), width=3)
    d.line([(cx + 4, top + 16), (cx, top)], fill=(180, 190, 215), width=3)
    for i, ay in enumerate((top + 10, top + 22, top + 34)):
        half = 44 - i * 7
        d.line([(cx - half, ay), (cx + half, ay)], fill=(180, 190, 215), width=3)
        d.line([(cx - half, ay), (cx - half, ay + 6)], fill=(180, 190, 215), width=2)
        d.line([(cx + half, ay), (cx + half, ay + 6)], fill=(180, 190, 215), width=2)
    for i in range(4):
        y1 = top + 26 + i * 9
        d.line([(cx - 15 + i, y1), (cx + 15 - i, y1 + 7)], fill=(140, 152, 185), width=1)
        d.line([(cx + 15 - i, y1), (cx - 15 + i, y1 + 7)], fill=(140, 152, 185), width=1)
    # sagging wires to the edges
    for ay in (top + 10, top + 22, top + 34):
        for sx in (cx - 44, cx + 44):
            ex = 0 if sx < cx else w
            pts = []
            for t in range(0, 21):
                u = t / 20
                x = sx + (ex - sx) * u
                y = ay + 9 * math.sin(math.pi * u)
                pts.append((x, y))
            d.line(pts, fill=(150, 162, 195), width=1)
    # lightning bolt
    bx, by = cx + 66, 6
    bolt = [(bx, by), (bx - 9, by + 22), (bx - 2, by + 22), (bx - 11, by + 42),
            (bx + 6, by + 18), (bx - 1, by + 18), (bx + 8, by + 2)]
    d.polygon(bolt, fill=(255, 214, 40), outline=(214, 164, 10))
    return im


def scene_forthood(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    vgrad(d, (0, 0, w, h), (64, 58, 118), (250, 158, 92))
    sun(d, w - 70, h - 30, 15, color=(255, 196, 110), rays=False)
    ground = h - 12
    d.rectangle([0, ground, w, h], fill=(58, 44, 40))
    # base building with pitched roof
    bx0, bx1 = 96, w - 96
    by0, by1 = ground - 30, ground
    d.rectangle([bx0, by0, bx1, by1], fill=(232, 222, 200))
    d.polygon([(bx0 - 8, by0), ((bx0 + bx1) // 2, by0 - 16), (bx1 + 8, by0)], fill=(92, 58, 44))
    windows(d, (bx0 + 8, by0 + 6, bx1 - 8, by1 - 4), 31, 7, 2, lit=(255, 222, 140), dark=(120, 110, 96), frac=0.7)
    d.rectangle([((bx0 + bx1) // 2) - 6, by1 - 14, ((bx0 + bx1) // 2) + 6, by1], fill=(90, 70, 52))
    # US flag on pole (left)
    px = 44
    d.line([(px, ground), (px, 12)], fill=(230, 230, 230), width=2)
    fw, fh = 44, 24
    for i in range(7):
        c = (178, 34, 52) if i % 2 == 0 else WHITE
        d.rectangle([px + 1, 12 + i * (fh // 7), px + 1 + fw, 12 + (i + 1) * (fh // 7) + 1], fill=c)
    d.rectangle([px + 1, 12, px + 19, 12 + fh // 2], fill=(28, 52, 130))
    for r in range(3):
        for c in range(4):
            d.ellipse([px + 4 + c * 4, 15 + r * 4, px + 6 + c * 4, 17 + r * 4], fill=WHITE)
    # honour-line silhouettes
    for i in range(7):
        person(d, 70 + i * 26, h - 1, 15, (30, 24, 26))
    for i in range(4):
        person(d, w - 96 + i * 24, h - 1, 15, (30, 24, 26))
    speckle(d, (0, 0, w, 26), 33, 26, (255, 230, 200), 50)
    return im


def scene_india(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    vgrad(d, (0, 0, w, h), (96, 168, 232), (206, 232, 250))
    sun(d, 34, 16, 10)
    cloud(d, 70, 14, 46)
    cloud(d, w - 70, 20, 54)
    cloud(d, w // 2 + 20, 10, 36)
    # runway strip
    ry = h - 12
    d.rectangle([0, ry, w, h], fill=(66, 68, 76))
    for x in range(6, w, 26):
        d.rectangle([x, ry + 5, x + 13, ry + 7], fill=WHITE)
    # passenger jet, side view
    cy = h - 26
    x0, x1 = 34, w - 30
    d.rounded_rectangle([x0, cy - 9, x1, cy + 9], 9, fill=WHITE, outline=(120, 140, 165), width=1)
    d.polygon([(x1 - 4, cy - 8), (x1 + 12, cy), (x1 - 4, cy + 8)], fill=WHITE, outline=(120, 140, 165))
    # red tail fin
    d.polygon([(x0 + 6, cy - 8), (x0 - 2, cy - 26), (x0 + 12, cy - 26), (x0 + 20, cy - 8)], fill=RED)
    d.rectangle([x0 + 2, cy - 24, x0 + 12, cy - 21], fill=WHITE)
    # wing + engine
    d.polygon([(w // 2 - 14, cy + 6), (w // 2 + 10, cy + 6), (w // 2 + 22, cy + 18), (w // 2 - 2, cy + 18)], fill=(196, 210, 228), outline=(120, 140, 165))
    d.ellipse([w // 2 + 2, cy + 10, w // 2 + 16, cy + 19], fill=(150, 166, 190))
    # windows + doors + stripe
    d.line([(x0 + 10, cy + 4), (x1 - 2, cy + 4)], fill=(24, 84, 160), width=2)
    for i in range(11):
        wx = x0 + 26 + i * ((x1 - x0 - 44) // 11)
        d.rounded_rectangle([wx, cy - 5, wx + 6, cy - 1], 2, fill=(28, 60, 110))
    d.rectangle([x1 - 14, cy - 6, x1 - 9, cy + 6], outline=(120, 140, 165))
    d.rectangle([x0 + 14, cy - 6, x0 + 19, cy + 6], outline=(120, 140, 165))
    # landing gear
    for gx in (x0 + 30, w // 2 + 6, x1 - 26):
        d.line([(gx, cy + 9), (gx, ry - 2)], fill=(70, 76, 88), width=2)
        d.ellipse([gx - 3, ry - 5, gx + 3, ry + 1], fill=(40, 42, 48))
    return im


def scene_qatar(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    vgrad(d, (0, 0, w, h), (70, 150, 196), (214, 236, 244))
    sun(d, w - 34, 15, 10)
    cloud(d, 52, 12, 40)
    ground = h - 8
    rng = random.Random(51)
    x = 6
    towers = []
    while x < w - 20:
        tw = rng.randint(18, 30)
        th = rng.randint(20, 40)
        towers.append((x, tw, th))
        x += tw + rng.randint(4, 10)
    for i, (tx, tw, th) in enumerate(towers):
        shade = (26 + (i % 3) * 10, 44 + (i % 3) * 8, 84)
        d.rectangle([tx, ground - th, tx + tw, ground], fill=shade)
        if i % 3 == 0:
            d.polygon([(tx, ground - th), (tx + tw // 2, ground - th - 8), (tx + tw, ground - th)], fill=shade)
        windows(d, (tx + 3, ground - th + 4, tx + tw - 3, ground - 3), 60 + i, 3, 4, frac=0.5)
    d.rectangle([0, ground, w, h], fill=(196, 178, 150))
    # red arch motif centre foreground
    cx = w // 2
    d.arc([cx - 26, ground - 34, cx + 26, ground + 10], 180, 360, fill=RED, width=5)
    d.line([(cx - 26, ground - 12), (cx - 26, ground)], fill=RED, width=5)
    d.line([(cx + 26, ground - 12), (cx + 26, ground)], fill=RED, width=5)
    d.ellipse([cx - 4, ground - 38, cx + 4, ground - 30], fill=GOLD_LT)
    return im


def scene_australia(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    vgrad(d, (0, 0, w, h), (244, 120, 60), (252, 214, 150))
    sun(d, 40, 18, 13, color=(255, 226, 110))
    ground = h - 8
    # skyline silhouettes
    rng = random.Random(71)
    x = 0
    while x < w:
        bw = rng.randint(16, 30)
        bh = rng.randint(12, 26)
        d.rectangle([x, ground - bh, x + bw, ground], fill=(96, 52, 44))
        x += bw + rng.randint(2, 7)
    d.rectangle([0, ground, w, h], fill=(120, 66, 48))
    # big thermometer showing 40C (kept clear of the scene pill, top-right)
    tx = w - 84
    d.rounded_rectangle([tx - 7, 22, tx + 7, ground - 10], 7, fill=WHITE, outline=(120, 80, 60), width=1)
    d.rectangle([tx - 3, 25, tx + 3, ground - 12], fill=(214, 40, 40))
    d.ellipse([tx - 10, ground - 20, tx + 10, ground - 1], fill=(214, 40, 40), outline=(120, 80, 60), width=1)
    d.ellipse([tx - 5, ground - 15, tx - 1, ground - 11], fill=(255, 170, 150))
    for i in range(3):
        ty = 24 + i * 4
        d.line([(tx + 7, ty), (tx + 12, ty)], fill=(90, 60, 44), width=1)
    d.text((tx - 20, 28), "40°C", font=F(SANS_B, 13), fill=(150, 24, 24), anchor="mm")
    # heat shimmer lines
    for i in range(3):
        yy = 26 + i * 8
        pts = [(70 + j * 8, yy + int(2 * math.sin(j))) for j in range(10)]
        d.line(pts, fill=(255, 240, 210, 160), width=1)
    return im


def scene_safrica(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    vgrad(d, (0, 0, w, h // 2), (86, 100, 124), (150, 166, 186))
    # storm sea
    sea_y = h // 2 + 2
    vgrad(d, (0, sea_y, w, h), (18, 92, 104), (10, 60, 78))
    rng = random.Random(81)
    for row in range(3):
        yy = sea_y + 4 + row * 7
        for x in range(rng.randint(0, 12), w, 26):
            d.arc([x, yy, x + 18, yy + 7], 180, 360, fill=(220, 242, 246), width=2)
    # wind lines
    for i in range(4):
        yy = 6 + i * 6
        x0 = rng.randint(4, 40)
        d.line([(x0, yy), (x0 + rng.randint(40, 90), yy - 2)], fill=(235, 242, 248, 200), width=2)
    # shore rocks right
    d.polygon([(w - 66, h), (w - 50, h - 12), (w - 34, h - 8), (w - 18, h - 14), (w, h - 6), (w, h)], fill=(64, 62, 66))
    d.polygon([(w - 60, h), (w - 46, h - 8), (w - 30, h - 5), (w - 22, h)], fill=(84, 82, 88))
    # lighthouse tilting/falling at the shore
    lh = Image.new("RGBA", (30, 52), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lh)
    ld.polygon([(8, 52), (12, 14), (18, 14), (22, 52)], fill=(240, 240, 236))
    ld.polygon([(10, 40), (20, 40), (21, 48), (9, 48)], fill=RED)
    ld.polygon([(11, 26), (19, 26), (20, 33), (10, 33)], fill=RED)
    ld.rectangle([11, 6, 19, 14], fill=(40, 40, 48))
    ld.ellipse([13, 8, 17, 12], fill=(255, 224, 130))
    ld.polygon([(9, 6), (15, 0), (21, 6)], fill=(40, 40, 48))
    lh = lh.rotate(38, expand=True, resample=Image.BICUBIC)
    im.paste(lh, (w - 72, h - 52), lh)
    d = ImageDraw.Draw(im, "RGBA")
    # spray where it fell
    for i in range(6):
        x = w - 62 + rng.randint(0, 26)
        y = h - 10 - rng.randint(0, 8)
        d.ellipse([x, y, x + 3, y + 3], fill=(235, 248, 250, 220))
    return im


def scene_bolivia(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    vgrad(d, (0, 0, w, h), (150, 196, 232), (232, 240, 244))
    sun(d, w - 36, 14, 9)
    cloud(d, 60, 12, 42)
    road_y = h - 14
    d.rectangle([0, road_y, w, h], fill=(84, 84, 92))
    for x in range(4, w, 30):
        d.rectangle([x, road_y + 6, x + 15, road_y + 8], fill=(250, 220, 120))
    # fuel tanker truck
    ty = road_y - 26
    d.rounded_rectangle([16, ty + 2, 100, ty + 20], 9, fill=(216, 222, 228), outline=(110, 118, 130), width=1)
    d.rectangle([24, ty + 5, 92, ty + 8], fill=(240, 244, 248))
    d.line([(48, ty + 3), (48, ty + 19)], fill=(160, 168, 180), width=2)
    d.line([(74, ty + 3), (74, ty + 19)], fill=(160, 168, 180), width=2)
    d.rectangle([16, ty + 12, 100, ty + 15], fill=RED)
    # cab
    d.polygon([(104, ty + 20), (104, ty + 4), (118, ty + 4), (128, ty + 12), (128, ty + 20)], fill=(30, 90, 160), outline=(20, 60, 110))
    d.polygon([(108, ty + 7), (116, ty + 7), (122, ty + 12), (108, ty + 12)], fill=(190, 224, 248))
    for wx in (34, 84, 116):
        d.ellipse([wx - 6, road_y - 7, wx + 6, road_y + 5], fill=(34, 34, 40))
        d.ellipse([wx - 2, road_y - 3, wx + 2, road_y + 1], fill=(170, 176, 186))
    # strikers with a placard (kept left of the scene pill), then the barrier
    for px in (140, 154):
        person(d, px, road_y + 2, 17, (40, 40, 52))
    d.line([(143, road_y - 14), (143, road_y - 24)], fill=(90, 70, 50), width=2)
    d.rectangle([128, road_y - 38, 158, road_y - 25], fill=WHITE, outline=RED, width=1)
    d.text((143, road_y - 31.5), "STRIKE", font=F(SANS_B, 7), fill=RED, anchor="mm")
    bx = 168
    for i in range(4):
        c = RED if i % 2 == 0 else WHITE
        d.rectangle([bx + i * 11, road_y - 16, bx + (i + 1) * 11, road_y - 10], fill=c, outline=(90, 90, 90))
    d.line([(bx + 4, road_y - 10), (bx + 2, road_y + 2)], fill=(90, 90, 90), width=2)
    d.line([(bx + 40, road_y - 10), (bx + 42, road_y + 2)], fill=(90, 90, 90), width=2)
    return im


def scene_venezuela(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    vgrad(d, (0, 0, w, h), (140, 196, 240), (238, 240, 222))
    sun(d, 30, 14, 9)
    ground = h - 10
    cx = w // 2
    # church facade with red-tiled roof
    fw, fh = 96, 30
    x0, y1 = cx - fw // 2, ground
    y0 = y1 - fh
    d.rectangle([x0, y0, x0 + fw, y1], fill=(248, 240, 222), outline=(170, 150, 120), width=1)
    d.polygon([(x0 - 8, y0), (cx, y0 - 14), (x0 + fw + 8, y0)], fill=(176, 62, 44))
    for i in range(5):
        lx = x0 + 6 + i * 18
        d.line([(lx, y0 - 2), (lx + 8, y0 - 10)], fill=(140, 44, 32), width=1)
    # bell tower
    tx = x0 + fw - 22
    d.rectangle([tx, y0 - 22, tx + 16, y1], fill=(244, 232, 210), outline=(170, 150, 120))
    d.polygon([(tx - 3, y0 - 22), (tx + 8, y0 - 32), (tx + 19, y0 - 22)], fill=(176, 62, 44))
    d.rounded_rectangle([tx + 4, y0 - 18, tx + 12, y0 - 8], 3, fill=(90, 70, 50))
    d.line([(cx, y0 - 14), (cx, y0 - 22)], fill=GOLD, width=2)
    d.line([(cx - 4, y0 - 19), (cx + 4, y0 - 19)], fill=GOLD, width=2)
    # arched door + windows
    d.rounded_rectangle([cx - 8, y1 - 18, cx + 8, y1], 7, fill=(110, 76, 48))
    for wx in (x0 + 10, x0 + 26, x0 + fw - 44):
        d.rounded_rectangle([wx, y0 + 8, wx + 10, y0 + 20], 4, fill=(70, 110, 150))
    d.ellipse([cx - 6, y0 + 4, cx + 6, y0 + 14], fill=(250, 214, 120), outline=(170, 150, 120))
    d.rectangle([0, ground, w, h], fill=(150, 128, 96))
    # crowd silhouettes (pilgrims)
    rng = random.Random(91)
    for i in range(14):
        px = 12 + i * ((w - 24) // 13) + rng.randint(-2, 2)
        person(d, px, h - 1, rng.randint(11, 15), (52, 44, 40))
    return im


def scene_italy(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    vgrad(d, (0, 0, w, h), (74, 58, 118), (246, 156, 92))
    sun(d, w - 56, h - 26, 12, color=(255, 200, 120), rays=False)
    ground = h - 8
    rng = random.Random(101)
    # rooftops
    x = 0
    while x < w:
        bw = rng.randint(26, 44)
        bh = rng.randint(14, 26)
        shade = (66, 46, 58) if x % 2 else (84, 56, 62)
        d.rectangle([x, ground - bh, x + bw, ground], fill=shade)
        d.polygon([(x - 2, ground - bh), (x + bw // 2, ground - bh - 6), (x + bw + 2, ground - bh)], fill=(52, 36, 46))
        if rng.random() < 0.6:
            d.rectangle([x + bw - 10, ground - bh - 9, x + bw - 6, ground - bh - 3], fill=(52, 36, 46))
        windows(d, (x + 4, ground - bh + 4, x + bw - 4, ground - 3), 110 + x, 3, 2, frac=0.6)
        x += bw + 3
    # domed basilica centre
    cx = w // 2
    d.rectangle([cx - 26, ground - 26, cx + 26, ground], fill=(58, 42, 56))
    d.pieslice([cx - 20, ground - 52, cx + 20, ground - 16], 180, 360, fill=(70, 96, 96))
    d.rectangle([cx - 3, ground - 58, cx + 3, ground - 48], fill=(70, 96, 96))
    d.ellipse([cx - 2, ground - 62, cx + 2, ground - 58], fill=GOLD_LT)
    for i in range(3):
        d.line([(cx - 14 + i * 14, ground - 24), (cx - 10 + i * 10, ground - 46)], fill=(50, 72, 72), width=1)
    windows(d, (cx - 20, ground - 20, cx + 20, ground - 3), 120, 4, 2, frac=0.7)
    d.rectangle([0, ground, w, h], fill=(44, 32, 42))
    # birds
    for bx, by in ((40, 12), (64, 18), (w - 100, 10)):
        d.arc([bx, by, bx + 8, by + 6], 200, 340, fill=(40, 30, 48), width=1)
        d.arc([bx + 8, by, bx + 16, by + 6], 200, 340, fill=(40, 30, 48), width=1)
    return im


def scene_football(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im, "RGBA")
    # pitch with mowing stripes
    for i in range(8):
        c = (34, 140, 62) if i % 2 == 0 else (28, 122, 54)
        d.rectangle([i * w // 8, 0, (i + 1) * w // 8 + 1, h], fill=c)
    vgrad(d, (0, 0, w, h), (0, 0, 0), (0, 0, 0))  # no-op keeps draw order simple
    # white markings
    d.line([(w // 2, 4), (w // 2, h - 4)], fill=WHITE, width=2)
    d.ellipse([w // 2 - 16, h // 2 - 16, w // 2 + 16, h // 2 + 16], outline=WHITE, width=2)
    d.rectangle([6, h // 2 - 18, 44, h // 2 + 18], outline=WHITE, width=2)
    d.rectangle([w - 44, h // 2 - 18, w - 6, h // 2 + 18], outline=WHITE, width=2)
    d.rectangle([6, 4, w - 6, h - 4], outline=WHITE, width=2)
    # goal frame right
    gx, gy = w - 40, h // 2 - 13
    d.line([(gx, gy), (gx, gy + 26)], fill=WHITE, width=3)
    d.line([(gx, gy), (gx + 12, gy + 5)], fill=WHITE, width=2)
    d.line([(gx, gy + 26), (gx + 12, gy + 21)], fill=WHITE, width=2)
    d.line([(gx + 12, gy + 5), (gx + 12, gy + 21)], fill=WHITE, width=2)
    for i in range(3):
        d.line([(gx + 3 + i * 3, gy + 3), (gx + 3 + i * 3, gy + 23)], fill=(220, 240, 226), width=1)
    # football
    fx, fy, fr = w // 2 - 52, h // 2 + 8, 13
    d.ellipse([fx - fr, fy - fr, fx + fr, fy + fr], fill=WHITE, outline=(40, 40, 40), width=1)
    d.polygon([(fx, fy - 5), (fx + 5, fy - 1), (fx + 3, fy + 5), (fx - 3, fy + 5), (fx - 5, fy - 1)], fill=(30, 30, 30))
    for a in range(0, 360, 72):
        rad = math.radians(a)
        px, py = fx + int(9 * math.cos(rad)), fy + int(9 * math.sin(rad))
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(30, 30, 30))
    # Brazil-2027 pennant ribbon (top-left)
    d.polygon([(10, 6), (66, 10), (10, 18)], fill=(20, 140, 70), outline=(240, 220, 80))
    d.text((24, 11), "BR 2027", font=F(SANS_B, 7), fill=WHITE, anchor="lm")
    d.line([(10, 4), (10, 26)], fill=(240, 220, 80), width=2)
    speckle(d, (0, 0, w, h), 131, 90, (255, 255, 255), 22)
    return im


SCENES = {
    1: scene_gambia, 2: scene_ukraine, 3: scene_forthood, 4: scene_india,
    5: scene_qatar, 6: scene_australia, 7: scene_safrica, 8: scene_bolivia,
    9: scene_venezuela, 10: scene_italy, 11: scene_football,
}

PILLS = {
    1: "COUNTING", 2: "ALL-DAY CUTS", 3: "FIRST SINCE 1961", 4: "6-DAY HALT",
    5: "24TH DOHA", 6: "40°C FRI PEAK", 7: "KZN GALES", 8: "DAY 6 STRIKE",
    9: "GUANARE", 10: "ROME · 18:00", 11: "7 QUALIFY",
}

HEROES = [
    (1, "THE GAMBIA · ELECTION",
     "Gambians vote by marble; count under way tonight",
     "Polls closed 17:00 GMT after 1,146,474 voters cast marbles at 1,773 stations. Counting is under way (about 7.5% reported by 00:37 GMT); the IEC is expected to declare Sunday night — no winner yet.",
     "Only the second vote since Jammeh's 2017 ouster; a November survey put Barrow 37.9% vs Darboe 24.2% (a poll, not a count).",
     "IEC · Reuters · AFP", "TODAY"),
    (2, "UKRAINE · ENERGY & WAR",
     "Ukraine enforces all-day power cuts after grid strikes",
     "Ukrenergo runs all-day rotating cuts after grid strikes. Rosatom offers a 5 Dec truce to repair Zaporizhzhia's 330 kV line after its 28th blackout.",
     "Cold snap deepens as nuclear cooling safety relies on emergency diesels.",
     "Ukrenergo · IAEA · ISW", "OFFICIAL"),
    (3, "UNITED STATES · JUSTICE",
     "US carries out first military execution since 1961",
     "Ex-Maj. Nidal Hasan, who killed 13 in 2009, was executed by firing squad at Fort Hood; pronounced dead 13:17 CST (19:17 UTC) after SCOTUS denied a final stay Saturday.",
     "First US military execution in 65 years and first firing squad since 1945; 55 victims and family members witnessed it.",
     "US Army · CNN · WSJ", "CONFIRMED"),
]

CARDS = [
    (4, "INDIA · AVIATION", "SpiceJet halts scheduled flights for six days",
     "Suspension 5–10 Dec over jet-fuel and lease pressures; charters still run. DGCA: 65–70 daily flights affected.",
     "The Hindu · India Today", "OFFICIAL"),
    (5, "QATAR · DIPLOMACY", "24th Doha Forum opens on 'Global Trust'",
     "6,750 participants from 126 countries at Sheraton Grand Doha, 5–6 Dec. Banga, Guterres and Spain's PM Sánchez attend.",
     "Doha Forum · Gulf Times", "TODAY"),
    (6, "AUSTRALIA · WEATHER", "Sydney cools after 40°C heat dome; fire bans ease",
     "Friday peaked above 40°C at Olympic Park and the airport under a total fire ban. Saturday's cool change brings high-20s to the coast.",
     "BoM · RFS · Guardian", "CONFIRMED"),
    (7, "S. AFRICA · WEATHER", "Gales topple lighthouse on KwaZulu-Natal coast",
     "Winkelspruit Beach lighthouse (built 2012) fell near midday Saturday. SAWS Yellow L2 severe storms; roofs hit in Merebank.",
     "SAWS · Independent on Saturday", "CONFIRMED"),
    (8, "BOLIVIA · UNREST", "Diesel-subsidy strike hits day six nationwide",
     "Indefinite strike since Monday demands repeal of Decree 5716 (diesel 20.57→18.86 Bs/L). Terminals shut; blockades, troops deployed.",
     "Reuters · Al Jazeera · ANH", "CONFIRMED"),
    (9, "VENEZUELA · POLITICS", "González & Machado rally at Coromoto",
     "Pilgrimage to Virgen de Coromoto, Guanare. González returned 3 Dec after 27 months in Spain; 321 political prisoners cited.",
     "AP · EFE · El País", "TODAY"),
    (10, "ITALY · EUROPE", "Meloni pledges €2.5bn bills package at Atreju",
     "In her Saturday 18:00 CET keynote at Circus Maximus, Meloni announced a ~€2.5bn measure to cut household electricity bills, ready in coming weeks. Festival 4–13 Dec: 116 events, ~690 speakers.",
     "LaPresse · ANSA · Euronews", "CONFIRMED"),
    (11, "EUROPE · FOOTBALL", "Italy takes last direct WWC place; seven qualify",
     "Italy 2-0 Finland in Taranto (Caruso 47', Cantore 57'; 3-0 agg) seals the last direct Brazil 2027 place. England, Ireland, Iceland, Norway, Netherlands and Sweden also qualified Saturday; Austria (2-1 agg vs Switzerland) goes to the intercontinental playoff.",
     "FIGC · UEFA · USA Today", "CONFIRMED"),
]

BRIEFS = [
    (12, "HORMUZ", "F-16 down off Iran; pilot rescued by unmanned boat; cause unconfirmed", "CENTCOM·BBC"),
    (13, "SAUDI", "Riyadh intercepts Houthi missile, third night running", "Gulf News"),
    (14, "CRYPTO", "Bitcoin $41,541 Saturday low, worst week since FTX", "CoinDesk"),
    (15, "INDONESIA", "Papua riots toll rises to 64", "BBC"),
    (16, "CHINA", "Tunnel fire kills 26 in Fujian", "State media"),
    (17, "TUNISIA", "23 migrants drown off Tunisia, 14 rescued", "Tunisian auth."),
    (18, "PAKISTAN", "Militants seize Barrick mine camp in Balochistan", "Al Jazeera"),
    (19, "HONG KONG", "Three convicted of murdering influencer Abby Choi", "BBC"),
    (20, "UK · EPL", "Chelsea beat Liverpool 3-0: Caicedo 17', Emegha 82', Estevao 87'; Barcola sent off 60'", "Reuters·Opta"),
    (21, "UAE · F1", "Hadjar takes Abu Dhabi pole 1:23.956; Russell front row, Verstappen 3rd", "Crash.net·F1"),
    (22, "INDIA · SEC", "Modi & Shah lead 61st DGP-IGP police summit at Tirupati", "PIB"),
    (23, "US · CFB", "Indiana 31-21 UCLA: repeat Big Ten champions, CFP berth; Georgia 34-17 Texas", "USA Today·NCAA"),
    (24, "CHESS", "Geneva rest day: Sindarov leads Gukesh 5.5–3.5; Game 10 Sunday", "FIDE·Chess.com"),
    (25, "SPACE", "Falcon 9 launches NROL-132; NRO confirms satellites deployed", "Spaceflight Now"),
    (26, "THAILAND", "National Day & Father's Day honours late King Bhumibol", "Official"),
    (27, "FAITH", "First full day of Hanukkah; second-night candles at dusk", "Calendar"),
    (28, "WWC PLAYOFF", "Ghana & South Africa advance in intercontinental playoff first phase", "USA Today·theScore"),
    (29, "US · CFB", "Utah edges Texas Tech 34-33 for Big 12 title; Wake Forest 34-31 Miami", "NCAA"),
]

PINS = {
    1: (-15, 13), 2: (34, 50), 3: (-98, 31), 4: (78, 21), 5: (51, 25),
    6: (151, -33), 7: (31, -29), 8: (-65, -17), 9: (-68, 9), 10: (12, 40),
    11: (16, 39),
}


# ---------------------------------------------------------------- drawing

def rounded_top_mask(w, h, r):
    m = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(m)
    md.rounded_rectangle([0, 0, w, h + r], r, fill=255)
    return m


def scene_band(img, d, num, x, y, w, h):
    sc = SCENES[num](w, h)
    img.paste(sc, (x, y), rounded_top_mask(w, h, 9))
    # number badge
    d.ellipse([x + 7, y + 7, x + 31, y + 31], fill=RED, outline=WHITE, width=1)
    d.text((x + 19, y + 19), str(num), font=F(SANS_B, 12), fill=WHITE, anchor="mm")
    # scene pill top-right
    pill = PILLS[num]
    pf = F(SANS_B, 8)
    pw = int(d.textlength(pill, font=pf)) + 14
    px = x + w - pw - 7
    d.rounded_rectangle([px, y + 7, px + pw, y + 22], 7, fill=DARKPILL)
    d.text((px + pw / 2, y + 14.5), pill, font=pf, fill=GOLD_LT, anchor="mm")


def tag_pill(d, tag, right_x, y):
    tf = F(SANS_B, 7)
    tw = int(d.textlength(tag, font=tf)) + 12
    d.rounded_rectangle([right_x - tw, y, right_x, y + 13], 6, fill=BLUE)
    d.text((right_x - tw / 2, y + 6.5), tag, font=tf, fill=WHITE, anchor="mm")
    return tw


def hero_card(img, d, story, x, y, w, h):
    num, kick, head, fact, why, src, tag = story
    d.rounded_rectangle([x, y, x + w, y + h], 9, fill=WHITE, outline=LGREY, width=1)
    scene_band(img, d, num, x + 1, y + 1, w - 2, 64)
    tx = x + 11
    tw = w - 22
    d.text((tx, y + 70), kick, font=F(SANS_B, 9), fill=RED)
    hf, hlines, hs = fit(d, head, SERIF_B, 18, 15, tw, 3)
    ly = y + 82
    for ln in hlines:
        d.text((tx, ly), ln, font=hf, fill=INK)
        ly += hs + 2
    ff, flines, fs = fit(d, fact, SANS, 10, 8, tw, 4)
    ly += 2
    fact_top = ly
    for ln in flines:
        d.text((tx, ly), ln, font=ff, fill=(44, 44, 50))
        ly += fs + 2
    why_y = max(ly + 4, y + h - 58)
    d.rounded_rectangle([tx - 4, why_y, x + w - 7, why_y + 34], 5, fill=PINK_BG)
    wf, wlines, ws = fit(d, why, SANS, 8, 7, tw - 6, 2)
    d.text((tx + 2, why_y + 3), "WHY IT MATTERS", font=F(SANS_B, 7), fill=RED)
    wy = why_y + 13
    for ln in wlines:
        d.text((tx + 2, wy), ln, font=wf, fill=(66, 44, 50))
        wy += ws + 2
    sy = y + h - 17
    d.text((tx, sy), src, font=F(SANS, 8), fill=GREY)
    tag_pill(d, tag, x + w - 10, sy - 1)


def small_card(img, d, story, x, y, w, h):
    num, kick, head, fact, src, tag = story
    d.rounded_rectangle([x, y, x + w, y + h], 9, fill=WHITE, outline=LGREY, width=1)
    scene_band(img, d, num, x + 1, y + 1, w - 2, 49)
    tx = x + 9
    tw = w - 18
    d.text((tx, y + 54), kick, font=F(SANS_B, 8), fill=RED)
    hf, hlines, hs = fit(d, head, SERIF_B, 13, 11, tw, 2)
    ly = y + 64
    for ln in hlines:
        d.text((tx, ly), ln, font=hf, fill=INK)
        ly += hs + 1
    # fit the fact block into the space above the source row
    fact_top = ly + 1
    avail = (y + h - 20) - fact_top
    ff = flines = None
    fs = 7
    leading = 8
    for cand in (9, 8, 7):
        cand_font = F(SANS, cand)
        cand_lines = wrap(d, fact, cand_font, tw)
        cand_leading = cand + 1
        if len(cand_lines) * cand_leading <= avail:
            ff, flines, fs, leading = cand_font, cand_lines, cand, cand_leading
            break
    if ff is None:
        ff = F(SANS, 7)
        fs, leading = 7, 8
        max_lines = max(1, avail // leading)
        flines = wrap(d, fact, ff, tw)[:max_lines]
        if flines:
            last = flines[-1]
            while last and d.textlength(last + "…", font=ff) > tw:
                last = last.rsplit(" ", 1)[0]
            flines[-1] = last + "…"
    ly = fact_top
    for ln in flines:
        d.text((tx, ly), ln, font=ff, fill=(44, 44, 50))
        ly += leading
    sy = y + h - 16
    d.text((tx, sy), src, font=F(SANS, 7), fill=GREY)
    tag_pill(d, tag, x + w - 8, sy - 1)


CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66), (-80, 73),
     (-75, 62), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-74, 40), (-76, 35),
     (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22),
     (-94, 18), (-90, 14), (-83, 9), (-79, 9), (-83, 15), (-87, 16), (-92, 15),
     (-97, 16), (-102, 18), (-105, 20), (-110, 24), (-114, 29), (-117, 33),
     (-122, 37), (-124, 46), (-130, 54), (-150, 60), (-165, 60)],
    # Greenland
    [(-45, 60), (-30, 68), (-22, 70), (-25, 76), (-35, 80), (-55, 76), (-58, 68), (-53, 64)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8), (-39, -13),
     (-40, -22), (-48, -28), (-53, -34), (-58, -39), (-65, -41), (-67, -46),
     (-69, -52), (-71, -54), (-74, -50), (-73, -44), (-72, -37), (-70, -30),
     (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 44), (0, 46), (-5, 48), (0, 49), (5, 53), (8, 55),
     (8, 57), (18, 56), (21, 55), (24, 58), (28, 59), (30, 60), (28, 66), (32, 70),
     (45, 68), (55, 68), (60, 69), (50, 60), (40, 55), (35, 50), (30, 46), (28, 41),
     (23, 36), (19, 40), (15, 38), (12, 44), (7, 44), (3, 43), (-2, 37)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    # Africa
    [(-17, 15), (-10, 29), (-6, 35), (10, 37), (20, 32), (32, 31), (35, 28),
     (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5), (42, -2),
     (40, -10), (36, -18), (33, -26), (28, -33), (20, -35), (17, -32),
     (14, -22), (12, -15), (9, -4), (9, 4), (-8, 4), (-13, 8)],
    # Asia
    [(30, 36), (36, 36), (42, 38), (48, 30), (55, 26), (57, 27), (61, 25),
     (66, 25), (72, 20), (76, 10), (80, 13), (88, 22), (92, 16), (98, 10),
     (100, 6), (103, 1), (104, 8), (107, 12), (109, 15), (106, 20), (110, 20),
     (114, 22), (118, 25), (122, 30), (126, 34), (122, 38), (127, 40),
     (130, 42), (135, 45), (140, 40), (142, 50), (140, 55), (150, 60),
     (160, 55), (170, 60), (178, 66), (170, 70), (150, 71), (130, 72),
     (110, 74), (90, 75), (70, 72), (55, 69), (45, 68), (40, 60), (35, 50),
     (30, 46), (28, 41)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 44), (138, 38), (134, 34)],
    # Indonesia (simplified)
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -9), (125, -9),
     (120, -4), (114, -2), (108, -1), (100, 2)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (143, -15),
     (142, -11), (142, -14), (140, -18), (136, -15), (135, -12), (132, -11),
     (126, -14), (122, -17), (117, -20)],
    # New Zealand
    [(167, -46), (170, -44), (173, -42), (176, -38), (178, -37), (175, -40), (172, -43), (169, -46)],
]


def draw_map(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], 9, fill=(252, 250, 242), outline=LGREY, width=1)
    d.text((x + 10, y + 7), "WHERE IT HAPPENED", font=F(SANS_B, 9), fill=INK)
    d.text((x + w - 10, y + 7), "PINS 1–11", font=F(SANS_B, 8), fill=GREY, anchor="ra")
    mx0, my0 = x + 8, y + 24
    mw, mh = w - 16, h - 44

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw, my0 + (84 - lat) / 144 * mh)

    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = proj(lon, 0)
        d.line([(gx, my0), (gx, my0 + mh)], fill=(228, 222, 204), width=1)
    for lat in range(-60, 85, 30):
        _, gy = proj(0, lat)
        d.line([(mx0, gy), (mx0 + mw, gy)], fill=(228, 222, 204), width=1)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(233, 224, 198), outline=(150, 140, 116))
    for num, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        px = min(max(px, mx0 + 7), mx0 + mw - 7)
        py = min(max(py, my0 + 7), my0 + mh - 7)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=WHITE, width=1)
        d.text((px, py), str(num), font=F(SANS_B, 7), fill=WHITE, anchor="mm")
    d.text((x + 10, y + h - 15), "All 6 inhabited continents · pins match stories 1–11",
           font=F(SANS, 7), fill=GREY)


def draw_briefs(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], 9, fill=WHITE, outline=LGREY, width=1)
    d.text((x + 10, y + 7), "ALSO ON SATURDAY 5 DECEMBER — 18 MORE", font=F(SANS_B, 10), fill=RED)
    d.text((x + w - 10, y + 8), "ALL DATED 5 DEC · SOURCED", font=F(SANS_B, 7), fill=GREY, anchor="ra")
    col_w = (w - 24) // 2
    row_h = (h - 28) / 9
    bf = F(SANS, 7)
    rf = F(SANS_B, 7)
    sf = F(SANS, 7)
    for idx, (num, region, text, src) in enumerate(BRIEFS):
        col = 0 if idx < 9 else 1
        row = idx % 9
        bx = x + 8 + col * (col_w + 8)
        by = y + 24 + row * row_h
        # navy number chip
        d.rounded_rectangle([bx, by + 1, bx + 17, by + 14], 3, fill=NAVY2)
        d.text((bx + 8.5, by + 7.5), str(num), font=F(SANS_B, 7), fill=WHITE, anchor="mm")
        src_w = d.textlength(src, font=sf)
        d.text((bx + col_w - 2, by + 1), src, font=sf, fill=GREY, anchor="ra")
        tx = bx + 21
        tw = col_w - 23 - src_w - 4
        # region prefix in red, then wrapped text (2 lines max)
        region_txt = region + "  "
        rw = d.textlength(region_txt, font=rf)
        words = text.split()
        lines, cur = [], ""
        first = True
        for word in words:
            avail = tw - (rw if first else 0)
            trial = (cur + " " + word).strip()
            if d.textlength(trial, font=bf) <= avail or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
                first = False
        if cur:
            lines.append(cur)
        lines = lines[:2]
        if len(lines) == 2:
            # check overflow beyond 2 lines -> ellipsize last line
            used = " ".join(lines)
            if len(used) < len(text):
                last = lines[1]
                while last and d.textlength(last + "…", font=bf) > tw:
                    last = last.rsplit(" ", 1)[0]
                lines[1] = last + "…"
        ly = by + 1
        for li, ln in enumerate(lines):
            if li == 0:
                d.text((tx, ly), region_txt, font=rf, fill=RED)
                d.text((tx + rw, ly), ln, font=bf, fill=INK)
            else:
                d.text((tx, ly), ln, font=bf, fill=INK)
            ly += 9


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- masthead
    vgrad(d, (0, 0, W, 92), NAVY2, NAVY)
    d.text((14, 9), "THE WORLD IN ONE DAY", font=F(SANS_B, 10), fill=GOLD_LT)
    d.text((W - 14, 9), "29 SOURCED STORIES · 6 CONTINENTS · ALL 5 DEC 2026 · UTC",
           font=F(SANS_B, 9), fill=WHITE, anchor="ra")
    d.text((12, 20), "Saturday 5 December 2026", font=F(SERIF_B, 40), fill=WHITE)
    d.text((14, 70), "Italy takes last direct WWC place · Hasan executed · Georgia 34-17 Texas · Falcon 9 success — all dated 5 Dec",
           font=F(SERIF, 11), fill=(222, 226, 238))
    d.rectangle([0, 89, W, 92], fill=RED)

    # ---- timeline strip
    d.rectangle([0, 92, W, 116], fill=CREAM)
    d.text((14, 99), "THE DAY IN UTC", font=F(SANS_B, 9), fill=RED)
    timeline = ("08:00 Gambia polls open · 12:30 Chelsea 3-0 Liverpool · 14:00 Hadjar pole 1:23.956 · "
                "17:00 Gambia polls close · 19:17 Hasan executed · 20:15 Italy 2-0 Finland · 21:00 Falcon 9 NROL-132 liftoff")
    tf, tlines, ts = fit(d, timeline, SANS_B, 8, 7, W - 140, 1)
    d.text((128, 100), tlines[0], font=tf, fill=INK)

    # ---- numbers strip
    d.text((14, 122), "SATURDAY", font=F(SANS_B, 10), fill=RED)
    d.text((14, 135), "IN NUMBERS", font=F(SANS_B, 10), fill=RED)
    d.text((14, 150), "story no. in red", font=F(SANS, 7), fill=GREY)
    stats = [
        ("1.1M+", "1", "Gambia voters,", "7 on ballot"),
        ("3-0", "20", "Chelsea beat", "Liverpool"),
        ("65 yrs", "3", "since last US", "military execution"),
        ("1:23.956", "21", "Hadjar pole lap,", "Abu Dhabi quali"),
        ("34-17", "23", "Georgia beat Texas,", "SEC final"),
        ("7", "11", "direct WWC places", "settled Saturday"),
    ]
    sx = 112
    sw = (W - 14 - sx) / 6
    for i, (val, num, l1, l2) in enumerate(stats):
        cx = sx + i * sw
        vf = F(SERIF_B, 21)
        d.text((cx, 120), val, font=vf, fill=INK)
        vw = d.textlength(val, font=vf)
        d.text((cx + vw + 3, 120), num, font=F(SANS_B, 10), fill=RED)
        d.text((cx, 146), l1, font=F(SANS, 8), fill=GREY)
        d.text((cx, 156), l2, font=F(SANS, 8), fill=GREY)
        if i:
            d.line([(cx - 7, 124), (cx - 7, 164)], fill=LGREY, width=1)

    # ---- hero cards
    hero_y, hero_h = 172, 232
    hero_xs = [8, 346, 684]
    for story, hx in zip(HEROES, hero_xs):
        hero_card(img, d, story, hx, hero_y, 332, hero_h)

    # ---- cards 4-11
    card_xs = [8, 262, 516, 770]
    for i, story in enumerate(CARDS):
        row = 0 if i < 4 else 1
        cx = card_xs[i % 4]
        cy = 408 if row == 0 else 570
        small_card(img, d, story, cx, cy, 246, 158)

    # ---- map + briefs
    draw_map(d, 8, 732, 372, 202)
    draw_briefs(d, 386, 732, 630, 202)

    # ---- footer
    vgrad(d, (0, 938, W, H), NAVY2, NAVY)
    d.text((14, 946), "DATE CHECK — NOT 5 DECEMBER, SO LEFT OUT:", font=F(SANS_B, 9), fill=GOLD_LT)
    excluded = ("US payrolls -6,000 (4 Dec) · Bolton jailed 6 months (4 Dec) · RBI hikes repo to 6.00% (4 Dec) · "
                "Sydney 40°C peak (4 Dec) · Billie Holiday pardon (4 Dec) · Kim Jong Un in Beijing (4 Dec) · "
                "Gaza floods & Nepal 3,915 toll (3 Dec)")
    ef, elines, es = fit(d, excluded, SANS, 8, 7, W - 28, 2)
    ey = 960
    for ln in elines:
        d.text((14, ey), ln, font=ef, fill=WHITE)
        ey += es + 2
    # legend pills
    legend = [("CONFIRMED", "2+ outlets"), ("OFFICIAL", "court/agency/data"), ("TODAY", "live 5 Dec story")]
    lx = 14
    ly = 988
    for tag, note in legend:
        twd = tag_pill(d, tag, lx + int(d.textlength(tag, font=F(SANS_B, 7))) + 12, ly)
        lx += twd + 6
        d.text((lx, ly + 2), note, font=F(SANS, 8), fill=(200, 206, 222))
        lx += int(d.textlength(note, font=F(SANS, 8))) + 18
    d.text((W - 14, 990), "All 29 items dated Sat 5 Dec 2026 · Original editorial vector art, not photos",
           font=F(SANS, 8), fill=(200, 206, 222), anchor="ra")

    # ---- deterministic grain for file richness
    grain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grain)
    rng = random.Random(20261205)
    for _ in range(85000):
        x = rng.randint(0, W - 1)
        y = rng.randint(0, H - 1)
        if rng.random() < 0.5:
            gd.point((x, y), fill=(30, 26, 20, rng.randint(6, 18)))
        else:
            gd.point((x, y), fill=(255, 252, 244, rng.randint(5, 14)))
    # a second, coarser pass so flat scene areas carry visible texture
    for _ in range(4500):
        x = rng.randint(0, W - 3)
        y = rng.randint(0, H - 3)
        tone = (30, 26, 20, rng.randint(5, 12)) if rng.random() < 0.5 else (255, 252, 244, rng.randint(4, 10))
        gd.rectangle([x, y, x + rng.randint(1, 2), y + rng.randint(1, 2)], fill=tone)
    img = Image.alpha_composite(img.convert("RGBA"), grain).convert("RGB")

    img.save(OUT, optimize=True)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
