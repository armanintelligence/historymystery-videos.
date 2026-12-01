"""Long video: Lake Nyos, 1986, full story (1920x1080). Build with HM_FORMAT=long.
Visuals: night and day landscapes, maps, lake cross-sections, a gas cloud, houses, gauges, pipes,
a natural dam. No people, animals or birds. Natural sounds only."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *
from narration import CAPS as _CAPS, SPOKEN

assert W == 1920, 'build with HM_FORMAT=long'

NYOS = (10.30, 6.44)
MONOUN = (10.59, 5.58)
YAOUNDE = (11.52, 3.87)
RED = (255, 90, 70)
BLUE_W = (38, 104, 160)
RUST = (150, 66, 34)
GAS = (150, 225, 210)
VB = 830
F_TITLE = font('InterDisplay-Black.otf', 150)

# Narration timing, measured with the narrator voice: scene -> (length, start of each caption chunk)
T = {}  # filled below


def k(sc, i):
    return T[sc][1][i]


def A(c, a):
    return c + (int(255 * max(0.0, min(1.0, a))),)


def mix(c1, c2, q):
    return tuple(int(lerp(a, b, q)) for a, b in zip(c1, c2))


def new(bg=BG):
    img = Image.new('RGB', (W, H), bg)
    return img, ImageDraw.Draw(img, 'RGBA')


def sky(d, top=(4, 6, 13), bot=(14, 24, 46), y0=0, y1=H):
    for i in range(y0, y1, 6):
        d.rectangle([0, i, W, i + 6], fill=mix(top, bot, (i - y0) / max(1, y1 - y0)))


def hills(seed, base, amp, x0=-20, x1=W + 20, step=12):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 3)
    return [(x, base - amp * (0.55 * math.sin(x / 260 + ph[0]) + 0.3 * math.sin(x / 117 + ph[1]) + 0.15 * math.sin(x / 47 + ph[2])))
            for x in range(x0, x1 + step, step)]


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


def card(d, x0, y0, x1, y1, a=1.0, outline=None):
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(0, 0, 0, int(175 * a)),
                        outline=A(outline, a) if outline else None, width=5 if outline else 0)


def pin(d, x, y, t0, t, label=None, col=AMBER, side='l', f=F_LABEL):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    q = ((t - t0) % 1.2) / 1.2
    pr = 26 + 36 * q
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=A(col, 0.8 * a * (1 - q)), width=4)
    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=A(col, a))
    if label:
        if side == 'l':
            d.text((x - 30, y), label, font=f, fill=A(WHITE, a), anchor='rm')
        else:
            d.text((x + 30, y), label, font=f, fill=A(WHITE, a), anchor='lm')


def chapter(img, n, name, a=1.0):
    top_label(img, f'CHAPTER {n} · {name}', a)


# ---------- lake cross-section (side view) ----------
SY, BW, BD, CX = 340, 560, 450, 960  # surface y, half-width, depth in px, centre x
BASIN = [(CX - BW + i * (2 * BW / 60), SY + BD * math.sin(math.pi * i / 60) ** 0.75) for i in range(61)]
rngG = np.random.default_rng(9)
GASDOTS = []
while len(GASDOTS) < 1100:
    x, y = rngG.uniform(CX - BW, CX + BW), rngG.uniform(SY + 150, SY + BD)
    yb = SY + BD * math.sin(math.pi * (x - CX + BW) / (2 * BW)) ** 0.75
    if y < yb - 10:
        GASDOTS.append((x, y, rngG.uniform(0, 1)))


def basin_y(x):
    q = min(max((x - CX + BW) / (2 * BW), 0), 1)
    return SY + BD * math.sin(math.pi * q) ** 0.75


def xsec(img, gas=0.0, water=BLUE_W, deep=None, layers=True, sky_on=True):
    d = ImageDraw.Draw(img, 'RGBA')
    if sky_on:
        sky(d, y1=SY - 40)
    d.rectangle([0, SY - 40, W, H], fill=(52, 40, 30))
    d.rectangle([0, SY - 40, W, SY - 14], fill=(40, 62, 38))
    for i, col in enumerate([(62, 46, 34), (72, 54, 38), (58, 50, 50)]):
        d.rectangle([0, SY + 120 + i * 160, W, SY + 280 + i * 160], fill=col)
    d.polygon([(CX - BW - 70, SY - 40), (CX + BW + 70, SY - 40)] + BASIN[::-1], fill=(38, 30, 24))
    poly = BASIN + [(CX + BW, SY), (CX - BW, SY)]
    d.polygon(poly, fill=deep or mix(water, (8, 20, 36), 0.55))
    if layers:
        top = [(x, min(y, SY + 150)) for x, y in BASIN]
        d.polygon(top + [(CX + BW, SY), (CX - BW, SY)], fill=water)
    for x, y, r in GASDOTS:
        if r < gas:
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=GAS + (170,))
    return d


# ======================= INTRO =======================
H1 = hills(3, 700, 110)
rng1 = np.random.default_rng(2)
TREES1 = [(x, rng1.uniform(22, 40)) for x in range(-10, W + 20, 40) if not 560 < x < 1360]


def night_lake(t, mist=0.0):
    img, d = new()
    sky(d, y1=760)
    draw_stars(d, t, ymax=640)
    d.polygon(H1 + [(W + 20, H), (-20, H)], fill=(10, 16, 22))
    d.rectangle([0, 790, W, H], fill=(8, 12, 16))
    d.ellipse([560, 720, 1360, 840], fill=(14, 30, 52))
    for i in range(8):
        y = 740 + i * 11
        ww = 300 - abs(i - 4) * 40
        d.line([960 - ww, y, 960 + ww, y], fill=(40, 70, 110, int(60 + 10 * math.sin(t * 2 + i))), width=2)
    for x, h in TREES1:
        bush(d, x, 800 + 10 * math.sin(x), h, (6, 10, 14))
    if mist > 0:
        arr = to_arr(img)
        for j in range(6):
            glow(arr, 960 + (j - 2.5) * 160 * (0.4 + mist), 790 - 10 * j, 100 + 90 * mist, (60, 110, 100), 0.18 * mist)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    return img, d


def c01(t):
    img, d = night_lake(t, ramp(t, k('c01', 3) - 0.5, k('c01', 3) + 3))
    for i in range(4):
        tt = t - k('c01', 1) - 0.3 - i * 0.45
        if 0 < tt < 2.2:
            r = 30 + tt * 300
            d.arc([960 - r, 780 - r, 960 + r, 780 + r], 180, 360, fill=(255, 200, 140, int(150 * (1 - tt / 2.2))), width=4)
    a = ramp(t, 0.4, 1.0) * (1 - ramp(t, k('c01', 2) - 0.4, k('c01', 2)))
    text_c(d, (W / 2, 300), 'AUGUST 1986', F_HUGE, A(WHITE, a))
    text_c(d, (W / 2, 420), 'LAKE NYOS · CAMEROON', F_LABEL, A(AMBER, a))
    a2 = ramp(t, k('c01', 2), k('c01', 2) + 0.5)
    text_c(d, (W / 2, 300), '1,746', F_BIG, A(WHITE, a2))
    text_c(d, (W / 2, 470), 'DEAD BY MORNING', F_MED, A(WHITE, a2))
    a3 = ramp(t, k('c01', 3) + 0.2, k('c01', 3) + 0.6)
    if a3 > 0:
        card(d, 560, 540, 1360, 640, a3, outline=RED)
        text_c(d, (W / 2, 590), 'NO FIRE · NO LAVA · NOTHING TO SEE', F_LABEL, A(RED, a3))
    top_label(img, 'ONE NIGHT', ramp(t, 0.2, 0.6))
    return img


def c02(t):
    img, d = night_lake(t, 0.25)
    d.rectangle([0, 0, W, H], fill=(7, 11, 20, 150))
    a = ramp(t, 0.2, 0.9)
    text_c(d, (W / 2, 360), 'LAKE NYOS', F_TITLE, A(WHITE, a))
    text_c(d, (W / 2, 500), 'The lake that exhaled, and the science of defusing it', F_MED, A(AMBER, ramp(t, 0.8, 1.4)))
    return img


# ======================= 1 · A QUIET LAKE =======================
CVL = [(5.63, -1.43), (6.6, 0.25), (7.41, 1.61), (8.75, 3.58), (9.17, 4.2), (9.83, 5.03), (10.08, 5.62), (10.5, 6.25), (13.5, 7.3)]


def c03(t):
    q = ease(ramp(t, 0.0, 4.0))
    s = math.exp(lerp(math.log(14), math.log(95), q))
    cam = Cam(lerp(17, 11.0, q), lerp(2, 5.4, q), s)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    ca = ramp(t, 3.4, 3.9)
    cx, cy = cam.xy(14.0, 5.0)
    d.text((cx, cy), 'CAMEROON', font=F_MED, fill=A(GREY, 0.6 * ca), anchor='mm')
    x, y = cam.xy(*NYOS)
    pin(d, x, y, 3.0, t, 'LAKE NYOS')
    yx, yy = cam.xy(*YAOUNDE)
    pin(d, yx, yy, k('c03', 0) + 3.2, t, 'YAOUNDÉ', col=CYAN, side='r')
    a = ramp(t, k('c03', 0) + 4.0, k('c03', 0) + 4.6) * (1 - ramp(t, k('c03', 1) + 0.5, k('c03', 1) + 1))
    if a > 0:
        d.line([x, y, yx, yy], fill=A(WHITE, a), width=3)
        d.text(((x + yx) / 2 - 30, (y + yy) / 2), '≈315 km', font=F_LABEL, fill=A(WHITE, a), anchor='rm')
    a2 = ramp(t, k('c03', 2), k('c03', 2) + 1.2)
    if a2 > 0:
        pts = [cam.xy(*p) for p in CVL]
        n = 1 + int(a2 * (len(pts) - 1))
        for i in range(n):
            px, py = pts[i]
            d.polygon([(px, py - 16), (px - 14, py + 10), (px + 14, py + 10)], fill=A(RED, 0.9))
        d.line(pts[:n], fill=A(RED, 0.5), width=3)
        lx, ly = cam.xy(7.5, 2.6)
        d.text((lx, ly), 'CAMEROON VOLCANIC LINE', font=F_LABEL, fill=A(RED, a2), anchor='rm')
    a3 = ramp(t, k('c03', 1), k('c03', 1) + 0.4)
    if a3 > 0:
        d.ellipse([x - 70, y - 70, x + 70, y + 70], outline=A(AMBER, 0.8 * a3), width=4)
        d.text((x + 90, y - 50), 'OKU VOLCANIC FIELD', font=F_LABEL, fill=A(AMBER, a3), anchor='lm')
    chapter(img, 1, 'A QUIET LAKE')
    return img


def c04(t):
    img, d = new()
    sky(d, y1=SY - 40)
    t1, t2 = k('c04', 1), k('c04', 2)
    # stage 1: magma meets groundwater (0..t1), stage 2: crater fills
    form = ease(ramp(t, 2.5, 4.5))
    d.rectangle([0, SY - 40, W, H], fill=(52, 40, 30))
    d.rectangle([0, SY - 40, W, SY - 14], fill=(40, 62, 38))
    d.rectangle([0, SY + 140, W, SY + 220], fill=(40, 70, 100))  # groundwater layer
    d.text((60, SY + 180), 'GROUNDWATER', font=F_SMALL, fill=A(CYAN, 1 - form), anchor='lm')
    # magma dyke rising
    mh = ramp(t, 0.3, 2.5)
    my = lerp(VB, SY + 200, mh)
    d.polygon([(CX - 30, VB), (CX + 30, VB), (CX + 12, my), (CX - 12, my)], fill=(220, 80, 30))
    d.text((CX + 60, VB - 40), 'MAGMA', font=F_SMALL, fill=A((255, 180, 120), 1 - form), anchor='lm')
    if form > 0:
        bas = [(x, SY - 40 + (y - SY + 40) * form) for x, y in BASIN]
        d.polygon([(CX - BW - 70, SY - 40), (CX + BW + 70, SY - 40)] + bas[::-1], fill=(38, 30, 24))
        fill_ = ramp(t, 4.5, t1)
        if fill_ > 0:
            wl = lerp(SY + BD, SY, fill_)
            pts = [(x, max(y, wl)) for x, y in bas]
            d.polygon(pts + [(CX + BW, wl), (CX - BW, wl)], fill=BLUE_W)
    fl = ramp(t, 2.4, 2.6) * (1 - ramp(t, 2.8, 4.0))
    if fl > 0:
        arr = to_arr(img)
        glow(arr, CX, SY + 120, 260, (255, 220, 170), 1.6 * fl)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, t1, t1 + 0.4)
    if a > 0:
        d.line([CX - BW, SY - 70, CX + BW, SY - 70], fill=A(WHITE, a), width=3)
        for xx in (CX - BW, CX + BW):
            d.line([xx, SY - 84, xx, SY - 56], fill=A(WHITE, a), width=3)
        card(d, CX - 130, SY - 110, CX + 130, SY - 30, a)
        text_c(d, (CX, SY - 70), '≈2 km', F_LABEL, A(WHITE, a))
        d.line([CX + 90, SY, CX + 90, SY + BD - 4], fill=A(WHITE, a), width=3)
        d.text((CX + 110, SY + BD / 2 + 40), '208 m', font=F_MED, fill=A(WHITE, a), anchor='lm')
    a2 = ramp(t, t2, t2 + 0.4)
    if a2 > 0:
        card(d, 1520, 140, 1880, 300, a2)
        text_c(d, (1700, 190), 'AGE?', F_LABEL, A(AMBER, a2))
        text_c(d, (1700, 250), '≈400 – 12,000 yrs', F_LABEL, A(WHITE, a2))
    top_label(img, 'CHAPTER 1 · A QUIET LAKE  ·  A MAAR')
    return img


H5 = hills(5, 520, 70)
VILL5 = [('NYOS', 760, 0.0), ('KAM', 1080, 0.35), ('CHA', 1400, 0.7), ('SUBUM', 1700, 1.05)]


def c05(t):
    img, d = new()
    sky(d, (40, 70, 110), (190, 150, 110), y1=H)
    arr = to_arr(img)
    glow(arr, 1500, 470, 90, (255, 200, 120), 0.9)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    # high ground with the lake on the left, sloping down into a valley
    ground = [(x, 430 + 330 * ease(min(max((x - 520) / 700, 0), 1))) for x in range(0, W + 10, 10)]
    d.polygon(ground + [(W, H), (0, H)], fill=(44, 70, 40))
    d.ellipse([90, 395, 470, 450], fill=(70, 140, 190))
    d.text((280, 360), 'LAKE NYOS', font=F_LABEL, fill=WHITE, anchor='mm')
    for x in range(30, W, 55):
        gy = 430 + 330 * ease(min(max((x - 520) / 700, 0), 1))
        if not 80 < x < 480:
            bush(d, x, gy + 6, 14 + (x * 7 % 9), (28, 52, 30))
    for name, x, dt in VILL5:
        a = ramp(t, k('c05', 0) + 2.2 + dt, k('c05', 0) + 2.6 + dt)
        gy = 430 + 330 * ease(min(max((x - 520) / 700, 0), 1))
        for j in (-50, 0, 50):
            house(d, x + j, gy + 4 + j * 0.25, 40, (120, 96, 72))
        if a > 0:
            card(d, x - 110, gy - 150, x + 110, gy - 90, a)
            text_c(d, (x, gy - 120), name, F_LABEL, A(AMBER, a))
    a2 = ramp(t, k('c05', 1), k('c05', 1) + 0.4)
    if a2 > 0:
        card(d, 90, 150, 760, 250, a2)
        text_c(d, (425, 200), 'NO ONE SAW A THREAT', F_LABEL, A(WHITE, a2))
    top_label(img, 'CHAPTER 1 · A QUIET LAKE')
    return img


# ======================= 2 · THE NIGHT =======================
def clock(d, cx, cy, r, hh, mm, a=1.0):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0, int(160 * a)), outline=A(WHITE, a), width=5)
    for i in range(12):
        an = i / 12 * 2 * math.pi
        d.line([cx + 0.82 * r * math.sin(an), cy - 0.82 * r * math.cos(an), cx + 0.93 * r * math.sin(an), cy - 0.93 * r * math.cos(an)],
               fill=A(WHITE, a), width=4)
    ah = (hh % 12 + mm / 60) / 12 * 2 * math.pi
    am = mm / 60 * 2 * math.pi
    d.line([cx, cy, cx + 0.5 * r * math.sin(ah), cy - 0.5 * r * math.cos(ah)], fill=A(AMBER, a), width=9)
    d.line([cx, cy, cx + 0.78 * r * math.sin(am), cy - 0.78 * r * math.cos(am)], fill=A(WHITE, a), width=5)


def c06(t):
    img, d = night_lake(t)
    a = ramp(t, 0.3, 0.8)
    mm = 25 + 5 * ramp(t, 0.5, 3.0)
    clock(d, 960, 330, 150, 9, mm, a)
    text_c(d, (960, 530), '≈9:30 PM · 21 AUGUST 1986', F_LABEL, A(WHITE, a))
    t1 = k('c06', 1)
    for i in range(6):
        tt = t - t1 - 0.4 - i * 0.5
        if 0 < tt < 2.4:
            r = 40 + tt * 320
            d.arc([960 - r, 780 - r, 960 + r, 780 + r], 180, 360, fill=(255, 200, 140, int(170 * (1 - tt / 2.4))), width=5)
    a2 = ramp(t, t1 + 1.0, t1 + 1.4)
    if a2 > 0:
        card(d, 1420, 230, 1840, 330, a2)
        text_c(d, (1630, 280), 'RUMBLE · 15–20 s', F_LABEL, A(AMBER, a2))
    chapter(img, 2, 'THE NIGHT')
    return img


rng7 = np.random.default_rng(3)
BUB7 = [(rng7.uniform(-120, 120), rng7.uniform(0, 1), rng7.uniform(4, 11)) for _ in range(160)]
SPRAY7 = [(rng7.uniform(-1, 1), rng7.uniform(0.5, 1), rng7.uniform(0, 1)) for _ in range(260)]


def c07(t):
    img = Image.new('RGB', (W, H), BG)
    t1, t2, t3 = k('c07', 1), k('c07', 2), k('c07', 3)
    drop = 14 * ramp(t, t3, t3 + 1.0)
    d = xsec(img, gas=1.0 - 0.8 * ramp(t, 0.8, t1 + 2))
    if drop:
        d.rectangle([CX - BW + 30, SY - 6, CX + BW - 30, SY + drop], fill=(38, 30, 24))
        d.line([CX - BW + 40, SY, CX + BW - 40, SY], fill=A(WHITE, 0.6), width=2)
    q = ramp(t, 0.2, 0.9)
    for bx, ph, r in BUB7:
        y = SY + BD - 40 - ((ph + t * 0.9) % 1) * (BD - 40)
        x = CX + bx * (0.5 + 0.5 * (y - SY) / BD)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(200, 240, 235, int(200 * q)), width=2)
    f = ramp(t, t1 - 0.4, t1 + 0.6) * (1 - 0.7 * ramp(t, t2 + 1, t3 + 1))
    if f > 0:
        for sx, sh, ph in SPRAY7:
            qq = (ph + t * 0.7) % 1
            hgt = 190 * sh * f
            x = CX + sx * 180 * qq
            y = SY - 20 - hgt * 4 * qq * (1 - qq)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(225, 240, 245, int(220 * (1 - qq))))
        a = ramp(t, t1, t1 + 0.4)
        d.line([CX - 260, SY - 20, CX - 260, SY - 200], fill=A(WHITE, a), width=3)
        d.text((CX - 285, SY - 110), '≈100 m', font=F_MED, fill=A(WHITE, a), anchor='rm')
    w = ramp(t, t2, t2 + 1.8)
    if 0 < w < 1:
        wx = lerp(CX, CX - BW - 40, w)
        hh = 110 * math.sin(math.pi * w)
        d.polygon([(wx - 90, SY), (wx, SY - hh), (wx + 90, SY)], fill=(180, 220, 240, 200))
    a2 = ramp(t, t2 + 0.4, t2 + 0.8)
    if a2 > 0:
        card(d, 40, 150, 420, 240, a2)
        text_c(d, (230, 195), 'WAVE ≥ 25 m', F_LABEL, A(CYAN, a2))
    a3 = ramp(t, t3 + 0.3, t3 + 0.7)
    if a3 > 0:
        card(d, 1450, 150, 1860, 240, a3)
        text_c(d, (1655, 195), 'LAKE LEVEL −1 m', F_LABEL, A(AMBER, a3))
    chapter(img, 2, 'THE NIGHT')
    return img


def c08(t):
    img = Image.new('RGB', (W, H), BG)
    d = xsec(img, gas=0.15)
    c = ramp(t, 0.2, 3.5)
    arr = to_arr(img)
    for i in range(9):
        glow(arr, CX + (i - 4) * 120 * (0.6 + 0.6 * c), SY - 70 - 30 * math.sin(i + t), 110 + 50 * c, (70, 130, 120), 0.38 * c)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 1.5, 2.0)
    d.line([CX + BW + 80, SY - 14, CX + BW + 80, SY - 250], fill=A(WHITE, a), width=3)
    d.text((CX + BW + 100, SY - 140), 'UP TO ≈100 m', font=F_LABEL, fill=A(WHITE, a), anchor='lm')
    text_c(d, (CX, SY - 150), 'CO₂', F_HUGE, A(GAS, ramp(t, 1.0, 1.5)))
    t1 = k('c08', 1)
    a2 = ramp(t, t1, t1 + 0.4)
    if a2 > 0:
        d.rectangle([0, 0, W, VB], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 250), 'HOW MUCH GAS?', F_MED, A(WHITE, a2))
        bars = [('≈100,000 t', 0.07, CYAN, 1.2), ('≈300,000 t', 0.19, CYAN, 1.8), ('≈1.6 million t', 1.0, AMBER, 2.6)]
        for i, (lab, v, col, dt) in enumerate(bars):
            b = ease(ramp(t, t1 + dt, t1 + dt + 0.8))
            y = 380 + i * 110
            d.rectangle([420, y - 30, 420 + 1000 * v * b, y + 30], fill=A(col, a2))
            d.text((400, y), lab, font=F_LABEL, fill=A(WHITE, a2 * ramp(t, t1 + dt, t1 + dt + 0.3)), anchor='rm')
        text_c(d, (W / 2, 730), 'PUBLISHED ESTIMATES DIFFER', F_LABEL, A(AMBER, ramp(t, t1 + 3.6, t1 + 4.0)))
    chapter(img, 2, 'THE NIGHT')
    return img


# ======================= 3 · THE CLOUD =======================
def jar(d, cx, base, label, dense, a, sink=0.0):
    d.rounded_rectangle([cx - 140, base - 340, cx + 140, base], radius=26, outline=A(WHITE, a), width=5)
    if dense:
        d.rounded_rectangle([cx - 132, base - 340 * 0.6 + sink, cx + 132, base - 8], radius=20, fill=A(GAS, 0.45 * a))
    else:
        d.rounded_rectangle([cx - 132, base - 332, cx + 132, base - 8], radius=20, fill=A((170, 190, 220), 0.15 * a))
    text_c(d, (cx, base + 50), label, F_LABEL, A(WHITE, a))


def c09(t):
    img, d = new()
    a = ramp(t, 0.2, 0.7)
    # balance beam tipping toward CO2
    tilt = 0.12 * ease(ramp(t, 1.0, 3.0))
    px, py = 960, 300
    L = 520
    lx, ly = px - L * math.cos(tilt), py - L * math.sin(tilt)
    rx, ry = px + L * math.cos(tilt), py + L * math.sin(tilt)
    d.polygon([(px - 40, 700), (px + 40, 700), (px, py)], fill=A((90, 100, 120), a))
    d.line([lx, ly, rx, ry], fill=A(WHITE, a), width=10)
    for x, y, lab, dense in ((lx, ly, 'AIR', False), (rx, ry, 'CO₂', True)):
        d.line([x, y, x, y + 80], fill=A(WHITE, a), width=4)
        d.rectangle([x - 150, y + 80, x + 150, y + 300], outline=A(WHITE, a), width=4,
                    fill=A(GAS, 0.45 * a) if dense else A((170, 190, 220), 0.12 * a))
        text_c(d, (x, y + 190), lab, F_MED, A(GAS if dense else WHITE, a))
    a2 = ramp(t, 3.0, 3.4)
    text_c(d, (960, 210), '≈1.5× AS DENSE AS AIR', F_MED, A(AMBER, a2))
    t1 = k('c09', 1)
    a3 = ramp(t, t1, t1 + 0.4)
    if a3 > 0:
        d.rectangle([0, 100, W, H], fill=(7, 11, 20, int(255 * a3)))
        # gas pouring down a slope
        slope = [(x, 260 + 0.32 * x) for x in range(200, 1760, 20)]
        d.line(slope, fill=A((90, 110, 90), a3), width=8)
        fr = lerp(200, 1740, ease(ramp(t, t1 + 0.4, t1 + 4.5)))
        up = [(x, 260 + 0.32 * x - 60 - 8 * math.sin(x / 50 + t * 2)) for x in range(200, int(fr), 20)]
        lo = [(x, 260 + 0.32 * x) for x in range(200, int(fr), 20)]
        if len(up) > 2:
            d.polygon(up + lo[::-1], fill=A(GAS, 0.45 * a3))
        text_c(d, (700, 250), 'IT SINKS, AND FLOWS DOWNHILL', F_LABEL, A(GAS, a3))
    chapter(img, 3, 'THE CLOUD')
    return img


def ground10(x):
    if x < 420:
        return 330
    q = min((x - 420) / 1100, 1)
    return 330 + 470 * ease(q)

G10 = [(x, ground10(x)) for x in range(0, W + 10, 10)]
HOUSES10 = [(1350, 46), (1440, 40), (1530, 50), (1620, 44), (1710, 38), (1260, 40)]


def c10(t):
    img, d = new()
    sky(d, y1=H)
    draw_stars(d, t, 0.6, ymax=360)
    d.polygon(G10 + [(W + 10, H), (0, H)], fill=(24, 30, 24))
    d.rectangle([60, 318, 400, 332], fill=(30, 70, 110))
    for x in range(470, 1220, 50):
        bush(d, x, ground10(x) + 4, 16, (16, 34, 22))
    win = (255, 200, 110)
    for x, w in HOUSES10:
        house(d, x, ground10(x) + 4, w, (40, 36, 34), win)
    front = lerp(400, W + 40, ease(ramp(t, 0.3, k('c10', 1) + 2.5)))
    TH = 90
    up = [(x, ground10(x) - TH - 7 * math.sin(x / 40 + t * 2)) for x in range(60, int(front), 10)]
    lo = [(x, ground10(x) + 2) for x in range(60, int(front), 10)]
    if len(up) > 2:
        d.polygon(up + lo[::-1], fill=GAS + (95,))
        d.line(up, fill=GAS + (180,), width=3)
    a = ramp(t, 1.8, 2.3)
    if a > 0:
        bx = 1000
        gy = ground10(bx)
        d.line([bx, gy - 92, bx, gy], fill=A(WHITE, a), width=3)
        d.line([bx - 14, gy - 92, bx + 14, gy - 92], fill=A(WHITE, a), width=3)
        d.text((bx + 26, gy - 60), '≈50 m THICK', font=F_LABEL, fill=A(WHITE, a), anchor='lm')
    t1 = k('c10', 1)
    a2 = ramp(t, t1, t1 + 0.4)
    if a2 > 0:
        card(d, 1240, 140, 1860, 240, a2)
        text_c(d, (1550, 190), '≈20–50 km/h', F_MED, A(AMBER, a2))
    chapter(img, 3, 'THE CLOUD')
    return img


def c11(t):
    cam = Cam(10.35, 6.45, 1500)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*NYOS)
    pin(d, x, y, 0.2, t, 'LAKE NYOS')
    px_per_km = cam.s / 111.0
    r23 = 23 * px_per_km * ease(ramp(t, 0.6, 2.4))
    if r23 > 2:
        d.ellipse([x - r23, y - r23, x + r23, y + r23], fill=A(GAS, 0.16), outline=A(GAS, 0.9), width=4)
    a = ramp(t, 2.2, 2.6)
    d.text((x - 25 * px_per_km * 0.72 - 30, y - 25 * px_per_km * 0.72 - 20), '≈23 km · LETHAL', font=F_LABEL, fill=A(GAS, a), anchor='rm')
    t1 = k('c11', 1)
    r25 = 25 * px_per_km * ease(ramp(t, t1, t1 + 1.0))
    if r25 > 2:
        for i in range(0, 360, 8):
            d.arc([x - r25, y - r25, x + r25, y + r25], i, i + 4, fill=A(AMBER, 0.9), width=4)
    a1 = ramp(t, t1 + 1.0, t1 + 1.4)
    d.text((x - 25 * px_per_km * 0.72 - 14, y + 25 * px_per_km * 0.72), 'UP TO ≈25 km', font=F_LABEL, fill=A(AMBER, a1), anchor='rm')
    t2, t3 = k('c11', 2), k('c11', 3)
    a2 = ramp(t, t2, t2 + 0.4)
    if a2 > 0:
        card(d, 1330, 150, 1880, 800, a2)
        text_c(d, (1605, 200), 'CO₂ IN THE AIR', F_LABEL, A(WHITE, a2))
        base = 720
        hN = 6
        hL = 380 * ease(ramp(t, t3, t3 + 1.2))
        d.rectangle([1420, base - hN, 1540, base], fill=A(CYAN, a2))
        d.rectangle([1670, base - hL, 1790, base], fill=A(RED, a2))
        text_c(d, (1480, base + 40), 'NORMAL', F_SMALL, A(WHITE, a2))
        text_c(d, (1730, base + 40), 'NEAR LAKE', F_SMALL, A(WHITE, ramp(t, t3, t3 + 0.3)))
        text_c(d, (1480, base - 50), '< 0.1%', F_LABEL, A(CYAN, a2))
        text_c(d, (1730, base - hL - 40), '≈10%', F_LABEL, A(RED, ramp(t, t3 + 0.8, t3 + 1.2)))
    sb = 10 * px_per_km
    d.line([120, 760, 120 + sb, 760], fill=WHITE, width=4)
    d.text((120 + sb / 2, 730), '10 km', font=F_SMALL, fill=WHITE, anchor='mm')
    chapter(img, 3, 'THE CLOUD')
    return img


HOUSES12 = [(300, 70), (520, 60), (760, 76), (1120, 66), (1360, 58), (1600, 72)]


def c12(t):
    img, d = new()
    sky(d, y1=H)
    draw_stars(d, t, 0.5, ymax=500)
    d.rectangle([0, 760, W, H], fill=(16, 20, 18))
    dim = ramp(t, 0.5, 3.0)
    for x, w in HOUSES12:
        house(d, x, 764, w, (34, 32, 32), mix((255, 200, 110), (40, 36, 30), dim))
    for x in (130, 640, 940, 1480, 1800):
        bush(d, x, 766, 30, (18, 26, 20))
    up = [(x, 650 - 10 * math.sin(x / 70 + t * 1.5)) for x in range(-10, W + 20, 20)]
    d.polygon(up + [(W + 20, 770), (-10, 770)], fill=GAS + (70,))
    t1, t2, t3 = k('c12', 1), k('c12', 2), k('c12', 3)
    a1 = ramp(t, t1, t1 + 0.4) * (1 - ramp(t, t2 - 0.3, t2))
    if a1 > 0:
        card(d, 420, 200, 1500, 330, a1)
        text_c(d, (960, 265), 'ROTTEN EGGS? GUNPOWDER?', F_MED, A(WHITE, a1))
    a2 = ramp(t, t2, t2 + 0.4)
    if a2 > 0:
        card(d, 420, 200, 1500, 330, a2, outline=GAS)
        text_c(d, (960, 265), 'ONLY CO₂ IN THE SAMPLES', F_MED, A(GAS, a2))
    a3 = ramp(t, t3 + 0.3, t3 + 0.7)
    if a3 > 0:
        card(d, 520, 380, 1400, 470, a3)
        text_c(d, (960, 425), 'CO₂ CAN TRICK THE SENSE OF SMELL', F_LABEL, A(AMBER, a3))
    chapter(img, 3, 'THE CLOUD')
    return img


# ======================= 4 · THE MORNING =======================
H13 = hills(8, 700, 80)


def c13(t):
    img, d = new()
    sky(d, (14, 18, 30), (80, 74, 82), y1=800)
    d.polygon(H13 + [(W + 20, H), (-20, H)], fill=(20, 26, 24))
    d.rectangle([0, 790, W, H], fill=(16, 20, 18))
    for x, w in HOUSES12:
        house(d, x, 794, w, (30, 30, 32), (24, 24, 26))
    a = ramp(t, 0.3, 1.0)
    text_c(d, (W / 2, 260), '1,746', F_BIG, A(WHITE, a))
    text_c(d, (W / 2, 420), 'PEOPLE DIED', F_MED, A(WHITE, a))
    a2 = ramp(t, 2.6, 3.0)
    text_c(d, (W / 2, 510), '+ ≈3,500 LIVESTOCK', F_LABEL, A(AMBER, a2))
    t1 = k('c13', 1)
    a3 = ramp(t, t1, t1 + 0.4)
    if a3 > 0:
        card(d, 660, 570, 1260, 660, a3)
        text_c(d, (960, 615), '≈4,000 FLED THE AREA', F_LABEL, A(CYAN, a3))
    chapter(img, 4, 'THE MORNING')
    return img


rng14 = np.random.default_rng(6)
LAKE14 = [(700 + 380 * math.cos(a) * (1 + 0.06 * math.sin(3 * a)), 470 + 250 * math.sin(a) * (1 + 0.05 * math.cos(5 * a)))
          for a in np.linspace(0, 2 * math.pi, 90)]
VEG14 = [(rng14.uniform(0, W), rng14.uniform(110, 840), rng14.uniform(8, 20)) for _ in range(700)]
FE = [(rng14.uniform(1400, 1800), rng14.uniform(0, 1)) for _ in range(40)]


def c14(t):
    img, d = new()
    d.rectangle([0, 110, W, 840], fill=(44, 62, 40))
    for x, y, r in VEG14:
        if math.hypot((x - 700) / 440, (y - 470) / 300) > 1:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(34, 74, 44, 200))
    d.polygon([(700 + (x - 700) * 1.08, 470 + (y - 470) * 1.08) for x, y in LAKE14], fill=(90, 80, 62))
    q = ease(ramp(t, 1.0, 3.5))
    d.polygon(LAKE14, fill=mix(BLUE_W, RUST, q))
    d.rectangle([0, 0, W, 110], fill=BG)
    d.rectangle([0, 840, W, H], fill=BG)
    parts = [('BLUE', F_MED, BLUE_W), (' → ', F_MED, WHITE), ('RED-BROWN', F_MED, (200, 110, 70))]
    tw = sum(d.textlength(p, font=f) for p, f, _ in parts)
    x = 700 - tw / 2
    a = ramp(t, 0.4, 0.8)
    for p, f, c in parts:
        d.text((x, 780), p, font=f, fill=A(c, a), anchor='lm')
        x += d.textlength(p, font=f)
    t1 = k('c14', 1)
    a2 = ramp(t, t1, t1 + 0.4)
    if a2 > 0:
        # inset: iron-rich bottom water rising and rusting
        card(d, 1280, 150, 1880, 800, a2)
        d.rectangle([1320, 300, 1840, 760], fill=A(BLUE_W, a2))
        d.rectangle([1320, 300, 1840, 330], fill=A(RUST, a2 * ramp(t, t1 + 1.5, t1 + 3.0)))
        for fx, ph in FE:
            qq = (ph + (t - t1) * 0.25) % 1
            y = lerp(750, 310, qq)
            col = mix((120, 140, 150), RUST, ramp(qq, 0.8, 1.0))
            d.ellipse([fx - 7, y - 7, fx + 7, y + 7], fill=A(col, a2))
        text_c(d, (1580, 200), 'IRON-RICH DEEP WATER', F_SMALL, A(WHITE, a2))
        text_c(d, (1580, 250), 'RISES AND RUSTS', F_SMALL, A(AMBER, a2))
    chapter(img, 4, 'THE MORNING')
    return img


# ======================= 5 · A LOADED LAKE =======================
rng15 = np.random.default_rng(15)
SEEP = [(rng15.uniform(-1, 1), rng15.uniform(0, 1)) for _ in range(70)]


def c15(t):
    img, d = new()
    # schematic column: lake at top, crust, magma far below (not to scale)
    sky(d, y1=170)
    d.rectangle([0, 170, W, VB], fill=(52, 40, 30))
    for i, col in enumerate([(62, 46, 34), (72, 54, 38), (58, 50, 50), (70, 52, 44)]):
        d.rectangle([0, 230 + i * 130, W, 300 + i * 130], fill=col)
    d.ellipse([760, 150, 1160, 250], fill=(38, 30, 24))
    d.chord([760, 120, 1160, 250], 0, 180, fill=BLUE_W)
    d.text((1190, 175), 'LAKE NYOS', font=F_LABEL, fill=WHITE, anchor='lm')
    arr = to_arr(img)
    for i in range(6):
        glow(arr, 560 + i * 160, VB - 10, 120, (255, 90, 30), 0.9)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, VB - 50, W, VB], fill=(200, 70, 20, 140))
    a = ramp(t, 0.8, 1.3)
    card(d, 1300, VB - 150, 1860, VB - 70, a)
    text_c(d, (1580, VB - 110), 'MAGMA · ≈80 km DOWN', F_LABEL, A((255, 200, 150), a))
    d.text((60, 500), 'NOT TO SCALE', font=F_SMALL, fill=A(GREY, a), anchor='lm')
    t1, t2 = k('c15', 1), k('c15', 2)
    s = ramp(t, t1, t1 + 0.6)
    if s > 0:
        for sx, ph in SEEP:
            q = (ph + (t - t1) * 0.22) % 1
            y = lerp(VB - 50, 240, q)
            x = 960 + sx * 420 * (1 - 0.75 * q)
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=A(GAS, s * min(q * 5, 1)))
        for sx in (-300, -120, 60, 240):
            d.line([960 + sx, VB - 50, 960 + sx * 0.3, 250], fill=(30, 24, 20, int(200 * s)), width=3)
        d.text((560, 560), 'CO₂ + GROUNDWATER', font=F_LABEL, fill=A(GAS, s), anchor='rm')
    a3 = ramp(t, t2, t2 + 0.6)
    if a3 > 0:
        arr = to_arr(img)
        glow(arr, 960, 225, 60, GAS, 0.6 * a3)
        img = to_img(arr)
    chapter(img, 5, 'A LOADED LAKE')
    return img


def soda(d, cx, cy, a, fizz=0.0, t=0.0):
    pts = [(cx - 60, cy + 200), (cx + 60, cy + 200), (cx + 60, cy - 60), (cx + 25, cy - 130), (cx + 25, cy - 190),
           (cx - 25, cy - 190), (cx - 25, cy - 130), (cx - 60, cy - 60)]
    d.polygon(pts, fill=A((60, 120, 110), 0.5 * a), outline=A(WHITE, a))
    d.rectangle([cx - 32, cy - 215, cx + 32, cy - 190], fill=A(RED, a))
    for i in range(18):
        q = ((i * 0.37) + t * 0.5 * fizz) % 1
        x = cx - 40 + (i * 23) % 80
        y = cy + 190 - q * 300 * (0.2 + 0.8 * fizz)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=A(WHITE, a * (0.4 + 0.6 * fizz)))


def c16(t):
    img = Image.new('RGB', (W, H), BG)
    d = xsec(img, gas=0.85)
    a = ramp(t, 0.6, 1.0)
    d.text((CX - BW + 40, SY + 70), 'LIGHTER WATER', font=F_LABEL, fill=A(WHITE, a), anchor='lm')
    card(d, CX - 290, SY + 295, CX + 290, SY + 365, a)
    d.text((CX, SY + 330), 'DENSE, GAS-RICH DEEP WATER', font=F_LABEL, fill=A(GAS, a), anchor='mm')
    t1, t2 = k('c16', 1), k('c16', 2)
    a2 = ramp(t, t1, t1 + 0.4)
    if a2 > 0:
        for i in range(5):
            x = CX - 300 + i * 150
            y0 = SY + 30 + 18 * math.sin(t * 2 + i)
            d.line([x, y0, x, y0 + 80], fill=A(WHITE, a2), width=5)
            d.polygon([(x - 16, y0 + 70), (x + 16, y0 + 70), (x, y0 + 100)], fill=A(WHITE, a2))
        card(d, 60, 150, 560, 240, a2)
        text_c(d, (310, 195), 'PRESSURE HOLDS IT IN', F_LABEL, A(AMBER, a2))
    a3 = ramp(t, t2, t2 + 0.4)
    if a3 > 0:
        card(d, 1560, 120, 1860, 560, a3)
        soda(d, 1710, 330, a3)
        text_c(d, (1710, 590), 'SEALED', F_LABEL, A(WHITE, a3))
    chapter(img, 5, 'A LOADED LAKE')
    return img


rng17 = np.random.default_rng(17)
CHAIN = [(rng17.uniform(-90, 90), rng17.uniform(0, 1), rng17.uniform(4, 12)) for _ in range(200)]


def c17(t):
    img = Image.new('RGB', (W, H), BG)
    t1, t2, t3, t4 = k('c17', 1), k('c17', 2), k('c17', 3), k('c17', 4)
    fillg = 0.3 + 0.7 * ramp(t, 0.3, t1 - 0.3)
    burst = ramp(t, t3, t3 + 1.5)
    d = xsec(img, gas=fillg * (1 - 0.8 * burst))
    # gauge
    mx, my0, my1 = 1760, 160, 640
    d.rounded_rectangle([mx - 30, my0, mx + 30, my1], radius=22, outline=A(WHITE, 1), width=4)
    fh = (my1 - my0 - 12) * min(fillg * (1 - 0.8 * burst), 0.97)
    d.rounded_rectangle([mx - 22, my1 - 6 - fh, mx + 22, my1 - 6], radius=16, fill=A(GAS, 0.9))
    d.line([mx - 46, my0 + 12, mx + 46, my0 + 12], fill=A(RED, 1), width=4)
    d.text((mx, my0 - 26), 'LIMIT', font=F_SMALL, fill=A(RED, 1), anchor='mm')
    d.text((mx, my1 + 36), 'GAS', font=F_SMALL, fill=WHITE, anchor='mm')
    # a parcel of water lifted: bubbles appear and grow as it rises
    lift = ramp(t, t1, t2 + 2)
    if lift > 0:
        py = lerp(SY + BD - 80, SY + 60, ease(min(lift, 1)))
        d.ellipse([CX - 60, py - 40, CX + 60, py + 40], outline=A(WHITE, 0.9), width=3)
        nb = int(12 * lift)
        for i in range(nb):
            r = 3 + 6 * lift
            d.ellipse([CX - 40 + (i * 29) % 80 - r, py - 20 + (i * 17) % 40 - r, CX - 40 + (i * 29) % 80 + r, py - 20 + (i * 17) % 40 + r],
                      outline=A((220, 245, 240), 0.9), width=2)
        d.text((CX + 80, py), '↑', font=F_MED, fill=A(AMBER, 0.9), anchor='lm')
    q = ramp(t, t2, t2 + 1.0)
    if q > 0:
        for bx, ph, r in CHAIN:
            y = SY + BD - 40 - ((ph + t * 1.1) % 1) * (BD - 40)
            x = CX + bx * (0.5 + 0.5 * (y - SY) / BD) * (1 + 2 * burst)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(200, 240, 235, int(200 * q)), width=2)
    if burst > 0:
        arr = to_arr(img)
        for i in range(7):
            glow(arr, CX + (i - 3) * 130 * (0.5 + burst), SY - 100, 110 + 60 * burst, (70, 130, 120), 0.35 * burst)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, t4, t4 + 0.4)
    if a > 0:
        card(d, 560, 140, 1360, 290, a, outline=AMBER)
        text_c(d, (960, 190), 'LIMNIC ERUPTION', F_MED, A(AMBER, a))
        text_c(d, (960, 255), 'only two recorded in modern history', F_LABEL, A(WHITE, a))
    chapter(img, 5, 'A LOADED LAKE')
    return img


# ======================= 6 · THE FIRST WARNING =======================
def c18(t):
    cam = Cam(10.45, 6.0, 260)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    nx, ny = cam.xy(*NYOS)
    mx, my = cam.xy(*MONOUN)
    pin(d, nx, ny, 0.2, t, 'NYOS · 1986', side='r')
    t1, t2 = k('c18', 1), k('c18', 2)
    pin(d, mx, my, t1 + 2.0, t, 'MONOUN · 1984', col=CYAN, side='r')
    a = ramp(t, t1, t1 + 0.4)
    if a > 0:
        card(d, 120, 150, 620, 260, a)
        text_c(d, (370, 205), '15 AUGUST 1984', F_MED, A(CYAN, a))
    a2 = ramp(t, t2 + 2.0, t2 + 2.5)
    if a2 > 0:
        card(d, 120, 290, 620, 400, a2)
        text_c(d, (370, 345), '37 PEOPLE DIED', F_MED, A(WHITE, a2))
    chapter(img, 6, 'THE FIRST WARNING')
    return img


# ======================= 7 · WHAT SET IT OFF? =======================
def c19(t):
    img = Image.new('RGB', (W, H), BG)
    tl = [k('c19', i) for i in range(5)]
    shake = 0
    d = xsec(img, gas=0.9)
    lr = ramp(t, tl[1] + 0.5, tl[1] + 1.8)
    if 0 < lr < 1:
        for i in range(7):
            x = lerp(CX - BW - 50 + i * 16, CX - BW + 110 + i * 12, lr)
            y = lerp(SY - 50 - i * 6, SY + 80 + i * 10, lr ** 1.5)
            d.ellipse([x - 14, y - 12, x + 14, y + 12], fill=(120, 100, 80))
    er = ramp(t, tl[2] + 0.4, tl[2] + 1.0) * (1 - ramp(t, tl[3] - 0.5, tl[3]))
    if er > 0:
        arr = to_arr(img)
        glow(arr, CX + 60, SY + BD - 20, 70, (255, 110, 40), 1.2 * er)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    rn = ramp(t, tl[3] + 0.2, tl[3] + 0.6) * (1 - ramp(t, tl[4] - 0.4, tl[4]))
    if rn > 0:
        for i in range(70):
            x = (i * 53 + t * 40) % W
            y = (i * 97 + t * 900) % (SY - 160) + 120
            d.line([x, y, x - 6, y + 26], fill=(170, 200, 230, int(160 * rn)), width=2)
    cards = [('A LANDSLIDE?', tl[1], WHITE), ('A SMALL ERUPTION?', tl[2], WHITE), ('COLD RAIN? NO TRIGGER?', tl[3], WHITE),
             ('AN EARTHQUAKE? UNLIKELY', tl[4], GREY)]
    for i, (s, t0, col) in enumerate(cards):
        a = ramp(t, t0, t0 + 0.3)
        if a > 0:
            x = 260 + (i % 2) * 1400
            y = 170 + (i // 2) * 110
            card(d, x - 240, y - 42, x + 240, y + 42, a)
            text_c(d, (x, y), s, F_SMALL if len(s) > 18 else F_LABEL, A(col, a))
    a = ramp(t, 0.3, 0.7)
    card(d, 720, 150, 1200, 250, a, outline=AMBER)
    text_c(d, (960, 200), 'STILL DEBATED', F_MED, A(AMBER, a))
    chapter(img, 7, 'WHAT SET IT OFF?')
    return img


# ======================= 8 · DEFUSING A LAKE =======================
def c20(t):
    img = Image.new('RGB', (W, H), BG)
    yrs = ramp(t, 0.5, k('c20', 1) + 2.0)
    g = 0.15 + 0.8 * yrs
    d = xsec(img, gas=g)
    for i in range(30):
        q = ((i / 30) + t * 0.25) % 1
        x = CX - 250 + (i * 0.618034 % 1) * 500
        y = lerp(H, SY + BD - 20, (q + i * 0.37) % 1)
        if y > basin_y(x) + 6:
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=A(GAS, 0.9))
    yr = int(lerp(1986, 2001, yrs))
    card(d, 1500, 140, 1860, 260, 1)
    text_c(d, (1680, 200), str(yr), F_MED, A(WHITE, 1))
    t2 = k('c20', 2)
    a = ramp(t, t2, t2 + 0.4)
    if a > 0:
        card(d, 560, 140, 1360, 240, a, outline=RED)
        text_c(d, (960, 190), 'IT COULD HAPPEN AGAIN', F_MED, A(RED, a))
    chapter(img, 8, 'DEFUSING A LAKE')
    return img


def pipe(d, px, t, t0, prime=0.6, depth=None, fount=1.0):
    by = (depth if depth else basin_y(px) - 30)
    a = ramp(t, t0, t0 + prime)
    d.line([px, SY - 70, px, lerp(SY - 70, by, a)], fill=(200, 205, 215), width=12)
    d.rectangle([px - 22, SY - 12, px + 22, SY + 6], fill=(230, 120, 40))  # float
    if a >= 1:
        f = ramp(t, t0 + prime + 0.3, t0 + prime + 1.0) * fount
        for j in range(44):
            q = ((j / 44) + t * 0.8) % 1
            sx = (j * 0.618 % 1) - 0.5
            x = px + sx * 160 * q
            y = SY - 70 - 120 * f * 4 * q * (1 - q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(225, 240, 245, int(220 * (1 - q) * f)))
        for j in range(8):
            q = ((j / 8) + t * 0.6) % 1
            y = lerp(by, SY - 70, q)
            d.ellipse([px - 5, y - 5, px + 5, y + 5], fill=A(GAS, 0.9 * f))
    return by


def c21(t):
    img = Image.new('RGB', (W, H), BG)
    t1, t2, t3 = k('c21', 1), k('c21', 2), k('c21', 3)
    d = xsec(img, gas=0.9 - 0.4 * ramp(t, t2, t3 + 4))
    by = pipe(d, CX, t, 0.4, prime=1.0, fount=ramp(t, t2 + 1.0, t2 + 1.8))
    a1 = ramp(t, t1, t1 + 0.4)
    if a1 > 0:
        card(d, 60, 140, 520, 230, a1)
        text_c(d, (290, 185), '1995 · TEST AT NYOS', F_LABEL, A(CYAN, a1))
    a2 = ramp(t, t2 + 0.2, t2 + 0.6)
    if a2 > 0:
        # pump primes the flow, then bubbles take over
        pa = 1 - ramp(t, t2 + 1.6, t2 + 2.2)
        d.rounded_rectangle([CX + 30, SY - 110, CX + 130, SY - 50], radius=10, fill=A((120, 130, 150), a2 * pa))
        d.text((CX + 145, SY - 80), 'PUMP ONCE', font=F_SMALL, fill=A(WHITE, a2 * pa), anchor='lm')
        d.text((CX + 145, SY - 80), 'SELF-SUSTAINING', font=F_SMALL, fill=A(GAS, ramp(t, t2 + 2.2, t2 + 2.6)), anchor='lm')
    a3 = ramp(t, t3, t3 + 0.4)
    if a3 > 0:
        card(d, 1400, 140, 1860, 230, a3)
        text_c(d, (1630, 185), '2001 · PERMANENT', F_LABEL, A(AMBER, a3))
        d.text((CX + 26, by + 4), 'INTAKE ≈203 m', font=F_LABEL, fill=A(WHITE, a3), anchor='lm')
    chapter(img, 8, 'DEFUSING A LAKE')
    return img


def c22(t):
    img = Image.new('RGB', (W, H), BG)
    t1, t2, t3 = k('c22', 1), k('c22', 2), k('c22', 3)
    d = xsec(img, gas=0.6 - 0.1 * ramp(t, 0, t2) - 0.45 * ramp(t, t2, t3 + 3))
    pipe(d, CX, t, -10, prime=0.1)
    pipe(d, CX - 220, t, t2 + 0.5, prime=0.6)
    pipe(d, CX + 220, t, t2 + 0.9, prime=0.6)
    a = ramp(t, 0.3, 0.7)
    card(d, 60, 140, 600, 260, a)
    text_c(d, (330, 180), '2005 WARNING', F_LABEL, A(RED, a))
    text_c(d, (330, 228), 'ONE PIPE: ≈25% BY 2015', F_SMALL, A(WHITE, ramp(t, t1, t1 + 0.4)))
    a2 = ramp(t, t2, t2 + 0.4)
    if a2 > 0:
        card(d, 1320, 140, 1860, 230, a2)
        text_c(d, (1590, 185), '2011 · +2 PIPES', F_LABEL, A(CYAN, a2))
    a3 = ramp(t, t3, t3 + 0.4)
    if a3 > 0:
        card(d, 1320, 250, 1860, 340, a3)
        text_c(d, (1590, 295), '2019 · STEADY STATE', F_LABEL, A(AMBER, a3))
    chapter(img, 8, 'DEFUSING A LAKE')
    return img


# ======================= 9 · THE WEAK WALL =======================
def c23(t):
    img, d = new()
    sky(d, (30, 50, 80), (120, 120, 130), y1=VB)
    tl = [k('c23', i) for i in range(7)]
    # side profile: lake on the left, natural wall, valley falling away to the right
    d.polygon([(0, 330), (860, 330), (900, 300), (1000, 300), (1040, 380), (1300, 560), (1700, 700), (W, 740), (W, H), (0, H)], fill=(52, 40, 30))
    d.rectangle([0, 330, 880, 760], fill=BLUE_W)
    d.polygon([(0, 760), (880, 760), (880, 330), (860, 330)], fill=(52, 40, 30, 0))
    d.polygon([(860, 300), (1010, 300), (1050, 390), (1050, 760), (880, 760)], fill=(92, 78, 64))
    d.text((440, 540), 'LAKE NYOS', font=F_MED, fill=A(WHITE, 0.8), anchor='mm')
    for x in range(1120, W, 70):
        gy = 380 + (x - 1040) * 0.55 if x < 1300 else (560 + (x - 1300) * 0.35 if x < 1700 else 700 + (x - 1700) * 0.18)
        bush(d, x, gy + 4, 14, (30, 56, 32))
    a = ramp(t, tl[1], tl[1] + 0.4)
    if a > 0:
        d.line([880, 290, 1010, 290], fill=A(WHITE, a), width=3)
        d.text((945, 255), '≈45 m', font=F_LABEL, fill=A(WHITE, a), anchor='mm')
        d.line([1080, 300, 1080, 760], fill=A(WHITE, a), width=3)
        d.text((1100, 600), '≈40 m', font=F_LABEL, fill=A(WHITE, a), anchor='lm')
    a2 = ramp(t, tl[2], tl[2] + 0.4)
    if a2 > 0:
        d.rectangle([880, 700, 1050, 760], fill=A((150, 120, 90), a2))
        d.line([(920, 700), (950, 660), (935, 620), (970, 560)], fill=A(RED, a2), width=4)
        d.text((965, 790), 'WEAK BASE', font=F_SMALL, fill=A(RED, a2), anchor='mm')
    fl = ramp(t, tl[4], tl[4] + 2.0) * (1 - ramp(t, tl[5], tl[5] + 0.5))
    if fl > 0:
        def gy(x):
            return 380 + (x - 1040) * 0.55 if x < 1300 else (560 + (x - 1300) * 0.35 if x < 1700 else 700 + (x - 1700) * 0.18)
        x1 = lerp(1050, W, fl)
        top = [(x, gy(x) - 34) for x in range(1050, int(x1), 10)]
        bot = [(x, gy(x) + 2) for x in range(1050, int(x1), 10)]
        if len(top) > 1:
            d.polygon(top + bot[::-1], fill=A(CYAN, 0.55))
        ca = ramp(t, tl[4], tl[4] + 0.4) * (1 - ramp(t, tl[5], tl[5] + 0.5))
        card(d, 1340, 150, 1860, 260, ca)
        text_c(d, (1600, 205), 'UP TO 10,000 PEOPLE', F_LABEL, A(CYAN, ca))
    a3 = ramp(t, tl[3], tl[3] + 0.4) * (1 - ramp(t, tl[5], tl[5] + 0.5))
    if a3 > 0:
        card(d, 60, 150, 560, 240, a3)
        text_c(d, (310, 195), '1998 WARNING', F_LABEL, A(AMBER, a3))
    a4 = ramp(t, tl[5], tl[5] + 0.4)
    if a4 > 0:
        card(d, 60, 150, 760, 240, a4)
        text_c(d, (410, 195), '2005 · BREACH IN 10–20 YRS?', F_LABEL, A(AMBER, a4))
    a5 = ramp(t, tl[6], tl[6] + 0.4)
    if a5 > 0:
        card(d, 1340, 150, 1860, 260, a5, outline=GAS)
        text_c(d, (1600, 205), 'STILL STANDING', F_LABEL, A(GAS, a5))
    chapter(img, 9, 'THE WEAK WALL')
    return img


# ======================= 10 · STILL DEBATED =======================
def c24(t):
    img, d = night_lake(t)
    tl = [k('c24', i) for i in range(5)]
    for x, w in ((180, 50), (260, 44), (1660, 52), (1750, 46)):
        house(d, x, 805, w, (30, 30, 34), (255, 200, 110))
    f = ramp(t, tl[1], tl[1] + 1.0)
    if f > 0:
        for j in range(36):
            q = ((j / 36) + t * 0.7) % 1
            sx = (j * 0.618 % 1) - 0.5
            x = 960 + sx * 110 * q
            y = 760 - 160 * f * 4 * q * (1 - q)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(225, 240, 245, int(200 * (1 - q) * f)))
    a = ramp(t, 0.3, 0.8) * (1 - ramp(t, tl[2] - 0.3, tl[2]))
    if a > 0:
        card(d, 560, 250, 1360, 350, a)
        text_c(d, (960, 300), '≈10,000 PEOPLE LIVE HERE TODAY', F_LABEL, A(WHITE, a))
    a2 = ramp(t, tl[2], tl[2] + 0.4) * (1 - ramp(t, tl[4] - 0.4, tl[4]))
    if a2 > 0:
        card(d, 610, 220, 1310, 380, a2, outline=AMBER)
        text_c(d, (960, 270), 'THE TRIGGER', F_MED, A(WHITE, a2))
        text_c(d, (960, 340), 'STILL DEBATED', F_LABEL, A(AMBER, a2))
    a3 = ramp(t, tl[4], tl[4] + 0.4)
    if a3 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a3)))
        text_c(d, (W / 2, 380), 'FOLLOW', F_HUGE, A(WHITE, a3))
        text_c(d, (W / 2, 500), 'for more unexplained history', F_MED, A(AMBER, a3))
    chapter(img, 10, 'STILL DEBATED', 1 - a3)
    return img


# ---------- assembly ----------
FNS = [c01, c02, c03, c04, c05, c06, c07, c08, c09, c10, c11, c12, c13, c14, c15, c16, c17, c18, c19, c20, c21, c22, c23, c24]
T.update({
    'c01': (19.76, [0.35, 6.38, 9.37, 15.16]),
    'c02': (6.4, [0.35]),
    'c03': (17.12, [0.35, 8.8, 11.72]),
    'c04': (19.14, [0.35, 6.79, 11.7]),
    'c05': (12.87, [0.35, 7.67]),
    'c06': (10.38, [0.35, 5.01]),
    'c07': (20.24, [0.35, 6.77, 12.16, 16.73]),
    'c08': (12.78, [0.35, 5.59]),
    'c09': (11.54, [0.35, 5.59]),
    'c10': (9.22, [0.35, 4.58]),
    'c11': (18.82, [0.35, 5.29, 9.78, 15.38]),
    'c12': (22.19, [0.35, 3.85, 9.32, 15.43]),
    'c13': (11.85, [0.35, 8.41]),
    'c14': (12.69, [0.35, 6.19]),
    'c15': (14.77, [0.35, 6.47, 11.33]),
    'c16': (15.28, [0.35, 6.37, 11.67]),
    'c17': (24.18, [0.35, 5.51, 10.33, 13.85, 17.46]),
    'c18': (16.42, [0.35, 4.07, 10.13]),
    'c19': (24.35, [0.35, 4.64, 8.94, 13.51, 20.0]),
    'c20': (14.77, [0.35, 5.19, 10.89]),
    'c21': (26.52, [0.35, 6.06, 13.03, 18.15]),
    'c22': (21.15, [0.35, 5.92, 11.17, 14.74]),
    'c23': (34.69, [0.35, 6.74, 12.66, 17.27, 21.3, 25.61, 32.15]),
    'c24': (24.95, [0.35, 5.4, 9.81, 16.26, 21.84]),
})
SCENES = []
for fn in FNS:
    n = fn.__name__
    SCENES.append((n, fn, T[n][0], [(0, 0, s, hl) for s, hl in _CAPS[n]]))

CHAPTERS = [('c01', 'Intro'), ('c03', 'A quiet lake'), ('c06', 'The night'), ('c09', 'The cloud'), ('c13', 'The morning'),
            ('c15', 'A loaded lake'), ('c18', 'The first warning'), ('c19', 'What set it off?'), ('c20', 'Defusing a lake'),
            ('c23', 'The weak wall'), ('c24', 'Still debated')]


def SFX(tr, G):
    tr.wind([(0, 0.8), (G('c02', 0), 0.6), (G('c03', 0), 0.35), (G('c05', 0), 0.5), (G('c06', 0), 0.7), (G('c09', 0), 0.5),
             (G('c10', 0), 0.8), (G('c12', 0), 0.9), (G('c13', 0), 0.8), (G('c15', 0), 0.35), (G('c18', 0), 0.4),
             (G('c19', 0), 0.5), (G('c23', 0), 0.6), (G('c24', 0), 0.7), (G('c24', T['c24'][0] - 1.0), 0.5),
             (G('c24', T['c24'][0]), 0.0)])
    tr.waves(G('c01', 0), G('c01', k('c01', 1)), 0.06)
    tr.rumble(G('c01', k('c01', 1) + 0.2), G('c01', k('c01', 1) + 2.6), 0.3)
    tr.waves(G('c02', 0), G('c02', T['c02'][0]), 0.05)
    tr.waves(G('c05', 0), G('c05', T['c05'][0]), 0.05)
    tr.rumble(G('c06', k('c06', 1) + 0.3), G('c06', k('c06', 1) + 3.5), 0.35)
    tr.gurgle(G('c07', 0.2), G('c07', k('c07', 1)), 0.25)
    tr.whoosh(G('c07', k('c07', 1) - 0.5), G('c07', k('c07', 1) + 1.0), 0.3, 200, 1500)
    tr.rumble(G('c07', 0.1), G('c07', k('c07', 1) + 1.5), 0.3)
    tr.waves(G('c07', k('c07', 2)), G('c07', k('c07', 2) + 3.0), 0.3)
    tr.whoosh(G('c08', 0.2), G('c08', 3.5), 0.1, 150, 700)
    tr.whoosh(G('c09', k('c09', 1) + 0.4), G('c09', k('c09', 1) + 4.5), 0.06, 150, 600)
    tr.whoosh(G('c10', 0.3), G('c10', k('c10', 1) + 2.5), 0.06, 150, 700)
    tr.gurgle(G('c14', k('c14', 1)), G('c14', T['c14'][0]), 0.06)
    tr.rumble(G('c15', 0.3), G('c15', 4.0), 0.12)
    tr.gurgle(G('c15', k('c15', 1)), G('c15', T['c15'][0]), 0.07)
    tr.gurgle(G('c17', k('c17', 1)), G('c17', k('c17', 3)), 0.1)
    tr.gurgle(G('c17', k('c17', 3)), G('c17', k('c17', 4)), 0.25)
    tr.whoosh(G('c17', k('c17', 3)), G('c17', k('c17', 3) + 1.5), 0.2, 200, 1200)
    tr.rumble(G('c19', k('c19', 1) + 0.5), G('c19', k('c19', 1) + 2.0), 0.25)
    tr.rumble(G('c19', k('c19', 2) + 0.4), G('c19', k('c19', 2) + 1.6), 0.2)
    tr.waves(G('c19', k('c19', 3)), G('c19', k('c19', 4)), 0.12)
    tr.gurgle(G('c20', 0.5), G('c20', T['c20'][0]), 0.06)
    tr.gurgle(G('c21', k('c21', 2) + 1.0), G('c21', T['c21'][0]), 0.14)
    tr.gurgle(G('c22', 0), G('c22', T['c22'][0]), 0.12)
    tr.waves(G('c23', 0), G('c23', T['c23'][0]), 0.06)
    tr.rumble(G('c23', k('c23', 4)), G('c23', k('c23', 4) + 2.5), 0.25)
    tr.gurgle(G('c24', k('c24', 1)), G('c24', k('c24', 4)), 0.06)
    tr.waves(G('c24', 0), G('c24', T['c24'][0]), 0.05)
