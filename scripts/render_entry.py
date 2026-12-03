#!/usr/bin/env python3
"""Render entry.png for ni30-atlas-01 (variant C) — Global Intelligence Atlas.

Composites the programmatic base map (assets/map_base.png), the generated
editorial illustrations (assets/, no text inside them) and ALL text rendered
here with Pillow, so typography is exact and typo-free.

Layout (1024x1024, dark navy atlas):
  header + 4-number stat strip | world map hero with numbered pins |
  8 panels (2 rows x 4) | ALSO / DATE CHECK / HOW SURE footer.

Pin coordinates are real city lat/lon, projected with the same
equirectangular mapping as render_map.py (lon -180..180, lat 78..-58).

Run: python3 scripts/render_entry.py   (writes entry.png at repo root)
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
OUT = ROOT / "entry.png"

W, H = 1024, 1024
MAP_X, MAP_Y, MAP_W, MAP_H = 16, 144, 992, 384
LAT_MAX, LAT_MIN = 78.0, -58.0

# Palette
BG = (10, 25, 41)
NAVY_BAND = (20, 48, 74)
CREAM = (245, 238, 220)
CARD = (245, 238, 220)
INK = (16, 35, 58)
BODY = (51, 70, 92)
MUTED = (185, 199, 214)
MUTED_DARK = (110, 124, 140)
GOLD = (212, 175, 105)
GOLD_BRIGHT = (233, 197, 122)
RED = (198, 60, 48)
RED_DARK = (176, 58, 48)
GREEN = (46, 125, 87)
AMBER = (176, 124, 30)
SLATE = (90, 110, 140)
PILL_BG = (10, 25, 41)

SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines. Raises if a word is too wide."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if draw.textlength(word, font=fnt) > width:
                raise ValueError(f"word too wide for {width}px: {word!r}")
            cur = word
    if cur:
        lines.append(cur)
    return lines


def center_crop(im, tw, th):
    """Center-crop image to target aspect, then resize to (tw, th)."""
    w, h = im.size
    target = tw / th
    if w / h > target:
        nw = int(h * target)
        x0 = (w - nw) // 2
        im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / target)
        y0 = (h - nh) // 2
        im = im.crop((0, y0, w, y0 + nh))
    return im.resize((tw, th), Image.LANCZOS)


def pin_xy(lon, lat):
    x = MAP_X + (lon + 180.0) / 360.0 * MAP_W
    y = MAP_Y + (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * MAP_H
    return x, y


def star_points(cx, cy, r_out, r_in, n=5):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def pill(draw, x, y, text, fnt, fg=CREAM, bg=PILL_BG, pad_x=6, pad_y=3,
         anchor="left"):
    """Text pill; anchor left/center/right at x. Returns (x0, y0, x1, y1)."""
    tw = draw.textlength(text, font=fnt)
    th = fnt.size
    if anchor == "left":
        x0 = x
    elif anchor == "center":
        x0 = x - tw / 2 - pad_x
    else:  # right
        x0 = x - tw - 2 * pad_x
    y0 = y
    x1 = x0 + tw + 2 * pad_x
    y1 = y0 + th + 2 * pad_y
    draw.rounded_rectangle([x0, y0, x1, y1], radius=4, fill=bg)
    draw.text((x0 + pad_x, y0 + pad_y), text, font=fnt, fill=fg)
    return (x0, y0, x1, y1)


def draw_pin(draw, x, y, num, r=7):
    draw.ellipse([x - r - 2, y - r - 2, x + r + 2, y + r + 2],
                 fill=(255, 255, 255))
    draw.ellipse([x - r, y - r, x + r, y + r], fill=RED)
    fnt = font(SANS_B, 10)
    tw = draw.textlength(str(num), font=fnt)
    draw.text((x - tw / 2, y - 7), str(num), font=fnt, fill=(255, 255, 255))


# ---------------------------------------------------------------- panels
# visual: ("img", filename) or ("band", big_value, sub_label)
PANELS = [
    dict(num=1, kicker="1 · RIYADH — MIDDLE EAST",
         headline="Houthi missile debris hits office tower; 4 hurt",
         context="Debris from an intercepted cruise missile fell on an Olaya "
                 "tower at 01:59, hurting 4. The second Riyadh tower hit in "
                 "9 days.",
         source="SOURCE: REUTERS", badge="CONFIRMED", badge_bg=GREEN,
         visual=("img", "media-generation-riyadh-0-8e5f749f-5386-44bb-a102-5e0625f19ed4.png")),
    dict(num=2, kicker="2 · KYIV + KHARKIV — UKRAINE",
         headline="24 killed across Ukraine in a day of strikes",
         context="Wed 2 Dec strikes killed 24: Kyiv 10, Kharkiv bus station "
                 "6, Zaporizhzhia 4. Opera and German embassy hit; Kharkiv "
                 "mourns today.",
         source="SOURCE: UKRAINE INTERIOR MIN.", badge="CONFIRMED",
         badge_bg=GREEN,
         visual=("img", "media-generation-kyiv-0-6a3b7ed6-fd0d-4de4-86ef-d1cb42369e7d.png")),
    dict(num=3, kicker="3 · BEIJING — EAST ASIA",
         headline="Kim heads home by armoured train",
         context="Kim left Beijing after the first state visit to China by a "
                 "North Korean leader in 44 years — since Kim Il Sung, 1982.",
         source="SOURCE: REUTERS · KCNA", badge="CONFIRMED", badge_bg=GREEN,
         visual=("img", "media-generation-train-0-62c18c1d-1446-4ab6-bb05-207bf929af36.png")),
    dict(num=4, kicker="4 · MOSCOW — RUSSIA",
         headline="Five hours with Putin, no breakthrough",
         context="Five hours in the Kremlin on Tue night, no compromise on "
                 "Ukraine. “Compromises have not yet been found” — Ushakov.",
         source="SOURCE: BBC · REUTERS", badge="CONFIRMED", badge_bg=GREEN,
         visual=("band", "5 HRS", "IN THE KREMLIN")),
    dict(num=5, kicker="5 · WASHINGTON — U.S.",
         headline="Epstein files bill passes Senate, goes to Trump",
         context="Senate passed it by voice vote Wed 2 Dec; the House voted "
                 "419–4. Victims and states could sue the DOJ for the files.",
         source="SOURCE: AP · SENATE.GOV", badge="CONFIRMED", badge_bg=GREEN,
         visual=("band", "419–4", "HOUSE VOTE 1 DEC")),
    dict(num=6, kicker="6 · GAZA — MIDDLE EAST",
         headline="Winter storm floods 20,000+ tents",
         context="Wed 2 Dec: heavy rain swamped camps and wards, including "
                 "Nasser Hospital’s emergency unit; drains lie wrecked by "
                 "strikes.",
         source="SOURCE: REUTERS", badge="REPORTED", badge_bg=AMBER,
         visual=("img", "media-generation-gaza-0-658cc56d-dd35-48a5-9d15-3efa6e3f7ddc.png")),
    dict(num=7, kicker="7 · BERLIN — EUROPE",
         headline="Germany plans €6.7bn space defence package",
         context="Reported Wed 2 Dec: a package aiming for “war-fighting "
                 "readiness” in space by 2029, before parliament by year’s "
                 "end.",
         source="SOURCE: REUTERS", badge="REPORTED", badge_bg=AMBER,
         visual=("band", "€6.7BN", "SPACE DEFENCE")),
    dict(num=8, kicker="8 · SPACE — TONIGHT",
         headline="Europa Clipper flies by Earth tonight",
         context="NASA’s largest spacecraft slingshots past ~3,200 km up, "
                 "west of Africa, for a gravity boost to Jupiter — arrival "
                 "April 2030.",
         source="SOURCE: NASA", badge="DUE — SCHEDULED", badge_bg=SLATE,
         visual=("band", "20:14 UTC", "TONIGHT · WEST OF AFRICA")),
]

# (lon, lat) of every pinned place; Kharkiv shares pin 2 as a small dot.
PINS = [
    (1, 46.68, 24.71),    # Riyadh
    (2, 30.52, 50.45),    # Kyiv
    (3, 116.41, 39.90),   # Beijing
    (4, 37.62, 55.76),    # Moscow
    (5, -77.04, 38.91),   # Washington
    (6, 34.47, 31.50),    # Gaza
    (7, 13.40, 52.52),    # Berlin
]
KHARKIV = (36.23, 49.99)
CLIPPER = (-25.0, 8.0)  # Atlantic, west of Africa (flyby point, not a place)


def render():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- header
    f_kick = font(SANS_B, 12)
    f_date = font(SANS_B, 13)
    d.text((16, 12), "G L O B A L   I N T E L L I G E N C E   A T L A S",
           font=f_kick, fill=GOLD)
    date_txt = "THURSDAY 3 DECEMBER 2026"
    d.text((W - 16 - d.textlength(date_txt, font=f_date), 12), date_txt,
           font=f_date, fill=CREAM)
    d.text((16, 28), "THE WORLD AT A GLANCE",
           font=font(SERIF_B, 44), fill=CREAM)
    d.text((16, 78),
           "Eight stories from one day — mapped, dated and sourced. "
           "Every pin on the map is a panel below.",
           font=font(SANS, 12), fill=MUTED)
    d.line([(16, 92), (W - 16, 92)], fill=GOLD, width=2)

    # ---- stat strip: big number above, two label lines below
    stats = [
        ("24", "KILLED ACROSS UKRAINE",
         "KYIV 10 · KHARKIV 6 · ZAPORIZHZHIA 4"),
        ("4", "HURT IN RIYADH — 01:59",
         "DEBRIS OF AN INTERCEPTED HOUTHI MISSILE"),
        ("44 YRS", "SINCE THE LAST N. KOREAN",
         "STATE VISIT TO CHINA — 1982"),
        ("20:14 UTC", "EUROPA CLIPPER FLIES BY EARTH",
         "TONIGHT — ~3,200 KM UP"),
    ]
    f_stat_n = font(SANS_B, 20)
    f_stat_l = font(SANS_B, 9)
    for i, (num, line1, line2) in enumerate(stats):
        cx = 16 + i * 250
        d.text((cx, 96), num, font=f_stat_n, fill=GOLD_BRIGHT)
        for j, ln in enumerate((line1, line2)):
            if d.textlength(ln, font=f_stat_l) > 242:
                raise ValueError(f"stat label too wide: {ln!r}")
            d.text((cx, 119 + j * 11), ln, font=f_stat_l, fill=MUTED)
        if i < 3:
            d.line([(cx + 242, 98), (cx + 242, 136)], fill=(38, 62, 88),
                   width=1)

    # ---- map
    base = Image.open(ASSETS / "map_base.png").convert("RGB")
    img.paste(base, (MAP_X, MAP_Y))
    d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W - 1, MAP_Y + MAP_H - 1],
                outline=GOLD, width=1)
    f_cap = font(SANS_B, 11)
    pill(d, MAP_X + 12, MAP_Y + 10,
         "WHERE IT HAPPENED — PIN NUMBERS MATCH THE PANELS BELOW", f_cap)

    # Clipper callout box (South Pacific, mostly empty ocean)
    bx0, by0, bx1, by1 = MAP_X + 16, MAP_Y + 300, MAP_X + 312, MAP_Y + 368
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=6,
                        fill=(10, 25, 41), outline=GOLD, width=1)
    d.text((bx0 + 12, by0 + 8), "TONIGHT · 20:14 UTC",
           font=font(SANS_B, 12), fill=GOLD_BRIGHT)
    d.text((bx0 + 12, by0 + 26), "EUROPA CLIPPER FLIES BY EARTH",
           font=font(SANS_B, 11), fill=CREAM)
    d.text((bx0 + 12, by0 + 44), "~3,200 km up, west of Africa — see panel 8",
           font=font(SANS, 10), fill=MUTED)

    # pins
    for num, lon, lat in PINS:
        x, y = pin_xy(lon, lat)
        draw_pin(d, x, y, num)
    # Kharkiv: small unnumbered dot sharing pin 2
    kx, ky = pin_xy(*KHARKIV)
    d.ellipse([kx - 5, ky - 5, kx + 5, ky + 5], fill=(255, 255, 255))
    d.ellipse([kx - 4, ky - 4, kx + 4, ky + 4], fill=RED)
    # Clipper: gold star in the Atlantic
    sx, sy = pin_xy(*CLIPPER)
    d.polygon(star_points(sx, sy, 12, 5), fill=GOLD_BRIGHT,
              outline=(255, 255, 255))
    # dashed leader from callout box to the star
    x0, y0, x1, y1 = bx1 - 4, by0 + 6, sx - 10, sy + 8
    steps = 16
    for i in range(steps):
        if i % 2 == 0:
            ax = x0 + (x1 - x0) * i / steps
            ay = y0 + (y1 - y0) * i / steps
            bx = x0 + (x1 - x0) * (i + 1) / steps
            by = y0 + (y1 - y0) * (i + 1) / steps
            d.line([(ax, ay), (bx, by)], fill=GOLD_BRIGHT, width=1)

    # city labels (pills; anchor chosen so none overlaps a pin or another pill)
    f_lab = font(SANS_B, 10)
    f_lab_s = font(SANS_B, 8)
    kx2, ky2 = pin_xy(30.52, 50.45)      # Kyiv (pill below the pin)
    pill(d, kx2 - 5, ky2 + 12, "KYIV", f_lab, anchor="center")
    pill(d, kx + 8, ky + 8, "KHARKIV", f_lab_s)
    mx, my = pin_xy(37.62, 55.76)        # Moscow
    pill(d, mx + 12, my - 4, "MOSCOW", f_lab)
    bx_, by_ = pin_xy(13.40, 52.52)      # Berlin
    pill(d, bx_ - 14, by_ - 4, "BERLIN", f_lab, anchor="right")
    bjx, bjy = pin_xy(116.41, 39.90)     # Beijing
    pill(d, bjx + 12, bjy - 4, "BEIJING", f_lab)
    wx, wy = pin_xy(-77.04, 38.91)       # Washington
    pill(d, wx - 12, wy - 4, "WASHINGTON", f_lab, anchor="right")
    gx, gy = pin_xy(34.47, 31.50)        # Gaza
    pill(d, gx - 12, gy - 13, "GAZA", f_lab, anchor="right")
    rx, ry = pin_xy(46.68, 24.71)        # Riyadh
    pill(d, rx + 12, ry - 4, "RIYADH", f_lab)
    pill(d, sx - 14, sy - 4, "CLIPPER · 20:14 UTC", f_lab, anchor="right")

    # ---- panels
    f_kick_p = font(SANS_B, 10)
    f_head = font(SANS_B, 13)
    f_ctx = font(SANS, 10)
    f_src = font(SANS, 9)
    f_badge = font(SANS_B, 8)
    f_band_n = font(SANS_B, 26)
    f_band_s = font(SANS_B, 9)
    pw, ph, gap = 242, 176, 8
    for idx, p in enumerate(PANELS):
        px = 16 + (idx % 4) * (pw + gap)
        py = 532 + (idx // 4) * (ph + gap)
        d.rounded_rectangle([px, py, px + pw, py + ph], radius=6, fill=CARD)
        # visual strip (54px) clipped to the card's top corners
        strip = Image.new("RGB", (pw, 54))
        sd = ImageDraw.Draw(strip)
        kind = p["visual"][0]
        if kind == "img":
            ill = Image.open(ASSETS / p["visual"][1]).convert("RGB")
            strip.paste(center_crop(ill, pw, 54), (0, 0))
        else:
            sd.rectangle([0, 0, pw, 54], fill=NAVY_BAND)
            _, big, sub = p["visual"]
            bw = sd.textlength(big, font=f_band_n)
            sw = sd.textlength(sub, font=f_band_s)
            sd.text(((pw - bw) / 2, 4), big, font=f_band_n,
                    fill=GOLD_BRIGHT)
            sd.text(((pw - sw) / 2, 36), sub, font=f_band_s, fill=MUTED)
        mask = Image.new("L", (pw, 54), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle([0, 0, pw, 54 + 6], radius=6, fill=255)
        img.paste(strip, (px, py), mask)
        # number chip overlapping the strip's top-left corner
        cx, cy = px + 15, py + 15
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=RED,
                  outline=(255, 255, 255), width=2)
        nw = d.textlength(str(p["num"]), font=font(SANS_B, 11))
        d.text((cx - nw / 2, cy - 8), str(p["num"]),
               font=font(SANS_B, 11), fill=(255, 255, 255))
        # text block
        tx = px + 12
        tw = pw - 24
        ty = py + 62
        d.text((tx, ty), p["kicker"], font=f_kick_p, fill=RED_DARK)
        hl = wrap(d, p["headline"], f_head, tw)
        if len(hl) > 3:
            raise ValueError(f"headline overflows panel {p['num']}: {hl}")
        hy = ty + 15
        for ln in hl:
            d.text((tx, hy), ln, font=f_head, fill=INK)
            hy += 15
        cl = wrap(d, p["context"], f_ctx, tw)
        if len(cl) > 3:
            raise ValueError(f"context overflows panel {p['num']}: {cl}")
        cy2 = hy + 3
        for ln in cl:
            d.text((tx, cy2), ln, font=f_ctx, fill=BODY)
            cy2 += 13
        # source line pinned to the card bottom
        sy3 = py + ph - 14
        if cy2 > sy3 - 2:
            raise ValueError(f"text collides with source line, panel {p['num']}")
        d.text((tx, sy3), p["source"], font=f_src, fill=MUTED_DARK)
        bw = d.textlength(p["badge"], font=f_badge) + 10
        if d.textlength(p["source"], font=f_src) + bw + 8 > tw:
            raise ValueError(
                f"source line collides with badge, panel {p['num']}")
        bx3 = px + pw - 12 - bw
        d.rounded_rectangle([bx3, sy3 - 1, bx3 + bw, sy3 + 11], radius=3,
                            fill=p["badge_bg"])
        d.text((bx3 + 5, sy3 + 1), p["badge"], font=f_badge,
               fill=(255, 255, 255))

    # ---- footer
    f_foot = font(SANS, 10)
    f_foot_b = font(SANS_B, 10)
    fy = 900
    d.text((16, fy), "ALSO —", font=f_foot_b, fill=GOLD)
    also = ("ABU DHABI: U.S.-mediated Russia–Ukraine talks end with no "
            "breakthrough (2 Dec) · UN: Israel likely committed war crimes "
            "in Lebanon (report 1 Dec) · U.S. freezes immigration cases "
            "from 19 nations (2 Dec) · Israel demolishes six West Bank "
            "settler outposts (2 Dec) · Nobel Peace Prize chief denied a "
            "new term (2 Dec)")
    lines = wrap(d, also, f_foot, W - 16 - 62)
    ly = fy
    for ln in lines:
        d.text((62, ly), ln, font=f_foot, fill=MUTED)
        ly += 14
    fy = ly + 4
    d.text((16, fy), "DATE CHECK —", font=f_foot_b, fill=GOLD)
    dc = ("NOT 3 DECEMBER NEWS: Warren Buffett died 1 Dec · Michael Caine "
          "died 1 Dec · Mauritania boat disaster, 224 dead, 1 Dec · "
          "Nigeria bandit attack 30 Nov–1 Dec")
    lines = wrap(d, dc, f_foot, W - 16 - 92)
    ly = fy
    for ln in lines:
        d.text((92, ly), ln, font=f_foot, fill=MUTED)
        ly += 14
    fy = ly + 4
    d.text((16, fy), "HOW SURE —", font=f_foot_b, fill=GOLD)
    hs = ("OFFICIAL: the authority’s own word · CONFIRMED: 2+ major "
          "outlets · REPORTED: one outlet · DUE: scheduled, not yet "
          "happened. Scenes are drawn illustrations, not photographs. "
          "Sources: Reuters, AP, BBC, NBC, NASA, UN OHCHR, Senate.gov.")
    lines = wrap(d, hs, f_foot, W - 16 - 82)
    ly = fy
    for ln in lines:
        d.text((82, ly), ln, font=f_foot, fill=MUTED)
        ly += 14
    if ly > H - 8:
        raise ValueError(f"footer overflows: ends at y={ly}")

    img.save(OUT, optimize=True)
    print(f"wrote {OUT} {W}x{H}")


if __name__ == "__main__":
    sys.exit(render())
