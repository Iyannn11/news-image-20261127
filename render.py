"""News 27 R1 renderer: builds entry.png (1024x1024) for news-image-20261127.

Layout: navy header band, 2 hero panels (Zelenskyy / China stocks), a
4x7 grid of the remaining 28 stories, one slim timeline strip with 5
verified UTC times. 30 stories total, all first reported Fri 27 Nov 2026.
Run: python3 render.py  (writes entry.png next to this file).
"""

import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
F_BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
F_REG = FONT_DIR + "DejaVuSans.ttf"

NAVY = (15, 42, 74)
NAVY_DARK = (11, 31, 58)
AMBER = (255, 193, 37)
BG = (247, 245, 240)
WHITE = (255, 255, 255)
INK = (24, 28, 34)
GREY = (110, 116, 124)
LIGHT_LINE = (214, 210, 202)

CAT_COLORS = {
    "WORLD": (176, 58, 46),
    "BUSINESS": (30, 132, 73),
    "TECH": (36, 113, 163),
    "SCIENCE": (125, 60, 152),
    "SPORTS": (202, 111, 30),
    "CULTURE": (169, 50, 107),
}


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


def draw_hero_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(11, 31, 58))
    rnd = random.Random(27)
    for _ in range(60):
        sx = x + rnd.randint(6, w - 6)
        sy = y + rnd.randint(6, h - 130)
        r = rnd.choice([1, 1, 2])
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(220, 228, 240))
    # city skyline silhouettes
    base = y + h - 118
    bx = x
    while bx < x + w - 20:
        bw = rnd.randint(26, 58)
        bh = rnd.randint(34, 96)
        d.rectangle([bx, base - bh, bx + bw, base], fill=(20, 48, 84))
        for wy in range(base - bh + 8, base - 6, 14):
            for wx in range(bx + 5, bx + bw - 4, 12):
                if rnd.random() < 0.5:
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 193, 37))
        bx += bw + 4
    # missile streaks
    for (sx, sy, ex, ey) in [
        (x + 40, y + 30, x + 190, y + 120),
        (x + 300, y + 18, x + 420, y + 96),
        (x + 180, y + 60, x + 330, y + 150),
    ]:
        d.line([sx, sy, ex, ey], fill=(255, 120, 40), width=5)
        d.line([sx, sy, ex, ey], fill=(255, 220, 120), width=2)
        d.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=(255, 180, 60))
    # dark caption band
    d.rectangle([x, y + h - 118, x + w, y + h], fill=(8, 22, 42))


def draw_hero_markets(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 245, 233))
    # rising bars (kept inside the panel: base is y+hh-130, tallest bar 70)
    base = y + h - 130
    bars = [20, 32, 28, 45, 55, 62, 70]
    bw = 46
    gap = 14
    bx = x + 28
    for i, bh in enumerate(bars):
        col = (30, 132, 73) if i < len(bars) - 1 else (22, 160, 90)
        d.rectangle([bx, base - bh, bx + bw, base], fill=col)
        bx += bw + gap
    # trend line
    pts = []
    bx = x + 28 + bw // 2
    for bh in bars:
        pts.append((bx, base - bh - 12))
        bx += bw + gap
    d.line(pts, fill=(21, 90, 52), width=4)
    for p in pts:
        d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=(21, 90, 52))
    # Shanghai tower silhouette, right side (short, stays inside the panel)
    tx = x + w - 92
    d.polygon([(tx, base), (tx + 18, base - 60), (tx + 36, base - 60),
               (tx + 54, base)], fill=(21, 90, 52))
    d.rectangle([tx + 25, base - 72, tx + 29, base - 60], fill=(21, 90, 52))
    d.ellipse([tx + 20, base - 78, tx + 34, base - 64], fill=(21, 90, 52))
    # dark caption band
    d.rectangle([x, y + h - 118, x + w, y + h], fill=(16, 66, 40))


HEROES = [
    {
        "cat": "WORLD",
        "art": draw_hero_kyiv,
        "head": "ZELENSKYY WARNS OF NEW MASS STRIKE",
        "sub": "Trump presses Putin to pull back as Kyiv is hit overnight; seven wounded.",
    },
    {
        "cat": "BUSINESS",
        "art": draw_hero_markets,
        "head": "CHINA STOCKS SURGE ON STATE SUPPORT",
        "sub": "Shanghai +3%, STAR 50 +12% as Beijing vows fresh policies to steady markets.",
    },
]

