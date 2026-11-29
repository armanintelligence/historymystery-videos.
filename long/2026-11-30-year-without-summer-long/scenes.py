"""Long video: 1816, the Year Without a Summer, and Mount Tambora (1920x1080). Build with HM_FORMAT=long.
Visuals: fields, crops, maps, globes, a volcano cross-section, mountain profiles, buried objects,
a lake and a villa, ice cores, skies. No people, animals or birds."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

assert W == 1920, 'build with HM_FORMAT=long'
TAMBORA = (118.0, -8.25)
YOGYA = (110.37, -7.80)
TRUMON = (97.1, 2.8)
NEW_ENGLAND = (-72.0, 43.5)
BOGOTA = (-74.07, 4.71)
LIMA = (-77.04, -12.05)
ZAVAR = (152.1, 46.9)
RED = (255, 90, 70)
SNOWC = (236, 240, 248)
F_TITLE = font('InterDisplay-Black.otf', 132)
VB = 830  # bottom of the visual area (captions sit below)


def new(bg=BG):
    img = Image.new('RGB', (W, H), bg)
    return img, ImageDraw.Draw(img, 'RGBA')


def A(c, a):
    return c + (int(255 * max(0, min(1, a))),)


def sky(d, top, bot, ymax=VB, y0=0):
    for i in range(y0, ymax, 6):
        k = (i - y0) / max(ymax - y0, 1)
        d.rectangle([0, i, W, i + 6], fill=tuple(int(lerp(a, b, k)) for a, b in zip(top, bot)))


def card(d, x0, y0, x1, y1, a=1.0, outline=None):
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(0, 0, 0, int(175 * a)),
                        outline=A(outline, a) if outline else None, width=4)


rngS = np.random.default_rng(21)
FLAKES = np.c_[rngS.uniform(0, W, 320), rngS.uniform(0, VB, 320), rngS.uniform(2, 6, 320),
               rngS.uniform(40, 110, 320), rngS.uniform(0, 6.28, 320)]


def snow(d, t, a=1.0, ymax=VB, x0=0, x1=W):
    if a <= 0:
        return
    for x, y, r, v, ph in FLAKES:
        if not x0 <= x <= x1:
            continue
        yy = (y + t * v) % ymax
        xx = x + 18 * math.sin(t * 0.9 + ph)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=A(SNOWC, 0.85 * a))


rngR = np.random.default_rng(31)
DROPS = np.c_[rngR.uniform(0, W + 200, 420), rngR.uniform(0, VB, 420), rngR.uniform(500, 800, 420)]


def rain(d, t, a=1.0, ymax=VB):
    if a <= 0:
        return
    for x, y, v in DROPS:
        yy = (y + t * v) % ymax
        xx = x - yy * 0.18
        d.line([xx, yy, xx - 6, yy + 30], fill=(170, 190, 215, int(150 * a)), width=2)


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


def gpt(lon, lat, lon0, lat0, GC, GR):
    x, y, z = ortho(np.array([lon]), np.array([lat]), lon0, lat0, GC, GR)
    return x[0], y[0], z[0]


def pin(d, x, y, t0, t, label=None, col=AMBER, side='r', sub=None):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    ph = ((t - t0) % 1.2) / 1.2
    pr = 26 + 36 * ph
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=A(col, 0.8 * a * (1 - ph)), width=4)
    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=A(col, a))
    if label:
        ax, anc = (x + 30, 'l') if side == 'r' else (x - 30, 'r')
        d.text((ax, y - (14 if sub else 0)), label, font=F_LABEL, fill=A(WHITE, a), anchor=anc + 'm')
        if sub:
            d.text((ax, y + 26), sub, font=F_SMALL, fill=A(GREY, a), anchor=anc + 'm')


def snowflake(d, x, y, r, col):
    for k in range(3):
        an = math.pi / 3 * k
        dx, dy = r * math.cos(an), r * math.sin(an)
        d.line([x - dx, y - dy, x + dx, y + dy], fill=col, width=4)


# ---------- 1. cold open: June snow on a green field ----------
rng1 = np.random.default_rng(5)
STALKS = [(x, rng1.uniform(60, 120), rng1.uniform(-0.15, 0.15)) for x in range(10, W, 22)]
GY1 = 800


def field(d, t, frost, barn=True):
    sky(d, (70, 80, 95), (130, 140, 150), GY1)
    d.polygon([(0, 690), (300, 630), (620, 680), (980, 610), (1360, 670), (1700, 620), (1920, 660), (1920, GY1), (0, GY1)], fill=(62, 84, 70))
    for x in range(40, 1900, 140):
        conifer(d, x + 30 * math.sin(x), 690 - 40 * math.sin(x / 300), 110 + 30 * math.sin(x * 1.3), (34, 56, 44))
    if barn:
        bx, by = 1250, 720
        d.rectangle([bx, by - 130, bx + 200, by], fill=(110, 46, 40))
        d.polygon([(bx - 18, by - 130), (bx + 100, by - 215), (bx + 218, by - 130)], fill=(80, 34, 30))
        d.rectangle([bx + 72, by - 76, bx + 128, by], fill=(60, 26, 22))
        if frost > 0:
            d.polygon([(bx - 18, by - 130), (bx + 100, by - 215), (bx + 218, by - 130),
                       (bx + 200, by - 120), (bx + 100, by - 200), (bx, by - 120)], fill=A(SNOWC, 0.95 * frost))
    d.rectangle([0, 720, W, GY1], fill=(52, 92, 50))
    for x, h, lean in STALKS:
        col = (int(lerp(70, 205, frost)), int(lerp(150, 215, frost)), int(lerp(60, 225, frost)))
        top = (x + lean * h, GY1 - h)
        d.line([x, GY1, top[0], top[1]], fill=col, width=5)
        d.ellipse([top[0] - 8, top[1] - 16, top[0] + 8, top[1] + 4], fill=col)
    if frost > 0:
        d.rectangle([0, GY1 - 20 * frost, W, GY1], fill=A(SNOWC, 0.9 * frost))
    d.rectangle([0, GY1, W, H], fill=(10, 14, 22))


def c01(t):
    img, d = new()
    frost = ease(ramp(t, 1.0, 6.0))
    field(d, t, frost)
    snow(d, t, ramp(t, 0.2, 1.2))
    a = ramp(t, 0.3, 0.8)
    cx, cy = 330, 380
    d.rounded_rectangle([cx - 150, cy - 160, cx + 150, cy + 160], radius=20, fill=A((245, 242, 234), a))
    d.rounded_rectangle([cx - 150, cy - 160, cx + 150, cy - 60], radius=20, fill=A(RED, a))
    d.rectangle([cx - 150, cy - 80, cx + 150, cy - 60], fill=A(RED, a))
    mon = 'JUNE' if t < 6.5 else ('JULY' if t < 9.5 else 'AUGUST')
    d.text((cx, cy - 110), mon, font=F_MED, fill=A((255, 255, 255), a), anchor='mm')
    d.text((cx, cy + 50), '1816', font=F_HUGE, fill=A((30, 30, 36), a), anchor='mm')
    a3 = ramp(t, 13.0, 13.5)
    if a3 > 0:
        card(d, 760, 330, 1160, 450, a3)
        text_c(d, (W / 2, 390), 'WHY?', F_MED, A(AMBER, a3))
    top_label(img, 'NEW ENGLAND · SUMMER 1816', ramp(t, 0.1, 0.5))
    return img

CAP01 = [(0, 4, 'In June 1816, snow fell on the green fields of New England.', ['June', '1816,', 'snow']),
         (4, 7.5, 'Frost came back in July… and again in August.', ['July…', 'August.']),
         (7.5, 11, 'Across much of the Northern Hemisphere, summer never really arrived.', ['never']),
         (11, 14.5, 'And almost no one alive at the time knew why.', ['knew', 'why.'])]

# ---------- 2. title ----------
def c02(t):
    img, d = new()
    draw_stars(d, t, 0.6)
    snow(d, t, 0.5, ymax=H)
    a = ramp(t, 0.2, 0.9)
    text_c(d, (W / 2, 380), 'THE YEAR WITHOUT', F_TITLE, A(WHITE, a))
    text_c(d, (W / 2, 520), 'A SUMMER', F_TITLE, A(WHITE, a))
    text_c(d, (W / 2, 660), '1816 · the volcano that stole a season', F_MED, A(AMBER, ramp(t, 0.8, 1.4)))
    return img

CAP02 = [(0, 5.5, 'This is the story of the Year Without a Summer, and the volcano behind it.', ['Year', 'Without', 'Summer,', 'volcano'])]

# ---------- 3. New England to Virginia ----------
CAM3 = Cam(-75.5, 40.5, 46)


def c03(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM3, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    snow(d, t, ramp(t, 0.3, 1.0) * 0.8, ymax=VB)
    nx, ny = CAM3.xy(*NEW_ENGLAND)
    vx, vy = CAM3.xy(-78.6, 37.5)
    pin(d, nx, ny, 0.4, t, 'NEW ENGLAND', CYAN)
    pin(d, vx, vy, 1.6, t, 'VIRGINIA', CYAN)
    months = ['JUNE', 'JULY', 'AUGUST']
    for i, m in enumerate(months):
        a = ramp(t, 3.0 + i * 0.7, 3.4 + i * 0.7)
        if a <= 0:
            continue
        x = 1260 + i * 200
        card(d, x - 90, 560, x + 90, 760, a)
        snowflake(d, x, 620, 34, A(SNOWC, a))
        d.text((x, 710), m, font=F_LABEL, fill=A(WHITE, a), anchor='mm')
    a2 = ramp(t, 7.0, 7.5)
    if a2 > 0:
        card(d, 150, 140, 1050, 250, a2)
        text_c(d, (600, 195), '“EIGHTEEN HUNDRED AND FROZE TO DEATH”', F_LABEL, A(AMBER, a2))
    top_label(img, 'CHAPTER 1 · A SUMMER THAT NEVER CAME')
    return img

CAP03 = [(0, 4, 'From New England to Virginia, people saw heavy snow and crop-killing frost…', ['New', 'England', 'Virginia,', 'frost…']),
         (4, 6.5, '…in June, July and August.', ['June,', 'July', 'August.']),
         (6.5, 10.5, 'In Vermont, 1816 is still remembered as "Eighteen hundred and froze to death."', ['Vermont,', 'froze', 'death."'])]

# ---------- 4. Europe: rain and cold ----------
def c04(t):
    img, d = new()
    sky(d, (40, 46, 58), (88, 96, 108), 640)
    d.polygon([(0, 600), (400, 560), (900, 610), (1400, 550), (1920, 590), (1920, 640), (0, 640)], fill=(50, 66, 58))
    d.rectangle([0, 640, W, VB], fill=(40, 62, 44))
    for x in range(0, W, 60):
        d.line([x, VB, x + 220, 640], fill=(46, 70, 50), width=3)
    d.rectangle([0, VB, W, H], fill=(10, 14, 22))
    rain(d, t, ramp(t, 0.0, 0.8))
    items = [(1.0, '130', 'DAYS OF RAIN in some places, April to September', CYAN),
             (5.0, '−2 °C', 'European summers, up to 2 °C below normal', AMBER),
             (9.0, '2nd', 'coldest northern summer in six centuries', RED)]
    for i, (t0, big, small, col) in enumerate(items):
        a = ramp(t, t0, t0 + 0.4) * (1 - ramp(t, t0 + 3.6, t0 + 4.0) if i < 2 else 1)
        if a <= 0:
            continue
        card(d, 410, 220, 1510, 500, a)
        text_c(d, (W / 2, 330), big, F_HUGE, A(col, a))
        text_c(d, (W / 2, 440), small, F_LABEL, A(WHITE, a))
    top_label(img, 'EUROPE · 1816')
    return img

CAP04 = [(0, 4.5, 'In Europe, some places saw as many as 130 days of rain between April and September.', ['130', 'days', 'rain']),
         (4.5, 8.5, 'Summer temperatures there were up to two degrees Celsius below normal.', ['two', 'degrees']),
         (8.5, 13, 'It was the second-coldest summer in the Northern Hemisphere in six hundred years.', ['second-coldest', 'six', 'hundred'])]

# ---------- 5. globe to Indonesia ----------
GC5, GR5 = (960, 470), 330


def c05(t):
    img, d = new()
    draw_stars(d, t, 0.7)
    arr = to_arr(img)
    glow(arr, GC5[0], GC5[1], GR5 * 1.05, (60, 120, 220), 0.45)
    img = to_img(arr)
    k = ease(ramp(t, 0.6, 5.0))
    lon0 = lerp(-40, 118, k)
    lat0 = lerp(40, -6, k)
    globe(img, lon0, lat0, GC5, GR5)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y, z = gpt(*TAMBORA, lon0, lat0, GC5, GR5)
    if z > 0.3:
        pin(d, x, y, 5.0, t, 'MOUNT TAMBORA', AMBER, 'r', 'Sumbawa, Indonesia')
    a = ramp(t, 8.0, 8.5)
    if a > 0:
        card(d, 1340, 560, 1820, 700, a)
        text_c(d, (1580, 610), '≈ 4,300 m', F_MED, A(AMBER, a))
        text_c(d, (1580, 670), 'height before 1815', F_SMALL, A(WHITE, a))
    top_label(img, 'CHAPTER 2 · THE MOUNTAIN ON SUMBAWA')
    return img

CAP05 = [(0, 4, 'The cause lay on the other side of the world, more than a year earlier.', ['other', 'side', 'year']),
         (4, 7.5, 'On the island of Sumbawa, in what is now Indonesia, stood Mount Tambora.', ['Sumbawa,', 'Indonesia,', 'Tambora.']),
         (7.5, 10.5, 'It rose about four thousand three hundred metres above the sea.', ['four', 'thousand', 'three', 'hundred'])]

# ---------- 6. April 5: mistaken for cannon fire ----------
CAM6 = Cam(113.5, -7.6, 95, cy=470)


def boat(d, x, y, s, col):
    d.polygon([(x - 30 * s, y), (x + 30 * s, y), (x + 20 * s, y + 12 * s), (x - 20 * s, y + 12 * s)], fill=col)
    d.line([x, y, x, y - 40 * s], fill=col, width=3)
    d.polygon([(x + 2, y - 38 * s), (x + 2, y - 6 * s), (x + 24 * s, y - 8 * s)], fill=col)


def c06(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM6, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    tx, ty = CAM6.xy(*TAMBORA)
    for i in range(6):
        tt = t - 0.5 - i * 0.8
        if tt > 0:
            r = tt * 420
            if r < 1400:
                d.ellipse([tx - r, ty - r, tx + r, ty + r], outline=A((255, 170, 90), max(0, 0.8 - r / 1700)), width=5)
    pin(d, tx, ty, 0.0, t, 'TAMBORA', AMBER, 'l')
    yx, yy = CAM6.xy(*YOGYA)
    pin(d, yx, yy, 3.0, t, 'YOGYAKARTA', CYAN, 'r', 'Java')
    a = ramp(t, 3.4, 3.8)
    if a > 0:
        card(d, yx - 220, yy + 110, yx + 220, yy + 220, a, RED)
        text_c(d, (yx, yy + 165), 'CANNON FIRE?', F_MED, A(RED, a))
        k = ease(ramp(t, 5.5, 9.5))
        for j in range(4):
            q = max(0, k - j * 0.08)
            d.line([yx, yy, lerp(yx, yx + 90 + 40 * j, q), lerp(yy, yy + 40 - 25 * j, q)], fill=A(CYAN, 0.6 * a), width=3)
            px, py = lerp(yx, yx + 90 + 40 * j, q), lerp(yy, yy + 40 - 25 * j, q)
            d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=A(CYAN, a))
    ab = ramp(t, 9.0, 9.4)
    if ab > 0:
        for j, (lo, la) in enumerate(((111.3, -6.25), (112.6, -6.6), (114.6, -7.45))):
            bx, by = CAM6.xy(lo, la)
            bx += 60 * ease(ramp(t, 9.2 + j * 0.2, 12.5)) * (1 if j % 2 else -1)
            by -= 80 * ease(ramp(t, 9.2 + j * 0.2, 12.5))
            boat(d, bx, by, 1.2, A(WHITE, ab))
        card(d, 1120, 650, 1820, 760, ab)
        text_c(d, (1470, 705), 'boats sent to find a ship in distress', F_LABEL, A(WHITE, ab))
    top_label(img, 'APRIL 5, 1815')
    return img

CAP06 = [(0, 3.5, 'On April 5th, 1815, the volcano woke with a series of huge explosions.', ['April', '5th,', '1815,']),
         (3.5, 5.5, 'On Java, the booms were mistaken for cannon fire.', ['cannon', 'fire.']),
         (5.5, 9.5, 'Troops marched out from Yogyakarta, believing a nearby garrison was under attack.', ['Yogyakarta,', 'attack.']),
         (9.5, 12.5, 'Along the coast, boats went out to look for a ship in distress.', ['ship', 'distress.'])]

# ---------- 7. April 10: the climax ----------
GY7, KM7 = 800, 12


def c07(t):
    img, d = new()
    dark = ramp(t, 1.0, 6.0)
    for i in range(0, GY7, 8):
        k = i / GY7
        base = (int(14 + 30 * k), int(22 + 40 * k), int(40 + 50 * k))
        d.rectangle([0, i, W, i + 8], fill=tuple(int(c * (1 - 0.5 * dark)) for c in base))
    d.rectangle([0, GY7 - 30, W, H], fill=(12, 30, 52))
    cx = 820
    pk = GY7 - 150
    mtn = [(cx - 520, GY7), (cx - 90, pk + 10), (cx - 50, pk), (cx + 50, pk), (cx + 90, pk + 10), (cx + 520, GY7)]
    d.polygon(mtn, fill=(52, 40, 34))
    d.polygon([(cx - 40, pk), (cx, GY7 - 30), (cx + 40, pk)], fill=(140, 50, 20))
    arr = to_arr(img)
    if t >= 0.6:
        hgt = min((t - 0.6) * 160, 43 * KM7)
        n = 28
        for j in range(n):
            q = j / (n - 1)
            yy = pk - hgt * q
            r = 40 + 170 * q ** 0.8 + 10 * math.sin(t * 3 + j)
            glow(arr, cx + 20 * math.sin(j * 1.7 + t), yy, r, (95, 85, 80), 0.16 * max(0.15, min(1, hgt / 450)))
        glow(arr, cx, pk - 10, 60, (255, 120, 40), 0.9 * (0.8 + 0.2 * math.sin(t * 9)))
        glow(arr, cx, pk - 10, 20, (255, 230, 170), 1.0)
        if hgt >= 43 * KM7 - 1:
            glow(arr, cx, pk - hgt, 300, (90, 80, 76), 0.25)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    sx = 140
    d.line([sx, pk, sx, pk - 43 * KM7], fill=GREY, width=3)
    for km in (0, 10, 20, 30, 40):
        yk = pk - km * KM7
        d.line([sx - 10, yk, sx + 10, yk], fill=GREY, width=3)
        d.text((sx + 20, yk), f'{km} km', font=F_SMALL, fill=GREY, anchor='lm')
    a = ramp(t, 4.0, 4.4)
    if a > 0:
        yk = pk - 43 * KM7
        d.line([sx, yk, cx - 220, yk], fill=A(AMBER, a), width=3)
        d.text((sx + 120, yk + 30), 'ASH COLUMN ≈ 43 km', font=F_LABEL, fill=A(AMBER, a), anchor='lm')
    a2 = ramp(t, 7.5, 7.9)
    if a2 > 0:
        card(d, 1300, 230, 1820, 450, a2)
        text_c(d, (1560, 300), 'LARGEST ERUPTION', F_LABEL, A(WHITE, a2))
        text_c(d, (1560, 345), 'IN RECORDED HISTORY', F_LABEL, A(WHITE, a2))
        a3 = ramp(t, 10.5, 10.9)
        text_c(d, (1560, 408), 'VEI 7 of 8', F_MED, A(AMBER, a3))
    top_label(img, 'APRIL 10, 1815')
    return img

CAP07 = [(0, 3.5, 'Then, on the evening of April 10th, the mountain blew itself apart.', ['April', '10th,', 'apart.']),
         (3.5, 7.5, 'Its column of ash and gas rose about forty-three kilometres into the sky.', ['forty-three', 'kilometres']),
         (7.5, 10, 'It was the largest eruption in recorded history.', ['largest', 'recorded']),
         (10, 13.5, 'On the scale volcanologists use, it scored a seven out of eight.', ['seven', 'eight.'])]

# ---------- 8. heard 2,600 km away ----------
CAM8 = Cam(107.5, -3.0, 24, cy=470)
R2600 = 2600 / 111.0


def c08(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM8)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = CAM8.xy(*TAMBORA)
    rmax = R2600 * CAM8.s
    for i in range(4):
        tt = t - 0.3 - i * 1.1
        if tt > 0:
            r = min(tt * 260, rmax + 40)
            al = max(0, 1 - r / (rmax + 60))
            d.ellipse([x - r, y - r, x + r, y + r], outline=A((255, 170, 90), 0.9 * al), width=6)
    k = ease(ramp(t, 0.5, 4.0))
    if k > 0:
        r = rmax * k
        d.ellipse([x - r, y - r, x + r, y + r], outline=A(CYAN, 0.6 * k), width=3)
    pin(d, x, y, 0.0, t, 'TAMBORA', AMBER, 'r')
    tx, ty = CAM8.xy(*TRUMON)
    pin(d, tx, ty, 3.8, t, 'TRUMON', CYAN, 'l', 'Sumatra')
    a = ramp(t, 4.2, 4.6)
    if a > 0:
        d.line([x, y, tx, ty], fill=A(WHITE, a), width=3)
        mx, my = (x + tx) / 2, (y + ty) / 2
        card(d, mx - 170, my - 110, mx + 170, my - 30, a)
        text_c(d, (mx, my - 70), '≈ 2,600 km', F_MED, A(WHITE, a))
    top_label(img, 'HOW FAR THE BLASTS WERE HEARD')
    return img

CAP08 = [(0, 3.5, 'The blasts were heard as far away as Trumon, in Sumatra…', ['Trumon,', 'Sumatra…']),
         (3.5, 6.5, '…about two thousand six hundred kilometres from the volcano.', ['two', 'thousand', 'six', 'hundred'])]

# ---------- 9. darkness and floating pumice ----------
rng9 = np.random.default_rng(9)
ASH = np.c_[rng9.uniform(0, W, 700), rng9.uniform(0, VB, 700), rng9.uniform(1.5, 4, 700), rng9.uniform(30, 90, 700)]
PUM = np.c_[rng9.uniform(0, W, 500), rng9.uniform(660, VB, 500), rng9.uniform(4, 12, 500)]


def ship(d, x, y, col):
    d.polygon([(x - 120, y), (x + 120, y), (x + 90, y + 36), (x - 90, y + 36)], fill=col)
    for mx, mh in ((-50, 170), (30, 200)):
        d.line([x + mx, y, x + mx, y - mh], fill=col, width=5)
        d.polygon([(x + mx + 4, y - mh + 10), (x + mx + 4, y - 30), (x + mx + 70, y - 40), (x + mx + 60, y - mh + 30)], fill=col)


def c09(t):
    img, d = new()
    dark = ease(ramp(t, 0.3, 3.5)) * (1 - 0.6 * ramp(t, 8.0, 9.5))
    for i in range(0, 660, 8):
        k = i / 660
        base = (int(60 + 90 * k), int(70 + 80 * k), int(90 + 60 * k))
        d.rectangle([0, i, W, i + 8], fill=tuple(int(c * (1 - 0.94 * dark)) for c in base))
    sea = tuple(int(c * (1 - 0.85 * dark)) for c in (30, 60, 90))
    d.rectangle([0, 660, W, VB], fill=sea)
    isl = tuple(int(c * (1 - 0.85 * dark)) for c in (40, 70, 48))
    d.polygon([(0, 660), (200, 600), (420, 630), (600, 660)], fill=isl)
    d.polygon([(1300, 660), (1500, 595), (1700, 610), (1920, 640), (1920, 660)], fill=isl)
    pa = ramp(t, 8.0, 9.0)
    if pa > 0:
        for x, y, r in PUM:
            g = 150
            d.ellipse([x - r * 1.6, y - r * 0.6, x + r * 1.6, y + r * 0.6], fill=(g, g - 10, g - 25, int(230 * pa)))
        sx = lerp(1500, 700, ramp(t, 8.0, 14.0))
        ship(d, sx, 680, A((25, 22, 20), pa))
    for x, y, r, v in ASH:
        yy = (y + t * v) % VB
        g = int(110 + 60 * (1 - dark))
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(g, g - 8, g - 16, int(190 * ramp(t, 0.1, 1.0) * (1 - 0.6 * pa))))
    d.rectangle([0, VB, W, H], fill=(6, 8, 14))
    a = ramp(t, 3.4, 3.8) * (1 - ramp(t, 7.6, 8.0))
    if a > 0:
        text_c(d, (W / 2, 330), '2 DAYS', F_BIG, A(WHITE, a))
        text_c(d, (W / 2, 500), 'OF TOTAL DARKNESS', F_MED, A(AMBER, a))
    a2 = ramp(t, 9.5, 9.9)
    if a2 > 0:
        card(d, 560, 160, 1360, 260, a2)
        text_c(d, (W / 2, 210), 'RAFTS OF FLOATING PUMICE', F_LABEL, A(WHITE, a2))
    top_label(img, 'CHAPTER 3 · DARKNESS')
    return img

CAP09 = [(0, 3, 'Around the volcano, falling ash turned day into night.', ['ash', 'night.']),
         (3, 7.5, 'For two days the darkness was total. You could not see a hand held in front of your face.', ['two', 'days', 'total.']),
         (7.5, 12, 'Floating pumice covered the sea so thickly that ships had to force their way through.', ['pumice', 'ships'])]

# ---------- 10. the mountain lost its top ----------
GY10, PXM = 800, 0.15


def c10(t):
    img, d = new()
    d.rectangle([0, GY10, W, H], fill=(12, 30, 52))
    h0, h1 = 4300 * PXM, 2851 * PXM
    k = ease(ramp(t, 1.0, 3.0))
    L, R = 260, 1340
    before = [(L, GY10), (740, GY10 - h0), (860, GY10 - h0), (R, GY10)]
    lx = L + (740 - L) * (h1 / h0)
    rx = R - (R - 860) * (h1 / h0)
    dep = 1100 * PXM
    after = [(L, GY10), (lx, GY10 - h1), (lx + 40, GY10 - h1 + dep), (rx - 40, GY10 - h1 + dep), (rx, GY10 - h1), (R, GY10)]
    if k < 1:
        d.polygon(before, fill=(60, 48, 40, int(255 * (1 - k))))
    if k > 0:
        d.polygon(after, fill=(60, 48, 40, int(255 * k)))
        for a_, b_ in zip(before[:-1], before[1:]):
            Ld = math.dist(a_, b_); n = int(Ld // 26)
            for j in range(n):
                q0, q1 = j * 26 / Ld, (j * 26 + 14) / Ld
                d.line([lerp(a_[0], b_[0], q0), lerp(a_[1], b_[1], q0), lerp(a_[0], b_[0], q1), lerp(a_[1], b_[1], q1)],
                       fill=A(GREY, 0.85 * k), width=4)
    d.line([1380, GY10 - h0, 1420, GY10 - h0], fill=WHITE, width=3)
    d.text((1440, GY10 - h0), '≈ 4,300 m', font=F_LABEL, fill=WHITE, anchor='lm')
    a = ramp(t, 3.0, 3.4)
    if a > 0:
        d.line([1380, GY10 - h1, 1420, GY10 - h1], fill=A(AMBER, a), width=3)
        d.text((1440, GY10 - h1), '2,851 m today', font=F_LABEL, fill=A(AMBER, a), anchor='lm')
        d.line([1400, GY10 - h0, 1400, GY10 - h1], fill=A(RED, a), width=4)
        d.text((1440, GY10 - (h0 + h1) / 2), '≈ −1,400 m', font=F_LABEL, fill=A(RED, a), anchor='lm')
    a2 = ramp(t, 6.0, 6.4)
    if a2 > 0:
        yb = GY10 - h1 - 40
        d.line([lx, yb, rx, yb], fill=A(CYAN, a2), width=4)
        for xx in (lx, rx):
            d.line([xx, yb - 14, xx, yb + 14], fill=A(CYAN, a2), width=4)
        text_c(d, ((lx + rx) / 2, yb - 40), 'CALDERA ≈ 6 km WIDE · OVER 1 km DEEP', F_LABEL, A(CYAN, a2))
    a3 = ramp(t, 10.0, 10.4)
    if a3 > 0:
        card(d, 1380, 560, 1860, 720, a3)
        text_c(d, (1620, 625), '100–150 km³', F_MED, A(AMBER, a3))
        text_c(d, (1620, 685), 'of rock, ash and pumice', F_SMALL, A(WHITE, a3))
    text_c(d, (800, GY10 + 20), 'BEFORE (dashed) → AFTER', F_SMALL, GREY, 'mt')
    top_label(img, 'TAMBORA LOST ITS TOP')
    return img

CAP10 = [(0, 3, 'When the ash cleared, the mountain had lost its top.', ['lost', 'top.']),
         (3, 6, 'Today it stands about 2,851 metres high, roughly fourteen hundred metres lower.', ['2,851', 'fourteen', 'hundred']),
         (6, 10, 'In its place is a caldera about six kilometres wide and more than a kilometre deep.', ['caldera', 'six', 'kilometres']),
         (10, 12, 'Estimates of the rock and ash it threw out range from about a hundred…', ['rock', 'ash']),
         (12, 14, '…to a hundred and fifty cubic kilometres.', ['hundred', 'fifty', 'cubic'])]

# ---------- 11. the human cost, told through what was buried ----------
def teapot(d, x, y, col):
    d.ellipse([x - 60, y - 50, x + 60, y + 40], fill=col)
    d.rectangle([x - 20, y - 70, x + 20, y - 50], fill=col)
    d.polygon([(x + 55, y - 10), (x + 110, y - 50), (x + 115, y - 40), (x + 60, y + 10)], fill=col)
    d.arc([x - 100, y - 40, x - 40, y + 20], 90, 270, fill=col, width=10)


def c11(t):
    img, d = new()
    gy = 360
    sky(d, (14, 20, 32), (30, 38, 52), gy)
    d.rectangle([0, gy, W, VB], fill=(58, 52, 46))
    for i, yy in enumerate(range(gy + 20, VB, 34)):
        d.line([0, yy, W, yy + 6 * math.sin(i)], fill=(70, 64, 56), width=3)
    k = ramp(t, 0.5, 1.5)
    hx, hy = 330, 640
    d.rectangle([hx - 150, hy - 110, hx + 150, hy + 60], outline=A((150, 130, 110), k), width=5)
    d.polygon([(hx - 170, hy - 110), (hx, hy - 200), (hx + 170, hy - 110)], outline=A((150, 130, 110), k), width=5)
    objs = [(5.0, 'teapot'), (5.6, 'box'), (6.2, 'ring')]
    for t0, kind in objs:
        a = ramp(t, t0, t0 + 0.4)
        if a <= 0:
            continue
        if kind == 'teapot':
            teapot(d, 700, 640, A((190, 170, 140), a))
        elif kind == 'box':
            d.rounded_rectangle([860, 600, 1000, 680], radius=10, fill=A((140, 100, 60), a))
            d.line([860, 625, 1000, 625], fill=A((90, 60, 30), a), width=4)
        else:
            d.ellipse([1070, 600, 1150, 680], outline=A((220, 225, 235), a), width=10)
    lab = ramp(t, 6.6, 7.0)
    d.text((930, 740), 'teapot · tobacco box · silver ring', font=F_SMALL, fill=A(GREY, lab), anchor='mm')
    stats = [(0.5, '≥ 10,000', 'killed by the eruption itself', WHITE),
             (2.5, '71,000–121,000', 'estimated total deaths', AMBER),
             (8.5, '48 WORDS', 'all that is known of a lost language', CYAN)]
    for i, (t0, big, small, col) in enumerate(stats):
        a = ramp(t, t0, t0 + 0.4)
        if a <= 0:
            continue
        y = 450 + i * 120
        d.text((1260, y), big, font=F_MED, fill=A(col, a), anchor='ls')
        d.text((1260, y + 40), small, font=F_SMALL, fill=A(GREY, a), anchor='ls')
    text_c(d, (W / 2, 250), 'BURIED UNDER ASH', F_MED, A(WHITE, ramp(t, 4.6, 5.0)))
    top_label(img, 'THE COST ON THE ISLANDS')
    return img

CAP11 = [(0, 2.5, 'At least ten thousand people died in the eruption itself.', ['ten', 'thousand']),
         (2.5, 5, 'Counting the hunger and disease that followed, estimates run from 71,000 to 121,000.', ['71,000', '121,000.']),
         (5, 8.5, 'Archaeologists have dug into a buried settlement and found a teapot, a tobacco box and a silver ring.', ['teapot,', 'tobacco', 'silver', 'ring.']),
         (8.5, 12, 'A local language vanished too. Only forty-eight of its words are known today.', ['language', 'forty-eight'])]

# ---------- 12. the sulfur veil ----------
GC12, GR12 = (960, 480), 320
_yy, _xx = np.mgrid[0:H, 0:W]
_RR = np.hypot(_xx - GC12[0], _yy - GC12[1])
_LAT = np.clip((GC12[1] - _yy) / GR12, -1, 1)


def c12(t):
    img, d = new()
    draw_stars(d, t, 0.6)
    lon0 = 118 - 30 + t * 6
    globe(img, lon0, 5, GC12, GR12)
    arr = to_arr(img)
    k = ease(ramp(t, 4.0, 11.0))
    if k > 0:
        inside = _RR < GR12 + 26
        band = np.exp(-(_LAT / (0.12 + 1.2 * k)) ** 2)
        shell = np.clip(1 - np.abs(_RR - GR12 - 10) / 24, 0, 1)
        haze = (band * (0.55 * inside * (_RR < GR12) + 1.2 * shell)) * min(k * 3, 1)
        arr += (haze[..., None] * np.array([150, 125, 70], np.float32)) * 0.9
        arr *= (1 - 0.25 * k * (_RR < GR12))[..., None]
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 3.0, 3.4)
    if a > 0:
        card(d, 1380, 180, 1840, 340, a)
        text_c(d, (1610, 245), '≈ 60 million t', F_MED, A(AMBER, a))
        text_c(d, (1610, 305), 'of sulfur (one estimate)', F_SMALL, A(WHITE, a))
    a2 = ramp(t, 7.0, 7.4)
    if a2 > 0:
        d.text((180, 260), 'STRATOSPHERE', font=F_LABEL, fill=A((240, 215, 150), a2), anchor='lm')
        d.text((180, 305), 'sulfate droplets', font=F_SMALL, fill=A(GREY, a2), anchor='lm')
    top_label(img, 'CHAPTER 4 · THE VEIL')
    return img

CAP12 = [(0, 3, 'But the most far-reaching thing Tambora released was invisible.', ['invisible.']),
         (3, 7, 'By one estimate, about sixty million tonnes of sulfur shot into the stratosphere.', ['sixty', 'million', 'sulfur']),
         (7, 11, 'There it formed tiny droplets of sulfuric acid, which spread around the world like a veil.', ['droplets', 'veil.'])]

# ---------- 13. sunlight bounced back; how much cooling ----------
def c13(t):
    img, d = new()
    sky(d, (6, 10, 22), (24, 50, 96), 700)
    d.rectangle([0, 700, W, VB], fill=(46, 84, 62))
    d.rectangle([0, VB, W, H], fill=(8, 12, 20))
    arr = to_arr(img)
    glow(arr, 160, 170, 70, (255, 210, 120), 1.4)
    glow(arr, 160, 170, 26, (255, 245, 210), 1.6)
    vy = 330
    for x in range(0, W, 30):
        glow(arr, x, vy + 8 * math.sin(x / 90 + t), 34, (150, 125, 70), 0.22)
    img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.text((W - 60, vy - 60), 'SULFATE VEIL', font=F_LABEL, fill=(240, 215, 150), anchor='rm')
    a = ramp(t, 0.3, 0.8) * (1 - ramp(t, 7.5, 8.0))
    for i in range(6):
        x0 = 260 + i * 220
        ph = ((t * 0.7 + i * 0.17) % 1.0)
        bounce = i % 3 != 2
        hx = x0 + 300
        if bounce:
            d.line([x0, 130, hx, vy], fill=A((255, 220, 120), 0.9 * a), width=6)
            d.line([hx, vy, hx + 200, 130], fill=A((255, 220, 120), 0.6 * a), width=6)
            d.polygon([(hx + 200, 130), (hx + 170, 140), (hx + 190, 165)], fill=A((255, 220, 120), 0.6 * a))
        else:
            d.line([x0, 130, x0 + 600, 690], fill=A((255, 220, 120), 0.9 * a), width=6)
    a2 = ramp(t, 8.0, 8.5)
    if a2 > 0:
        d.rectangle([0, 0, W, VB], fill=(7, 11, 20, int(200 * a2)))
        x0, x1, y = 460, 1460, 470
        d.line([x0, y, x1, y], fill=A(GREY, a2), width=6)
        for v, lab in ((0.5, '0.5 °C'), (1.0, '1 °C'), (2.0, '2 °C'), (3.0, '3 °C')):
            x = lerp(x0, x1, (v - 0.5) / 2.5)
            d.line([x, y - 16, x, y + 16], fill=A(GREY, a2), width=4)
            d.text((x, y + 40), lab, font=F_LABEL, fill=A(WHITE, a2), anchor='mt')
        d.rounded_rectangle([x0, y - 12, x1, y + 12], radius=12, fill=A(AMBER, 0.55 * a2))
        text_c(d, (W / 2, 300), 'GLOBAL COOLING: STILL DEBATED', F_MED, A(AMBER, a2))
        a3 = ramp(t, 12.5, 12.9)
        text_c(d, (W / 2, 660), 'lasted 2–3 years · worst in 1816', F_LABEL, A(CYAN, a3))
    top_label(img, 'SUNLIGHT REFLECTED BACK INTO SPACE' if t < 8 else 'HOW MUCH COLDER?')
    return img

CAP13 = [(0, 4.5, 'The veil reflected part of the sunlight back into space before it could warm the ground.', ['reflected', 'sunlight']),
         (4.5, 8, 'How much the world cooled is still debated.', ['still', 'debated.']),
         (8, 12, 'Published estimates range from about half a degree Celsius to as much as three.', ['half', 'three.']),
         (12, 15.5, 'The cooling lasted two to three years, and hit hardest in 1816.', ['two', 'three', '1816.'])]

# ---------- 14. 1816 in New England: frost and a migration west ----------
CAM14 = Cam(-79, 41.5, 30)


def c14(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM14, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    nx, ny = CAM14.xy(*NEW_ENGLAND)
    for i in range(30):
        fx = nx - 160 + (i * 71) % 320
        fy = ny - 140 + ((t * 60 + i * 37) % 260)
        snowflake(d, fx, fy, 9, A(SNOWC, 0.7 * ramp(t, 0.3, 1.0)))
    pin(d, nx, ny, 0.3, t, 'NEW ENGLAND', CYAN)
    k = ease(ramp(t, 4.0, 9.0))
    if k > 0:
        for j, (lo, la) in enumerate(((-84, 40.2), (-87, 41.6), (-81.5, 41.0))):
            ex, ey = CAM14.xy(lo, la)
            q = max(0, min(1, k * 1.2 - j * 0.1))
            px, py = lerp(nx, ex, q), lerp(ny, ey, q)
            d.line([nx, ny, px, py], fill=A(AMBER, 0.85), width=8)
            if q > 0.05:
                ang = math.atan2(py - ny, px - nx)
                d.polygon([(px + 24 * math.cos(ang), py + 24 * math.sin(ang)),
                           (px + 14 * math.cos(ang + 2.3), py + 14 * math.sin(ang + 2.3)),
                           (px + 14 * math.cos(ang - 2.3), py + 14 * math.sin(ang - 2.3))], fill=AMBER)
        a = ramp(t, 6.0, 6.4)
        ox, oy = CAM14.xy(-83.5, 39.0)
        card(d, ox - 170, oy - 40, ox + 170, oy + 40, a)
        text_c(d, (ox, oy), 'WESTWARD', F_LABEL, A(AMBER, a))
    top_label(img, 'CHAPTER 5 · 1816')
    return img

CAP14 = [(0, 4, 'In 1816, frosts ravaged the New England growing season.', ['1816,', 'frosts', 'New', 'England']),
         (4, 9, 'Crops died in the fields, and many families gave up and joined a migration into the western states.', ['migration', 'western'])]

# ---------- 15. Europe: failed harvests, riots, a horseless machine ----------
CAM15 = Cam(9, 49, 26)


def draisine(d, x, y, s, col):
    r = 70 * s
    for wx in (x - 120 * s, x + 120 * s):
        d.ellipse([wx - r, y - r, wx + r, y + r], outline=col, width=int(8 * s))
        for k in range(6):
            an = math.pi / 6 * k * 2
            d.line([wx, y, wx + r * math.cos(an), y + r * math.sin(an)], fill=col, width=3)
    d.line([x - 120 * s, y, x - 60 * s, y - 90 * s], fill=col, width=int(10 * s))
    d.line([x - 60 * s, y - 90 * s, x + 110 * s, y - 90 * s], fill=col, width=int(12 * s))
    d.line([x + 110 * s, y - 90 * s, x + 120 * s, y], fill=col, width=int(10 * s))
    d.line([x + 110 * s, y - 90 * s, x + 100 * s, y - 150 * s], fill=col, width=int(8 * s))
    d.line([x + 70 * s, y - 150 * s, x + 130 * s, y - 150 * s], fill=col, width=int(8 * s))
    d.rounded_rectangle([x - 30 * s, y - 112 * s, x + 40 * s, y - 92 * s], radius=6, fill=col)


def c15(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM15, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    rain(d, t, 0.5)
    pts = [(-2, 52.5), (2.3, 48.9), (8.7, 50.1), (13.4, 52.5), (7.4, 46.9), (4.4, 50.8)]
    for i, (lo, la) in enumerate(pts):
        x, y = CAM15.xy(lo, la)
        pin(d, x, y, 0.5 + i * 0.4, t, None, RED)
    a = ramp(t, 1.5, 1.9)
    if a > 0:
        card(d, 120, 140, 700, 380, a)
        d.text((160, 200), 'HARVESTS FAILED', font=F_LABEL, fill=A(AMBER, a), anchor='lm')
        d.text((160, 260), 'FOOD PRICES SOARED  ↑', font=F_LABEL, fill=A(WHITE, a), anchor='lm')
        d.text((160, 320), 'FOOD RIOTS', font=F_LABEL, fill=A(RED, ramp(t, 3.5, 3.9)), anchor='lm')
    a2 = ramp(t, 6.5, 7.0)
    if a2 > 0:
        card(d, 1160, 380, 1820, 800, a2)
        draisine(d, 1490, 650, 1.0, A((220, 200, 160), a2))
        d.text((1490, 440), '1817 · KARL DRAIS', font=F_LABEL, fill=A(AMBER, a2), anchor='mm')
        d.text((1490, 760), 'his “running machine”', font=F_SMALL, fill=A(WHITE, a2), anchor='mm')
    top_label(img, 'EUROPE · 1816')
    return img

CAP15 = [(0, 4.5, 'In Europe, harvests failed and food prices soared. Riots broke out when people could not find food.', ['harvests', 'failed', 'Riots']),
         (4.5, 8, 'Oats grew expensive too, and horses ran on oats.', ['Oats', 'horses']),
         (8, 12.5, 'One idea links this to an invention of 1817: Karl Drais’s running machine, an early bicycle.', ['Karl', 'Drais’s', 'bicycle.'])]

# ---------- 16. Lake Geneva: rain, a villa, two books ----------
def book(d, x, y, title, sub, col, a):
    d.rounded_rectangle([x - 150, y - 200, x + 150, y + 200], radius=10, fill=A(col, a))
    d.rectangle([x - 150, y - 200, x - 130, y + 200], fill=A((0, 0, 0), 0.3 * a))
    d.text((x + 10, y - 30), title, font=F_LABEL, fill=A((240, 230, 210), a), anchor='mm')
    d.text((x + 10, y + 30), sub, font=F_SMALL, fill=A((200, 190, 170), a), anchor='mm')


def c16(t):
    img, d = new()
    sky(d, (14, 18, 28), (40, 48, 62), 560)
    d.polygon([(0, 520), (220, 330), (420, 450), (700, 300), (980, 460), (1250, 320), (1560, 470), (1800, 360), (1920, 420), (1920, 560), (0, 560)], fill=(36, 44, 56))
    d.polygon([(220, 330), (260, 360), (190, 360)], fill=(200, 205, 215))
    d.polygon([(700, 300), (750, 340), (660, 340)], fill=(200, 205, 215))
    d.rectangle([0, 560, W, VB], fill=(18, 30, 46))
    for y in range(570, VB, 18):
        d.line([0, y, W, y], fill=(24, 40, 60), width=2)
    vx, vy = 1300, 560
    d.rectangle([vx - 160, vy - 170, vx + 160, vy], fill=(70, 66, 60))
    d.polygon([(vx - 180, vy - 170), (vx, vy - 240), (vx + 180, vy - 170)], fill=(54, 46, 42))
    for i in range(4):
        for j in range(2):
            wx, wy = vx - 120 + i * 80, vy - 140 + j * 70
            d.rectangle([wx, wy, wx + 36, wy + 46], fill=(230, 180, 90))
    for x in range(40, 1100, 160):
        conifer(d, x, 560, 120, (20, 34, 28))
    rain(d, t, 1.0)
    a = ramp(t, 5.0, 5.5)
    if a > 0:
        d.rectangle([0, 0, W, VB], fill=(7, 11, 20, int(170 * a)))
        book(d, 720, 470, 'FRANKENSTEIN', 'Mary Shelley', (90, 30, 30), a)
        book(d, 1200, 470, 'DARKNESS', 'Lord Byron · a poem', (30, 40, 80), ramp(t, 7.5, 8.0))
    top_label(img, 'LAKE GENEVA · SUMMER 1816')
    return img

CAP16 = [(0, 4.5, 'At Lake Geneva, constant rain and gloomy skies kept a group of writers indoors for days.', ['Lake', 'Geneva,', 'rain']),
         (4.5, 9, 'There, Mary Shelley began Frankenstein, and Lord Byron wrote his poem, Darkness.', ['Frankenstein,', 'Darkness.'])]

# ---------- 17. Asia: a broken monsoon ----------
CAM17 = Cam(97, 22, 17)
rng17 = np.random.default_rng(13)
CLOUDS = [(rng17.uniform(72, 90), rng17.uniform(12, 27), rng17.uniform(30, 60)) for _ in range(8)]


def c17(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM17, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    fail = ease(ramp(t, 1.5, 4.0))
    for i, (lo, la, r) in enumerate(CLOUDS):
        x, y = CAM17.xy(lo + t * 0.4, la)
        a = 1 - fail
        if a <= 0.02:
            continue
        for dx, dy, rr in ((0, 0, r), (-r * 0.8, r * 0.2, r * 0.7), (r * 0.8, r * 0.25, r * 0.7)):
            d.ellipse([x + dx - rr, y + dy - rr * 0.6, x + dx + rr, y + dy + rr * 0.6], fill=(190, 200, 215, int(170 * a)))
        for j in range(5):
            rx = x - r + j * r / 2
            ry = y + r * 0.6 + ((t * 160 + j * 30 + i * 17) % 70)
            d.line([rx, ry, rx - 6, ry + 20], fill=(120, 180, 240, int(200 * a)), width=3)
    ix, iy = CAM17.xy(80, 23)
    a = ramp(t, 3.5, 3.9)
    if a > 0:
        card(d, ix - 230, iy + 90, ix + 230, iy + 230, a)
        text_c(d, (ix, iy + 130), 'INDIA', F_LABEL, A(WHITE, a))
        text_c(d, (ix, iy + 185), 'famine · cholera', F_LABEL, A(AMBER, a))
    cx, cy = CAM17.xy(110, 30)
    rain(d, t, ramp(t, 8.0, 8.5) * 0.7)
    a2 = ramp(t, 8.0, 8.4)
    if a2 > 0:
        card(d, cx - 230, cy - 80, cx + 230, cy + 60, a2)
        text_c(d, (cx, cy - 40), 'CHINA', F_LABEL, A(WHITE, a2))
        text_c(d, (cx, cy + 15), 'rice crops destroyed', F_LABEL, A(AMBER, a2))
    text_c(d, (ix, 170), 'THE MONSOON', F_MED, A(WHITE, ramp(t, 0.3, 0.7)))
    text_c(d, (ix, 240), 'THROWN OFF', F_LABEL, A(RED, ramp(t, 3.0, 3.4)))
    top_label(img, 'ASIA')
    return img

CAP17 = [(0, 3.5, 'In Asia, the cold broke the monsoon cycle.', ['monsoon']),
         (3.5, 8, 'India was sent into famine, and a cholera epidemic of unprecedented severity followed.', ['famine,', 'cholera']),
         (8, 11.5, 'In China, cold snaps and crippling rains destroyed rice crops.', ['China,', 'rice'])]

# ---------- 18. nobody knew why ----------
def c18(t):
    img, d = new()
    k = ramp(t, 0, 10)
    sky(d, (40, 30, 60), (int(lerp(200, 230, k)), int(lerp(90, 70, k)), 50), 640)
    arr = to_arr(img)
    glow(arr, 1250, 640, 120, (255, 140, 60), 1.0)
    glow(arr, 1250, 640, 40, (255, 220, 160), 1.2)
    for j in range(5):
        glow(arr, 200 + j * 380, 300 + 40 * math.sin(j + t * 0.3), 180, (200, 80, 90), 0.18)
    img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 640, W, VB], fill=(40, 30, 40))
    for y in range(650, VB, 16):
        d.line([0, y, W, y], fill=(70, 46, 50), width=2)
    d.polygon([(0, 640), (0, 560), (200, 520), (420, 580), (560, 640)], fill=(14, 12, 20))
    d.rectangle([0, VB, W, H], fill=(8, 10, 16))
    a = ramp(t, 0.5, 1.0) * (1 - ramp(t, 7.0, 7.5))
    card(d, 560, 200, 1360, 330, a)
    text_c(d, (W / 2, 265), 'NOBODY KNEW WHY', F_MED, A(WHITE, a))
    a2 = ramp(t, 7.5, 8.0)
    if a2 > 0:
        card(d, 460, 200, 1460, 330, a2)
        text_c(d, (W / 2, 265), 'STRANGE, SPECTACULAR SUNSETS', F_MED, A(AMBER, a2))
    top_label(img, 'CHAPTER 6 · NOBODY KNEW WHY')
    return img

CAP18 = [(0, 4, 'At the time, almost no one connected the cold to a volcano half a world away.', ['volcano', 'half', 'world']),
         (4, 7.5, 'Climate science was too young, and news travelled too slowly.', ['too', 'young,', 'slowly.']),
         (7.5, 11.5, 'The only visible clue was in the sky: strange, spectacular sunsets that inspired artists.', ['sunsets'])]

# ---------- 19-20. ice cores ----------
def core(d, cx, top, bot, rw, off=0.0):
    for i, y in enumerate(range(top, bot, 14)):
        shade = 200 + (i % 2) * 18
        d.rectangle([cx - rw, y + off, cx + rw, y + 14 + off], fill=(shade - 40, shade - 10, shade + 25))
    d.ellipse([cx - rw, top - 24 + off, cx + rw, top + 24 + off], fill=(230, 240, 255))


CORES = ((700, 'GREENLAND'), (1220, 'ANTARCTICA'))


def c19(t):
    img, d = new()
    for i, (cx, name) in enumerate(CORES):
        off = (1 - ease(ramp(t, 0.2 + i * 0.4, 1.4 + i * 0.4))) * 900
        core(d, cx, 160, 780, 90, off)
        d.text((cx, 120 + off), name, font=F_LABEL, fill=CYAN, anchor='ms')
        a = ramp(t, 5.0, 5.4)
        if a > 0:
            d.rectangle([cx - 90, 420 + off, cx + 90, 446 + off], fill=A(AMBER, a))
    a = ramp(t, 5.0, 5.4)
    if a > 0:
        d.line([1310, 433, 1370, 433], fill=A(AMBER, a), width=4)
        d.text((1385, 433), '1815–16 · TAMBORA', font=F_LABEL, fill=A(AMBER, a), anchor='lm')
        d.text((610, 433), 'SULFATE', font=F_LABEL, fill=A(WHITE, a), anchor='rm')
    d.text((1385, 200), 'younger ↑', font=F_SMALL, fill=GREY, anchor='lm')
    d.text((1385, 760), 'older ↓', font=F_SMALL, fill=GREY, anchor='lm')
    top_label(img, 'THE EVIDENCE, IN ICE')
    return img

CAP19 = [(0, 2.5, 'Today, the evidence is frozen in the ice.', ['frozen', 'ice.']),
         (2.5, 6.5, 'Cores drilled in Greenland and in Antarctica both hold a layer of sulfate from Tambora.', ['Greenland', 'Antarctica', 'Tambora.']),
         (6.5, 10, 'Snow carried the sulfur down after 1815, and locked it away, layer by layer.', ['layer', 'by'])]


def c20(t):
    img, d = new()
    for cx, name in CORES:
        core(d, cx, 160, 780, 90)
        d.text((cx, 120), name, font=F_LABEL, fill=CYAN, anchor='ms')
        d.rectangle([cx - 90, 420, cx + 90, 446], fill=AMBER)
        a = ramp(t, 2.5, 2.9)
        if a > 0:
            d.rectangle([cx - 90, 560, cx + 90, 576], fill=A(RED, a))
    d.line([1310, 433, 1370, 433], fill=AMBER, width=4)
    d.text((1385, 433), '1815 · TAMBORA', font=F_LABEL, fill=AMBER, anchor='lm')
    a = ramp(t, 2.5, 2.9)
    if a > 0:
        d.line([1310, 568, 1370, 568], fill=A(RED, a), width=4)
        d.text((1385, 568), '≈1809 · ???', font=F_LABEL, fill=A(RED, a), anchor='lm')
    a2 = ramp(t, 6.0, 6.4)
    if a2 > 0:
        card(d, 90, 220, 560, 520, a2)
        d.text((130, 280), 'TROPICAL', font=F_LABEL, fill=A(WHITE, a2), anchor='lm')
        d.text((130, 340), 'eruption', font=F_SMALL, fill=A(GREY, a2), anchor='lm')
        d.text((130, 420), '≈ ½ TAMBORA', font=F_LABEL, fill=A(AMBER, a2), anchor='lm')
        d.text((130, 470), 'in size', font=F_SMALL, fill=A(GREY, a2), anchor='lm')
    a3 = ramp(t, 10.5, 11.0)
    if a3 > 0:
        d.rectangle([0, 0, W, VB], fill=(7, 11, 20, int(200 * a3)))
        text_c(d, (W / 2, 330), '1810s', F_BIG, A(WHITE, a3))
        text_c(d, (W / 2, 520), 'COLDEST DECADE IN 500 YEARS', F_MED, A(AMBER, a3))
    top_label(img, 'CHAPTER 7 · THE OTHER VOLCANO')
    return img

CAP20 = [(0, 2.5, 'But the ice holds a second mystery.', ['second', 'mystery.']),
         (2.5, 6, 'About six years before Tambora, there is another sulfur spike, in both Greenland and Antarctica.', ['six', 'years', 'both']),
         (6, 10.5, 'Its pattern points to a big eruption in the tropics, roughly half the size of Tambora.', ['tropics,', 'half']),
         (10.5, 15, 'Together, the two eruptions helped make the 1810s the coldest decade in five hundred years.', ['1810s', 'coldest', 'five', 'hundred'])]

# ---------- 21. clues from Bogotá and Lima ----------
CAM21 = Cam(-72, -3, 30)


def c21(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM21, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    ex0, ey = CAM21.xy(-100, 0)
    ex1, _ = CAM21.xy(-40, 0)
    for x in range(int(ex0), int(ex1), 30):
        d.line([x, ey, x + 16, ey], fill=A(CYAN, 0.7), width=3)
    d.text((ex0 + 40, ey - 14), 'EQUATOR', font=F_SMALL, fill=CYAN, anchor='ls')
    bx, by = CAM21.xy(*BOGOTA)
    lx, ly = CAM21.xy(*LIMA)
    pin(d, bx, by, 1.5, t, 'BOGOTÁ', AMBER, 'r', 'Francisco José de Caldas')
    pin(d, lx, ly, 9.0, t, 'LIMA', AMBER, 'r', 'José Hipólito Unanue')
    a = ramp(t, 4.0, 4.4)
    if a > 0:
        sx, sy = 1560, 300
        k = ease(ramp(t, 6.0, 8.0))
        col = (int(lerp(255, 215, k)), int(lerp(200, 220, k)), int(lerp(90, 230, k)))
        arr = to_arr(img)
        glow(arr, sx, sy, 90, tuple(c * 0.5 for c in col), a * (1 - 0.5 * k))
        img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse([sx - 60, sy - 60, sx + 60, sy + 60], fill=A(col, a))
        d.rectangle([sx - 200, sy - 30, sx + 200, sy + 30], fill=(160, 165, 175, int(90 * a * k)))
        card(d, sx - 230, sy + 100, sx + 230, sy + 200, a)
        text_c(d, (sx, sy + 150), '11 DECEMBER 1808', F_LABEL, A(WHITE, a))
        if k > 0.5:
            d.text((sx, sy - 90), 'sun “the colour of silver”', font=F_SMALL, fill=A(WHITE, a), anchor='ms')
    a2 = ramp(t, 12.5, 13.0)
    if a2 > 0:
        card(d, 1140, 580, 1880, 720, a2)
        text_c(d, (1510, 625), 'BOTH SIDES OF THE EQUATOR', F_LABEL, A(CYAN, a2))
        text_c(d, (1510, 680), '→ eruption ≈ 4 Dec 1808, ± 2 weeks', F_LABEL, A(AMBER, a2))
    top_label(img, 'CLUES FROM SOUTH AMERICA')
    return img

CAP21 = [(0, 3.5, 'In 2014, researchers found eyewitness clues in old writings from South America.', ['2014,', 'eyewitness']),
         (3.5, 6.5, 'In Bogotá, astronomer Francisco José de Caldas described a strange haze…', ['Bogotá,', 'Caldas']),
         (6.5, 9, '…from December 11th, 1808, that dimmed the sun and turned it the colour of silver.', ['December', '11th,', 'silver.']),
         (9, 12, 'In Lima, the physician José Hipólito Unanue recorded glowing twilights at the same time.', ['Lima,', 'Unanue', 'twilights']),
         (12, 14, 'Seen on both sides of the equator, these accounts…', ['both', 'sides']),
         (14, 16, '…date the eruption to within about two weeks of December 4th, 1808.', ['two', 'weeks', 'December', '4th,'])]

# ---------- 22. still missing ----------
GC22, GR22 = (960, 480), 320
rng22 = np.random.default_rng(22)
QS = [(rng22.uniform(-180, 180), rng22.uniform(-18, 18)) for _ in range(16)]


def c22(t):
    img, d = new()
    draw_stars(d, t, 0.6)
    arr = to_arr(img)
    glow(arr, GC22[0], GC22[1], GR22 * 1.05, (60, 120, 220), 0.4)
    img = to_img(arr)
    lon0 = (t * 14) % 360 - 180
    globe(img, lon0, 10, GC22, GR22)
    d = ImageDraw.Draw(img, 'RGBA')
    for lo, la in QS:
        x, y, z = gpt(lo, la, lon0, 10, GC22, GR22)
        if z > 0.2:
            d.text((x, y), '?', font=F_LABEL, fill=A(RED, min(1, (z - 0.2) * 3) * ramp(t, 0.3, 0.8)), anchor='mm')
    a = ramp(t, 3.0, 3.4)
    if a > 0:
        card(d, 1330, 220, 1850, 380, a)
        d.text((1360, 270), '1831 ✓ SOLVED', font=F_LABEL, fill=A(CYAN, a), anchor='lm')
        d.text((1360, 330), 'Zavaritskii, Kuril Islands', font=F_SMALL, fill=A(WHITE, a), anchor='lm')
    a2 = ramp(t, 8.0, 8.4)
    if a2 > 0:
        card(d, 1330, 440, 1850, 600, a2)
        d.text((1360, 490), '1808 · STILL MISSING', font=F_LABEL, fill=A(RED, a2), anchor='lm')
        d.text((1360, 550), 'no volcano identified', font=F_SMALL, fill=A(WHITE, a2), anchor='lm')
    top_label(img, 'A VOLCANO NO ONE HAS FOUND')
    return img

CAP22 = [(0, 3, 'Ice can solve these mysteries.', ['solve']),
         (3, 8, 'In 2024, ash in Greenland ice traced an unknown eruption from 1831 to Zavaritskii, in the Kuril Islands.', ['1831', 'Zavaritskii,', 'Kuril']),
         (8, 12, 'But the volcano of 1808 has never been identified.', ['1808', 'never'])]

# ---------- 23. Tambora today + outro ----------
CAM23 = Cam(118.0, -8.4, 150, cy=480)


def c23(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM23, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = CAM23.xy(*TAMBORA)
    r = 100 / 111.0 * CAM23.s * ease(ramp(t, 3.0, 5.0))
    if r > 1:
        d.ellipse([x - r, y - r, x + r, y + r], outline=A(CYAN, 0.8), width=4, fill=A(CYAN, 0.06))
    pin(d, x, y, 0.3, t, 'TAMBORA', AMBER, 'r', 'still active')
    a = ramp(t, 4.5, 5.0) * (1 - ramp(t, 9.5, 10.0))
    if a > 0:
        card(d, 1300, 160, 1840, 320, a)
        text_c(d, (1570, 220), '1,000,000+', F_MED, A(WHITE, a))
        text_c(d, (1570, 285), 'people live within 100 km', F_SMALL, A(GREY, a))
    a3 = ramp(t, 17.0, 17.5)
    if a3 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a3)))
        text_c(d, (W / 2, 380), 'FOLLOW', F_HUGE, A(WHITE, a3))
        text_c(d, (W / 2, 500), 'for more unexplained history', F_MED, A(AMBER, a3))
    top_label(img, 'TAMBORA TODAY', 1 - a3)
    return img

CAP23 = [(0, 4.5, 'Tambora is still an active volcano.', ['active']),
         (4.5, 9.5, 'Today, more than a million people live within a hundred kilometres of it.', ['million', 'hundred', 'kilometres']),
         (9.5, 12.5, 'One mountain, one missing summer…', ['missing', 'summer…']),
         (12.5, 17, '…and somewhere in the tropics, another volcano still waiting to be found.', ['tropics,', 'waiting'])]

SCENES = [
    ('c01', c01, 15.0, CAP01), ('c02', c02, 5.5, CAP02), ('c03', c03, 12.5, CAP03), ('c04', c04, 14.0, CAP04),
    ('c05', c05, 12.0, CAP05), ('c06', c06, 15.0, CAP06), ('c07', c07, 15.0, CAP07), ('c08', c08, 8.0, CAP08),
    ('c09', c09, 14.5, CAP09), ('c10', c10, 18.0, CAP10), ('c11', c11, 17.5, CAP11), ('c12', c12, 12.5, CAP12),
    ('c13', c13, 17.0, CAP13), ('c14', c14, 10.0, CAP14), ('c15', c15, 15.5, CAP15), ('c16', c16, 10.5, CAP16),
    ('c17', c17, 13.0, CAP17), ('c18', c18, 13.0, CAP18), ('c19', c19, 11.5, CAP19), ('c20', c20, 17.0, CAP20),
    ('c21', c21, 22.0, CAP21), ('c22', c22, 13.5, CAP22), ('c23', c23, 19.5, CAP23),
]

SPOKEN = {
    'In June 1816, snow fell on the green fields of New England.': 'In June, eighteen sixteen, snow fell on the green fields of New England.',
    'In Vermont, 1816 is still remembered as "Eighteen hundred and froze to death."':
        'In Vermont, eighteen sixteen is still remembered as: eighteen hundred, and froze to death.',
    'In Europe, some places saw as many as 130 days of rain between April and September.':
        'In Europe, some places saw as many as a hundred and thirty days of rain, between April and September.',
    'On April 5th, 1815, the volcano woke with a series of huge explosions.':
        'On April the fifth, eighteen fifteen, the volcano woke, with a series of huge explosions.',
    'Troops marched out from Yogyakarta, believing a nearby garrison was under attack.':
        'Troops marched out from Yogyakarta, believing a nearby garrison was under attack.',
    'Then, on the evening of April 10th, the mountain blew itself apart.':
        'Then, on the evening of April the tenth, the mountain blew itself apart.',
    'The blasts were heard as far away as Trumon, in Sumatra…': 'The blasts were heard as far away as Troomon, in Sumatra,',
    '…about two thousand six hundred kilometres from the volcano.': 'about two thousand six hundred kilometres from the volcano.',
    'Today it stands about 2,851 metres high, roughly fourteen hundred metres lower.':
        'Today it stands about two thousand, eight hundred and fifty metres high, roughly fourteen hundred metres lower.',
    'Counting the hunger and disease that followed, estimates run from 71,000 to 121,000.':
        'Counting the hunger and disease that followed, estimates of the total run from seventy-one thousand, to a hundred and twenty-one thousand.',
    'The cooling lasted two to three years, and hit hardest in 1816.':
        'The cooling lasted two to three years, and hit hardest in eighteen sixteen.',
    'In 1816, frosts ravaged the New England growing season.': 'In eighteen sixteen, frosts ravaged the New England growing season.',
    'One idea links this to an invention of 1817: Karl Drais’s running machine, an early bicycle.':
        "One idea links this to an invention of eighteen seventeen: Karl Dryce's running machine, an early bicycle.",
    'Snow carried the sulfur down after 1815, and locked it away, layer by layer.':
        'Snow carried the sulfur down after eighteen fifteen, and locked it away, layer by layer.',
    'Together, the two eruptions helped make the 1810s the coldest decade in five hundred years.':
        'Together, the two eruptions helped make the eighteen-tens the coldest decade in five hundred years.',
    'In 2014, researchers found eyewitness clues in old writings from South America.':
        'In twenty fourteen, researchers found eyewitness clues in old writings from South America.',
    'In Bogotá, astronomer Francisco José de Caldas described a strange haze…':
        'In Bogota, astronomer Francisco Hosay de Caldas described a strange haze,',
    '…from December 11th, 1808, that dimmed the sun and turned it the colour of silver.':
        'from December the eleventh, eighteen-oh-eight, that dimmed the sun, and turned it the colour of silver.',
    'In Lima, the physician José Hipólito Unanue recorded glowing twilights at the same time.':
        'In Lima, the physician Hosay Ipolito Oonahnway recorded glowing twilights, at the same time.',
    'Seen on both sides of the equator, these accounts…': 'Seen on both sides of the equator, these accounts',
    '…date the eruption to within about two weeks of December 4th, 1808.':
        'date the eruption to within about two weeks of December the fourth, eighteen-oh-eight.',
    '…to a hundred and fifty cubic kilometres.': 'to a hundred and fifty cubic kilometres.',
    '…and somewhere in the tropics, another volcano still waiting to be found.': 'and somewhere in the tropics, another volcano, still waiting to be found.',
    '…in June, July and August.': 'in June, July and August.',
    'Frost came back in July… and again in August.': 'Frost came back in July... and again in August.',
    'Estimates of the rock and ash it threw out range from about a hundred…': 'Estimates of the rock and ash it threw out range from about a hundred,',
    'In 2024, ash in Greenland ice traced an unknown eruption from 1831 to Zavaritskii, in the Kuril Islands.':
        'In twenty twenty-four, ash in Greenland ice traced an unknown eruption from eighteen thirty-one, to Zavaritski, in the Kuril Islands.',
    'But the volcano of 1808 has never been identified.': 'But the volcano of eighteen-oh-eight has never been identified.',
}


def SFX(tr, G):
    tr.wind([(0, 1.0), (G('c02', 0), 0.6), (G('c03', 0), 0.8), (G('c05', 0), 0.4), (G('c06', 0), 0.3),
             (G('c09', 0), 0.6), (G('c11', 0), 0.5), (G('c12', 0), 0.4), (G('c14', 0), 0.8), (G('c16', 0), 0.5),
             (G('c18', 0), 0.6), (G('c19', 0), 0.8), (G('c21', 0), 0.4), (G('c22', 0), 0.6), (G('c23', 0), 0.7),
             (G('c23', 19.0), 0.7), (G('c23', 19.5), 0.0)])
    # rain over Europe and Lake Geneva: soft hiss
    for sc, t0, t1, amp in (('c04', 0, 13.8, 0.05), ('c15', 0, 15.3, 0.03), ('c16', 0, 10.3, 0.07)):
        a, b = G(sc, t0), G(sc, t1)
        n = tr.i(b) - tr.i(a)
        x = tr.norm(tr.bp(tr.rng.standard_normal(n), 1500, 7000))
        env = np.minimum(np.linspace(0, 4, n), 1) * np.minimum(np.linspace(4, 0, n), 1)
        tr.add(a, x * amp * env)
        tr.snaps(a, b, int((b - a) * 6), amp * 0.8)
    tr.whoosh(G('c05', 0.6), G('c05', 5.0), 0.10, 300, 1400)
    for i in range(6):
        tr.boom(G('c06', 0.5 + i * 0.8), 0.35 - i * 0.04, 2.0)
    tr.boom(G('c07', 0.6), 0.95, 4.0)
    tr.rumble(G('c07', 0.4), G('c07', 13.0), 0.35)
    for i in range(4):
        tr.boom(G('c08', 0.3 + i * 1.1), 0.25 - i * 0.04, 2.5)
    tr.rumble(G('c09', 0.0), G('c09', 7.5), 0.2)
    tr.waves(G('c09', 7.5), G('c09', 14.3), 0.14)
    tr.rumble(G('c10', 0.8), G('c10', 3.2), 0.3)
    tr.snaps(G('c10', 1.0), G('c10', 3.0), 40, 0.14)
    tr.whoosh(G('c12', 4.0), G('c12', 11.0), 0.06, 200, 900)
    tr.whoosh(G('c19', 0.2), G('c19', 1.8), 0.12, 300, 1500)
    tr.waves(G('c18', 0.0), G('c18', 12.8), 0.10)
