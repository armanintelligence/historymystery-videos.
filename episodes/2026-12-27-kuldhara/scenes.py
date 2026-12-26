"""Episode: Kuldhara. Did a whole desert village really empty in one night?
Visuals: one real photo of the ruins (Suryansh Singh (DarkUnix), CC BY-SA 4.0, no people in it),
plus a drawn map zoom to Jaisalmer, a memorial-stone inscription date, a town plan counting buildings,
a moonlit village whose lamps go out, a map of villages going dark, a population chart,
a dry-well cross-section, a quake-damaged stone house and a "which theory?" board.
See photos/2026-12-27-kuldhara/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

SAND = (196, 150, 92)
SAND_D = (120, 88, 52)
STONE = (186, 140, 84)
STONE_D = (128, 92, 54)
NIGHT = (10, 14, 30)
LAMP = (255, 190, 110)
RED = (255, 80, 70)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-27-kuldhara')
P_VIL = os.path.join(PH, 'village.jpg')
JAIS = (70.912, 26.915)
KULD = (70.797, 26.811)


def fit_font(d, s, maxw, start=150):
    size = start
    while size > 40:
        f = font('InterDisplay-Black.otf', size)
        if d.textlength(s, font=f) <= maxw:
            return f
        size -= 6
    return font('InterDisplay-Black.otf', 40)


def shadow_text(d, xy, s, f, fill, a=1.0):
    if a <= 0:
        return
    x, y = xy
    for dx, dy in ((4, 4), (-2, 3), (3, -2), (0, 6)):
        d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, int(210 * a)), anchor='mm')
    d.text((x, y), s, font=f, fill=fill + (int(255 * a),), anchor='mm')


def box(d, y0, y1, a=1.0):
    d.rounded_rectangle([50, y0, W - 50, y1], radius=30, fill=(0, 0, 0, int(140 * a)))


def house(d, x, base, w, h, fill=STONE, a=255, lamp=0.0):
    """Flat-roofed stone house of the Thar desert, front view."""
    d.rectangle([x, base - h, x + w, base], fill=fill + (a,))
    d.rectangle([x - 6, base - h - 10, x + w + 6, base - h], fill=STONE_D + (a,))
    dw = w * 0.22
    d.rectangle([x + w / 2 - dw / 2, base - h * 0.55, x + w / 2 + dw / 2, base], fill=(40, 28, 20, a))
    if lamp > 0:
        d.rectangle([x + w * 0.12, base - h * 0.75, x + w * 0.28, base - h * 0.55], fill=LAMP + (int(a * lamp),))


# ---------- S1: hook (real photo of the ruins) ----------
def s1(t):
    img = photo(P_VIL, t, 4.5, zoom=(1.25, 1.6), pan=(0.42, 0.62, 0.5, 0.6), dim=0.95)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.3:
        box(d, 480, 900)
        shadow_text(d, (W / 2, 600), 'A WHOLE VILLAGE', fit_font(d, 'A WHOLE VILLAGE', 960, 150), WHITE)
        shadow_text(d, (W / 2, 780), 'GONE IN 1 NIGHT?', fit_font(d, 'GONE IN 1 NIGHT?', 960, 150), AMBER)
    else:
        a = ramp(t, 2.3, 2.45)
        sc = 1 + 0.25 * (1 - ease(ramp(t, 2.3, 2.6)))
        box(d, 500, 880, a)
        shadow_text(d, (W / 2, 620), '84 VILLAGES', fit_font(d, '84 VILLAGES', 940, int(150 * sc)), WHITE, a)
        shadow_text(d, (W / 2, 770), 'EMPTY', fit_font(d, 'EMPTY', 940, int(170 * sc)), AMBER, a)
    top_label(img, 'UNEXPLAINED FILES #33')
    return img

CAPS1 = [(0, 4.5, 'Legend says this whole village emptied in one night.',
          ['whole', 'village', 'one', 'night.'])]


# ---------- S2: map zoom to Kuldhara ----------
def s2(t):
    k = ease(ramp(t, 0.0, 3.4))
    s = math.exp(lerp(math.log(32), math.log(2600), k))
    lon0 = lerp(78.5, KULD[0] + 0.03, ease(ramp(t, 0.0, 2.0)))
    lat0 = lerp(22.5, KULD[1] + 0.03, ease(ramp(t, 0.0, 2.0)))
    cam = Cam(lon0, lat0, s)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    sa = ramp(t, 1.8, 3.0)
    if sa > 0:
        d.rectangle([0, 0, W, H], fill=SAND_D + (int(110 * sa),))
        rng = np.random.default_rng(3)
        for j in range(40):
            y = rng.uniform(450, 1150) + 30 * math.sin(t + j)
            x = rng.uniform(-100, W)
            d.arc([x, y, x + 260, y + 70], 200, 340, fill=SAND + (int(120 * sa),), width=4)
    for (lon, lat), lab, col, al in ((JAIS, 'JAISALMER', WHITE, ramp(t, 1.6, 1.9)), (KULD, 'KULDHARA', AMBER, ramp(t, 2.4, 2.7))):
        x, y = cam.xy(lon, lat); x, y = float(x), float(y)
        if col == AMBER:
            arr = to_arr(img); glow(arr, x, y, 50, AMBER, 0.6); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
            rr = 16 + 6 * math.sin(t * 8)
        else:
            rr = 10
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (240,))
        if al > 0:
            shadow_text(d, (x + (150 if col == WHITE else 0), y + (0 if col == WHITE else 70)), lab, F_LABEL, col, al)
    shadow_text(d, (W / 2, 300), 'INDIA', fit_font(d, 'INDIA', 960, 130), WHITE, ramp(t, 0.1, 0.4) * (1 - ramp(t, 1.6, 1.9)))
    shadow_text(d, (W / 2, 300), 'THAR DESERT', fit_font(d, 'THAR DESERT', 960, 130), WHITE, ramp(t, 1.9, 2.2))
    top_label(img, 'RAJASTHAN, INDIA')
    return img

CAPS2 = [(0, 4.5, 'This is Kuldhara, in the Thar Desert, near Jaisalmer.', ['Kuldhara,', 'Thar', 'Jaisalmer.'])]


# ---------- S3: inscription date (drawn memorial stone, no figures) ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1000, W, 1220], fill=SAND_D)
    # the stone slab rises into view
    k = ease(ramp(t, 0.0, 1.0))
    top = lerp(1000, 520, k)
    d.rounded_rectangle([360, top, 720, 1040], radius=40, fill=(150, 130, 108))
    d.rounded_rectangle([380, top + 20, 700, 1020], radius=34, outline=(110, 94, 78), width=6)
    # rows of carved "script" marks, revealed one by one
    rng = np.random.default_rng(5)
    rows = int(10 * ramp(t, 0.8, 2.4))
    for r in range(rows):
        y = top + 60 + r * 42
        x = 410
        while x < 660:
            w_ = rng.uniform(14, 34)
            d.line([x, y, x + w_, y], fill=(90, 74, 60), width=6)
            d.line([x + w_ * 0.5, y, x + w_ * 0.5, y + 14], fill=(90, 74, 60), width=4)
            x += w_ + 10
    yr = int(lerp(1000, 1235, ease(ramp(t, 0.4, 2.4))))
    shadow_text(d, (W / 2, 300), f'{yr} AD', fit_font(d, '1235 AD', 900, 170), AMBER)
    shadow_text(d, (W / 2, 420), 'OLDEST DATED INSCRIPTIONS', F_LABEL, WHITE, ramp(t, 2.4, 2.7))
    a = ramp(t, 3.2, 3.5)
    shadow_text(d, (W / 2, 1120), 'PALIWAL FARMING FAMILIES', F_LABEL, CYAN, a)
    top_label(img, 'MEMORIAL STONES · DRAWN')
    return img

CAPS3 = [(0, 5.0, 'Inscriptions show Paliwal families here by 1235.', ['Paliwal', '1235.'])]


# ---------- S4: town plan, 410 buildings ----------
def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    x0, y0, x1, y1 = 90, 470, 990, 1150
    d.rectangle([x0, y0, x1, y1], fill=(70, 54, 36))
    # three long main streets and cross lanes
    k = ramp(t, 0.0, 2.6)
    cells = []
    for row in range(15):
        for col in range(28):
            cells.append((row, col))
    order = np.random.default_rng(9).permutation(len(cells))
    n = int(410 * ease(k))
    shown = set(order[:n].tolist())
    cw = (x1 - x0) / 28; ch = (y1 - y0) / 15
    for i, (row, col) in enumerate(cells):
        if row in (4, 10) or col in (9, 19):
            continue  # streets
        if i in shown:
            x = x0 + col * cw; y = y0 + row * ch
            sh = 150 + (i * 37) % 50
            d.rectangle([x + 3, y + 3, x + cw - 3, y + ch - 3], fill=(sh, int(sh * 0.76), int(sh * 0.48)))
    cnt = min(410, int(410 * ease(k) * 1.0))
    shadow_text(d, (W / 2, 290), f'{cnt}', fit_font(d, '410', 900, 220), AMBER)
    shadow_text(d, (W / 2, 400), 'BUILDINGS IN RUINS', F_LABEL, WHITE, ramp(t, 0.5, 0.8))
    a = ramp(t, 3.0, 3.3)
    if a > 0:
        d.line([x0, y1 + 30, x1, y1 + 30], fill=CYAN + (int(255 * a),), width=4)
        shadow_text(d, (W / 2, y1 + 65), 'ABOUT 861 × 261 M · SCHEMATIC', F_SMALL, CYAN, a)
    top_label(img, 'THE VILLAGE PLAN')
    return img

CAPS4 = [(0, 5.0, 'Today, the ruins of 410 buildings still stand in the sand.', ['410', 'buildings'])]


# ---------- S5: the legend, one moonlit night ----------
def s5(t):
    img = Image.new('RGB', (W, H), NIGHT)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.8, ymax=900)
    arr = to_arr(img); glow(arr, 800, 520, 160, (230, 230, 255), 0.35); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([740, 460, 860, 580], fill=(240, 236, 220))
    d.polygon([(0, 1000), (300, 940), (650, 980), (1080, 930), (1080, 1220), (0, 1220)], fill=(46, 38, 40))
    houses = [(60, 150, 150), (240, 130, 120), (400, 170, 160), (600, 140, 130), (770, 160, 150), (960, 110, 120)]
    for i, (x, w_, h_) in enumerate(houses):
        out = ramp(t, 1.4 + i * 0.45, 1.6 + i * 0.45)
        house(d, x, 1010 + (i % 2) * 20, w_, h_, fill=(70, 58, 56), lamp=1 - out)
    a = ramp(t, 0.2, 0.5)
    box(d, 220, 420, a)
    shadow_text(d, (W / 2, 280), 'THE LEGEND', F_LABEL, CYAN, a)
    shadow_text(d, (W / 2, 360), 'ONE NIGHT · ~1825', fit_font(d, 'ONE NIGHT · ~1825', 900, 100), WHITE, a)
    top_label(img, 'AS THE STORY GOES')
    return img

CAPS5 = [(0, 5.5, "Legend blames a cruel minister's taxes, around 1825.", ['cruel', 'minister', 'taxes,', '1825.'])]


# ---------- S6: 84 villages go dark + the curse ----------
def s6(t):
    cam = Cam(70.80, 26.80, 2200)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    rng = np.random.default_rng(84)
    pts = [(rng.uniform(80, 1000), rng.uniform(470, 1160)) for _ in range(84)]
    order = np.argsort([p[0] + 0.3 * p[1] for p in pts])
    n_off = int(84 * ease(ramp(t, 0.4, 3.0)))
    off = set(order[:n_off].tolist())
    for i, (x, y) in enumerate(pts):
        if i in off:
            d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=GREY + (160,), width=3)
        else:
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=LAMP + (240,))
    shadow_text(d, (W / 2, 290), f'{84 - n_off} OF 84 LIT', fit_font(d, '84 OF 84 LIT', 900, 120), AMBER)
    a = ramp(t, 3.2, 3.5)
    if a > 0:
        d.rounded_rectangle([140, 700, 940, 900], radius=26, fill=(0, 0, 0, int(200 * a)))
        shadow_text(d, (W / 2, 765), 'AND A CURSE:', F_LABEL, RED, a)
        shadow_text(d, (W / 2, 835), 'NEVER RETURN', fit_font(d, 'NEVER RETURN', 740, 90), WHITE, a)
    shadow_text(d, (W / 2, 1185), 'SCHEMATIC · VILLAGE POSITIONS ILLUSTRATIVE', F_SMALL, GREY)
    top_label(img, 'AROUND JAISALMER')
    return img

CAPS6 = [(0, 5.0, '84 villages, empty by morning, under a curse.', ['84', 'morning,', 'curse.'])]


# ---------- S7: the records ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    base = 1120
    d.line([140, base, 940, base], fill=GREY + (220,), width=4)
    h1 = 560 * ease(ramp(t, 0.2, 1.4))
    d.rectangle([220, base - h1, 460, base], fill=AMBER)
    n1 = int(800 * ease(ramp(t, 0.2, 1.4)))
    shadow_text(d, (340, base - h1 - 50), f'~{n1}', F_MED, AMBER)
    shadow_text(d, (340, base + 45), '1815', F_LABEL, WHITE)
    a2 = ramp(t, 2.6, 2.9)
    if a2 > 0:
        h2 = 560 * 37 / 800 * ease(ramp(t, 2.6, 3.4))
        d.rectangle([620, base - h2, 860, base], fill=CYAN + (int(255 * a2),))
        shadow_text(d, (740, base - h2 - 50), str(int(37 * ease(ramp(t, 2.6, 3.4)))), F_MED, CYAN, a2)
        shadow_text(d, (740, base + 45), '1890', F_LABEL, WHITE, a2)
    shadow_text(d, (W / 2, 290), 'THE RECORDS', fit_font(d, 'THE RECORDS', 900, 140), WHITE)
    shadow_text(d, (W / 2, 400), 'PEOPLE LIVING IN KULDHARA', F_LABEL, GREY, ramp(t, 0.4, 0.7))
    a3 = ramp(t, 4.0, 4.3)
    shadow_text(d, (W / 2, 1200), 'NOT ONE NIGHT?', F_LABEL, RED, a3)
    top_label(img, 'WHAT HISTORIANS FOUND')
    return img

CAPS7 = [(0, 5.5, 'But records show about 800 people in 1815, and 37 in 1890.', ['800', '1815,', '37', '1890.'])]


# ---------- S8: the wells dried up ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    surf = 560
    d.rectangle([0, surf, W, 1200], fill=SAND_D)
    for i in range(5):
        d.line([0, surf + 120 * i + 60, W, surf + 120 * i + 80], fill=(140, 104, 64), width=3)
    # sun heat at top
    arr = to_arr(img); glow(arr, 540, 330, 220, (255, 170, 80), 0.35 * (0.8 + 0.2 * math.sin(t * 3))); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    lvl = lerp(700, 1130, ease(ramp(t, 0.3, 2.8)))
    d.rectangle([0, lvl, W, 1200], fill=(30, 80, 130, 200))
    d.line([0, lvl, W, lvl], fill=CYAN + (230,), width=4)
    wells = [160, 360, 560, 760, 940]
    for i, wx in enumerate(wells):
        bot = 980 if i != 2 else 1180  # one deep step-well still reaches water
        d.rectangle([wx - 22, surf, wx + 22, bot], fill=(30, 22, 18))
        d.rectangle([wx - 34, surf - 30, wx + 34, surf], fill=STONE)
        if bot < lvl and t > 2.2:
            q = ramp(t, 2.2 + i * 0.15, 2.4 + i * 0.15)
            d.line([wx - 30, bot - 80, wx + 30, bot - 20], fill=RED + (int(255 * q),), width=12)
            d.line([wx + 30, bot - 80, wx - 30, bot - 20], fill=RED + (int(255 * q),), width=12)
    shadow_text(d, (W / 2, 260), 'WELLS RUN DRY', fit_font(d, 'WELLS RUN DRY', 940, 130), WHITE)
    a = ramp(t, 3.4, 3.7)
    if a > 0:
        d.rounded_rectangle([180, 380, 900, 480], radius=24, fill=(0, 0, 0, int(180 * a)))
        shadow_text(d, (W / 2, 430), 'BUT TAXES STAY HIGH', F_LABEL, AMBER, a)
    top_label(img, 'THEORY 1 · WATER AND TAX')
    return img

CAPS8 = [(0, 5.5, 'Theory one: the wells dried up, but taxes stayed high.', ['wells', 'dried', 'taxes'])]


# ---------- S9: earthquake damage ----------
def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    base = 1050
    shake = 14 * math.sin(t * 40) * (ramp(t, 0.6, 0.8) - ramp(t, 2.4, 2.8))
    d.rectangle([0, base, W, 1220], fill=SAND_D)
    # fault crack
    fk = ease(ramp(t, 0.6, 1.8))
    pts = [(lerp(80, 1000, i / 12), base + 20 + 60 * (i / 12) + (18 if i % 2 else -10)) for i in range(int(13 * fk))]
    if len(pts) > 1:
        d.line(pts, fill=(20, 14, 10), width=10)
    # dry-stone house built of stacked blocks, no mortar
    fall = ease(ramp(t, 1.6, 3.0))
    for row in range(8):
        for col in range(7):
            x = 260 + col * 80 + (40 if row % 2 else 0) + shake
            y = base - 60 - row * 52
            if x > 780:
                continue
            drop = 0
            if row >= 5 and col in (2, 3, 4):
                drop = fall * (base - 60 - y) * 0.95
            sh = 170 + ((row * 5 + col * 7) % 4) * 10
            d.rectangle([x, y + drop, x + 76, y + 48 + drop], fill=(sh, int(sh * 0.75), int(sh * 0.47)))
    # roof beam (log) and lintel falling
    by = base - 60 - 8 * 52 + fall * 340
    ang = fall * 0.35
    cx = 540 + shake
    dx = 300 * math.cos(ang); dy = 300 * math.sin(ang)
    d.line([cx - dx, by - dy, cx + dx, by + dy], fill=(110, 76, 44), width=26)
    a = ramp(t, 0.2, 0.5)
    shadow_text(d, (W / 2, 260), 'EARTHQUAKE?', fit_font(d, 'EARTHQUAKE?', 940, 150), WHITE, a)
    shadow_text(d, (W / 2, 370), '2017 GEOLOGY STUDY', F_LABEL, CYAN, a)
    a2 = ramp(t, 3.4, 3.7)
    if a2 > 0:
        d.rounded_rectangle([120, 1110, 960, 1190], radius=20, fill=(0, 0, 0, int(170 * a2)))
    shadow_text(d, (W / 2, 1150), 'FALLEN ROOFS · LINTELS · PILLARS', F_SMALL, AMBER, a2)
    top_label(img, 'THEORY 2 · THE GROUND MOVED')
    return img

CAPS9 = [(0, 5.5, 'Theory two: a 2017 study saw quake damage everywhere.', ['2017', 'quake', 'everywhere.'])]


# ---------- S10: which theory? ----------
def s10(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    cards = [('THE LEGEND', 'ONE NIGHT, A CURSE', RED), ('DROUGHT + TAX', 'A SLOW EXODUS', AMBER), ('EARTHQUAKE', 'THE GROUND MOVED', CYAN)]
    for i, (h, s_, col) in enumerate(cards):
        q = ramp(t, 0.2 + i * 0.6, 0.5 + i * 0.6)
        if q <= 0:
            continue
        y = 500 + i * 200
        x_off = (1 - ease(q)) * 300
        d.rounded_rectangle([110 + x_off, y, 970 + x_off, y + 170], radius=26, fill=(20, 28, 44, int(255 * q)), outline=col + (int(255 * q),), width=6)
        shadow_text(d, (W / 2 + x_off, y + 60), h, F_MED, col, q)
        shadow_text(d, (W / 2 + x_off, y + 125), s_, F_SMALL, WHITE, q)
    shadow_text(d, (W / 2, 300), 'WHICH ONE?', fit_font(d, 'WHICH ONE?', 960, 160), WHITE)
    a3 = ramp(t, 2.8, 3.1)
    if a3 > 0:
        d.rounded_rectangle([200, 1110, 880, 1210], radius=24, outline=RED + (int(255 * a3),), width=8)
        shadow_text(d, (W / 2, 1160), 'STILL DEBATED', fit_font(d, 'STILL DEBATED', 620, 80), RED, a3)
    top_label(img, 'THE REAL MYSTERY')
    return img

CAPS10 = [(0, 5.0, 'Legend, drought, or earthquake? Historians still disagree.', ['Legend,', 'drought,', 'earthquake?'])]


# ---------- S11: loop back to the ruins ----------
def s11(t):
    img = photo(P_VIL, t, 10.0, zoom=(1.6, 1.15), pan=(0.5, 0.6, 0.42, 0.55), dim=0.82 + 0.06 * math.sin(t * 1.5))
    d = ImageDraw.Draw(img, 'RGBA')
    a1 = ramp(t, 0.2, 0.5) * (1 - ramp(t, 3.4, 3.7))
    box(d, 240, 520, max(a1, ramp(t, 3.7, 4.0)))
    shadow_text(d, (W / 2, 330), 'GONE IN', fit_font(d, 'GONE IN', 940, 140), WHITE, a1)
    shadow_text(d, (W / 2, 450), 'ONE NIGHT?', F_MED, AMBER, a1)
    a2 = ramp(t, 3.7, 4.0)
    shadow_text(d, (W / 2, 330), 'OR SLOWLY,', fit_font(d, 'OR SLOWLY,', 940, 140), WHITE, a2)
    shadow_text(d, (W / 2, 450), 'OVER DECADES?', F_MED, AMBER, a2)
    top_label(img, 'REAL PHOTO · KULDHARA TODAY')
    return img

CAPS11 = [(0, 10.0, 'So did Kuldhara really empty in one night?', ['Kuldhara', 'one', 'night?'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 4.5, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 5.5, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 5.5, CAPS7),
    ('s08', s8, 5.5, CAPS8),
    ('s09', s9, 5.0, CAPS9),
    ('s10', s10, 4.5, CAPS10),
    ('s11', s11, 9.0, CAPS11),
]

SPOKEN = {
    'This is Kuldhara, in the Thar Desert, near Jaisalmer.': 'This is Kool-dah-ra, in the Tar Desert, near Jay-sal-meer.',
    'Inscriptions show Paliwal families here by 1235.': 'Inscriptions show Paali-waal families here by twelve thirty-five.',
    'Today, the ruins of 410 buildings still stand in the sand.': 'Today, the ruins of four hundred and ten buildings still stand in the sand.',
    "Legend blames a cruel minister's taxes, around 1825.": "Legend blames a cruel minister's taxes, around eighteen twenty-five.",
    '84 villages, empty by morning, under a curse.': 'Eighty-four villages, empty by morning, under a curse.',
    'But records show about 800 people in 1815, and 37 in 1890.': 'But records show about eight hundred people in eighteen fifteen, and thirty-seven in eighteen ninety.',
    'Theory two: a 2017 study saw quake damage everywhere.': 'Theory two: a twenty seventeen study saw quake damage everywhere.',
    'So did Kuldhara really empty in one night?': 'So did Kool-dah-ra really empty in one night?',
}
OUTRO = 'One night, or slowly? Tell me in the comments, and follow for a new mystery every day.'


def SFX(tr, G):
    tr.wind([(0, 0.45), (G('s02', 0), 0.3), (G('s03', 0), 0.35), (G('s05', 0), 0.55), (G('s06', 0), 0.4),
             (G('s07', 0), 0.25), (G('s08', 0), 0.5), (G('s09', 0), 0.3), (G('s10', 0), 0.25), (G('s11', 0), 0.5),
             (G('s11', 8.5), 0.3), (G('s11', 9.0), 0.0)])
    tr.rumble(G('s01', 0.0), G('s01', 4.5), 0.25)
    tr.boom(G('s01', 2.3), 0.45)
    tr.whoosh(G('s02', 0.0), G('s02', 3.4), 0.2, 200, 1500)
    tr.rumble(G('s03', 0.0), G('s03', 1.0), 0.25)
    tr.snaps(G('s03', 0.8), G('s03', 2.4), 20, 0.12)
    tr.whoosh(G('s04', 0.0), G('s04', 2.6), 0.12, 400, 1800)
    tr.boom(G('s05', 1.3), 0.25, 3.0)
    tr.whoosh(G('s06', 0.4), G('s06', 3.0), 0.12, 1600, 300)
    tr.boom(G('s06', 3.2), 0.4)
    tr.whoosh(G('s07', 2.6), G('s07', 3.4), 0.12, 1200, 300)
    tr.gurgle(G('s08', 0.3), G('s08', 2.8), 0.12)
    tr.rumble(G('s09', 0.6), G('s09', 2.8), 0.5)
    tr.snaps(G('s09', 1.6), G('s09', 3.0), 50, 0.3)
    tr.boom(G('s09', 2.6), 0.6, 2.5)
    tr.boom(G('s10', 2.8), 0.35)
    tr.rumble(G('s11', 0.0), G('s11', 9.0), 0.08)
