#!/usr/bin/env python3
"""Render 'The World in One Day' front page for Saturday 5 December 2026 (1024x1024) with PIL.

Stories are the day's world news as reported on 5 December 2026 (each happened
or was first reported that day, any time zone):
- US F-16 down near the Strait of Hormuz; pilot rescued by a drone boat
- Ex-NSA John Bolton sentenced to six months over classified material
- Deadly riots in Indonesia's Papua region (dozens killed, thousands displaced)
- Russian strike on a Kyiv shopping mall kills four, injures at least seven
- Three sentenced to life in Hong Kong over the murder of model Abby Choi
- Blast at Russia's Sarov nuclear-weapons centre kills five
- EU sends nearly EUR 1.8bn to bolster Ukraine's air defences
- Also: M6.4 quake off Fiji; Gonzalez returns to Venezuela; Gaza floods kill a child
"""
import math
from PIL import Image, ImageDraw, ImageFont

W = 1024
PAPER = (246, 241, 230)
INK = (22, 24, 29)
WHITE = (255, 253, 246)
RED = (193, 39, 45)
GOLD = (224, 165, 31)
TEAL = (14, 90, 77)
NAVY = (32, 80, 158)
LEAD_BG = (226, 238, 232)
PANEL_BG = (255, 253, 246)
GRAY = (44, 48, 56)
MUTED = (68, 64, 58)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(draw, text, path, start, max_w):
    size = start
    while size > 10 and draw.textlength(text, font=font(path, size)) > max_w:
        size -= 2
    return font(path, size)


def star_points(cx, cy, r_out, r_in, n=5, rot=-90):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


img = Image.new("RGB", (W, W), PAPER)
d = ImageDraw.Draw(img)

d.rectangle([5, 5, W - 6, W - 6], outline=INK, width=6)
d.rectangle([17, 17, W - 18, W - 18], outline=INK, width=1)

X0, X1 = 36, W - 36
CW = X1 - X0

kf = font(SANS_B, 19)
d.text((X0, 30), "ALL THE NEWS OF ONE DAY - ON ONE PAGE", font=kf, fill=MUTED)
right = "FRONT PAGE - No. 5"
d.text((X1 - d.textlength(right, font=kf), 30), right, font=kf, fill=MUTED)

mf = fit_font(d, "THE WORLD IN ONE DAY", SERIF_B, 92, CW)
tw = d.textlength("THE WORLD IN ONE DAY", font=mf)
d.text(((W - tw) / 2, 56), "THE WORLD IN ONE DAY", font=mf, fill=INK)

d.line([X0, 158, X1, 158], fill=INK, width=2)
d.line([X0, 164, X1, 164], fill=INK, width=7)

d.rectangle([X0, 182, X1, 248], fill=INK)
dt = "SATURDAY - 5 DECEMBER 2026"
df = fit_font(d, dt, SANS_B, 46, CW - 60)
tw = d.textlength(dt, font=df)
d.text(((W - tw) / 2, 192), dt, font=df, fill=(253, 252, 248))

# ---- lead: F-16 down near Hormuz ----
LY0, LY1 = 264, 500
d.rectangle([X0, LY0, X1, LY1], fill=LEAD_BG, outline=TEAL, width=3)
tx = X0 + 22
# jet glyph: gold star + simple jet silhouette drawn from polygons
jx, jy = 856, (LY0 + LY1) // 2
d.polygon(star_points(jx, jy - 58, 26, 10), fill=GOLD, outline=INK)
d.polygon([(jx - 78, jy + 18), (jx + 10, jy - 6), (jx + 78, jy + 2),
           (jx + 10, jy + 12), (jx - 78, jy + 30)], fill=NAVY)
d.polygon([(jx - 30, jy + 14), (jx - 58, jy + 46), (jx - 18, jy + 30)], fill=NAVY)
d.polygon([(jx + 34, jy + 4), (jx + 62, jy + 30), (jx + 30, jy + 16)], fill=NAVY)
tmax = jx - 108 - tx

tag = "LEAD STORY - STRAIT OF HORMUZ"
tf = font(SANS_B, 19)
tag_w = d.textlength(tag, font=tf) + 24
d.rectangle([tx, LY0 + 18, tx + tag_w, LY0 + 48], fill=RED)
d.text((tx + 12, LY0 + 23), tag, font=tf, fill=WHITE)

hf = font(SANS_B, 46)
y = LY0 + 60
for line in wrap(d, "F-16 DOWN NEAR HORMUZ", hf, tmax):
    d.text((tx, y), line, font=hf, fill=INK)
    y += 52
sf = font(SANS, 23)
y += 4
for line in wrap(d, "A US fighter jet goes down near the Strait of Hormuz. "
                     "A drone boat pulls the pilot from the sea alive.",
                sf, tmax):
    d.text((tx, y), line, font=sf, fill=(35, 39, 46))
    y += 30

# ---- six panels, 2 columns x 3 rows ----
panels = [
    ("WASHINGTON", RED, "BOLTON JAILED",
     "Former national security adviser John Bolton is jailed for six "
     "months over classified material."),
    ("PAPUA, INDONESIA", TEAL, "RIOTS KILL DOZENS",
     "Days of rioting in the Papua region leave dozens dead and thousands "
     "of people displaced."),
    ("KYIV", NAVY, "MALL STRIKE KILLS FOUR",
     "A Russian strike on a Kyiv shopping mall kills four people and "
     "injures at least seven, officials say."),
    ("HONG KONG", (75, 46, 131), "LIFE FOR CHOI MURDER",
     "Three men are sentenced to life in prison over the murder of "
     "model Abby Choi."),
    ("SAROV, RUSSIA", (120, 72, 20), "BLAST AT NUCLEAR CENTRE",
     "An explosion at Russia's main nuclear-weapons research centre "
     "kills five workers."),
    ("BRUSSELS", TEAL, "EU ARMS UKRAINE",
     "The EU sends nearly \u20ac1.8 billion to bolster Ukraine's "
     "air defences."),
]
PW = (CW - 16) // 2
PH = 138
PY0 = 516
for i, (kicker, color, head, body) in enumerate(panels):
    col, row = i % 2, i // 2
    px0 = X0 + col * (PW + 16)
    py0 = PY0 + row * (PH + 14)
    px1, py1 = px0 + PW, py0 + PH
    d.rectangle([px0, py0, px1, py1], fill=PANEL_BG, outline=INK, width=2)
    d.rectangle([px0, py0, px1, py0 + 30], fill=color)
    kf2 = font(SANS_B, 16)
    d.text((px0 + 10, py0 + 6), kicker, font=kf2, fill=WHITE)
    hf2 = font(SANS_B, 27)
    d.text((px0 + 10, py0 + 38), head, font=hf2, fill=INK)
    bf = font(SANS, 19)
    yy = py0 + 72
    for line in wrap(d, body, bf, PW - 20):
        d.text((px0 + 10, yy), line, font=bf, fill=GRAY)
        yy += 24

# ---- footer strip ----
FY0 = PY0 + 3 * PH + 2 * 14 + 14
d.rectangle([X0, FY0, X1, FY0 + 44], fill=INK)
ff = font(SANS_B, 18)
foot = ("ALSO: M6.4 quake off Fiji  \u00b7  Gonz\u00e1lez returns to Venezuela  "
        "\u00b7  Gaza floods kill a child")
fw = d.textlength(foot, font=ff)
d.text(((W - fw) / 2, FY0 + 11), foot, font=ff, fill=(253, 252, 248))

img.save("entry.png", format="PNG")
print("saved entry.png", img.size)
