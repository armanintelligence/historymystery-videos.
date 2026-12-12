"""Long video: The Mary Celeste, the full story (1920x1080). Build with HM_FORMAT=long.
Visuals: a drawn empty brigantine at dusk, the 1861 painting of the ship (as 'Amazon', cropped to bow, sails and sea),
maps, a deck plan, hold cross-sections, a chronometer, satellite images (NASA, ESA), timelines and text.
No people, no figures, no animals or birds: the ten aboard are only ever a number or a dot."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

assert W == 1920, 'build with HM_FORMAT=long'
VB = 830
HERE_EP = os.path.dirname(os.path.abspath(__file__))
PH_S = os.path.join(HERE_EP, '..', '..', 'photos', '2026-12-10-mary-celeste')
PH_L = os.path.join(HERE_EP, '..', '..', 'photos', '2026-12-13-mary-celeste-long')
PHOTO_SHIP = os.path.join(PH_S, 'amazon-1861-bow.jpg')
PHOTO_AZORES = os.path.join(PH_S, 'azores-satellite.jpg')
PHOTO_CHRONO = os.path.join(PH_L, 'chronometer.jpg')
PHOTO_GONAVE = os.path.join(PH_L, 'gulf-gonave.jpg')
PHOTO_STRAIT = os.path.join(PH_L, 'strait-gibraltar.jpg')

RED = (255, 90, 70)
GREEN = (120, 220, 140)
SAIL = (204, 194, 172)
SAIL_D = (160, 150, 132)
HULL = (30, 26, 25)
NY = (-74.0, 40.7)
GENOA = (8.93, 44.41)
GIB = (-5.35, 36.14)
SMARIA = (-25.1, 36.97)
FOUND = (-17.25, 38.33)   # position recorded by the Dei Gratia, 38°20'N 17°15'W
SPENCER = (-64.72, 45.35)
CAPE_BRETON = (-60.6, 46.3)
F_TITLE = font('InterDisplay-Black.otf', 130)
F_SUB = font('InterDisplay-Bold.otf', 48)


# ---------- shared helpers ----------
def new(bg=BG):
    img = Image.new('RGB', (W, H), bg)
    return img, ImageDraw.Draw(img, 'RGBA')


def A(c, a):
    return tuple(c[:3]) + (int(255 * max(0, min(1, a))),)


def card(d, x0, y0, x1, y1, a=1.0):
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(0, 0, 0, int(175 * a)))


def fit_font(d, s, maxw, start=130, name='InterDisplay-Black.otf'):
    size = start
    while size > 36:
        f = font(name, size)
        if d.textlength(s, font=f) <= maxw:
            return f
        size -= 6
    return font(name, 36)


def shadow_text(d, xy, s, f, fill, a=1.0, anchor='mm'):
    if a <= 0:
        return
    x, y = xy
    for dx, dy in ((4, 4), (-2, 3), (3, -2)):
        d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, int(200 * a)), anchor=anchor)
    d.text((x, y), s, font=f, fill=A(fill, a), anchor=anchor)


def pop(t, t0, size, dur=0.25, name='InterDisplay-Black.otf'):
    sc = 1 + 0.35 * (1 - ease(ramp(t, t0, t0 + dur)))
    return font(name, int(size * sc))


def tick(d, x, y, ok, a=1.0, sz=24):
    if ok:
        d.line([(x - sz, y), (x - sz * 0.3, y + sz * 0.7), (x + sz, y - sz * 0.8)], fill=A(GREEN, a), width=8)
    else:
        d.line([(x - sz, y - sz), (x + sz, y + sz)], fill=A(RED, a), width=8)
        d.line([(x - sz, y + sz), (x + sz, y - sz)], fill=A(RED, a), width=8)


def pulse_ring(d, x, y, t, a=1.0, r0=26, r1=60, col=AMBER):
    q = (t % 0.9) / 0.9
    r = r0 + (r1 - r0) * q
    d.ellipse([x - r, y - r, x + r, y + r], outline=A(col, a * (1 - q)), width=6)
    d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=A(col, a))


# ---------- sky, sea and fog ----------
def dusk_sky(img, t, ymax, moon=(1500, 230)):
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(0, ymax, 6):
        k = y / ymax
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(7, 58, k ** 1.6)), int(lerp(11, 70, k ** 1.6)), int(lerp(20, 86, k ** 1.6))))
    draw_stars(d, t, 0.45, ymax=int(ymax * 0.6))
    if moon:
        arr = to_arr(img)
        glow(arr, *moon, 110, (110, 140, 180), 0.45)
        glow(arr, *moon, 30, (230, 235, 245), 1.6)
        img = to_img(arr)
    return img


def sea(img, t, y0, ybot=H):
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(0, ybot - y0, 6):
        k = min(i / 300, 1)
        d.rectangle([0, y0 + i, W, y0 + i + 6], fill=(int(lerp(40, 10, k)), int(lerp(54, 20, k)), int(lerp(72, 36, k))))
    for j in range(14):
        yy = y0 + 8 + (j ** 1.5) * 7
        if yy > ybot:
            break
        amp, ph = 3 + j * 0.9, t * (1.2 + 0.08 * j) + j * 1.7
        pts = [(x, yy + amp * math.sin(x / (70 + 9 * j) + ph)) for x in range(-20, W + 40, 24)]
        d.line(pts, fill=(150, 175, 200, 40 + 4 * j), width=2 + j // 5)


def front_water(img, t, wl):
    d = ImageDraw.Draw(img, 'RGBA')
    pts = [(x, wl + 6 * math.sin(x / 70 + t * 2.2) + 4 * math.sin(x / 31 - t * 3.1)) for x in range(-20, W + 40, 16)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=(30, 43, 60))
    d.line(pts, fill=(190, 210, 230, 120), width=3)


def fog(img, t, y0, y1, a=1.0):
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(7):
        y = lerp(y0, y1, i / 6)
        x = ((t * (30 + 9 * i) + i * 380) % (W + 1200)) - 600
        d.ellipse([x - 700, y - 46, x + 700, y + 46], fill=(170, 185, 200, int(20 * a)))


# ---------- the brigantine, side view, bow to the right ----------
def ship(img, cx, wl, s, roll=0.0, t=0.0, torn=1.0, light=1.0):
    d = ImageDraw.Draw(img, 'RGBA')
    ca, sa = math.cos(math.radians(roll)), math.sin(math.radians(roll))

    def P(x, y):
        return (cx + s * (x * ca - y * sa), wl + s * (x * sa + y * ca))

    def poly(pts, fill):
        d.polygon([P(*p) for p in pts], fill=fill)

    def line(pts, fill, w):
        d.line([P(*p) for p in pts], fill=fill, width=max(1, int(w * s)))

    sc = lambda c, k=light: tuple(int(v * k) for v in c)
    rig = sc((70, 64, 58)) + (200,)
    line([(150, -640), (560, -150)], rig, 2)
    line([(-110, -660), (150, -560)], rig, 2)
    line([(-110, -660), (-330, -80)], rig, 2)
    line([(150, -640), (40, -75)], rig, 2)
    line([(150, -70), (150, -645)], sc((90, 72, 54)), 8)
    line([(-110, -70), (-110, -665)], sc((90, 72, 54)), 8)
    line([(350, -85), (570, -152)], sc((90, 72, 54)), 7)
    poly([(-110, -555), (-385, -615), (-420, -135), (-110, -125)], sc(SAIL_D))
    for u in (0.25, 0.5, 0.75):
        line([(lerp(-110, -385, u), lerp(-555, -615, u)), (lerp(-110, -420, u), lerp(-125, -135, u))], sc((140, 130, 114)), 2)
    line([(-110, -555), (-390, -618)], sc((90, 72, 54)), 5)
    line([(-110, -125), (-430, -132)], sc((90, 72, 54)), 5)
    poly([(150, -560), (555, -150), (360, -100)], sc(SAIL))
    poly([(150, -470), (470, -126), (300, -92)], sc(SAIL_D))
    flap = math.sin(t * 7) * 18 * torn
    poly([(5, -330), (295, -330), (310, -130), (210, -165 + flap * 0.4), (130, -128),
          (60, -170 - flap * 0.3), (-10, -130)], sc(SAIL))
    if torn > 0:
        poly([(310, -130), (350 + flap, -95 + flap * 0.5), (270, -150)], sc(SAIL_D))
    poly([(32, -462), (268, -462), (288, -340), (12, -340)], sc(SAIL))
    for y, hw in ((-330, 150), (-462, 122), (-578, 98)):
        line([(150 - hw, y), (150 + hw, y)], sc((90, 72, 54)), 6)
    if torn < 0.5:
        poly([(55, -578), (245, -578), (262, -472), (38, -472)], sc(SAIL))
    else:
        for i, x0 in enumerate((-80, -30, 30, 75)):
            L = 60 + 25 * (i % 2)
            sw_ = 10 * math.sin(t * 5 + i)
            poly([(150 + x0 - 12, -578), (150 + x0 + 12, -578), (150 + x0 + sw_ + 4, -578 + L), (150 + x0 + sw_ - 6, -578 + L - 10)], sc(SAIL_D))
    hull = [(-335, -78), (-300, 25), (-200, 38), (200, 38), (300, 12), (362, -88), (250, -80), (0, -72), (-200, -74)]
    poly(hull, sc(HULL))
    line([(-335, -78), (-200, -74), (0, -72), (250, -80), (362, -88)], sc((96, 84, 70)), 6)
    line([(-335, -96), (-200, -90), (0, -88), (250, -96), (356, -104)], sc((70, 60, 50)), 4)
    for x in range(-320, 350, 40):
        line([(x, -90 - (8 if x > 240 else 0)), (x, -74 - (6 if x > 240 else 0))], sc((70, 60, 50)), 3)
    return img


def ghost_ship_scene(t, s, cx=1250, wl=760, moon=(1650, 230), torn=1.0):
    img = dusk_sky(Image.new('RGB', (W, H), BG), t, wl - 20, moon)
    sea(img, t, wl - 40)
    fog(img, t, wl - 380, wl - 60, 1.0)
    roll = 3.0 * math.sin(t * 1.25)
    bob = 6 * math.sin(t * 1.25 + 0.8)
    img = ship(img, cx, wl + bob, s, roll, t, torn=torn, light=0.95)
    front_water(img, t, wl + 6)
    fog(img, t * 1.3 + 7, wl - 180, wl + 40, 1.4)
    return img


# ---------- maps ----------
AZ = [(-25.1, 36.97, 0.10), (-25.5, 37.78, 0.22), (-27.2, 38.71, 0.14), (-28.0, 39.05, 0.06), (-28.05, 38.65, 0.16),
      (-28.35, 38.46, 0.16), (-28.7, 38.58, 0.09), (-31.2, 39.44, 0.08), (-31.1, 39.70, 0.04)]


def azores(d, cam):
    for lo, la, r in AZ:
        x, y = map(float, cam.xy(lo, la))
        rx = max(4, r * cam.s * cam.c * (2.2 if r > 0.13 else 1.2))
        ry = max(4, r * cam.s * 0.7)
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=LAND, outline=COAST, width=2)


def P(cam, ll):
    return tuple(map(float, cam.xy(*ll)))


def city(d, cam, ll, name, side='r', col=WHITE, a=1.0):
    x, y = P(cam, ll)
    d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=A(col, a))
    off = {'r': ((x + 20, y), 'lm'), 'l': ((x - 20, y), 'rm'), 'b': ((x, y + 36), 'mm'), 't': ((x, y - 36), 'mm')}[side]
    d.text(off[0], name, font=F_LABEL, fill=A(col, a), anchor=off[1])


def path_pts(cam, lls, upto=1.0):
    pts = [P(cam, ll) for ll in lls]
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = sum(seg) * upto
    out = [pts[0]]
    for i, sl in enumerate(seg):
        if L >= sl:
            out.append(pts[i + 1]); L -= sl
        else:
            q = L / sl if sl else 0
            out.append((lerp(pts[i][0], pts[i + 1][0], q), lerp(pts[i][1], pts[i + 1][1], q)))
            break
    return out


def dashed(d, pts, fill, w=4, on=20, off=14):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.dist((x0, y0), (x1, y1))
        p = 0
        while p < L:
            q = min(p + on, L)
            d.line([lerp(x0, x1, p / L), lerp(y0, y1, p / L), lerp(x0, x1, q / L), lerp(y0, y1, q / L)], fill=fill, width=w)
            p += on + off


ROUTE = [NY, (-60, 39.6), (-45, 38.4), (-32, 37.3), SMARIA, (-15, 36.4), (-9.5, 36.1), GIB, (0, 37.2), (5, 40.5), GENOA]


# ---------- deck plan (top-down, bow to the right) ----------
def hull_plan(cx, cy, hl, hw):
    top, bot = [], []
    for i in range(25):
        u = i / 24
        x = lerp(cx - hl, cx + hl, u)
        w = hw * (math.sin(min((1 - u) / 0.45, 1) * math.pi / 2) ** 0.8) * (1 - 0.18 * max(0, (0.25 - u) / 0.25))
        top.append((x, cy - w)); bot.append((x, cy + w))
    return top + bot[::-1]


def deck_plan(d, t, cx=960, cy=470, z=1.0, hatches_open=0.0):
    hp = hull_plan(cx, cy, 520 * z, 170 * z)
    d.polygon(hp, fill=(96, 74, 52))
    for i in range(-7, 8):
        y = cy + i * 21 * z
        d.line([cx - 470 * z, y, cx + 420 * z, y], fill=(84, 64, 44), width=2)
    d.line(hp + [hp[0]], fill=(150, 120, 86), width=6)
    for mx in (cx - 120 * z, cx + 160 * z):
        d.ellipse([mx - 15, cy - 15, mx + 15, cy + 15], fill=(60, 46, 34))
    d.rectangle([cx + 240 * z, cy - 40 * z, cx + 310 * z, cy + 40 * z], fill=(64, 50, 36))     # fore hatch
    d.rectangle([cx - 20 * z, cy - 55 * z, cx + 90 * z, cy + 55 * z], fill=(64, 50, 36))       # main hatch
    d.rectangle([cx - 420 * z, cy - 80 * z, cx - 250 * z, cy + 80 * z], fill=(70, 56, 42))     # cabin
    d.text((cx - 335 * z, cy), 'CABIN', font=F_SMALL, fill=(170, 150, 120), anchor='mm')
    if hatches_open > 0:
        for hx, hy in ((cx + 275 * z, cy), (cx - 450 * z, cy)):
            a = hatches_open
            d.rectangle([hx - 30, hy - 30, hx + 30, hy + 30], fill=(12, 10, 10, int(255 * a)))
            d.rectangle([hx - 30, hy + 60, hx + 30, hy + 110], fill=(110, 86, 60, int(255 * a)))
            d.rectangle([hx - 34, hy - 34, hx + 34, hy + 34], outline=A(CYAN, a), width=4)


def boat_outline(cx, cy, hl, hw):
    pts = []
    for i in range(17):
        u = i / 16
        x = lerp(cx - hl, cx + hl, u)
        w = hw * math.sin(math.pi * (0.15 + 0.85 * u)) ** 0.6
        pts.append((x, cy - w))
    return pts + [(x, 2 * cy - y) for x, y in pts[::-1]]


# ---------- hold cross-section ----------
def section(img, t, level=0.0, cx=960, deck_y=300, pump_apart=0.0, show_rod=True, flame=0.0, hatch_up=0.0, dust=0.0):
    d = ImageDraw.Draw(img, 'RGBA')
    sl = deck_y + 230
    d.rectangle([0, sl, W, VB + 40], fill=(16, 32, 52))
    pts = [(x, sl + 6 * math.sin(x / 60 + t * 2)) for x in range(0, W + 20, 20)]
    d.line(pts, fill=(110, 160, 200, 160), width=3)
    outer, inner = [], []
    for i in range(25):
        a = math.pi * i / 24
        outer.append((cx - 340 * math.cos(a), deck_y + 500 * math.sin(a) ** 0.7))
        inner.append((cx - 310 * math.cos(a), deck_y + 18 + 462 * math.sin(a) ** 0.7))
    d.polygon(outer, fill=(70, 52, 36))
    d.polygon(inner, fill=(16, 14, 14))
    bottom = deck_y + 18 + 462
    for r in range(5):
        y = bottom - 40 - r * 72
        for c in range(-5, 6):
            x = cx + c * 66 + (33 if r % 2 else 0)
            v = (x - cx) / 310
            if abs(v) > 0.9:
                continue
            ylim = deck_y + 18 + 462 * (1 - v * v) ** 0.35
            if y + 31 > ylim - 6 or y - 31 < deck_y + 40:
                continue
            d.ellipse([x - 31, y - 31, x + 31, y + 31], fill=(120, 80, 44), outline=(70, 46, 26), width=4)
            d.ellipse([x - 18, y - 18, x + 18, y + 18], outline=(96, 62, 34), width=3)
    if level > 0:
        wy = bottom - level
        wpts = [(x, wy + 6 * math.sin(x / 40 + t * 3)) for x in range(int(cx - 320), int(cx + 321), 10)]
        mask = Image.new('L', (W, H), 0)
        ImageDraw.Draw(mask).polygon(inner, fill=255)
        wl = Image.new('L', (W, H), 0)
        ImageDraw.Draw(wl).polygon(wpts + [(cx + 320, H), (cx - 320, H)], fill=150)
        m = Image.fromarray(np.minimum(np.asarray(mask), np.asarray(wl)))
        img.paste(Image.new('RGB', (W, H), (40, 120, 190)), (0, 0), m)
        d = ImageDraw.Draw(img, 'RGBA')
        d.line(wpts, fill=(150, 210, 255, 200), width=3)
    if flame > 0:
        # a fast wave of flame sweeping through the hold, cool air behind it
        fx = lerp(cx - 300, cx + 300, flame)
        mask = Image.new('L', (W, H), 0)
        ImageDraw.Draw(mask).polygon(inner, fill=255)
        fl = Image.new('L', (W, H), 0)
        fd = ImageDraw.Draw(fl)
        for k in range(14):
            w_ = 60 - k * 4
            fd.rectangle([fx - w_, deck_y + 20, fx + w_ * 0.6, bottom], fill=min(255, 40 + k * 15))
        m = Image.fromarray(np.minimum(np.asarray(mask), np.asarray(fl)))
        img.paste(Image.new('RGB', (W, H), (255, 140, 50)), (0, 0), m)
        d = ImageDraw.Draw(img, 'RGBA')
        for k in range(10):
            yy = deck_y + 40 + k * 44
            d.line([fx - 20, yy, fx + 40 + 25 * math.sin(t * 20 + k), yy - 10], fill=(255, 220, 120, 200), width=4)
    if dust > 0:
        rng = np.random.default_rng(5)
        for i in range(int(160 * dust)):
            x = cx + rng.uniform(-280, 280)
            y = bottom - rng.uniform(5, 60) + 4 * math.sin(t * 2 + i)
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(40, 40, 44, 230))
    d.rectangle([cx - 340, deck_y - 10, cx + 340, deck_y + 18], fill=(110, 84, 58))
    # hatch covers: lifted when hatch_up > 0
    for hx in (cx - 200, cx + 200):
        lift = hatch_up * (140 + (30 if hx > cx else 0))
        rot = hatch_up * (25 if hx > cx else -25)
        hw = 50
        c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts = [(-hw, -10), (hw, -10), (hw, 6), (-hw, 6)]
        d.polygon([(hx + px * c - py * s_, deck_y - 14 - lift + px * s_ + py * c) for px, py in pts], fill=(130, 100, 70))
    for i, x in enumerate((cx - 100, cx + 100)):
        if i == 1 and pump_apart > 0:
            dx = pump_apart * 60
            d.rectangle([x - 16, deck_y - 100, x + 16, deck_y - 10], fill=(80, 70, 66))
            d.rectangle([x - 8 + dx, deck_y - 150 - 40 * pump_apart, x + 8 + dx, deck_y - 60 - 40 * pump_apart], fill=(150, 140, 130))
            d.line([x - 60 - dx, deck_y - 120 - 30 * pump_apart, x + 40 - dx, deck_y - 160 - 50 * pump_apart], fill=(150, 120, 90), width=8)
        else:
            d.rectangle([x - 16, deck_y - 100, x + 16, deck_y - 10], fill=(80, 70, 66))
            d.rectangle([x - 8, deck_y - 130, x + 8, deck_y - 100], fill=(150, 140, 130))
            d.line([x - 70, deck_y - 140, x + 10, deck_y - 120], fill=(150, 120, 90), width=8)
    if show_rod:
        d.line([cx + 160, deck_y - 18, cx + 280, deck_y - 24], fill=(200, 190, 170), width=6)
    return img, bottom


def chronometer_icon(d, cx, cy, r, t, a=1.0):
    d.ellipse([cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18], fill=A((150, 120, 70), a))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=A((236, 230, 214), a))
    for i in range(12):
        ang = math.pi * 2 * i / 12
        d.line([cx + r * 0.82 * math.sin(ang), cy - r * 0.82 * math.cos(ang), cx + r * 0.95 * math.sin(ang), cy - r * 0.95 * math.cos(ang)],
               fill=A((40, 34, 30), a), width=5)
    hm, hh = t * 4.5, t * 0.6
    d.line([cx, cy, cx + r * 0.78 * math.sin(hm), cy - r * 0.78 * math.cos(hm)], fill=A((30, 26, 24), a), width=6)
    d.line([cx, cy, cx + r * 0.5 * math.sin(hh), cy - r * 0.5 * math.cos(hh)], fill=A((30, 26, 24), a), width=9)


def ship_marker(d, x, y, col, a=1.0):
    d.polygon([(x - 34, y - 10), (x + 40, y - 10), (x + 24, y + 14), (x - 26, y + 14)], fill=A(col, a))
    d.line([x, y - 10, x, y - 64], fill=A(col, a), width=4)
    d.polygon([(x + 3, y - 60), (x + 3, y - 18), (x + 34, y - 22)], fill=A(col, a * 0.8))


def photo_xy(path, t, dur, zoom, pan, top, bottom, fx, fy):
    src = load_photo(path)
    sw, sh = src.size
    bw, bh = W, bottom - top
    k = ease(t / dur)
    z = lerp(zoom[0], zoom[1], k)
    s = max(bw / sw, bh / sh) * z
    cw, ch = bw / s, bh / s
    px, py = lerp(pan[0], pan[2], k), lerp(pan[1], pan[3], k)
    x0 = min(max(px * sw - cw / 2, 0), sw - cw)
    y0 = min(max(py * sh - ch / 2, 0), sh - ch)
    return (fx * sw - x0) * s, top + (fy * sh - y0) * s


def credit(d, s):
    d.text((W - 30, VB + 6), s, font=F_SMALL, fill=A(GREY, 0.9), anchor='rb')


# ======================= SCENES =======================

# ---------- 1. hook ----------
def c01(t):
    s = 0.72 + 0.012 * t
    img = ghost_ship_scene(t, s)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 4.5:
        shadow_text(d, (190, 330), 'NOBODY', F_TITLE, WHITE, 1, 'lm')
        shadow_text(d, (190, 470), 'ABOARD', F_TITLE, WHITE, 1, 'lm')
        shadow_text(d, (196, 580), 'STILL SAILING · DECEMBER 1872', F_SUB, AMBER, 1, 'lm')
    else:
        shadow_text(d, (190, 330), '10 PEOPLE', pop(t, 4.5, 130), WHITE, 1, 'lm')
        shadow_text(d, (190, 470), 'GONE', pop(t, 4.7, 130), RED, ramp(t, 4.7, 4.85), 'lm')
        shadow_text(d, (196, 580), 'NEVER SEEN AGAIN', F_SUB, AMBER, ramp(t, 5.2, 5.4), 'lm')
    top_label(img, 'THE MARY CELESTE · FULL STORY')
    return img

CAP01 = [(0, 4.5, 'In December 1872, a ship was found sailing across the Atlantic with nobody aboard.', ['nobody', 'aboard.']),
         (7.5, 11, 'Ten people had vanished, and they were never seen again.', ['Ten', 'people', 'never']),
         (11, 15.5, 'This is the full story of the Mary Celeste, and what science says may really have happened.', ['Mary', 'Celeste,', 'science'])]


# ---------- 2. Spencer's Island, 1861 ----------
def c02(t):
    img, d = new()
    k = ease(ramp(t, 0, 4.0))
    cam = Cam(lerp(-66, -64.5, k), lerp(45.0, 45.3, k), lerp(70, 150, k), cy=480)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = P(cam, SPENCER)
    pulse_ring(d, x, y, t)
    d.text((x + 30, y - 40), "SPENCER'S ISLAND", font=F_LABEL, fill=AMBER, anchor='lm')
    bx, by = P(cam, (-65.4, 45.05))
    d.text((bx, by), 'BAY OF FUNDY', font=F_SMALL, fill=GREY, anchor='mm')
    card(d, 1180, 560, 1800, 780)
    shadow_text(d, (1490, 625), '1861', pop(t, 0.3, 90), WHITE)
    a = ramp(t, 4.5, 4.8)
    shadow_text(d, (1490, 720), 'LAUNCHED AS "AMAZON"', F_SUB, AMBER, a)
    top_label(img, 'CHAPTER 1 · AN UNLUCKY SHIP')
    return img

CAP02 = [(0, 4.5, "Her story begins in 1861, at Spencer's Island, a shipbuilding village in Nova Scotia, Canada.", ['1861,', "Spencer's", 'Island,']),
         (4.5, 9, 'She slid into the Bay of Fundy under a different name: Amazon.', ['Amazon.'])]


# ---------- 3. the 1861 painting ----------
def c03(t):
    img = photo(PHOTO_SHIP, t, 11.0, zoom=(1.0, 1.12), pan=(0.42, 0.55, 0.6, 0.6), top=0, bottom=VB + 40, dim=0.78)
    d = ImageDraw.Draw(img, 'RGBA')
    card(d, 1150, 150, 1840, 380)
    shadow_text(d, (1495, 225), 'THE AMAZON, 1861', F_MED, WHITE)
    shadow_text(d, (1495, 320), 'A PAINTING OF THE SHIP', F_LABEL, AMBER)
    a = ramp(t, 4.5, 4.8)
    if a > 0:
        card(d, 1150, 420, 1840, 560, a)
        shadow_text(d, (1495, 490), '1ST CAPTAIN DIED', pop(t, 4.5, 60), RED, a)
    credit(d, 'Painting, 1861, artist unknown (public domain)')
    top_label(img, 'THE SHIP')
    return img

CAP03 = [(0, 4.5, 'This painting shows her in 1861, as the Amazon.', ['1861,', 'Amazon.']),
         (4.5, 9, 'Her luck was bad from the start: her first captain fell ill and died soon after.', ['first', 'captain', 'died'])]


# ---------- 4. wrecked, sold, renamed ----------
def c04(t):
    img, d = new()
    cam = Cam(-67.5, 43.4, 50, cy=470)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    city(d, cam, SPENCER, "SPENCER'S ISLAND", 'l', GREY)
    a1 = ramp(t, 0.3, 0.6)
    cx_, cy_ = P(cam, CAPE_BRETON)
    if a1 > 0:
        flash = max(0, 1 - abs(t - 1.0) / 0.3)
        pulse_ring(d, cx_, cy_, t, a1, col=RED)
        shadow_text(d, (cx_ + 40, cy_ - 30), '1867 · STORM', F_LABEL, RED, a1, 'lm')
        shadow_text(d, (cx_ + 40, cy_ + 20), 'DRIVEN ASHORE ON CAPE BRETON', F_LABEL, WHITE, a1, 'lm')
        if flash > 0:
            d.rectangle([0, 0, W, VB], fill=(220, 230, 255, int(60 * flash)))
    a2 = ramp(t, 4.6, 4.9)
    if a2 > 0:
        nx, ny = P(cam, NY)
        k = ease(ramp(t, 4.6, 6.0))
        d.line([cx_, cy_, lerp(cx_, nx, k), lerp(cy_, ny, k)], fill=A(CYAN, a2), width=5)
        city(d, cam, NY, 'NEW YORK', 'r', CYAN, a2)
        shadow_text(d, (nx + 30, ny + 50), '1868 · SOLD', F_LABEL, CYAN, a2, 'lm')
    a3 = ramp(t, 6.5, 6.8)
    if a3 > 0:
        card(d, 1100, 560, 1840, 790, a3)
        shadow_text(d, (1470, 625), 'AMAZON', F_MED, GREY, a3)
        w_ = d.textlength('AMAZON', font=F_MED)
        k = ease(ramp(t, 7.0, 7.5))
        d.line([1470 - w_ / 2 - 10, 628, 1470 - w_ / 2 - 10 + (w_ + 20) * k, 628], fill=A(RED, a3), width=7)
        shadow_text(d, (1470, 725), 'MARY CELESTE', pop(t, 7.5, 70), AMBER, ramp(t, 7.5, 7.7))
    top_label(img, 'WRECKED AND RENAMED')
    return img

CAP04 = [(0, 4.6, 'In 1867, a storm drove her ashore on Cape Breton Island.', ['1867,', 'storm', 'ashore']),
         (4.6, 9.5, 'She was salvaged, sold in New York, and given a new name: the Mary Celeste.', ['New', 'York,', 'Mary', 'Celeste.'])]


# ---------- 5. rebuilt: a brigantine ----------
def c05(t):
    img = dusk_sky(Image.new('RGB', (W, H), BG), t, 700, None)
    sea(img, t, 680, VB + 40)
    img = ship(img, 760, 720, 0.82, 1.5 * math.sin(t * 1.2), t, torn=0.0, light=1.0)
    front_water(img, t, 726)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.6, 0.9)
    d.line([1180, 250, 1330, 250], fill=A(AMBER, a), width=4)
    shadow_text(d, (1360, 250), '2 MASTS', F_MED, AMBER, a, 'lm')
    a = ramp(t, 2.0, 2.3)
    shadow_text(d, (1360, 360), 'BRIGANTINE', F_MED, WHITE, a, 'lm')
    a = ramp(t, 3.6, 3.9)
    if a > 0:
        n = int(lerp(0, 282, ease(ramp(t, 3.6, 4.8))))
        shadow_text(d, (1360, 480), f'{n} TONS', pop(t, 3.6, 90), WHITE, a, 'lm')
        shadow_text(d, (1360, 570), 'REBUILT & ENLARGED', F_LABEL, CYAN, a, 'lm')
    top_label(img, 'REBUILT')
    return img

CAP05 = [(0, 5, 'Rebuilt and enlarged, she became a two-masted brigantine of 282 tons.', ['Rebuilt', 'brigantine', '282'])]


# ---------- 6. 7 November 1872: ten aboard ----------
def c06(t):
    img, d = new()
    cam = Cam(-33, 40.5, 21, cy=470)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    azores(d, cam)
    dashed(d, path_pts(cam, ROUTE, 1.0), (150, 160, 175, 150), 4)
    prog = path_pts(cam, ROUTE, 0.5 * ease(ramp(t, 0.5, 6.0)))
    if len(prog) > 1:
        d.line(prog, fill=AMBER, width=7)
    x, y = prog[-1]
    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=AMBER)
    city(d, cam, NY, 'NEW YORK', 'b')
    city(d, cam, GENOA, 'GENOA', 'b', CYAN)
    shadow_text(d, (W / 2, 190), '7 NOVEMBER 1872', F_MED, WHITE)
    a = ramp(t, 3.5, 3.8)
    if a > 0:
        card(d, 560, 560, 1360, 800, a)
        n = min(10, int(ramp(t, 3.6, 6.0) * 10) + 1)
        for i in range(10):
            col = AMBER if i < n else (60, 66, 80)
            cxx = 960 + (i - 4.5) * 64
            d.ellipse([cxx - 22, 600, cxx + 22, 644], fill=A(col, a))
        shadow_text(d, (960, 700), f'{n} ABOARD', F_MED, WHITE, a)
        shadow_text(d, (960, 765), 'CAPTAIN · HIS WIFE · THEIR DAUGHTER, 2 · 7 CREW', F_SMALL, AMBER, ramp(t, 5.0, 5.3))
    top_label(img, 'CHAPTER 2 · THE VOYAGE')
    return img

CAP06 = [(0, 3.5, 'On the 7th of November 1872, she left New York, bound for Genoa, in Italy.', ['7th', 'November', 'Genoa,']),
         (3.5, 6.5, 'Her captain was Benjamin Briggs, from Massachusetts.', ['Benjamin', 'Briggs,']),
         (6.5, 10, 'With him were his wife Sarah, their two-year-old daughter Sophia, and seven crew.', ['Sarah,', 'Sophia,', 'seven']),
         (10, 12, 'Ten people in all.', ['Ten'])]


# ---------- 7. the cargo ----------
def c07(t):
    img, d = new()
    n = int(lerp(0, 1701, ease(ramp(t, 0.3, 4.0))))
    shown = int(n / 1701 * 240)
    for i in range(shown):
        r, c = divmod(i, 30)
        x, y = 240 + c * 49, 330 + r * 56
        d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(120, 80, 44), outline=(70, 46, 26), width=3)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], outline=(96, 62, 34), width=2)
    shadow_text(d, (W / 2, 200), f'{n:,} BARRELS', pop(t, 0.3, 100), WHITE)
    a = ramp(t, 4.5, 4.8)
    if a > 0:
        card(d, 430, 470, 1490, 660, a)
        shadow_text(d, (W / 2, 530), 'DENATURED ALCOHOL', F_MED, AMBER, a)
        shadow_text(d, (W / 2, 610), 'NOT FIT TO DRINK  ·  HIGHLY FLAMMABLE', F_LABEL, WHITE, ramp(t, 5.0, 5.3))
    top_label(img, 'THE CARGO')
    return img

CAP07 = [(0, 4.5, 'In her hold were 1,701 barrels of alcohol.', ['1,701', 'barrels']),
         (4.5, 8.5, 'Denatured alcohol: not fit to drink, and highly flammable.', ['Denatured', 'flammable.'])]


# ---------- 8. the Dei Gratia sets out ----------
def c08(t):
    img, d = new()
    cam = Cam(-33, 40.5, 21, cy=470)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    azores(d, cam)
    pa = path_pts(cam, ROUTE, 0.42 + 0.05 * ease(ramp(t, 0, 7)))
    d.line(pa, fill=AMBER, width=6)
    x, y = pa[-1]
    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=AMBER)
    d.text((x, y - 40), 'MARY CELESTE', font=F_LABEL, fill=AMBER, anchor='mm')
    a = ramp(t, 1.0, 1.3)
    route2 = [(lo, la + 1.2) for lo, la in ROUTE[:6]]
    pb = path_pts(cam, [NY] + route2[1:], 0.4 * ease(ramp(t, 1.0, 7.0)))
    if len(pb) > 1:
        d.line(pb, fill=A(CYAN, a), width=6)
    x2, y2 = pb[-1]
    d.ellipse([x2 - 12, y2 - 12, x2 + 12, y2 + 12], fill=A(CYAN, a))
    d.text((x2, y2 - 40), 'DEI GRATIA', font=F_LABEL, fill=A(CYAN, a), anchor='mm')
    city(d, cam, NY, 'NEW YORK', 'b')
    card(d, 1150, 560, 1840, 780, a)
    shadow_text(d, (1495, 625), 'ABOUT A WEEK LATER', F_SUB, WHITE, a)
    shadow_text(d, (1495, 710), 'CAPT. DAVID MOREHOUSE', F_LABEL, CYAN, ramp(t, 3.5, 3.8))
    top_label(img, 'A SECOND SHIP')
    return img

CAP08 = [(0, 4.5, 'About a week later, another ship set out across the same ocean: the Dei Gratia.', ['week', 'later,', 'Dei', 'Gratia.']),
         (4.5, 7.5, 'Her captain was David Morehouse.', ['David', 'Morehouse.'])]


# ---------- 9. found ----------
def c09(t):
    img, d = new()
    k = ease(ramp(t, 0.0, 5.0))
    cam = Cam(lerp(-24, -18, k), 38.2, lerp(40, 52, k), cy=470)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    azores(d, cam)
    ax, ay = P(cam, (-28.0, 37.6))
    d.text((ax, ay + 20), 'AZORES', font=F_LABEL, fill=GREY, anchor='mm')
    px, py = P(cam, (-8.2, 39.8))
    if px < W - 60:
        d.text((px, py), 'PORTUGAL', font=F_LABEL, fill=GREY, anchor='mm')
    fx, fy = P(cam, FOUND)
    pulse_ring(d, fx, fy, t)
    d.text((fx + 30, fy + 45), 'MARY CELESTE', font=F_LABEL, fill=AMBER, anchor='lm')
    a = ramp(t, 4.5, 4.8)
    if a > 0:
        smx, smy = P(cam, SMARIA)
        kk = ease(ramp(t, 4.5, 5.6))
        d.line([smx, smy + 90, lerp(smx, fx, kk), lerp(smy + 90, fy + 90, kk)], fill=A(WHITE, a), width=4)
        shadow_text(d, ((smx + fx) / 2, (smy + fy) / 2 + 140), f'≈{int(lerp(0, 400, kk))} MILES EAST OF THE AZORES', F_LABEL, WHITE, a)
    shadow_text(d, (W / 2, 190), '4 OR 5 DECEMBER 1872', F_MED, WHITE)
    top_label(img, 'CHAPTER 3 · FOUND ADRIFT')
    return img

CAP09 = [(0, 2.5, "In early December, the Dei Gratia's crew spotted a ship…", ['spotted']),
         (2.5, 4.5, '…drifting between the Azores and Portugal.', ['drifting', 'Azores']),
         (4.5, 8, 'It was the Mary Celeste, about 400 miles east of the Azores.', ['Mary', 'Celeste,', '400']),
         (8, 11.5, 'Records disagree on the exact day: the 4th or the 5th of December.', ['4th', '5th'])]


# ---------- 10. boarding: nobody ----------
def c10(t):
    s = lerp(0.95, 1.1, ease(ramp(t, 0, 9)))
    img = ghost_ship_scene(t + 4, s, cx=1150, wl=800, moon=None)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 4.5:
        card(d, 170, 190, 900, 410)
        shadow_text(d, (535, 255), '2 MEN WENT ABOARD', F_SUB, WHITE)
        shadow_text(d, (535, 345), 'OLIVER DEVEAU · JOHN WRIGHT', F_LABEL, CYAN)
    else:
        shadow_text(d, (200, 300), 'NOBODY.', pop(t, 4.5, 130), WHITE, 1, 'lm')
        for i, w_ in enumerate(('NOT ON DECK', 'NOT IN THE CABINS', 'NOT IN THE HOLD')):
            shadow_text(d, (205, 430 + i * 70), w_, F_SUB, AMBER, ramp(t, 5.3 + i * 0.8, 5.5 + i * 0.8), 'lm')
    top_label(img, 'BOARDING')
    return img

CAP10 = [(0, 4.5, 'Two of her men, Oliver Deveau and John Wright, went across and climbed aboard.', ['Oliver', 'Deveau', 'John', 'Wright,']),
         (4.5, 9, 'They found nobody. Not on deck, not in the cabins, not in the hold.', ['nobody.'])]


# ---------- 11. what was there, and what wasn't ----------
def c11(t):
    img, d = new()
    deck_plan(d, t, cx=1250, cy=480, z=0.95)
    rows = [('6 MONTHS OF FOOD & WATER', 0.3, True), ('BELONGINGS LEFT BEHIND', 3.0, True), ('SAILS PARTLY SET, SOME TORN', 5.5, True), ('THE LIFEBOAT', 8.0, False)]
    for i, (txt, t0, ok) in enumerate(rows):
        aa = ramp(t, t0, t0 + 0.15)
        if aa > 0:
            y = 230 + i * 80
            tick(d, 120, y, ok, aa)
            d.text((170, y), txt, font=pop(t, t0, 46, name='InterDisplay-Bold.otf'), fill=A(WHITE if ok else RED, aa), anchor='lm')
    a = ramp(t, 8.0, 8.15)
    if a > 0:
        bl = boat_outline(1250 + 35 * 0.95, 480, 120, 60)
        blink = 0.55 + 0.45 * math.sin(t * 9)
        for i in range(0, len(bl) - 1, 2):
            d.line([bl[i], bl[i + 1]], fill=A(RED, a * blink), width=7)
        shadow_text(d, (1285, 712), 'LIFEBOAT GONE', F_MED, RED, a)
        shadow_text(d, (1285, 785), 'STOWED OVER THE MAIN HATCH', F_LABEL, WHITE, ramp(t, 9.5, 9.8))
    top_label(img, 'WHAT THE BOARDING PARTY FOUND')
    return img

CAP11 = [(0, 3, 'There was food and water for six months.', ['six', 'months.']),
         (3, 5.5, "The crew's clothes and belongings were still there.", ['belongings']),
         (5.5, 8, 'The sails were partly set, though some were torn.', ['partly', 'set,']),
         (8, 12.5, "But the ship's only lifeboat was gone. It had been stowed over the main hatch.", ['lifeboat', 'gone.'])]


# ---------- 12. below deck ----------
def c12(t):
    img, d = new()
    lev = 130 * ease(ramp(t, 0.3, 3.0))
    apart = ease(ramp(t, 7.5, 8.3))
    img, bottom = section(img, t, lev, 960, 300, apart, show_rod=t > 8.5)
    d = ImageDraw.Draw(img, 'RGBA')
    if lev > 10:
        x = 1340
        d.line([x, bottom, x, bottom - lev], fill=CYAN, width=5)
        d.line([x - 16, bottom - lev, x + 16, bottom - lev], fill=CYAN, width=5)
        d.line([x - 16, bottom, x + 16, bottom], fill=CYAN, width=5)
        d.text((x + 26, bottom - lev / 2), '≈3–3.5 FT', font=F_LABEL, fill=CYAN, anchor='lm')
    if t < 7.5:
        shadow_text(d, (1500, 200), 'WATER IN THE HOLD', F_SUB, WHITE)
        shadow_text(d, (1500, 270), 'BUT STILL AFLOAT', F_LABEL, CYAN, ramp(t, 4.0, 4.3))
    else:
        shadow_text(d, (1500, 200), '1 OF 2 PUMPS', pop(t, 7.5, 60), WHITE)
        shadow_text(d, (1500, 270), 'TAKEN APART', F_SUB, RED, ramp(t, 7.6, 7.8))
        a = ramp(t, 8.5, 8.8)
        if a > 0:
            d.line([1220, 380, 1180, 290], fill=A(AMBER, a), width=4)
            shadow_text(d, (1240, 410), 'SOUNDING ROD', F_LABEL, AMBER, a, 'lm')
    top_label(img, 'BELOW DECK')
    return img

CAP12 = [(0, 4, 'Below deck, there was water in the hold: about three to three and a half feet.', ['three', 'half', 'feet.']),
         (4, 7.5, 'Worrying, but she was still afloat.', ['afloat.']),
         (7.5, 10, 'One of the two pumps had been taken apart, and a sounding rod, for measuring water, lay nearby.', ['pumps', 'apart,', 'sounding'])]


# ---------- 13. missing ----------
def c13(t):
    img, d = new()
    deck_plan(d, t, cx=1320, cy=590, z=0.78, hatches_open=ramp(t, 0.5, 1.2))
    a = ramp(t, 0.5, 1.2)
    shadow_text(d, (1320, 800), '2 HATCH COVERS OFF  ·  MAIN HATCH FASTENED', F_LABEL, CYAN, a)
    items = [('SHIP’S PAPERS', 4.8), ('NAVIGATION INSTRUMENTS', 5.8), ('THE LIFEBOAT', 6.8)]
    shadow_text(d, (120, 210), 'MISSING:', F_MED, WHITE, ramp(t, 4.5, 4.7), 'lm')
    for i, (txt, t0) in enumerate(items):
        aa = ramp(t, t0, t0 + 0.15)
        if aa > 0:
            y = 300 + i * 80
            tick(d, 135, y, False, aa)
            d.text((185, y), txt, font=pop(t, t0, 44, name='InterDisplay-Bold.otf'), fill=A(WHITE, aa), anchor='lm')
    a2 = ramp(t, 9.0, 9.3)
    if a2 > 0:
        card(d, 110, 600, 700, 700, a2)
        shadow_text(d, (405, 650), 'NO SIGNS OF VIOLENCE', F_LABEL, AMBER, a2)
    top_label(img, 'WHAT WAS MISSING')
    return img

CAP13 = [(0, 4.5, 'Two hatch covers had been lifted off and lay on the deck. The main hatch was still fastened.', ['hatch', 'covers', 'fastened.']),
         (4.5, 9, "Missing were the ship's papers, the captain's navigation instruments, and the lifeboat.", ['papers,', 'navigation', 'lifeboat.']),
         (9, 11.5, 'There were no obvious signs of violence.', ['no', 'violence.'])]


# ---------- 14. the last log entry (NASA satellite image of the Azores) ----------
SM_PX = (1330, 960)   # Santa Maria in the source image (pixels)
SM_AT = (1600, 640)   # where Santa Maria sits on screen


def c14(t):
    src = load_photo(PHOTO_AZORES)
    sw, sh = src.size
    sc = lerp(1.05, 1.3, ease(ramp(t, 0, 8.5)))
    ox, oy = SM_AT[0] - SM_PX[0] * sc, SM_AT[1] - SM_PX[1] * sc
    img, d = new()
    # visible part of the scaled image (screen box clipped to the visual area)
    x0, y0 = max(0, ox), max(0, oy)
    x1, y1 = min(W, ox + sw * sc), min(VB + 40, oy + sh * sc)
    box = ((x0 - ox) / sc, (y0 - oy) / sc, (x1 - ox) / sc, (y1 - oy) / sc)
    crop = src.transform((int(x1 - x0), int(y1 - y0)), Image.EXTENT, box, Image.BILINEAR)
    img.paste(crop, (int(x0), int(y0)))
    d = ImageDraw.Draw(img, 'RGBA')
    d.line([(x1, y0), (x1, y1), (x0, y1)], fill=(70, 88, 116), width=3)
    x, y = SM_AT
    a = ramp(t, 4.0, 4.3)
    if a > 0:
        pulse_ring(d, x, y, t, a, 50, 95)
        shadow_text(d, (x - 110, y - 70), 'SANTA MARIA', F_MED, AMBER, a, 'rm')
    card(d, 180, 170, 900, 380)
    shadow_text(d, (540, 235), 'LAST LOG ENTRY', F_MED, WHITE)
    shadow_text(d, (540, 320), 'MORNING · 25 NOVEMBER 1872', F_LABEL, AMBER)
    d.text((x1 + 20 if x1 < W - 400 else 30, VB + 6), 'Jeff Schmaltz, MODIS Rapid Response Team, NASA/GSFC (public domain)',
           font=F_SMALL, fill=A(GREY, 0.9), anchor='lb')
    top_label(img, 'CHAPTER 4 · THE LAST ENTRY')
    return img

CAP14 = [(0, 4, 'The log slate held a final entry, from the morning of the 25th of November.', ['final', 'entry,', '25th']),
         (4, 8, 'It placed the ship within sight of Santa Maria, an island of the Azores.', ['Santa', 'Maria,'])]


# ---------- 15. ten days alone ----------
def c15(t):
    img, d = new()
    cam = Cam(-21, 37.8, 70, cy=470)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    azores(d, cam)
    sx, sy = P(cam, SMARIA)
    fx, fy = P(cam, FOUND)
    k = ease(ramp(t, 0.5, 8.0))
    mid = (lerp(sx, fx, 0.5), lerp(sy, fy, 0.5) + 60)
    pts = []
    for i in range(41):
        u = i / 40 * k
        bx = (1 - u) ** 2 * sx + 2 * (1 - u) * u * mid[0] + u * u * fx
        by = (1 - u) ** 2 * sy + 2 * (1 - u) * u * mid[1] + u * u * fy
        pts.append((bx, by))
    dashed(d, pts, AMBER + (255,), 6, 18, 12)
    ship_marker(d, pts[-1][0], pts[-1][1], AMBER)
    city(d, cam, SMARIA, 'SANTA MARIA', 'b', GREY)
    day = 1 + int(9 * k)
    card(d, 1300, 560, 1820, 780)
    shadow_text(d, (1560, 630), f'DAY {day}', F_MED, WHITE)
    shadow_text(d, (1560, 720), 'NOBODY AT THE WHEEL', F_LABEL, AMBER)
    top_label(img, 'SAILING ALONE')
    return img

CAP15 = [(0, 5.5, 'Then, for nine or ten days, the Mary Celeste sailed on alone, with nobody at the wheel.', ['alone,', 'nobody'])]


# ---------- 16. Gibraltar ----------
GIB_PX = (870 / 1920, 840 / 1875)
Z16, PAN16 = (1.6, 2.0), (0.42, 0.45, 0.45, 0.45)


def c16(t):
    dur = 15.0
    img = photo(PHOTO_STRAIT, t, dur, zoom=Z16, pan=PAN16, top=0, bottom=VB + 40, dim=0.75)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = photo_xy(PHOTO_STRAIT, t, dur, Z16, PAN16, 0, VB + 40, *GIB_PX)
    pulse_ring(d, x, y, t, 1, 40, 80)
    shadow_text(d, (x - 70, y - 40), 'GIBRALTAR', F_MED, AMBER, 1, 'rm')
    a = ramp(t, 4.5, 4.8)
    if a > 0:
        card(d, 1120, 170, 1850, 400, a)
        shadow_text(d, (1485, 240), 'SALVAGE COURT', F_MED, WHITE, a)
        shadow_text(d, (1485, 330), '17 DEC 1872 → 25 FEB 1873', F_LABEL, CYAN, a)
    a = ramp(t, 9.0, 9.3)
    if a > 0:
        card(d, 1120, 440, 1850, 640, a)
        shadow_text(d, (1485, 505), 'FOUL PLAY?', pop(t, 9.0, 70), RED, a)
        shadow_text(d, (1485, 590), 'ATTORNEY GENERAL F. SOLLY-FLOOD', F_SMALL, WHITE, a)
    credit(d, 'ESA, Envisat radar image (CC BY-SA 3.0 IGO)')
    top_label(img, 'CHAPTER 5 · THE GIBRALTAR HEARING')
    return img

CAP16 = [(0, 2.5, 'Deveau and two sailors sailed her on to Gibraltar…', ['Gibraltar…']),
         (2.5, 4.5, '…where the Dei Gratia claimed a salvage reward.', ['salvage', 'reward.']),
         (4.5, 9, 'A salvage court opened on the 17th of December, and sat until the 25th of February.', ['17th', '25th']),
         (9, 12, "Gibraltar's attorney general, Frederick Solly-Flood, suspected foul play.", ['Solly-Flood,', 'foul', 'play.'])]


# ---------- 17. the verdict, and nine empty barrels ----------
def c17(t):
    img, d = new()
    if t < 7.5:
        shadow_text(d, (W / 2, 230), 'NO EVIDENCE', pop(t, 0.3, 120), WHITE)
        shadow_text(d, (W / 2, 350), 'OF FOUL PLAY', F_MED, GREEN, ramp(t, 0.5, 0.7))
        a = ramp(t, 3.5, 3.8)
        if a > 0:
            cx, cy, r = 760, 620, 130
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=A((60, 66, 80), a))
            k = ease(ramp(t, 3.6, 4.6))
            d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * k / 5.5, fill=A(AMBER, a))
            shadow_text(d, (960, 580), 'REWARD:', F_SUB, WHITE, a, 'lm')
            shadow_text(d, (960, 660), 'ABOUT 1/5 TO 1/6 OF HER VALUE', F_LABEL, AMBER, a, 'lm')
        top_label(img, 'THE VERDICT')
        return img
    tt = t - 7.5
    for i in range(60):
        r, c = divmod(i, 15)
        x, y = 300 + c * 94, 300 + r * 100
        empty = i in (3, 9, 17, 22, 28, 34, 41, 49, 56)
        if empty and tt > 1.5:
            d.ellipse([x - 36, y - 36, x + 36, y + 36], outline=A(RED, 1), width=5)
            d.ellipse([x - 18, y - 18, x + 18, y + 18], outline=A(RED, 0.6), width=3)
        else:
            col = (150, 70, 50) if empty else (120, 80, 44)
            d.ellipse([x - 36, y - 36, x + 36, y + 36], fill=col, outline=(70, 46, 26), width=4)
            d.ellipse([x - 20, y - 20, x + 20, y + 20], outline=(96, 62, 34), width=3)
    shadow_text(d, (W / 2, 190), '9 BARRELS EMPTY', pop(tt, 1.5, 90), RED, ramp(tt, 1.5, 1.7))
    shadow_text(d, (W / 2, 760), 'RED OAK: MORE POROUS THAN WHITE OAK', F_LABEL, AMBER, ramp(tt, 3.5, 3.8))
    top_label(img, 'UNLOADED IN GENOA')
    return img

CAP17 = [(0, 3.5, 'But the court found no evidence of foul play.', ['no', 'evidence']),
         (3.5, 5.5, "The salvagers were paid only a small share of the ship's value…", ['small', 'share']),
         (5.5, 7.5, '…by different accounts, a fifth or a sixth.', ['fifth', 'sixth.']),
         (7.5, 10.5, 'And when her cargo was unloaded in Genoa, nine barrels were empty.', ['nine', 'barrels', 'empty.']),
         (10.5, 14, 'Those nine were made of red oak, a more porous wood than the white oak of the others.', ['red', 'oak,', 'porous'])]


# ---------- 18. Conan Doyle's story ----------
def c18(t):
    img, d = new()
    x0, y0, x1, y1 = 640, 140, 1280, 800
    tilt = 0
    d.rectangle([x0 + 14, y0 + 14, x1 + 14, y1 + 14], fill=(0, 0, 0, 120))
    d.rectangle([x0, y0, x1, y1], fill=(222, 210, 178))
    d.rectangle([x0 + 30, y0 + 30, x1 - 30, y0 + 120], fill=(150, 46, 40))
    d.text(((x0 + x1) / 2, y0 + 75), 'THE CORNHILL MAGAZINE', font=F_LABEL, fill=(240, 230, 210), anchor='mm')
    d.text(((x0 + x1) / 2, y0 + 170), '1884', font=F_MED, fill=(60, 44, 34), anchor='mm')
    d.text(((x0 + x1) / 2, y0 + 260), 'J. HABAKUK JEPHSON’S', font=F_LABEL, fill=(40, 30, 24), anchor='mm')
    d.text(((x0 + x1) / 2, y0 + 305), 'STATEMENT', font=F_LABEL, fill=(40, 30, 24), anchor='mm')
    for i in range(7):
        y = y0 + 380 + i * 40
        d.line([x0 + 70, y, x1 - 70 - (120 if i == 6 else 0), y], fill=(150, 136, 110), width=6)
    a = ramp(t, 4.0, 4.3)
    if a > 0:
        f = pop(t, 4.0, 76)
        shadow_text(d, (1630, 330), '"MARIE', f, WHITE, a)
        shadow_text(d, (1630, 420), 'CELESTE"', f, WHITE, a)
        d.line([1480, 330, 1780, 330], fill=A(RED, ramp(t, 5.0, 5.3)), width=6)
        shadow_text(d, (1630, 520), 'WRONG NAME', F_LABEL, RED, ramp(t, 5.0, 5.3))
    a2 = ramp(t, 7.5, 7.8)
    if a2 > 0:
        shadow_text(d, (330, 380), 'FICTION', pop(t, 7.5, 80), AMBER, a2)
        shadow_text(d, (330, 470), 'BUT IT MADE', F_LABEL, WHITE, a2)
        shadow_text(d, (330, 515), 'THE SHIP FAMOUS', F_LABEL, WHITE, a2)
    top_label(img, 'CHAPTER 6 · THE LEGEND')
    return img

CAP18 = [(0, 4, 'In 1884, a young writer named Arthur Conan Doyle published a story about the ship.', ['1884,', 'Arthur', 'Conan', 'Doyle']),
         (4, 7.5, "He called her the 'Marie Celeste', and filled the tale with invented details.", ["'Marie", "Celeste',", 'invented']),
         (7.5, 11, 'It was fiction, but it made the mystery world famous.', ['fiction,', 'famous.'])]


# ---------- 19. the wild theories ----------
def c19(t):
    img = dusk_sky(Image.new('RGB', (W, H), BG), t, 720, None)
    sea(img, t, 700, VB + 40)
    img = ship(img, 1500, 740, 0.45, 2.5 * math.sin(t * 1.4), t, 1.0, 0.8)
    front_water(img, t, 744)
    d = ImageDraw.Draw(img, 'RGBA')
    flash = 0
    for t0 in (0.5, 1.4, 2.3, 3.2):
        if t0 <= t < t0 + 0.12:
            flash = 1 - (t - t0) / 0.12
    if flash > 0:
        d.rectangle([0, 0, W, VB], fill=(220, 230, 255, int(80 * flash)))
    words = [('PIRATES?', CYAN), ('MUTINY?', WHITE), ('SEA MONSTERS?', AMBER), ('WATERSPOUTS?', WHITE)]
    for i, (w_, col) in enumerate(words):
        t0 = 0.5 + i * 0.9
        a = ramp(t, t0, t0 + 0.12)
        if a > 0:
            shadow_text(d, (190, 220 + i * 120), w_, pop(t, t0, 90), col, a, 'lm')
    a = ramp(t, 5.0, 5.3)
    if a > 0:
        card(d, 900, 200, 1800, 300, a)
        tick(d, 950, 250, True, a)
        shadow_text(d, (1000, 250), 'CARGO STILL THERE', F_SUB, WHITE, a, 'lm')
    a = ramp(t, 7.5, 7.8)
    if a > 0:
        card(d, 900, 330, 1800, 430, a)
        tick(d, 950, 380, True, a)
        shadow_text(d, (1000, 380), 'NO SIGNS OF A FIGHT', F_SUB, WHITE, a, 'lm')
    top_label(img, 'THE THEORIES')
    return img

CAP19 = [(0, 5, 'Over the years came wilder theories: pirates, mutiny, sea monsters, killer waterspouts.', ['pirates,', 'mutiny,', 'monsters,']),
         (5, 7.5, 'But pirates would have taken the cargo, and it was still there.', ['cargo,']),
         (7.5, 10, 'And there were no signs of a fight.', ['no', 'fight.'])]


# ---------- 20. the explosion experiment ----------
def c20(t):
    img, d = new()
    fl = ease(ramp(t, 8.0, 9.2)) if 8.0 <= t < 9.4 else 0
    img, bottom = section(img, t, 0, 960, 330, 0, show_rod=False, flame=fl, hatch_up=ease(ramp(t, 8.6, 9.3)))
    d = ImageDraw.Draw(img, 'RGBA')
    if 8.4 <= t < 8.6:
        d.rectangle([0, 0, W, VB], fill=(255, 200, 120, 70))
    card(d, 110, 160, 700, 380)
    shadow_text(d, (405, 225), '2006 · UCL', F_MED, WHITE)
    shadow_text(d, (405, 315), 'CHEMIST ANDREA SELLA', F_LABEL, AMBER)
    a = ramp(t, 4.0, 4.3)
    if a > 0:
        card(d, 1220, 160, 1810, 380, a)
        shadow_text(d, (1515, 225), 'MODEL OF THE HOLD', F_SUB, WHITE, a)
        shadow_text(d, (1515, 315), 'PAPER BOXES = BARRELS', F_LABEL, CYAN, a)
    a = ramp(t, 6.5, 6.8)
    if a > 0:
        shadow_text(d, (1515, 450), 'GAS = ALCOHOL FUMES', F_LABEL, AMBER, a)
    top_label(img, 'CHAPTER 7 · AN INVISIBLE EXPLOSION?')
    return img

CAP20 = [(0, 4, 'In 2006, chemist Andrea Sella, at University College London, tested a different idea.', ['2006,', 'Andrea', 'Sella,']),
         (4, 6.5, 'He built a model of the ship’s hold, with paper boxes standing in for the barrels.', ['model', 'paper', 'boxes']),
         (6.5, 9.5, 'Then he filled it with gas and lit it, to copy leaking alcohol fumes catching fire.', ['gas', 'fumes'])]


def c21(t):
    img, d = new()
    fl = ease(ramp(t, 0.2, 2.2))
    img, bottom = section(img, t, 0, 960, 330, 0, show_rod=False, flame=fl if t < 2.4 else 0, hatch_up=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 160), 'A WAVE OF FLAME', pop(t, 0.2, 80), AMBER)
    a = ramp(t, 3.5, 3.8)
    if a > 0:
        card(d, 110, 230, 700, 430, a)
        tick(d, 160, 290, False, a, 20)
        shadow_text(d, (200, 290), 'NO SOOT', F_SUB, WHITE, a, 'lm')
        tick(d, 160, 370, False, a, 20)
        shadow_text(d, (200, 370), 'NO SCORCH MARKS', F_SUB, WHITE, a, 'lm')
    a = ramp(t, 6.0, 6.3)
    if a > 0:
        card(d, 1220, 230, 1810, 430, a)
        shadow_text(d, (1515, 290), 'HATCHES BLOWN OPEN', F_SUB, WHITE, a)
        shadow_text(d, (1515, 370), 'EVERYONE TERRIFIED', F_LABEL, RED, a)
    top_label(img, 'THE RESULT')
    return img

CAP21 = [(0, 3.5, 'The result was a sudden wave of flame, with relatively cool air behind it.', ['wave', 'flame,', 'cool']),
         (3.5, 6, 'It left no soot, and no scorch marks.', ['no', 'soot,', 'scorch']),
         (6, 9.5, 'Sella said a blast like that could blow open the hatches and terrify everyone aboard.', ['hatches', 'terrify']),
         (9.5, 13, 'Fearing the whole ship would go up, they might have rushed into the lifeboat.', ['lifeboat.'])]


# ---------- 22. the 2007 investigation: weather records ----------
def c22(t):
    img, d = new()
    cam = Cam(-22, 38.0, 62, cy=470)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    azores(d, cam)
    a = ramp(t, 3.5, 3.8)
    for i in range(6):
        for j in range(4):
            x = 260 + i * 290 + (j % 2) * 140
            y = 220 + j * 150
            ang = math.radians(-20 + 15 * math.sin(i + j + t * 0.6))
            L = 60
            ex, ey = x + L * math.cos(ang), y + L * math.sin(ang)
            d.line([x, y, ex, ey], fill=A(CYAN, 0.6 * a), width=4)
            d.polygon([(ex, ey), (ex - 14 * math.cos(ang - 0.5), ey - 14 * math.sin(ang - 0.5)),
                       (ex - 14 * math.cos(ang + 0.5), ey - 14 * math.sin(ang + 0.5))], fill=A(CYAN, 0.6 * a))
    sx, sy = P(cam, SMARIA)
    fx, fy = P(cam, FOUND)
    k = ease(ramp(t, 7.5, 10.5))
    if k > 0:
        d.line([sx, sy, lerp(sx, fx, k), lerp(sy, fy, k)], fill=AMBER, width=6)
        if k > 0.98:
            pulse_ring(d, fx, fy, t)
            shadow_text(d, (fx, fy + 60), 'THE DRIFT FITS', F_LABEL, GREEN)
    city(d, cam, SMARIA, 'SANTA MARIA', 'b', GREY)
    card(d, 1150, 600, 1840, 800)
    shadow_text(d, (1495, 660), '2007 DOCUMENTARY', F_SUB, WHITE)
    shadow_text(d, (1495, 745), 'OLD WEATHER RECORDS', F_LABEL, CYAN, a)
    top_label(img, 'CHAPTER 8 · THE CLOCK AND THE PUMP')
    return img

CAP22 = [(0, 3.5, 'In 2007, a documentary led by Anne MacGregor offered another explanation.', ['2007,', 'Anne', 'MacGregor']),
         (3.5, 7.5, 'With oceanographer Phil Richardson, she checked old weather records for those weeks.', ['Phil', 'Richardson,', 'weather']),
         (7.5, 9.5, 'They found the ship really could have drifted…', ['drifted…']),
         (9.5, 11.5, '…from her last logged position to where she was found.', ['last', 'found.'])]


# ---------- 23. the chronometer ----------
def c23(t):
    if t < 6.0:
        img = photo(PHOTO_CHRONO, t, 6.0, zoom=(1.0, 1.25), pan=(0.5, 0.62, 0.5, 0.6), top=0, bottom=VB + 40, dim=0.8)
        d = ImageDraw.Draw(img, 'RGBA')
        card(d, 1180, 170, 1840, 380)
        shadow_text(d, (1510, 235), 'MARINE CHRONOMETER', F_SUB, WHITE)
        shadow_text(d, (1510, 320), 'THE CLOCK THAT GIVES LONGITUDE', F_SMALL, AMBER)
        a = ramp(t, 0.5, 0.8)
        card(d, 80, 170, 760, 380, a)
        shadow_text(d, (420, 235), '≈120 MILES', pop(t, 0.5, 80), WHITE, a)
        shadow_text(d, (420, 320), 'WEST OF WHERE HE THOUGHT', F_LABEL, RED, a)
        credit(d, 'A marine chronometer, British Museum. Photo: BabelStone (CC0)')
        top_label(img, 'THE CLOCK')
        return img
    tt = t - 6.0
    img, d = new()
    chronometer_icon(d, 360, 400, 150, t)
    d.text((360, 610), 'A FEW MINUTES WRONG…', font=F_LABEL, fill=GREY, anchor='mm')
    d.rectangle([700, 300, W - 80, 640], fill=(14, 30, 50))
    for j in range(5):
        y = 330 + j * 60
        d.line([(x, y + 6 * math.sin(x / 50 + t * 2 + j)) for x in range(700, W - 80, 20)], fill=(70, 110, 150, 120), width=2)
    k = ease(ramp(tt, 0.3, 2.0))
    xt = 1600
    xa = lerp(1600, 980, k)
    ship_marker(d, xt, 480, (150, 160, 175), 0.8)
    d.text((xt, 550), 'WHERE HE THOUGHT', font=F_SMALL, fill=GREY, anchor='mm')
    ship_marker(d, xa, 480, AMBER)
    if k > 0.95:
        d.text((xa, 550), 'WHERE SHE WAS', font=F_SMALL, fill=AMBER, anchor='mm')
    if k > 0.05:
        d.line([xa + 50, 380, xt - 50, 380], fill=WHITE, width=4)
        shadow_text(d, ((xa + xt) / 2, 345), f'≈{int(lerp(0, 120, k))} MILES', F_SUB, WHITE)
    a = ramp(tt, 2.5, 2.8)
    shadow_text(d, (1270, 720), 'LAND SIGHTED ABOUT 3 DAYS LATE', F_SUB, AMBER, a)
    top_label(img, 'THE CLOCK')
    return img

CAP23 = [(0, 3.5, 'They also found a problem: Briggs was probably about 120 miles west of where he thought he was.', ['120', 'miles', 'west']),
         (3.5, 6, 'The likely cause: an inaccurate chronometer, the clock sailors used to work out longitude.', ['chronometer,', 'longitude.']),
         (6, 9.5, 'By their calculation, he should have sighted land three days earlier than he did.', ['three', 'days'])]


# ---------- 24. the pump ----------
def c24(t):
    img, d = new()
    lev = lerp(60, 230, ease(ramp(t, 6.5, 11.0)))
    img, bottom = section(img, t, lev, 960, 300, 0.0, show_rod=False, dust=ramp(t, 3.0, 4.0))
    d = ImageDraw.Draw(img, 'RGBA')
    card(d, 110, 160, 720, 380)
    shadow_text(d, (415, 225), 'LAST CARGO: COAL', F_SUB, WHITE)
    shadow_text(d, (415, 315), 'THEN A BIG REFIT', F_LABEL, AMBER)
    a = ramp(t, 3.0, 3.3)
    if a > 0:
        pulse_ring(d, 1060, 230, t, a, 50, 90, RED)
        shadow_text(d, (1480, 230), 'PUMPS CLOGGED?', F_SUB, RED, a)
        shadow_text(d, (1480, 300), 'COAL DUST & DEBRIS', F_LABEL, WHITE, a)
    a = ramp(t, 11.0, 11.3)
    if a > 0:
        card(d, 1220, 600, 1810, 790, a)
        shadow_text(d, (1515, 660), 'WINDS OVER 35 KNOTS', F_SUB, WHITE, a)
        shadow_text(d, (1515, 740), 'THE NIGHT BEFORE', F_LABEL, CYAN, a)
    top_label(img, 'THE PUMP')
    return img

CAP24 = [(0, 3, 'On her previous voyage, the Mary Celeste had carried coal, and she had just been refitted.', ['coal,', 'refitted.']),
         (3, 5, 'Coal dust and building debris could have clogged the pumps.', ['clogged', 'pumps.']),
         (5, 6.5, 'That would explain the pump taken apart.', ['taken', 'apart.']),
         (6.5, 11, 'Without a working pump, Briggs could not tell how much water was coming in.', ['could', 'not', 'tell']),
         (11, 14, 'And the night before the last log entry, the winds were over 35 knots, with rough seas.', ['35', 'knots,'])]


# ---------- 25. the scenario ----------
def c25(t):
    img = ghost_ship_scene(t + 2, 0.55, cx=1350, wl=740, moon=None, torn=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    # Santa Maria on the horizon, left
    a = ramp(t, 4.0, 5.0)
    if a > 0:
        d.polygon([(150, 742), (260, 708), (380, 694), (520, 712), (640, 742)], fill=A((78, 92, 104), a))
        shadow_text(d, (400, 650), 'LAND', F_LABEL, AMBER, a)
    k = ease(ramp(t, 7.0, 12.0))
    if k > 0:
        bx = lerp(1250, 700, k)
        by = 770 + 4 * math.sin(t * 2)
        d.polygon([(bx - 45, by - 8), (bx + 45, by - 8), (bx + 30, by + 8), (bx - 30, by + 8)], fill=(70, 56, 40))
        d.line([bx - 45, by - 8, bx + 45, by - 8], fill=(150, 120, 86), width=3)
    lines = [('A STORM', 0.3), ('A SHIP THAT MIGHT BE SINKING', 1.3), ('A CAPTAIN UNSURE OF HIS POSITION', 2.3)]
    for i, (s, t0) in enumerate(lines):
        shadow_text(d, (190, 220 + i * 70), s, F_SUB, WHITE if i else AMBER, ramp(t, t0, t0 + 0.2) * (1 - ramp(t, 6.5, 6.8)), 'lm')
    a2 = ramp(t, 7.0, 7.3)
    if a2 > 0:
        shadow_text(d, (190, 260), 'ABANDON SHIP?', pop(t, 7.0, 100), RED, a2, 'lm')
    top_label(img, 'ONE THEORY')
    return img

CAP25 = [(0, 4, 'Picture it: rough seas, a ship that might be sinking, and a captain unsure of his position.', ['sinking,', 'unsure']),
         (4, 7, 'Then land comes into sight: Santa Maria.', ['land', 'Santa', 'Maria.']),
         (7, 10, 'In this theory, Briggs orders everyone into the lifeboat, to be safe.', ['lifeboat,']),
         (10, 13.5, 'But the ship does not sink. And the small boat, out in the Atlantic, is never seen again.', ['never', 'seen'])]


# ---------- 26. the end of the ship (NASA image of Haiti) ----------
ROCH_PX = (0.53, 0.66)
Z26, PAN26 = (1.0, 1.3), (0.5, 0.5, 0.55, 0.62)


def c26(t):
    dur = 14.0
    img = photo(PHOTO_GONAVE, t, dur, zoom=Z26, pan=PAN26, top=0, bottom=VB + 40, dim=0.85)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = photo_xy(PHOTO_GONAVE, t, dur, Z26, PAN26, 0, VB + 40, *ROCH_PX)
    a = ramp(t, 3.5, 3.8)
    if a > 0:
        pulse_ring(d, x, y, t, a, 30, 70, RED)
        shadow_text(d, (x, y + 80), 'ROCHELOIS BANK (APPROX.)', F_LABEL, RED, a)
    card(d, 1180, 150, 1850, 360)
    shadow_text(d, (1515, 215), '1885 · HAITI', F_MED, WHITE)
    shadow_text(d, (1515, 305), 'WRECKED ON PURPOSE', F_LABEL, RED, ramp(t, 3.5, 3.8))
    a = ramp(t, 8.0, 8.3)
    if a > 0:
        card(d, 1180, 400, 1850, 620, a)
        shadow_text(d, (1515, 465), '2001 · WRECK FOUND?', F_SUB, WHITE, a)
        shadow_text(d, (1515, 550), 'TIMBER: TOO YOUNG TO BE HER', F_LABEL, AMBER, ramp(t, 10.5, 10.8))
    credit(d, 'NASA satellite image, Gulf of Gonâve (public domain)')
    top_label(img, 'CHAPTER 9 · THE LAST VOYAGE')
    return img

CAP26 = [(0, 3.5, 'The Mary Celeste sailed on under new owners for about twelve more years.', ['twelve', 'more', 'years.']),
         (3.5, 6, 'In 1885, her last captain, Gilman Parker, ran her onto a reef off Haiti on purpose…', ['1885,', 'Haiti', 'purpose…']),
         (6, 8, '…in an insurance fraud.', ['insurance', 'fraud.']),
         (8, 10.5, 'In 2001, the author Clive Cussler announced he had found her wreck there.', ['2001,', 'Clive', 'Cussler']),
         (10.5, 12.5, 'But tests showed that timber was still growing years after she sank.', ['still', 'growing']),
         (12.5, 14, 'Her real wreck may still be out there.', ['real', 'wreck'])]


# ---------- 27. loop back + end ----------
def c27(t):
    s = lerp(0.85, 0.72, ease(ramp(t, 0, 12)))
    img = ghost_ship_scene(t + 6, s, cx=1550, moon=(1080, 190))
    d = ImageDraw.Draw(img, 'RGBA')
    fo = 1 - ramp(t, 14.2, 14.6)
    if t < 5.0:
        shadow_text(d, (190, 300), 'EXPLOSION?', F_TITLE, AMBER, ramp(t, 0.2, 0.35) * fo, 'lm')
        shadow_text(d, (190, 440), 'A BAD CLOCK?', F_TITLE, WHITE, ramp(t, 2.2, 2.35) * fo, 'lm')
    else:
        shadow_text(d, (190, 330), 'SO WHY', F_TITLE, WHITE, ramp(t, 5.0, 5.2) * fo, 'lm')
        shadow_text(d, (190, 470), 'LEAVE?', F_TITLE, AMBER, ramp(t, 5.2, 5.4) * fo, 'lm')
    top_label(img, 'STILL UNSOLVED', fo)
    a2 = ramp(t, 14.6, 15.0)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(215 * a2)))
        text_c(d, (W / 2, 380), 'FOLLOW', F_HUGE, A(WHITE, a2))
        text_c(d, (W / 2, 500), 'for more unexplained history', F_MED, A(AMBER, a2))
    return img

CAP27 = [(0, 5, 'So what really happened? An explosion of fumes? A broken clock and a clogged pump?', ['explosion', 'clock', 'pump?']),
         (5, 9.5, 'Whatever it was, ten people chose to leave a ship that was still sailing…', ['ten', 'people', 'still', 'sailing…']),
         (9.5, 14.5, '…and more than 150 years later, we are still asking why.', ['150', 'why.'])]


SCENES = [
    ('c01', c01, 12.5, CAP01), ('c02', c02, 9.0, CAP02), ('c03', c03, 9.0, CAP03), ('c04', c04, 9.5, CAP04),
    ('c05', c05, 5.5, CAP05), ('c06', c06, 12.0, CAP06), ('c07', c07, 7.5, CAP07), ('c08', c08, 7.5, CAP08),
    ('c09', c09, 11.5, CAP09), ('c10', c10, 9.0, CAP10), ('c11', c11, 12.5, CAP11), ('c12', c12, 10.5, CAP12),
    ('c13', c13, 11.5, CAP13), ('c14', c14, 8.5, CAP14), ('c15', c15, 6.0, CAP15), ('c16', c16, 12.0, CAP16),
    ('c17', c17, 14.0, CAP17), ('c18', c18, 11.0, CAP18), ('c19', c19, 10.0, CAP19), ('c20', c20, 9.5, CAP20),
    ('c21', c21, 13.0, CAP21), ('c22', c22, 11.5, CAP22), ('c23', c23, 9.5, CAP23), ('c24', c24, 14.0, CAP24),
    ('c25', c25, 13.5, CAP25), ('c26', c26, 14.0, CAP26), ('c27', c27, 19.0, CAP27),
]

OUTRO = 'An explosion, or a broken clock? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'In December 1872, a ship was found sailing across the Atlantic with nobody aboard.':
        'In December, eighteen seventy-two, a ship was found sailing across the Atlantic, with nobody aboard.',
    "Her story begins in 1861, at Spencer's Island, a shipbuilding village in Nova Scotia, Canada.":
        "Her story begins in eighteen sixty-one, at Spencer's Island, a shipbuilding village in Nova Scotia, Canada.",
    'This painting shows her in 1861, as the Amazon.': 'This painting shows her in eighteen sixty-one, as the Amazon.',
    'In 1867, a storm drove her ashore on Cape Breton Island.': 'In eighteen sixty-seven, a storm drove her ashore on Cape Breton Island.',
    'Rebuilt and enlarged, she became a two-masted brigantine of 282 tons.':
        'Rebuilt and enlarged, she became a two-masted brigantine, of two hundred and eighty-two tons.',
    'On the 7th of November 1872, she left New York, bound for Genoa, in Italy.':
        'On the seventh of November, eighteen seventy-two, she left New York, bound for Genoa, in Italy.',
    'In her hold were 1,701 barrels of alcohol.': 'In her hold were one thousand, seven hundred and one barrels of alcohol.',
    'About a week later, another ship set out across the same ocean: the Dei Gratia.':
        'About a week later, another ship set out across the same ocean: the Day-ee Grah-shee-ah.',
    "In early December, the Dei Gratia's crew spotted a ship…":
        "In early December, the Day-ee Grah-shee-ah's crew spotted a ship,",
    '…drifting between the Azores and Portugal.': 'drifting between the Azores and Portugal.',
    'It was the Mary Celeste, about 400 miles east of the Azores.': 'It was the Mary Celeste, about four hundred miles east of the Azores.',
    'Records disagree on the exact day: the 4th or the 5th of December.': 'Records disagree on the exact day: the fourth, or the fifth of December.',
    'Two of her men, Oliver Deveau and John Wright, went across and climbed aboard.':
        'Two of her men, Oliver Devoe and John Wright, went across and climbed aboard.',
    'The log slate held a final entry, from the morning of the 25th of November.':
        'The log slate held a final entry, from the morning of the twenty-fifth of November.',
    'Deveau and two sailors sailed her on to Gibraltar…': 'Devoe and two sailors sailed her on to Gibraltar,',
    '…where the Dei Gratia claimed a salvage reward.': 'where the Day-ee Grah-shee-ah claimed a salvage reward.',
    'A salvage court opened on the 17th of December, and sat until the 25th of February.':
        'A salvage court opened on the seventeenth of December, and sat until the twenty-fifth of February.',
    "Gibraltar's attorney general, Frederick Solly-Flood, suspected foul play.":
        "Gibraltar's attorney general, Frederick Solly Flood, suspected foul play.",
    'In 1884, a young writer named Arthur Conan Doyle published a story about the ship.':
        'In eighteen eighty-four, a young writer named Arthur Conan Doyle published a story about the ship.',
    "He called her the 'Marie Celeste', and filled the tale with invented details.":
        'He called her the Marie Celeste, and filled the tale with invented details.',
    'In 2006, chemist Andrea Sella, at University College London, tested a different idea.':
        'In two thousand and six, chemist Andrea Sella, at University College London, tested a different idea.',
    'In 2007, a documentary led by Anne MacGregor offered another explanation.':
        'In two thousand and seven, a documentary led by Anne MacGregor offered another explanation.',
    'They also found a problem: Briggs was probably about 120 miles west of where he thought he was.':
        'They also found a problem: Briggs was probably about a hundred and twenty miles west of where he thought he was.',
    'And the night before the last log entry, the winds were over 35 knots, with rough seas.':
        'And the night before the last log entry, the winds were over thirty-five knots, with rough seas.',
    'In 1885, her last captain, Gilman Parker, ran her onto a reef off Haiti on purpose…':
        'In eighteen eighty-five, her last captain, Gilman Parker, ran her onto a reef off Haiti on purpose,',
    '…in an insurance fraud.': 'in an insurance fraud.',
    'In 2001, the author Clive Cussler announced he had found her wreck there.':
        'In two thousand and one, the author Clive Cussler announced he had found her wreck there.',
    '…and more than 150 years later, we are still asking why.': 'and more than a hundred and fifty years later, we are still asking why.',
    'Whatever it was, ten people chose to leave a ship that was still sailing…':
        'Whatever it was, ten people chose to leave a ship that was still sailing,',
}


def SFX(tr, G):
    tr.wind([(0, 0.7), (G('c02', 0), 0.25), (G('c05', 0), 0.5), (G('c06', 0), 0.2), (G('c09', 0), 0.3), (G('c10', 0), 0.75),
             (G('c11', 0), 0.25), (G('c14', 0), 0.35), (G('c16', 0), 0.3), (G('c19', 0), 0.8), (G('c20', 0), 0.2),
             (G('c22', 0), 0.4), (G('c25', 0), 0.85), (G('c26', 0), 0.3), (G('c27', 0), 0.75), (G('c27', 18.0), 0.3), (G('c27', 19.0), 0.0)])
    tr.waves(G('c01', 0), G('c02', 1.0), 0.35)
    tr.whoosh(G('c01', 0.0), G('c01', 1.2), 0.25, 3000, 800)
    tr.snaps(G('c01', 0.5), G('c01', 11.0), 16, 0.12)
    tr.boom(G('c01', 4.5), 0.45)
    tr.whoosh(G('c02', 0.0), G('c02', 4.0), 0.1, 300, 1200)
    tr.waves(G('c03', 0), G('c03', 9.0), 0.2)
    tr.boom(G('c03', 4.5), 0.3)
    tr.rumble(G('c04', 0.5), G('c04', 3.0), 0.3)
    tr.boom(G('c04', 1.0), 0.4)
    tr.whoosh(G('c04', 4.6), G('c04', 6.0), 0.12, 400, 1600)
    tr.boom(G('c04', 7.5), 0.3)
    tr.waves(G('c05', 0), G('c05', 6.5), 0.3)
    tr.snaps(G('c05', 0.5), G('c05', 6.0), 8, 0.1)
    tr.whoosh(G('c06', 0.3), G('c06', 6.0), 0.1, 200, 1200)
    tr.boom(G('c06', 3.5), 0.25)
    tr.snaps(G('c07', 0.3), G('c07', 4.0), 50, 0.12)
    tr.boom(G('c07', 4.5), 0.3)
    tr.whoosh(G('c08', 1.0), G('c08', 5.0), 0.1, 300, 1400)
    tr.whoosh(G('c09', 0.0), G('c09', 4.5), 0.12, 200, 1200)
    tr.boom(G('c09', 4.5), 0.3)
    tr.waves(G('c10', 0), G('c10', 9.0), 0.3)
    tr.boom(G('c10', 4.5), 0.45)
    for k in (0.3, 3.0, 5.5):
        tr.boom(G('c11', k), 0.18)
    tr.boom(G('c11', 8.0), 0.45)
    tr.gurgle(G('c12', 0.3), G('c12', 3.5), 0.22)
    tr.snaps(G('c12', 7.5), G('c12', 8.3), 8, 0.3)
    tr.boom(G('c12', 7.5), 0.3)
    tr.snaps(G('c13', 0.5), G('c13', 1.2), 6, 0.25)
    for k in (4.8, 5.8, 6.8):
        tr.boom(G('c13', k), 0.22)
    tr.whoosh(G('c14', 0.0), G('c14', 3.0), 0.1, 1500, 400)
    tr.boom(G('c14', 4.0), 0.3)
    tr.waves(G('c15', 0), G('c15', 9.0), 0.25)
    tr.whoosh(G('c16', 0.0), G('c16', 3.0), 0.1, 400, 1600)
    tr.boom(G('c16', 9.0), 0.35)
    tr.boom(G('c17', 0.3), 0.35)
    tr.boom(G('c17', 9.0), 0.4)
    tr.whoosh(G('c18', 0.0), G('c18', 2.0), 0.08, 500, 2000)
    tr.boom(G('c18', 5.0), 0.25)
    for k in range(4):
        tr.boom(G('c19', 0.5 + k * 0.9), 0.35)
    tr.rumble(G('c19', 0.3), G('c19', 4.5), 0.3)
    tr.waves(G('c19', 0), G('c19', 10.0), 0.25)
    tr.boom(G('c20', 8.4), 0.9)
    tr.crackle(G('c20', 8.4), G('c21', 2.4), 0.3)
    tr.whoosh(G('c20', 8.2), G('c20', 9.3), 0.4, 200, 3000)
    tr.rumble(G('c21', 0.0), G('c21', 3.0), 0.25)
    tr.whoosh(G('c22', 0.0), G('c22', 6.0), 0.12, 300, 1200)
    tr.boom(G('c22', 10.5), 0.25)
    tr.snaps(G('c23', 6.0), G('c23', 9.5), 30, 0.08)
    tr.boom(G('c23', 0.5), 0.3)
    tr.gurgle(G('c24', 6.5), G('c24', 11.0), 0.22)
    tr.wind([(0, 0), (G('c24', 10.5), 0), (G('c24', 11.5), 0.6), (G('c24', 14.0), 0.4), (G('c25', 0.5), 0)])
    tr.waves(G('c25', 0), G('c25', 13.5), 0.35)
    tr.rumble(G('c25', 0.0), G('c25', 4.0), 0.25)
    tr.boom(G('c25', 7.0), 0.4)
    tr.boom(G('c26', 3.5), 0.35)
    tr.rumble(G('c26', 3.5), G('c26', 6.0), 0.2)
    tr.waves(G('c27', 0), G('c27', 19.0), 0.3)
    tr.whoosh(G('c27', 0.0), G('c27', 5.0), 0.15, 1500, 300)
    tr.boom(G('c27', 5.0), 0.35)
