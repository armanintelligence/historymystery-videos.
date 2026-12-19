"""Long video: The Bermuda Triangle, the full story (1920x1080). Build with HM_FORMAT=long.
Visuals: maps of the western Atlantic with the Triangle (Miami, Bermuda, San Juan), drawn aircraft seen from above
and ship silhouettes (objects only), a drawn compass and fuel gauge, generic drawn newspaper and book pages (not the
real ones), quote cards, shipping lanes, storm tracks, a seabed cross-section, and real public-domain images:
NOAA satellite image of Hurricane Andrew, NASA infrared image of the Gulf Stream (from the Short), NASA MODIS image of
Gulf Stream temperature, NASA/USGS photo of Bimini and the Great Bahama Bank, and an ISS photo of Barbados.
No people, no figures, no animals or birds: the crews are only ever a number or a dot."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

assert W == 1920, 'build with HM_FORMAT=long'
VB = 830
HERE_EP = os.path.dirname(os.path.abspath(__file__))
PH_S = os.path.join(HERE_EP, '..', '..', 'photos', '2026-12-14-bermuda-triangle')
PH_L = os.path.join(HERE_EP, '..', '..', 'photos', '2026-12-20-bermuda-triangle-long')
PHOTO_HUR = os.path.join(PH_S, 'hurricane-andrew-1992.jpg')
PHOTO_GSIR = os.path.join(PH_S, 'gulf-stream-infrared.jpg')
PHOTO_GST = os.path.join(PH_L, 'gulf-stream-temperature.jpg')
PHOTO_BIMINI = os.path.join(PH_L, 'bimini.jpg')
PHOTO_BARB = os.path.join(PH_L, 'barbados-iss.jpg')

RED = (255, 80, 70)
GREEN = (120, 220, 140)
MIAMI = (-80.19, 25.76)
BERMUDA = (-64.78, 32.30)
SANJUAN = (-66.11, 18.47)
FTL = (-80.14, 26.12)
BARBADOS = (-59.55, 13.15)
BALTIMORE = (-76.61, 39.29)
BLAKE = (-75.5, 31.8)
TRI = [MIAMI, BERMUDA, SANJUAN]
F_TITLE = font('InterDisplay-Black.otf', 130)
F_SUB = font('InterDisplay-Bold.otf', 48)


# ---------- shared helpers ----------
def new(bg=BG):
    img = Image.new('RGB', (W, H), bg)
    return img, ImageDraw.Draw(img, 'RGBA')


def A(c, a):
    return tuple(c[:3]) + (int(255 * max(0, min(1, a))),)


def card(d, x0, y0, x1, y1, a=1.0):
    if a > 0:
        d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(0, 0, 0, int(175 * a)))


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


def P(cam, ll):
    return tuple(map(float, cam.xy(*ll)))


def city(d, cam, ll, name, side='r', col=WHITE, a=1.0):
    x, y = P(cam, ll)
    d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=A(col, a))
    off = {'r': ((x + 20, y), 'lm'), 'l': ((x - 20, y), 'rm'), 'b': ((x, y + 36), 'mm'), 't': ((x, y - 36), 'mm')}[side]
    d.text(off[0], name, font=F_LABEL, fill=A(col, a), anchor=off[1])


def credit(d, s):
    d.text((W - 30, VB + 6), s, font=F_SMALL, fill=A(GREY, 0.9), anchor='rb')


def lightning(t, times):
    v = 0.0
    for t0 in times:
        if t0 <= t < t0 + 0.25:
            q = (t - t0) / 0.25
            v = max(v, (1 - q) * (0.6 + 0.4 * math.sin(q * 30)))
    return v


def map_img(cam, flash=0.0, water=WATER):
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, water=water)
    if flash > 0:
        arr = to_arr(img)
        arr += np.array((140, 150, 175), np.float32) * flash
        img = to_img(arr)
    return img


def triangle(img, cam, t, fill_a=60, pulse=True, prog=1.0, a=1.0):
    pts = [P(cam, c) for c in TRI]
    d = ImageDraw.Draw(img, 'RGBA')
    if prog >= 1:
        k = 0.75 + 0.25 * math.sin(t * 4) if pulse else 1
        d.polygon(pts, fill=RED + (int(fill_a * k * a),))
    segs = [(pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0])]
    for i, (p0, p1) in enumerate(segs):
        q = min(max(prog * 3 - i, 0), 1)
        if q > 0:
            e = (lerp(p0[0], p1[0], q), lerp(p0[1], p1[1], q))
            d.line([p0, e], fill=RED + (int(235 * a),), width=6)
    arr = to_arr(img)
    for (x, y) in pts:
        glow(arr, x, y, 14, RED, 1.2 * a)
    return to_img(arr), pts


def plane(d, x, y, s=1.0, ang=0.0, col=(220, 225, 235), a=255):
    """Single-engine aircraft seen from above (an object only)."""
    c, sn = math.cos(ang), math.sin(ang)
    def R(px, py):
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    body = [R(30, 0), R(18, -5), R(-26, -4), R(-30, 0), R(-26, 4), R(18, 5)]
    wing = [R(10, -2), R(4, -34), R(-4, -34), R(-6, -2), R(-6, 2), R(-4, 34), R(4, 34), R(10, 2)]
    tail = [R(-22, -1), R(-28, -13), R(-32, -13), R(-30, 0), R(-32, 13), R(-28, 13), R(-22, 1)]
    for poly in (wing, tail, body):
        d.polygon(poly, fill=col + (a,))


def flying_boat(d, x, y, s=1.0, ang=0.0, col=(235, 235, 240), a=255):
    """Twin-engine gull-wing flying boat seen from above (an object only)."""
    c, sn = math.cos(ang), math.sin(ang)
    def R(px, py):
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    hull = [R(36, 0), R(26, -7), R(-30, -6), R(-38, 0), R(-30, 6), R(26, 7)]
    wing = [R(8, -3), R(4, -52), R(-4, -52), R(-6, -3), R(-6, 3), R(-4, 52), R(4, 52), R(8, 3)]
    tail = [R(-30, -2), R(-34, -16), R(-38, -16), R(-38, 16), R(-34, 16), R(-30, 2)]
    for poly in (wing, tail, hull):
        d.polygon(poly, fill=col + (a,))
    for py in (-17, 17):
        d.ellipse([*R(14, py - 4), *R(14, py - 4)], fill=col + (a,))
        d.polygon([R(16, py - 4), R(16, py + 4), R(-4, py + 4), R(-4, py - 4)], fill=(150, 156, 170, a))


def ship_icon(d, x, y, s=1.0, ang=0.0, col=(230, 235, 240), a=255):
    c, sn = math.cos(ang), math.sin(ang)
    pts = [(14, 0), (6, -5), (-12, -5), (-12, 5), (6, 5)]
    d.polygon([(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts], fill=col + (a,))


def collier(img, cx, wl, s, t, roll=0.0, light=1.0):
    """Side view of a big steel coal ship with gantry frames (drawn, no figures). Bow to the right."""
    d = ImageDraw.Draw(img, 'RGBA')
    ca, sa = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    def Pt(x, y):
        return (cx + s * (x * ca - y * sa), wl + s * (x * sa + y * ca))
    sc = lambda c: tuple(int(v * light) for v in c)
    hull = [(-520, -60), (-500, 20), (470, 20), (540, -78), (470, -66), (-480, -64)]
    d.polygon([Pt(*p) for p in hull], fill=sc((58, 62, 70)))
    d.line([Pt(-520, -60), Pt(470, -66), Pt(540, -78)], fill=sc((120, 126, 136)), width=max(1, int(4 * s)))
    # bridge near the bow, funnels near the stern
    d.polygon([Pt(p[0], p[1]) for p in [(300, -66), (300, -150), (400, -150), (400, -66)]], fill=sc((90, 94, 102)))
    for fx in (-380, -320):
        d.polygon([Pt(p[0], p[1]) for p in [(fx, -66), (fx, -230), (fx + 34, -230), (fx + 34, -66)]], fill=sc((30, 30, 34)))
    d.polygon([Pt(p[0], p[1]) for p in [(-470, -66), (-470, -120), (-260, -120), (-260, -66)]], fill=sc((90, 94, 102)))
    # gantry frames
    for gx in range(-220, 280, 70):
        d.line([Pt(gx, -66), Pt(gx, -250)], fill=sc((110, 114, 124)), width=max(1, int(6 * s)))
        d.line([Pt(gx, -170), Pt(gx + 70, -230)], fill=sc((96, 100, 110)), width=max(1, int(4 * s)))
    d.line([Pt(-220, -250), Pt(270, -250)], fill=sc((110, 114, 124)), width=max(1, int(6 * s)))
    for mx in (-420, 330):
        d.line([Pt(mx, -150), Pt(mx, -330)], fill=sc((110, 114, 124)), width=max(1, int(4 * s)))


def sky_sea(t, wl, dark=1.0, flash=0.0):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(0, wl, 6):
        k = y / wl
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(10, 50, k ** 1.5) * dark), int(lerp(14, 60, k ** 1.5) * dark), int(lerp(24, 78, k ** 1.5) * dark)))
    for i in range(0, H - wl, 6):
        k = min(i / 300, 1)
        d.rectangle([0, wl + i, W, wl + i + 6], fill=(int(lerp(36, 10, k)), int(lerp(50, 20, k)), int(lerp(70, 36, k))))
    for j in range(14):
        yy = wl + 8 + (j ** 1.5) * 7
        amp, ph = 4 + j * 1.2, t * (1.4 + 0.1 * j) + j * 1.7
        pts = [(x, yy + amp * math.sin(x / (60 + 9 * j) + ph)) for x in range(-20, W + 40, 24)]
        d.line(pts, fill=(150, 175, 200, 40 + 4 * j), width=2 + j // 5)
    if flash > 0:
        arr = to_arr(img)
        arr += np.array((150, 160, 190), np.float32) * flash
        img = to_img(arr)
    return img


def rain(d, t, a=1.0):
    rng = np.random.default_rng(7)
    xs = rng.uniform(0, W + 200, 260)
    ys = rng.uniform(0, 1, 260)
    for x0, y0 in zip(xs, ys):
        y = (y0 * VB + t * 900) % VB
        x = x0 - (y * 0.25)
        d.line([x, y, x - 10, y + 34], fill=(170, 190, 215, int(90 * a)), width=2)


# ---------- path helpers ----------
def path_pts(pts, upto=1.0):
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


CAM_T = Cam(-72.0, 25.4, 46)


# ======================= SCENES =======================

# ---------- 1. hook ----------
VANISH = [(-74.5, 27.8, 1.0), (-70.0, 24.5, 2.2), (-68.5, 28.8, 3.4), (-76.0, 23.6, 4.6), (-71.5, 21.5, 6.0)]


def c01(t):
    fl = lightning(t, (0.0, 1.6, 4.2, 8.5))
    cam = Cam(-72.0, 25.4, lerp(46, 52, ease(ramp(t, 0, 15))))
    img = map_img(cam, fl * 0.35, water=(9, 17, 31))
    img, pts = triangle(img, cam, t, fill_a=85)
    d = ImageDraw.Draw(img, 'RGBA')
    for lon, lat, tv in VANISH:
        x, y = P(cam, (lon, lat))
        a = 1 - ramp(t, tv, tv + 0.5)
        if a > 0:
            ship_icon(d, x, y, 2.4, -0.3, a=int(255 * a))
        else:
            q = ramp(t, tv + 0.5, tv + 1.4)
            r = 10 + 60 * q
            d.ellipse([x - r, y - r, x + r, y + r], outline=A(WHITE, 0.8 * (1 - q)), width=3)
    rain(d, t, 0.6)
    card(d, 1130, 230, 1860, 520)
    if t < 6.5:
        shadow_text(d, (1495, 330), 'CURSED', F_TITLE, WHITE)
        shadow_text(d, (1495, 450), 'WATERS?', F_TITLE, RED)
    else:
        shadow_text(d, (1495, 330), '1,000+', pop(t, 6.5, 130), WHITE)
        shadow_text(d, (1495, 450), 'LIVES LOST?', pop(t, 6.7, 96), RED, ramp(t, 6.7, 6.9))
    shadow_text(d, (1495, 580), 'THE BERMUDA TRIANGLE', F_SUB, AMBER)
    top_label(img, 'THE BERMUDA TRIANGLE · FULL STORY')
    return img

CAP01 = [(0, 4.5, 'Ships and planes have vanished here, and legend says the sea itself is to blame.', ['vanished', 'legend']),
         (6.5, 10.5, 'One writer claimed that more than a thousand lives had been lost in this patch of ocean.', ['thousand', 'lives']),
         (10.5, 15, 'This is the full story of the Bermuda Triangle, and what the evidence really shows.', ['Bermuda', 'Triangle,', 'evidence'])]


# ---------- 2. where it is ----------
def c02(t):
    img = map_img(CAM_T)
    img, pts = triangle(img, CAM_T, t, fill_a=55, prog=ease(ramp(t, 0.5, 4.0)))
    d = ImageDraw.Draw(img, 'RGBA')
    names = (('MIAMI', 'l'), ('BERMUDA', 'r'), ('SAN JUAN · PUERTO RICO', 'b'))
    for i, ((name, side), ll) in enumerate(zip(names, TRI)):
        city(d, CAM_T, ll, name, side, WHITE, ramp(t, 0.4 + i * 1.2, 0.7 + i * 1.2))
    x, y = P(CAM_T, (-81.5, 32.5))
    d.text((x, y), 'USA', font=F_LABEL, fill=GREY, anchor='mm')
    a = ramp(t, 4.5, 4.8)
    if a > 0:
        v = lerp(0, 500000, ease(ramp(t, 4.5, 6.5)))
        card(d, 1250, 560, 1860, 790, a)
        shadow_text(d, (1555, 640), f'≈{int(round(v / 1000) * 1000):,}', pop(t, 4.5, 80), WHITE, a)
        shadow_text(d, (1555, 730), 'SQUARE MILES OF SEA', F_LABEL, AMBER, a)
    top_label(img, 'CHAPTER 1 · WHERE IS IT?')
    return img

CAP02 = [(0, 4.5, 'Draw a line from Miami to Bermuda, then down to Puerto Rico, and back to Florida.', ['Miami', 'Bermuda,', 'Puerto', 'Rico,']),
         (4.5, 8, 'Inside lies roughly 500,000 square miles of ocean.', ['500,000', 'square', 'miles'])]


# ---------- 3. not an official place ----------
def c03(t):
    img = map_img(CAM_T)
    k = 1 - ease(ramp(t, 3.5, 5.0))
    img, pts = triangle(img, CAM_T, t, fill_a=45, pulse=False, a=max(0.25, k))
    d = ImageDraw.Draw(img, 'RGBA')
    if t > 3.5:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            dashed(d, [(x0, y0), (x1, y1)], A(GREY, 0.8), 3, 14, 14)
    card(d, 1330, 300, 1880, 520)
    shadow_text(d, (1605, 375), 'NOT AN OFFICIAL', F_SUB, WHITE)
    shadow_text(d, (1605, 455), 'PLACE NAME', pop(t, 0.3, 64), AMBER)
    a = ramp(t, 4.5, 4.8)
    card(d, 1330, 560, 1880, 700, a)
    shadow_text(d, (1605, 630), 'NO OFFICIAL BORDERS', F_LABEL, RED, a)
    top_label(img, 'US BOARD ON GEOGRAPHIC NAMES')
    return img

CAP03 = [(0.0, 1.53, "But it isn't an official place.", ['official']),
         (1.53, 4.5, "The US Board on Geographic Names doesn't recognise the name…", ['Geographic', 'Names']),
         (4.5, 8, '…and no official map shows where its borders are.', ['no', 'official', 'map'])]


# ---------- 4. Flight 19 takes off ----------
CAM_F = Cam(-78.4, 26.3, 120)
OFFS = [(0, 0), (-50, -40), (-50, 40), (-100, -80), (-100, 80)]


def c04(t):
    img = map_img(CAM_F)
    d = ImageDraw.Draw(img, 'RGBA')
    fx, fy = P(CAM_F, FTL)
    d.ellipse([fx - 10, fy - 10, fx + 10, fy + 10], fill=AMBER)
    d.text((fx - 20, fy - 30), 'FORT LAUDERDALE', font=F_LABEL, fill=WHITE, anchor='rm')
    bx, by = P(CAM_F, (-77.6, 25.0))
    d.text((bx, by), 'BAHAMAS', font=F_LABEL, fill=GREY, anchor='mm')
    k = ease(ramp(t, 0.5, 9.0))
    hx, hy = fx + 60 + 560 * k, fy + 140 * math.sin(k * 2.2)
    d.line([(fx, fy), (hx - 70, hy)], fill=A(CYAN, 0.5), width=3)
    for ox, oy in OFFS:
        plane(d, hx + ox, hy + oy, 1.25, 0.08)
    card(d, 1180, 150, 1860, 390)
    shadow_text(d, (1520, 220), '5 DECEMBER 1945', F_MED, WHITE)
    shadow_text(d, (1520, 320), '5 AVENGERS · 14 MEN', pop(t, 4.5, 48, name='InterDisplay-Bold.otf'), AMBER, ramp(t, 4.5, 4.7))
    top_label(img, 'CHAPTER 2 · FLIGHT 19')
    return img

CAP04 = [(0.0, 2.75, 'On the 5th of December 1945, five Navy Avenger torpedo bombers…', ['5th', 'December', 'Avenger']),
         (2.75, 4.5, '…took off from Fort Lauderdale, Florida.', ['Fort', 'Lauderdale,']),
         (4.5, 9, 'It was a training flight over the Bahamas, called Flight 19, with fourteen men aboard.', ['Flight', '19,', 'fourteen'])]


# ---------- 5. both compasses out ----------
def compass(d, cx, cy, r, ang, a=1.0, broken=False):
    d.ellipse([cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16], fill=A((60, 54, 48), a))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=A((20, 24, 32), a))
    for i, lab in enumerate('NESW'):
        q = math.pi / 2 * i
        d.text((cx + r * 0.78 * math.sin(q), cy - r * 0.78 * math.cos(q)), lab, font=F_LABEL, fill=A(WHITE, a), anchor='mm')
    for i in range(36):
        q = math.pi * 2 * i / 36
        d.line([cx + r * 0.9 * math.sin(q), cy - r * 0.9 * math.cos(q), cx + r * 0.98 * math.sin(q), cy - r * 0.98 * math.cos(q)], fill=A(GREY, a), width=2)
    nx, ny = cx + r * 0.6 * math.sin(ang), cy - r * 0.6 * math.cos(ang)
    sx, sy = cx - r * 0.6 * math.sin(ang), cy + r * 0.6 * math.cos(ang)
    px, py = 0.12 * r * math.cos(ang), 0.12 * r * math.sin(ang)
    d.polygon([(nx, ny), (cx + px, cy + py), (cx - px, cy - py)], fill=A(RED, a))
    d.polygon([(sx, sy), (cx + px, cy + py), (cx - px, cy - py)], fill=A(WHITE, a))


def c05(t):
    fl = lightning(t, (5.2,))
    img = sky_sea(t, 640, 0.8, fl * 0.4)
    d = ImageDraw.Draw(img, 'RGBA')
    rain(d, t, 0.5)
    for i, cx in enumerate((520, 1000)):
        wob = 2.4 * math.sin(t * (3.1 + i * 1.7)) + 1.5 * math.sin(t * 7.3 + i)
        compass(d, cx, 380, 170, wob + i * 1.4)
        tick(d, cx + 130, 230, False, ramp(t, 1.0 + i * 0.4, 1.2 + i * 0.4), 26)
    card(d, 1260, 200, 1860, 460)
    shadow_text(d, (1560, 280), '"BOTH MY COMPASSES', F_SUB, WHITE)
    shadow_text(d, (1560, 360), 'ARE OUT"', F_SUB, WHITE)
    d.text((1560, 425), 'LT. CHARLES TAYLOR, FLIGHT LEADER', font=F_SMALL, fill=AMBER, anchor='mm')
    a = ramp(t, 5.0, 5.3)
    card(d, 1260, 500, 1860, 620, a)
    shadow_text(d, (1560, 560), 'SEA: VERY ROUGH', F_SUB, CYAN, a)
    top_label(img, 'LOST')
    return img

CAP05 = [(0.0, 2.96, 'That afternoon, the flight leader, Lieutenant Charles Taylor…', ['Charles']),
         (2.96, 5.0, '…radioed that both his compasses were out.', ['compasses']),
         (5, 8.5, 'He seemed sure they were lost. The sea below was very rough.', ['lost.', 'rough.'])]


# ---------- 6. the fuel runs low ----------
def c06(t):
    img = sky_sea(t, 700, 0.55)
    d = ImageDraw.Draw(img, 'RGBA')
    cx, cy, r = 620, 470, 250
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(20, 24, 32), outline=(120, 126, 140), width=6)
    for i in range(11):
        q = math.pi * (1 - i / 10)
        col = RED if i <= 2 else GREY
        d.line([cx + r * 0.82 * math.cos(q), cy - r * 0.82 * math.sin(q), cx + r * 0.97 * math.cos(q), cy - r * 0.97 * math.sin(q)], fill=col, width=6)
    d.text((cx - r + 40, cy - 30), 'E', font=F_MED, fill=RED, anchor='mm')
    d.text((cx + r - 40, cy - 30), 'F', font=F_MED, fill=WHITE, anchor='mm')
    lvl = lerp(0.85, 0.06, ease(ramp(t, 0.3, 9.0)))
    q = math.pi * (1 - lvl)
    d.line([cx, cy, cx + r * 0.8 * math.cos(q), cy - r * 0.8 * math.sin(q)], fill=AMBER, width=10)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=AMBER)
    hours = lerp(0, 5.5, ease(ramp(t, 0.3, 4.0)))
    card(d, 1150, 180, 1850, 400)
    shadow_text(d, (1500, 260), f'{hours:.1f} HOURS', pop(t, 0.3, 80), WHITE)
    shadow_text(d, (1500, 350), 'OF FUEL ON BOARD', F_LABEL, AMBER)
    a = ramp(t, 4.5, 4.8)
    if a > 0:
        card(d, 1150, 440, 1850, 700, a)
        shadow_text(d, (1500, 500), '"WE ALL GO DOWN', F_SUB, WHITE, a)
        shadow_text(d, (1500, 570), 'TOGETHER"', F_SUB, WHITE, a)
        shadow_text(d, (1500, 650), 'ABOUT 6:20 PM', F_LABEL, RED, a)
    top_label(img, 'RUNNING OUT')
    return img

CAP06 = [(0, 4.5, 'The Avengers carried fuel for about five and a half hours.', ['five', 'and', 'a', 'half']),
         (4.5, 6.31, 'Around 6:20 that evening, Taylor told the others…', ['6:20']),
         (6.31, 9.5, '…that when the first plane dropped below ten gallons, they would all go down together.', ['ten', 'gallons,', 'together.'])]


# ---------- 7. Training 49 ----------
def c07(t):
    img = map_img(CAM_F, lightning(t, (7.5,)) * 0.3, water=(9, 17, 31))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 0, W, H], fill=(0, 0, 0, 80))
    k = ease(ramp(t, 0.3, 6.5))
    x, y = lerp(500, 1150, k), lerp(260, 420, k)
    gone = t > 6.8
    if not gone:
        flying_boat(d, x, y, 2.2, 0.24)
    else:
        q = ramp(t, 7.5, 9.5)
        if t > 7.5:
            arr = to_arr(img)
            glow(arr, x, y + 120, 50, (255, 170, 90), 1.8 * (1 - q))
            img = to_img(arr)
            d = ImageDraw.Draw(img, 'RGBA')
            for j in range(9):
                fy = y + 120 - 160 * ramp(t, 7.5, 8.2) * (0.5 + 0.5 * math.sin(j * 1.7 + t * 9)) * (1 - q)
                d.line([x - 40 + j * 10, y + 120, x - 40 + j * 10 + 6 * math.sin(t * 20 + j), fy], fill=(255, 190, 90, int(220 * (1 - q))), width=6)
    card(d, 1180, 560, 1860, 800)
    if t < 6.8:
        shadow_text(d, (1520, 630), 'TRAINING 49', F_MED, WHITE)
        shadow_text(d, (1520, 730), 'MARINER FLYING BOAT · 13 MEN', F_LABEL, AMBER)
    elif t < 7.5:
        shadow_text(d, (1520, 630), '7:30 PM', F_MED, WHITE)
        shadow_text(d, (1520, 730), 'LAST RADIO CALL', F_LABEL, AMBER)
    else:
        shadow_text(d, (1520, 630), '7:50 PM', pop(t, 7.5, 64), WHITE)
        shadow_text(d, (1520, 730), 'FLAMES SEEN BY A TANKER', F_LABEL, RED)
    if t > 11:
        d.ellipse([x - 140, y + 90, x + 140, y + 160], fill=(30, 30, 36, int(200 * ramp(t, 11, 12))))
        shadow_text(d, (x, y + 210), 'A POOL OF OIL', F_LABEL, GREY, ramp(t, 11, 12))
    top_label(img, 'THE SEARCH PLANE')
    return img

CAP07 = [(0.0, 2.93, 'A Mariner flying boat, called Training 49, took off to search for them…', ['Training', '49,']),
         (2.93, 4.0, '…with thirteen men aboard.', ['thirteen']),
         (4, 7.5, 'Its last radio call came at 7:30 that evening.', ['last', 'radio', '7:30']),
         (7.5, 9.23, 'At 7:50, a passing tanker, the Gaines Mills…', ['7:50,', 'Gaines', 'Mills…']),
         (9.23, 11.0, '…saw flames leap a hundred feet into the sky…', ['flames', 'hundred', 'feet']),
         (11, 13.5, '…and later sailed through a big pool of oil.', ['pool', 'oil.'])]


# ---------- 8. no trace ----------
def c08(t):
    img = sky_sea(t, 520, 0.7)
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(6):
        a = ramp(t, 0.3 + i * 0.25, 0.5 + i * 0.25)
        x = 260 + i * 120
        if i < 5:
            plane(d, x, 300, 1.4, 0, col=(110, 116, 130), a=int(255 * a))
        else:
            flying_boat(d, x + 40, 300, 1.2, 0, col=(110, 116, 130), a=int(255 * a))
        tick(d, x + (40 if i == 5 else 0), 300, False, ramp(t, 2.0 + i * 0.15, 2.2 + i * 0.15), 30)
    shadow_text(d, (W / 2, 190), 'NO CONFIRMED TRACE', pop(t, 0.3, 80), WHITE)
    a = ramp(t, 4.5, 4.8)
    card(d, 360, 560, 1560, 790, a)
    shadow_text(d, (960, 625), 'NAVY VERDICT', F_LABEL, GREY, a)
    if t < 8.0:
        shadow_text(d, (960, 715), 'BLAMED THE FLIGHT LEADER', F_MED, RED, a)
    else:
        shadow_text(d, (960, 715), 'CAUSE: UNKNOWN', pop(t, 8.0, 64), AMBER)
    top_label(img, '27 MEN, 6 AIRCRAFT')
    return img

CAP08 = [(0.0, 3.25, 'No confirmed trace of the five Avengers or the Mariner was ever found.', ['No', 'confirmed', 'trace']),
         (3.25, 4.5, 'Twenty-seven men were gone.', ['Twenty-seven']),
         (4.5, 8, 'At first, the Navy blamed Taylor.', ['blamed', 'Taylor.']),
         (8, 12, 'After his mother appealed, his record was cleared. The official cause became: unknown.', ['cleared.', 'unknown.'])]


# ---------- 9. USS Cyclops ----------
def c09(t):
    if t < 5.0:
        img = photo(PHOTO_BARB, t, 5.0, zoom=(1.0, 1.15), pan=(0.5, 0.45, 0.5, 0.55), top=0, bottom=VB + 40, dim=0.85)
        d = ImageDraw.Draw(img, 'RGBA')
        card(d, 1180, 170, 1850, 390)
        shadow_text(d, (1515, 240), 'BARBADOS', F_MED, WHITE)
        shadow_text(d, (1515, 330), 'MARCH 1918 · LAST PORT', F_LABEL, AMBER)
        credit(d, 'Barbados from the ISS: NASA / Chris Hadfield (public domain)')
        top_label(img, 'CHAPTER 3 · THE USS CYCLOPS')
        return img
    tt = t - 5.0
    cam = Cam(-68.0, 26.5, 26)
    img = map_img(cam)
    img, pts = triangle(img, cam, t, fill_a=35, pulse=False)
    d = ImageDraw.Draw(img, 'RGBA')
    bx, by = P(cam, BARBADOS)
    lx, ly = P(cam, BALTIMORE)
    route = [(bx, by), (bx - 120, by - 200), (lx + 260, ly + 220), (lx, ly)]
    dashed(d, route, A(GREY, 0.6), 3)
    pr = path_pts(route, 0.55 * ease(ramp(tt, 0.3, 6.0)))
    d.line(pr, fill=AMBER, width=6)
    ex, ey = pr[-1]
    if tt < 6.0:
        ship_icon(d, ex, ey, 2.4, -1.2, col=AMBER)
    else:
        pulse_ring(d, ex, ey, tt, 1, 30, 70, RED)
        shadow_text(d, (ex + 60, ey), '?', pop(tt, 6.0, 90), RED, 1, 'lm')
    city(d, cam, BARBADOS, 'BARBADOS', 'r', WHITE)
    city(d, cam, BALTIMORE, 'BALTIMORE', 'l', CYAN)
    card(d, 1240, 560, 1860, 800)
    shadow_text(d, (1550, 630), '300+ ABOARD', pop(tt, 0.0, 64), WHITE)
    shadow_text(d, (1550, 730), '≈11,000 TONS OF MANGANESE ORE', F_SMALL, AMBER, ramp(tt, 2.5, 2.8))
    top_label(img, 'CHAPTER 3 · THE USS CYCLOPS')
    return img

CAP09 = [(0, 5, 'Twenty-seven years earlier, in March 1918, the US Navy lost something far bigger.', ['March', '1918,', 'bigger.']),
         (5.0, 8.0, 'The USS Cyclops, a huge Navy coal ship, left Barbados for Baltimore…', ['Cyclops,', 'Barbados']),
         (8.0, 9.5, '…with more than 300 people aboard…', ['300']),
         (9.5, 12.5, '…and about 11,000 tons of manganese ore in her holds.', ['11,000', 'manganese'])]


# ---------- 10. no SOS ----------
def c10(t):
    fl = lightning(t, (2.0, 6.5))
    img = sky_sea(t, 640, 0.75, fl * 0.4)
    roll = 4 * math.sin(t * 1.1)
    collier(img, 960, 660 + 6 * math.sin(t * 1.1 + 0.6), 1.15, t, roll, 0.9)
    d = ImageDraw.Draw(img, 'RGBA')
    wpts = [(x, 662 + 7 * math.sin(x / 70 + t * 2.2)) for x in range(-20, W + 40, 16)]
    d.polygon(wpts + [(W + 40, H), (-20, H)], fill=(30, 43, 60))
    rain(d, t, 0.5)
    if t < 4.5:
        shadow_text(d, (W / 2, 200), 'NO SOS', pop(t, 0.3, 120), WHITE)
        shadow_text(d, (W / 2, 300), 'WRECK NEVER FOUND', F_SUB, RED, ramp(t, 1.8, 2.0))
    else:
        for i, w_ in enumerate(('A STORM?', 'A ROGUE WAVE?', 'MECHANICAL FAILURE?')):
            shadow_text(d, (W / 2, 170 + i * 90), w_, pop(t, 4.8 + i * 0.8, 64), (WHITE, AMBER, CYAN)[i], ramp(t, 4.8 + i * 0.8, 5.0 + i * 0.8))
    top_label(img, 'USS CYCLOPS (DRAWING)')
    return img

CAP10 = [(0.0, 2.3, 'She sent no SOS. Her wreck has never been found…', ['no', 'SOS.', 'never']),
         (2.3, 4.5, '…and the Navy says the cause is still unknown.', ['unknown.']),
         (4.5, 9, 'Ideas range from a storm, to a rogue wave, to mechanical failure under a heavy load.', ['storm,', 'rogue', 'mechanical'])]


# ---------- 11. 1950-1952: the legend in print ----------
def page(d, x0, y0, x1, y1, title, sub, lines=8, red=False):
    d.rectangle([x0 + 14, y0 + 14, x1 + 14, y1 + 14], fill=(0, 0, 0, 120))
    d.rectangle([x0, y0, x1, y1], fill=(222, 212, 186))
    cx = (x0 + x1) / 2
    d.rectangle([x0 + 24, y0 + 24, x1 - 24, y0 + 100], fill=(150, 46, 40) if red else (40, 34, 30))
    d.text((cx, y0 + 62), title, font=F_LABEL, fill=(240, 230, 210), anchor='mm')
    d.text((cx, y0 + 150), sub, font=F_SUB, fill=(40, 30, 24), anchor='mm')
    for i in range(lines):
        y = y0 + 220 + i * 36
        if y > y1 - 40:
            break
        d.line([x0 + 50, y, x1 - 50 - (90 if i % 4 == 3 else 0), y], fill=(150, 136, 110), width=6)


def c11(t):
    img, d = new()
    a1 = ramp(t, 0.0, 0.4)
    if a1 > 0:
        page(d, 300, 150, 860, 730, 'NEWSPAPER · 1950', 'FLIGHT 19 & MORE')
    a2 = ramp(t, 4.5, 4.9)
    if a2 > 0:
        off = 60 * (1 - ease(a2))
        page(d, 1060, 150 + off, 1620, 730 + off, 'MAGAZINE · 1952', '"SEA MYSTERY AT…', red=True)
    shadow_text(d, (580, 785), 'ASSOCIATED PRESS · E.V.W. JONES', F_SMALL, AMBER)
    if a2 > 0:
        shadow_text(d, (1340, 785), 'FATE MAGAZINE · GEORGE X. SAND', F_SMALL, AMBER, a2)
    top_label(img, 'CHAPTER 4 · HOW A LEGEND IS BUILT')
    return img

CAP11 = [(0.0, 1.51, 'The legend itself was built in print.', ['print.']),
         (1.51, 4.5, 'In 1950, an Associated Press writer, E.V.W. Jones, wrote about Flight 19.', ['1950,', 'Associated', 'Press']),
         (4.5, 9, 'In 1952, Fate magazine called it a "sea mystery at our back door".', ['1952,', 'Fate', 'mystery'])]


# ---------- 12. 1964 and 1974 ----------
def c12(t):
    img, d = new()
    k = ease(ramp(t, 0, 0.6))
    page(d, 260, 150, 820, 730, 'PULP MAGAZINE · 1964', 'THE "BERMUDA', red=True)
    d.text((540, 350), 'TRIANGLE"', font=F_SUB, fill=(40, 30, 24), anchor='mm')
    shadow_text(d, (540, 785), 'VINCENT GADDIS · ARGOSY', F_SMALL, AMBER)
    a = ramp(t, 4.5, 4.9)
    if a > 0:
        off = 60 * (1 - ease(a))
        page(d, 1100, 150 + off, 1660, 730 + off, 'BESTSELLER · 1974', 'THE BERMUDA')
        d.text((1380, 350 + off), 'TRIANGLE', font=F_SUB, fill=(40, 30, 24), anchor='mm')
        shadow_text(d, (1380, 785), 'CHARLES BERLITZ', F_SMALL, AMBER, a)
    a3 = ramp(t, 8.5, 8.8)
    if a3 > 0:
        d.rounded_rectangle([1060, 470, 1700, 620], radius=22, fill=(10, 12, 18, int(235 * a3)))
        shadow_text(d, (1380, 545), 'BLAMED: ATLANTIS', pop(t, 8.5, 56), RED, a3)
    top_label(img, 'A NAME, THEN A BESTSELLER')
    return img

CAP12 = [(0.0, 3.52, 'In 1964, the writer Vincent Gaddis gave it a name, in the pulp magazine Argosy…', ['1964,', 'Vincent', 'Gaddis']),
         (3.52, 4.5, '…the Bermuda Triangle.', ['Bermuda', 'Triangle.']),
         (4.5, 8.5, "In 1974, Charles Berlitz's book, The Bermuda Triangle, became a bestseller…", ['1974,', 'Berlitz', 'bestseller…']),
         (8.5, 11.5, '…and blamed, among other things, the lost city of Atlantis.', ['Atlantis.'])]


# ---------- 13. Kusche checks the records ----------
def c13(t):
    img, d = new()
    files = ['COAST GUARD REPORTS', 'WEATHER RECORDS', "LLOYD'S OF LONDON FILES", 'OLD NEWSPAPERS']
    for i, f in enumerate(files):
        a = ramp(t, 4.5 + i * 0.6, 4.7 + i * 0.6)
        if a > 0:
            y = 230 + i * 110
            d.rounded_rectangle([150, y - 40, 820, y + 40], radius=12, fill=A((40, 50, 70), a))
            d.rectangle([150, y - 40, 175, y + 40], fill=A(AMBER, a))
            d.text((210, y), f, font=F_LABEL, fill=A(WHITE, a), anchor='lm')
    card(d, 1000, 170, 1820, 400)
    shadow_text(d, (1410, 245), 'LARRY KUSCHE', pop(t, 0.3, 64), WHITE)
    shadow_text(d, (1410, 335), 'LIBRARIAN · ARIZONA STATE UNIVERSITY', F_SMALL, AMBER)
    rows = [('"CALM WEATHER" → ACTUALLY STORMS', 9.0), ('SOME LOST FAR OUTSIDE IT', 12.0), ('SOME NEVER HAPPENED', 13.5)]
    for i, (s, t0) in enumerate(rows):
        a = ramp(t, t0, t0 + 0.2)
        if a > 0:
            y = 470 + i * 90
            tick(d, 1040, y, False, a, 22)
            d.text((1090, y), s, font=pop(t, t0, 40, name='InterDisplay-Bold.otf'), fill=A(WHITE, a), anchor='lm')
    top_label(img, 'CHECKING THE FACTS')
    return img

CAP13 = [(0.0, 2.82, 'Then a librarian at Arizona State University, Larry Kusche…', ['Larry']),
         (2.82, 4.5, '…went back to the original records:', ['original']),
         (4.5, 9, "Coast Guard reports, weather records, Lloyd's of London files and old newspapers.", ['Coast', 'Guard', 'weather', 'newspapers.']),
         (9, 12, 'Ships said to have vanished in calm weather had actually sunk in storms.', ['calm', 'storms.']),
         (12, 16, 'Some losses happened far outside the Triangle, and some never happened at all.', ['outside', 'never', 'happened'])]


# ---------- 14. NOAA ----------
def c14(t):
    img = map_img(CAM_T)
    img, pts = triangle(img, CAM_T, t, fill_a=30, pulse=False)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 0, W, H], fill=(7, 11, 20, 140))
    card(d, 260, 170, 1660, 640)
    q = ['"There is no evidence that mysterious disappearances', 'occur with any greater frequency in the Bermuda', 'Triangle than in any other large, well-traveled', 'area of the ocean."']
    for i, line in enumerate(q):
        d.text((960, 250 + i * 70), line, font=F_SUB, fill=A(WHITE, ramp(t, 0.3 + i * 0.4, 0.6 + i * 0.4)), anchor='mm')
    d.text((960, 560), '— NOAA, US NATIONAL OCEAN SERVICE', font=F_LABEL, fill=CYAN, anchor='mm')
    a = ramp(t, 7.0, 7.3)
    if a > 0:
        card(d, 460, 680, 1460, 800, a)
        shadow_text(d, (960, 740), 'NAVY & COAST GUARD: NO SUPERNATURAL CAUSES', F_LABEL, AMBER, a)
    top_label(img, 'CHAPTER 5 · WHAT THE EXPERTS SAY')
    return img

CAP14 = [(0, 3.5, 'So what do scientists say? NOAA, the US ocean agency, is blunt.', ['NOAA,', 'blunt.']),
         (3.5, 5.76, 'There is no evidence that mysterious disappearances happen here more often…', ['no', 'evidence']),
         (5.76, 7.0, '…than in any other busy stretch of ocean.', ['busy']),
         (7.0, 10.05, 'The US Navy and Coast Guard say there are no supernatural explanations…', ['Navy', 'Coast', 'Guard', 'supernatural']),
         (10.05, 11.0, '…for disasters at sea.', ['disasters'])]


# ---------- 15. Lloyd's and WWF ----------
HOT = [((112.0, 10.0), '1'), ((28.0, 37.5), '2'), ((2.0, 56.5), '3')]


def c15(t):
    if t < 5.0:
        img, d = new()
        x0, x1, y = 360, 1560, 560
        d.rounded_rectangle([x0, y - 26, x1, y + 26], radius=26, fill=(20, 28, 44), outline=(70, 86, 116), width=3)
        for i, (lab, col) in enumerate((('LOW', GREEN), ('NORMAL', CYAN), ('HIGH', RED))):
            d.text((x0 + (x1 - x0) * (i + 0.5) / 3, y + 70), lab, font=F_LABEL, fill=col, anchor='mm')
        v = 0.5 + 0.02 * math.sin(t * 5) if t > 1.2 else lerp(0, 0.5, ease(ramp(t, 0, 1.2)))
        px = x0 + (x1 - x0) * v
        d.polygon([(px, y - 36), (px - 22, y - 76), (px + 22, y - 76)], fill=WHITE)
        shadow_text(d, (W / 2, 230), "LLOYD'S OF LONDON", pop(t, 0.0, 90), WHITE)
        shadow_text(d, (W / 2, 330), '+ US COAST GUARD: NOT UNUSUALLY DANGEROUS', F_LABEL, AMBER, ramp(t, 0.8, 1.1))
        top_label(img, 'THE INSURERS')
        return img
    tt = t - 5.0
    cam = Cam(10.0, 24.0, 4.2, cy=500)
    img = map_img(cam)
    arr = to_arr(img)
    for i, ((lo, la), n) in enumerate(HOT):
        x, y = P(cam, (lo, la))
        glow(arr, x, y, 22, AMBER, 1.5 * ramp(tt, 0.3 + i * 0.4, 0.6 + i * 0.4))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for i, ((lo, la), n) in enumerate(HOT):
        a = ramp(tt, 0.3 + i * 0.4, 0.6 + i * 0.4)
        x, y = P(cam, (lo, la))
        d.ellipse([x - 24, y - 24, x + 24, y + 24], outline=A(AMBER, a), width=4)
        d.text((x, y), n, font=F_SMALL, fill=A(WHITE, a), anchor='mm')
    pts = [P(cam, c) for c in TRI]
    d.polygon(pts, fill=RED + (140,))
    bx, by = P(cam, (-71.0, 25.5))
    xa = ramp(tt, 2.5, 2.8)
    if xa > 0:
        r = 34
        d.line([(bx - r, by - r), (bx + r, by + r)], fill=A(RED, xa), width=8)
        d.line([(bx - r, by + r), (bx + r, by - r)], fill=A(RED, xa), width=8)
        d.text((bx, by + 70), 'NOT ON THE LIST', font=F_LABEL, fill=A(RED, xa), anchor='mm')
    card(d, 560, 140, 1360, 260)
    shadow_text(d, (960, 200), 'WWF 2013 · MOST DANGEROUS SEAS FOR SHIPS', F_LABEL, WHITE)
    top_label(img, 'WHERE SHIPS ARE REALLY LOST')
    return img

CAP15 = [(0.0, 2.7, "The insurer Lloyd's of London and the US Coast Guard…", ["Lloyd's", 'Coast']),
         (2.7, 5.0, "…both say the area isn't unusually dangerous.", ["isn't"]),
         (5.0, 8.45, "And a 2013 WWF study of the world's most dangerous seas for shipping…", ['2013', 'WWF']),
         (8.45, 9.5, "…didn't even list it.", ["didn't", 'even'])]


# ---------- 16. traffic ----------
LANES = [
    [(-80.0, 24.6), (-79.9, 26.5), (-79.6, 29.0), (-78.0, 32.0), (-75.5, 35.2)],
    [(-79.8, 26.0), (-72.0, 29.5), (-64.8, 32.4), (-55.0, 35.0)],
    [(-74.0, 40.0), (-71.0, 30.0), (-68.0, 21.0), (-67.0, 17.0)],
    [(-75.0, 22.5), (-73.5, 20.4), (-72.0, 18.5)],
    [(-80.5, 24.0), (-77.0, 22.0), (-74.0, 20.6), (-70.0, 19.6), (-66.0, 18.3)],
    [(-65.0, 18.5), (-62.0, 23.0), (-58.0, 30.0)],
    [(-81.0, 31.5), (-72.0, 27.0), (-66.5, 22.0)],
]


def lane_point(lane, q):
    segs = [(lane[i], lane[i + 1]) for i in range(len(lane) - 1)]
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    dd = q * sum(lens)
    for (a, b), L in zip(segs, lens):
        if dd <= L:
            k = dd / L
            return (lerp(a[0], b[0], k), lerp(a[1], b[1], k)), math.atan2(-(b[1] - a[1]), b[0] - a[0])
        dd -= L
    a, b = segs[-1]
    return b, math.atan2(-(b[1] - a[1]), b[0] - a[0])


def c16(t):
    cam = Cam(-71.0, 27.0, lerp(36, 42, ease(ramp(t, 0, 9))))
    img = map_img(cam)
    img, pts = triangle(img, cam, t, fill_a=30, pulse=False)
    d = ImageDraw.Draw(img, 'RGBA')
    n_on = int(lerp(3, 14, ease(ramp(t, 0.0, 4.0))))
    for li, lane in enumerate(LANES):
        xy = [P(cam, p) for p in lane]
        d.line(xy, fill=CYAN + (70,), width=3)
        for j in range(n_on):
            q = ((t * 0.05 * (1 + 0.15 * li)) + j / n_on + li * 0.13) % 1.0
            (lo, la), ang = lane_point(lane, q)
            x, y = P(cam, (lo, la))
            ship_icon(d, x, y, 1.4, ang)
    card(d, 1260, 170, 1860, 390)
    shadow_text(d, (1560, 250), 'BUSY SEA', pop(t, 0.0, 80), WHITE)
    shadow_text(d, (1560, 340), 'MORE SHIPS → MORE ACCIDENTS', F_LABEL, AMBER, ramp(t, 4.5, 4.8))
    d.text((W - 30, VB + 6), 'SHIPPING ROUTES (ILLUSTRATIVE)', font=F_SMALL, fill=GREY, anchor='rb')
    top_label(img, 'CHAPTER 6 · THE REAL HAZARDS')
    return img

CAP16 = [(0.0, 0.88, 'So why so many stories?', ['stories?']),
         (0.88, 4.5, 'First, this is one of the most heavily travelled seas, full of cruise and cargo ships.', ['heavily', 'travelled', 'cruise', 'cargo']),
         (4.5, 8, 'And where there are more ships, there are more accidents.', ['more', 'accidents.'])]


# ---------- 17. hurricanes (NOAA satellite image of Hurricane Andrew) ----------
HURR = [
    [(-62, 15), (-66, 19), (-70, 23), (-74, 26), (-77, 29), (-77, 33)],
    [(-58, 18), (-63, 22), (-68, 25.5), (-71, 29), (-70, 34)],
    [(-65, 16), (-70, 20), (-75, 23.5), (-79, 25.5), (-82, 27)],
    [(-60, 22), (-64, 26), (-66, 30), (-64, 34)],
    [(-55, 20), (-62, 24), (-69, 27), (-74, 31), (-75, 35)],
]


def swirl(d, x, y, r, t, a=1.0):
    for k in range(3):
        pts = []
        for i in range(40):
            th = i / 40 * 4.0 + k * 2.09 - t * 3
            rr = r * (0.15 + 0.85 * i / 40)
            pts.append((x + rr * math.cos(th), y + rr * math.sin(th)))
        d.line(pts, fill=A(WHITE, 0.8 * a), width=5)


def c17(t):
    if t < 4.5:
        img = photo(PHOTO_HUR, t, 4.5, zoom=(1.1, 1.35), pan=(0.6, 0.6, 0.66, 0.64), top=0, bottom=VB + 40, dim=0.85)
        d = ImageDraw.Draw(img, 'RGBA')
        card(d, 1220, 170, 1860, 390)
        shadow_text(d, (1540, 250), 'HURRICANE ANDREW', F_SUB, WHITE)
        shadow_text(d, (1540, 330), '23 AUGUST 1992', F_LABEL, AMBER)
        credit(d, 'NOAA satellite image (public domain)')
        top_label(img, 'HURRICANES')
        return img
    tt = t - 4.5
    cam = Cam(-70.0, 26.0, 38)
    img = map_img(cam)
    img, pts = triangle(img, cam, t, fill_a=30, pulse=False)
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(tt, 0.0, 4.0))
    for i, tr in enumerate(HURR):
        xy = [P(cam, p) for p in tr]
        m = max(2, int(len(xy) * min(1, k * 1.2 - i * 0.05) + 0.999))
        d.line(xy[:m], fill=A(WHITE, 0.6), width=4)
        swirl(d, *xy[min(m, len(xy)) - 1], 26, t)
    card(d, 1240, 170, 1860, 390)
    shadow_text(d, (1550, 250), 'MOST STORMS', F_SUB, WHITE)
    shadow_text(d, (1550, 330), 'PASS THROUGH HERE', F_LABEL, AMBER)
    d.text((W - 30, VB + 6), 'STORM TRACKS (ILLUSTRATIVE)', font=F_SMALL, fill=GREY, anchor='rb')
    top_label(img, 'HURRICANES')
    return img

CAP17 = [(0, 4.5, 'Second, the weather. This is Hurricane Andrew in 1992, seen from a satellite.', ['Hurricane', 'Andrew']),
         (4.5, 8.5, 'NOAA says most Atlantic tropical storms and hurricanes pass through this region.', ['most', 'hurricanes'])]


# ---------- 18. the Gulf Stream (NASA MODIS temperature image) ----------
def c18(t):
    img = photo(PHOTO_GST, t, 13.0, zoom=(1.0, 1.15), pan=(0.4, 0.55, 0.45, 0.62), top=0, bottom=VB + 40, dim=0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    card(d, 1230, 160, 1860, 380)
    shadow_text(d, (1545, 230), 'THE GULF STREAM', F_SUB, WHITE)
    shadow_text(d, (1545, 310), 'WARM WATER IN ORANGE', F_LABEL, AMBER)
    a = ramp(t, 4.5, 4.8)
    card(d, 1230, 420, 1860, 620, a)
    shadow_text(d, (1545, 480), '40–50 MILES WIDE', F_SUB, WHITE, a)
    shadow_text(d, (1545, 560), '2–4 KNOTS', pop(t, 4.5, 48, name='InterDisplay-Bold.otf'), CYAN, a)
    a2 = ramp(t, 9.0, 9.3)
    card(d, 1230, 660, 1860, 790, a2)
    shadow_text(d, (1545, 725), 'WAVES 2–3× HIGHER', F_SUB, RED, a2)
    credit(d, 'NASA/GSFC, MODIS Ocean Group; SST by R. Evans et al., U. Miami (public domain)')
    top_label(img, 'A RIVER IN THE OCEAN')
    return img

CAP18 = [(0.0, 1.86, 'Third, the Gulf Stream, shown here in orange:', ['Gulf', 'Stream,']),
         (1.86, 4.5, 'a warm current that runs along the western edge of the Triangle.', ['warm', 'current']),
         (4.5, 9, "It's about 40 to 50 miles wide and flows at two to four knots.", ['40', '50', 'miles', 'four', 'knots.']),
         (9.0, 11.23, 'NOAA says it can cause rapid, sometimes violent, changes in weather…', ['violent,']),
         (11.23, 13.0, '…and waves inside it can be two or three times higher.', ['two', 'three', 'higher.'])]


# ---------- 19. shallow banks (NASA/USGS photo of Bimini) ----------
def c19(t):
    img = photo(PHOTO_BIMINI, t, 10.0, zoom=(1.0, 1.2), pan=(0.45, 0.45, 0.5, 0.5), top=0, bottom=VB + 40, dim=0.9)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 3.5, 3.8)
    shadow_text(d, (420, 300), 'DEEP OCEAN', F_MED, CYAN, a)
    shadow_text(d, (1300, 640), 'SHALLOW BANK', F_MED, AMBER, a)
    card(d, 1220, 160, 1860, 380)
    shadow_text(d, (1540, 230), 'BIMINI, BAHAMAS', F_SUB, WHITE)
    shadow_text(d, (1540, 310), 'SEEN FROM SPACE, 1984', F_LABEL, AMBER)
    credit(d, 'NASA / USGS (public domain)')
    top_label(img, 'TREACHEROUS SHALLOWS')
    return img

CAP19 = [(0, 3.5, 'Fourth, the sea floor. In this photo from space, the deep ocean is dark blue…', ['deep', 'ocean', 'dark']),
         (3.5, 6.5, '…and the shallow Great Bahama Bank is pale.', ['shallow', 'Great', 'Bahama']),
         (6.5, 8.63, 'NOAA warns that these shallow waters around the islands…', ['shallow']),
         (8.63, 10.0, '…are treacherous to ship navigation.', ['treacherous'])]


# ---------- 20. the compass ----------
def c20(t):
    img, d = new()
    compass(d, 480, 450, 230, math.radians(lerp(0, 8, ease(ramp(t, 3.0, 5.0)))))
    a = ramp(t, 0.5, 0.8)
    card(d, 900, 180, 1840, 420, a)
    shadow_text(d, (1370, 255), 'MAGNETIC NORTH ≠ TRUE NORTH', F_SUB, WHITE, a)
    shadow_text(d, (1370, 345), 'HERE THEY CAN LINE UP (NOAA)', F_LABEL, AMBER, a)
    a2 = ramp(t, 6.5, 6.8)
    card(d, 900, 470, 1840, 690, a2)
    shadow_text(d, (1370, 545), 'US NAVY:', F_SUB, CYAN, a2)
    shadow_text(d, (1370, 625), 'NOT AN ISSUE HERE SINCE THE 1800s', F_LABEL, WHITE, a2)
    top_label(img, 'THE COMPASS MYTH')
    return img

CAP20 = [(0, 3, 'And the famous compass problem?', ['compass']),
         (3.0, 5.3, "NOAA says there's some evidence that here, a magnetic compass sometimes points…", ['magnetic']),
         (5.3, 6.5, '…to true north instead of magnetic north.', ['true', 'north', 'magnetic']),
         (6.5, 8.3, 'But the Navy says that compass variation in the region…', ['Navy']),
         (8.3, 10.5, '…apparently stopped being a problem back in the nineteenth century.', ['nineteenth', 'century.'])]


# ---------- 21. methane ----------
def c21(t):
    img, d = new()
    sl = 330
    d.rectangle([0, sl, W, 700], fill=(16, 34, 56))
    pts = [(x, sl + 6 * math.sin(x / 60 + t * 2)) for x in range(0, W + 20, 20)]
    d.line(pts, fill=(110, 160, 200, 160), width=3)
    sea = [(x, 640 - 50 * math.sin(x / 400) - 15 * math.sin(x / 130)) for x in range(0, W + 20, 20)]
    d.polygon(sea + [(W, VB + 40), (0, VB + 40)], fill=(70, 56, 42))
    for x in range(300, 1500, 160):
        d.ellipse([x - 50, 700, x + 50, 735], fill=(200, 220, 235, 160))
    d.text((900, 775), 'METHANE ICE (GAS HYDRATE) IN THE SEABED', font=F_SMALL, fill=GREY, anchor='mm')
    a = ramp(t, 0.5, 1.0) * (1 - ramp(t, 9.0, 9.5))
    rng = np.random.default_rng(3)
    for i in range(70):
        bx = 700 + rng.uniform(-220, 220)
        ph = rng.uniform(0, 1)
        q = ((t * 0.35 + ph) % 1.0)
        by = lerp(640, sl + 10, q)
        r = 4 + 10 * q
        d.ellipse([bx - r, by - r, bx + r, by + r], outline=A((210, 235, 255), a * 0.8), width=2)
    sink = ease(ramp(t, 2.5, 5.0)) * (1 - ramp(t, 9.0, 9.5))
    sx, sy = 700, sl - 20 + 70 * sink
    d.polygon([(sx - 120, sy), (sx + 140, sy), (sx + 100, sy + 40), (sx - 100, sy + 40)], fill=(150, 156, 170))
    d.rectangle([sx - 40, sy - 50, sx + 40, sy], fill=(120, 126, 140))
    card(d, 1240, 150, 1860, 300)
    if t < 9.0:
        shadow_text(d, (1550, 225), 'METHANE BUBBLES?', F_SUB, WHITE)
    else:
        shadow_text(d, (1550, 225), 'ONLY A THEORY', pop(t, 9.0, 56), AMBER)
    a3 = ramp(t, 5.0, 5.3)
    if a3 > 0:
        card(d, 1240, 420, 1860, 640, a3)
        shadow_text(d, (1550, 490), 'BIG DEPOSIT: BLAKE RIDGE', F_LABEL, WHITE, a3)
        shadow_text(d, (1550, 570), 'NORTH OF THE TRIANGLE', F_LABEL, CYAN, a3)
    top_label(img, 'CHAPTER 7 · THE WILDER IDEAS')
    return img

CAP21 = [(0.0, 2.39, 'One popular theory blames methane gas from the seabed…', ['methane', 'gas']),
         (2.39, 5.0, '…bubbling up and making the water too thin to float a ship.', ['float']),
         (5.0, 6.84, 'Methane ice, called gas hydrate, does lie off the US coast…', ['gas', 'hydrate,']),
         (6.84, 9.0, '…but a big known deposit, at Blake Ridge, sits north of the Triangle.', ['Blake', 'Ridge,', 'north']),
         (9, 11.5, 'For now, the sinking-ship idea remains just a theory.', ['just', 'a', 'theory.'])]


# ---------- 22. aliens, Atlantis, time warps ----------
def c22(t):
    fl = lightning(t, (0.4, 1.4, 2.4, 3.4))
    img = sky_sea(t, 680, 0.6, fl * 0.35)
    d = ImageDraw.Draw(img, 'RGBA')
    words = [('ROGUE WAVES?', WHITE), ('ATLANTIS?', AMBER), ('TIME WARPS?', CYAN), ('ALIENS?', WHITE)]
    for i, (w_, col) in enumerate(words):
        t0 = 0.4 + i * 1.0
        a = ramp(t, t0, t0 + 0.12) * (1 - ramp(t, 5.0, 5.3))
        shadow_text(d, (190, 200 + i * 115), w_, pop(t, t0, 90), col, a, 'lm')
    a = ramp(t, 5.3, 5.6)
    if a > 0:
        rows = [('STORMS', 5.6), ('BUSY SEAS', 6.4), ('STORIES THAT GREW', 7.2)]
        shadow_text(d, (190, 200), 'THE RECORDS SAY:', F_MED, WHITE, a, 'lm')
        for i, (s, t0) in enumerate(rows):
            aa = ramp(t, t0, t0 + 0.15)
            tick(d, 220, 320 + i * 100, True, aa)
            shadow_text(d, (280, 320 + i * 100), s, pop(t, t0, 64), AMBER, aa, 'lm')
    top_label(img, 'THE THEORIES')
    return img

CAP22 = [(0, 5, 'Others blame rogue waves, Atlantis, time warps, or even aliens.', ['rogue', 'Atlantis,', 'aliens.']),
         (5.0, 7.21, 'But as Kusche found, the records point to something simpler:', ['simpler:']),
         (7.21, 9.5, 'storms, busy seas, and stories that grew with every retelling.', ['storms,', 'busy', 'seas,', 'grew'])]


# ---------- 23. loop back + end ----------
def c23(t):
    fl = lightning(t, (0.3, 6.0, 11.0))
    cam = Cam(-72.0, 25.4, lerp(52, 46, ease(ramp(t, 0, 14))))
    img = map_img(cam, fl * 0.3, water=(9, 17, 31))
    img, pts = triangle(img, cam, t, fill_a=80)
    d = ImageDraw.Draw(img, 'RGBA')
    fo = 1 - ramp(t, 15.2, 15.6)
    card(d, 1130, 230, 1860, 560, fo)
    if t < 9.0:
        shadow_text(d, (1495, 330), 'CURSED', F_TITLE, WHITE, fo)
        shadow_text(d, (1495, 460), 'WATERS?', F_TITLE, RED, fo * ramp(t, 0.2, 0.4))
    else:
        shadow_text(d, (1495, 330), 'OR JUST', pop(t, 9.0, 110), WHITE, fo)
        shadow_text(d, (1495, 460), 'A BUSY SEA?', pop(t, 9.2, 90), AMBER, fo * ramp(t, 9.2, 9.4))
    top_label(img, 'STILL DEBATED', fo)
    a2 = ramp(t, 15.6, 16.0)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(215 * a2)))
        text_c(d, (W / 2, 380), 'FOLLOW', F_HUGE, A(WHITE, a2))
        text_c(d, (W / 2, 500), 'for more unexplained history', F_MED, A(AMBER, a2))
    return img

CAP23 = [(0, 4.5, 'So, is the Bermuda Triangle cursed?', ['cursed?']),
         (4.5, 6.19, 'Ships and planes really were lost here…', ['really']),
         (6.19, 9.0, '…and some, like Flight 19 and the Cyclops, have never been found.', ['Flight', '19', 'Cyclops,', 'never']),
         (9.0, 12.93, 'But the experts say these waters are no more dangerous…', ['no', 'more']),
         (12.93, 15.5, '…than any other busy stretch of sea.', ['busy'])]


SCENES = [
    ('c01', c01, 15.0, CAP01), ('c02', c02, 8.0, CAP02), ('c03', c03, 8.0, CAP03), ('c04', c04, 9.0, CAP04),
    ('c05', c05, 8.5, CAP05), ('c06', c06, 9.5, CAP06), ('c07', c07, 13.5, CAP07), ('c08', c08, 12.0, CAP08),
    ('c09', c09, 12.5, CAP09), ('c10', c10, 9.0, CAP10), ('c11', c11, 9.0, CAP11), ('c12', c12, 11.5, CAP12),
    ('c13', c13, 16.0, CAP13), ('c14', c14, 11.0, CAP14), ('c15', c15, 9.5, CAP15), ('c16', c16, 8.0, CAP16),
    ('c17', c17, 8.5, CAP17), ('c18', c18, 13.0, CAP18), ('c19', c19, 10.0, CAP19), ('c20', c20, 10.5, CAP20),
    ('c21', c21, 11.5, CAP21), ('c22', c22, 9.5, CAP22), ('c23', c23, 17.0, CAP23),
]

OUTRO = 'Cursed waters, or just a busy sea? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    "The US Board on Geographic Names doesn't recognise the name…":
        "The U.S. Board on Geographic Names doesn't recognise the name,",
    'On the 5th of December 1945, five Navy Avenger torpedo bombers…':
        'On the fifth of December, nineteen forty-five, five Navy Avenger torpedo bombers',
    '…took off from Fort Lauderdale, Florida.':
        'took off from Fort Lauderdale, Florida.',
    'That afternoon, the flight leader, Lieutenant Charles Taylor…':
        'That afternoon, the flight leader, Lieutenant Charles Taylor,',
    '…radioed that both his compasses were out.':
        'radioed that both his compasses were out.',
    'Around 6:20 that evening, Taylor told the others…':
        'Around six twenty that evening, Taylor told the others',
    '…that when the first plane dropped below ten gallons, they would all go down together.':
        'that when the first plane dropped below ten gallons, they would all go down together.',
    'A Mariner flying boat, called Training 49, took off to search for them…':
        'A Mariner flying boat, called Training forty-nine, took off to search for them,',
    '…with thirteen men aboard.':
        'with thirteen men aboard.',
    'At 7:50, a passing tanker, the Gaines Mills…':
        'At seven fifty, a passing tanker, the Gaines Mills,',
    '…saw flames leap a hundred feet into the sky…':
        'saw flames leap a hundred feet into the sky,',
    'The USS Cyclops, a huge Navy coal ship, left Barbados for Baltimore…':
        'The U.S.S. Cyclops, a huge Navy coal ship, left Barbados for Baltimore,',
    '…with more than 300 people aboard…':
        'with more than three hundred people aboard,',
    'She sent no SOS. Her wreck has never been found…':
        'She sent no S.O.S. Her wreck has never been found,',
    '…and the Navy says the cause is still unknown.':
        'and the Navy says the cause is still unknown.',
    'In 1950, an Associated Press writer, E.V.W. Jones, wrote about Flight 19.':
        'In nineteen fifty, an Associated Press writer, E. V. W. Jones, wrote about Flight nineteen.',
    'In 1964, the writer Vincent Gaddis gave it a name, in the pulp magazine Argosy…':
        'In nineteen sixty-four, the writer Vincent Gaddis gave it a name, in the pulp magazine Argosy:',
    '…the Bermuda Triangle.':
        'the Bermuda Triangle.',
    'Then a librarian at Arizona State University, Larry Kusche…':
        'Then a librarian at Arizona State University, Larry Koo-shee,',
    '…went back to the original records:':
        'went back to the original records.',
    'There is no evidence that mysterious disappearances happen here more often…':
        'There is no evidence that mysterious disappearances happen here more often',
    '…than in any other busy stretch of ocean.':
        'than in any other busy stretch of ocean.',
    'The US Navy and Coast Guard say there are no supernatural explanations…':
        'The U.S. Navy and Coast Guard say there are no supernatural explanations',
    '…for disasters at sea.':
        'for disasters at sea.',
    "The insurer Lloyd's of London and the US Coast Guard…":
        "The insurer Lloyd's of London and the U.S. Coast Guard",
    "…both say the area isn't unusually dangerous.":
        "both say the area isn't unusually dangerous.",
    "And a 2013 WWF study of the world's most dangerous seas for shipping…":
        "And a twenty thirteen W W F study of the world's most dangerous seas for shipping",
    "…didn't even list it.":
        "didn't even list it.",
    'NOAA says it can cause rapid, sometimes violent, changes in weather…':
        'Noah says it can cause rapid, sometimes violent, changes in weather,',
    '…and waves inside it can be two or three times higher.':
        'and waves inside it can be two or three times higher.',
    'NOAA warns that these shallow waters around the islands…':
        'Noah warns that these shallow waters around the islands',
    '…are treacherous to ship navigation.':
        'are treacherous to ship navigation.',
    "NOAA says there's some evidence that here, a magnetic compass sometimes points…":
        "Noah says there's some evidence that here, a magnetic compass sometimes points",
    '…to true north instead of magnetic north.':
        'to true north, instead of magnetic north.',
    'But the Navy says that compass variation in the region…':
        'But the Navy says that compass variation in the region',
    '…apparently stopped being a problem back in the nineteenth century.':
        'apparently stopped being a problem back in the nineteenth century.',
    'One popular theory blames methane gas from the seabed…':
        'One popular theory blames methane gas from the seabed,',
    '…bubbling up and making the water too thin to float a ship.':
        'bubbling up and making the water too thin to float a ship.',
    'Methane ice, called gas hydrate, does lie off the US coast…':
        'Methane ice, called gas hydrate, does lie off the U.S. coast,',
    '…but a big known deposit, at Blake Ridge, sits north of the Triangle.':
        'but a big known deposit, at Blake Ridge, sits north of the Triangle.',
    'But as Kusche found, the records point to something simpler:':
        'But as Koo-shee found, the records point to something simpler:',
    'Ships and planes really were lost here…':
        'Ships and planes really were lost here,',
    '…and some, like Flight 19 and the Cyclops, have never been found.':
        'and some, like Flight nineteen and the Cyclops, have never been found.',
    'But the experts say these waters are no more dangerous…':
        'But the experts say these waters are no more dangerous',
    '…than any other busy stretch of sea.':
        'than any other busy stretch of sea.',
    'On the 5th of December 1945, five Navy Avenger torpedo bombers took off from Fort Lauderdale, Florida.':
        'On the fifth of December, nineteen forty-five, five Navy Avenger torpedo bombers took off from Fort Lauderdale, Florida.',
    'Inside lies roughly 500,000 square miles of ocean.': 'Inside lies roughly five hundred thousand square miles of ocean.',
    'Around 6:20 that evening, Taylor told the others that when the first plane dropped below ten gallons, they would all go down together.':
        'Around six twenty that evening, Taylor told the others that when the first plane dropped below ten gallons, they would all go down together.',
    'Its last radio call came at 7:30 that evening.': 'Its last radio call came at seven thirty that evening.',
    'At 7:50, a passing tanker, the Gaines Mills, saw flames leap a hundred feet into the sky…':
        'At seven fifty, a passing tanker, the Gaines Mills, saw flames leap a hundred feet into the sky,',
    '…and later sailed through a big pool of oil.': 'and later sailed through a big pool of oil.',
    'Twenty-seven years earlier, in March 1918, the US Navy lost something far bigger.':
        'Twenty-seven years earlier, in March nineteen eighteen, the U.S. Navy lost something far bigger.',
    'The USS Cyclops, a huge Navy coal ship, left Barbados for Baltimore with more than 300 people aboard…':
        'The U.S.S. Cyclops, a huge Navy coal ship, left Barbados for Baltimore with more than three hundred people aboard,',
    '…and about 11,000 tons of manganese ore in her holds.': 'and about eleven thousand tons of manganese ore in her holds.',
    'She sent no SOS. Her wreck has never been found, and the Navy says the cause is still unknown.':
        'She sent no S.O.S. Her wreck has never been found, and the Navy says the cause is still unknown.',
    'The legend itself was built in print. In 1950, an Associated Press writer, E.V.W. Jones, wrote about Flight 19.':
        'The legend itself was built in print. In nineteen fifty, an Associated Press writer, E. V. W. Jones, wrote about Flight nineteen.',
    'In 1952, Fate magazine called it a "sea mystery at our back door".': 'In nineteen fifty-two, Fate magazine called it a sea mystery at our back door.',
    'In 1964, the writer Vincent Gaddis gave it a name, in the pulp magazine Argosy: the Bermuda Triangle.':
        'In nineteen sixty-four, the writer Vincent Gaddis gave it a name, in the pulp magazine Argosy: the Bermuda Triangle.',
    "In 1974, Charles Berlitz's book, The Bermuda Triangle, became a bestseller…":
        "In nineteen seventy-four, Charles Berlitz's book, The Bermuda Triangle, became a bestseller,",
    '…and blamed, among other things, the lost city of Atlantis.': 'and blamed, among other things, the lost city of Atlantis.',
    'Then a librarian at Arizona State University, Larry Kusche, went back to the original records:':
        'Then a librarian at Arizona State University, Larry Koo-shee, went back to the original records.',
    'So what do scientists say? NOAA, the US ocean agency, is blunt.': 'So what do scientists say? Noah, the U.S. ocean agency, is blunt.',
    'The US Navy and Coast Guard say there are no supernatural explanations for disasters at sea.':
        'The U.S. Navy and Coast Guard say there are no supernatural explanations for disasters at sea.',
    "The insurer Lloyd's of London and the US Coast Guard both say the area isn't unusually dangerous.":
        "The insurer Lloyd's of London and the U.S. Coast Guard both say the area isn't unusually dangerous.",
    "And a 2013 WWF study of the world's most dangerous seas for shipping didn't even list it.":
        "And a twenty thirteen W W F study of the world's most dangerous seas for shipping didn't even list it.",
    'Second, the weather. This is Hurricane Andrew in 1992, seen from a satellite.':
        'Second, the weather. This is Hurricane Andrew in nineteen ninety-two, seen from a satellite.',
    'NOAA says most Atlantic tropical storms and hurricanes pass through this region.':
        'Noah says most Atlantic tropical storms and hurricanes pass through this region.',
    "It's about 40 to 50 miles wide and flows at two to four knots.": "It's about forty to fifty miles wide, and flows at two to four knots.",
    'NOAA says it can cause rapid, sometimes violent, changes in weather, and waves inside it can be two or three times higher.':
        'Noah says it can cause rapid, sometimes violent, changes in weather, and waves inside it can be two or three times higher.',
    '…and the shallow Great Bahama Bank is pale.': 'and the shallow Great Bahama Bank is pale.',
    'Fourth, the sea floor. In this photo from space, the deep ocean is dark blue…': 'Fourth, the sea floor. In this photo from space, the deep ocean is dark blue,',
    'NOAA warns that these shallow waters around the islands are treacherous to ship navigation.':
        'Noah warns that these shallow waters around the islands are treacherous to ship navigation.',
    "NOAA says there's some evidence that here, a magnetic compass sometimes points to true north instead of magnetic north.":
        "Noah says there's some evidence that here, a magnetic compass sometimes points to true north, instead of magnetic north.",
    'But as Kusche found, the records point to something simpler: storms, busy seas, and stories that grew with every retelling.':
        'But as Koo-shee found, the records point to something simpler: storms, busy seas, and stories that grew with every retelling.',
    'Ships and planes really were lost here, and some, like Flight 19 and the Cyclops, have never been found.':
        'Ships and planes really were lost here, and some, like Flight nineteen and the Cyclops, have never been found.',
    'It was a training flight over the Bahamas, called Flight 19, with fourteen men aboard.':
        'It was a training flight over the Bahamas, called Flight nineteen, with fourteen men aboard.',
}


def SFX(tr, G):
    tr.wind([(0, 0.55), (G('c02', 0), 0.25), (G('c05', 0), 0.6), (G('c06', 0), 0.45), (G('c07', 0), 0.4), (G('c08', 0), 0.35),
             (G('c09', 0), 0.2), (G('c10', 0), 0.7), (G('c11', 0), 0.15), (G('c14', 0), 0.2), (G('c16', 0), 0.25),
             (G('c17', 0), 0.6), (G('c18', 0), 0.35), (G('c20', 0), 0.2), (G('c21', 0), 0.15), (G('c22', 0), 0.6),
             (G('c23', 0), 0.55), (G('c23', 16.0), 0.25), (G('c23', 17.0), 0.0)])
    tr.waves(G('c01', 0), G('c02', 2.0), 0.35)
    for k in (0.0, 1.6, 4.2, 8.5):
        tr.boom(G('c01', k), 0.55 if k else 0.7, 4.0)
    tr.whoosh(G('c02', 0.5), G('c02', 4.0), 0.1, 300, 1200)
    tr.boom(G('c02', 4.5), 0.25)
    tr.boom(G('c03', 4.5), 0.25)
    tr.whoosh(G('c04', 0.5), G('c04', 9.0), 0.15, 200, 900)
    tr.waves(G('c05', 0), G('c06', 9.5), 0.3)
    tr.boom(G('c05', 5.2), 0.5, 4.0)
    tr.boom(G('c06', 4.5), 0.3)
    tr.whoosh(G('c07', 0.3), G('c07', 6.5), 0.15, 200, 1000)
    tr.boom(G('c07', 7.5), 0.8, 4.0)
    tr.crackle(G('c07', 7.5), G('c07', 10.0), 0.2)
    tr.rumble(G('c07', 7.5), G('c07', 10.0), 0.3)
    tr.waves(G('c08', 0), G('c08', 12.0), 0.3)
    tr.boom(G('c08', 8.0), 0.3)
    tr.waves(G('c09', 0), G('c09', 12.5), 0.2)
    tr.boom(G('c09', 11.0), 0.35)
    tr.waves(G('c10', 0), G('c10', 9.0), 0.45)
    tr.boom(G('c10', 2.0), 0.5, 4.0)
    tr.boom(G('c10', 6.5), 0.45, 4.0)
    tr.rumble(G('c10', 0.0), G('c10', 4.0), 0.25)
    tr.whoosh(G('c11', 0.0), G('c11', 0.6), 0.12, 500, 2500)
    tr.whoosh(G('c11', 4.5), G('c11', 5.1), 0.12, 500, 2500)
    tr.whoosh(G('c12', 4.5), G('c12', 5.1), 0.12, 500, 2500)
    tr.boom(G('c12', 8.5), 0.3)
    for k in (4.5, 5.1, 5.7, 6.3):
        tr.snaps(G('c13', k), G('c13', k + 0.3), 4, 0.15)
    for k in (9.0, 12.0, 13.5):
        tr.boom(G('c13', k), 0.22)
    tr.boom(G('c14', 7.0), 0.25)
    tr.boom(G('c15', 7.5), 0.3)
    tr.waves(G('c16', 0), G('c16', 8.0), 0.3)
    tr.rumble(G('c17', 0), G('c17', 4.5), 0.3)
    tr.waves(G('c17', 4.5), G('c17', 8.5), 0.35)
    tr.waves(G('c18', 0), G('c19', 10.0), 0.3)
    tr.boom(G('c18', 9.0), 0.25)
    tr.whoosh(G('c20', 3.0), G('c20', 5.0), 0.08, 400, 1200)
    tr.gurgle(G('c21', 0.5), G('c21', 9.0), 0.22)
    tr.boom(G('c21', 9.0), 0.3)
    for k in range(4):
        tr.boom(G('c22', 0.4 + k * 1.0), 0.35)
    tr.rumble(G('c22', 0.3), G('c22', 4.5), 0.3)
    tr.waves(G('c22', 0), G('c22', 9.5), 0.3)
    tr.waves(G('c23', 0), G('c23', 17.0), 0.3)
    for k in (0.3, 6.0, 11.0):
        tr.boom(G('c23', k), 0.45, 4.0)
