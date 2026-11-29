"""Episode: 1816, the Year Without a Summer (Mount Tambora, 1815).
Visuals: snowy fields and crops, globes, maps, a volcano cross-section, a mountain profile,
an ice core. No people, animals or birds."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

TAMBORA = (118.0, -8.25)
NEW_ENGLAND = (-72.0, 43.0)
RED = (255, 90, 70)

# random snowflakes shared by scenes
rngS = np.random.default_rng(21)
FLAKES = np.c_[rngS.uniform(0, W, 220), rngS.uniform(0, 1150, 220), rngS.uniform(2, 6, 220),
               rngS.uniform(40, 110, 220), rngS.uniform(0, 6.28, 220)]


def snow(d, t, a=1.0, ymax=1150):
    if a <= 0:
        return
    for x, y, r, v, ph in FLAKES:
        yy = (y + t * v) % ymax
        xx = x + 18 * math.sin(t * 0.9 + ph)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(235, 240, 250, int(220 * a)))


def ortho(lon, lat, lon0, lat0, GC, GR):
    lo, la = np.radians(lon), np.radians(lat)
    l0, p0 = math.radians(lon0), math.radians(lat0)
    x = np.cos(la) * np.sin(lo - l0)
    y = math.cos(p0) * np.sin(la) - math.sin(p0) * np.cos(la) * np.cos(lo - l0)
    z = math.sin(p0) * np.sin(la) + math.cos(p0) * np.cos(la) * np.cos(lo - l0)
    n = np.hypot(x, y) + 1e-9
    x = np.where(z < 0, x / n, x); y = np.where(z < 0, y / n, y)
    return GC[0] + x * GR, GC[1] - y * GR, z


def globe(img, lon0, lat0, GC, GR, land=(46, 84, 62), sea=(14, 40, 78)):
    d = ImageDraw.Draw(img)
    d.ellipse([GC[0] - GR, GC[1] - GR, GC[0] + GR, GC[1] + GR], fill=sea)
    for p in GEO['l']['land']:
        x, y, z = ortho(p[:, 0], p[:, 1], lon0, lat0, GC, GR)
        if (z > 0).any() and len(p) > 2:
            d.polygon(list(zip(x.tolist(), y.tolist())), fill=land)
    return img


def pin(d, x, y, t0, t, label=None, col=AMBER, side='r'):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    ph = ((t - t0) % 1.2) / 1.2
    pr = 26 + 36 * ph
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=col + (int(200 * a * (1 - ph)),), width=4)
    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=col + (int(255 * a),))
    if label:
        if side == 'r':
            d.text((x + 30, y), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='lm')
        else:
            d.text((x - 30, y), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='rm')


# ---------- S1: hook — June snow on green crops ----------
rng1 = np.random.default_rng(5)
STALKS = [(x, rng1.uniform(60, 120), rng1.uniform(-0.15, 0.15)) for x in range(10, W, 22)]

def s1(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(0, 1150, 6):
        k = i / 1150
        d.rectangle([0, i, W, i + 6], fill=(int(70 + 60 * k), int(80 + 60 * k), int(95 + 55 * k)))
    # distant hills and a barn
    d.polygon([(0, 900), (260, 830), (520, 880), (800, 810), (1080, 870), (1080, 1150), (0, 1150)], fill=(62, 84, 70))
    bx, by = 760, 900
    d.rectangle([bx, by - 120, bx + 170, by], fill=(110, 46, 40))
    d.polygon([(bx - 15, by - 120), (bx + 85, by - 200), (bx + 185, by - 120)], fill=(80, 34, 30))
    d.rectangle([bx + 60, by - 70, bx + 110, by], fill=(60, 26, 22))
    # field
    d.rectangle([0, 900, W, 1150], fill=(52, 92, 50))
    d.rectangle([0, 1150, W, H], fill=(10, 14, 22))
    frost = ease(ramp(t, 1.0, 5.0))
    for x, h, lean in STALKS:
        col = (int(lerp(70, 205, frost)), int(lerp(150, 215, frost)), int(lerp(60, 225, frost)))
        top = (x + lean * h, 1150 - h)
        d.line([x, 1150, top[0], top[1]], fill=col, width=5)
        d.ellipse([top[0] - 8, top[1] - 16, top[0] + 8, top[1] + 4], fill=col)
    # snow blanket growing on field and barn roof
    if frost > 0:
        d.rectangle([0, 1150 - 20 * frost, W, 1150], fill=(236, 240, 248, int(230 * frost)))
        d.polygon([(bx - 15, by - 120), (bx + 85, by - 200), (bx + 185, by - 120),
                   (bx + 170, by - 112), (bx + 85, by - 186), (bx, by - 112)], fill=(236, 240, 248, int(240 * frost)))
    snow(d, t, ramp(t, 0.2, 1.2))
    # calendar card
    a = ramp(t, 0.3, 0.8)
    if a > 0:
        cx, cy = 300, 470
        d.rounded_rectangle([cx - 150, cy - 160, cx + 150, cy + 160], radius=20, fill=(245, 242, 234, int(245 * a)))
        d.rounded_rectangle([cx - 150, cy - 160, cx + 150, cy - 60], radius=20, fill=RED + (int(255 * a),))
        d.rectangle([cx - 150, cy - 80, cx + 150, cy - 60], fill=RED + (int(255 * a),))
        d.text((cx, cy - 110), 'JUNE', font=F_MED, fill=(255, 255, 255, int(255 * a)), anchor='mm')
        d.text((cx, cy + 50), '1816', font=F_HUGE, fill=(30, 30, 36, int(255 * a)), anchor='mm')
    # thermometer
    a2 = ramp(t, 1.0, 1.4)
    if a2 > 0:
        tx, ty0, ty1 = 820, 300, 640
        d.rounded_rectangle([tx - 22, ty0, tx + 22, ty1], radius=22, fill=(240, 240, 245, int(220 * a2)))
        d.ellipse([tx - 42, ty1 - 20, tx + 42, ty1 + 64], fill=(240, 240, 245, int(220 * a2)))
        lvl = lerp(ty0 + 60, ty1 - 40, ease(ramp(t, 1.2, 4.5)))
        c = (int(lerp(230, 90, frost)), int(lerp(60, 160, frost)), int(lerp(50, 255, frost)))
        d.rounded_rectangle([tx - 10, lvl, tx + 10, ty1 + 10], radius=10, fill=c + (int(255 * a2),))
        d.ellipse([tx - 30, ty1 - 6, tx + 30, ty1 + 54], fill=c + (int(255 * a2),))
        d.text((tx + 50, ty1 - 40), '0°', font=F_LABEL, fill=(20, 24, 34, int(255 * a2)), anchor='lm')
        d.line([tx + 22, ty1 - 40, tx + 42, ty1 - 40], fill=(20, 24, 34, int(255 * a2)), width=3)
    a3 = ramp(t, 4.6, 5.0)
    if a3 > 0:
        d.rounded_rectangle([190, 700, 890, 810], radius=18, fill=(0, 0, 0, int(150 * a3)))
        text_c(d, (W / 2, 755), 'WHY?', F_MED, AMBER + (int(255 * a3),))
    top_label(img, 'NEW ENGLAND · JUNE 1816', ramp(t, 0.1, 0.5))
    return img

CAPS1 = [(0.0, 4.4, 'In June 1816, snow fell in New England.', ['June', '1816,', 'snow']),
         (4.4, 7.5, 'Summer never came… and nobody knew why.', ['never', 'why.'])]

# ---------- S2: globe turns from America to Indonesia ----------
GC2, GR2 = (540, 700), 400

def s2(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_stars(d, t, 0.7, ymax=H)
    arr = to_arr(img)
    glow(arr, GC2[0], GC2[1], GR2 * 1.05, (60, 120, 220), 0.45)
    img = to_img(arr)
    k = ease(ramp(t, 0.6, 4.2))
    lon0 = lerp(-72, 118 - 360, k) % 360
    lon0 = lon0 - 360 if lon0 > 180 else lon0
    lat0 = lerp(35, -8, k)
    globe(img, lon0, lat0, GC2, GR2)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y, z = ortho(np.array([NEW_ENGLAND[0]]), np.array([NEW_ENGLAND[1]]), lon0, lat0, GC2, GR2)
    if z[0] > 0.15:
        a = min(1, (z[0] - 0.15) * 3)
        d.ellipse([x[0] - 12, y[0] - 12, x[0] + 12, y[0] + 12], fill=CYAN + (int(255 * a),))
    x, y, z = ortho(np.array([TAMBORA[0]]), np.array([TAMBORA[1]]), lon0, lat0, GC2, GR2)
    if z[0] > 0.3:
        pin(d, x[0], y[0], 4.2, t, 'TAMBORA')
    a = ramp(t, 4.5, 4.9)
    if a > 0:
        text_c(d, (W / 2, 1180), 'APRIL 1815 · 14 MONTHS EARLIER', F_LABEL, AMBER + (int(255 * a),))
    top_label(img, 'THE OTHER SIDE OF THE WORLD')
    return img

CAPS2 = [(0.0, 6.0, 'The answer lay fourteen months earlier, on the other side of the world.', ['fourteen', 'months', 'other', 'side'])]

# ---------- S3: the eruption (cross-section) ----------
GY3 = 1100
KM3 = 12  # px per km of altitude

def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    dark = ramp(t, 1.0, 5.5)
    for i in range(0, GY3, 8):
        k = i / GY3
        base = (int(14 + 30 * k), int(22 + 40 * k), int(40 + 50 * k))
        d.rectangle([0, i, W, i + 8], fill=tuple(int(c * (1 - 0.5 * dark)) for c in base))
    d.rectangle([0, GY3 - 30, W, H], fill=(12, 30, 52))  # sea
    # volcano
    mtn = [(80, GY3), (420, GY3 - 300), (480, GY3 - 330), (600, GY3 - 330), (660, GY3 - 300), (1000, GY3)]
    d.polygon(mtn, fill=(52, 40, 34))
    d.polygon([(500, GY3 - 330), (540, GY3 - 120), (580, GY3 - 330)], fill=(140, 50, 20))
    arr = to_arr(img)
    if t >= 0.6:
        hgt = min((t - 0.6) * 200, 43 * KM3)
        top = GY3 - 330 - hgt
        n = 26
        for j in range(n):
            q = j / (n - 1)
            yy = GY3 - 330 - hgt * q
            r = 40 + 160 * q ** 0.8 + 10 * math.sin(t * 3 + j)
            glow(arr, 540 + 20 * math.sin(j * 1.7 + t), yy, r, (95, 85, 80), 0.16 * max(0.15, min(1, hgt / 450)))
        glow(arr, 540, GY3 - 340, 60, (255, 120, 40), 0.9 * (0.8 + 0.2 * math.sin(t * 9)))
        glow(arr, 540, GY3 - 340, 20, (255, 230, 170), 1.0)
        if hgt >= 43 * KM3 - 1:
            glow(arr, 540, top, 260, (90, 80, 76), 0.25)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    # altitude scale
    d.line([60, GY3 - 330, 60, GY3 - 330 - 43 * KM3], fill=GREY, width=3)
    for km in (0, 20, 40):
        yk = GY3 - 330 - km * KM3
        d.line([50, yk, 70, yk], fill=GREY, width=3)
        d.text((80, yk), f'{km} km', font=F_SMALL, fill=GREY, anchor='lm')
    a = ramp(t, 3.6, 4.0)
    if a > 0:
        d.text((1040, GY3 - 330 - 43 * KM3 + 10), 'PLUME ≈ 43 km', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='rm')
    a2 = ramp(t, 4.6, 5.0)
    if a2 > 0:
        d.rounded_rectangle([110, 1150, 970, 1240], radius=18, fill=(0, 0, 0, int(170 * a2)))
        text_c(d, (W / 2, 1195), 'LARGEST ERUPTION IN RECORDED HISTORY', F_SMALL, WHITE + (int(255 * a2),))
    top_label(img, 'MOUNT TAMBORA · APRIL 1815')
    return img

CAPS3 = [(0.0, 3.5, "In April 1815, Indonesia's Mount Tambora exploded.", ['April', '1815,', 'Tambora']),
         (3.5, 6.5, 'The largest eruption in recorded history.', ['largest', 'recorded'])]

# ---------- S4: heard 2,000+ km away ----------
CAM4 = Cam(108.5, -3.5, 36)
R2000 = 2000 / 111.0

def s4(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM4)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = CAM4.xy(*TAMBORA)
    rmax = R2000 * CAM4.s
    for i in range(3):
        tt = t - 0.3 - i * 0.9
        if tt > 0:
            r = min(tt * 380, rmax + 40)
            a = max(0, 1 - r / (rmax + 60))
            d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 170, 90, int(230 * a)), width=6)
    k = ease(ramp(t, 0.3, 3.0))
    if k > 0:
        r = rmax * k
        d.ellipse([x - r, y - r, x + r, y + r], outline=CYAN + (int(160 * k),), width=3)
    pin(d, x, y, 0.0, t, 'TAMBORA')
    jx, jy = CAM4.xy(110.4, -7.8)
    a = ramp(t, 3.2, 3.6)
    if a > 0:
        d.ellipse([jx - 9, jy - 9, jx + 9, jy + 9], fill=WHITE + (int(255 * a),))
        d.text((jx, jy + 24), 'JAVA', font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='mt')
        sx, sy = CAM4.xy(99.5, 1.0)
        d.text((sx, sy), 'SUMATRA', font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='mm')
    a2 = ramp(t, 2.6, 3.0)
    if a2 > 0:
        d.rounded_rectangle([200, 260, 880, 350], radius=18, fill=(0, 0, 0, int(170 * a2)))
        text_c(d, (W / 2, 305), 'HEARD 2,000+ km AWAY', F_LABEL, CYAN + (int(255 * a2),))
    a3 = ramp(t, 4.4, 4.8)
    if a3 > 0:
        d.rounded_rectangle([250, 1040, 830, 1140], radius=18, fill=(0, 0, 0, int(180 * a3)), outline=RED + (int(255 * a3),), width=4)
        text_c(d, (W / 2, 1090), 'CANNON FIRE?', F_MED, RED + (int(255 * a3),))
    top_label(img, 'THE SOUND')
    return img

CAPS4 = [(0.0, 3.8, 'The blasts were heard over two thousand kilometres away.', ['two', 'thousand', 'kilometres']),
         (3.8, 7.0, 'Some thought it was cannon fire.', ['cannon', 'fire.'])]

# ---------- S5: the mountain lost its top ----------
GY5 = 1050
PXM = 0.17  # px per metre

def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, GY5, W, H], fill=(12, 30, 52))
    h0, h1 = 4300 * PXM, 2850 * PXM
    k = ease(ramp(t, 1.4, 3.2))
    before = [(90, GY5), (470, GY5 - h0), (610, GY5 - h0), (990, GY5)]
    if k < 1:
        d.polygon(before, fill=(60, 48, 40, int(255 * (1 - k))))
    # after profile with caldera
    lx = 90 + (470 - 90) * (h1 / h0)
    rx = 990 - (990 - 610) * (h1 / h0)
    after = [(90, GY5), (lx, GY5 - h1), (lx + 50, GY5 - h1 + 1000 * PXM), (rx - 50, GY5 - h1 + 1000 * PXM), (rx, GY5 - h1), (990, GY5)]
    d.polygon(after, fill=(60, 48, 40, int(255 * max(k, 0.0))) if k > 0 else (0, 0, 0, 0))
    # dashed old outline
    if k > 0:
        for a_, b_ in ((before[0], before[1]), (before[1], before[2]), (before[2], before[3])):
            L = math.dist(a_, b_); n = int(L // 26)
            for j in range(n):
                q0, q1 = j * 26 / L, (j * 26 + 14) / L
                d.line([lerp(a_[0], b_[0], q0), lerp(a_[1], b_[1], q0), lerp(a_[0], b_[0], q1), lerp(a_[1], b_[1], q1)],
                       fill=GREY + (int(220 * k),), width=4)
    # labels
    d.line([1010, GY5 - h0, 1050, GY5 - h0], fill=WHITE, width=3)
    d.text((1000, GY5 - h0 - 40), '≈4,300 m', font=F_LABEL, fill=WHITE, anchor='rm')
    a = ramp(t, 3.0, 3.4)
    if a > 0:
        d.line([1010, GY5 - h1, 1050, GY5 - h1], fill=AMBER + (int(255 * a),), width=3)
        d.text((1000, GY5 - h1 - 40), '2,850 m', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='rm')
        d.line([1030, GY5 - h0, 1030, GY5 - h1], fill=RED + (int(255 * a),), width=4)
        d.rounded_rectangle([250, 385, 830, 515], radius=20, fill=(7, 11, 20, int(220 * a)))
        text_c(d, (W / 2, 450), '−1,400 m', F_HUGE, RED + (int(255 * a),))
    text_c(d, (W / 2, 1110), 'BEFORE (dashed) → AFTER', F_SMALL, GREY)
    top_label(img, 'TAMBORA LOST ITS TOP')
    return img

CAPS5 = [(0.0, 5.0, 'The mountain lost about fourteen hundred metres of height.', ['fourteen', 'hundred', 'metres'])]

# ---------- S6: ash and darkness ----------
rng6 = np.random.default_rng(9)
ASH = np.c_[rng6.uniform(0, W, 500), rng6.uniform(0, 1150, 500), rng6.uniform(1.5, 4, 500), rng6.uniform(30, 90, 500)]

def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    dark = ease(ramp(t, 0.3, 3.2))
    for i in range(0, 1150, 8):
        k = i / 1150
        base = (int(60 + 90 * k), int(70 + 80 * k), int(90 + 60 * k))
        d.rectangle([0, i, W, i + 8], fill=tuple(int(c * (1 - 0.93 * dark)) for c in base))
    sea = tuple(int(c * (1 - 0.85 * dark)) for c in (30, 60, 90))
    d.rectangle([0, 960, W, 1150], fill=sea)
    isl = tuple(int(c * (1 - 0.85 * dark)) for c in (40, 70, 48))
    d.polygon([(0, 960), (120, 900), (300, 930), (420, 960)], fill=isl)
    d.polygon([(620, 960), (760, 905), (900, 915), (1080, 950), (1080, 960)], fill=isl)
    for x, y, r, v in ASH:
        yy = (y + t * v) % 1150
        g = int(110 + 60 * (1 - dark))
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(g, g - 8, g - 16, int(200 * ramp(t, 0.1, 1.0))))
    d.rectangle([0, 1150, W, H], fill=(6, 8, 14))
    a = ramp(t, 0.6, 1.0) * (1 - ramp(t, 3.6, 3.9))
    if a > 0:
        text_c(d, (W / 2, 470), '≈100 km³', F_HUGE, WHITE + (int(255 * a),))
        text_c(d, (W / 2, 580), 'OF ASH AND ROCK', F_LABEL, AMBER + (int(255 * a),))
    a2 = ramp(t, 3.9, 4.3)
    if a2 > 0:
        text_c(d, (W / 2, 470), 'DAYS OF DARKNESS', F_MED, WHITE + (int(255 * a2),))
        a3 = ramp(t, 4.4, 4.8)
        if a3 > 0:
            text_c(d, (W / 2, 580), 'AT LEAST 10,000 DEAD', F_LABEL, RED + (int(255 * a3),))
    top_label(img, 'SUMBAWA AND NEARBY ISLANDS')
    return img

CAPS6 = [(0.0, 3.8, 'About a hundred cubic kilometres of ash filled the sky.', ['hundred', 'cubic', 'ash']),
         (3.8, 7.0, 'At least ten thousand people died.', ['ten', 'thousand'])]

# ---------- S7: sulfur veil around the globe ----------
GC7, GR7 = (540, 720), 360

def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_stars(d, t, 0.6, ymax=H)
    lon0 = 118 - 30 + t * 6
    globe(img, lon0, 5, GC7, GR7)
    arr = to_arr(img)
    # haze: spreads from the equator to the poles
    k = ease(ramp(t, 0.5, 5.0))
    yy, xx = np.mgrid[0:H, 0:W]
    rr = np.hypot(xx - GC7[0], yy - GC7[1])
    lat = np.clip((GC7[1] - yy) / GR7, -1, 1)
    inside = rr < GR7 + 26
    band = np.exp(-(lat / (0.12 + 1.2 * k)) ** 2) * (k > 0)
    shell = np.clip(1 - np.abs(rr - GR7 - 10) / 24, 0, 1)
    haze = (band * (0.55 * inside * (rr < GR7) + 1.2 * shell)) * min(k * 3, 1)
    arr += (haze[..., None] * np.array([150, 125, 70], np.float32)) * 0.9
    arr *= (1 - 0.25 * k * (rr < GR7))[..., None]
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    # sunlight arrows from upper left; most bounce back once veil is thick
    a = ramp(t, 2.4, 2.8)
    if a > 0:
        for i in range(4):
            y0 = 420 + i * 110
            x0 = 40
            ph = ((t - 2.4) * 0.8 + i * 0.25) % 1.0
            hx = GC7[0] - math.sqrt(max(GR7 ** 2 - (y0 + 60 - GC7[1]) ** 2, 0)) - 30
            # incoming
            d.line([x0, y0, hx, y0 + 60], fill=(255, 220, 120, int(230 * a)), width=6)
            if i < 3:
                d.line([hx, y0 + 60, hx - 130, y0 + 150], fill=(255, 220, 120, int(180 * a)), width=6)
                d.polygon([(hx - 130, y0 + 150), (hx - 106, y0 + 124), (hx - 98, y0 + 156)], fill=(255, 220, 120, int(180 * a)))
        text_c(d, (W / 2, 1180), 'SUNLIGHT REFLECTED BACK INTO SPACE', F_SMALL, AMBER + (int(255 * a),))
    a2 = ramp(t, 0.8, 1.2)
    if a2 > 0:
        text_c(d, (W / 2, 290), 'SULFUR IN THE STRATOSPHERE', F_LABEL, (240, 215, 150, int(255 * a2)))
    top_label(img, 'A VEIL AROUND THE EARTH')
    return img

CAPS7 = [(0.0, 3.2, 'Sulfur rose into the stratosphere', ['Sulfur', 'stratosphere']),
         (3.2, 7.0, 'and spread around the planet like a veil, blocking sunlight.', ['veil,', 'sunlight.'])]

# ---------- S8: 1816 in North America and Europe ----------
CAM8 = Cam(-28, 47, 13.5)

def s8(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM8)
    d = ImageDraw.Draw(img, 'RGBA')
    nx, ny = CAM8.xy(*NEW_ENGLAND)
    pin(d, nx, ny, 0.3, t, None, CYAN)
    a = ramp(t, 0.4, 0.8)
    if a > 0:
        d.rounded_rectangle([nx - 40, ny + 40, nx + 330, ny + 160], radius=16, fill=(0, 0, 0, int(170 * a)))
        d.text((nx - 20, ny + 75), 'SNOW IN JUNE', font=F_LABEL, fill=CYAN + (int(255 * a),), anchor='lm')
        d.text((nx - 20, ny + 125), 'frost into August', font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='lm')
        for j in range(18):
            fx = nx - 120 + (j * 53) % 260
            fy = ny - 160 + ((t * 70 + j * 37) % 150)
            d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=(235, 240, 250, int(220 * a)))
    # Europe: Ireland to Poland
    ix, iy = CAM8.xy(-8, 53.2)
    px, py = CAM8.xy(19.5, 52.2)
    k = ease(ramp(t, 4.0, 6.0))
    if k > 0:
        ex = lerp(ix, px, k)
        d.line([ix, iy, ex, lerp(iy, py, k)], fill=AMBER, width=10)
        d.ellipse([ix - 12, iy - 12, ix + 12, iy + 12], fill=AMBER)
        d.text((ix, iy - 30), 'IRELAND', font=F_SMALL, fill=WHITE, anchor='ms')
        if k >= 1:
            d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=AMBER)
            d.text((px, py - 30), 'POLAND', font=F_SMALL, fill=WHITE, anchor='ms')
    a2 = ramp(t, 5.0, 5.4)
    if a2 > 0:
        d.rounded_rectangle([400, 860, 1040, 1100], radius=18, fill=(0, 0, 0, int(180 * a2)))
        d.text((720, 920), 'HARVESTS FAILED', font=F_LABEL, fill=AMBER + (int(255 * a2),), anchor='mm')
        d.text((720, 985), 'grain prices doubled', font=F_SMALL, fill=WHITE + (int(255 * a2),), anchor='mm')
        a3 = ramp(t, 6.0, 6.4)
        d.text((720, 1045), 'BREAD RIOTS', font=F_LABEL, fill=RED + (int(255 * a3),), anchor='mm')
    top_label(img, '1816')
    return img

CAPS8 = [(0.0, 4.0, 'In 1816, frost killed crops in North America.', ['1816,', 'frost', 'crops']),
         (4.0, 8.0, 'In Europe, harvests failed and bread riots broke out.', ['harvests', 'failed', 'bread', 'riots'])]

# ---------- S9: India — monsoon thrown off ----------
CAM9 = Cam(80, 22, 30)
rng9 = np.random.default_rng(13)
CLOUDS = [(rng9.uniform(70, 92), rng9.uniform(10, 28), rng9.uniform(40, 80)) for _ in range(9)]

def s9(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM9, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    fail = ease(ramp(t, 1.5, 4.0))
    for i, (lo, la, r) in enumerate(CLOUDS):
        x, y = CAM9.xy(lo + t * 0.5, la)
        a = 1 - fail
        if a <= 0.02:
            continue
        for dx, dy, rr in ((0, 0, r), (-r * 0.8, r * 0.2, r * 0.7), (r * 0.8, r * 0.25, r * 0.7)):
            d.ellipse([x + dx - rr, y + dy - rr * 0.6, x + dx + rr, y + dy + rr * 0.6], fill=(190, 200, 215, int(170 * a)))
        for j in range(5):
            rx = x - r + j * r / 2
            ry = y + r * 0.6 + ((t * 160 + j * 30 + i * 17) % 90)
            d.line([rx, ry, rx - 6, ry + 22], fill=(120, 180, 240, int(200 * a)), width=3)
    a = ramp(t, 0.3, 0.7)
    text_c(d, (W / 2, 290), 'THE MONSOON', F_MED, WHITE + (int(255 * a),))
    a2 = ramp(t, 3.0, 3.4)
    if a2 > 0:
        text_c(d, (W / 2, 370), 'THROWN OFF', F_LABEL, RED + (int(255 * a2),))
    a3 = ramp(t, 4.0, 4.4)
    if a3 > 0:
        d.rounded_rectangle([170, 1040, 910, 1140], radius=18, fill=(0, 0, 0, int(180 * a3)))
        text_c(d, (W / 2, 1090), 'FAMINE · A DEADLY CHOLERA EPIDEMIC', F_SMALL, AMBER + (int(255 * a3),))
    top_label(img, 'INDIA')
    return img

CAPS9 = [(0.0, 6.0, 'In India, scientists link it to a broken monsoon, famine and deadly cholera.', ['India,', 'monsoon,', 'famine', 'cholera.'])]

# ---------- S10: ice cores + end ----------
def s10(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    cx, top, bot, rw = 540, 280, 1120, 120
    slide = ease(ramp(t, 0.2, 1.4))
    off = (1 - slide) * 900
    # ice core with annual layers
    for i, y in enumerate(range(top, bot, 14)):
        shade = 200 + (i % 2) * 18
        d.rectangle([cx - rw, y + off, cx + rw, y + 14 + off], fill=(shade - 40, shade - 10, shade + 25))
    d.ellipse([cx - rw, top - 30 + off, cx + rw, top + 30 + off], fill=(230, 240, 255))
    ly = 760 + off
    a = ramp(t, 2.6, 3.0)
    if a > 0:
        d.rectangle([cx - rw, ly, cx + rw, ly + 28], fill=AMBER + (int(255 * a),))
        d.line([cx + rw + 10, ly + 14, cx + rw + 70, ly + 14], fill=AMBER + (int(255 * a),), width=4)
        d.text((cx + rw + 80, ly + 14), '1815', font=F_MED, fill=AMBER + (int(255 * a),), anchor='lm')
        d.text((cx - rw - 20, ly + 14), 'SULFUR', font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='rm')
    a2 = ramp(t, 3.4, 3.8)
    if a2 > 0:
        text_c(d, (W / 2, 1185), 'GREENLAND · ANTARCTICA', F_LABEL, CYAN + (int(255 * a2),))
    a1 = 1 - ramp(t, 2.2, 2.6)
    if a1 > 0:
        d.rounded_rectangle([210, 520, 870, 640], radius=20, fill=(0, 0, 0, int(190 * a1)))
        text_c(d, (W / 2, 580), 'NOBODY KNEW WHY', F_MED, WHITE + (int(255 * a1),))
    top_label(img, 'THE EVIDENCE, IN ICE', 1 - ramp(t, 7.6, 7.9))
    a3 = ramp(t, 7.8, 8.2)
    if a3 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(238 * a3)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a3),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a3),))
    return img

CAPS10 = [(0.0, 2.5, 'Back then, nobody knew why.', ['nobody', 'why.']),
          (2.5, 7.8, "Today, ice from Greenland and Antarctica still holds Tambora's sulfur.", ['Greenland', 'Antarctica', "Tambora's", 'sulfur.'])]

SCENES = [
    ('s01', s1, 7.5, CAPS1),
    ('s02', s2, 6.0, CAPS2),
    ('s03', s3, 6.5, CAPS3),
    ('s04', s4, 7.0, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 7.0, CAPS6),
    ('s07', s7, 7.0, CAPS7),
    ('s08', s8, 8.0, CAPS8),
    ('s09', s9, 6.0, CAPS9),
    ('s10', s10, 10.0, CAPS10),
]

SPOKEN = {
    'In June 1816, snow fell in New England.': 'In June, eighteen sixteen, snow fell in New England.',
    "In April 1815, Indonesia's Mount Tambora exploded.": "In April, eighteen fifteen, Indonesia's Mount Tambora exploded.",
    'In 1816, frost killed crops in North America.': 'In eighteen sixteen, frost killed crops in North America.',
}


def SFX(tr, G):
    tr.wind([(0, 1.0), (G('s02', 0), 0.6), (G('s03', 0), 0.4), (G('s05', 0), 0.5), (G('s06', 0), 0.7),
             (G('s07', 0), 0.5), (G('s08', 0), 0.9), (G('s09', 0), 0.6), (G('s10', 0), 0.8),
             (G('s10', 9.5), 0.8), (G('s10', 10.0), 0.0)])
    tr.whoosh(G('s02', 0.6), G('s02', 4.2), 0.10, 300, 1400)
    tr.rumble(G('s03', 0.2), G('s03', 6.0), 0.3)
    tr.boom(G('s03', 0.6), 0.95)
    for i in range(3):
        tr.boom(G('s04', 0.3 + i * 0.9), 0.45 - i * 0.1, 2.5)
    tr.rumble(G('s05', 1.2), G('s05', 3.6), 0.3)
    tr.snaps(G('s05', 1.4), G('s05', 3.2), 30, 0.12)
    tr.rumble(G('s06', 0.0), G('s06', 4.0), 0.18)
    tr.waves(G('s06', 0.0), G('s06', 6.9), 0.10)
    tr.whoosh(G('s07', 0.4), G('s07', 5.0), 0.06, 200, 900)
