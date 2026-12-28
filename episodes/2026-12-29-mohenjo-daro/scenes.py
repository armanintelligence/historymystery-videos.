"""Episode: Mohenjo-daro. A 4,500-year-old city with covered drains and some 700 wells. Why did it empty?
Visuals: three real photos (all CC BY-SA 3.0, no people, animals or figures in frame):
a narrow lane between brick walls (Soban), a street (Saqib Qayyum) and the Great Bath (Saqib Qayyum).
Plus a drawn map zoom to the Indus, a grid city rising with a population counter, a drain cross-section with a
well counter, a simplified summer-monsoon trend chart, a drying river, a migration map and a loop back to the lane.
Never the 'Dancing Girl' or 'Priest-King' figures, no seals. See photos/2026-12-29-mohenjo-daro/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

BRICK = (176, 120, 84)
BRICK_D = (120, 80, 56)
SAND = (120, 96, 70)
RIVER = (60, 140, 200)
RED = (255, 80, 70)
GREEN = (90, 170, 100)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-29-mohenjo-daro')
P_LANE = os.path.join(PH, 'lanes.jpg')
P_STREET = os.path.join(PH, 'street2.jpg')
P_BATH = os.path.join(PH, 'bath.jpg')
MOHEN = (68.133, 27.325)
HARAPPA = (72.86, 30.63)
KARACHI = (67.01, 24.86)
FOOTHILLS = (76.6, 30.6)
# Approximate course of the Indus (the map data here has no South Asian rivers)
INDUS = [(72.2, 33.9), (71.6, 32.5), (71.1, 31.2), (70.9, 30.0), (70.4, 28.9), (69.6, 28.4), (68.9, 27.7),
         (68.45, 27.55), (68.22, 27.3), (68.25, 26.9), (67.9, 26.4), (68.2, 25.9), (68.37, 25.4), (68.1, 24.7), (67.5, 24.0)]


def draw_indus(d, cam, w=6, a=230):
    pts = [tuple(float(v) for v in cam.xy(lo, la)) for lo, la in INDUS]
    d.line(pts, fill=RIVER + (a,), width=w, joint='curve')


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
    d.rounded_rectangle([50, y0, W - 50, y1], radius=30, fill=(0, 0, 0, int(150 * a)))


def bricks(d, x0, y0, x1, y1, fill=BRICK, bw=44, bh=18, a=255):
    """Running-bond brick fill of a rectangle."""
    r = 0
    y = y0
    while y < y1:
        off = bw // 2 if r % 2 else 0
        x = x0 - off
        while x < x1:
            xa, xb = max(x, x0), min(x + bw - 2, x1)
            if xb > xa:
                sh = 1.0 - 0.07 * ((r * 5 + int(x) // bw) % 3)
                d.rectangle([xa, y, xb, min(y + bh - 2, y1)], fill=tuple(int(v * sh) for v in fill) + (a,))
            x += bw
        y += bh
        r += 1


# ---------- S1: hook (real photo of a narrow lane) ----------
def s1(t):
    img = photo(P_LANE, t, 4.5, zoom=(1.0, 1.22), pan=(0.5, 0.55, 0.5, 0.42), dim=0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.4:
        box(d, 480, 900)
        shadow_text(d, (W / 2, 610), 'SEWERS', fit_font(d, 'SEWERS', 960, 190), WHITE)
        shadow_text(d, (W / 2, 790), '4,500 YEARS AGO', fit_font(d, '4,500 YEARS AGO', 960, 130), AMBER)
    else:
        a = ramp(t, 2.4, 2.55)
        sc = 1 + 0.25 * (1 - ease(ramp(t, 2.4, 2.7)))
        box(d, 500, 880, a)
        shadow_text(d, (W / 2, 620), 'THEN IT', fit_font(d, 'THEN IT', 940, int(150 * sc)), WHITE, a)
        shadow_text(d, (W / 2, 780), 'EMPTIED', fit_font(d, 'EMPTIED', 940, int(170 * sc)), RED, a)
    top_label(img, 'UNEXPLAINED FILES #35')
    return img

CAPS1 = [(0, 4.5, '4,500 years ago, this city had covered drains. Then it emptied.',
          ['4,500', 'covered', 'drains.', 'emptied.'])]


# ---------- S2: map zoom to Mohenjo-daro on the Indus ----------
def s2(t):
    k = ease(ramp(t, 0.0, 3.4))
    s = math.exp(lerp(math.log(30), math.log(260), k))
    lon0 = lerp(78.0, MOHEN[0] + 0.4, ease(ramp(t, 0.0, 2.4)))
    lat0 = lerp(22.0, MOHEN[1] + 0.3, ease(ramp(t, 0.0, 2.4)))
    cam = Cam(lon0, lat0, s)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_indus(d, cam, int(lerp(3, 9, k)))
    for (lon, lat), lab, col, al in ((MOHEN, 'MOHENJO-DARO', AMBER, ramp(t, 2.3, 2.6)),):
        x, y = cam.xy(lon, lat); x, y = float(x), float(y)
        if not (-200 < x < W + 200 and -200 < y < H + 200):
            continue
        if col == AMBER:
            arr = to_arr(img); glow(arr, x, y, 50, AMBER, 0.6); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
            rr = 16 + 6 * math.sin(t * 8)
        else:
            rr = 10
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (240,))
        if al > 0:
            shadow_text(d, (x, y + (-50 if col == WHITE else 70)), lab, F_LABEL, col, al)
    ia = ramp(t, 2.8, 3.1)
    if ia > 0:
        x, y = cam.xy(69.2, 26.6)
        shadow_text(d, (float(x), float(y)), 'INDUS RIVER', F_SMALL, CYAN, ia)
    shadow_text(d, (W / 2, 300), 'SOUTH ASIA', fit_font(d, 'SOUTH ASIA', 960, 120), WHITE, ramp(t, 0.1, 0.4) * (1 - ramp(t, 1.6, 1.9)))
    shadow_text(d, (W / 2, 300), 'SINDH, PAKISTAN', fit_font(d, 'SINDH, PAKISTAN', 960, 110), WHITE, ramp(t, 1.9, 2.2))
    top_label(img, 'THE INDUS VALLEY')
    return img

CAPS2 = [(0, 4.5, 'This is Mohenjo-daro, beside the Indus River in Pakistan.', ['Mohenjo-daro,', 'Indus', 'Pakistan.'])]


# ---------- S3: the grid city rises ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # ground
    d.rectangle([90, 520, 990, 1130], fill=(36, 34, 36))
    # citadel mound on the west
    ca = ramp(t, 0.2, 0.6)
    d.rounded_rectangle([110, 560, 330, 1100], radius=20, fill=(70, 56, 44, int(255 * ca)))
    shadow_text(d, (220, 1060), 'CITADEL', F_SMALL, WHITE, ca)
    # lower town blocks appear one by one on a north-south grid
    n = int(20 * ease(ramp(t, 0.4, 3.2)))
    i = 0
    for r in range(5):
        for c in range(4):
            if i >= n:
                break
            x0 = 380 + c * 150
            y0 = 560 + r * 110
            d.rectangle([x0, y0, x0 + 120, y0 + 84], fill=BRICK + (255,))
            d.rectangle([x0 + 10, y0 + 10, x0 + 50, y0 + 40], fill=BRICK_D + (255,))
            i += 1
    # streets glow
    sa = ramp(t, 3.0, 3.4)
    if sa > 0:
        for c in range(5):
            x = 380 + c * 150 - 15
            d.line([x, 550, x, 1110], fill=CYAN + (int(150 * sa),), width=4)
    # north arrow
    d.polygon([(940, 470), (920, 510), (960, 510)], fill=WHITE + (200,))
    d.text((940, 445), 'N', font=F_SMALL, fill=WHITE + (200,), anchor='mm')
    pop = int(lerp(0, 40000, ease(ramp(t, 0.2, 3.0))))
    shadow_text(d, (W / 2, 300), f'{pop:,}', fit_font(d, '40,000', 900, 200), AMBER)
    shadow_text(d, (W / 2, 420), 'PEOPLE, OR MORE (EST.)', F_LABEL, WHITE, ramp(t, 2.6, 2.9))
    top_label(img, 'AROUND 2500 BC')
    return img

CAPS3 = [(0, 5.0, 'Around 2500 BC, some 40,000 people may have lived here.', ['2500', 'BC,', '40,000'])]


# ---------- S4: grid streets (real photo) ----------
def s4(t):
    img = photo(P_STREET, t, 5.0, zoom=(1.05, 1.25), pan=(0.45, 0.6, 0.5, 0.5), dim=0.85)
    d = ImageDraw.Draw(img, 'RGBA')
    items = [('STREETS ON A GRID', WHITE, 0.3), ('BAKED BRICK', AMBER, 1.2), ('DRAINS UNDERNEATH', CYAN, 2.1)]
    box(d, 230, 230 + 90 * len(items) + 40, ramp(t, 0.1, 0.4))
    for i, (s_, col, t0) in enumerate(items):
        q = ramp(t, t0, t0 + 0.3)
        shadow_text(d, (W / 2 - (1 - ease(q)) * 200, 300 + i * 90), s_, F_MED, col, q)
    top_label(img, 'REAL PHOTO · MOHENJO-DARO')
    return img

CAPS4 = [(0, 5.0, 'Its streets ran on a grid, built of baked brick.', ['grid,', 'baked', 'brick.'])]


# ---------- S5: drains and wells cross-section ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    ground = 760
    d.rectangle([60, ground, 1020, 1160], fill=SAND)
    # two houses either side of a street
    bricks(d, 80, 520, 420, ground)
    bricks(d, 660, 520, 1000, ground)
    d.rectangle([150, 620, 230, ground], fill=(30, 22, 16))
    d.rectangle([850, 620, 930, ground], fill=(30, 22, 16))
    # bathroom outflow pipe from house to street drain
    pa = ramp(t, 0.6, 1.2)
    d.line([380, ground - 20, 470, ground + 40], fill=BRICK_D + (int(255 * pa),), width=14)
    # covered drain under the street
    bricks(d, 450, ground + 20, 630, ground + 150, fill=BRICK_D)
    d.rectangle([480, ground + 40, 600, ground + 130], fill=(20, 26, 36))
    wa = ramp(t, 1.0, 1.6)
    flow = (t * 120) % 60
    for k in range(3):
        y = ground + 70 + k * 20
        d.line([480, y, 600, y], fill=RIVER + (int(160 * wa),), width=6)
        for xx in range(480 + int(flow), 600, 60):
            d.ellipse([xx - 4, y - 4, xx + 4, y + 4], fill=WHITE + (int(200 * wa),))
    # removable cover stones
    lift = 30 * max(0, math.sin(min(max(t - 2.0, 0), 1.0) * math.pi))
    for k in range(3):
        d.rectangle([452 + k * 60, ground + 2 - lift * (k == 1), 506 + k * 60, ground + 22 - lift * (k == 1)], fill=(200, 160, 110))
    shadow_text(d, (W / 2, ground - 60), 'REMOVABLE COVERS', F_SMALL, WHITE, ramp(t, 2.0, 2.3))
    # a well in the right house
    d.rectangle([700, ground, 760, 1150], fill=(18, 22, 30))
    d.rectangle([706, 1050, 754, 1150], fill=RIVER + (200,))
    wells = int(lerp(0, 700, ease(ramp(t, 2.4, 4.4))))
    shadow_text(d, (W / 2, 300), 'COVERED DRAINS', fit_font(d, 'COVERED DRAINS', 940, 120), CYAN, ramp(t, 0.1, 0.4))
    shadow_text(d, (W / 2, 430), f'~{wells} WELLS', F_MED, AMBER, ramp(t, 2.4, 2.6))
    top_label(img, 'UNDER THE STREETS')
    return img

CAPS5 = [(0, 5.5, 'Covered drains ran under the streets, and some 700 wells supplied water.',
          ['Covered', 'drains', '700', 'wells'])]


# ---------- S6: the Great Bath (real photo) ----------
def s6(t):
    img = photo(P_BATH, t, 5.5, zoom=(1.0, 1.25), pan=(0.5, 0.45, 0.5, 0.5), dim=0.82)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.1, 0.4)
    box(d, 230, 400, a)
    shadow_text(d, (W / 2, 315), 'THE GREAT BATH', fit_font(d, 'THE GREAT BATH', 900, 110), WHITE, a)
    items = [('ABOUT 12 m × 7 m', AMBER, 1.2), ('2.4 m DEEP', WHITE, 2.0), ('SEALED WITH TAR', CYAN, 2.8)]
    for i, (s_, col, t0) in enumerate(items):
        q = ramp(t, t0, t0 + 0.3)
        if q <= 0:
            continue
        y = 820 + i * 110
        d.rounded_rectangle([200, y - 46, 880, y + 46], radius=22, fill=(0, 0, 0, int(170 * q)), outline=col + (int(255 * q),), width=4)
        shadow_text(d, (W / 2 + (1 - ease(q)) * 200, y), s_, F_LABEL, col, q)
    top_label(img, 'REAL PHOTO · THE GREAT BATH')
    return img

CAPS6 = [(0, 5.5, 'At its heart: the Great Bath, a brick pool sealed with natural tar.', ['Great', 'Bath,', 'tar.'])]


# ---------- S7: the summer monsoon weakens (simplified trend) ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    x0, x1, yb, yt = 140, 960, 1080, 600
    d.line([x0, yb, x1, yb], fill=GREY + (220,), width=4)
    d.line([x0, yb, x0, yt - 40], fill=GREY + (220,), width=4)
    for fx, lab in ((0.0, '3000 BC'), (0.33, '2500'), (0.67, '2000'), (1.0, '1500 BC')):
        x = x0 + fx * (x1 - x0)
        d.line([x, yb, x, yb + 12], fill=GREY + (220,), width=3)
        d.text((x, yb + 40), lab, font=F_SMALL, fill=GREY + (255,), anchor='mm')
    k = ease(ramp(t, 0.3, 3.4))
    pts = []
    for i in range(int(80 * k) + 1):
        fx = i / 80
        yr = -3000 + fx * 1500
        lvl = 1.0 if yr < -2500 else 1.0 - 0.75 * min((yr + 2500) / 900, 1.0)
        lvl += 0.04 * math.sin(fx * 40)
        pts.append((x0 + fx * (x1 - x0), yb - 40 - lvl * 380))
    if len(pts) > 1:
        d.line(pts, fill=CYAN + (255,), width=8)
        arr = to_arr(img); glow(arr, pts[-1][0], pts[-1][1], 30, CYAN, 0.7); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 290), 'SUMMER RAINS', fit_font(d, 'SUMMER RAINS', 900, 130), WHITE)
    shadow_text(d, (W / 2, 400), 'SLOWLY FAILED', F_MED, RED, ramp(t, 2.2, 2.5))
    shadow_text(d, (W / 2, 520), 'SIMPLIFIED TREND · SEA-FLOOR CORES', F_SMALL, GREY, ramp(t, 0.5, 0.8))
    top_label(img, 'THE CLIMATE CLUE')
    return img

CAPS7 = [(0, 5.5, 'Sea-floor mud shows the summer monsoon slowly weakening.', ['Sea-floor', 'summer', 'monsoon', 'weakening.'])]


# ---------- S8: rivers dry up or shift ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    arr = to_arr(img); glow(arr, 540, 520, 260, (255, 160, 70), 0.35 * (0.85 + 0.15 * math.sin(t * 3))); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.4, 3.4))
    ground = 640
    soil = tuple(int(lerp(a_, b_, k)) for a_, b_ in zip((70, 80, 50), (150, 112, 72)))
    d.rectangle([0, ground, W, 1220], fill=soil)
    # the river narrows and swings east
    wdt = lerp(150, 26, k)
    shift = lerp(0, 260, k)
    pts_l, pts_r = [], []
    for i in range(0, 21):
        y = ground + i * 29
        xc = 420 + 80 * math.sin(i * 0.5) + shift * (i / 20)
        pts_l.append((xc - wdt / 2, y)); pts_r.append((xc + wdt / 2, y))
    d.polygon(pts_l + pts_r[::-1], fill=RIVER + (230,))
    # the old bed stays as a pale scar
    if k > 0.2:
        old = [(420 + 80 * math.sin(i * 0.5), ground + i * 29) for i in range(21)]
        d.line(old, fill=(190, 160, 120, int(150 * k)), width=10)
    # cracks spread
    rng = np.random.default_rng(29)
    for c in range(int(22 * k)):
        x, y = rng.uniform(0, W), rng.uniform(ground + 30, 1200)
        p = [(x, y)]
        for _ in range(4):
            x += rng.uniform(-60, 60); y += rng.uniform(-20, 30); p.append((x, y))
        d.line(p, fill=(80, 58, 38), width=4)
    # wheat wilts (plants)
    for i in range(7):
        x = 640 + i * 60
        droop = k * 50
        col = tuple(int(lerp(a_, b_, k)) for a_, b_ in zip((110, 180, 80), (170, 140, 70)))
        d.line([x, ground + 20, x, ground - 80 + droop * 0.4], fill=col, width=6)
        d.line([x, ground - 80 + droop * 0.4, x + 24, ground - 55 + droop], fill=col, width=5)
    shadow_text(d, (W / 2, 290), 'RIVERS DRIED', fit_font(d, 'RIVERS DRIED', 900, 130), WHITE, ramp(t, 0.1, 0.4))
    shadow_text(d, (W / 2, 410), 'OR CHANGED COURSE', F_MED, AMBER, ramp(t, 1.8, 2.1))
    top_label(img, 'FARMING GETS HARDER')
    return img

CAPS8 = [(0, 5.5, 'Rivers dried up or changed course, and farming got harder.', ['dried', 'changed', 'course,', 'farming'])]


# ---------- S9: the move east ----------
def s9(t):
    cam = Cam(72.4, 28.9, 98)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_indus(d, cam, 5)
    sc = 1 + 0.2 * (1 - ease(ramp(t, 0.0, 0.4)))
    for (lon, lat), lab, col in ((MOHEN, 'MOHENJO-DARO', AMBER), (HARAPPA, 'HARAPPA', WHITE)):
        x, y = cam.xy(lon, lat); x, y = float(x), float(y)
        fade_ = 1 - 0.6 * ease(ramp(t, 1.0, 3.0))
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=col + (int(240 * fade_),))
        shadow_text(d, (x, y + 50), lab, F_SMALL, col, fade_)
    # foothills band
    fx, fy = cam.xy(*FOOTHILLS); fx, fy = float(fx), float(fy)
    ha = ramp(t, 1.4, 1.8)
    d.ellipse([fx - 170, fy - 70, fx + 130, fy + 70], fill=GREEN + (int(80 * ha),), outline=GREEN + (int(220 * ha),), width=4)
    shadow_text(d, (fx - 80, fy + 105), 'HIMALAYAN FOOTHILLS', F_SMALL, GREEN, ha)
    # arrows toward the foothills
    k = ease(ramp(t, 0.8, 3.2))
    for (lon, lat) in (MOHEN, HARAPPA):
        sx, sy = cam.xy(lon, lat); sx, sy = float(sx), float(sy)
        ex, ey = lerp(sx, fx - 40, k), lerp(sy, fy + 20, k)
        if k > 0.02:
            d.line([sx, sy, ex, ey], fill=AMBER + (220,), width=7)
            ang = math.atan2(ey - sy, ex - sx)
            d.polygon([(ex + 22 * math.cos(ang), ey + 22 * math.sin(ang)),
                       (ex + 16 * math.cos(ang + 2.3), ey + 16 * math.sin(ang + 2.3)),
                       (ex + 16 * math.cos(ang - 2.3), ey + 16 * math.sin(ang - 2.3))], fill=AMBER + (240,))
    # small villages appear
    va = ramp(t, 2.8, 3.3)
    if va > 0:
        rng = np.random.default_rng(5)
        for _ in range(9):
            x = fx + rng.uniform(-150, 110); y = fy + rng.uniform(-50, 50)
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=WHITE + (int(230 * va),))
    shadow_text(d, (W / 2, 300), 'BY 1800 BC', fit_font(d, 'BY 1800 BC', 900, int(140 * sc)), WHITE)
    shadow_text(d, (W / 2, 420), 'SMALLER VILLAGES', F_MED, GREEN, ramp(t, 2.8, 3.1))
    top_label(img, 'THE MOVE EAST')
    return img

CAPS9 = [(0, 6.0, 'By about 1800 BC, people had moved to small villages near the Himalayas.',
          ['1800', 'BC,', 'villages', 'Himalayas.'])]


# ---------- S10: loop back to the lane ----------
def s10(t):
    img = photo(P_LANE, t, 10.0, zoom=(1.25, 1.0), pan=(0.5, 0.42, 0.5, 0.55), dim=0.78 + 0.05 * math.sin(t * 1.5))
    d = ImageDraw.Draw(img, 'RGBA')
    a1 = ramp(t, 0.2, 0.5) * (1 - ramp(t, 3.2, 3.5))
    box(d, 240, 520, max(a1, ramp(t, 3.5, 3.8)))
    shadow_text(d, (W / 2, 340), 'DROUGHT?', fit_font(d, 'DROUGHT?', 940, 150), AMBER, a1)
    a2 = ramp(t, 3.5, 3.8)
    shadow_text(d, (W / 2, 330), 'OR A RIVER', fit_font(d, 'OR A RIVER', 940, 130), WHITE, a2)
    shadow_text(d, (W / 2, 450), 'THAT WANDERED?', F_MED, CYAN, a2)
    top_label(img, 'REAL PHOTO · MOHENJO-DARO')
    return img

CAPS10 = [(0, 10.0, 'So why did a city this advanced empty out? Scientists still debate it.',
           ['advanced', 'empty', 'debate'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 4.5, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 5.5, CAPS5),
    ('s06', s6, 5.5, CAPS6),
    ('s07', s7, 5.5, CAPS7),
    ('s08', s8, 5.5, CAPS8),
    ('s09', s9, 6.0, CAPS9),
    ('s10', s10, 9.0, CAPS10),
]

SPOKEN = {
    '4,500 years ago, this city had covered drains. Then it emptied.':
        'Four and a half thousand years ago, this city had covered drains. Then it emptied.',
    'This is Mohenjo-daro, beside the Indus River in Pakistan.':
        'This is Mo-hen-jo-daa-ro, beside the Indus River in Pakistan.',
    'Around 2500 BC, some 40,000 people may have lived here.':
        'Around twenty-five hundred B.C., some forty thousand people may have lived here.',
    'Covered drains ran under the streets, and some 700 wells supplied water.':
        'Covered drains ran under the streets, and some seven hundred wells supplied water.',
    'By about 1800 BC, people had moved to small villages near the Himalayas.':
        'By about eighteen hundred B.C., people had moved to small villages near the Himalayas.',
}
OUTRO = 'Drought, or a wandering river? Tell me in the comments, and follow for a new mystery every day.'


def SFX(tr, G):
    tr.wind([(0, 0.45), (G('s02', 0), 0.3), (G('s03', 0), 0.3), (G('s04', 0), 0.4), (G('s05', 0), 0.25),
             (G('s06', 0), 0.35), (G('s07', 0), 0.3), (G('s08', 0), 0.6), (G('s09', 0), 0.35), (G('s10', 0), 0.5),
             (G('s10', 8.5), 0.3), (G('s10', 9.0), 0.0)])
    tr.rumble(G('s01', 0.0), G('s01', 4.5), 0.25)
    tr.boom(G('s01', 2.4), 0.45)
    tr.whoosh(G('s02', 0.0), G('s02', 3.4), 0.2, 200, 1500)
    tr.snaps(G('s03', 0.4), G('s03', 3.2), 30, 0.14)
    tr.boom(G('s03', 3.0), 0.25, 2.5)
    tr.whoosh(G('s04', 0.0), G('s04', 2.4), 0.12, 400, 1800)
    tr.gurgle(G('s05', 1.0), G('s05', 5.5), 0.16)
    tr.snaps(G('s05', 2.0), G('s05', 2.4), 4, 0.15)
    tr.gurgle(G('s06', 0.0), G('s06', 3.0), 0.1)
    tr.whoosh(G('s07', 0.0), G('s07', 3.4), 0.1, 1200, 300)
    tr.crackle(G('s08', 0.4), G('s08', 3.4), 0.1)
    tr.rumble(G('s08', 1.0), G('s08', 4.0), 0.15)
    tr.whoosh(G('s09', 0.8), G('s09', 3.2), 0.12, 300, 1400)
    tr.rumble(G('s10', 0.0), G('s10', 9.0), 0.08)