# (category, headline, summary) — 28 grid stories, in display order.
GRID = [
    ("WORLD", "NZ hung parliament", "Coalition falls one seat short; centrist kingmaker to decide the government."),
    ("WORLD", "AFP hacked, platform offline", "News agency shuts its Forum site after a cyberattack began at 00:30 GMT."),
    ("WORLD", "Hasina sets 16 Dec return", "Death-sentenced ex-PM says she will fly back to Dhaka from Delhi."),
    ("WORLD", "Argentina bans money printing", "Congress bars the central bank from funding government spending."),
    ("WORLD", "Erdogan ratifies Mecca pact", "Turkey completes ratification of the joint defence agreement."),
    ("WORLD", "Seoul returns six N. Koreans", "Six rescued fishermen repatriated by sea; a seventh chose to stay."),
    ("WORLD", "Vox nears Spanish power", "Far right poised to enter national government as election kingmaker."),
    ("WORLD", "Australia sanctions Iranians", "Two alleged agents sanctioned over antisemitic attacks on home soil."),
    ("WORLD", "US delays Europe troop review", "Force-posture review slips past its provisional 1 December deadline."),
    ("BUSINESS", "China factory profits +20.1%", "October industrial profits jump; AI demand doubles chip earnings."),
    ("BUSINESS", "SpaceX shares jump 7.47%", "Musk pledges a share to every US child each year; price climbs."),
    ("BUSINESS", "AirAsia delays staff pay", "Salaries pushed to month-end to March as cash runs thin; jobs cut."),
    ("BUSINESS", "China property, second wave", "Developers risk defaulting again; Vanke seeks a 3-year extension."),
    ("BUSINESS", "French inflation cools to 2.9%", "November CPI beats forecasts; services inflation eases to 2.3%."),
    ("BUSINESS", "Black Friday goes AI", "Adobe tips $12.9bn online; AI to influence $75.8bn of Cyber Week sales."),
    ("BUSINESS", "Amazon strikes in 20+ nations", "'Make Amazon Pay' walkouts hit warehouses on Black Friday."),
    ("TECH", "SpaceX in $44bn chip debt deal", "Apollo-led financing buys Nvidia Vera Rubin processors for compute."),
    ("TECH", "Android share hits record low", "74% globally as iOS climbs to 21% and HarmonyOS gains in China."),
    ("SCIENCE", "Sick ants self-medicate", "Infected wood ants eat bitter peroxide food; a taste gene switches on."),
    ("SCIENCE", "Mucus plugs speed COPD fall", "Plugs mediate 40% of the link between airway damage and lung decline."),
    ("SCIENCE", "Why the heart can't heal", "Beating heart cells trade away division; halting beats restores it."),
    ("SCIENCE", "Canopy Atlas maps forests", "3,458 LiDAR surveys unite into a 3D atlas of 56 countries' woods."),
    ("SPORTS", "Texas Tech beats TCU 48-27", "Red Raiders reach the Big 12 title game against No. 2 Utah."),
    ("SPORTS", "Man City owners 'must sell'", "Premier League rivals demand a sale over the club's charges."),
    ("CULTURE", "Bollywood's big Friday clash", "Yeh Prem Mol Liya vs Gunmaster G9 open head to head in cinemas."),
    ("CULTURE", "Samay Raina's 1M members", "Comedian becomes the first YouTuber ever to pass 1m channel members."),
    ("CULTURE", "Court: make your own film", "Top court refuses urgent hearing on the Ramayana epic challenge."),
    ("CULTURE", "Netflix unveils JonBenet drama", "Melissa McCarthy and Clive Owen star in the true-crime series."),
]

