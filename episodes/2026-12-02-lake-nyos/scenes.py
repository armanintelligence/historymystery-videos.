"""Episode: Lake Nyos, Cameroon (1986). Visuals: night landscapes, maps, lake cross-sections, a gas cloud,
houses, a degassing pipe and fountain. No people, animals or birds."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

NYOS = (10.30, 6.44)
MONOUN = (10.59, 5.58)
RED_X = (255, 90, 70)
BLUE_W = (38, 104, 160)
BROWN_W = (104, 74, 40)
GAS = (150, 225, 210)


def mix(c1, c2, k):
    return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))


def sky(d, top=(4, 6, 13), bot=(14, 24, 46), ymax=1150):
    for i in range(0, ymax, 6):
        d.rectangle([0, i, W, i + 6], fill=mix(top, bot, i / ymax))


def hills(seed, base, amp, x0=-20, x1=W + 20, step=12):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 3)
    pts = []
    for x in range(x0, x1 + step, step):
        y = base - amp * (0.55 * math.sin(x / 210 + ph[0]) + 0.3 * math.sin(x / 97 + ph[1]) + 0.15 * math.sin(x / 41 + ph[2]))
        pts.append((x, y))
    return pts


def bush(d, x, base, r, fill):
    """Round-crowned tree (a plant, allowed)."""
    d.rectangle([x - r * 0.12, base - r * 1.2, x + r * 0.12, base], fill=fill)
    d.ellipse([x - r, base - r * 2.4, x + r, base - r * 0.8], fill=fill)


def house(d, x, base, w, fill, win=None):
    h = w * 0.62
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=fill)
    d.polygon([(x - w / 2 - 8, base - h), (x + w / 2 + 8, base - h), (x, base - h - w * 0.45)], fill=fill)
    if win:
        d.rectangle([x - w * 0.18, base - h * 0.62, x + w * 0.1, base - h * 0.3], fill=win)


# ---------- S1: hook, a quiet lake at night ----------
H1 = hills(3, 820, 120)
rng1 = np.random.default_rng(2)
TREES1 = [(x, rng1.uniform(22, 40)) for x in range(-10, W + 20, 38) if not 300 < x < 780]


def s1(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sky(d)
    draw_stars(d, t, ymax=760)
    d.polygon(H1 + [(W + 20, H), (-20, H)], fill=(10, 16, 22))
    d.rectangle([0, 960, W, H], fill=(8, 12, 16))
    # crater lake with star reflections
    d.ellipse([240, 880, 840, 1010], fill=(14, 30, 52))
    for i in range(8):
        y = 905 + i * 12
        ww = 220 - abs(i - 4) * 30
        d.line([540 - ww, y, 540 + ww, y], fill=(40, 70, 110, int(60 + 10 * math.sin(t * 2 + i))), width=2)
    for x, h in TREES1:
        bush(d, x, 965 + 10 * math.sin(x), h, (6, 10, 14))
    # invisible gas: a faint creeping mist from the lake
    m = ramp(t, 6.0, 9.5)
    if m > 0:
        arr = to_arr(img)
        for k in range(6):
            glow(arr, 540 + (k - 2.5) * 120 * (0.4 + m), 960 - 10 * k, 90 + 70 * m, (60, 110, 100), 0.18 * m)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.4, 0.9)
    text_c(d, (W / 2, 420), '1986', F_BIG, WHITE + (int(255 * a),))
    text_c(d, (W / 2, 590), 'LAKE NYOS · CAMEROON', F_LABEL, AMBER + (int(255 * a),))
    a2 = ramp(t, 7.1, 7.4)
    if a2 > 0:
        d.rounded_rectangle([250, 660, 830, 770], radius=18, outline=RED_X + (int(255 * a2),), width=6)
        text_c(d, (W / 2, 715), 'AN INVISIBLE KILLER', F_LABEL, RED_X + (int(255 * a2),))
    top_label(img, 'ONE NIGHT', ramp(t, 0.2, 0.6))
    return img

CAPS1 = [(0.0, 7.0, 'In 1986, a lake in Cameroon killed 1,746 people overnight.', ['1986,', 'lake', '1,746']),
         (7.0, 9.5, 'The killer was invisible.', ['invisible.'])]

# ---------- S2: map zoom ----------
def cam2(t):
    k = ease(ramp(t, 0.0, 3.8))
    s = math.exp(lerp(math.log(9), math.log(70), k))
    return Cam(lerp(17, NYOS[0], k), lerp(3, NYOS[1], k), s)


def pin(d, x, y, t0, t, label=None, col=AMBER, left=True):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    q = ((t - t0) % 1.2) / 1.2
    pr = 30 + 40 * q
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=col + (int(200 * a * (1 - q)),), width=4)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=col + (int(255 * a),))
    if label:
        if left:
            d.text((x - 30, y - 30), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='rs')
        else:
            d.text((x + 30, y + 10), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='lm')


def s2(t):
    cam = cam2(t)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    ca = ramp(t, 3.4, 3.9)
    cx, cy = cam.xy(13.2, 3.6)
    d.text((cx, cy), 'CAMEROON', font=F_MED, fill=GREY + (int(160 * ca),), anchor='mm')
    x, y = cam.xy(*NYOS)
    pin(d, x, y, 3.0, t, 'LAKE NYOS')
    # distant thunder: soft rings
    for i in range(3):
        tt = t - 4.6 - i * 0.45
        if tt > 0:
            r = 30 + tt * 260
            a = max(0, 1 - tt / 1.8)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 200, 140, int(150 * a)), width=4)
    top_label(img, '21 AUGUST 1986 · EVENING')
    return img

CAPS2 = [(0.0, 6.5, 'On August 21st, villages near Lake Nyos heard a rumble like thunder.', ['August', '21st,', 'thunder.'])]

# ---------- lake cross-section helpers ----------
SY, BW, BD, CX = 560, 400, 520, 540  # surface y, half-width, depth (px), centre x
BASIN = [(CX - BW + i * (2 * BW / 60), SY + BD * math.sin(math.pi * i / 60) ** 0.75) for i in range(61)]
rngG = np.random.default_rng(9)
GASDOTS = []
while len(GASDOTS) < 900:
    x, y = rngG.uniform(CX - BW, CX + BW), rngG.uniform(SY + 150, SY + BD)
    yb = SY + BD * math.sin(math.pi * (x - CX + BW) / (2 * BW)) ** 0.75
    if y < yb - 10:
        GASDOTS.append((x, y, rngG.uniform(0, 1)))


def xsec(img, gas=0.0, water=BLUE_W, cliffs=True):
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, SY - 40, W, H], fill=(52, 40, 30))
    d.rectangle([0, SY - 40, W, SY - 10], fill=(40, 62, 38))
    for i, col in enumerate([(62, 46, 34), (72, 54, 38), (56, 50, 50)]):
        d.rectangle([0, SY + 180 + i * 150, W, SY + 330 + i * 150], fill=col)
    d.polygon([(CX - BW - 60, SY - 40), (CX + BW + 60, SY - 40)] + BASIN[::-1], fill=(38, 30, 24))
    # water: lighter top, darker deep layer
    poly = BASIN + [(CX + BW, SY), (CX - BW, SY)]
    d.polygon(poly, fill=mix(water, (8, 20, 36), 0.55))
    top = [(x, min(y, SY + 150)) for x, y in BASIN]
    d.polygon(top + [(CX + BW, SY), (CX - BW, SY)], fill=water)
    for x, y, r in GASDOTS:
        if r < gas:
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=GAS + (170,))
    return d


# ---------- S3: the burst ----------
rng3 = np.random.default_rng(3)
BUB = [(rng3.uniform(-80, 80), rng3.uniform(0, 1), rng3.uniform(4, 10)) for _ in range(140)]
SPRAY = [(rng3.uniform(-1, 1), rng3.uniform(0.4, 1), rng3.uniform(0, 1)) for _ in range(220)]


def s3(t):
    img = Image.new('RGB', (W, H), BG)
    sky(ImageDraw.Draw(img), ymax=SY - 40)
    d = xsec(img, gas=1.0 - 0.8 * ramp(t, 1.0, 4.0))
    k = ramp(t, 0.2, 0.9)
    if k > 0:
        for bx, ph, r in BUB:
            y = SY + BD - 40 - ((ph + t * 0.9) % 1) * (BD - 30)
            x = CX + bx * (0.5 + 0.5 * (y - SY) / BD)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(200, 240, 235, int(200 * k)), width=2)
    f = ramp(t, 0.8, 1.6) * (1 - 0.6 * ramp(t, 4.0, 5.5))
    if f > 0:
        for sx, sh, ph in SPRAY:
            q = (ph + t * 0.7) % 1
            hgt = 300 * sh * f
            x = CX + sx * 160 * q
            y = SY - 20 - hgt * 4 * q * (1 - q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(225, 240, 245, int(220 * (1 - q))))
    c = ramp(t, 1.2, 4.5)
    if c > 0:
        arr = to_arr(img)
        for i in range(7):
            glow(arr, CX + (i - 3) * 110 * (0.5 + c), SY - 120 - 40 * math.sin(i), 120 + 60 * c, (70, 130, 120), 0.35 * c)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        text_c(d, (880, 330), 'CO₂', F_HUGE, GAS + (int(255 * ramp(t, 1.8, 2.3)),))
    text_c(d, (CX, SY + BD - 50), 'DEEP WATER', F_SMALL, WHITE + (int(200 * (1 - ramp(t, 0.5, 1.0))),))
    top_label(img, 'INSIDE THE LAKE')
    return img

CAPS3 = [(0.0, 5.5, 'From deep in the lake, a huge cloud of carbon dioxide burst out.', ['deep', 'carbon', 'dioxide'])]

# ---------- S4: the cloud rolls downhill ----------
def ground4(x):
    if x < 330:
        return 560
    k = min((x - 330) / 560, 1)
    return 560 + 480 * ease(k)

G4 = [(x, ground4(x)) for x in range(0, W + 10, 10)]
HOUSES4 = [(900, 46), (975, 40), (1040, 50), (820, 38)]


def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sky(d, ymax=1150)
    draw_stars(d, t, 0.6, ymax=500)
    d.polygon(G4 + [(W + 10, H), (0, H)], fill=(24, 30, 24))
    d.rectangle([60, 545, 320, 562], fill=(30, 70, 110))
    for x in range(380, 780, 46):
        bush(d, x, ground4(x) + 4, 16, (16, 34, 22))
    win = (255, 200, 110)
    for x, w in HOUSES4:
        house(d, x, ground4(x) + 4, w, (40, 36, 34), win)
    # gas layer following the ground
    front = lerp(320, W + 40, ease(ramp(t, 0.6, 5.0)))
    if front > 320:
        TH = 70
        up = [(x, ground4(x) - TH - 6 * math.sin(x / 40 + t * 2)) for x in range(60, int(front), 10)]
        lo = [(x, ground4(x) + 2) for x in range(60, int(front), 10)]
        if len(up) > 2:
            d.polygon(up + lo[::-1], fill=GAS + (95,))
            d.line(up, fill=GAS + (180,), width=3)
    a = ramp(t, 3.6, 4.1)
    if a > 0:
        bx = 640
        gy = ground4(bx)
        d.line([bx, gy - 72, bx, gy], fill=WHITE + (int(255 * a),), width=3)
        d.line([bx - 14, gy - 72, bx + 14, gy - 72], fill=WHITE + (int(255 * a),), width=3)
        d.text((bx + 26, gy - 40), '≈50 m THICK', font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='lm')
    a1 = ramp(t, 0.3, 0.7)
    d.rounded_rectangle([170, 250, 910, 400], radius=22, fill=(0, 0, 0, int(140 * a1)))
    text_c(d, (W / 2, 300), 'HEAVIER THAN AIR', F_MED, GAS + (int(255 * a1),))
    text_c(d, (W / 2, 362), 'CO₂ is about 1.5× as dense', F_SMALL, WHITE + (int(255 * a1),))
    top_label(img, 'THE CLOUD')
    return img

CAPS4 = [(0.0, 6.5, 'Heavier than air, the gas flowed down into the valleys, about fifty metres thick.', ['Heavier', 'valleys,', 'fifty', 'metres'])]

# ---------- S5: the next morning ----------
H5 = hills(8, 900, 90)
HOUSES5 = [(170, 70), (300, 60), (430, 74), (650, 66), (790, 58), (920, 72)]


def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sky(d, (14, 18, 30), (70, 64, 72), ymax=1000)
    d.polygon(H5 + [(W + 20, H), (-20, H)], fill=(20, 26, 24))
    d.rectangle([0, 1040, W, H], fill=(16, 20, 18))
    for x, w in HOUSES5:
        house(d, x, 1044, w, (30, 30, 32), (24, 24, 26))
    for x in (60, 240, 540, 1020):
        bush(d, x, 1046, 26, (18, 26, 20))
    a = ramp(t, 0.3, 1.2)
    text_c(d, (W / 2, 420), '1,746', F_BIG, WHITE + (int(255 * a),))
    text_c(d, (W / 2, 590), 'PEOPLE DIED', F_MED, WHITE + (int(255 * a),))
    a2 = ramp(t, 2.0, 2.5)
    text_c(d, (W / 2, 690), '+ THOUSANDS OF LIVESTOCK', F_LABEL, AMBER + (int(255 * a2),))
    top_label(img, 'THE NEXT MORNING')
    return img

CAPS5 = [(0.0, 4.5, 'By morning, 1,746 people were dead.', ['1,746'])]

# ---------- S6: the lake turns brown ----------
rng6 = np.random.default_rng(6)
LAKE6 = [(540 + 330 * math.cos(a) * (1 + 0.06 * math.sin(3 * a)), 700 + 280 * math.sin(a) * (1 + 0.05 * math.cos(5 * a)))
         for a in np.linspace(0, 2 * math.pi, 90)]
VEG6 = [(rng6.uniform(0, W), rng6.uniform(220, 1180), rng6.uniform(8, 20)) for _ in range(500)]


def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 200, W, 1200], fill=(44, 62, 40))
    for x, y, r in VEG6:
        if math.hypot((x - 540) / 380, (y - 700) / 330) > 1:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(34, 74, 44, 200))
    d.polygon([(540 + (x - 540) * 1.1, 700 + (y - 700) * 1.1) for x, y in LAKE6], fill=(90, 80, 62))
    k = ease(ramp(t, 0.4, 2.4))
    d.polygon(LAKE6, fill=mix(BLUE_W, BROWN_W, k))
    for i in range(5):
        y = 600 + i * 50
        d.line([400, y, 680, y], fill=(255, 255, 255, 25), width=3)
    d.rectangle([0, 1180, W, H], fill=BG)
    d.rectangle([0, 0, W, 210], fill=BG)
    a = ramp(t, 0.4, 0.8)
    parts = [('BLUE', F_MED, BLUE_W), (' → ', F_MED, WHITE), ('BROWN', F_MED, (170, 120, 70))]
    tw = sum(d.textlength(p, font=f) for p, f, _ in parts)
    x = W / 2 - tw / 2
    for p, f, c in parts:
        d.text((x, 1100), p, font=f, fill=c + (int(255 * a),), anchor='lm')
        x += d.textlength(p, font=f)
    a2 = ramp(t, 3.2, 3.6)
    if a2 > 0:
        d.rounded_rectangle([330, 610, 750, 790], radius=24, fill=(0, 0, 0, int(160 * a2)))
        text_c(d, (W / 2, 700), 'HOW?', F_HUGE, AMBER + (int(255 * a2),))
    top_label(img, 'LAKE NYOS FROM ABOVE')
    return img

CAPS6 = [(0.0, 3.0, 'And the blue lake had turned brown.', ['blue', 'brown.']),
         (3.0, 6.5, 'How can a lake suddenly release a deadly gas?', ['deadly', 'gas?'])]

# ---------- S7: magma below, gas seeps in ----------
rng7 = np.random.default_rng(7)
SEEP = [(rng7.uniform(-260, 260), rng7.uniform(0, 1)) for _ in range(40)]


def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sky(d, ymax=SY - 40)
    gas = 0.15 + 0.85 * ramp(t, 3.0, 8.0)
    d = xsec(img, gas=gas)
    # magma at the bottom
    arr = to_arr(img)
    for i in range(5):
        glow(arr, 140 + i * 200, 1185, 110, (255, 90, 30), 0.9)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1160, W, 1210], fill=(200, 70, 20, 120))
    # rising gas through cracks
    for sx in (-200, -60, 90, 230):
        d.line([CX + sx, 1160, CX + sx * 0.7, SY + BD - 20], fill=(30, 24, 20), width=3)
    for sx, ph in SEEP:
        q = (ph + t * 0.35) % 1
        y = lerp(1160, SY + BD - 30, q)
        x = CX + sx * (1 - 0.4 * q)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=GAS + (int(220 * min(q * 4, 1)),))
    d.rounded_rectangle([300, 1112, 780, 1172], radius=14, fill=(0, 0, 0, 215))
    d.text((W / 2, 1142), 'MAGMA · ~80 km DOWN', font=F_SMALL, fill=(255, 200, 150), anchor='mm')
    # saturation meter
    a = ramp(t, 3.2, 3.6)
    if a > 0:
        mx, my0, my1 = 990, 300, 760
        d.rounded_rectangle([mx - 26, my0, mx + 26, my1], radius=20, outline=WHITE + (int(220 * a),), width=4)
        fh = (my1 - my0 - 12) * gas
        d.rounded_rectangle([mx - 18, my1 - 6 - fh, mx + 18, my1 - 6], radius=14, fill=GAS + (int(230 * a),))
        d.text((mx, my0 - 30), 'GAS', font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='mm')
    top_label(img, 'THE SOURCE')
    return img

CAPS7 = [(0.0, 4.3, 'Magma far below leaks carbon dioxide into the deep water of the lake.', ['Magma', 'carbon', 'dioxide', 'deep']),
         (4.3, 8.0, 'It built up for years, like a sealed bottle of soda.', ['built', 'soda.'])]

# ---------- S8: what set it off? ----------
CARDS8 = [('A LANDSLIDE?', 4.8), ('AN EARTHQUAKE?', 5.8), ('COLD RAIN?', 6.9)]


def s8(t):
    img = Image.new('RGB', (W, H), BG)
    shake = 6 * math.sin(t * 60) * (ramp(t, 5.8, 6.0) - ramp(t, 6.7, 6.9))
    sky(ImageDraw.Draw(img), ymax=SY - 40)
    d = xsec(img, gas=1.0 - 0.7 * ramp(t, 0.8, 4.0))
    # fizz
    k = ramp(t, 0.8, 1.3) * (1 - ramp(t, 4.0, 4.5))
    if k > 0:
        rng = np.random.default_rng(int(t * 30))
        for _ in range(70):
            x = rng.uniform(CX - 300, CX + 300); y = rng.uniform(SY + 10, SY + BD - 60)
            r = rng.uniform(3, 9)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(220, 245, 240, int(200 * k)), width=2)
    # landslide rocks
    lr = ramp(t, 4.8, 5.8)
    if 0 < lr < 1:
        for i in range(6):
            x = lerp(CX - BW - 40 + i * 14, CX - BW + 90 + i * 10, lr)
            y = lerp(SY - 50 - i * 6, SY + 60 + i * 8, lr ** 1.5)
            d.ellipse([x - 12, y - 10, x + 12, y + 10], fill=(120, 100, 80))
    # rain
    rn = ramp(t, 6.9, 7.2)
    if rn > 0:
        for i in range(40):
            x = (i * 53 + t * 40) % W
            y = (i * 97 + t * 900) % (SY - 260) + 240
            d.line([x, y, x - 6, y + 26], fill=(170, 200, 230, int(160 * rn)), width=2)
    y0 = 270
    for i, (s, t0) in enumerate(CARDS8):
        a = ramp(t, t0, t0 + 0.3)
        if a > 0:
            yy = y0 + i * 82
            d.rounded_rectangle([250, yy - 34, 830, yy + 34], radius=16, fill=(0, 0, 0, int(170 * a)))
            text_c(d, (W / 2, yy), s, F_LABEL, WHITE + (int(255 * a),))
    a = ramp(t, 7.9, 8.2)
    if a > 0:
        d.rounded_rectangle([280, 640, 800, 750], radius=18, fill=(0, 0, 0, int(190 * a)), outline=AMBER + (int(255 * a),), width=5)
        text_c(d, (W / 2, 695), 'STILL DEBATED', F_MED, AMBER + (int(255 * a),))
    top_label(img, 'WHAT SET IT OFF?')
    if shake:
        img = img.transform(img.size, Image.AFFINE, (1, 0, shake, 0, 1, 0))
    return img

CAPS8 = [(0.0, 4.6, 'Then something stirred it, and the gas fizzed out at once.', ['stirred', 'fizzed', 'once.']),
         (4.6, 9.5, "A landslide? An earthquake? Cold rain? It's still debated.", ['landslide?', 'earthquake?', 'rain?', 'debated.'])]

# ---------- S9: the pipes ----------
def s9(t):
    img = Image.new('RGB', (W, H), BG)
    sky(ImageDraw.Draw(img), ymax=SY - 40)
    d = xsec(img, gas=0.9 - 0.75 * ramp(t, 1.0, 8.0))
    pipes = [(CX, 0.3)]
    if t > 5.1:
        pipes += [(CX - 170, 5.1), (CX + 170, 5.4)]
    for px, t0 in pipes:
        a = ramp(t, t0, t0 + 0.5)
        by = SY + BD * math.sin(math.pi * (px - CX + BW) / (2 * BW)) ** 0.75 - 30
        d.line([px, SY - 60, px, lerp(SY - 60, by, a)], fill=(200, 205, 215), width=12)
        if a >= 1:
            f = ramp(t, t0 + 0.6, t0 + 1.2)
            for j in range(40):
                q = ((j / 40) + t * 0.8) % 1
                sx = (j * 0.618 % 1) - 0.5
                x = px + sx * 140 * q
                y = SY - 60 - 230 * f * 4 * q * (1 - q)
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(225, 240, 245, int(220 * (1 - q) * f)))
            for j in range(6):
                q = ((j / 6) + t * 0.6) % 1
                y = lerp(by, SY - 60, q)
                d.ellipse([px - 4, y - 4, px + 4, y + 4], fill=GAS + (200,))
    a = ramp(t, 1.0, 1.3)
    d.text((CX + 26, SY + BD - 70), '≈200 m', font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='lm')
    a1 = ramp(t, 0.5, 0.9)
    d.rounded_rectangle([60, 1090, 470, 1170], radius=16, fill=(0, 0, 0, int(160 * a1)))
    d.text((265, 1130), '2001 · 1 PIPE', font=F_LABEL, fill=AMBER + (int(255 * a1),), anchor='mm')
    a2 = ramp(t, 5.2, 5.6)
    d.rounded_rectangle([610, 1090, 1020, 1170], radius=16, fill=(0, 0, 0, int(160 * a2)))
    d.text((815, 1130), '2011 · +2 PIPES', font=F_LABEL, fill=CYAN + (int(255 * a2),), anchor='mm')
    top_label(img, 'THE FIX')
    return img

CAPS9 = [(0.0, 5.0, 'Since 2001, a pipe has let the gas out slowly, in a fountain.', ['2001,', 'pipe', 'slowly,', 'fountain.']),
         (5.0, 8.0, 'Two more were added in 2011.', ['Two', '2011.'])]

# ---------- S10: Monoun + end ----------
def s10(t):
    cam = Cam(10.45, 6.0, 180)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    nx, ny = cam.xy(*NYOS)
    mx, my = cam.xy(*MONOUN)
    pin(d, nx, ny, 0.2, t, 'NYOS · 1986')
    pin(d, mx, my, 1.4, t, 'MONOUN · 1984', col=CYAN, left=False)
    a = ramp(t, 3.4, 3.8) * (1 - ramp(t, 5.7, 6.0))
    if a > 0:
        d.rounded_rectangle([290, 1010, 790, 1130], radius=20, fill=(0, 0, 0, int(170 * a)))
        text_c(d, (W / 2, 1070), '37 PEOPLE DIED', F_MED, CYAN + (int(255 * a),))
    top_label(img, 'IT HAD HAPPENED BEFORE', 1 - ramp(t, 5.7, 6.0))
    a2 = ramp(t, 5.9, 6.3)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(240 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0.0, 5.0, 'And two years before Nyos, gas from nearby Lake Monoun killed 37 people.', ['two', 'years', 'Monoun', '37'])]

SCENES = [
    ('s01', s1, 9.5, CAPS1),
    ('s02', s2, 6.5, CAPS2),
    ('s03', s3, 5.5, CAPS3),
    ('s04', s4, 6.5, CAPS4),
    ('s05', s5, 4.5, CAPS5),
    ('s06', s6, 6.5, CAPS6),
    ('s07', s7, 8.0, CAPS7),
    ('s08', s8, 9.5, CAPS8),
    ('s09', s9, 8.0, CAPS9),
    ('s10', s10, 9.0, CAPS10),
]

SPOKEN = {
    'In 1986, a lake in Cameroon killed 1,746 people overnight.':
        'In nineteen eighty-six, a lake in Cameroon killed seventeen hundred and forty-six people overnight.',
    'On August 21st, villages near Lake Nyos heard a rumble like thunder.':
        'On August the twenty-first, villages near Lake Nyos heard a rumble like thunder.',
    'By morning, 1,746 people were dead.': 'By morning, seventeen hundred and forty-six people were dead.',
    'Since 2001, a pipe has let the gas out slowly, in a fountain.':
        'Since two thousand and one, a pipe has let the gas out slowly, in a fountain.',
    'Two more were added in 2011.': 'Two more were added in twenty eleven.',
    'And two years before Nyos, gas from nearby Lake Monoun killed 37 people.':
        'And two years before Nyos, gas from nearby Lake Monoun killed thirty-seven people.',
}


def SFX(tr, G):
    tr.wind([(0, 0.7), (G('s02', 0), 0.6), (G('s03', 0), 0.4), (G('s04', 0), 0.8), (G('s05', 0), 0.9),
             (G('s07', 0), 0.4), (G('s09', 0), 0.5), (G('s10', 0), 0.7), (G('s10', 8.5), 0.6), (G('s10', 9.0), 0.0)])
    tr.waves(G('s01', 0), G('s01', 9.5), 0.06)
    tr.rumble(G('s02', 4.4), G('s02', 6.5), 0.35)
    tr.rumble(G('s03', 0.1), G('s03', 2.4), 0.3)
    tr.gurgle(G('s03', 0.2), G('s03', 1.6), 0.25)
    tr.whoosh(G('s03', 0.8), G('s03', 2.4), 0.3, 200, 1500)
    tr.whoosh(G('s04', 0.6), G('s04', 5.0), 0.07, 150, 700)
    tr.gurgle(G('s07', 1.0), G('s07', 7.0), 0.08)
    tr.gurgle(G('s08', 0.8), G('s08', 4.0), 0.2)
    tr.rumble(G('s08', 5.8), G('s08', 6.9), 0.3)
    tr.gurgle(G('s09', 1.0), G('s09', 7.5), 0.12)
