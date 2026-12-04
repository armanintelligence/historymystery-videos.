"""Episode: Göbekli Tepe (c. 9600-8200 BCE). Visuals: night sky, hills, plain T-shaped stone pillars,
maps, a timeline, a quarry, field notes, a hill cross-section, wheat stalks, grinding stones.
No living beings are drawn: the pillars are plain stone, with none of their animal reliefs or carved arms."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

SITE = (38.922, 37.223)          # Göbekli Tepe (lon, lat)
URFA = (38.79, 37.16)            # Şanlıurfa
RED = (255, 90, 70)
STONE = (196, 178, 146)          # limestone
STONE_D = (150, 134, 108)
HILL = (44, 38, 34)


# ---------- shared helpers ----------
def sky(d, y1=1100, top=(6, 9, 18), bot=(30, 36, 58)):
    for i in range(0, y1, 6):
        k = i / y1
        d.rectangle([0, i, W, i + 6], fill=tuple(int(lerp(a, b, k)) for a, b in zip(top, bot)))


def tpillar(d, x, base, h, a=255, col=STONE, shade=STONE_D):
    """Plain T-shaped limestone pillar seen from the front. No carvings."""
    if h <= 2:
        return
    sw, hw, hh = h * 0.17, h * 0.44, h * 0.17
    d.rectangle([x - sw / 2, base - h + hh, x + sw / 2, base], fill=col + (a,))
    d.rectangle([x + sw * 0.18, base - h + hh, x + sw / 2, base], fill=shade + (a,))
    d.rectangle([x - hw / 2, base - h, x + hw / 2, base - h + hh], fill=col + (a,))
    d.rectangle([x - hw / 2, base - h + hh * 0.72, x + hw / 2, base - h + hh], fill=shade + (a,))


def enclosure(d, cx, cy, rx, ry, t, rise=None, a=255, n=12, ph=0.0):
    """Ring of T-pillars around two tall central pillars, in simple perspective.
    rise(i) -> 0..1 controls how far each pillar has risen."""
    items = []
    for i in range(n):
        ang = ph + 2 * math.pi * i / n
        x, y = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        items.append((y, x, 1.0, i))
    items.append((cy - 4, cx - rx * 0.16, 1.9, n))
    items.append((cy + 4, cx + rx * 0.16, 1.9, n + 1))
    # back half of the wall
    d.ellipse([cx - rx - 26, cy - ry - 12, cx + rx + 26, cy + ry + 12], outline=(92, 80, 64, a), width=22)
    d.ellipse([cx - rx + 10, cy - ry + 6, cx + rx - 10, cy + ry - 6], fill=(58, 50, 42, a))
    for y, x, sc, i in sorted(items):
        k = 1.0 if rise is None else rise(i)
        depth = 0.75 + 0.25 * (y - (cy - ry)) / (2 * ry)
        h = ry * 1.25 * sc * depth * ease(k)
        tpillar(d, x, y, h, a)
    # front lip of the wall
    d.arc([cx - rx - 26, cy - ry - 12, cx + rx + 26, cy + ry + 12], 15, 165, fill=(110, 96, 76, a), width=22)


def hills(d, y0, col=HILL, amp=60, seed=2):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6, 3)
    pts = [(x, y0 - amp * (0.5 + 0.3 * math.sin(x / 230 + ph[0]) + 0.2 * math.sin(x / 97 + ph[1])))
           for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=col)


def pin(d, x, y, t0, t, label=None, side='r'):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    pr = 30 + 40 * ((t - t0) % 1.2) / 1.2
    pa = int(200 * a * (1 - ((t - t0) % 1.2) / 1.2))
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=AMBER + (pa,), width=4)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=AMBER + (int(255 * a),))
    if label:
        if side == 'r':
            d.text((x + 34, y - 30), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='ls')
        else:
            d.text((x - 34, y - 30), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='rs')


def wheat(d, x, base, h, a=255, col=(222, 186, 96)):
    """A wheat stalk (a plant, allowed)."""
    d.line([x, base, x + h * 0.06, base - h], fill=col + (a,), width=4)
    hx, hy = x + h * 0.06, base - h
    for j in range(7):
        yy = hy + j * h * 0.06
        for s in (-1, 1):
            d.ellipse([hx + s * 9 - 7, yy - 10, hx + s * 9 + 7, yy + 10], fill=col + (a,))
    d.ellipse([hx - 6, hy - 22, hx + 6, hy + 2], fill=col + (a,))


def map_nolakes(cam, land=LAND):
    """draw_map without lakes: the modern Atatürk Dam reservoir outline could be misread as a bird."""
    lakes = {k: GEO[k]['lakes'] for k in ('i', 'l')}
    try:
        for k in lakes:
            GEO[k]['lakes'] = []
        return draw_map(Image.new('RGB', (W, H)), cam, rivers=True, land=land)
    finally:
        for k in lakes:
            GEO[k]['lakes'] = lakes[k]


# ---------- S1: hook ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    sky(d)
    draw_stars(d, t)
    arr = to_arr(img)
    glow(arr, 540, 1060, 520, (255, 140, 60), 0.18)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    hills(d, 1020, (24, 22, 24), 50, 5)
    d.rectangle([0, 960, W, H], fill=(30, 27, 26))
    enclosure(d, 540, 900, 380, 110, t, rise=lambda i: ramp(t, 0.3 + 0.18 * (i % 14), 1.0 + 0.18 * (i % 14)))
    a = ramp(t, 3.4, 3.9)
    if a > 0:
        text_c(d, (W / 2, 330), '11,500', F_BIG, WHITE + (int(255 * a),))
        text_c(d, (W / 2, 480), 'YEARS AGO', F_MED, AMBER + (int(255 * a),))
    for j, (s, t0) in enumerate((('NO POTTERY', 5.2), ('NO METAL TOOLS', 5.9))):
        a2 = ramp(t, t0, t0 + 0.3)
        if a2 > 0:
            text_c(d, (W / 2, 560 + j * 56), s, F_LABEL, (255, 120, 100, int(255 * a2)))
    top_label(img, 'SOUTH-EASTERN TURKEY', ramp(t, 0.2, 0.6))
    return img

CAPS1 = [(0.3, 5.2, 'About 11,500 years ago, hunter-gatherers raised giant stone pillars on a hill in Turkey…', ['11,500', 'hunter-gatherers', 'giant', 'pillars']),
         (5.2, 8.0, '…with no metal tools.', ['no', 'metal'])]


# ---------- S2: map zoom ----------
def cam2(t):
    k = ease(ramp(t, 0.0, 3.8))
    s = math.exp(lerp(math.log(12), math.log(220), k))
    return Cam(lerp(36, SITE[0], k), lerp(38.5, SITE[1], k), s)

def s2(t):
    cam = cam2(t)
    img = map_nolakes(cam)
    d = ImageDraw.Draw(img, 'RGBA')
    ak = 1 - ramp(t, 1.2, 1.8)
    if ak > 0:
        for name, lo, la in (('TURKEY', 33.5, 39.3), ('SYRIA', 38.5, 35.0), ('MEDITERRANEAN SEA', 31.0, 34.6)):
            x, y = cam.xy(lo, la)
            text_c(d, (float(x), float(y)), name, F_LABEL, GREY + (int(220 * ak),))
    if t > 3.2:
        ux, uy = cam.xy(*URFA)
        au = ramp(t, 3.4, 3.8)
        d.ellipse([ux - 9, uy - 9, ux + 9, uy + 9], fill=CYAN + (int(255 * au),))
        d.text((ux - 22, uy + 10), 'Şanlıurfa', font=F_SMALL, fill=CYAN + (int(255 * au),), anchor='rm')
    x, y = cam.xy(*SITE)
    pin(d, float(x), float(y), 3.0, t, 'GÖBEKLI TEPE')
    a = ramp(t, 4.4, 4.8)
    if a > 0:
        d.rounded_rectangle([190, 930, 890, 1050], radius=20, fill=(0, 0, 0, int(160 * a)))
        text_c(d, (W / 2, 990), 'c. 9600 – 8200 BCE', F_MED, AMBER + (int(255 * a),))
    top_label(img, 'GÖBEKLI TEPE · TURKEY')
    return img

CAPS2 = [(0.0, 3.6, 'This is Göbekli Tepe.', ['Göbekli', 'Tepe.']),
         (3.6, 7.0, 'Building began around 9,600 BCE,', ['9,600', 'BCE,'])]


# ---------- S3: timeline ----------
TX0, TX1 = 120, 960
Y_START, Y_END = -10000, 2000

def tx(year):
    return TX0 + (TX1 - TX0) * (year - Y_START) / (Y_END - Y_START)

def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    ly = 720
    k = ease(ramp(t, 0.1, 1.2))
    d.line([TX0, ly, lerp(TX0, TX1, k), ly], fill=GREY, width=6)
    for yr in (-10000, -8000, -6000, -4000, -2000, 0, 2000):
        if tx(yr) <= lerp(TX0, TX1, k):
            d.line([tx(yr), ly - 12, tx(yr), ly + 12], fill=GREY, width=3)
            lab = f'{-yr:,} BCE' if yr < 0 else ('0' if yr == 0 else f'{yr} CE')
            if yr in (-10000, -6000, -2000):
                d.text((tx(yr), ly + 30), lab, font=F_SMALL, fill=GREY, anchor='mt')
    events = [(-9600, 'GÖBEKLI TEPE', AMBER, 1.2, -1),
              (-3000, 'STONEHENGE', CYAN, 2.4, -1),
              (2026, 'TODAY', WHITE, 3.0, 1)]
    for yr, lab, col, t0, side in events:
        a = ramp(t, t0, t0 + 0.4)
        if a <= 0:
            continue
        x = min(tx(yr), TX1)
        d.ellipse([x - 16, ly - 16, x + 16, ly + 16], fill=col + (int(255 * a),))
        yy = ly - 90 if side < 0 else ly + 110
        d.line([x, ly - 18 if side < 0 else ly + 18, x, yy + (30 if side < 0 else -30)], fill=col + (int(200 * a),), width=3)
        anchor = 'ms' if side < 0 else 'mt'
        xl = min(max(x, 170), 910)
        d.text((xl, yy), lab, font=F_LABEL, fill=col + (int(255 * a),), anchor=anchor)
    a = ramp(t, 3.2, 3.5)
    if a > 0:
        x0, x1 = tx(-9600), tx(-3000)
        by = 520
        d.line([x0, by, x1, by], fill=AMBER + (int(255 * a),), width=5)
        d.line([x0, by - 18, x0, by + 18], fill=AMBER + (int(255 * a),), width=5)
        d.line([x1, by - 18, x1, by + 18], fill=AMBER + (int(255 * a),), width=5)
        text_c(d, ((x0 + x1) / 2, 440), '≈ 6,000+ YEARS', F_MED, AMBER + (int(255 * a),))
    top_label(img, 'HOW OLD?')
    return img

CAPS3 = [(0.0, 6.0, 'about 6,000 years before Stonehenge.', ['6,000', 'Stonehenge.'])]


# ---------- S4: pillar scale ----------
PX_M = 120  # pixels per metre

def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    sky(d, 1110, (8, 12, 24), (26, 32, 52))
    d = ImageDraw.Draw(img, 'RGBA')
    gy = 1110
    d.rectangle([0, gy, W, H], fill=(40, 34, 30))
    k = ease(ramp(t, 0.2, 2.0))
    h = 5.5 * PX_M * k
    tpillar(d, 600, gy, h)
    # metre ruler
    rx = 210
    d.line([rx, gy, rx, gy - 5.5 * PX_M * k], fill=CYAN, width=4)
    for m in range(0, 6):
        if m * PX_M <= h + 1:
            yy = gy - m * PX_M
            d.line([rx - 16, yy, rx + 16, yy], fill=CYAN, width=4)
            d.text((rx - 26, yy), f'{m} m', font=F_SMALL, fill=CYAN, anchor='rm')
    a = ramp(t, 2.0, 2.4)
    if a > 0:
        yy = gy - 5.5 * PX_M
        d.line([rx, yy, 450, yy], fill=AMBER + (int(255 * a),), width=3)
        d.text((rx + 26, yy - 14), '5.5 m', font=F_MED, fill=AMBER + (int(255 * a),), anchor='ls')
    a2 = ramp(t, 4.3, 4.7)
    if a2 > 0:
        d.rounded_rectangle([600 - 260, 760, 600 + 260, 860], radius=18, fill=(0, 0, 0, int(170 * a2)))
        text_c(d, (600, 810), 'MANY TONNES', F_MED, WHITE + (int(255 * a2),))
    top_label(img, 'T-SHAPED LIMESTONE PILLARS')
    return img

CAPS4 = [(0.0, 4.2, 'Its pillars stand up to 5.5 metres tall,', ['5.5', 'metres']),
         (4.2, 7.0, 'and weigh many tonnes.', ['many', 'tonnes.'])]


# ---------- S5: quarry and stone tools ----------
def flint(d, x, y, s, a=255):
    pts = [(x, y - 70 * s), (x + 34 * s, y - 10 * s), (x + 22 * s, y + 60 * s), (x - 20 * s, y + 62 * s), (x - 32 * s, y)]
    d.polygon(pts, fill=(70, 74, 86, a), outline=(150, 156, 170, a))
    d.line([(x - 6 * s, y - 40 * s), (x + 4 * s, y + 40 * s)], fill=(110, 114, 128, a), width=3)

def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    sky(d, 520, (8, 12, 24), (40, 44, 60))
    d = ImageDraw.Draw(img, 'RGBA')
    # bedrock plateau (cross-section)
    d.rectangle([0, 520, W, H], fill=(150, 136, 110))
    for i in range(6):
        d.line([0, 600 + i * 95, W, 600 + i * 95 + 6 * math.sin(i)], fill=(128, 116, 94), width=4)
    # pillar being cut out of the rock, lying flat (top view outline -> lifted)
    k = ease(ramp(t, 0.4, 3.6))
    x0, x1, yt = 160, 920, 700
    d.rectangle([x0 - 8, yt - 8, x0 + (x1 - x0) * k + 8, yt + 170], fill=(96, 86, 70))
    # the T shape (lying down)
    d.rectangle([x0 + 150, yt + 30, x1, yt + 135], fill=STONE)
    d.rectangle([x0, yt, x0 + 150, yt + 165], fill=STONE)
    d.rectangle([x0 + 150, yt + 110, x1, yt + 135], fill=STONE_D)
    # chips
    rng = np.random.default_rng(int(t * 10))
    if 0.4 < t < 3.6:
        cx = x0 + (x1 - x0) * k
        for _ in range(8):
            ox, oy = rng.uniform(-30, 30), rng.uniform(-60, 0)
            d.ellipse([cx + ox - 5, yt - 10 + oy - 5, cx + ox + 5, yt - 10 + oy + 5], fill=(220, 206, 176))
    flint(d, 840, 380 + 10 * math.sin(t * 9), 1.3)
    a = ramp(t, 1.0, 1.4)
    d.text((760, 470), 'FLINT', font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='rm')
    a2 = ramp(t, 3.8, 4.2)
    if a2 > 0:
        d.rounded_rectangle([140, 990, 940, 1110], radius=20, fill=(0, 0, 0, int(170 * a2)))
        text_c(d, (W / 2, 1050), 'STONE TOOLS ONLY', F_MED, AMBER + (int(255 * a2),))
    top_label(img, 'CUT FROM THE BEDROCK')
    return img

CAPS5 = [(0.0, 6.0, 'They were cut from the bedrock with stone tools.', ['bedrock', 'stone', 'tools.'])]


# ---------- S6: 1960s survey -> 1990s dig ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    sky(d, 1000, (10, 14, 26), (52, 58, 78))
    d = ImageDraw.Draw(img, 'RGBA')
    # the hill
    pts = [(x, 1000 - 360 * math.exp(-((x - 540) / 330) ** 2)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=(92, 78, 60))
    d.rectangle([0, 1000, W, H], fill=(70, 60, 48))
    # broken slabs on the surface
    for x, ang in ((420, 0.3), (560, -0.2), (660, 0.5)):
        y = 1000 - 360 * math.exp(-((x - 540) / 330) ** 2)
        c, s = math.cos(ang), math.sin(ang)
        poly = [(x + px * c - py * s, y + px * s + py * c) for px, py in ((-40, -10), (40, -14), (36, 8), (-34, 10))]
        d.polygon(poly, fill=STONE)
    # field-notes card
    a = ramp(t, 0.2, 0.6) * (1 - ramp(t, 4.0, 4.4))
    if a > 0:
        al = int(255 * a)
        d.rounded_rectangle([180, 250, 900, 520], radius=12, fill=(236, 230, 214, al))
        d.text((220, 300), 'SURVEY · 1960s', font=F_LABEL, fill=(40, 40, 40, al), anchor='lm')
        for i in range(3):
            d.rectangle([220, 345 + i * 26, 220 + (520 if i != 2 else 360), 357 + i * 26], fill=(150, 145, 135, al))
        d.text((220, 470), '“medieval cemetery?”', font=F_MED, fill=(60, 60, 60, al), anchor='lm')
        a2 = ramp(t, 2.6, 2.9) * a
        if a2 > 0:
            d.line([210, 470, 860, 470], fill=RED + (int(255 * a2),), width=8)
    # 1990s: trench opens, pillar heads appear
    a3 = ramp(t, 4.2, 4.6)
    if a3 > 0:
        text_c(d, (W / 2, 380), '1990s', F_HUGE, WHITE + (int(255 * a3),))
        text_c(d, (W / 2, 480), 'EXCAVATION BEGINS', F_LABEL, AMBER + (int(255 * a3),))
        k = ease(ramp(t, 4.6, 7.0))
        tw = 420 * k
        ty = 760
        d.rectangle([540 - tw / 2, ty, 540 + tw / 2, ty + 240 * k], fill=(56, 46, 36))
        if k > 0.3:
            for x in (440, 560, 640):
                hh = 160 * ramp(k, 0.3, 1.0)
                tpillar(d, x, ty + 240 * k, hh + 40)
    top_label(img, 'A HILL OF BROKEN SLABS')
    return img

CAPS6 = [(0.0, 4.2, 'In the 1960s, surveyors dismissed it as a medieval cemetery.', ['1960s,', 'medieval', 'cemetery.']),
         (4.2, 8.0, 'In the 1990s, Klaus Schmidt began to dig.', ['1990s,', 'Klaus', 'Schmidt'])]


# ---------- S7: buried rings, cross-section ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    sky(d, 560, (8, 12, 24), (34, 40, 62))
    d = ImageDraw.Draw(img, 'RGBA')
    # hill cross-section
    top = [(x, 560 - 240 * math.exp(-((x - 540) / 380) ** 2)) for x in range(-20, W + 40, 20)]
    d.polygon(top + [(W + 40, H), (-20, H)], fill=(84, 70, 54))
    for i in range(5):
        d.line([(x, y + 80 + i * 90) for x, y in top], fill=(74, 62, 48), width=4)
    d.rectangle([0, 1120, W, H], fill=(120, 110, 92))  # bedrock
    # excavated rings (solid) on the left slope
    for cx, cy in ((330, 760), (430, 840)):
        enclosure(d, cx, cy, 80, 24, t, n=8)
    # radar-detected rings (dotted, appear one by one)
    shown = []
    for row, y in enumerate((720, 830, 940, 1050)):
        for col in range(7):
            x = 150 + col * 130 + (65 if row % 2 else 0) + 14 * math.sin(row * 3 + col * 7)
            top_y = 560 - 240 * math.exp(-((x - 540) / 380) ** 2)
            if x > 980 or y < top_y + 90:
                continue
            if any(math.hypot(x - a, (y - b) * 2) < 170 for a, b in ((330, 760), (430, 840))):
                continue
            if len(shown) < 16:
                shown.append((x, y))
    for i, (x, y) in enumerate(shown):
        a = ramp(t, 0.6 + i * 0.16, 0.9 + i * 0.16)
        if a > 0:
            for j in range(16):
                ang = 2 * math.pi * j / 16
                px, py = x + 46 * math.cos(ang), y + 16 * math.sin(ang)
                d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=CYAN + (int(230 * a),))
    # radar sweep line
    if 0.4 < t < 3.4:
        sx = lerp(80, 1000, ramp(t, 0.4, 3.4))
        d.line([sx, 300, sx, 1110], fill=CYAN + (90,), width=6)
    a = ramp(t, 3.4, 3.8)
    if a > 0:
        n = len(shown)
        text_c(d, (W / 2, 300), f'{n}+ MORE RINGS', F_MED, CYAN + (int(255 * a),))
    a2 = ramp(t, 4.3, 4.7)
    if a2 > 0:
        d.rounded_rectangle([170, 380, 910, 520], radius=18, fill=(0, 0, 0, int(170 * a2)))
        text_c(d, (W / 2, 425), 'BURIED ON PURPOSE?', F_LABEL, AMBER + (int(255 * a2),))
        text_c(d, (W / 2, 480), 'OR BY LANDSLIDES?', F_LABEL, WHITE + (int(255 * a2),))
    top_label(img, 'UNDER THE HILL')
    return img

CAPS7 = [(0.0, 4.3, 'Scans suggest at least 16 more rings lie buried.', ['16', 'buried.']),
         (4.3, 8.0, 'Buried on purpose, or by landslides?', ['purpose,', 'landslides?'])]


# ---------- S8: farming nearby ----------
def s8(t):
    cam = Cam(SITE[0] - 0.05, SITE[1] - 0.1, 620 * (1 + 0.02 * t))
    img = map_nolakes(cam, land=(36, 44, 40))
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = (float(v) for v in cam.xy(*SITE))
    pin(d, x, y, 0.0, t, 'GÖBEKLI TEPE')
    r = 0.29 * cam.s * ease(ramp(t, 0.5, 2.0))  # ~32 km in degrees of latitude
    if r > 2:
        n = 60
        for j in range(n):
            if j % 2 == 0:
                a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
                d.line([x + r * math.cos(a0), y + r * math.sin(a0), x + r * math.cos(a1), y + r * math.sin(a1)], fill=CYAN, width=5)
    a = ramp(t, 2.0, 2.4)
    if a > 0:
        d.text((x, y + r + 20), '≈ 30 km', font=F_LABEL, fill=CYAN + (int(255 * a),), anchor='mt')
    # wheat field icon
    a2 = ramp(t, 2.2, 2.7)
    if a2 > 0:
        bx, by = 300, 1060
        d.rounded_rectangle([bx - 150, by - 260, bx + 150, by + 40], radius=20, fill=(0, 0, 0, int(160 * a2)))
        for i in range(5):
            wheat(d, bx - 100 + i * 50, by + 10, 170 + 20 * math.sin(i * 1.7 + t * 2), int(255 * a2))
        d.text((bx + 175, by - 160), 'EARLY FARMED', font=F_LABEL, fill=AMBER + (int(255 * a2),), anchor='lm')
        d.text((bx + 175, by - 115), 'WHEAT', font=F_LABEL, fill=AMBER + (int(255 * a2),), anchor='lm')
        d.text((bx + 175, by - 60), '~500 years later', font=F_SMALL, fill=WHITE + (int(255 * a2),), anchor='lm')
    a3 = ramp(t, 5.0, 5.4)
    if a3 > 0:
        d.rounded_rectangle([150, 230, 930, 350], radius=20, fill=(0, 0, 0, int(170 * a3)))
        text_c(d, (W / 2, 290), 'MONUMENT FIRST, FARMS LATER?', F_LABEL, WHITE + (int(255 * a3),))
    top_label(img, 'THE FARMING PUZZLE')
    return img

CAPS8 = [(0.0, 5.0, 'Nearby, some of the earliest farmed wheat appears about 500 years later.', ['farmed', 'wheat', '500']),
         (5.0, 8.0, 'Did building this push people into farming?', ['farming?'])]


# ---------- S9: temple or village ----------
def grindstone(d, x, y, a=255):
    d.ellipse([x - 80, y - 26, x + 80, y + 26], fill=(120, 116, 110, a))
    d.ellipse([x - 64, y - 16, x + 64, y + 12], fill=(96, 92, 88, a))
    d.ellipse([x - 30, y - 22, x + 30, y - 2], fill=(150, 146, 138, a))

def house(d, x, y, a=255):
    d.rectangle([x - 70, y - 70, x + 70, y], fill=(126, 108, 84, a))
    d.rectangle([x - 80, y - 82, x + 80, y - 70], fill=(96, 82, 64, a))
    d.rectangle([x - 18, y - 100, x + 18, y - 82], fill=(70, 60, 48, a))

def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # left: ring = ritual?   right: houses, cistern, grinding stones = village?
    d.line([540, 300, 540, 1130], fill=(40, 50, 70), width=4)
    a = ramp(t, 0.1, 0.5)
    enclosure(d, 270, 820, 180, 56, t, a=int(255 * a), n=10)
    text_c(d, (270, 400), 'RITUAL', F_MED, AMBER + (int(255 * a),))
    text_c(d, (270, 470), 'CENTRE?', F_MED, AMBER + (int(255 * a),))
    items = [(1.0, lambda q: house(d, 700, 760, q)), (1.5, lambda q: house(d, 900, 800, q)),
             (2.2, None), (2.9, lambda q: grindstone(d, 700, 980, q)), (3.2, lambda q: grindstone(d, 890, 1010, q))]
    for t0, fn in items:
        q = int(255 * ramp(t, t0, t0 + 0.3))
        if q <= 0:
            continue
        if fn:
            fn(q)
        else:  # rock-cut water channel
            pts = [(600, 870), (680, 880), (760, 868), (840, 884), (960, 876)]
            d.line(pts, fill=(60, 120, 170, q), width=16)
            d.line(pts, fill=(110, 190, 240, q), width=6)
    a2 = ramp(t, 4.6, 5.0)
    text_c(d, (810, 400), 'VILLAGE?', F_MED, CYAN + (int(255 * a2),))
    lbl = [('HOUSES', 1.0, 610), ('WATER CHANNEL', 2.2, 930), ('GRINDING STONES', 2.9, 1080)]
    for s, t0, yy in lbl:
        q = ramp(t, t0, t0 + 0.3)
        if q > 0:
            text_c(d, (810, yy), s, F_SMALL, WHITE + (int(255 * q),))
    a3 = ramp(t, 7.0, 7.4)
    if a3 > 0:
        d.rounded_rectangle([290, 1150, 790, 1240], radius=18, fill=(0, 0, 0, int(190 * a3)), outline=RED + (int(255 * a3),), width=5)
        text_c(d, (W / 2, 1195), 'STILL DEBATED', F_LABEL, RED + (int(255 * a3),))
    top_label(img, 'WHAT WAS IT FOR?')
    return img

CAPS9 = [(0.0, 4.6, 'But newer digs found houses, water channels and grinding stones.', ['houses,', 'water', 'grinding']),
         (4.6, 9.0, 'Ritual centre, or village? Still debated.', ['Ritual', 'village?', 'debated.'])]


# ---------- S10: night ring + end ----------
def s10(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    sky(d)
    draw_stars(d, t)
    d = ImageDraw.Draw(img, 'RGBA')
    hills(d, 1000, (24, 22, 24), 40, 9)
    d.rectangle([0, 960, W, H], fill=(30, 27, 26))
    enclosure(d, 540, 870, 400 + 10 * t, 116 + 3 * t, t, ph=t * 0.03)
    a = ramp(t, 0.3, 0.7) * (1 - ramp(t, 5.6, 6.0))
    if a > 0:
        d.rounded_rectangle([150, 300, 930, 520], radius=22, fill=(0, 0, 0, int(160 * a)))
        text_c(d, (W / 2, 370), 'ONLY ABOUT 10%', F_MED, AMBER + (int(255 * a),))
        text_c(d, (W / 2, 450), 'EXCAVATED SO FAR', F_LABEL, WHITE + (int(255 * a),))
    top_label(img, 'GÖBEKLI TEPE', 1 - ramp(t, 5.6, 6.0))
    a2 = ramp(t, 5.8, 6.2)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 420), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 540), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0.0, 5.8, 'And only about a tenth of it has been dug so far.', ['tenth'])]


SCENES = [
    ('s01', s1, 8.0, CAPS1),
    ('s02', s2, 7.0, CAPS2),
    ('s03', s3, 6.0, CAPS3),
    ('s04', s4, 7.0, CAPS4),
    ('s05', s5, 6.0, CAPS5),
    ('s06', s6, 8.0, CAPS6),
    ('s07', s7, 8.0, CAPS7),
    ('s08', s8, 8.0, CAPS8),
    ('s09', s9, 9.0, CAPS9),
    ('s10', s10, 8.0, CAPS10),
]

_GT = 'Gerbeckly Teppeh'
SPOKEN = {
    CAPS1[0][2]: 'About eleven and a half thousand years ago, hunter-gatherers raised giant stone pillars on a hill in Turkey…',
    CAPS2[0][2]: f'This is {_GT}.',
    CAPS2[1][2]: 'Building began around nine thousand six hundred B.C.,',
    CAPS3[0][2]: 'about six thousand years before Stonehenge.',
    CAPS4[0][2]: 'Its pillars stand up to five and a half metres tall,',
    CAPS6[0][2]: 'In the nineteen-sixties, surveyors dismissed it as a medieval cemetery.',
    CAPS6[1][2]: 'In the nineteen-nineties, Klaus Schmidt began to dig.',
    CAPS7[0][2]: 'Scans suggest at least sixteen more rings lie buried.',
    CAPS8[0][2]: 'Nearby, some of the earliest farmed wheat appears, about five hundred years later.',
}


def SFX(tr, G):
    tr.wind([(0, 0.9), (G('s02', 0), 0.6), (G('s03', 0), 0.4), (G('s05', 0), 0.6), (G('s06', 0), 0.8),
             (G('s08', 0), 0.6), (G('s09', 0), 0.5), (G('s10', 0), 0.9), (G('s10', 7.5), 0.8), (G('s10', 8.0), 0.0)])
    # pillars rising out of the ground
    tr.rumble(G('s01', 0.3), G('s01', 3.6), 0.28)
    for i in range(0, 14, 3):
        tr.boom(G('s01', 1.0 + 0.18 * i), 0.18, 1.2)
    tr.boom(G('s01', 3.4), 0.35, 2.0)
    tr.whoosh(G('s02', 0.0), G('s02', 3.6), 0.12, 300, 1200)
    tr.rumble(G('s04', 0.2), G('s04', 2.0), 0.22)
    tr.boom(G('s04', 2.0), 0.3, 1.6)
    # stone on stone: chipping
    tr.snaps(G('s05', 0.4), G('s05', 3.6), 55, 0.18)
    # digging
    tr.snaps(G('s06', 4.6), G('s06', 7.0), 25, 0.12)
    # landslide
    tr.rumble(G('s07', 4.3), G('s07', 7.5), 0.25)
    tr.boom(G('s09', 7.0), 0.15, 1.0)
    tr.rumble(G('s10', 0.0), G('s10', 4.0), 0.08)
