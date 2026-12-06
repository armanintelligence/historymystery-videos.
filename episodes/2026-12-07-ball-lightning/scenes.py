"""Episode: Ball lightning. The 1963 airliner sighting and the 2012 Qinghai spectrum.
Visuals: an empty aircraft cabin, a plane plan view, maps, storm landscapes, a spectrum, soil.
No people, animals or birds (seats are empty)."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
from lib import *

RED = (255, 90, 70)
VIOLET = (200, 170, 255)
NYC = (-74.0, 40.7)
DCA = (-77.04, 38.9)
QINGHAI = (96.5, 35.6)


def fit_font(d, s, maxw, start=150):
    size = start
    while size > 40:
        f = font('InterDisplay-Black.otf', size)
        if d.textlength(s, font=f) <= maxw:
            return f
        size -= 6
    return font('InterDisplay-Black.otf', 40)


def shadow_text(d, xy, s, f, fill, a=1.0):
    x, y = xy
    for dx, dy in ((4, 4), (-2, 3), (3, -2)):
        d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, int(200 * a)), anchor='mm')
    d.text((x, y), s, font=f, fill=fill + (int(255 * a),), anchor='mm')


def orb(arr, x, y, r, t, col=(170, 140, 255), k=1.0):
    """Glowing ball of light: halo + hot core, flickering."""
    f = (0.9 + 0.1 * math.sin(t * 23) * math.sin(t * 7.1)) * k
    glow(arr, x, y, r * 4.0, col, 0.55 * f)
    glow(arr, x, y, r * 1.8, tuple(min(c + 60, 255) for c in col), 1.0 * f)
    glow(arr, x, y, r * 0.8, (255, 250, 255), 2.2 * f)


def bolt(seed, x0, y0, x1, y1, n=14, jag=55):
    rng = np.random.default_rng(seed)
    pts = []
    for i in range(n + 1):
        k = i / n
        j = 0 if i in (0, n) else rng.uniform(-jag, jag)
        pts.append((lerp(x0, x1, k) + j, lerp(y0, y1, k)))
    return pts


def draw_bolt(img, pts, a):
    if a <= 0:
        return img
    arr = to_arr(img)
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        for q in (0.0, 0.5):
            glow(arr, lerp(xa, xb, q), lerp(ya, yb, q), 26, (150, 170, 255), 0.35 * a)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.line(pts, fill=(235, 240, 255, int(255 * a)), width=7)
    return img


def flash(img, k):
    if k <= 0.01:
        return img
    arr = to_arr(img)
    arr += 255 * k * np.array([0.85, 0.9, 1.0], np.float32)
    return to_img(arr)


# ---------- the cabin, seen down the aisle (seats are empty) ----------
CX, CY = 540, 640
ZMAX = 13.5

def cabin(t, oz, ox=0.0, oy=0.15, foc=330, win=0.0, orb_k=1.0, col=(170, 140, 255)):
    def P(X, Y, Z):
        s = foc / Z
        return (CX + X * s, CY + Y * s)

    def fog(c, Z, m=1.0):
        k = min(Z / ZMAX, 1) ** 0.8
        return tuple(int(lerp(c_ * m, b, k)) for c_, b in zip(c, (9, 12, 22)))

    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    Z0 = 0.5
    d.polygon([P(-2, -1.3, Z0), P(2, -1.3, Z0), P(2, -1.3, ZMAX), P(-2, -1.3, ZMAX)], fill=(16, 20, 32))
    d.polygon([P(-2, 1.5, Z0), P(2, 1.5, Z0), P(2, 1.5, ZMAX), P(-2, 1.5, ZMAX)], fill=(20, 20, 28))
    d.polygon([P(-0.32, 1.5, Z0), P(0.32, 1.5, Z0), P(0.32, 1.5, ZMAX), P(-0.32, 1.5, ZMAX)], fill=(38, 30, 46))
    for sg in (-1, 1):
        d.polygon([P(sg * 2, -1.3, Z0), P(sg * 2, -1.3, ZMAX), P(sg * 2, 1.5, ZMAX), P(sg * 2, 1.5, Z0)], fill=(24, 30, 46))
    # far bulkhead with the cockpit door
    d.polygon([P(-2, -1.3, ZMAX), P(2, -1.3, ZMAX), P(2, 1.5, ZMAX), P(-2, 1.5, ZMAX)], fill=(32, 38, 56))
    d.polygon([P(-0.38, -0.7, ZMAX), P(0.38, -0.7, ZMAX), P(0.38, 1.5, ZMAX), P(-0.38, 1.5, ZMAX)], fill=(12, 14, 22))
    # windows
    for sg in (-1, 1):
        for z in np.arange(1.0, ZMAX - 0.6, 0.9):
            q = [P(sg * 2, -0.32, z), P(sg * 2, -0.32, z + 0.34), P(sg * 2, 0.12, z + 0.34), P(sg * 2, 0.12, z)]
            wc = tuple(int(lerp(c, 235, win)) for c in (10, 16, 30))
            d.polygon(q, fill=wc, outline=fog((70, 82, 105), z))
    # overhead bins
    for sg in (-1, 1):
        d.polygon([P(sg * 1.25, -0.72, Z0), P(sg * 2, -0.72, Z0), P(sg * 2, -0.72, ZMAX), P(sg * 1.25, -0.72, ZMAX)], fill=(30, 36, 52))
        d.polygon([P(sg * 1.25, -1.3, Z0), P(sg * 1.25, -0.72, Z0), P(sg * 1.25, -0.72, ZMAX), P(sg * 1.25, -1.3, ZMAX)], fill=(40, 47, 66))
    # ceiling lights strip (off, night flight)
    d.polygon([P(-0.15, -1.3, Z0), P(0.15, -1.3, Z0), P(0.15, -1.3, ZMAX), P(-0.15, -1.3, ZMAX)], fill=(28, 32, 46))
    # seats, far to near
    for z in np.arange(ZMAX - 0.9, 0.9, -0.85):
        for sg in (-1, 1):
            # aisle-facing side of the seat block
            d.polygon([P(sg * 0.36, 0.3, z), P(sg * 0.36, 0.3, z + 0.5), P(sg * 0.36, 1.5, z + 0.5), P(sg * 0.36, 1.5, z)],
                      fill=fog((52, 58, 84), z))
            for i in range(3):
                x0 = sg * (0.36 + i * 0.54)
                x1 = sg * (0.36 + i * 0.54 + 0.5)
                xa, xb = min(x0, x1), max(x0, x1)
                d.polygon([P(xa, 0.3, z), P(xb, 0.3, z), P(xb, 1.5, z), P(xa, 1.5, z)], fill=fog((40, 50, 82), z))
                d.polygon([P(xa + 0.04, 0.33, z), P(xb - 0.04, 0.33, z), P(xb - 0.04, 0.55, z), P(xa + 0.04, 0.55, z)], fill=fog((150, 160, 178), z, 0.9))
    arr = to_arr(img)
    if orb_k > 0 and oz > 0.4:
        x, y = P(ox, oy, oz)
        r = 0.11 * foc / oz * 1.8
        # light spilling onto the carpet and seat tops
        fx, fy = P(ox, 1.5, oz)
        glow(arr, fx, fy, r * 6, col, 0.25 * orb_k)
        orb(arr, x, y, r, t, col, orb_k)
    return to_img(arr)


# ---------- S1: hook ----------
def s1(t):
    oz = lerp(2.4, 1.4, ease(ramp(t, 0.0, 6.0)))
    foc = 330 * (1 + 0.05 * t)
    img = cabin(t, oz, ox=0.05 * math.sin(t * 1.3), oy=0.55 + 0.04 * math.sin(t * 2.1), foc=foc)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 3.0:
        f = fit_font(d, 'INSIDE A PLANE', 960, 150)
        shadow_text(d, (W / 2, 400), 'INSIDE A PLANE', f, WHITE)
        shadow_text(d, (W / 2, 520), 'BALL LIGHTNING', F_MED, AMBER)
    else:
        a = ramp(t, 3.0, 3.2)
        shadow_text(d, (W / 2, 420), '1963', F_BIG, WHITE, a)
        shadow_text(d, (W / 2, 580), 'A FLIGHT TO WASHINGTON', F_LABEL, AMBER, a)
    top_label(img, 'UNEXPLAINED FILES #13')
    return img

CAPS1 = [(0, 6.0, 'In 1963, a glowing ball floated down the aisle of a passenger plane.', ['1963,', 'glowing', 'ball', 'aisle', 'plane.'])]


# ---------- S2: the flight ----------
def plane_icon(d, x, y, ang, s=1.0, fill=WHITE):
    c, sn = math.cos(ang), math.sin(ang)
    def R(px, py):
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    d.polygon([R(30, 0), R(18, -5), R(-26, -5), R(-30, 0), R(-26, 5), R(18, 5)], fill=fill)
    d.polygon([R(6, -4), R(-8, -30), R(-14, -30), R(-6, -4)], fill=fill)
    d.polygon([R(6, 4), R(-8, 30), R(-14, 30), R(-6, 4)], fill=fill)
    d.polygon([R(-20, -3), R(-28, -13), R(-31, -13), R(-27, -3)], fill=fill)
    d.polygon([R(-20, 3), R(-28, 13), R(-31, 13), R(-27, 3)], fill=fill)


def s2(t):
    s = 210 * (1 + 0.04 * t)
    cam = Cam(-75.6, 39.85, s)
    img = draw_map(Image.new('RGB', (W, H)), cam)
    d = ImageDraw.Draw(img, 'RGBA')
    ax, ay = cam.xy(*NYC)
    bx, by = cam.xy(*DCA)
    for p, name, side in (((ax, ay), 'NEW YORK', 'r'), ((bx, by), 'WASHINGTON', 'l')):
        d.ellipse([p[0] - 12, p[1] - 12, p[0] + 12, p[1] + 12], fill=CYAN)
        if side == 'r':
            d.text((p[0] + 26, p[1]), name, font=F_LABEL, fill=WHITE, anchor='lm')
        else:
            d.text((p[0] - 26, p[1]), name, font=F_LABEL, fill=WHITE, anchor='rm')
    k = ease(ramp(t, 0.1, 5.0))
    L = math.dist((ax, ay), (bx, by))
    n = int(L * k // 26)
    for j in range(n):
        q0, q1 = j * 26 / L, (j * 26 + 14) / L
        d.line([lerp(ax, bx, q0), lerp(ay, by, q0), lerp(ax, bx, q1), lerp(ay, by, q1)], fill=AMBER, width=6)
    px, py = lerp(ax, bx, k), lerp(ay, by, k)
    plane_icon(d, px, py, math.atan2(by - ay, bx - ax), 1.6)
    fl = 0.0
    if t >= 2.2:
        fl = math.exp(-(t - 2.2) * 4)
        img = draw_bolt(img, bolt(5, px + 140, 240, px + 10, py - 10, 10, 40), 1 - ramp(t, 2.2, 2.9))
        arr = to_arr(img)
        glow(arr, px, py, 140, (170, 180, 255), 1.6 * fl)
        img = to_img(arr)
    img = flash(img, 0.75 * fl)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 2.4, 2.7)
    if a > 0:
        shadow_text(d, (W / 2, 1060), 'FLASH', F_HUGE, WHITE, a * (1 - ramp(t, 4.4, 4.7)))
    text_c(d, (W / 2, 290), '00:05 · 19 MARCH 1963', F_LABEL, AMBER)
    top_label(img, 'EASTERN AIRLINES FLIGHT 539')
    return img

CAPS2 = [(0, 4.5, 'A bright, loud flash surrounds the plane.', ['bright,', 'loud', 'flash'])]


# ---------- S3: plan view of the cabin ----------
FX = 540
NOSE, TAIL = 250, 1170
ROWS = [380 + i * 44 for i in range(17)]
WITNESS = (10, 2)  # row index, seat index (0-2 left, 3-5 right)

def fuselage(d):
    d.rounded_rectangle([FX - 170, NOSE + 60, FX + 170, TAIL], radius=60, fill=(26, 32, 48), outline=(80, 94, 122), width=4)
    d.pieslice([FX - 170, NOSE - 50, FX + 170, NOSE + 170], 180, 360, fill=(26, 32, 48), outline=(80, 94, 122), width=4)
    d.rectangle([FX - 166, NOSE + 58, FX + 166, NOSE + 66], fill=(26, 32, 48))
    d.polygon([(FX - 170, 700), (FX - 520, 860), (FX - 520, 900), (FX - 170, 820)], fill=(34, 42, 62))
    d.polygon([(FX + 170, 700), (FX + 520, 860), (FX + 520, 900), (FX + 170, 820)], fill=(34, 42, 62))
    d.line([FX - 150, NOSE + 110, FX + 150, NOSE + 110], fill=(80, 94, 122), width=4)
    d.text((FX, NOSE + 55), 'COCKPIT', font=F_SMALL, fill=GREY, anchor='mm')


def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    fuselage(d)
    for ri, y in enumerate(ROWS):
        for si in range(6):
            x = FX - 150 + si * 40 + (60 if si >= 3 else 0) + 4
            c = (52, 62, 92)
            d.rounded_rectangle([x, y, x + 32, y + 32], radius=6, fill=c)
    wr, ws = WITNESS
    wx = FX - 150 + ws * 40 + (60 if ws >= 3 else 0) + 4 + 16
    wy = ROWS[wr] + 16
    oy = lerp(NOSE + 110, 1000, ease(ramp(t, 0.3, 6.5)))
    arr = to_arr(img)
    orb(arr, FX, oy, 12, t)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.6, 0.9) * (1 - ramp(t, 3.4, 3.7))
    if a > 0:
        d.text((FX + 46, oy), '20+ cm', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='lm')
        d.ellipse([FX - 24, oy - 24, FX + 24, oy + 24], outline=AMBER + (int(255 * a),), width=3)
    a2 = ramp(t, 3.5, 3.8)
    if a2 > 0:
        d.rounded_rectangle([wx - 22, wy - 22, wx + 22, wy + 22], radius=8, outline=CYAN + (int(255 * a2),), width=5)
        d.text((wx - 40, wy - 4), 'A SCIENTIST', font=F_SMALL, fill=CYAN + (int(255 * a2),), anchor='rm')
        d.text((wx - 40, wy + 30), 'ON BOARD', font=F_SMALL, fill=CYAN + (int(255 * a2),), anchor='rm')
        if abs(oy - wy) < 140:
            d.line([wx + 22, wy, FX - 16, oy], fill=AMBER + (int(255 * a2),), width=4)
            d.text((FX + 46, oy), '≈ 50 cm away', font=F_LABEL, fill=AMBER + (int(255 * a2),), anchor='lm')
    top_label(img, 'DOWN THE AISLE')
    return img

CAPS3 = [(0, 3.5, 'A sphere just over 20 centimetres wide drifts out of the cockpit…', ['20', 'centimetres', 'cockpit…']),
         (3.5, 7.0, '…and past a scientist on board.', ['scientist'])]


# ---------- S4: what ball lightning is ----------
ORBS4 = [(250, 640, 0.3, (255, 110, 70)), (820, 520, 0.6, (255, 190, 90)), (420, 880, 1.0, (250, 245, 230)),
         (760, 830, 1.6, (120, 170, 255)), (560, 640, 2.2, (255, 160, 60))]
rng4 = np.random.default_rng(9)
TREES4 = [(x, rng4.uniform(60, 140)) for x in range(-20, W + 40, 34)]

def storm_bg(d, t, y1=1060):
    for i in range(0, y1, 6):
        k = i / y1
        d.rectangle([0, i, W, i + 6], fill=(int(10 + 14 * k), int(12 + 18 * k), int(22 + 30 * k)))
    for j in range(7):
        cx = (j * 190 + t * 18) % (W + 300) - 150
        d.ellipse([cx - 220, 200 + (j % 3) * 30, cx + 220, 360 + (j % 3) * 30], fill=(30, 34, 48))
    d.rectangle([0, y1, W, H], fill=(10, 16, 12))


def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    storm_bg(d, t)
    for x, h in TREES4:
        conifer(d, x, 1062, h, (14, 26, 18))
    img = draw_bolt(img, bolt(11, 150, 300, 90, 1060), 1 - ramp(t, 0.25, 0.7))
    img = flash(img, 0.4 * math.exp(-t * 6))
    arr = to_arr(img)
    for x, y, t0, col in ORBS4:
        a = ramp(t, t0, t0 + 0.3)
        if a > 0:
            orb(arr, x, y + 10 * math.sin(t * 2 + x), 14, t + x, col, a)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.5, 3.6))
    cm = int(round(lerp(1, 100, k)))
    shadow_text(d, (W / 2, 330), f'{cm} cm' if cm < 100 else '1 m', F_HUGE, WHITE)
    shadow_text(d, (W / 2, 440), 'WIDE · LASTS SECONDS', F_LABEL, AMBER)
    top_label(img, 'BALL LIGHTNING')
    return img

CAPS4 = [(0, 4.5, "It's ball lightning: glowing orbs seen in storms.", ['ball', 'lightning:', 'storms.'])]


# ---------- S5: against the wind, then gone ----------
rng5 = np.random.default_rng(3)
STREAKS = [(rng5.uniform(0, W), rng5.uniform(300, 1050), rng5.uniform(60, 160), rng5.uniform(500, 900)) for _ in range(60)]

def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    storm_bg(d, t)
    lean = -0.22 - 0.06 * math.sin(t * 3)
    for x, h in TREES4:
        conifer(d, x, 1062, h, (14, 26, 18), lean)
    for x, y, L, v in STREAKS:
        xx = (x - t * v) % (W + 200) - 100
        d.line([xx, y, xx + L, y + 6], fill=(150, 170, 200, 70), width=3)
    pop = 3.4
    ox = lerp(200, 820, ease(ramp(t, 0.0, pop)))
    oy = 820 - 60 * math.sin(t * 1.6)
    arr = to_arr(img)
    if t < pop:
        orb(arr, ox, oy, 15, t, (255, 170, 80))
    else:
        f = math.exp(-(t - pop) * 4)
        glow(arr, ox, oy, 200, (255, 200, 140), 2.0 * f)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    if t >= pop:
        r = 30 + (t - pop) * 500
        a = max(0, 1 - (t - pop) / 1.0)
        d.ellipse([ox - r, oy - r, ox + r, oy + r], outline=(255, 210, 160, int(230 * a)), width=8)
    if t < 2.0:
        shadow_text(d, (W / 2, 380), '← WIND', F_MED, CYAN)
        shadow_text(d, (W / 2, 470), 'ORB →', F_MED, AMBER)
    else:
        a = ramp(t, 2.0, 2.2)
        shadow_text(d, (W / 2, 380), 'SILENT…', F_MED, WHITE, a)
        a2 = ramp(t, pop, pop + 0.1)
        if a2 > 0:
            shadow_text(d, (W / 2, 500), 'OR BANG', F_HUGE, RED, a2)
    top_label(img, 'THEN IT VANISHES')
    return img

CAPS5 = [(0, 5.0, 'They drift, then vanish, silently or with a bang.', ['drift,', 'vanish,', 'bang.'])]


# ---------- S6: Qinghai 2012 ----------
GY6 = 1040
CAMX = 170
STRIKE = 800

def tripod_camera(d, x, base):
    d.line([x, base - 150, x - 50, base], fill=(120, 130, 150), width=6)
    d.line([x, base - 150, x + 50, base], fill=(120, 130, 150), width=6)
    d.line([x, base - 150, x, base], fill=(120, 130, 150), width=6)
    d.rounded_rectangle([x - 55, base - 215, x + 55, base - 145], radius=10, fill=(60, 66, 84))
    d.rectangle([x + 55, base - 200, x + 95, base - 160], fill=(80, 86, 104))
    d.ellipse([x + 85, base - 196, x + 101, base - 164], fill=(110, 210, 255))


def s6(t):
    if t < 3.0:
        k = ease(ramp(t, 0.0, 2.4))
        s = math.exp(lerp(math.log(7), math.log(24), k))
        cam = Cam(lerp(100, QINGHAI[0], k), lerp(34, QINGHAI[1], k), s)
        img = draw_map(Image.new('RGB', (W, H)), cam)
        d = ImageDraw.Draw(img, 'RGBA')
        x, y = cam.xy(*QINGHAI)
        a = ramp(t, 1.2, 1.5)
        q = ((t - 1.2) % 1.2) / 1.2
        pr = 40 + 50 * q
        d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=AMBER + (int(200 * a * (1 - q)),), width=4)
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=AMBER + (int(255 * a),))
        d.text((x, y - 100), 'QINGHAI PLATEAU', font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='ms')
        shadow_text(d, (W / 2, 330), '2012', F_BIG, WHITE, ramp(t, 0.0, 0.2))
        top_label(img, 'CHINA · JULY 2012')
        return img
    tt = t - 3.0
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    storm_bg(d, t, GY6)
    d.polygon([(0, GY6), (300, 980), (620, 1010), (1080, 960), (1080, GY6)], fill=(18, 22, 30))
    tripod_camera(d, CAMX, GY6 + 60)
    st = 0.6
    if tt >= st:
        img = draw_bolt(img, bolt(21, STRIKE + 60, 260, STRIKE, GY6), 1 - ramp(tt, st + 0.1, st + 0.5))
        img = flash(img, 0.5 * math.exp(-(tt - st) * 7))
    arr = to_arr(img)
    b0 = st + 0.35
    if tt >= b0:
        k = ramp(tt, b0, b0 + 2.6)
        col = tuple(int(c) for c in (lerp(220, 255, k), lerp(200, 90, k), lerp(255, 60, k)))
        ox, oy = STRIKE - 220 * k, GY6 - 40 - 120 * k
        orb(arr, ox, oy, 18, t, col, 1 - ramp(tt, b0 + 2.3, b0 + 2.7))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    ya = GY6 + 110
    d.line([CAMX + 100, ya, STRIKE, ya], fill=CYAN, width=4)
    d.line([CAMX + 100, ya - 16, CAMX + 100, ya + 16], fill=CYAN, width=4)
    d.line([STRIKE, ya - 16, STRIKE, ya + 16], fill=CYAN, width=4)
    d.text(((CAMX + 100 + STRIKE) / 2, ya - 14), '≈ 900 m', font=F_LABEL, fill=CYAN, anchor='ms')
    if tt >= b0:
        sec = min(tt - b0, 1.5) if tt - b0 < 2.4 else 1.5
        txt = f'{sec:.1f} s' if sec < 1.5 else '1.5 s +'
        shadow_text(d, (W / 2, 380), txt, F_HUGE, AMBER)
        shadow_text(d, (W / 2, 470), 'GLOWING', F_LABEL, WHITE)
    top_label(img, 'CAUGHT ON CAMERA')
    return img

CAPS6 = [(0, 4.0, 'In 2012, cameras in China filmed lightning strike the ground…', ['2012,', 'cameras', 'China', 'lightning']),
         (4.0, 7.5, '…then a glowing ball appeared and drifted upward.', ['glowing', 'ball'])]


# ---------- S7: the spectrum ----------
LINES7 = [(0.12, 'Fe', CYAN, 0.6), (0.30, 'Ca', AMBER, 1.3), (0.48, 'Si', WHITE, 2.0), (0.62, 'Fe', CYAN, 0.6),
          (0.76, 'Si', WHITE, 2.0), (0.90, 'Ca', AMBER, 1.3)]

def hue(k):
    stops = [(0, (120, 60, 200)), (0.2, (60, 90, 255)), (0.4, (60, 200, 220)), (0.55, (80, 220, 90)),
             (0.7, (240, 230, 70)), (0.85, (255, 140, 40)), (1, (200, 40, 40))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if a <= k <= b:
            q = (k - a) / (b - a)
            return tuple(int(lerp(x, y, q)) for x, y in zip(ca, cb))
    return stops[-1][1]


def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    x0, x1, y0, y1 = 90, 990, 560, 760
    reveal = ease(ramp(t, 0.0, 0.6))
    for x in range(x0, int(lerp(x0, x1, reveal))):
        c = hue((x - x0) / (x1 - x0))
        d.line([x, y0, x, y1], fill=tuple(int(v * 0.22) for v in c))
    d.rectangle([x0, y0, x1, y1], outline=(80, 94, 122), width=3)
    arr = to_arr(img)
    for p, el, col, t0 in LINES7:
        if t >= t0:
            x = lerp(x0, x1, p)
            f = 1 + 1.5 * math.exp(-(t - t0) * 5)
            c = hue(p)
            arr[y0 + 3:y1 - 2, int(x) - 4:int(x) + 5] = np.array([min(255, v * 0.5 + 140) for v in c], np.float32)
            glow(arr, x, (y0 + y1) / 2, 30, c, 0.35 * f)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for p, el, col, t0 in LINES7:
        if t >= t0:
            x = lerp(x0, x1, p)
            d.text((x, y0 - 24), el, font=F_MED, fill=col, anchor='ms')
    a = ramp(t, 2.8, 3.1)
    if a > 0:
        # soil cross-section
        layers = [(40, 58, 36), (74, 56, 40), (92, 70, 48), (64, 52, 44)]
        for i, c in enumerate(layers):
            d.rectangle([x0, 860 + i * 60, x1, 920 + i * 60], fill=c + (int(255 * a),))
        rng = np.random.default_rng(2)
        for _ in range(90):
            px, py = rng.uniform(x0 + 10, x1 - 10), rng.uniform(930, 1090)
            d.ellipse([px - 5, py - 4, px + 5, py + 4], fill=(150, 130, 100, int(220 * a)))
        shadow_text(d, (W / 2, 400), '= SOIL', F_HUGE, AMBER, a)
    else:
        text_c(d, (W / 2, 400), 'ITS LIGHT, SPLIT', F_MED, WHITE)
    top_label(img, 'THE FIRST SPECTRUM')
    return img

CAPS7 = [(0, 5.0, 'Its light held silicon, iron and calcium: the stuff of soil.', ['silicon,', 'iron', 'calcium:', 'soil.'])]


# ---------- S8: the theory, and the problem ----------
GY8 = 760

def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sw = 3.6
    if t < sw:
        for i in range(0, GY8, 6):
            k = i / GY8
            d.rectangle([0, i, W, i + 6], fill=(int(10 + 10 * k), int(12 + 14 * k), int(22 + 24 * k)))
        layers = [(40, 58, 36), (74, 56, 40), (92, 70, 48), (64, 52, 44), (52, 44, 40)]
        for i, c in enumerate(layers):
            d.rectangle([0, GY8 + i * 80, W, GY8 + 80 + i * 80], fill=c)
        img = draw_bolt(img, bolt(31, 600, 200, 540, GY8), 1 - ramp(t, 0.6, 1.0))
        img = flash(img, 0.45 * math.exp(-max(t - 0.3, 0) * 6) if t > 0.3 else 0)
        arr = to_arr(img)
        rng = np.random.default_rng(8)
        k = ease(ramp(t, 0.5, 2.6))
        for _ in range(60):
            sx, sy = 540 + rng.uniform(-90, 90), GY8 + rng.uniform(0, 60)
            tx, ty = 540 + rng.uniform(-30, 30), 620 + rng.uniform(-30, 30)
            px, py = lerp(sx, tx, k), lerp(sy, ty, k)
            glow(arr, px, py, 6, (255, 190, 110), 0.6 * (1 - ramp(t, 2.4, 2.8)))
        if t > 2.2:
            orb(arr, 540, 620, 22, t, (255, 170, 90), ramp(t, 2.2, 2.7))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        d.text((540, GY8 + 40), 'SILICON-RICH SOIL', font=F_LABEL, fill=WHITE, anchor='mm')
        shadow_text(d, (W / 2, 340), 'SOIL → VAPOUR → GLOW', F_MED, AMBER)
        top_label(img, 'THE LEADING THEORY · 2000')
        return img
    tt = t - sw
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.6, ymax=1150)
    # airliner side view: metal tube, no soil anywhere
    d.rounded_rectangle([120, 640, 960, 800], radius=80, fill=(150, 160, 178))
    d.polygon([(960, 660), (1060, 720), (960, 790)], fill=(150, 160, 178))
    d.polygon([(160, 650), (90, 520), (170, 520), (260, 650)], fill=(130, 140, 160))
    d.polygon([(420, 740), (640, 740), (520, 900), (440, 900)], fill=(120, 130, 150))
    for x in range(260, 920, 46):
        d.rounded_rectangle([x, 680, x + 22, 708], radius=8, fill=(30, 38, 58))
    arr = to_arr(img)
    orb(arr, lerp(820, 380, ease(ramp(tt, 0, 3.4))), 694, 10, t, (170, 140, 255))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(tt, 0.6, 0.9)
    if a > 0:
        shadow_text(d, (W / 2, 380), 'NO SOIL', F_HUGE, RED, a)
        shadow_text(d, (W / 2, 480), 'INSIDE A METAL PLANE', F_LABEL, WHITE, a)
    top_label(img, 'THE PROBLEM')
    return img

CAPS8 = [(0, 3.6, 'Lightning may turn soil into a glowing vapour.', ['soil', 'glowing', 'vapour.']),
         (3.6, 7.0, "But there's no soil inside a plane.", ['no', 'soil', 'plane.'])]


# ---------- S9: loop + end ----------
def s9(t):
    oz = lerp(1.6, 7.0, ease(ramp(t, 0.0, 5.0)))
    img = cabin(t, oz, oy=0.55, foc=330 * (1 + 0.03 * t), orb_k=1 - ramp(t, 4.6, 5.0))
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.2, 0.5) * (1 - ramp(t, 4.6, 4.9))
    if a > 0:
        f = fit_font(d, 'WHAT WAS IT?', 960, 140)
        shadow_text(d, (W / 2, 420), 'WHAT WAS IT?', f, WHITE, a)
    top_label(img, 'STILL UNEXPLAINED', 1 - ramp(t, 4.6, 4.9))
    a2 = ramp(t, 5.0, 5.4)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS9 = [(0, 5.0, 'So what floated down that aisle in 1963?', ['floated', 'aisle', '1963?'])]


SCENES = [
    ('s01', s1, 6.0, CAPS1),
    ('s02', s2, 4.5, CAPS2),
    ('s03', s3, 7.0, CAPS3),
    ('s04', s4, 4.5, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 7.5, CAPS6),
    ('s07', s7, 5.0, CAPS7),
    ('s08', s8, 7.0, CAPS8),
    ('s09', s9, 11.0, CAPS9),
]

OUTRO = 'Burning soil, or something else? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'In 1963, a glowing ball floated down the aisle of a passenger plane.': 'In nineteen sixty-three, a glowing ball floated down the aisle of a passenger plane.',
    'A sphere just over 20 centimetres wide drifts out of the cockpit…': 'A sphere just over twenty centimetres wide drifts out of the cockpit...',
    'In 2012, cameras in China filmed lightning strike the ground…': 'In twenty twelve, cameras in China filmed lightning strike the ground...',
    'So what floated down that aisle in 1963?': 'So what floated down that aisle in nineteen sixty-three?',
    "It's ball lightning: glowing orbs seen in storms.": "It's ball lightning. Glowing orbs, seen in storms.",
}


def SFX(tr, G):
    tr.wind([(0, 0.35), (G('s02', 0), 0.5), (G('s04', 0), 0.8), (G('s05', 0), 1.0), (G('s06', 0), 0.7),
             (G('s07', 0), 0.3), (G('s08', 0), 0.6), (G('s09', 0), 0.35), (G('s09', 10.5), 0.3), (G('s09', 11.0), 0.0)])
    tr.rumble(G('s01', 0.0), G('s01', 6.0), 0.12)
    tr.crackle(G('s01', 0.0), G('s01', 6.0), 0.06)
    tr.boom(G('s02', 2.2), 0.8)
    tr.rumble(G('s02', 2.3), G('s02', 4.5), 0.2)
    tr.crackle(G('s03', 0.3), G('s03', 6.5), 0.05)
    tr.boom(G('s04', 0.0), 0.5)
    tr.rumble(G('s04', 0.2), G('s04', 4.0), 0.15)
    tr.boom(G('s05', 3.4), 0.7)
    tr.boom(G('s06', 3.6), 0.85)
    tr.rumble(G('s06', 3.7), G('s06', 7.0), 0.2)
    tr.crackle(G('s06', 3.95), G('s06', 6.6), 0.07)
    tr.boom(G('s08', 0.3), 0.6)
    tr.whoosh(G('s08', 0.5), G('s08', 2.6), 0.1, 200, 1200)
    tr.crackle(G('s09', 0.0), G('s09', 5.0), 0.05)