TIMELINE = [
    ("00:11", "Argentina money ban"),
    ("01:41", "NZ coalition short"),
    ("02:14", "Zelenskyy warning"),
    ("04:20", "SpaceX shares +7.47%"),
    ("04:58", "Netflix JonBenet drama"),
]


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- header band ----
    d.rectangle([0, 0, W, 84], fill=NAVY)
    d.rectangle([0, 84, W, 88], fill=AMBER)
    f_title = font(F_BOLD, 40)
    f_date = font(F_BOLD, 17)
    f_sub = font(F_REG, 13)
    d.text((14, 14), "THE WORLD IN ONE DAY", font=f_title, fill=WHITE)
    d.text((14, 60), "FRIDAY 27 NOVEMBER 2026  ·  30 STORIES, ALL FIRST REPORTED TODAY",
           font=f_sub, fill=(190, 205, 222))
    d.text((W - 14 - d.textlength("30 STORIES", font=f_date), 16),
           "30 STORIES", font=f_date, fill=AMBER)

    # ---- hero panels ----
    hx, hy, hw, hh = 12, 96, 494, 234
    f_hero_head = font(F_BOLD, 23)
    f_hero_sub = font(F_REG, 13)
    f_hero_cat = font(F_BOLD, 12)
    for i, hero in enumerate(HEROES):
        x = hx + i * (hw + 12)
        hero["art"](d, x, hy, hw, hh)
        d.rectangle([x, hy, x + hw, hy + 26], fill=CAT_COLORS[hero["cat"]])
        d.text((x + 10, hy + 5), hero["cat"], font=f_hero_cat, fill=WHITE)
        head_lines = wrap(d, hero["head"], f_hero_head, hw - 24)
        ty = hy + hh - 112
        for line in head_lines:
            d.text((x + 12, ty), line, font=f_hero_head, fill=WHITE)
            ty += 27
        sub_lines = wrap(d, hero["sub"], f_hero_sub, hw - 24)
        for line in sub_lines:
            d.text((x + 12, ty), line, font=f_hero_sub, fill=(205, 214, 226))
            ty += 17

    # ---- story grid ----
    gx, gy = 12, 342
    col_w, row_h, gap = 242, 84, 10
    f_cat = font(F_BOLD, 10)
    f_head = font(F_BOLD, 13)
    f_sum = font(F_REG, 11)
    f_num = font(F_BOLD, 10)
    for idx, (cat, head, summ) in enumerate(GRID):
        r, c = divmod(idx, 4)
        x = gx + c * (col_w + gap)
        y = gy + r * (row_h + 3)
        d.rectangle([x, y, x + col_w, y + row_h], fill=WHITE,
                    outline=LIGHT_LINE, width=1)
        d.rectangle([x, y, x + 6, y + row_h], fill=CAT_COLORS[cat])
        d.text((x + 14, y + 6), cat, font=f_cat, fill=CAT_COLORS[cat])
        num = f"{idx + 3:02d}"
        d.text((x + col_w - 8 - d.textlength(num, font=f_num), y + 6),
               num, font=f_num, fill=GREY)
        head_lines = wrap(d, head, f_head, col_w - 26)[:2]
        ty = y + 22
        for line in head_lines:
            d.text((x + 14, ty), line, font=f_head, fill=INK)
            ty += 16
        sum_lines = wrap(d, summ, f_sum, col_w - 26)[:2]
        for line in sum_lines:
            d.text((x + 14, ty), line, font=f_sum, fill=(74, 80, 90))
            ty += 14

    # ---- timeline strip ----
    ty0 = 954
    d.rectangle([0, ty0, W, H], fill=NAVY_DARK)
    f_tl_lab = font(F_BOLD, 13)
    f_tl_time = font(F_BOLD, 13)
    f_tl_txt = font(F_REG, 13)
    d.text((14, ty0 + 12), "TIMELINE", font=f_tl_lab, fill=AMBER)
    d.text((14, ty0 + 34), "FRIDAY 27 NOV · UTC", font=f_tl_txt, fill=(170, 185, 202))
    # fixed slots so the last item never runs past the right edge
    slot_w = (W - 190) // len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        tx = 190 + i * slot_w
        d.text((tx, ty0 + 12), t, font=f_tl_time, fill=AMBER)
        while d.textlength(txt, font=f_tl_txt) > slot_w - 8 and len(txt) > 4:
            txt = txt[:-1]
        d.text((tx, ty0 + 34), txt, font=f_tl_txt, fill=WHITE)

    img.save("entry.png")
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
