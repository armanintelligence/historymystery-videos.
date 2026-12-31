"""Episode: Zealandia, the hidden eighth continent. About 4.9 million km2 of continental crust in the South Pacific,
about 94% of it underwater. Why? Its crust was stretched thin before it broke away from Gondwana, so it floats low.
Visuals: two real photos (no people, animals or birds in frame): the NOAA ETOPO2 relief map of Zealandia with its
outline (public domain) and a NASA MODIS satellite image of New Zealand (public domain). Plus a drawn map with an
approximate outline, area bars, crust-thickness bars, a floating-crust diagram, a Gondwana break-up schematic,
a 2017 paper card, a dredging cross-section and a drowning map. See photos/2027-01-01-zealandia/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 80, 70)
SEA = (25, 70, 120)
SEA_D = (12, 36, 70)
CRUST = (176, 140, 100)
CRUST_D = (130, 100, 72)
MANTLE = (120, 52, 38)
GREEN = (90, 150, 90)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2027-01-01-zealandia')
P_TOPO = os.path.join(PH, 'topo.jpg')
P_SAT = os.path.join(PH, 'nzsat.jpg')

# Approximate outline of Zealandia (lon, lat), traced from the NOAA relief map (GSA Today 2017 boundary).
ZEAL = [(155.2, -20.2), (158.3, -18.7), (163.0, -17.0), (166.0, -19.5), (170.5, -26.0), (168.0, -26.3),
        (167.7, -32.0), (172.7, -34.0), (176.0, -33.7), (177.2, -37.5), (180.0, -36.0), (178.6, -39.0),
        (175.6, -43.0), (191.0, -42.8), (190.0, -44.6), (181.0, -46.0), (180.5, -49.2), (175.0, -52.0),
        (166.1, -56.0), (166.6, -48.2), (168.0, -44.6), (166.6, -41.0), (163.6, -40.5), (161.6, -37.2),
        (159.4, -34.5), (157.2, -32.9), (156.9, -28.9), (155.2, -25.3), (154.7, -22.3)]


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


def box(d, y0, y1, a=1.0, x0=50, x1=None):
    if a > 0:
        d.rounded_rectangle([x0, y0, W - 50 if x1 is None else x1, y1], radius=30, fill=(0, 0, 0, int(150 * a)))


def pop(t, t0, big=0.3, dur=0.3):
    return 1 + big * (1 - ease(ramp(t, t0, t0 + dur)))


# ---------- S1: hook (real relief map) ----------
def s1(t):
    img = photo(P_TOPO, t, 4.5, zoom=(1.12, 1.0), pan=(0.5, 0.6, 0.5, 0.55), dim=0.9)
    d = ImageDraw.Draw(img, 'RGBA')
    box(d, 250, 590)
    shadow_text(d, (W / 2, 355), 'A HIDDEN', fit_font(d, 'A HIDDEN', 900, 170), WHITE)
    shadow_text(d, (W / 2, 500), 'CONTINENT', fit_font(d, 'CONTINENT', 940, 170), WHITE)
    q = 1.0
    if q > 0:
        sc = pop(t, 2.2, 0.25) if t > 2.2 else 1.0
        d.rounded_rectangle([170, 1080, 910, 1220], radius=30, fill=(0, 0, 0, int(185 * q)), outline=AMBER + (int(255 * q),), width=5)
        shadow_text(d, (W / 2, 1150), '94% UNDERWATER', fit_font(d, '94% UNDERWATER', 680, int(86 * sc)), AMBER, q)
    top_label(img, 'UNEXPLAINED FILES #38')
    return img

CAPS1 = [(0, 4.5, "There's a hidden continent, and 94 percent of it is underwater.",
          ['hidden', 'continent,', '94', 'underwater.'])]


# ---------- S2: drawn map with the outline ----------
def s2(t):
    k = ease(ramp(t, 0.0, 2.6))
    cam = Cam(lerp(150.0, 171.5, k), lerp(-28.0, -36.5, k), lerp(12, 22, k), cy=860)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    pts = [tuple(map(float, cam.xy(lo, la))) for lo, la in ZEAL]
    q = ramp(t, 0.6, 2.6)
    if q > 0:
        d.polygon(pts, fill=AMBER + (int(60 * q),))
        n = max(2, int(len(pts) * ease(q)) + 1)
        seg = (pts + [pts[0]])[:n + 1]
        d.line(seg, fill=AMBER + (255,), width=6, joint='curve')
    for (lon, lat), lab, col in (((134.0, -25.0), 'AUSTRALIA', GREY), ((172.5, -41.5), 'NEW ZEALAND', WHITE),
                                 ((165.5, -21.3), 'NEW CALEDONIA', WHITE)):
        x, y = map(float, cam.xy(lon, lat))
        if 120 < x < W - 120 and 230 < y < 1250:
            shadow_text(d, (x, y), lab, F_SMALL, col, 1.0)
    shadow_text(d, (W / 2, 290), 'ZEALANDIA', fit_font(d, 'ZEALANDIA', 900, 130), AMBER, ramp(t, 0.05, 0.3))
    a2 = ramp(t, 2.8, 3.1)
    if a2 > 0:
        shadow_text(d, (W / 2, 385), 'ABOUT 4,300 km LONG', F_LABEL, CYAN, a2)
    top_label(img, 'OUTLINE APPROXIMATE')
    return img

CAPS2 = [(0, 5.0, "It's called Zealandia: over 4,000 kilometres long.",
          ['Zealandia,', '4,000', 'kilometres'])]


# ---------- S3: how big ----------
BARS = [('AUSTRALIA', 7.69, GREY), ('ZEALANDIA', 4.9, AMBER), ('MADAGASCAR', 0.59, CYAN)]


def s3(t):
    img = Image.new('RGB', (W, H), BG)
    arr = to_arr(img); glow(arr, 540, 800, 420, (40, 70, 130), 0.35); img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    v = lerp(0, 4.9, ease(ramp(t, 0.1, 1.8)))
    box(d, 230, 480)
    shadow_text(d, (W / 2, 320), f'{v:.1f} MILLION km²', fit_font(d, '4.9 MILLION km²', 940, 130), AMBER)
    shadow_text(d, (W / 2, 430), 'OF CONTINENTAL CRUST', F_LABEL, WHITE, ramp(t, 0.5, 0.8))
    for i, (lab, val, col) in enumerate(BARS):
        t0 = 1.0 + i * 0.7
        q = ease(ramp(t, t0, t0 + 0.8))
        if q <= 0:
            continue
        y = 640 + i * 170
        d.text((110, y - 46), lab, font=F_LABEL, fill=col + (255,), anchor='lm')
        wbar = 820 * val / 7.69 * q
        d.rounded_rectangle([110, y - 18, 110 + max(wbar, 8), y + 40], radius=14, fill=col + (230,))
        d.text((970, y - 46), f'{val * q:.1f}M km²' if val > 1 else f'{val * q:.2f}M km²', font=F_SMALL, fill=WHITE + (255,), anchor='rm')
    a = ramp(t, 3.4, 3.6)
    if a > 0:
        shadow_text(d, (W / 2, 1180), 'ABOUT ⅔ OF AUSTRALIA', fit_font(d, 'ABOUT ⅔ OF AUSTRALIA', 860, int(76 * pop(t, 3.4))), WHITE, a)
    top_label(img, 'HOW BIG IS IT?')
    return img

CAPS3 = [(0, 5.0, "It's almost two-thirds the size of Australia.",
          ['two-thirds', 'Australia.'])]


# ---------- S4: what sticks out (real satellite photo) ----------
def s4(t):
    img = photo(P_SAT, t, 5.0, zoom=(1.0, 1.12), pan=(0.5, 0.45, 0.55, 0.5), dim=0.88)
    d = ImageDraw.Draw(img, 'RGBA')
    box(d, 230, 470, x0=90, x1=990)
    shadow_text(d, (W / 2, 310), 'ONLY ~6%', fit_font(d, 'ONLY ~6%', 800, 130), AMBER, ramp(t, 0.05, 0.3))
    shadow_text(d, (W / 2, 415), 'ABOVE THE SEA', F_MED, WHITE, ramp(t, 0.4, 0.7))
    q = ramp(t, 2.6, 2.85)
    if q > 0:
        d.rounded_rectangle([110, 1090, 970, 1230], radius=26, fill=(0, 0, 0, int(180 * q)))
        shadow_text(d, (W / 2, 1135), 'HIGHEST POINT', F_SMALL, CYAN, q)
        shadow_text(d, (W / 2, 1190), 'AORAKI / MOUNT COOK · 3,724 m', F_LABEL, WHITE, q)
    top_label(img, 'REAL SATELLITE PHOTO · NEW ZEALAND')
    return img

CAPS4 = [(0, 5.0, 'Only New Zealand and New Caledonia stick out.',
          ['New', 'Zealand', 'Caledonia.'])]


# ---------- S5: why underwater? crust thickness ----------
TH = [('MOST CONTINENTS', 30, 46, GREY), ('ZEALANDIA', 10, 30, AMBER), ('OCEAN FLOOR', 7, 7, CYAN)]


def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 3.6:
        arr = to_arr(img); glow(arr, 540, 700, 380, (40, 80, 150), 0.5 + 0.1 * math.sin(t * 4)); img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        # a block slowly sinking under a wavy sea surface
        sink = ease(ramp(t, 0.2, 3.4))
        yb = 560 + 300 * sink
        d.rectangle([300, yb, 780, yb + 260], fill=CRUST + (255,))
        d.rectangle([300, yb, 780, yb + 40], fill=GREEN + (255,))
        pts = [(x, 760 + 14 * math.sin(x / 60 + t * 3)) for x in range(0, W + 20, 20)]
        d.polygon(pts + [(W, 1250), (0, 1250)], fill=SEA + (190,))
        d.line(pts, fill=CYAN + (230,), width=5)
        shadow_text(d, (W / 2, 320), 'WHY DID IT', fit_font(d, 'WHY DID IT', 900, 150), WHITE, ramp(t, 0.05, 0.3))
        shadow_text(d, (W / 2, 460), 'SINK?', fit_font(d, 'SINK?', 900, int(170 * pop(t, 0.5))), RED, ramp(t, 0.5, 0.65))
        top_label(img, 'THE MYSTERY')
        return img
    shadow_text(d, (W / 2, 290), 'CRUST THICKNESS', fit_font(d, 'CRUST THICKNESS', 920, 110), WHITE, ramp(t, 3.6, 3.85))
    shadow_text(d, (W / 2, 390), 'IN KILOMETRES', F_LABEL, GREY, ramp(t, 3.8, 4.1))
    x0s = [210, 540, 870]
    top = 470
    sc = 13.5
    for i, (lab, lo, hi, col) in enumerate(TH):
        t0 = 3.9 + i * 0.9
        q = ease(ramp(t, t0, t0 + 1.0))
        if q <= 0:
            continue
        x = x0s[i]
        h_hi = hi * sc * q
        h_lo = lo * sc * q
        d.rectangle([x - 90, top, x + 90, top + h_hi], fill=col + (90,))
        d.rectangle([x - 90, top, x + 90, top + h_lo], fill=col + (235,))
        num = f'{int(round(lo * q))}–{int(round(hi * q))}' if hi != lo else f'~{int(round(lo * q))}'
        shadow_text(d, (x, top + h_hi + 50), num, F_MED, col, 1.0)
        shadow_text(d, (x, top + h_hi + 110), lab, F_SMALL, WHITE, 1.0)
    top_label(img, 'THE CLUE')
    return img

CAPS5 = [(0, 3.6, 'So why is it underwater?',
          ['why', 'underwater?']),
         (3.6, 9.0, 'Its crust is thin, mostly 10 to 30 kilometres.',
          ['thin,', '10', '30', 'kilometres.'])]


# ---------- S6: thin crust floats lower ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sea_y = 640
    d.rectangle([0, sea_y, W, 1250], fill=SEA_D + (255,))
    d.rectangle([0, 900, W, 1250], fill=MANTLE + (255,))
    d.text((40, 1215), 'MANTLE', font=F_SMALL, fill=(240, 190, 170, 255), anchor='lm')
    blocks = [(70, 360, 560, 1110, GREY, 'CONTINENT'), (390, 690, 720, 1010, AMBER, 'ZEALANDIA'),
              (720, 1040, 820, 900, CYAN, 'OCEAN')]
    for i, (xa, xb, ytop, ybot, col, lab) in enumerate(blocks):
        q = ease(ramp(t, 0.3 + i * 0.8, 1.2 + i * 0.8))
        if q <= 0:
            continue
        drop = (1 - q) * -260
        ya, yb2 = ytop + drop, ybot + drop
        d.rectangle([xa, ya, xb, yb2], fill=CRUST + (255,) if i < 2 else (70, 80, 95, 255))
        d.rectangle([xa, ya, xb, ya + 14], fill=col + (255,))
        shadow_text(d, ((xa + xb) / 2, ya - 40 if ya - 40 > sea_y - 120 else ya - 40), lab, F_SMALL, col, q)
    # sea surface on top
    pts = [(x, sea_y + 8 * math.sin(x / 50 + t * 3)) for x in range(0, W + 20, 20)]
    d.polygon(pts + [(W, 900), (0, 900)], fill=(40, 110, 170, 70))
    d.line(pts, fill=CYAN + (230,), width=5)
    d.text((W - 40, sea_y - 30), 'SEA LEVEL', font=F_SMALL, fill=CYAN + (255,), anchor='rm')
    a = ramp(t, 2.8, 3.0)
    if a > 0:
        r = 70 + 8 * math.sin(t * 6)
        d.ellipse([540 - r * 2.2, 690 - r, 540 + r * 2.2, 690 + r], outline=AMBER + (int(230 * a),), width=6)
    shadow_text(d, (W / 2, 300), 'THIN CRUST', fit_font(d, 'THIN CRUST', 900, 140), WHITE, ramp(t, 0.05, 0.3))
    shadow_text(d, (W / 2, 420), 'FLOATS LOWER', fit_font(d, 'FLOATS LOWER', 900, 110), AMBER, ramp(t, 1.0, 1.3))
    top_label(img, 'DIAGRAM · NOT TO SCALE')
    return img

CAPS6 = [(0, 5.0, 'Thin crust floats lower, so most of it sits below the sea.',
          ['Thin', 'lower', 'below', 'sea.'])]


# ---------- S7: torn from Gondwana (schematic) ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 520, W, 1240], fill=WATER)
    k = ease(ramp(t, 0.9, 4.3))
    # Australia (left), Antarctica (bottom), Zealandia drifting right and stretching
    aus = [(60, 560), (420, 560), (470, 760), (430, 900), (60, 900)]
    ant = [(60, 1220), (60, 1000), (380, 960), (640, 1000), (760, 1220)]
    d.polygon(aus, fill=LAND, outline=COAST)
    d.polygon(ant, fill=LAND, outline=COAST)
    shadow_text(d, (230, 730), 'AUSTRALIA', F_SMALL, GREY, 1.0)
    shadow_text(d, (380, 1120), 'ANTARCTICA', F_SMALL, GREY, 1.0)
    dx = 300 * k
    stretch = 1 + 0.45 * k
    cx0, cy0 = 560 + dx, 800
    shape = [(-90, -230), (60, -200), (110, -40), (90, 140), (-40, 210), (-110, 40)]
    zp = [(cx0 + px * stretch, cy0 + py) for px, py in shape]
    col = tuple(int(lerp(c1, c2, k)) for c1, c2 in zip(CRUST, (60, 110, 150)))
    d.polygon(zp, fill=col + (255,), outline=AMBER + (255,))
    shadow_text(d, (cx0, cy0), 'ZEALANDIA', F_SMALL, WHITE, 1.0)
    # stretch arrows
    if 0.05 < k < 0.98:
        for y in (700, 900):
            d.line([cx0 - 60, y, cx0 - 180 * stretch, y], fill=WHITE + (200,), width=6)
            d.line([cx0 + 60, y, cx0 + 180 * stretch, y], fill=WHITE + (200,), width=6)
    a = ramp(t, 3.0, 3.2)
    if a > 0:
        shadow_text(d, (cx0, cy0 + 280), 'STRETCHED THIN', F_LABEL, AMBER, a)
    box(d, 225, 475)
    shadow_text(d, (W / 2, 310), '80+ MILLION', fit_font(d, '80+ MILLION', 900, 140), AMBER, ramp(t, 0.05, 0.3))
    shadow_text(d, (W / 2, 420), 'YEARS AGO · GONDWANA', F_LABEL, WHITE, ramp(t, 0.4, 0.7))
    top_label(img, 'SCHEMATIC · NOT A MAP')
    return img

CAPS7 = [(0, 5.0, 'Over 80 million years ago, it tore from Gondwana, and stretched.',
          ['80', 'million', 'Gondwana,', 'stretched.'])]


# ---------- S8: 2017 paper, 2023 map ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 4.5:
        arr = to_arr(img); glow(arr, 540, 760, 400, (50, 80, 140), 0.4); img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        shadow_text(d, (W / 2, 330), '2017', fit_font(d, '2017', 900, int(200 * pop(t, 0.0, 0.2))), AMBER, 1.0)
        q = ease(ramp(t, 0.4, 1.1))
        y = 560 + (1 - q) * 300
        d.rounded_rectangle([170, y, 910, y + 520], radius=20, fill=(235, 232, 222, int(255 * q)))
        if q > 0.5:
            d.text((W / 2, y + 70), 'GSA TODAY', font=F_LABEL, fill=(60, 60, 70, 255), anchor='mm')
            d.text((W / 2, y + 170), 'ZEALANDIA:', font=F_MED, fill=(20, 20, 30, 255), anchor='mm')
            d.text((W / 2, y + 245), "EARTH'S HIDDEN", font=font('InterDisplay-Bold.otf', 54), fill=(20, 20, 30, 255), anchor='mm')
            d.text((W / 2, y + 310), 'CONTINENT', font=font('InterDisplay-Bold.otf', 54), fill=(20, 20, 30, 255), anchor='mm')
            for j in range(4):
                d.rectangle([230, y + 380 + j * 28, 850 - (j == 3) * 220, y + 392 + j * 28], fill=(160, 160, 165, 255))
        n = int(lerp(0, 11, ease(ramp(t, 1.4, 3.0))))
        shadow_text(d, (W / 2, 1180), f'{n} GEOLOGISTS', F_MED, WHITE, ramp(t, 1.4, 1.6))
        top_label(img, 'THE CASE FOR A CONTINENT')
        return img
    u = t - 4.5
    sea_y = 600
    d.rectangle([0, sea_y, W, 1240], fill=SEA_D)
    floor = [(x, 1080 + 40 * math.sin(x / 140) + 20 * math.sin(x / 47)) for x in range(0, W + 20, 20)]
    d.polygon(floor + [(W, 1240), (0, 1240)], fill=CRUST_D)
    # research ship hull (object only)
    sx = 540 + 30 * math.sin(u * 0.8)
    d.polygon([(sx - 230, sea_y - 40), (sx + 200, sea_y - 40), (sx + 260, sea_y - 90), (sx + 260, sea_y - 40), (sx + 170, sea_y + 20), (sx - 200, sea_y + 20)], fill=(210, 215, 222))
    d.rectangle([sx - 120, sea_y - 120, sx + 60, sea_y - 40], fill=(180, 186, 196))
    d.rectangle([sx + 90, sea_y - 200, sx + 102, sea_y - 40], fill=(150, 156, 166))
    # cable and dredge
    k = ease(ramp(u, 0.2, 2.2))
    dy = lerp(sea_y + 20, 1040, k)
    dx = sx + 96 + 160 * k
    d.line([sx + 96, sea_y - 190, dx, dy], fill=(200, 200, 200, 255), width=4)
    d.polygon([(dx - 50, dy - 30), (dx + 50, dy - 30), (dx + 40, dy + 30), (dx - 40, dy + 30)], fill=(90, 96, 106), outline=CYAN)
    rng = np.random.default_rng(4)
    nrock = int(lerp(0, 7, ramp(u, 2.0, 4.0)))
    for i in range(nrock):
        rx, ry = dx - 30 + rng.uniform(0, 60), dy - 15 + rng.uniform(-5, 20)
        d.ellipse([rx - 12, ry - 9, rx + 12, ry + 9], fill=(150, 120, 110))
    d.line([(x, sea_y + 6 * math.sin(x / 50 + u * 3)) for x in range(0, W + 20, 20)], fill=CYAN + (230,), width=5)
    box(d, 225, 470)
    shadow_text(d, (W / 2, 305), '2023', fit_font(d, '2023', 900, int(150 * pop(u, 0.0, 0.2))), AMBER, 1.0)
    shadow_text(d, (W / 2, 415), 'ROCKS DREDGED FROM THE SEABED', F_LABEL, WHITE, ramp(u, 0.3, 0.6))
    a = ramp(u, 2.6, 2.8)
    if a > 0:
        d.rounded_rectangle([200, 1110, 880, 1220], radius=26, fill=(0, 0, 0, int(170 * a)), outline=AMBER + (int(255 * a),), width=4)
        shadow_text(d, (W / 2, 1165), 'MAP COMPLETED', F_MED, AMBER, a)
    top_label(img, 'ILLUSTRATION · NOT TO SCALE')
    return img

CAPS8 = [(0, 4.5, 'In 2017, geologists called it a true continent.',
          ['2017,', 'true', 'continent.']),
         (4.5, 9.0, 'In 2023, rocks dredged from the seabed completed its map.',
          ['2023,', 'dredged', 'seabed', 'map.'])]


# ---------- S9: did it all drown? ----------
def s9(t):
    k = ease(ramp(t, 0.0, 9.0))
    cam = Cam(173.0, -41.0, lerp(70, 82, k), cy=800)
    sub = ease(ramp(t, 0.6, 4.2))
    land = tuple(int(lerp(a, b, sub)) for a, b in zip((52, 78, 60), (24, 52, 86)))
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, land=land, coast=(110, 170, 220), water=(12, 28, 52))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1250, W, H], fill=BG)
    # depth gauge
    gx = 960
    d.rectangle([gx - 18, 560, gx + 18, 1150], fill=(0, 0, 0, 150), outline=CYAN + (200,), width=3)
    lev = lerp(1140, 640, sub)
    d.rectangle([gx - 15, lev, gx + 15, 1147], fill=CYAN + (220,))
    if t < 4.9:
        box(d, 225, 470)
        shadow_text(d, (W / 2, 305), '25 MILLION', fit_font(d, '25 MILLION', 900, 140), AMBER, ramp(t, 0.05, 0.3))
        shadow_text(d, (W / 2, 415), 'YEARS AGO · ITS DEEPEST', F_LABEL, WHITE, ramp(t, 0.4, 0.7))
        top_label(img, 'NEW ZEALAND TODAY · DROWNING ILLUSTRATED')
    else:
        a = ramp(t, 4.9, 5.1)
        box(d, 225, 470, a)
        shadow_text(d, (W / 2, 305), 'ANY LAND LEFT?', fit_font(d, 'ANY LAND LEFT?', 900, int(120 * pop(t, 4.9))), WHITE, a)
        shadow_text(d, (W / 2, 415), 'STILL DEBATED', F_MED, RED, ramp(t, 6.0, 6.2))
        q = ramp(t, 5.4, 5.8)
        if q > 0:
            for i, (x, y) in enumerate(((330, 900), (420, 1040), (250, 1000))):
                conifer(d, x, y, 120 + 20 * i, (70, 140, 80, int(255 * q)))
            shadow_text(d, (330, 1120), 'TREE DNA HINTS YES', F_SMALL, (150, 220, 150), q)
        top_label(img, 'THE OPEN QUESTION')
    return img

CAPS9 = [(0, 4.5, '25 million years ago, it sank to its deepest.',
          ['25', 'million', 'deepest.']),
         (4.5, 9.0, 'Did any land stay dry? That is still debated.',
          ['land', 'dry?', 'debated.'])]


# ---------- S10: loop back to the hidden continent ----------
def s10(t):
    img = photo(P_TOPO, t, 5.0, zoom=(1.0, 1.15), pan=(0.5, 0.55, 0.5, 0.6), dim=0.85)
    d = ImageDraw.Draw(img, 'RGBA')
    box(d, 250, 600, ramp(t, 0.05, 0.3))
    shadow_text(d, (W / 2, 360), 'A LOST CONTINENT?', fit_font(d, 'A LOST CONTINENT?', 920, 130), WHITE, ramp(t, 0.05, 0.3))
    a = ramp(t, 1.5, 1.65)
    shadow_text(d, (W / 2, 500), 'OR JUST A THIN ONE?', fit_font(d, 'OR JUST A THIN ONE?', 900, int(100 * pop(t, 1.5))), AMBER, a)
    top_label(img, 'REAL RELIEF MAP · NOAA')
    return img

CAPS10 = [(0, 5.0, 'So: a lost continent, or just a thin one?',
           ['lost', 'continent,', 'thin'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 5.0, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 9.0, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 5.0, CAPS7),
    ('s08', s8, 9.0, CAPS8),
    ('s09', s9, 9.0, CAPS9),
    ('s10', s10, 5.0, CAPS10),
]

SPOKEN = {
    "There's a hidden continent, and 94 percent of it is underwater.":
        "There's a hidden continent, and ninety-four percent of it is underwater.",
    "It's called Zealandia: over 4,000 kilometres long.":
        "It's called Zealandia: over four thousand kilometres long.",
    'Its crust is thin, mostly 10 to 30 kilometres.':
        'Its crust is thin, mostly ten to thirty kilometres.',
    'Over 80 million years ago, it tore from Gondwana, and stretched.':
        'Over eighty million years ago, it tore from Gond-wahna, and stretched.',
    'In 2017, geologists called it a true continent.':
        'In twenty seventeen, geologists called it a true continent.',
    'In 2023, rocks dredged from the seabed completed its map.':
        'In twenty twenty-three, rocks dredged from the seabed completed its map.',
    '25 million years ago, it sank to its deepest.':
        'Twenty-five million years ago, it sank to its deepest.',
}
OUTRO = 'Lost, or thin? Tell me below, and follow for a new mystery every day.'


def SFX(tr, G):
    tr.wind([(0, 0.4), (G('s02', 0), 0.3), (G('s04', 0), 0.45), (G('s05', 0), 0.3), (G('s07', 0), 0.35),
             (G('s09', 0), 0.4), (G('s10', 0), 0.4), (G('s10', 4.6), 0.3), (G('s10', 5.0), 0.0)])
    tr.boom(G('s01', 0.0), 0.4, 2.8)
    tr.waves(G('s01', 0.0), G('s01', 4.5), 0.25)
    tr.boom(G('s01', 1.8), 0.25, 2.0)
    tr.whoosh(G('s02', 0.0), G('s02', 2.6), 0.15, 200, 1500)
    tr.rumble(G('s03', 0.1), G('s03', 2.0), 0.15)
    tr.waves(G('s04', 0.0), G('s04', 5.0), 0.3)
    tr.gurgle(G('s05', 0.2), G('s05', 3.4), 0.15)
    tr.rumble(G('s05', 3.9), G('s05', 7.0), 0.15)
    tr.waves(G('s06', 0.0), G('s06', 5.0), 0.2)
    tr.rumble(G('s07', 0.9), G('s07', 4.3), 0.3)
    tr.snaps(G('s07', 1.5), G('s07', 4.0), 20, 0.1)
    tr.boom(G('s08', 0.0), 0.2, 1.8)
    tr.waves(G('s08', 4.5), G('s08', 9.0), 0.25)
    tr.snaps(G('s08', 6.5), G('s08', 8.5), 10, 0.15)
    tr.gurgle(G('s09', 0.6), G('s09', 4.4), 0.15)
    tr.waves(G('s09', 4.5), G('s09', 9.0), 0.2)
    tr.boom(G('s10', 1.5), 0.25, 2.0)
    tr.waves(G('s10', 0.0), G('s10', 5.0), 0.2)
