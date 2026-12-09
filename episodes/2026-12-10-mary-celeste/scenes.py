"""Episode: The Mary Celeste, 1872: a ship found sailing with nobody aboard.
Visuals: a drawn empty brigantine at dusk, the real 1861 painting of the ship (as 'Amazon', cropped to the bow,
sails and sea only), Atlantic route maps, a top-down deck plan with the missing lifeboat, a hold cross-section,
the real NASA satellite image of the Azores (Santa Maria island), a chronometer diagram.
No people, no figures, no animals or birds: the ten aboard are only ever a number."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

HERE_EP = os.path.dirname(os.path.abspath(__file__))
PHOTO_DIR = os.path.join(HERE_EP, '..', '..', 'photos', '2026-12-10-mary-celeste')
PHOTO_SHIP = os.path.join(PHOTO_DIR, 'amazon-1861-bow.jpg')
PHOTO_AZORES = os.path.join(PHOTO_DIR, 'azores-satellite.jpg')

RED = (255, 90, 70)
SAIL = (204, 194, 172)
SAIL_D = (160, 150, 132)
HULL = (30, 26, 25)
WOOD = (120, 92, 62)
NY = (-74.0, 40.7)
GENOA = (8.93, 44.41)
GIB = (-5.35, 36.14)
SMARIA = (-25.1, 36.97)
FOUND = (-17.25, 38.33)  # position recorded by the Dei Gratia, 38°20'N 17°15'W


def fit_font(d, s, maxw, start=150):
    size = start
    while size > 40:
        f = font('InterDisplay-Black.otf', size)
        if d.textlength(s, font=f) <= maxw:
            return f
        size -= 6
    return font('InterDisplay-Black.otf', 40)


def shadow_text(d, xy, s, f, fill, a=1.0, anchor='mm'):
    if a <= 0:
        return
    x, y = xy
    for dx, dy in ((4, 4), (-2, 3), (3, -2)):
        d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, int(200 * a)), anchor=anchor)
    d.text((x, y), s, font=f, fill=fill + (int(255 * a),), anchor=anchor)


def pop(t, t0, size, dur=0.25):
    sc = 1 + 0.4 * (1 - ease(ramp(t, t0, t0 + dur)))
    return font('InterDisplay-Black.otf', int(size * sc))


# ---------- sky, sea and fog ----------
def dusk_sky(img, t, ymax=1000, moon=(820, 330)):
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
        k = min(i / 400, 1)
        d.rectangle([0, y0 + i, W, y0 + i + 6], fill=(int(lerp(40, 10, k)), int(lerp(54, 20, k)), int(lerp(72, 36, k))))
    for j in range(16):
        yy = y0 + 8 + (j ** 1.55) * 9
        if yy > ybot:
            break
        amp, ph = 3 + j * 0.9, t * (1.2 + 0.08 * j) + j * 1.7
        pts = [(x, yy + amp * math.sin(x / (60 + 9 * j) + ph)) for x in range(-20, W + 40, 24)]
        d.line(pts, fill=(150, 175, 200, 40 + 4 * j), width=2 + j // 5)


def front_water(img, t, wl, alpha=255):
    """Water in front of the hull, hiding the part below the waterline."""
    d = ImageDraw.Draw(img, 'RGBA')
    pts = [(x, wl + 6 * math.sin(x / 70 + t * 2.2) + 4 * math.sin(x / 31 - t * 3.1)) for x in range(-20, W + 40, 16)]
    d.polygon(pts + [(W + 40, wl + 120), (-20, wl + 120)], fill=(34, 48, 66, alpha))
    d.line(pts, fill=(190, 210, 230, 120), width=3)
    for i in range(1, 6):
        d.rectangle([0, wl + 100 + i * 10, W, wl + 110 + i * 10], fill=(34, 48, 66, alpha))


def fog(img, t, y0=700, y1=1150, a=1.0):
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(7):
        y = lerp(y0, y1, i / 6)
        x = ((t * (30 + 9 * i) + i * 260) % (W + 900)) - 450
        d.ellipse([x - 520, y - 46, x + 520, y + 46], fill=(170, 185, 200, int(20 * a)))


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
    # rigging behind the sails
    line([(150, -640), (560, -150)], rig, 2)
    line([(-110, -660), (150, -560)], rig, 2)
    line([(-110, -660), (-330, -80)], rig, 2)
    line([(150, -640), (40, -75)], rig, 2)
    # masts and bowsprit
    line([(150, -70), (150, -645)], sc((90, 72, 54)), 8)
    line([(-110, -70), (-110, -665)], sc((90, 72, 54)), 8)
    line([(350, -85), (570, -152)], sc((90, 72, 54)), 7)
    # gaff mainsail
    poly([(-110, -555), (-385, -615), (-420, -135), (-110, -125)], sc(SAIL_D))
    for u in (0.25, 0.5, 0.75):
        line([(lerp(-110, -385, u), lerp(-555, -615, u)), (lerp(-110, -420, u), lerp(-125, -135, u))], sc((140, 130, 114)), 2)
    line([(-110, -555), (-390, -618)], sc((90, 72, 54)), 5)
    line([(-110, -125), (-430, -132)], sc((90, 72, 54)), 5)
    # headsails
    poly([(150, -560), (555, -150), (360, -100)], sc(SAIL))
    poly([(150, -470), (470, -126), (300, -92)], sc(SAIL_D))
    # square sails on the foremast
    flap = math.sin(t * 7) * 18 * torn
    poly([(150 - 145, -330), (150 + 145, -330), (150 + 160, -130), (150 + 60, -165 + flap * 0.4), (150 - 20, -128),
          (150 - 90, -170 - flap * 0.3), (150 - 160, -130)], sc(SAIL))
    if torn > 0:
        # a torn corner flapping loose
        poly([(150 + 160, -130), (150 + 200 + flap, -95 + flap * 0.5), (150 + 120, -150)], sc(SAIL_D))
    poly([(150 - 118, -462), (150 + 118, -462), (150 + 138, -340), (150 - 138, -340)], sc(SAIL))
    for y in (-330, -462, -578):
        hw = {-330: 150, -462: 122, -578: 98}[y]
        line([(150 - hw, y), (150 + hw, y)], sc((90, 72, 54)), 6)
    if torn < 0.5:
        poly([(150 - 95, -578), (150 + 95, -578), (150 + 112, -472), (150 - 112, -472)], sc(SAIL))
    else:
        # topgallant blown out: only shreds hang from the yard
        for i, x0 in enumerate((-80, -30, 30, 75)):
            L = 60 + 25 * (i % 2)
            sw_ = 10 * math.sin(t * 5 + i)
            poly([(150 + x0 - 12, -578), (150 + x0 + 12, -578), (150 + x0 + sw_ + 4, -578 + L), (150 + x0 + sw_ - 6, -578 + L - 10)], sc(SAIL_D))
    for y in (-330, -462):
        line([(150 - 140, y + 60), (150 + 140, y + 62)], sc((180, 170, 150)), 2)
    # hull
    hull = [(-335, -78), (-300, 25), (-200, 38), (200, 38), (300, 12), (362, -88), (250, -80), (0, -72), (-200, -74)]
    poly(hull, sc(HULL))
    line([(-335, -78), (-200, -74), (0, -72), (250, -80), (362, -88)], sc((96, 84, 70)), 6)
    line([(-335, -96), (-200, -90), (0, -88), (250, -96), (356, -104)], sc((70, 60, 50)), 4)
    for x in range(-320, 350, 40):
        line([(x, -90 - (8 if x > 240 else 0)), (x, -74 - (6 if x > 240 else 0))], sc((70, 60, 50)), 3)
    line([(-320, -40), (330, -46)], sc((52, 46, 42)), 3)
    return img


def ghost_ship_scene(t, s, cx=540, wl=1110, moon=(840, 560)):
    img = dusk_sky(Image.new('RGB', (W, H), BG), t, wl - 20, moon)
    sea(img, t, wl - 40)
    fog(img, t, wl - 420, wl - 60, 1.0)
    roll = 3.2 * math.sin(t * 1.25)
    bob = 7 * math.sin(t * 1.25 + 0.8)
    img = ship(img, cx, wl + bob, s, roll, t, torn=1.0, light=0.95)
    front_water(img, t, wl + 6)
    fog(img, t * 1.3 + 7, wl - 200, wl + 40, 1.4)
    return img


# ---------- S1: hook ----------
def s1(t):
    s = 0.78 + 0.03 * t
    img = ghost_ship_scene(t, s)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.6:
        f = fit_font(d, 'NOBODY ABOARD', 1000, 150)
        shadow_text(d, (W / 2, 330), 'NOBODY ABOARD', f, WHITE)
        shadow_text(d, (W / 2, 440), 'STILL SAILING · 1872', F_MED, AMBER)
    else:
        shadow_text(d, (W / 2, 330), '10 PEOPLE', pop(t, 2.6, 150), WHITE)
        shadow_text(d, (W / 2, 440), 'GONE', pop(t, 2.75, 72), RED, ramp(t, 2.75, 2.9))
    top_label(img, 'UNEXPLAINED FILES #16')
    return img

CAPS1 = [(0, 5.0, 'In 1872, a ship was found sailing with nobody aboard.', ['1872,', 'sailing', 'nobody', 'aboard.'])]


# ---------- S2: the real ship (1861 painting, cropped to bow and sails) ----------
def s2(t):
    img = photo(PHOTO_SHIP, t, 5.0, zoom=(1.0, 1.14), pan=(0.38, 0.5, 0.62, 0.62), top=0, dim=0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(0, 620, 8):
        d.rectangle([0, y, W, y + 8], fill=(7, 11, 20, int(235 * min(1, (620 - y) / 160))))
    shadow_text(d, (W / 2, 315), 'MARY CELESTE', fit_font(d, 'MARY CELESTE', 960, 140), WHITE)
    shadow_text(d, (W / 2, 420), 'PAINTED IN 1861,', F_MED, AMBER)
    shadow_text(d, (W / 2, 500), 'WHEN SHE WAS NAMED AMAZON', F_LABEL, WHITE)
    a = ramp(t, 2.3, 2.45)
    if a > 0:
        n = int(lerp(0, 1700, ease(ramp(t, 2.3, 3.6))))
        d.rounded_rectangle([170, 930, 910, 1170], 24, fill=(7, 11, 20, int(200 * a)))
        shadow_text(d, (W / 2, 1010), f'≈{n:,} BARRELS', pop(t, 2.3, 92), WHITE, a)
        shadow_text(d, (W / 2, 1105), 'OF ALCOHOL', F_MED, AMBER, a)
    top_label(img, 'THE SHIP')
    return img

CAPS2 = [(0, 5.0, 'She was the Mary Celeste, carrying 1,700 barrels of alcohol.', ['Mary', 'Celeste,', '1,700', 'alcohol.'])]


# ---------- S3: route map, New York to Genoa ----------
ROUTE = [NY, (-60, 39.6), (-45, 38.4), (-32, 37.3), SMARIA, (-15, 36.4), (-9.5, 36.1), GIB, (0, 37.2), (5, 40.5), GENOA]


def route_pts(cam, upto=1.0):
    pts = [tuple(map(float, cam.xy(lo, la))) for lo, la in ROUTE]
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = sum(seg) * upto
    out = [pts[0]]
    for i, sl in enumerate(seg):
        if L >= sl:
            out.append(pts[i + 1]); L -= sl
        else:
            q = L / sl
            out.append((lerp(pts[i][0], pts[i + 1][0], q), lerp(pts[i][1], pts[i + 1][1], q)))
            break
    return out


def dashed(d, pts, fill, w=6, on=22, off=14):
    acc = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.dist((x0, y0), (x1, y1))
        p = 0
        while p < L:
            q = min(p + on, L)
            if (acc + p) % (on + off) < on or True:
                d.line([lerp(x0, x1, p / L), lerp(y0, y1, p / L), lerp(x0, x1, q / L), lerp(y0, y1, q / L)], fill=fill, width=w)
            p += on + off
        acc += L


def city(d, cam, ll, name, side='r', col=WHITE):
    x, y = map(float, cam.xy(*ll))
    d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=col)
    if side == 'r':
        d.text((x + 20, y), name, font=F_LABEL, fill=col, anchor='lm')
    elif side == 'l':
        d.text((x - 20, y), name, font=F_LABEL, fill=col, anchor='rm')
    else:
        d.text((x, y + 40), name, font=F_LABEL, fill=col, anchor='mm')


def s3(t):
    img = Image.new('RGB', (W, H), BG)
    k = ease(ramp(t, 0.0, 3.0))
    cam = Cam(lerp(-62, -33, k), lerp(40, 39, k), lerp(26, 13.2, k), cy=820)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    azores(d, cam)
    dashed(d, route_pts(cam, 1.0), (150, 160, 175, 150), 4)
    prog = route_pts(cam, 0.56 * ease(ramp(t, 0.6, 5.5)))
    if len(prog) > 1:
        d.line(prog, fill=AMBER, width=7)
    x, y = prog[-1]
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=AMBER)
    city(d, cam, NY, 'NEW YORK', 'b')
    city(d, cam, GENOA, 'GENOA', 'l', CYAN)
    ax, ay = map(float, cam.xy(-28, 38.6))
    d.text((ax, ay - 40), 'AZORES', font=F_SMALL, fill=GREY, anchor='mm')
    shadow_text(d, (W / 2, 320), '7 NOVEMBER 1872', fit_font(d, '7 NOVEMBER 1872', 980, 120), WHITE)
    shadow_text(d, (W / 2, 425), 'NEW YORK → GENOA, ITALY', F_LABEL, AMBER)
    a = ramp(t, 2.8, 2.95)
    if a > 0:
        d.rounded_rectangle([140, 1000, 940, 1240], 24, fill=(7, 11, 20, int(215 * a)))
        shadow_text(d, (W / 2, 1075), '10 ABOARD', pop(t, 2.8, 100), WHITE, a)
        shadow_text(d, (W / 2, 1170), 'CAPTAIN · WIFE · DAUGHTER, 2 · 7 CREW', F_LABEL, AMBER, ramp(t, 3.0, 3.2))
    top_label(img, 'THE VOYAGE')
    return img

CAPS3 = [(0, 6.5, 'She left New York with ten people aboard.', ['New', 'York', 'ten', 'people'])]


# the Azores islands (approximate centres and sizes), since the base map has no islands this small
AZ = [(-25.1, 36.97, 0.10), (-25.5, 37.78, 0.22), (-27.2, 38.71, 0.14), (-28.0, 39.05, 0.06), (-28.05, 38.65, 0.16),
      (-28.35, 38.46, 0.16), (-28.7, 38.58, 0.09), (-31.2, 39.44, 0.08), (-31.1, 39.70, 0.04)]


def azores(d, cam):
    for lo, la, r in AZ:
        x, y = map(float, cam.xy(lo, la))
        rx = max(4, r * cam.s * cam.c * (2.2 if r > 0.13 else 1.2))
        ry = max(4, r * cam.s * 0.7)
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=LAND, outline=COAST, width=2)


# ---------- S4: found adrift ----------
def s4(t):
    img = Image.new('RGB', (W, H), BG)
    k = ease(ramp(t, 0.0, 4.5))
    cam = Cam(lerp(-20.5, -19.5, k), 38.2, lerp(46, 52, k), cy=780)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    azores(d, cam)
    ax, ay = map(float, cam.xy(-28.2, 37.7))
    d.text((ax, ay + 20), 'AZORES', font=F_LABEL, fill=GREY, anchor='mm')
    px, py = map(float, cam.xy(-7.9, 39.9))
    d.text((W - 24, py), 'PORTUGAL', font=F_LABEL, fill=GREY, anchor='rm')
    fx, fy = map(float, cam.xy(*FOUND))
    # Dei Gratia's track arriving from the west
    kd = ease(ramp(t, 0.3, 2.6))
    sx, sy = -40, fy - 160
    ex, ey = fx - 40, fy - 20
    d.line([sx, sy, lerp(sx, ex, kd), lerp(sy, ey, kd)], fill=CYAN, width=6)
    if kd > 0.2:
        d.text((lerp(sx, ex, 0.72), lerp(sy, ey, 0.72) - 42), 'DEI GRATIA', font=F_LABEL, fill=CYAN, anchor='mm')
    q = (t % 0.9) / 0.9
    r = 24 + 56 * q
    d.ellipse([fx - r, fy - r, fx + r, fy + r], outline=AMBER + (int(255 * (1 - q)),), width=6)
    d.ellipse([fx - 12, fy - 12, fx + 12, fy + 12], fill=AMBER)
    d.text((fx + 30, fy + 50), 'MARY CELESTE', font=F_LABEL, fill=AMBER, anchor='lm')
    # distance from the Azores (Santa Maria)
    a = ramp(t, 2.6, 2.8)
    if a > 0:
        smx, smy = map(float, cam.xy(*SMARIA))
        kk = ease(ramp(t, 2.6, 3.6))
        d.line([smx, smy + 110, lerp(smx, fx, kk), lerp(smy + 110, fy + 110, kk)], fill=WHITE + (int(220 * a),), width=4)
        n = int(lerp(0, 400, kk))
        shadow_text(d, ((smx + fx) / 2, (smy + fy) / 2 + 170), f'≈{n} MILES', F_MED, WHITE, a)
    shadow_text(d, (W / 2, 320), 'DECEMBER 1872', fit_font(d, 'DECEMBER 1872', 980, 120), WHITE)
    shadow_text(d, (W / 2, 425), 'FOUND ADRIFT, SAILS PARTLY SET', F_LABEL, AMBER)
    top_label(img, 'FOUND')
    return img

CAPS4 = [(0, 5.5, 'Weeks later, she was found adrift, 400 miles east of the Azores.', ['adrift,', '400', 'miles', 'Azores.'])]


# ---------- S5: deck plan, what was there and what wasn't ----------
def hull_plan(cx, top, bot, hw):
    pts = []
    for i in range(21):
        u = i / 20
        y = lerp(top, bot, u)
        w = hw * (math.sin(min(u / 0.45, 1) * math.pi / 2) ** 0.8) * (1 - 0.18 * max(0, (u - 0.75) / 0.25))
        pts.append((cx + w, y))
    return pts + [(2 * cx - x, y) for x, y in pts[::-1]]


def boat_shape(cx, cy, hw, hh):
    pts = []
    for i in range(17):
        a = math.pi * i / 16
        pts.append((cx + hw * math.sin(a), cy - hh * math.cos(a) * (1.0 if i < 8 else 0.85)))
    return pts + [(2 * cx - x, y) for x, y in pts[::-1]]


def tick(d, x, y, ok, a=1.0, sz=26):
    if ok:
        d.line([(x - sz, y), (x - sz * 0.3, y + sz * 0.7), (x + sz, y - sz * 0.8)], fill=(120, 220, 140, int(255 * a)), width=9)
    else:
        d.line([(x - sz, y - sz), (x + sz, y + sz)], fill=RED + (int(255 * a),), width=9)
        d.line([(x - sz, y + sz), (x + sz, y - sz)], fill=RED + (int(255 * a),), width=9)


def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    z = 1 + 0.04 * t
    cx, top, bot = 540, 560, 1230
    hp = hull_plan(cx, top, bot, 190 * z)
    d.polygon(hp, fill=(96, 74, 52))
    for i in range(-8, 9):
        x = cx + i * 22 * z
        d.line([x, top + 70, x, bot - 8], fill=(84, 64, 44), width=2)
    d.line(hp + [hp[0]], fill=(150, 120, 86), width=6)
    for my in (690, 950):
        d.ellipse([cx - 16, my - 16, cx + 16, my + 16], fill=(60, 46, 34))
    d.rectangle([cx - 45, 760, cx + 45, 820], fill=(64, 50, 36))              # fore hatch
    d.rectangle([cx - 55, 845, cx + 55, 925], fill=(64, 50, 36))              # main hatch
    d.rectangle([cx - 80, 1030, cx + 80, 1150], fill=(70, 56, 42))            # cabin
    d.text((cx, 1090), 'CABIN', font=F_SMALL, fill=(170, 150, 120), anchor='mm')
    # where the lifeboat should sit: over the main hatch
    a = ramp(t, 3.2, 3.35)
    if a > 0:
        bl = boat_shape(cx, 885, 70, 120)
        blink = 0.55 + 0.45 * math.sin(t * 9)
        for i in range(0, len(bl) - 1, 2):
            d.line([bl[i], bl[i + 1]], fill=RED + (int(255 * a * blink),), width=7)
        shadow_text(d, (cx + 250, 885), 'LIFEBOAT', F_MED, RED, a)
        shadow_text(d, (cx + 250, 955), 'GONE', pop(t, 3.2, 72), RED, a)
    rows = [('6 MONTHS OF FOOD & WATER', 0.2, True), ('BELONGINGS LEFT BEHIND', 1.4, True), ('THE LIFEBOAT', 3.2, False)]
    for i, (txt, t0, ok) in enumerate(rows):
        aa = ramp(t, t0, t0 + 0.15)
        if aa > 0:
            y = 280 + i * 85
            tick(d, 150, y, ok, aa)
            d.text((210, y), txt, font=pop(t, t0, 58), fill=(WHITE if ok else RED) + (int(255 * aa),), anchor='lm')
    top_label(img, 'WHAT THE BOARDING PARTY FOUND')
    return img

CAPS5 = [(0, 6.0, 'Food and water for six months. But the lifeboat was gone.', ['six', 'months.', 'lifeboat', 'gone.'])]


# ---------- S6: hold cross-section: water and a pump taken apart ----------
def section(img, t, level=0.0, deck_y=600, pump_apart=0.0, show_rod=True):
    d = ImageDraw.Draw(img, 'RGBA')
    # outside sea
    sl = deck_y + 250
    d.rectangle([0, sl, W, 1280], fill=(16, 32, 52))
    pts = [(x, sl + 6 * math.sin(x / 60 + t * 2)) for x in range(0, W + 20, 20)]
    d.line(pts, fill=(110, 160, 200, 160), width=3)
    # hull U shape
    outer, inner = [], []
    for i in range(25):
        a = math.pi * i / 24
        outer.append((540 - 330 * math.cos(a), deck_y + 560 * math.sin(a) ** 0.7))
        inner.append((540 - 300 * math.cos(a), deck_y + 18 + 520 * math.sin(a) ** 0.7))
    d.polygon(outer, fill=(70, 52, 36))
    d.polygon(inner, fill=(16, 14, 14))
    bottom = deck_y + 18 + 520
    # barrels (ends) stacked in the hold
    for r in range(4):
        y = bottom - 44 - r * 80
        hw = 300 * (math.sin(math.acos(0)) if r == 0 else 1)
        for c in range(-4, 5):
            x = 540 + c * 74 + (37 if r % 2 else 0)
            # keep inside the hull
            v = (x - 540) / 300
            if abs(v) > 0.92:
                continue
            ylim = deck_y + 18 + 520 * (1 - v * v) ** 0.35
            if y + 34 > ylim - 6 or y - 34 < deck_y + 40:
                continue
            d.ellipse([x - 34, y - 34, x + 34, y + 34], fill=(120, 80, 44), outline=(70, 46, 26), width=4)
            d.ellipse([x - 20, y - 20, x + 20, y + 20], outline=(96, 62, 34), width=3)
    # water in the hold
    if level > 0:
        wy = bottom - level
        wpts = [(x, wy + 6 * math.sin(x / 40 + t * 3)) for x in range(250, 831, 10)]
        mask = Image.new('L', (W, H), 0)
        ImageDraw.Draw(mask).polygon(inner, fill=255)
        wl = Image.new('L', (W, H), 0)
        ImageDraw.Draw(wl).polygon(wpts + [(830, H), (250, H)], fill=150)
        m = Image.fromarray(np.minimum(np.asarray(mask), np.asarray(wl)))
        img.paste(Image.new('RGB', (W, H), (40, 120, 190)), (0, 0), m)
        d = ImageDraw.Draw(img, 'RGBA')
        d.line([p for p in wpts if True], fill=(150, 210, 255, 200), width=3)
    # deck
    d.rectangle([200, deck_y - 10, 880, deck_y + 18], fill=(110, 84, 58))
    # two pumps on deck
    for i, x in enumerate((420, 660)):
        dx = pump_apart * (60 if i == 1 else 0)
        if i == 1 and pump_apart > 0:
            d.rectangle([x - 16, deck_y - 100, x + 16, deck_y - 10], fill=(80, 70, 66))
            d.rectangle([x - 8 + dx, deck_y - 150 - 40 * pump_apart, x + 8 + dx, deck_y - 60 - 40 * pump_apart], fill=(150, 140, 130))
            d.line([x - 60 - dx, deck_y - 120 - 30 * pump_apart, x + 40 - dx, deck_y - 160 - 50 * pump_apart], fill=(150, 120, 90), width=8)
            d.ellipse([x - 22 + dx * 1.6, deck_y - 30, x + 2 + dx * 1.6, deck_y - 10], fill=(150, 140, 130))
        else:
            d.rectangle([x - 16, deck_y - 100, x + 16, deck_y - 10], fill=(80, 70, 66))
            d.rectangle([x - 8, deck_y - 130, x + 8, deck_y - 100], fill=(150, 140, 130))
            d.line([x - 70, deck_y - 140, x + 10, deck_y - 120], fill=(150, 120, 90), width=8)
    if show_rod:
        d.line([500, deck_y - 18, 600, deck_y - 22], fill=(200, 190, 170), width=6)
    return img, bottom


def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.4, ymax=560)
    lev = 150 * ease(ramp(t, 0.3, 2.6))
    apart = ease(ramp(t, 3.3, 3.9))
    img, bottom = section(img, t, lev, 620, apart)
    d = ImageDraw.Draw(img, 'RGBA')
    if lev > 10:
        x = 860
        d.line([x, bottom, x, bottom - lev], fill=CYAN, width=5)
        d.line([x - 16, bottom - lev, x + 16, bottom - lev], fill=CYAN, width=5)
        d.line([x - 16, bottom, x + 16, bottom], fill=CYAN, width=5)
        d.text((x + 26, bottom - lev / 2), '3+ FT', font=F_LABEL, fill=CYAN, anchor='lm')
    if t < 3.2:
        shadow_text(d, (W / 2, 300), 'OVER 3 FEET', pop(t, 0.3, 120), WHITE)
        shadow_text(d, (W / 2, 405), 'OF WATER IN THE HOLD', F_MED, CYAN)
    else:
        shadow_text(d, (W / 2, 300), '1 PUMP', pop(t, 3.2, 130), WHITE)
        shadow_text(d, (W / 2, 405), 'TAKEN APART', F_MED, RED, ramp(t, 3.3, 3.5))
        a = ramp(t, 3.9, 4.1)
        q = (t % 0.8) / 0.8
        r = 70 + 30 * q
        d.ellipse([690 - r, 520 - r, 690 + r, 520 + r], outline=RED + (int(255 * a * (1 - q)),), width=6)
    top_label(img, 'BELOW DECK')
    return img

CAPS6 = [(0, 6.0, 'Over three feet of water in the hold. One pump taken apart.', ['three', 'feet', 'water', 'pump', 'apart.'])]


# ---------- S7: the last log entry: Santa Maria, Azores (NASA satellite image) ----------
SM_PX = (1330 / 1374, 960 / 996)   # Santa Maria in the satellite image (source fraction)
S7_ZOOM, S7_PAN, S7_TOP, S7_BOT = (1.15, 1.45), (0.55, 0.5, 1.0, 1.0), 240, 1250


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


def s7(t):
    dur = 6.5
    img = photo(PHOTO_AZORES, t, dur, zoom=S7_ZOOM, pan=S7_PAN, top=S7_TOP, bottom=S7_BOT, dim=1.0, fade=40)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 0, W, S7_TOP], fill=BG)
    x, y = photo_xy(PHOTO_AZORES, t, dur, S7_ZOOM, S7_PAN, S7_TOP, S7_BOT, *SM_PX)
    a = ramp(t, 0.8, 1.0)
    if a > 0:
        q = (t % 0.9) / 0.9
        r = 50 + 40 * q
        d.ellipse([x - r, y - r, x + r, y + r], outline=AMBER + (int(255 * a * (1 - q)),), width=6)
        d.ellipse([x - 48, y - 48, x + 48, y + 48], outline=AMBER + (int(255 * a),), width=5)
        shadow_text(d, (x - 80, y - 90), 'SANTA MARIA', F_MED, AMBER, a, anchor='rm')
        shadow_text(d, (x - 80, y - 30), 'ISLAND', F_LABEL, AMBER, a, anchor='rm')
    if t < 3.6:
        shadow_text(d, (W / 2, 330), 'LAST LOG ENTRY', fit_font(d, 'LAST LOG ENTRY', 980, 120), WHITE)
        shadow_text(d, (W / 2, 440), '25 NOVEMBER 1872', F_MED, AMBER)
    else:
        f = fit_font(d, 'NEVER SEEN AGAIN', 980, 120)
        shadow_text(d, (W / 2, 330), 'NEVER SEEN AGAIN', f, RED, ramp(t, 3.6, 3.75))
        shadow_text(d, (W / 2, 440), 'NOT ONE OF THE 10', F_MED, WHITE, ramp(t, 3.8, 4.0))
    shadow_text(d, (40, S7_BOT - 60), 'NASA SATELLITE IMAGE · AZORES', F_SMALL, GREY, 0.9, anchor='lm')
    top_label(img, 'THE AZORES')
    return img

CAPS7 = [(0, 3.6, 'Her last log entry put her near Santa Maria island.', ['last', 'log', 'Santa', 'Maria']),
         (3.6, 6.5, 'Nobody was ever seen again.', ['Nobody', 'again.'])]


# ---------- S8: the theories ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    flash = 0
    for t0 in (0.0, 0.9, 1.8, 2.7):
        if t0 <= t < t0 + 0.12:
            flash = 1 - (t - t0) / 0.12
    img = dusk_sky(img, t, 1100, None)
    sea(img, t, 1080, 1300)
    img = ship(img, 540, 1110, 0.4, 2.5 * math.sin(t * 1.4), t, 1.0, 0.8)
    front_water(img, t, 1112)
    d = ImageDraw.Draw(img, 'RGBA')
    if flash > 0:
        d.rectangle([0, 0, W, H], fill=(220, 230, 255, int(90 * flash)))
    words = [('PIRATES?', CYAN), ('MUTINY?', WHITE), ('EXPLODING ALCOHOL?', AMBER), ('SEA MONSTERS?', WHITE)]
    for i, (w_, col) in enumerate(words):
        t0 = i * 0.9
        a = ramp(t, t0, t0 + 0.12)
        if a > 0:
            f = fit_font(d, w_, 980, 110)
            sc = 1 + 0.4 * (1 - ease(ramp(t, t0, t0 + 0.2)))
            f = font('InterDisplay-Black.otf', int(f.size * sc))
            shadow_text(d, (W / 2, 340 + i * 150), w_, f, col, a)
    top_label(img, 'THE THEORIES')
    return img

CAPS8 = [(0, 5.0, 'Pirates? Mutiny? Exploding alcohol? Sea monsters?', ['Pirates?', 'Mutiny?', 'Sea', 'monsters?'])]


# ---------- S9: a scientific explanation: a bad clock and a clogged pump ----------
def chronometer(d, cx, cy, r, t, a=1.0):
    d.ellipse([cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18], fill=(150, 120, 70, int(255 * a)))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(236, 230, 214, int(255 * a)))
    for i in range(12):
        ang = math.pi * 2 * i / 12
        d.line([cx + r * 0.82 * math.sin(ang), cy - r * 0.82 * math.cos(ang), cx + r * 0.95 * math.sin(ang), cy - r * 0.95 * math.cos(ang)],
               fill=(40, 34, 30, int(255 * a)), width=5)
    hm = t * 4.5
    hh = t * 0.6
    d.line([cx, cy, cx + r * 0.78 * math.sin(hm), cy - r * 0.78 * math.cos(hm)], fill=(30, 26, 24, int(255 * a)), width=6)
    d.line([cx, cy, cx + r * 0.5 * math.sin(hh), cy - r * 0.5 * math.cos(hh)], fill=(30, 26, 24, int(255 * a)), width=9)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=RED + (int(255 * a),))


def ship_marker(d, x, y, col, a=1.0):
    d.polygon([(x - 34, y - 10), (x + 40, y - 10), (x + 24, y + 14), (x - 26, y + 14)], fill=col + (int(255 * a),))
    d.line([x, y - 10, x, y - 64], fill=col + (int(255 * a),), width=4)
    d.polygon([(x + 3, y - 60), (x + 3, y - 18), (x + 34, y - 22)], fill=col + (int(200 * a),))


def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sw = 3.9
    if t < sw:
        chronometer(d, 540, 640, 150, t)
        d.text((540, 830), 'SHIP’S CHRONOMETER', font=F_LABEL, fill=GREY, anchor='mm')
        # sea strip with two positions
        d.rectangle([0, 950, W, 1230], fill=(14, 30, 50))
        for j in range(4):
            y = 985 + j * 60
            d.line([(x, y + 6 * math.sin(x / 50 + t * 2 + j)) for x in range(0, W + 20, 20)], fill=(70, 110, 150, 120), width=2)
        k = ease(ramp(t, 0.8, 2.4))
        xt = 800
        xa = lerp(800, 280, k)
        ship_marker(d, xt, 1080, (150, 160, 175), 0.8)
        d.text((xt, 1150), 'WHERE HE THOUGHT', font=F_SMALL, fill=GREY, anchor='mm')
        ship_marker(d, xa, 1080, AMBER)
        if k > 0.95:
            d.text((xa, 1150), 'WHERE SHE WAS', font=F_SMALL, fill=AMBER, anchor='mm')
        if k > 0.05:
            d.line([xa + 50, 1010, xt - 50, 1010], fill=WHITE, width=4)
            n = int(lerp(0, 120, k))
            shadow_text(d, ((xa + xt) / 2, 975), f'≈{n} MILES OFF', F_MED, WHITE)
        shadow_text(d, (W / 2, 300), 'A FAULTY CLOCK?', fit_font(d, 'A FAULTY CLOCK?', 980, 120), WHITE)
        top_label(img, 'ONE THEORY')
        return img
    tt = t - sw
    lev = lerp(60, 260, ease(ramp(tt, 0.2, 2.6)))
    img, bottom = section(img, t, lev, 640, 0.0, show_rod=False)
    d = ImageDraw.Draw(img, 'RGBA')
    q = (t % 0.8) / 0.8
    r = 60 + 26 * q
    d.ellipse([660 - r, 540 - r, 660 + r, 540 + r], outline=RED + (int(255 * (1 - q)),), width=6)
    shadow_text(d, (760, 540), 'CLOGGED?', F_LABEL, RED, 1.0, anchor='lm')
    shadow_text(d, (W / 2, 290), 'SINKING?', pop(tt, 0.0, 130), WHITE)
    shadow_text(d, (W / 2, 395), 'OR DID IT ONLY SEEM SO?', F_MED, AMBER, ramp(tt, 0.4, 0.6))
    top_label(img, 'ONE THEORY')
    return img

CAPS9 = [(0, 3.9, 'Maybe a faulty clock put them 120 miles off course,', ['faulty', 'clock', '120', 'miles']),
         (3.9, 7.5, 'and a clogged pump made her seem to be sinking.', ['clogged', 'pump', 'sinking.'])]


# ---------- S10: loop back to the empty ship + end ----------
def s10(t):
    s = lerp(0.9, 0.74, ease(ramp(t, 0, 5.5)))
    img = ghost_ship_scene(t + 3, s)
    d = ImageDraw.Draw(img, 'RGBA')
    fo = 1 - ramp(t, 5.4, 5.7)
    if t < 2.6:
        f = fit_font(d, 'SHE DIDN’T SINK', 1000, 140)
        shadow_text(d, (W / 2, 330), 'SHE DIDN’T SINK', f, WHITE, ramp(t, 0.2, 0.35) * fo)
    else:
        f = fit_font(d, 'SO WHY LEAVE?', 1000, 140)
        shadow_text(d, (W / 2, 330), 'SO WHY LEAVE?', f, AMBER, ramp(t, 2.6, 2.8) * fo)
    top_label(img, 'STILL UNSOLVED', fo)
    a2 = ramp(t, 5.8, 6.2)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, 5.5, 'So why would ten people leave a ship that was still sailing?', ['ten', 'people', 'still', 'sailing?'])]


SCENES = [
    ('s01', s1, 5.0, CAPS1),
    ('s02', s2, 5.0, CAPS2),
    ('s03', s3, 6.5, CAPS3),
    ('s04', s4, 5.5, CAPS4),
    ('s05', s5, 6.0, CAPS5),
    ('s06', s6, 6.0, CAPS6),
    ('s07', s7, 6.5, CAPS7),
    ('s08', s8, 5.0, CAPS8),
    ('s09', s9, 7.5, CAPS9),
    ('s10', s10, 11.5, CAPS10),
]

OUTRO = 'Panic, or something stranger? Comment below, and follow for a new mystery every day.'

SPOKEN = {
    'In 1872, a ship was found sailing with nobody aboard.': 'In eighteen seventy-two, a ship was found sailing with nobody aboard.',
    'She was the Mary Celeste, carrying 1,700 barrels of alcohol.': 'She was the Mary Celeste, carrying seventeen hundred barrels of alcohol.',
    'Weeks later, she was found adrift, 400 miles east of the Azores.': 'Weeks later, she was found adrift, four hundred miles east of the Azores.',
    'Maybe a faulty clock put them 120 miles off course,': 'Maybe a faulty clock put them a hundred and twenty miles off course,',
}


def SFX(tr, G):
    tr.wind([(0, 0.7), (G('s02', 0), 0.35), (G('s03', 0), 0.2), (G('s05', 0), 0.25), (G('s07', 0), 0.3),
             (G('s08', 0), 0.8), (G('s09', 0), 0.3), (G('s10', 0), 0.75), (G('s10', 11.0), 0.3), (G('s10', 11.5), 0.0)])
    tr.waves(G('s01', 0), G('s03', 0.5), 0.35)
    tr.waves(G('s06', 0), G('s07', 0.5), 0.25)
    tr.waves(G('s08', 0), G('s10', 11.5), 0.3)
    tr.whoosh(G('s01', 0.0), G('s01', 1.0), 0.25, 3000, 800)
    tr.boom(G('s01', 2.6), 0.45)
    tr.snaps(G('s01', 0.5), G('s01', 4.5), 10, 0.12)
    tr.whoosh(G('s02', 0.0), G('s02', 1.2), 0.12, 400, 1600)
    tr.boom(G('s02', 2.3), 0.3)
    tr.whoosh(G('s03', 0.0), G('s03', 3.0), 0.15, 200, 1500)
    tr.boom(G('s03', 2.8), 0.3)
    tr.whoosh(G('s04', 0.3), G('s04', 2.6), 0.12, 300, 1200)
    tr.boom(G('s04', 2.6), 0.25)
    tr.boom(G('s05', 0.2), 0.2)
    tr.boom(G('s05', 1.4), 0.2)
    tr.boom(G('s05', 3.2), 0.45)
    tr.gurgle(G('s06', 0.3), G('s06', 2.8), 0.2)
    tr.snaps(G('s06', 3.3), G('s06', 3.8), 8, 0.3)
    tr.boom(G('s06', 3.2), 0.35)
    tr.whoosh(G('s07', 0.0), G('s07', 2.0), 0.12, 1500, 400)
    tr.boom(G('s07', 3.6), 0.45)
    for k in range(4):
        tr.boom(G('s08', k * 0.9), 0.35)
    tr.rumble(G('s08', 0.0), G('s08', 5.0), 0.3)
    tr.snaps(G('s09', 0.2), G('s09', 3.8), 40, 0.1)
    tr.boom(G('s09', 3.9), 0.35)
    tr.gurgle(G('s09', 4.0), G('s09', 7.0), 0.22)
    tr.whoosh(G('s10', 0.0), G('s10', 5.0), 0.15, 1500, 300)
    tr.snaps(G('s10', 0.5), G('s10', 5.0), 10, 0.12)
