#!/usr/bin/env python3
"""Build the news-image-20261128 front page: 1024x1024 PNG, <=1MiB.
Data lives in news_data.json (same dir). Run: python3 build_image.py
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(BASE, "news_data.json")))
W, H = 1024, 1024
CREAM = (250, 244, 230)
PAPER = (253, 248, 238)
NAVY = (15, 42, 74)
NAVY2 = (23, 58, 99)
RED = (178, 34, 34)
DARKRED = (139, 0, 0)
GOLD = (212, 175, 55)
INK = (20, 20, 20)
GREY = (90, 90, 90)
LGREY = (210, 205, 195)
GREEN = (27, 120, 60)
ORANGE = (214, 110, 20)
TEAL = (0, 120, 120)

def font(name, size):
    paths = {
        "serif_b": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "serif_i": "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
        "sans_b": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "sans": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "sans_i": "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
    }
    return ImageFont.truetype(paths[name], size)

def wrap(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def text_block(d, x, y, text, fnt, maxw, color=INK, leading=None, max_lines=None):
    lines = wrap(d, text, fnt, maxw)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or int(fnt.size * 1.18)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=color)
        y += lh
    return y

def pill(d, x, y, text, bg, fg=(255, 255, 255), fnt=None):
    fnt = fnt or font("sans_b", 11)
    tw = d.textlength(text, font=fnt)
    d.rounded_rectangle([x, y, x + tw + 14, y + 20], radius=10, fill=tuple(bg))
    d.text((x + 7, y + 4), text, font=fnt, fill=fg)
    return x + tw + 14 + 6

def badge(d, x, y, text, bg, fg=(255, 255, 255), size=10):
    fnt = font("sans_b", size)
    tw = d.textlength(text, font=fnt)
    d.rounded_rectangle([x, y, x + tw + 10, y + 16], radius=3, fill=bg)
    d.text((x + 5, y + 3), text, font=fnt, fill=fg)
    return tw + 10

# ---------- illustrations: flat vector scenes ----------
def ill_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 200, 140))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(30, 90, 140))
    d.rectangle([x, y + h * 0.62, x + w, y + h * 0.68], fill=(255, 255, 255))
    # hull
    d.polygon([(x + w * 0.08, y + h * 0.55), (x + w * 0.92, y + h * 0.55),
               (x + w * 0.82, y + h * 0.78), (x + w * 0.18, y + h * 0.78)], fill=(120, 40, 30))
    for i in range(5):
        d.rectangle([x + w * (0.2 + i * 0.13), y + h * 0.38, x + w * (0.3 + i * 0.13), y + h * 0.55], fill=(200, 90, 60))
    d.rectangle([x + w * 0.55, y + h * 0.18, x + w * 0.6, y + h * 0.38], fill=(60, 60, 60))
    # plane
    d.ellipse([x + w * 0.72, y + h * 0.08, x + w * 0.9, y + h * 0.2], fill=(40, 40, 40))
    d.polygon([(x + w * 0.72, y + h * 0.14), (x + w * 0.62, y + h * 0.1), (x + w * 0.72, y + h * 0.18)], fill=(40, 40, 40))

def ill_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(15, 42, 74))
    # skyline
    for i, bh in enumerate([0.35, 0.55, 0.4, 0.7, 0.5, 0.62, 0.45]):
        bx = x + w * (0.02 + i * 0.14)
        d.rectangle([bx, y + h * (1 - bh), bx + w * 0.11, y + h], fill=(35, 70, 110))
    pts = [(x + w * 0.05, y + h * 0.78), (x + w * 0.25, y + h * 0.7), (x + w * 0.45, y + h * 0.72),
           (x + w * 0.6, y + h * 0.5), (x + w * 0.8, y + h * 0.42), (x + w * 0.96, y + h * 0.16)]
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=GOLD, width=4)
    d.polygon([(x + w * 0.9, y + h * 0.16), (x + w * 0.97, y + h * 0.16), (x + w * 0.96, y + h * 0.05)], fill=GOLD)
    for i in range(5):
        cx = x + w * (0.15 + i * 0.17)
        d.rectangle([cx, y + h * (0.75 - i * 0.06), cx + 8, y + h * 0.85], fill=(60, 180, 90) if i % 2 == 0 else (220, 70, 70))

def ill_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 240, 245))
    cx, cy = x + w * 0.5, y + h * 0.95
    for row, (n, col) in enumerate([(7, RED), (11, NAVY2), (15, (0, 120, 120))]):
        rr = h * (0.78 - row * 0.2)
        for i in range(n):
            a = math.pi * i / max(n - 1, 1)  # 0..pi, left to right
            px = cx + rr * math.cos(a)
            py = cy - rr * math.sin(a) * 0.85
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col)
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(200, 200, 200))

def ill_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 20, 45))
    for i in range(14):
        px = x + w * (0.05 + 0.06 * i)
        py = y + h * (0.15 + (i % 4) * 0.12)
        d.ellipse([px, py, px + 3, py + 3], fill=(255, 255, 255))
    # city
    for i, bh in enumerate([0.3, 0.45, 0.35, 0.55, 0.4]):
        bx = x + w * (0.05 + i * 0.19)
        d.rectangle([bx, y + h * (1 - bh), bx + w * 0.15, y + h], fill=(25, 40, 70))
    d.ellipse([x + w * 0.68, y + h * 0.25, x + w * 0.82, y + h * 0.45], fill=(255, 180, 40))
    for i in range(3):
        d.line([(x + w * (0.2 + i * 0.2), y + h * 0.3), (x + w * (0.35 + i * 0.2), y + h * 0.45)], fill=(255, 200, 80), width=2)

def ill_sub(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(180, 210, 225))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(20, 70, 110))
    d.ellipse([x + w * 0.1, y + h * 0.35, x + w * 0.85, y + h * 0.65], fill=(40, 40, 40))
    d.rectangle([x + w * 0.42, y + h * 0.2, x + w * 0.55, y + h * 0.4], fill=(40, 40, 40))
    d.polygon([(x + w * 0.85, y + h * 0.5), (x + w * 0.97, y + h * 0.35), (x + w * 0.97, y + h * 0.65)], fill=(40, 40, 40))

def ill_building(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 230, 235))
    d.polygon([(x + w * 0.15, y + h * 0.45), (x + w * 0.5, y + h * 0.15), (x + w * 0.85, y + h * 0.45)], fill=(180, 180, 170))
    d.rectangle([x + w * 0.2, y + h * 0.45, x + w * 0.8, y + h * 0.9], fill=(235, 230, 215))
    for i in range(5):
        d.rectangle([x + w * (0.25 + i * 0.11), y + h * 0.55, x + w * (0.32 + i * 0.11), y + h * 0.85], fill=(120, 120, 110))

def ill_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(230, 225, 210))
    d.rectangle([x + w * 0.15, y + h * 0.3, x + w * 0.85, y + h * 0.85], fill=(200, 190, 170))
    d.polygon([(x + w * 0.1, y + h * 0.3), (x + w * 0.5, y + h * 0.08), (x + w * 0.9, y + h * 0.3)], fill=(170, 160, 140))
    for i in range(4):
        d.rectangle([x + w * (0.2 + i * 0.17), y + h * 0.35, x + w * (0.27 + i * 0.17), y + h * 0.85], fill=(240, 235, 220))

def ill_bowl(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 235, 215))
    d.ellipse([x + w * 0.2, y + h * 0.45, x + w * 0.8, y + h * 0.85], fill=(150, 100, 60))
    d.ellipse([x + w * 0.22, y + h * 0.45, x + w * 0.78, y + h * 0.6], fill=(220, 190, 140))
    for i in range(5):
        d.line([(x + w * (0.3 + i * 0.1), y + h * 0.25), (x + w * (0.35 + i * 0.08), y + h * 0.45)], fill=(200, 170, 90), width=3)

def ill_clinic(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(225, 235, 240))
    d.rectangle([x + w * 0.15, y + h * 0.3, x + w * 0.85, y + h * 0.85], fill=(255, 255, 255))
    d.rectangle([x + w * 0.45, y + h * 0.38, x + w * 0.55, y + h * 0.72], fill=RED)
    d.rectangle([x + w * 0.32, y + h * 0.5, x + w * 0.68, y + h * 0.6], fill=RED)

def ill_skater(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 220, 240))
    d.ellipse([x + w * 0.1, y + h * 0.75, x + w * 0.9, y + h * 0.92], fill=(255, 255, 255))
    d.line([(x + w * 0.5, y + h * 0.2), (x + w * 0.45, y + h * 0.55)], fill=NAVY, width=6)
    d.line([(x + w * 0.45, y + h * 0.55), (x + w * 0.25, y + h * 0.8)], fill=NAVY, width=5)
    d.line([(x + w * 0.45, y + h * 0.55), (x + w * 0.7, y + h * 0.75)], fill=NAVY, width=5)
    d.ellipse([x + w * 0.45, y + h * 0.12, x + w * 0.57, y + h * 0.26], fill=(220, 180, 140))

def ill_flags(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 240, 235))
    cols = [(0, 120, 60), (255, 255, 255), (200, 30, 30), (0, 80, 160)]
    for i, c in enumerate(cols):
        fx = x + w * (0.08 + i * 0.23)
        d.rectangle([fx, y + h * 0.15, fx + w * 0.18, y + h * 0.55], fill=c)
        d.line([(fx + w * 0.09, y + h * 0.15), (fx + w * 0.09, y + h * 0.9)], fill=(80, 80, 80), width=3)

def ill_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(150, 190, 120))
    d.polygon([(x, y + h * 0.6), (x + w * 0.4, y + h * 0.3), (x + w, y + h * 0.55), (x + w, y + h), (x, y + h)], fill=(110, 140, 80))
    d.rectangle([x + w * 0.6, y + h * 0.45, x + w * 0.85, y + h * 0.7], fill=(60, 50, 40))
    for i in range(3):
        d.ellipse([x + w * (0.15 + i * 0.2), y + h * 0.55, x + w * (0.23 + i * 0.2), y + h * 0.68], fill=(255, 180, 40))

def ill_lock(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 50, 70))
    d.arc([x + w * 0.32, y + h * 0.18, x + w * 0.68, y + h * 0.6], 180, 360, fill=GOLD, width=6)
    d.rounded_rectangle([x + w * 0.28, y + h * 0.45, x + w * 0.72, y + h * 0.85], radius=6, fill=GOLD)
    d.ellipse([x + w * 0.45, y + h * 0.55, x + w * 0.55, y + h * 0.65], fill=(40, 50, 70))

def ill_gavel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 200))
    # sound block
    d.rectangle([x + w * 0.3, y + h * 0.72, x + w * 0.7, y + h * 0.84], fill=(150, 110, 60))
    # handle, diagonal
    d.line([(x + w * 0.5, y + h * 0.42), (x + w * 0.68, y + h * 0.72)], fill=(90, 60, 30), width=7)
    # head, horizontal bar
    d.rectangle([x + w * 0.18, y + h * 0.28, x + w * 0.62, y + h * 0.46], fill=(120, 80, 40))

def ill_generic(d, x, y, w, h, color=NAVY2):
    d.rectangle([x, y, x + w, y + h], fill=color)
    d.ellipse([x + w * 0.35, y + h * 0.2, x + w * 0.65, y + h * 0.6], fill=(255, 255, 255))
    d.rectangle([x + w * 0.2, y + h * 0.65, x + w * 0.8, y + h * 0.72], fill=(255, 255, 255))
    d.rectangle([x + w * 0.3, y + h * 0.78, x + w * 0.7, y + h * 0.84], fill=(255, 255, 255))

ILL = {"ship": ill_ship, "chart": ill_chart, "parliament": ill_parliament, "drones": ill_drones,
       "sub": ill_sub, "building": ill_building, "court": ill_court, "bowl": ill_bowl,
       "clinic": ill_clinic, "skater": ill_skater, "flags": ill_flags, "mine": ill_mine,
       "lock": ill_lock, "gavel": ill_gavel}

CONF_COLOR = {"OFFICIAL": GREEN, "CONFIRMED": GREEN, "REPORTED": (150, 90, 0), "ON RECORD": (90, 60, 140), "CLAIM": RED}

def draw_card(d, x, y, w, h, s, hero=False):
    d.rectangle([x, y, x + w, y + h], outline=LGREY, width=1, fill=(255, 255, 255))
    ih = 88 if hero else 62
    ILL.get(s.get("ill", "generic"), ill_generic)(d, x + 1, y + 1, w - 2, ih)
    # number circle
    d.ellipse([x + 6, y + 6, x + 28, y + 28], fill=NAVY, outline=(255, 255, 255), width=2)
    fnum = font("sans_b", 13)
    num = str(s["n"])
    d.text((x + 17 - d.textlength(num, font=fnum) / 2, y + 10), num, font=fnum, fill=(255, 255, 255))
    # stat chip top-right in illustration
    if s.get("stat"):
        badge(d, x + w - 8 - (d.textlength(s["stat"], font=font("sans_b", 10)) + 10), y + 8, s["stat"], RED)
    ty = y + ih + 5
    # kicker
    d.text((x + 6, ty), s["kicker"], font=font("sans_b", 9 if hero else 8), fill=RED)
    if s.get("conf"):
        c = CONF_COLOR.get(s["conf"], GREY)
        badge(d, x + w - 8 - (d.textlength(s["conf"], font=font("sans_b", 8)) + 10), ty - 1, s["conf"], c, size=8)
    ty += 13 if hero else 12
    ty = text_block(d, x + 6, ty, s["headline"], font("serif_b", 20 if hero else 14), w - 12, leading=21 if hero else 15, max_lines=3 if hero else 3)
    ty += 2
    ty = text_block(d, x + 6, ty, s["detail"], font("sans", 11 if hero else 10), w - 12, leading=13 if hero else 12, max_lines=3)
    if hero and s.get("why"):
        ty += 2
        ty = text_block(d, x + 6, ty, "Why it matters: " + s["why"], font("sans_i", 10), w - 12, leading=12, max_lines=2)
    ty += 2
    d.text((x + 6, y + h - 13), s["source"], font=font("sans", 8), fill=GREY)

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 10
    CW = W - 2 * M
    # top bar
    d.rectangle([0, 0, W, 22], fill=NAVY)
    d.text((M, 5), "THE DAY'S NEWS, WORLDWIDE", font=font("sans_b", 11), fill=(255, 255, 255))
    right = f"{DATA['total_stories']} STORIES  •  {DATA['regions']} REGIONS  •  {DATA['fields']} FIELDS  •  EVERY ONE FROM SATURDAY 28 NOVEMBER 2026"
    d.text((W - M - d.textlength(right, font=font("sans_b", 10)), 6), right, font=font("sans_b", 10), fill=GOLD)
    # masthead
    title = "Saturday 28 November 2026"
    tf = font("serif_b", 64)
    d.text(((W - d.textlength(title, font=tf)) / 2, 26), title, font=tf, fill=INK)
    sub = DATA["subhead"]
    sf = font("serif_i", 17)
    d.text(((W - d.textlength(sub, font=sf)) / 2, 98), sub, font=sf, fill=DARKRED)
    d.line([(M, 122), (W - M, 122)], fill=INK, width=2)
    # region pills
    px = M
    for label, count, col in DATA["region_pills"]:
        px = pill(d, px, 128, f"{label} {count}", col)
    # timeline
    d.rectangle([M, 154, W - M, 176], fill=NAVY)
    d.text((M + 6, 159), "SATURDAY IN UTC", font=font("sans_b", 10), fill=GOLD)
    tx = M + 110
    for t, ev in DATA["timeline"]:
        s = f"{t}  {ev}"
        d.text((tx, 160), s, font=font("sans", 10), fill=(255, 255, 255))
        tx += d.textlength(s, font=font("sans", 10)) + 22
    y = 182
    heroes = [s for s in DATA["stories"] if s["n"] <= 3]
    mids = [s for s in DATA["stories"] if 4 <= s["n"] <= 13]
    # hero row + numbers sidebar
    hero_h = 208
    side_w = 208
    hero_w = (CW - side_w - 3 * 8) // 3
    hx = M
    for s in heroes:
        draw_card(d, hx, y, hero_w, hero_h, s, hero=True)
        hx += hero_w + 8
    # numbers sidebar
    sx = hx
    d.rectangle([sx, y, sx + side_w, y + hero_h], fill=NAVY)
    d.text((sx + 10, y + 8), "THE DAY IN NUMBERS", font=font("sans_b", 12), fill=GOLD)
    ny = y + 28
    for big, lab in DATA["numbers"]:
        d.text((sx + 10, ny), big, font=font("sans_b", 21), fill=(255, 255, 255))
        ny += 23
        d.text((sx + 10, ny), lab, font=font("sans", 9), fill=(200, 210, 220))
        ny += 13
    y += hero_h + 8
    # mid rows: 5 + 5
    mid_w = (CW - 4 * 8) // 5
    mid_h = 168
    for row in (mids[:5], mids[5:]):
        mx = M
        for s in row:
            draw_card(d, mx, y, mid_w, mid_h, s)
            mx += mid_w + 8
        y += mid_h + 8
    # bottom: ALSO list + map
    by = y
    bh = 1024 - by - 62
    # also list
    d.text((M, by), f"ALSO ON SATURDAY 28 NOVEMBER:  {len(DATA['also'])} MORE STORIES, BY REGION", font=font("sans_b", 11), fill=INK)
    d.line([(M, by + 16), (M + 760, by + 16)], fill=INK, width=1)
    cols = 3
    per_col = (len(DATA["also"]) + cols - 1) // cols
    for ci in range(cols):
        chunk = DATA["also"][ci * per_col:(ci + 1) * per_col]
        cx = M + ci * 258
        cy = by + 22
        for item in chunk:
            n = item["n"]
            d.text((cx, cy), f"{n}", font=font("sans_b", 10), fill=RED)
            text_block(d, cx + 22, cy, item["text"], font("sans", 10), 230, leading=12, max_lines=2)
            cy += 26
    # map box
    mx = M + 772
    mw = W - M - mx
    d.rectangle([mx, by, mx + mw, by + bh - 6], outline=LGREY, fill=(240, 238, 225))
    d.text((mx + 8, by + 6), "WHERE IT HAPPENED", font=font("sans_b", 11), fill=INK)
    d.text((mx + 8, by + 22), "pins = pictured stories", font=font("sans", 9), fill=GREY)
    # crude world map: continents as blobs
    map_y, map_h = by + 42, bh - 80
    # North America
    d.ellipse([mx + 8, map_y + 10, mx + 70, map_y + 55], fill=(210, 200, 170))
    # South America
    d.ellipse([mx + 45, map_y + 60, mx + 85, map_y + 115], fill=(210, 200, 170))
    # Europe
    d.ellipse([mx + 95, map_y + 8, mx + 135, map_y + 40], fill=(210, 200, 170))
    # Africa
    d.ellipse([mx + 95, map_y + 45, mx + 140, map_y + 95], fill=(210, 200, 170))
    # Asia
    d.ellipse([mx + 140, map_y + 5, mx + 205, map_y + 60], fill=(210, 200, 170))
    # Oceania
    d.ellipse([mx + 175, map_y + 85, mx + 205, map_y + 105], fill=(210, 200, 170))
    pins = [(28, 22, "8"), (40, 50, "13"), (112, 22, "6"), (118, 65, "7"), (165, 30, "2"), (138, 40, "10"), (195, 98, "3")]
    for px_, py_, lab in pins:
        d.ellipse([mx + px_ - 7, map_y + py_ - 7, mx + px_ + 7, map_y + py_ + 7], fill=RED, outline=(255, 255, 255), width=1)
        d.text((mx + px_ - 3, map_y + py_ - 5), lab, font=font("sans_b", 8), fill=(255, 255, 255))
    d.text((mx + 8, by + bh - 32), "pins = stories 1–13; colours = regions", font=font("sans", 9), fill=GREY)
    y = by + bh
    # footer
    fy = y + 4
    d.rectangle([M, fy, W - M, fy + 26], outline=RED, width=1, fill=(255, 240, 240))
    d.text((M + 6, fy + 3), "DATE CHECK", font=font("sans_b", 10), fill=(255, 255, 255))
    # red label bg
    d.rectangle([M, fy, M + 78, fy + 26], fill=RED)
    d.text((M + 6, fy + 3), "DATE CHECK", font=font("sans_b", 10), fill=(255, 255, 255))
    d.text((M + 86, fy + 4), DATA["date_check"], font=font("sans", 10), fill=INK)
    fy += 30
    d.text((M, fy), "HOW SURE:  OFFICIAL an authority's own word or count   •   REPORTED carried by named outlets   •   ON RECORD a named person said it   •   CLAIM one side's word, unverified",
           font=font("sans", 9), fill=GREY)
    fy += 14
    d.text((M, fy), DATA["sources_line"], font=font("sans", 8), fill=GREY)
    out = os.path.join(BASE, "entry.png")
    img.save(out, optimize=True)
    print(out, os.path.getsize(out), img.size)

if __name__ == "__main__":
    main()
