"""Long video: Göbekli Tepe, full story (1920x1080). Build with HM_FORMAT=long.
Visuals: night skies, hills, plain T-shaped stone pillars, enclosure plans, maps, timelines, quarries,
cross-sections, charts, grinding stones, wheat stalks (plants) and text.
No living beings are drawn: the pillars are plain stone, with none of their animal reliefs or carved arms.
No bones or animal shapes either: animal remains are shown only as numbers."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

assert W == 1920, 'build with HM_FORMAT=long'
SITE = (38.922, 37.223)          # Göbekli Tepe (lon, lat)
URFA = (38.79, 37.16)            # Şanlıurfa
KARACADAG = (39.83, 37.67)       # Karacadağ volcanic massif (summit area)
NEVALI = (38.60, 37.55)          # Nevalı Çori (approximate; site now under the Atatürk Dam lake)
KARAHAN = (39.30, 37.10)         # Karahan Tepe
RED = (255, 90, 70)
STONE = (196, 178, 146)          # limestone
STONE_D = (150, 134, 108)
HILL = (44, 38, 34)
F_TITLE = font('InterDisplay-Black.otf', 150)
F_BOX = font('InterDisplay-Bold.otf', 54)
VB = 830  # bottom of the visual area (captions sit below)


def new(bg=BG):
    img = Image.new('RGB', (W, H), bg)
    return img, ImageDraw.Draw(img, 'RGBA')


def A(c, a):
    return c + (int(255 * max(0, min(1, a))),)


def sky(d, y1=VB, top=(6, 9, 18), bot=(30, 36, 58)):
    for i in range(0, y1, 6):
        k = i / y1
        d.rectangle([0, i, W, i + 6], fill=tuple(int(lerp(a, b, k)) for a, b in zip(top, bot)))


def card(d, x0, y0, x1, y1, a=1.0, outline=None):
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(0, 0, 0, int(170 * a)),
                        outline=None if outline is None else A(outline, a), width=4)


def tpillar(d, x, base, h, a=255, col=STONE, shade=STONE_D):
    """Plain T-shaped limestone pillar seen from the front. No carvings."""
    if h <= 2:
        return
    sw, hw, hh = h * 0.17, h * 0.44, h * 0.17
    d.rectangle([x - sw / 2, base - h + hh, x + sw / 2, base], fill=col + (a,))
    d.rectangle([x + sw * 0.18, base - h + hh, x + sw / 2, base], fill=shade + (a,))
    d.rectangle([x - hw / 2, base - h, x + hw / 2, base - h + hh], fill=col + (a,))
    d.rectangle([x - hw / 2, base - h + hh * 0.72, x + hw / 2, base - h + hh], fill=shade + (a,))


def enclosure(d, cx, cy, rx, ry, rise=None, a=255, n=11, ph=None, hk=1.25):
    """Ring of T-pillars around two tall central pillars, in simple perspective."""
    if ph is None:
        ph = math.pi / (2 * n)  # keeps front and back pillars from lining up
    items = []
    for i in range(n):
        ang = ph + 2 * math.pi * i / n
        items.append((cy + ry * math.sin(ang), cx + rx * math.cos(ang), 1.0, i))
    items.append((cy - 4, cx - rx * 0.16, 1.9, n))
    items.append((cy + 4, cx + rx * 0.16, 1.9, n + 1))
    d.ellipse([cx - rx - 26, cy - ry - 12, cx + rx + 26, cy + ry + 12], outline=(92, 80, 64, a), width=22)
    d.ellipse([cx - rx + 10, cy - ry + 6, cx + rx - 10, cy + ry - 6], fill=(58, 50, 42, a))
    for y, x, sc, i in sorted(items):
        k = 1.0 if rise is None else rise(i)
        depth = 0.75 + 0.25 * (y - (cy - ry)) / (2 * ry)
        tpillar(d, x, y, ry * hk * sc * depth * ease(k), a)
    d.arc([cx - rx - 26, cy - ry - 12, cx + rx + 26, cy + ry + 12], 15, 165, fill=(110, 96, 76, a), width=22)


def hills(d, y0, col=HILL, amp=60, seed=2):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6, 3)
    pts = [(x, y0 - amp * (0.5 + 0.3 * math.sin(x / 230 + ph[0]) + 0.2 * math.sin(x / 97 + ph[1])))
           for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=col)


def pin(d, x, y, t0, t, label=None, side='r', col=AMBER):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    q = ((t - t0) % 1.2) / 1.2
    pr = 30 + 40 * q
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=col + (int(200 * a * (1 - q)),), width=4)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=col + (int(255 * a),))
    if label:
        if side == 'r':
            d.text((x + 34, y - 26), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='ls')
        else:
            d.text((x - 34, y - 26), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='rs')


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


def grindstone(d, x, y, s=1.0, a=255):
    d.ellipse([x - 80 * s, y - 26 * s, x + 80 * s, y + 26 * s], fill=(120, 116, 110, a))
    d.ellipse([x - 64 * s, y - 16 * s, x + 64 * s, y + 12 * s], fill=(96, 92, 88, a))
    d.ellipse([x - 30 * s, y - 22 * s, x + 30 * s, y - 2 * s], fill=(150, 146, 138, a))


def house(d, x, y, s=1.0, a=255):
    d.rectangle([x - 70 * s, y - 70 * s, x + 70 * s, y], fill=(126, 108, 84, a))
    d.rectangle([x - 80 * s, y - 82 * s, x + 80 * s, y - 70 * s], fill=(96, 82, 64, a))


def flint(d, x, y, s, a=255):
    pts = [(x, y - 70 * s), (x + 34 * s, y - 10 * s), (x + 22 * s, y + 60 * s), (x - 20 * s, y + 62 * s), (x - 32 * s, y)]
    d.polygon(pts, fill=(70, 74, 86, a), outline=(150, 156, 170, a))
    d.line([(x - 6 * s, y - 40 * s), (x + 4 * s, y + 40 * s)], fill=(110, 114, 128, a), width=3)


def night(t, glow_k=0.18):
    img, d = new()
    sky(d)
    draw_stars(d, t, ymax=VB - 120)
    arr = to_arr(img)
    glow(arr, 960, VB, 700, (255, 140, 60), glow_k)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    hills(d, VB - 40, (24, 22, 24), 50, 9)
    d.rectangle([0, VB - 40, W, H], fill=(30, 27, 26))
    return img, d


# ---------- 1. cold open ----------
def c01(t):
    img, d = night(t)
    enclosure(d, 960, 700, 560, 110, rise=lambda i: ramp(t, 0.6 + 0.22 * (i % 14), 2.2 + 0.22 * (i % 14)), hk=1.6)
    a = ramp(t, 1.0, 1.5) * (1 - ramp(t, 9.0, 9.4))
    if a > 0:
        card(d, 610, 150, 1310, 380, a)
        text_c(d, (W / 2, 250), '11,500', F_HUGE, A(WHITE, a))
        text_c(d, (W / 2, 340), 'YEARS AGO', F_MED, A(AMBER, a))
    for j, (s, t0) in enumerate((('NO METAL TOOLS', 9.6), ('NO POTTERY', 10.6), ('NO WRITING', 11.6))):
        q = ramp(t, t0, t0 + 0.3) * (1 - ramp(t, 14.0, 14.4))
        if q > 0:
            text_c(d, (W / 2, 190 + j * 80), s, F_MED, A(RED, q))
    a3 = ramp(t, 14.6, 15.0)
    if a3 > 0:
        card(d, 560, 170, 1360, 330, a3)
        text_c(d, (W / 2, 250), 'HUNTER-GATHERERS', F_MED, A(AMBER, a3))
    top_label(img, 'SOUTH-EASTERN TURKEY', ramp(t, 0.2, 0.6))
    return img

CAP01 = [(0, 5, 'About 11,500 years ago, on a hilltop in what is now south-eastern Turkey…', ['11,500', 'Turkey…']),
         (5, 9.4, '…people raised giant stone pillars, and set them in great rings.', ['giant', 'pillars,', 'rings.']),
         (9.4, 14.2, 'They had no metal tools, no pottery and no writing.', ['metal', 'pottery', 'writing.']),
         (14.2, 18.5, 'They had no domesticated crops either. They were hunter-gatherers.', ['hunter-gatherers.'])]


# ---------- 2. title ----------
def c02(t):
    img, d = night(t, 0.12)
    enclosure(d, 960, 740, 380, 70, a=150, hk=1.4)
    a = ramp(t, 0.2, 0.9)
    text_c(d, (W / 2, 300), 'GÖBEKLI TEPE', F_TITLE, A(WHITE, a))
    text_c(d, (W / 2, 430), 'The full story of the stone rings built 11,500 years ago', F_MED, A(AMBER, ramp(t, 0.8, 1.4)))
    return img

CAP02 = [(0, 7, 'This is Göbekli Tepe, and the story of why it still puzzles archaeologists.', ['Göbekli', 'Tepe,', 'puzzles'])]


# ---------- 3. map ----------
def c03(t):
    k = ease(ramp(t, 0.0, 4.5))
    cam = Cam(lerp(34, SITE[0], k), lerp(38.5, SITE[1], k), math.exp(lerp(math.log(14), math.log(420), k)))
    img = map_nolakes(cam, land=(40, 46, 52))
    d = ImageDraw.Draw(img, 'RGBA')
    ak = 1 - ramp(t, 1.4, 2.0)
    if ak > 0:
        for name, lo, la in (('TURKEY', 33.0, 39.3), ('SYRIA', 39.5, 35.4), ('MEDITERRANEAN SEA', 28.0, 33.8)):
            x, y = cam.xy(lo, la)
            text_c(d, (float(x), float(y)), name, F_LABEL, A(GREY, ak * 0.9))
    if t > 3.6:
        ux, uy = (float(v) for v in cam.xy(*URFA))
        au = ramp(t, 3.8, 4.2)
        d.ellipse([ux - 10, uy - 10, ux + 10, uy + 10], fill=A(CYAN, au))
        d.text((ux - 24, uy + 12), 'Şanlıurfa', font=F_LABEL, fill=A(CYAN, au), anchor='rm')
    x, y = (float(v) for v in cam.xy(*SITE))
    pin(d, x, y, 3.4, t, 'GÖBEKLI TEPE')
    a = ramp(t, 6.0, 6.4)
    if a > 0:
        card(d, 560, 640, 1360, 790, a)
        text_c(d, (W / 2, 690), 'GÖBEKLI TEPE', F_LABEL, A(GREY, a))
        text_c(d, (W / 2, 748), '“POTBELLY HILL”', F_MED, A(AMBER, a))
    top_label(img, 'CHAPTER 1 · POTBELLY HILL')
    return img

CAP03 = [(0, 6, 'Göbekli Tepe lies in the Germuş mountains, just outside the city of Şanlıurfa.', ['Germuş', 'Şanlıurfa.']),
         (6, 9.5, 'Locals call its rounded ridge Potbelly Hill.', ['Potbelly', 'Hill.'])]


# ---------- 4. 1960s survey ----------
def hill_scene(d, t, slabs=True):
    sky(d, VB, (10, 14, 26), (52, 58, 78))
    pts = [(x, VB - 330 * math.exp(-((x - 1200) / 520) ** 2)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=(92, 78, 60))
    d.rectangle([0, VB, W, H], fill=(70, 60, 48))
    if slabs:
        for x, ang in ((1080, 0.3), (1190, -0.2), (1290, 0.5), (1380, -0.4)):
            y = VB - 330 * math.exp(-((x - 1200) / 520) ** 2) + 4
            c, s = math.cos(ang), math.sin(ang)
            poly = [(x + px * c - py * s, y + px * s + py * c) for px, py in ((-44, -10), (44, -14), (40, 8), (-38, 10))]
            d.polygon(poly, fill=STONE)


def notes(d, a, strike=0.0):
    al = int(255 * a)
    d.rounded_rectangle([140, 190, 900, 520], radius=12, fill=(236, 230, 214, al))
    d.text((180, 240), 'SURVEY · 1960s', font=F_LABEL, fill=(40, 40, 40, al), anchor='lm')
    d.text((180, 285), 'Univ. of Chicago · Istanbul Univ.', font=F_SMALL, fill=(90, 90, 90, al), anchor='lm')
    for i in range(3):
        d.rectangle([180, 325 + i * 28, 180 + (620 if i != 2 else 420), 337 + i * 28], fill=(150, 145, 135, al))
    d.text((180, 455), '“medieval cemetery?”', font=F_MED, fill=(60, 60, 60, al), anchor='lm')
    if strike > 0:
        d.line([170, 458, lerp(170, 820, strike), 458], fill=RED + (int(al * 1.0),), width=9)


def c04(t):
    img, d = new()
    hill_scene(d, t)
    notes(d, ramp(t, 0.3, 0.8))
    a = ramp(t, 6.0, 6.4)
    if a > 0:
        for x in (1080, 1190, 1290, 1380):
            y = VB - 330 * math.exp(-((x - 1200) / 520) ** 2) - 40
            d.line([x, y - 60, x, y - 14], fill=A(AMBER, a), width=4)
            d.polygon([(x - 12, y - 24), (x + 12, y - 24), (x, y - 6)], fill=A(AMBER, a))
        text_c(d, (1230, 330), 'BROKEN LIMESTONE SLABS', F_LABEL, A(AMBER, a))
    top_label(img, 'A FORGOTTEN MOUND')
    return img

CAP04 = [(0, 6, 'In the 1960s, anthropologists from the University of Chicago and Istanbul University surveyed it.', ['1960s,', 'Chicago', 'Istanbul']),
         (6, 9.5, 'They saw broken slabs of limestone on the surface…', ['broken', 'limestone']),
         (9.5, 14.5, '…and assumed the mound was nothing more than an abandoned medieval cemetery.', ['medieval', 'cemetery.'])]


# ---------- 5. Schmidt, 1994-95 ----------
def c05(t):
    img, d = new()
    hill_scene(d, t, slabs=t < 11.0)
    notes(d, 1 - ramp(t, 10.6, 11.0), strike=ease(ramp(t, 6.0, 7.5)))
    a = ramp(t, 0.3, 0.7) * (1 - ramp(t, 10.6, 11.0))
    if a > 0:
        text_c(d, (1230, 260), '1994', F_HUGE, A(WHITE, a))
        text_c(d, (1230, 350), 'KLAUS SCHMIDT VISITS', F_LABEL, A(AMBER, a))
    a2 = ramp(t, 7.4, 7.8) * (1 - ramp(t, 10.6, 11.0))
    if a2 > 0:
        card(d, 160, 560, 880, 660, a2)
        text_c(d, (520, 610), 'SOMETHING MUCH OLDER', F_LABEL, A(AMBER, a2))
    a3 = ramp(t, 11.0, 11.4)
    if a3 > 0:
        text_c(d, (W / 2, 190), '1995 · EXCAVATION BEGINS', F_MED, A(WHITE, a3))
        text_c(d, (W / 2, 260), 'German Archaeological Institute  ·  Şanlıurfa Museum', F_LABEL, A(AMBER, a3))
        k = ease(ramp(t, 11.4, 15.0))
        tw = 620 * k
        ty = VB - 330 * math.exp(-((1200 - 1200) / 520) ** 2) + 50
        d.rectangle([1200 - tw / 2, ty, 1200 + tw / 2, ty + 300 * k], fill=(56, 46, 36))
        if k > 0.3:
            for x in (1000, 1130, 1270, 1400):
                hh = 200 * ramp(k, 0.3, 1.0)
                tpillar(d, x, ty + 300 * k, hh + 30)
    top_label(img, 'A SECOND LOOK')
    return img

CAP05 = [(0, 3.6, 'In 1994, German archaeologist Klaus Schmidt read their report…', ['1994,', 'Klaus', 'Schmidt']),
         (3.6, 6.0, '…and went to see the hill for himself.', ['himself.']),
         (6.0, 10.8, 'He realised the slabs were not medieval graves, but something much older.', ['much', 'older.']),
         (10.8, 13.0, 'A year later, he began to dig…', ['dig…']),
         (13.0, 17.0, '…with the German Archaeological Institute and the Şanlıurfa Museum.', ['German', 'Archaeological', 'Institute'])]


# ---------- 6. the enclosures (plan view) ----------
def c06(t):
    img, d = new()
    cx, cy, rx, ry = 960, 470, 520, 300
    k = ease(ramp(t, 0.2, 2.0))
    # stone wall
    for j in range(80):
        if j / 80 > k:
            break
        a0 = 2 * math.pi * j / 80 - math.pi / 2
        a1 = 2 * math.pi * (j + 1) / 80 - math.pi / 2
        d.line([cx + rx * math.cos(a0), cy + ry * math.sin(a0), cx + rx * math.cos(a1), cy + ry * math.sin(a1)],
               fill=(120, 104, 82), width=34)
    d.ellipse([cx - rx + 18, cy - ry + 18, cx + rx - 18, cy + ry - 18], fill=(48, 42, 36))
    # wall pillars, top view: small rectangles pointing inward
    n = 12
    for i in range(n):
        q = ramp(t, 4.6 + i * 0.12, 4.9 + i * 0.12)
        if q <= 0:
            continue
        ang = 2 * math.pi * i / n
        px, py = cx + (rx - 20) * math.cos(ang), cy + (ry - 20) * math.sin(ang)
        ux, uy = -math.cos(ang), -math.sin(ang) * rx / ry
        nrm = math.hypot(ux, uy); ux, uy = ux / nrm, uy / nrm
        vx, vy = -uy, ux
        L, Wd = 90, 26
        poly = [(px + vx * Wd / 2, py + vy * Wd / 2), (px - vx * Wd / 2, py - vy * Wd / 2),
                (px - vx * Wd / 2 + ux * L, py - vy * Wd / 2 + uy * L), (px + vx * Wd / 2 + ux * L, py + vy * Wd / 2 + uy * L)]
        d.polygon(poly, fill=A(STONE, q))
    q2 = ramp(t, 8.0, 8.5)
    if q2 > 0:
        for dx in (-60, 60):
            d.rectangle([cx + dx - 18, cy - 60, cx + dx + 18, cy + 60], fill=A(AMBER, q2))
        d.text((cx, cy + 110), 'TWO CENTRAL PILLARS', font=F_LABEL, fill=A(AMBER, q2), anchor='mt')
    q1 = ramp(t, 2.0, 2.4)
    d.text((cx + rx + 40, cy - 40), 'STONE WALL', font=F_LABEL, fill=A(WHITE, q1), anchor='lm')
    q3 = ramp(t, 4.8, 5.2)
    d.text((cx - rx - 40, cy - 40), 'T-SHAPED', font=F_LABEL, fill=A(WHITE, q3), anchor='rm')
    d.text((cx - rx - 40, cy + 6), 'PILLARS', font=F_LABEL, fill=A(WHITE, q3), anchor='rm')
    d.text((W - 40, VB - 20), 'simplified plan view', font=F_SMALL, fill=GREY, anchor='rs')
    top_label(img, 'CHAPTER 2 · THE STONE RINGS')
    return img

CAP06 = [(0, 4.6, 'Under the soil were huge round and oval enclosures, ringed by stone walls.', ['round', 'oval', 'enclosures,']),
         (4.6, 8.0, 'Set into the walls stood T-shaped limestone pillars…', ['T-shaped', 'limestone']),
         (8.0, 11.5, '…and in the centre of each ring stood two even taller pillars.', ['two', 'taller'])]


# ---------- 7. pillar scale ----------
PX_M = 100

def c07(t):
    img, d = new()
    sky(d, VB, (8, 12, 24), (26, 32, 52))
    gy = VB - 20
    d.rectangle([0, gy, W, H], fill=(40, 34, 30))
    k = ease(ramp(t, 0.2, 2.0))
    for x in (760, 1060):
        tpillar(d, x, gy, 5.5 * PX_M * k)
    k2 = ease(ramp(t, 9.0, 10.5))
    tpillar(d, 1480, gy, 4.0 * PX_M * k2)
    rx = 420
    d.line([rx, gy, rx, gy - 5.5 * PX_M * k], fill=CYAN, width=4)
    for m in range(0, 6):
        if m * PX_M <= 5.5 * PX_M * k + 1:
            yy = gy - m * PX_M
            d.line([rx - 16, yy, rx + 16, yy], fill=CYAN, width=4)
            d.text((rx - 28, yy), f'{m} m', font=F_SMALL, fill=CYAN, anchor='rm')
    a = ramp(t, 2.6, 3.0)
    if a > 0:
        yy = gy - 5.5 * PX_M
        d.line([rx, yy, 640, yy], fill=A(AMBER, a), width=3)
        d.text((rx + 30, yy - 12), '5.5 m', font=F_MED, fill=A(AMBER, a), anchor='ls')
    a2 = ramp(t, 5.6, 6.0)
    if a2 > 0:
        card(d, 1180, 150, 1800, 250, a2)
        text_c(d, (1490, 200), '≈ 8–10 TONNES EACH', F_MED, A(WHITE, a2))
    if k2 > 0.9:
        a3 = ramp(t, 10.5, 10.9)
        d.text((1480 + 150, gy - 4.0 * PX_M), '≈ 4 m', font=F_MED, fill=A(CYAN, a3), anchor='lm')
        d.text((1480, gy + 8), 'wall pillar', font=F_SMALL, fill=A(GREY, a3), anchor='mt')
    d.text((910, gy + 8), 'central pillars, Enclosure D', font=F_SMALL, fill=A(GREY, ramp(t, 2.0, 2.4)), anchor='mt')
    top_label(img, 'ENCLOSURE D')
    return img

CAP07 = [(0, 2.6, 'In one ring, known as Enclosure D…', ['Enclosure', 'D…']),
         (2.6, 6.0, '…the two central pillars stand five and a half metres tall.', ['five', 'and', 'a', 'half']),
         (6.0, 9.0, 'Each weighs about eight to ten tonnes.', ['eight', 'ten', 'tonnes.']),
         (9.0, 12.5, 'The pillars set into the walls around them reach about four metres.', ['four', 'metres.'])]


# ---------- 8. carvings (described, not drawn) ----------
def c08(t):
    img, d = new()
    sky(d, VB, (8, 12, 24), (22, 28, 46))
    gy = VB - 20
    d.rectangle([0, gy, W, H], fill=(40, 34, 30))
    tpillar(d, 420, gy, 640)
    tags = [('CARVED WILD ANIMALS', 0.4, 220, AMBER), ('CARVED ARMS, HANDS AND BELTS', 4.2, 380, AMBER),
            ('ABSTRACT HUMAN FORMS?', 6.8, 470, WHITE), ('ALWAYS WITHOUT FACES', 9.6, 640, CYAN)]
    for s, t0, y, col in tags:
        q = ramp(t, t0, t0 + 0.4)
        if q > 0:
            d.line([580, y, 720, y], fill=A(col, q * 0.8), width=3)
            d.ellipse([572, y - 8, 588, y + 8], fill=A(col, q))
            d.text((740, y), s, font=F_MED if col != WHITE else F_LABEL, fill=A(col, q), anchor='lm')
    d.text((420, gy + 8), 'shown here plain, without its carvings', font=F_SMALL, fill=GREY, anchor='mt')
    top_label(img, 'WHAT THE PILLARS SHOW')
    return img

CAP08 = [(0, 4, 'Many of the pillars are carved with wild animals.', ['wild', 'animals.']),
         (4, 9.4, 'Some have carved arms, hands and belts, so archaeologists see them as abstract human forms…', ['arms,', 'hands', 'abstract']),
         (9.4, 12.5, '…but they are always shown without faces.', ['without', 'faces.'])]


# ---------- 9. timeline ----------
TX0, TX1 = 160, 1760
Y_START, Y_END = -10000, 2100

def tx(year):
    return TX0 + (TX1 - TX0) * (year - Y_START) / (Y_END - Y_START)

def c09(t):
    img, d = new()
    ly = 560
    k = ease(ramp(t, 0.1, 1.4))
    d.line([TX0, ly, lerp(TX0, TX1, k), ly], fill=GREY, width=6)
    for yr in range(-10000, 2001, 2000):
        if tx(yr) <= lerp(TX0, TX1, k) + 1:
            d.line([tx(yr), ly - 12, tx(yr), ly + 12], fill=GREY, width=3)
            lab = f'{-yr:,} BCE' if yr < 0 else ('1 CE' if yr == 0 else f'{yr} CE')
            d.text((tx(yr), ly + 30), lab, font=F_SMALL, fill=GREY, anchor='mt')
    a = ramp(t, 1.2, 1.8)
    if a > 0:
        d.rectangle([tx(-9600), ly - 20, tx(-8200), ly + 20], fill=A(AMBER, a))
        d.text((tx(-8900), ly - 50), 'GÖBEKLI TEPE', font=F_LABEL, fill=A(AMBER, a), anchor='ms')
        d.text((tx(-8900), ly - 96), 'c. 9600–8200 BCE', font=F_SMALL, fill=A(WHITE, a), anchor='ms')
    events = [(-3000, 'STONEHENGE', 'c. 3000 BCE', CYAN, 6.0, -1), (-2560, 'GREAT PYRAMID', 'c. 2560 BCE', CYAN, 9.0, 1),
              (2026, 'TODAY', '', WHITE, 0.8, -1)]
    for yr, lab, sub, col, t0, side in events:
        q = ramp(t, t0, t0 + 0.4)
        if q <= 0:
            continue
        x = tx(yr)
        d.ellipse([x - 16, ly - 16, x + 16, ly + 16], fill=A(col, q))
        if side < 0:
            d.line([x, ly - 18, x, ly - 70], fill=A(col, q * 0.8), width=3)
            d.text((x, ly - 80), lab, font=F_LABEL, fill=A(col, q), anchor='ms')
            if sub:
                d.text((x, ly - 124), sub, font=F_SMALL, fill=A(WHITE, q), anchor='ms')
        else:
            d.line([x, ly + 70, x, ly + 120], fill=A(col, q * 0.8), width=3)
            d.text((x, ly + 130), lab, font=F_LABEL, fill=A(col, q), anchor='mt')
            d.text((x, ly + 176), sub, font=F_SMALL, fill=A(WHITE, q), anchor='mt')
    for t0, yr2, txt, y in ((6.4, -3000, '≈ 6,000 YEARS EARLIER', 250), (9.4, -2560, '≈ 7,000 YEARS EARLIER', 170)):
        q = ramp(t, t0, t0 + 0.4)
        if q > 0:
            x0, x1 = tx(-9600), tx(yr2)
            d.line([x0, y + 40, x1, y + 40], fill=A(AMBER, q), width=4)
            d.line([x0, y + 26, x0, y + 54], fill=A(AMBER, q), width=4)
            d.line([x1, y + 26, x1, y + 54], fill=A(AMBER, q), width=4)
            text_c(d, ((x0 + x1) / 2, y), txt, F_LABEL, A(AMBER, q))
    top_label(img, 'HOW OLD IS IT?')
    return img

CAP09 = [(0, 6, 'Building began around 9,600 BCE, and the site was used until about 8,200 BCE.', ['9,600', '8,200']),
         (6, 9, 'That is roughly 6,000 years before Stonehenge…', ['6,000', 'Stonehenge…']),
         (9, 12.5, '…and about 7,000 years before the Great Pyramid of Giza.', ['7,000', 'Great', 'Pyramid']),
         (12.5, 16.5, 'As Schmidt put it: we are 6,000 years before the invention of writing here.', ['6,000', 'writing'])]


# ---------- 10. quarry ----------
def c10(t):
    img, d = new()
    sky(d, 420, (8, 12, 24), (40, 44, 60))
    d.rectangle([0, 420, W, H], fill=(150, 136, 110))
    for i in range(5):
        d.line([0, 500 + i * 80, W, 500 + i * 80 + 6 * math.sin(i)], fill=(128, 116, 94), width=4)
    x0, x1, yt = 360, 1460, 560
    k = ease(ramp(t, 3.6, 7.6))
    # channel cut around the pillar
    d.rectangle([x0 - 14, yt - 14, x0 + (x1 - x0) * k + 14, yt + 190], fill=(96, 86, 70))
    # lying T-pillar
    lift = 40 * ease(ramp(t, 9.0, 11.0))
    d.rectangle([x0 + 200, yt + 40 - lift, x1, yt + 150 - lift], fill=STONE)
    d.rectangle([x0, yt - lift, x0 + 200, yt + 176 - lift], fill=STONE)
    d.rectangle([x0 + 200, yt + 124 - lift, x1, yt + 150 - lift], fill=STONE_D)
    rng = np.random.default_rng(int(t * 10))
    if 3.6 < t < 7.6:
        cx = x0 + (x1 - x0) * k
        for _ in range(9):
            ox, oy = rng.uniform(-30, 30), rng.uniform(-60, 0)
            d.ellipse([cx + ox - 5, yt - 16 + oy - 5, cx + ox + 5, yt - 16 + oy + 5], fill=(220, 206, 176))
        flint(d, cx + 60, 420 + 14 * math.sin(t * 9), 1.1)
    a = ramp(t, 4.0, 4.4) * (1 - ramp(t, 8.4, 8.8))
    d.text((W / 2, 300), 'FLINT PICKS', font=F_MED, fill=A(WHITE, a), anchor='mm')
    a2 = ramp(t, 9.0, 9.4)
    if a2 > 0:
        for bx in (700, 1100):
            d.line([bx - 40, yt + 230, bx + 60, yt + 150 - lift - 10], fill=A((128, 92, 58), a2), width=18)
            d.polygon([(bx + 120, yt + 176), (bx + 160, yt + 176), (bx + 140, yt + 140 - lift)], fill=A((128, 92, 58), a2))
        text_c(d, (W / 2, 300), 'WOODEN BEAMS AND WEDGES?', F_MED, A(WHITE, a2))
    a0 = ramp(t, 0.3, 0.7) * (1 - ramp(t, 3.4, 3.8))
    text_c(d, (W / 2, 300), 'THE LIMESTONE PLATEAU', F_MED, A(AMBER, a0))
    d.text((W - 40, VB - 20), 'reconstruction', font=F_SMALL, fill=(70, 64, 52), anchor='rs')
    top_label(img, 'CHAPTER 3 · HOW DID THEY DO IT?')
    return img

CAP10 = [(0, 3.6, 'The stone came from the limestone plateau right beside the hill.', ['limestone', 'plateau']),
         (3.6, 8.4, 'Workers cut channels around each pillar with flint picks…', ['channels', 'flint', 'picks…']),
         (8.4, 12.5, '…and probably levered it free with wooden beams and wedges.', ['wooden', 'beams', 'wedges.'])]


# ---------- 11. unfinished pillar ----------
def c11(t):
    img, d = new()
    # top-down view of the plateau
    d.rectangle([0, 110, W, VB], fill=(140, 128, 104))
    rng = np.random.default_rng(11)
    for _ in range(140):
        x, y, r = rng.uniform(0, W), rng.uniform(120, VB - 10), rng.uniform(6, 26)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(126, 114, 92))
    for x, y in rng.uniform([0, 120], [W, VB], (24, 2)):
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(70, 96, 60))  # shrubs (plants)
    k = ease(ramp(t, 0.2, 1.6))
    x0, x1, yc = 300, 1620, 470
    L = (x1 - x0) * k
    d.rectangle([x0 - 16, yc - 120, x0 + L + 16, yc + 120], fill=(92, 82, 66))
    if k > 0.05:
        d.rectangle([x0, yc - 104, x0 + min(L, 250), yc + 104], fill=STONE)
        if L > 250:
            d.rectangle([x0 + 250, yc - 60, x0 + L, yc + 60], fill=STONE)
    a = ramp(t, 3.4, 3.8)
    if a > 0:
        d.line([x0, 230, x1, 230], fill=A(CYAN, a), width=4)
        for x in (x0, x1):
            d.line([x, 214, x, 246], fill=A(CYAN, a), width=4)
        card(d, 760, 180, 1160, 280, a)
        text_c(d, (W / 2, 230), '≈ 7 METRES', F_MED, A(CYAN, a))
    a2 = ramp(t, 6.6, 7.0)
    if a2 > 0:
        card(d, 700, 650, 1220, 770, a2)
        text_c(d, (W / 2, 710), '≈ 50 TONNES', F_MED, A(AMBER, a2))
    d.text((W - 40, VB - 20), 'top view · simplified', font=F_SMALL, fill=(60, 54, 44), anchor='rs')
    top_label(img, 'THE UNFINISHED PILLAR')
    return img

CAP11 = [(0, 3.4, 'One pillar was never finished. It still lies in the quarry.', ['never', 'finished.']),
         (3.4, 9.5, 'It is about seven metres long, and is estimated to weigh around fifty tonnes.', ['seven', 'metres', 'fifty', 'tonnes.']),
         (9.5, 12.5, 'It is the largest pillar found at Göbekli Tepe so far.', ['largest'])]


# ---------- 12. moving the stones ----------
def slope_y(x):
    return VB - 60 - 360 * (1 / (1 + math.exp(-(x - 1150) / 160)))

def c12(t):
    img, d = new()
    sky(d, VB, (8, 12, 24), (34, 40, 62))
    pts = [(x, slope_y(x)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=(92, 78, 60))
    enclosure(d, 1640, slope_y(1640) + 30, 200, 40, a=255, n=9, hk=1.6)
    # planks along the slope
    for x in range(200, 1500, 70):
        y = slope_y(x)
        d.line([x - 26, y - 2, x + 26, y - 2], fill=(120, 88, 56), width=10)
    # pillar on a sledge, moving uphill
    s = lerp(260, 1240, ease(ramp(t, 0.5, 18.0)))
    y = slope_y(s)
    ang = math.atan2(slope_y(s + 10) - slope_y(s - 10), 20)
    c, si = math.cos(ang), math.sin(ang)
    def P(px, py):
        return (s + px * c - py * si, y + px * si + py * c)
    d.polygon([P(-150, -12), P(150, -12), P(160, 0), P(-160, 0)], fill=(128, 92, 58))
    d.polygon([P(-120, -12), P(90, -12), P(90, -50), P(-120, -50)], fill=STONE)
    d.polygon([P(90, -2), P(140, -2), P(140, -70), P(90, -70)], fill=STONE)
    a = ramp(t, 0.3, 0.7) * (1 - ramp(t, 4.0, 4.4))
    text_c(d, (W / 2, 200), '?', F_HUGE, A(AMBER, a))
    for j, (s_, t0) in enumerate((('NO WHEELS', 4.4), ('NO PACK ANIMALS', 5.2))):
        q = ramp(t, t0, t0 + 0.3) * (1 - ramp(t, 8.0, 8.4))
        if q > 0:
            text_c(d, (W / 2, 180 + j * 80), s_, F_MED, A(RED, q))
    a2 = ramp(t, 8.4, 8.8) * (1 - ramp(t, 11.4, 11.8))
    if a2 > 0:
        text_c(d, (W / 2, 200), 'SLEDGES AND WOODEN PLANKS?', F_MED, A(WHITE, a2))
    a3 = ramp(t, 11.8, 12.2)
    if a3 > 0:
        card(d, 560, 150, 1360, 260, a3)
        text_c(d, (W / 2, 205), 'HUNDREDS OF PEOPLE', F_MED, A(AMBER, a3))
    d.text((40, VB - 20), 'one possible method', font=F_SMALL, fill=(60, 54, 44), anchor='ls')
    top_label(img, 'UP TO THE HILLTOP')
    return img

CAP12 = [(0, 4.2, 'How they moved the pillars up to the hilltop is still unknown.', ['still', 'unknown.']),
         (4.2, 8.2, 'They had no wheels, and no animals to pull the loads.', ['no', 'wheels,']),
         (8.2, 11.6, 'Sledges and wooden planks are one possibility.', ['Sledges', 'planks']),
         (11.6, 15.0, 'Either way, it would have taken hundreds of people.', ['hundreds', 'of', 'people.']),
         (15.0, 19.5, 'At least the quarries were close: from under a hundred metres to about five hundred metres away.', ['hundred', 'metres'])]


# ---------- 13. feeding the builders ----------
def c13(t):
    img, d = new()
    a0 = 1 - ramp(t, 11.0, 11.4)
    if a0 > 0:
        bx0, by = 360, 640
        k = ease(ramp(t, 3.4, 5.0))
        Wbar = 1200
        d.rectangle([bx0, by - 90, bx0 + Wbar * k, by], fill=A((60, 70, 90), a0))
        d.rectangle([bx0, by - 90, bx0 + Wbar * 0.62 * k, by], fill=A(AMBER, a0))
        q = ramp(t, 6.0, 6.4) * a0
        d.text((bx0 + 20, by - 45), 'GAZELLE  60%+', font=F_MED, fill=A((20, 20, 20), q), anchor='lm')
        d.text((bx0 + Wbar - 20, by - 45), 'OTHER', font=F_LABEL, fill=A(WHITE, q), anchor='rm')
        q0 = ramp(t, 0.4, 0.9) * a0
        text_c(d, (W / 2, 280), 'TENS OF THOUSANDS', F_MED, A(WHITE, q0))
        text_c(d, (W / 2, 360), 'of wild animal bone fragments', F_LABEL, A(GREY, q0))
        d.text((bx0, by + 24), 'share of the bones found (Smithsonian)', font=F_SMALL, fill=A(GREY, a0), anchor='lt')
    a = ramp(t, 11.2, 11.6)
    if a > 0:
        d.rectangle([0, 600, W, VB], fill=A((44, 38, 30), a))
        for i in range(34):
            x = 80 + i * 52 + 10 * math.sin(i * 2.3)
            wheat(d, x, 640 + 20 * math.sin(i), 190 + 30 * math.sin(i * 1.7) + 6 * math.sin(t * 2 + i), int(255 * a))
        text_c(d, (W / 2, 250), 'WILD WHEAT AND BARLEY', F_MED, A(AMBER, a))
    top_label(img, 'FEEDING THE BUILDERS')
    return img

CAP13 = [(0, 3.0, 'And hundreds of workers have to eat.', ['eat.']),
         (3.0, 6.6, 'Excavators found tens of thousands of wild animal bones…', ['tens', 'of', 'thousands']),
         (6.6, 9.0, '…and more than sixty percent came from gazelles.', ['sixty', 'percent', 'gazelles.']),
         (9.0, 11.0, 'Others came from boar, sheep and red deer.', ['boar,', 'sheep', 'deer.']),
         (11.0, 14.5, 'Wild wheat and barley grew on the surrounding hills.', ['wheat', 'barley'])]


# ---------- 14. Schmidt's idea ----------
def c14(t):
    img, d = new()
    items = [('HOUSES', 0.6), ('HEARTHS', 1.6), ('RUBBISH PITS', 2.6)]
    a0 = 1 - ramp(t, 9.6, 10.0)
    for j, (s, t0) in enumerate(items):
        q = ramp(t, t0, t0 + 0.3) * a0
        if q > 0:
            y = 230 + j * 110
            d.text((760, y), s, font=F_MED, fill=A(WHITE, q), anchor='lm')
            d.line([640, y - 30, 700, y + 30], fill=A(RED, q), width=10)
            d.line([700, y - 30, 640, y + 30], fill=A(RED, q), width=10)
    a1 = ramp(t, 5.0, 5.4) * a0
    if a1 > 0:
        card(d, 460, 600, 1460, 720, a1)
        text_c(d, (W / 2, 660), 'A GATHERING PLACE FOR RITUALS?', F_MED, A(AMBER, a1))
    a2 = ramp(t, 10.0, 10.4)
    if a2 > 0:
        card(d, 260, 250, 1660, 615, a2)
        text_c(d, (W / 2, 350), '“First the temple,', F_HUGE, A(WHITE, a2))
        text_c(d, (W / 2, 465), 'then the city.”', F_HUGE, A(WHITE, a2))
        text_c(d, (W / 2, 578), 'Klaus Schmidt', F_LABEL, A(AMBER, a2))
    top_label(img, 'CHAPTER 4 · TEMPLE FIRST?')
    return img

CAP14 = [(0, 5, 'In his early digs, Schmidt found no houses, no hearths and no rubbish pits.', ['houses,', 'hearths', 'rubbish']),
         (5, 9.8, 'So he saw it as a gathering place for rituals, not a village.', ['rituals,', 'village.']),
         (9.8, 14.0, 'His summary became famous: first the temple, then the city.', ['temple,', 'city.'])]


# ---------- 15. the order flips ----------
def c15(t):
    img, d = new()
    labels = ['FARMING', 'VILLAGES', 'MONUMENTS']
    cols = [CYAN, WHITE, AMBER]
    k = ease(ramp(t, 7.0, 9.0))
    slots = [(-1, 0, 1), (0, 1, 2)]  # before / after positions of each label
    pos_before = [0, 1, 2]
    pos_after = [1, 2, 0]
    a = ramp(t, 0.2, 0.6)
    for i, s in enumerate(labels):
        p = lerp(pos_before[i], pos_after[i], k)
        x = 400 + p * 560
        lift = -170 * math.sin(math.pi * k) if i == 2 else 0
        y = 470 + lift
        d.rounded_rectangle([x - 245, y - 70, x + 245, y + 70], radius=20, fill=A((20, 28, 44), a), outline=A(cols[i], a), width=5)
        text_c(d, (x, y), s, F_BOX, A(cols[i], a))
    for j in range(2):
        x = 400 + j * 560 + 280
        d.polygon([(x - 18, 450), (x + 14, 470), (x - 18, 490)], fill=A(GREY, a * (1 - math.sin(math.pi * k))))
    q = ramp(t, 2.2, 2.6) * (1 - ramp(t, 6.6, 7.0))
    text_c(d, (W / 2, 220), 'THE USUAL STORY', F_LABEL, A(GREY, q))
    q2 = ramp(t, 9.0, 9.4)
    text_c(d, (W / 2, 220), 'GÖBEKLI TEPE?', F_MED, A(AMBER, q2))
    top_label(img, 'A STORY TURNED AROUND')
    return img

CAP15 = [(0, 2.2, 'That turned the usual story around.', ['usual', 'story']),
         (2.2, 7.0, 'The textbook order was farming first, then villages, then great monuments.', ['farming', 'first,']),
         (7.0, 10.5, 'Here, the monument seemed to come first.', ['monument', 'first.'])]


# ---------- 16. farming nearby ----------
def c16(t):
    cam = Cam(39.25, 37.40, 680)
    img = map_nolakes(cam, land=(36, 44, 40))
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = (float(v) for v in cam.xy(*SITE))
    pin(d, x, y, 0.0, t, 'GÖBEKLI TEPE', side='l')
    kx, ky = (float(v) for v in cam.xy(*KARACADAG))
    a = ramp(t, 3.0, 3.5)
    if a > 0:
        d.polygon([(kx - 90, ky + 40), (kx, ky - 50), (kx + 90, ky + 40)], fill=A((90, 84, 76), a))
        d.polygon([(kx - 26, ky - 24), (kx, ky - 50), (kx + 26, ky - 24)], fill=A((150, 144, 136), a))
        d.text((kx, ky + 60), 'KARACADAĞ', font=F_LABEL, fill=A(WHITE, a), anchor='mt')
        d.text((kx, ky + 104), 'wild einkorn', font=F_SMALL, fill=A(AMBER, a), anchor='mt')
        k = ease(ramp(t, 3.4, 5.0))
        n = 30
        for j in range(n):
            if j % 2 == 0 and j / n < k:
                x0, y0 = lerp(x, kx, j / n), lerp(y, ky, j / n)
                x1, y1 = lerp(x, kx, (j + 1) / n), lerp(y, ky, (j + 1) / n)
                d.line([x0, y0, x1, y1], fill=A(CYAN, a), width=5)
        q = ramp(t, 5.0, 5.4)
        mx, my = (x + kx) / 2, (y + ky) / 2
        d.text((mx + 30, my + 30), '≈ 100 km', font=F_LABEL, fill=A(CYAN, q), anchor='lt')
    nx, ny = (float(v) for v in cam.xy(*NEVALI))
    pin(d, nx, ny, 8.4, t, 'NEVALI ÇORI', side='r', col=CYAN)
    a2 = ramp(t, 9.0, 9.4)
    if a2 > 0:
        bx, by = 1560, 780
        card(d, bx - 260, by - 300, bx + 260, by, a2)
        for i in range(5):
            wheat(d, bx - 190 + i * 40, by - 30, 150 + 14 * math.sin(i * 1.7 + t * 2), int(255 * a2))
        d.text((bx + 20, by - 230), 'EARLY', font=F_LABEL, fill=A(AMBER, a2), anchor='lm')
        d.text((bx + 20, by - 188), 'DOMESTIC', font=F_LABEL, fill=A(AMBER, a2), anchor='lm')
        d.text((bx + 20, by - 146), 'WHEAT', font=F_LABEL, fill=A(AMBER, a2), anchor='lm')
        d.text((bx + 20, by - 90), '~500 years', font=F_SMALL, fill=A(WHITE, ramp(t, 12.0, 12.4)), anchor='lm')
        d.text((bx + 20, by - 56), 'after building began', font=F_SMALL, fill=A(WHITE, ramp(t, 12.0, 12.4)), anchor='lm')
    top_label(img, 'FARMING BEGINS NEARBY')
    return img

CAP16 = [(0, 2.6, 'And farming was beginning nearby.', ['farming']),
         (2.6, 5.2, 'Genetic studies trace domesticated einkorn wheat…', ['einkorn', 'wheat…']),
         (5.2, 9.0, '…to wild einkorn on the slopes of Karacadağ, about a hundred kilometres away.', ['Karacadağ,', 'hundred']),
         (9.0, 12.0, 'At nearby Nevalı Çori, some of the oldest domesticated wheat appears…', ['Nevalı', 'Çori,', 'oldest']),
         (12.0, 15.0, '…about five centuries after building began here.', ['five', 'centuries'])]


# ---------- 17. the farming question ----------
def c17(t):
    img, d = night(t, 0.3)
    enclosure(d, 960, 640, 420, 80, hk=1.5)
    k = ease(ramp(t, 0.5, 6.0))
    for i in range(40):
        x = 30 + i * 48 + 8 * math.sin(i * 2.1)
        if abs(x - 960) < 470:
            continue
        wheat(d, x, VB + 20, (60 + 140 * k) * (0.85 + 0.15 * math.sin(i * 1.3)) + 4 * math.sin(t * 2 + i))
    a = ramp(t, 7.0, 7.4)
    if a > 0:
        card(d, 400, 160, 1520, 280, a)
        text_c(d, (W / 2, 220), 'DID A MONUMENT HELP START FARMING?', F_MED, A(AMBER, a))
    top_label(img, "SCHMIDT'S IDEA", 1 - a)
    return img

CAP17 = [(0, 3.6, 'Schmidt believed that feeding the crowds who worked and gathered here…', ['feeding', 'crowds']),
         (3.6, 7.0, '…may have led people to start cultivating wild cereals.', ['cultivating', 'wild', 'cereals.']),
         (7.0, 10.0, 'Did a monument help start farming?', ['monument', 'farming?'])]


# ---------- 18. new team ----------
def c18(t):
    img, d = new()
    # excavation grid, top view
    gx0, gy0, cs = 420, 150, 120
    for i in range(10):
        for j in range(5):
            q = ramp(t, 3.0 + (i + j) * 0.08, 3.4 + (i + j) * 0.08)
            x, y = gx0 + i * cs, gy0 + j * cs
            dug = (i * 7 + j * 3) % 5 < 2
            if q > 0:
                d.rectangle([x + 6, y + 6, x + cs - 6, y + cs - 6], fill=A((70, 58, 44) if dug else (110, 96, 76), q))
    a = ramp(t, 0.2, 0.6) * (1 - ramp(t, 2.8, 3.2))
    if a > 0:
        d.rectangle([0, 110, W, VB], fill=(7, 11, 20, int(230 * a)))
        text_c(d, (W / 2, 420), '2014', F_BIG, A(WHITE, a))
    a2 = ramp(t, 3.4, 3.8)
    if a2 > 0:
        card(d, 360, 330, 1560, 560, a2)
        text_c(d, (W / 2, 410), 'LEE CLARE', F_MED, A(AMBER, a2))
        text_c(d, (W / 2, 490), 'German Archaeological Institute', F_LABEL, A(WHITE, a2))
    top_label(img, 'CHAPTER 5 · A NEW PICTURE')
    return img

CAP18 = [(0, 3.0, 'Klaus Schmidt died in 2014.', ['2014.']),
         (3.0, 8.0, 'A new team, led by Lee Clare of the German Archaeological Institute, kept digging…', ['Lee', 'Clare']),
         (8.0, 10.5, '…and the picture began to change.', ['change.'])]


# ---------- 19. houses, cistern, rainwater ----------
def c19(t):
    img, d = new()
    sky(d, VB, (12, 16, 28), (40, 46, 64))
    def sy(x):
        return 760 - 0.28 * (x - 200) if x > 200 else 760
    pts = [(x, sy(x)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=(92, 78, 60))
    enclosure(d, 380, 740, 200, 40, n=9, hk=1.6)
    a = ramp(t, 0.4, 0.8)
    for x in (1000, 1240, 1480):
        house(d, x, sy(x) + 10, 1.0, int(255 * a))
    d.text((1240, sy(1240) - 120), 'HOUSES?', font=F_LABEL, fill=A(WHITE, a), anchor='ms')
    a2 = ramp(t, 4.0, 4.4)
    if a2 > 0:
        px = 700
        d.ellipse([px - 110, sy(px) - 30, px + 110, sy(px) + 50], fill=A((50, 42, 34), a2))
        lvl = ease(ramp(t, 4.4, 8.0))
        d.ellipse([px - 90, sy(px) - 10 + 30 * (1 - lvl), px + 90, sy(px) + 40], fill=A((60, 130, 190), a2 * lvl))
        d.text((px, sy(px) + 80), 'CISTERN?', font=F_LABEL, fill=A(CYAN, a2), anchor='mt')
    a3 = ramp(t, 8.0, 8.4)
    if a3 > 0:
        cpts = [(x, sy(x) + 4) for x in range(1700, 760, -40)]
        d.line(cpts, fill=A((60, 120, 170), a3), width=16)
        d.line(cpts, fill=A((110, 190, 240), a3), width=6)
        d.text((1640, sy(1640) + 60), 'RAINWATER CHANNEL', font=F_LABEL, fill=A(CYAN, a3), anchor='mt')
        rng = np.random.default_rng(int(t * 12))
        for _ in range(90):
            x = rng.uniform(0, W); y = rng.uniform(120, 700)
            d.line([x, y, x - 6, y + 26], fill=(150, 190, 230, 140), width=2)
    top_label(img, 'SIGNS OF DAILY LIFE')
    return img

CAP19 = [(0, 4, 'Smaller rectangular buildings up the slope now look like houses.', ['houses.']),
         (4, 8, 'A large pit carved into the bedrock may have been a cistern.', ['cistern.']),
         (8, 12.5, 'And a carved channel nearby was likely used to collect rainwater.', ['rainwater.']),
         (12.5, 17.0, 'Deep test trenches turned up hearths, rubbish heaps and stone tools: signs of everyday life.', ['hearths,', 'everyday', 'life.'])]


# ---------- 20. grinding tools ----------
def c20(t):
    img, d = new()
    k = ramp(t, 0.4, 3.6)
    n = int(8000 * ease(k))
    cols, rows = 16, 5
    shown = int(cols * rows * ease(k))
    for i in range(shown):
        x = 240 + (i % cols) * 96
        y = 380 + (i // cols) * 70
        grindstone(d, x, y, 0.5)
    a0 = 1 - ramp(t, 9.0, 9.4)
    card(d, 610, 130, 1310, 330, a0)
    text_c(d, (W / 2, 205), f'{n:,}+' if n >= 8000 else f'{n:,}', F_HUGE, A(WHITE, a0))
    text_c(d, (W / 2, 300), 'grinding tools studied', F_LABEL, A(GREY, a0))
    a = ramp(t, 4.4, 4.8) * a0
    if a > 0:
        card(d, 560, 720, 1360, 810, a)
        text_c(d, (W / 2, 765), 'GRAINS AND LEGUMES', F_MED, A(AMBER, a))
    a2 = ramp(t, 9.0, 9.4)
    if a2 > 0:
        d.rectangle([0, 110, W, VB], fill=(7, 11, 20, int(225 * a2)))
        vx, vy = 960, 560
        d.polygon([(vx - 220, vy - 160), (vx + 220, vy - 160), (vx + 170, vy + 120), (vx - 170, vy + 120)], fill=A((150, 140, 124), a2))
        d.ellipse([vx - 220, vy - 190, vx + 220, vy - 130], fill=A((110, 102, 90), a2))
        d.ellipse([vx - 190, vy - 180, vx + 190, vy - 140], fill=A((190, 160, 100), a2))
        text_c(d, (520, 400), 'PORRIDGE?', F_MED, A(AMBER, a2))
        text_c(d, (1400, 400), 'EARLY BEER?', F_MED, A(CYAN, ramp(t, 11.5, 11.9)))
        d.text((vx, vy + 150), 'stone vessel (simplified)', font=F_SMALL, fill=A(GREY, a2), anchor='mt')
    top_label(img, 'FOOD ON A LARGE SCALE')
    return img

CAP20 = [(0, 4.4, 'Researchers have studied more than 8,000 grinding tools from the site.', ['8,000', 'grinding']),
         (4.4, 9.0, 'They were used to process grains and legumes, on a large scale.', ['grains', 'legumes,']),
         (9.0, 14.0, 'Residues in stone vessels hint at porridge, and perhaps an early kind of beer.', ['porridge,', 'beer.'])]


# ---------- 21. buried on purpose, or landslides? ----------
def c21(t):
    img, d = new()
    sky(d, 300, (8, 12, 24), (34, 40, 62))
    def ground(x):
        return 300 + 0.12 * (W - x)
    pts = [(x, ground(x)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=(84, 70, 54))
    for i in range(4):
        d.line([(x, ground(x) + 90 + i * 100) for x in range(-20, W + 40, 40)], fill=(74, 62, 48), width=4)
    # buried ring (cross-section): wall stubs and pillars
    by = 740
    d.rectangle([600, by - 10, 1320, by + 10], fill=(58, 50, 42))
    lean = 0.0
    if t > 6.5:
        lean = 0.12 * ease(ramp(t, 7.0, 9.0)) * (1 - ease(ramp(t, 10.0, 12.0))) + 0.08 * ease(ramp(t, 13.2, 14.5))
    for x, h in ((660, 260), (820, 260), (930, 340), (1010, 340), (1120, 260), (1260, 260)):
        c, s = math.cos(-lean), math.sin(-lean)
        poly = [(-h * 0.085, 0), (h * 0.085, 0), (h * 0.085, -h * 0.83), (h * 0.22, -h * 0.83), (h * 0.22, -h), (-h * 0.22, -h), (-h * 0.22, -h * 0.83), (-h * 0.085, -h * 0.83)]
        d.polygon([(x + px * c - py * s, by + px * s + py * c) for px, py in poly], fill=STONE)
    a = ramp(t, 0.3, 0.7) * (1 - ramp(t, 4.4, 4.8))
    if a > 0:
        card(d, 560, 150, 1360, 250, a)
        text_c(d, (W / 2, 200), 'BURIED ON PURPOSE?', F_MED, A(AMBER, a))
        for i in range(6):
            q = ((t * 0.7 + i / 6) % 1)
            x = 700 + i * 100
            d.ellipse([x - 14, 300 + q * 300 - 14, x + 14, 300 + q * 300 + 14], fill=A((120, 100, 78), a))
    a2 = ramp(t, 4.8, 5.2) * (1 - ramp(t, 9.6, 10.0))
    if a2 > 0:
        card(d, 460, 150, 1460, 250, a2)
        text_c(d, (W / 2, 200), 'LANDSLIDES AND COLLAPSE?', F_MED, A(CYAN, a2))
        k = ease(ramp(t, 5.0, 8.0))
        for i in range(14):
            x = lerp(1800, 1350, k) + i * 30 + 20 * math.sin(i * 3)
            yy = ground(x) + 20 + (i % 4) * 30
            d.ellipse([x - 18, yy - 12, x + 18, yy + 12], fill=A((130, 108, 84), a2))
    a3 = ramp(t, 10.0, 10.4) * (1 - ramp(t, 12.8, 13.2))
    if a3 > 0:
        card(d, 460, 150, 1460, 250, a3)
        text_c(d, (W / 2, 200), 'REPAIRED AND REBUILT', F_MED, A(WHITE, a3))
    a4 = ramp(t, 13.2, 13.6)
    if a4 > 0:
        card(d, 360, 150, 1560, 250, a4)
        text_c(d, (W / 2, 200), 'PILLARS LEANING THE SAME WAY', F_MED, A(CYAN, a4))
    d.text((40, VB - 20), 'simplified cross-section', font=F_SMALL, fill=(60, 50, 40), anchor='ls')
    top_label(img, 'HOW WAS IT BURIED?')
    return img

CAP21 = [(0, 4.8, 'Schmidt thought the rings had been buried on purpose.', ['buried', 'purpose.']),
         (4.8, 9.6, 'The new team sees signs of landslides and collapse instead…', ['landslides', 'collapse']),
         (9.6, 13.0, '…with buildings repaired and rebuilt again and again.', ['repaired', 'rebuilt']),
         (13.0, 17.0, 'The walls are most damaged on the uphill side, and many central pillars lean the same way.', ['uphill', 'lean'])]


# ---------- 22. ritual centre or village? ----------
def c22(t):
    img, d = new()
    d.line([960, 150, 960, VB - 20], fill=(40, 50, 70), width=4)
    a = ramp(t, 0.1, 0.5)
    enclosure(d, 480, 770, 300, 50, a=int(255 * a), n=9, hk=1.4)
    text_c(d, (480, 260), 'RITUAL CENTRE?', F_MED, A(AMBER, a))
    for i, x in enumerate((1240, 1460, 1680)):
        house(d, x, 785, 1.0, int(255 * ramp(t, 0.5 + i * 0.2, 0.8 + i * 0.2)))
    grindstone(d, 1360, 812, 0.6, int(255 * a))
    text_c(d, (1440, 260), 'VILLAGE?', F_MED, A(CYAN, a))
    a2 = ramp(t, 4.0, 4.4) * (1 - ramp(t, 12.0, 12.4))
    if a2 > 0:
        card(d, 240, 310, 1680, 540, a2)
        text_c(d, (W / 2, 380), '“not a site for cults and death,', F_MED, A(WHITE, a2))
        text_c(d, (W / 2, 455), 'but a full settlement”', F_MED, A(WHITE, a2))
        text_c(d, (W / 2, 510), 'a member of the new excavation team (Archaeology magazine, 2021)', F_SMALL, A(GREY, a2))
    a3 = ramp(t, 12.4, 12.8)
    if a3 > 0:
        card(d, 660, 380, 1260, 480, a3, outline=RED)
        text_c(d, (W / 2, 430), 'STILL DEBATED', F_MED, A(RED, a3))
    top_label(img, 'WHAT WAS IT FOR?')
    return img

CAP22 = [(0, 4, 'So was Göbekli Tepe a ritual centre, or a village?', ['ritual', 'centre,', 'village?']),
         (4, 9, 'One member of the new team calls it "not a site for cults and death, but a full settlement".', ['full', 'settlement".']),
         (9, 15, 'Others still see a special gathering place. Perhaps it was both. The debate goes on.', ['both.', 'debate'])]


# ---------- 23. not alone ----------
def c23(t):
    cam = Cam(39.12, 37.25, 1500)
    img = map_nolakes(cam, land=(40, 44, 50))
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = (float(v) for v in cam.xy(*SITE))
    pin(d, x, y, 0.0, t, 'GÖBEKLI TEPE', side='l')
    ux, uy = (float(v) for v in cam.xy(*URFA))
    d.ellipse([ux - 9, uy - 9, ux + 9, uy + 9], fill=CYAN)
    d.text((ux - 22, uy + 12), 'Şanlıurfa', font=F_SMALL, fill=CYAN, anchor='rm')
    kx, ky = (float(v) for v in cam.xy(*KARAHAN))
    pin(d, kx, ky, 2.4, t, 'KARAHAN TEPE', side='r')
    a = ramp(t, 6.0, 6.4)
    if a > 0:
        card(d, 560, 150, 1360, 290, a)
        text_c(d, (W / 2, 200), '12+ SITES', F_MED, A(AMBER, a))
        text_c(d, (W / 2, 260), 'with similar round buildings and T-shaped pillars', F_LABEL, A(WHITE, a))
    top_label(img, 'CHAPTER 6 · STILL UNDER THE HILLS')
    return img

CAP23 = [(0, 2.4, 'And Göbekli Tepe is not alone.', ['not', 'alone.']),
         (2.4, 6.0, 'At Karahan Tepe, to the south-east, there are similar T-shaped pillars.', ['Karahan', 'Tepe,']),
         (6.0, 11.0, 'Archaeologists have found at least a dozen sites with round buildings and T-shaped pillars.', ['dozen', 'sites']),
         (11.0, 15.0, 'Göbekli Tepe may not even hold the oldest of these pillars.', ['oldest'])]


# ---------- 24. buried rings, 10% ----------
def c24(t):
    img, d = new()
    sky(d, 420, (8, 12, 24), (34, 40, 62))
    def top(x):
        return 420 - 220 * math.exp(-((x - 960) / 620) ** 2)
    pts = [(x, top(x)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=(84, 70, 54))
    for i in range(4):
        d.line([(x, top(x) + 90 + i * 90) for x in range(-20, W + 40, 40)], fill=(74, 62, 48), width=4)
    for cx, cy in ((520, 600), (660, 690)):
        enclosure(d, cx, cy, 90, 24, n=7)
    shown = []
    for row, y in enumerate((440, 540, 640, 740)):
        for col in range(12):
            x = 200 + col * 135 + (66 if row % 2 else 0) + 14 * math.sin(row * 3 + col * 7)
            if y < top(x) + 70 or x > 1800:
                continue
            if any(math.hypot(x - a, (y - b) * 2) < 190 for a, b in ((520, 600), (660, 690))):
                continue
            if len(shown) < 16:
                shown.append((x, y))
    for i, (x, y) in enumerate(shown):
        q = ramp(t, 0.6 + i * 0.2, 0.9 + i * 0.2)
        if q > 0:
            for j in range(16):
                ang = 2 * math.pi * j / 16
                px, py = x + 50 * math.cos(ang), y + 17 * math.sin(ang)
                d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=A(CYAN, q * 0.9))
    if 0.4 < t < 4.4:
        sx = lerp(100, 1820, ramp(t, 0.4, 4.4))
        d.line([sx, 200, sx, VB], fill=CYAN + (90,), width=6)
    a = ramp(t, 4.0, 4.4) * (1 - ramp(t, 5.8, 6.2))
    text_c(d, (W / 2, 150), '16+ MORE RINGS?', F_MED, A(CYAN, a))
    a2 = ramp(t, 6.2, 6.6)
    if a2 > 0:
        cx, cy, r = W / 2, 160, 0
        card(d, 560, 120, 1360, 210, a2)
        text_c(d, (W / 2, 165), 'ONLY ABOUT 10% EXCAVATED', F_MED, A(AMBER, a2))
    d.text((W - 40, VB - 20), 'illustration of survey results', font=F_SMALL, fill=(60, 50, 40), anchor='rs')
    top_label(img, 'UNDER THE HILL')
    return img

CAP24 = [(0, 6, 'Under Göbekli Tepe itself, surveys suggest at least 16 more rings still lie buried.', ['16', 'buried.']),
         (6, 10, 'And only about a tenth of the site has been excavated.', ['tenth'])]


# ---------- 25. ending ----------
def c25(t):
    img, d = night(t, 0.22)
    enclosure(d, 960, 700, 520 + 8 * t, 110 + 2 * t, ph=t * 0.03, hk=1.6)
    a = ramp(t, 0.3, 0.7) * (1 - ramp(t, 4.0, 4.4))
    if a > 0:
        card(d, 560, 180, 1360, 340, a)
        text_c(d, (W / 2, 240), 'UNESCO WORLD HERITAGE', F_MED, A(AMBER, a))
        text_c(d, (W / 2, 305), 'since 2018', F_LABEL, A(WHITE, a))
    a2 = ramp(t, 4.4, 4.8) * (1 - ramp(t, 10.4, 10.8))
    if a2 > 0:
        text_c(d, (W / 2, 250), 'STILL KEEPING ITS SECRETS', F_MED, A(WHITE, a2))
    a3 = ramp(t, 10.8, 11.2)
    if a3 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(190 * a3)))
        text_c(d, (W / 2, 380), 'FOLLOW', F_HUGE, A(WHITE, a3))
        text_c(d, (W / 2, 500), 'for more unexplained history', F_MED, A(AMBER, a3))
    top_label(img, 'GÖBEKLI TEPE', 1 - a3)
    return img

CAP25 = [(0, 4.2, 'In 2018, UNESCO made it a World Heritage Site.', ['2018,', 'UNESCO']),
         (4.2, 10.6, 'Eleven and a half thousand years on, this hill still keeps most of its secrets.', ['secrets.'])]


SCENES = [
    ('c01', c01, 18.5, CAP01), ('c02', c02, 7.0, CAP02), ('c03', c03, 9.5, CAP03), ('c04', c04, 14.5, CAP04),
    ('c05', c05, 17.0, CAP05), ('c06', c06, 11.5, CAP06), ('c07', c07, 12.5, CAP07), ('c08', c08, 12.5, CAP08),
    ('c09', c09, 16.5, CAP09), ('c10', c10, 12.5, CAP10), ('c11', c11, 12.5, CAP11), ('c12', c12, 19.5, CAP12),
    ('c13', c13, 14.5, CAP13), ('c14', c14, 14.0, CAP14), ('c15', c15, 10.5, CAP15), ('c16', c16, 15.0, CAP16),
    ('c17', c17, 10.0, CAP17), ('c18', c18, 10.5, CAP18), ('c19', c19, 17.0, CAP19), ('c20', c20, 14.0, CAP20),
    ('c21', c21, 17.0, CAP21), ('c22', c22, 15.0, CAP22), ('c23', c23, 15.0, CAP23), ('c24', c24, 10.0, CAP24),
    ('c25', c25, 14.0, CAP25),
]

_GT = 'Gerbeckly Teppeh'
SPOKEN = {
    CAP01[0][2]: 'About eleven and a half thousand years ago, on a hilltop in what is now south-eastern Turkey,',
    CAP01[1][2]: 'people raised giant stone pillars, and set them in great rings.',
    CAP02[0][2]: f'This is {_GT}, and the story of why it still puzzles archaeologists.',
    CAP03[0][2]: f'{_GT} lies in the Germoosh mountains, just outside the city of Shanlee-oorfa.',
    CAP04[0][2]: 'In the nineteen-sixties, anthropologists from the University of Chicago and Istanbul University surveyed it.',
    CAP04[2][2]: 'and assumed the mound was nothing more than an abandoned medieval cemetery.',
    CAP05[0][2]: 'In nineteen ninety-four, German archaeologist Klaus Schmidt read their report,',
    CAP05[1][2]: 'and went to see the hill for himself.',
    CAP05[4][2]: 'with the German Archaeological Institute, and the Shanlee-oorfa Museum.',
    CAP06[2][2]: 'and in the centre of each ring, stood two even taller pillars.',
    CAP07[1][2]: 'the two central pillars stand five and a half metres tall.',
    CAP08[2][2]: 'but they are always shown without faces.',
    CAP09[0][2]: 'Building began around nine thousand six hundred B.C., and the site was used until about eight thousand two hundred B.C.',
    CAP09[1][2]: 'That is roughly six thousand years before Stonehenge,',
    CAP09[2][2]: 'and about seven thousand years before the Great Pyramid of Giza.',
    CAP10[2][2]: 'and probably levered it free with wooden beams and wedges.',
    CAP13[1][2]: 'Excavators found tens of thousands of wild animal bones,',
    CAP13[2][2]: 'and more than sixty percent came from gazelles.',
    CAP16[1][2]: 'Genetic studies trace domesticated einkorn wheat,',
    CAP16[2][2]: 'to wild einkorn on the slopes of Karajadah, about a hundred kilometres away.',
    CAP16[3][2]: 'At nearby Nevaluh Chori, some of the oldest domesticated wheat appears,',
    CAP16[4][2]: 'about five centuries after building began here.',
    CAP17[0][2]: 'Schmidt believed that feeding the crowds who worked and gathered here,',
    CAP17[1][2]: 'may have led people to start cultivating wild cereals.',
    CAP18[0][2]: 'Klaus Schmidt died in twenty fourteen.',
    CAP18[1][2]: 'A new team, led by Lee Clare of the German Archaeological Institute, kept digging,',
    CAP18[2][2]: 'and the picture began to change.',
    CAP20[0][2]: 'Researchers have studied more than eight thousand grinding tools from the site.',
    CAP21[2][2]: 'with buildings repaired and rebuilt, again and again.',
    CAP22[0][2]: f'So was {_GT} a ritual centre, or a village?',
    CAP22[1][2]: 'One member of the new team calls it, not a site for cults and death, but a full settlement.',
    CAP23[0][2]: f'And {_GT} is not alone.',
    CAP23[1][2]: 'At Karahan Teppeh, to the south-east, there are similar T-shaped pillars.',
    CAP24[0][2]: f'Under {_GT} itself, surveys suggest at least sixteen more rings still lie buried.',
    CAP09[3][2]: 'As Schmidt put it: we are six thousand years before the invention of writing here.',
    CAP11[2][2]: f'It is the largest pillar found at {_GT} so far.',
    CAP23[3][2]: f'{_GT} may not even hold the oldest of these pillars.',
    CAP25[0][2]: 'In twenty eighteen, UNESCO made it a World Heritage Site.',
}


def SFX(tr, G):
    tr.wind([(0, 0.9), (G('c02', 0), 0.7), (G('c03', 0), 0.5), (G('c06', 0), 0.4), (G('c10', 0), 0.6),
             (G('c13', 0), 0.4), (G('c14', 0), 0.3), (G('c17', 0), 0.8), (G('c18', 0), 0.4), (G('c21', 0), 0.5),
             (G('c23', 0), 0.4), (G('c25', 0), 0.9), (G('c25', 13.0), 0.8), (G('c25', 14.0), 0.0)])
    # pillars rising in the cold open
    tr.rumble(G('c01', 0.5), G('c01', 6.0), 0.3)
    for i in range(0, 14, 2):
        tr.boom(G('c01', 2.2 + 0.22 * i), 0.16, 1.2)
    tr.boom(G('c01', 5.4), 0.32, 2.0)
    tr.whoosh(G('c03', 0.0), G('c03', 4.5), 0.12, 300, 1200)
    # digging
    tr.snaps(G('c05', 11.4), G('c05', 15.0), 30, 0.12)
    tr.rumble(G('c07', 0.2), G('c07', 2.0), 0.2)
    tr.boom(G('c07', 2.0), 0.28, 1.6)
    # stone chipping in the quarry, then a groan of wood
    tr.snaps(G('c10', 3.6), G('c10', 7.6), 70, 0.18)
    tr.rumble(G('c10', 9.0), G('c10', 11.0), 0.15)
    tr.rumble(G('c12', 0.5), G('c12', 14.0), 0.08)
    tr.whoosh(G('c15', 7.0), G('c15', 9.0), 0.12, 400, 1600)
    tr.snaps(G('c18', 3.0), G('c18', 7.0), 20, 0.1)
    # rain and running water
    tr.waves(G('c19', 8.0), G('c19', 12.5), 0.12)
    tr.gurgle(G('c19', 4.4), G('c19', 8.0), 0.12)
    # landslide
    tr.rumble(G('c21', 5.0), G('c21', 8.5), 0.3)
    tr.snaps(G('c21', 5.0), G('c21', 8.0), 30, 0.12)
    tr.whoosh(G('c24', 0.4), G('c24', 4.4), 0.08, 300, 1000)
