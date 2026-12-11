"""Episode: Nuremberg, 1561. The dawn "sky battle" printed by Hans Glaser, and the sun-halo science behind it.
Visuals: a drawn dawn sky over a drawn Nuremberg skyline (castle, twin church spires, gabled roofs) filled with
drawn crosses, balls, rods and a black spear (our own shapes, never the 1561 woodcut, which shows people);
a drawn broadsheet with only text bars and shapes; an ice-crystal diagram; a drawn halo display at a low Sun;
and two real NOAA photos of halo displays at the South Pole (public domain). See photos/2026-12-12-nuremberg-1561/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (225, 40, 30)
BLOOD = (180, 20, 20)
INK = (14, 12, 14)
IRON = (52, 48, 50)
PAPER = (226, 214, 186)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-12-nuremberg-1561')
PHOTO_DISPLAY = os.path.join(PH, 'arcs-dogs-halos.jpg')
PHOTO_SUNDOG = os.path.join(PH, 'halo-sundog-noaa.jpg')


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
    for dx, dy in ((5, 5), (-2, 3), (3, -2)):
        d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, int(210 * a)), anchor='mm')
    d.text((x, y), s, font=f, fill=fill + (int(255 * a),), anchor='mm')


def pop_font(t, t0, size, k=0.35):
    sc = 1 + k * (1 - ease(ramp(t, t0, t0 + 0.3)))
    return font('InterDisplay-Black.otf', int(size * sc))


# ---------- sky and city ----------
def dawn_sky(img, t, red=1.0, horizon=1120):
    """Night-blue at the top fading to a blood-red dawn at the horizon."""
    d = ImageDraw.Draw(img, 'RGBA')
    top = np.array((9, 12, 26), np.float32)
    mid = np.array((70, 22, 30), np.float32)
    low = np.array((200, 60, 30), np.float32)
    for y in range(0, horizon, 6):
        k = y / horizon
        c = top + (mid - top) * min(k / 0.6, 1) if k < 0.6 else mid + (low - mid) * ((k - 0.6) / 0.4)
        c = top + (c - top) * red
        d.rectangle([0, y, W, y + 6], fill=tuple(int(v) for v in c))
    draw_stars(d, t, 0.35, ymax=int(horizon * 0.35))


def skyline(d, base=1130, col=(10, 8, 14)):
    """Nuremberg-like silhouette: castle on a hill (left), twin-spired church (centre), steep gabled roofs."""
    # castle hill
    hill = [(0, base)]
    for i in range(0, 21):
        x = i * 22
        hill.append((x, base - 90 - 30 * math.sin(i / 20 * math.pi)))
    hill.append((470, base))
    d.polygon(hill, fill=col)
    # castle walls and towers
    d.rectangle([40, base - 200, 400, base - 100], fill=col)
    d.rectangle([90, base - 300, 150, base - 180], fill=col)          # round tower body
    d.polygon([(82, base - 300), (158, base - 300), (120, base - 360)], fill=col)
    d.rectangle([270, base - 270, 340, base - 180], fill=col)          # square keep
    d.polygon([(262, base - 270), (348, base - 270), (305, base - 330)], fill=col)
    for x in range(40, 400, 24):                                       # battlements
        d.rectangle([x, base - 214, x + 12, base - 198], fill=col)
    # twin spires (church)
    for cx in (610, 700):
        d.rectangle([cx - 30, base - 330, cx + 30, base - 60], fill=col)
        d.polygon([(cx - 34, base - 330), (cx + 34, base - 330), (cx, base - 470)], fill=col)
    d.rectangle([600, base - 220, 720, base - 60], fill=col)
    # gabled houses
    rng = np.random.default_rng(5)
    x = 380
    while x < W + 40:
        w = rng.integers(60, 110)
        h = rng.integers(60, 130)
        d.rectangle([x, base - h, x + w, base], fill=col)
        d.polygon([(x - 4, base - h), (x + w + 4, base - h), (x + w / 2, base - h - w * 0.85)], fill=col)
        x += w - 6
    d.rectangle([0, base, W, H], fill=col)


def red_sun(img, x, y, r, arcs=1.0):
    arr = to_arr(img)
    glow(arr, x, y, r * 2.6, (255, 70, 30), 0.9)
    glow(arr, x, y, r * 1.2, (255, 120, 60), 0.9)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 60, 30))
    if arcs > 0:  # "two blood-red semi-circular arcs" in the middle of the Sun
        a = int(255 * arcs)
        d.arc([x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7], 110, 250, fill=BLOOD + (a,), width=int(r * 0.16))
        d.arc([x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7], -70, 70, fill=BLOOD + (a,), width=int(r * 0.16))
    return img


# ---------- the shapes from the broadsheet ----------
def ball(d, x, y, r, col, a=255):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    hl = tuple(min(255, c + 70) for c in col)
    d.ellipse([x - r * 0.55, y - r * 0.6, x - r * 0.05, y - r * 0.15], fill=hl + (int(a * 0.55),))


def cross(d, x, y, s, col, ang=0.0, a=255):
    c, si = math.cos(ang), math.sin(ang)
    for (w, h) in ((s * 0.28, s), (s * 0.8, s * 0.28)):
        pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        oy = -s * 0.14 if w > h else 0
        d.polygon([(x + px * c - (py + oy) * si, y + px * si + (py + oy) * c) for px, py in pts], fill=col + (a,))


def rod(d, x, y, L, wdt, ang, col, a=255):
    c, si = math.cos(ang), math.sin(ang)
    pts = [(-L / 2, -wdt / 2), (L / 2, -wdt / 2), (L / 2, wdt / 2), (-L / 2, wdt / 2)]
    d.polygon([(x + px * c - py * si, y + px * si + py * c) for px, py in pts], fill=col + (a,))
    for e in (-L / 2, L / 2):
        ex, ey = x + e * c, y + e * si
        d.ellipse([ex - wdt / 2, ey - wdt / 2, ex + wdt / 2, ey + wdt / 2], fill=col + (a,))


def spear(d, x, y, L, ang, a=255):
    c, si = math.cos(ang), math.sin(ang)
    pts = [(-L / 2, -14), (L * 0.28, -14), (L * 0.28, -42), (L / 2, 0), (L * 0.28, 42), (L * 0.28, 14), (-L / 2, 14)]
    d.polygon([(x + px * c - py * si, y + px * si + py * c) for px, py in pts], fill=INK + (a,))


_rng = np.random.default_rng(1561)
SWARM = []
for i in range(34):
    kind = ['ball_r', 'ball_k', 'cross', 'rod', 'ball_r', 'ball_k'][i % 6]
    SWARM.append(dict(kind=kind, cx=_rng.uniform(80, 1000), cy=_rng.uniform(260, 1000), ax=_rng.uniform(40, 140),
                      ay=_rng.uniform(30, 110), w=_rng.uniform(0.5, 1.4) * _rng.choice([-1, 1]), ph=_rng.uniform(0, 6.28),
                      s=_rng.uniform(0.7, 1.3)))


def swarm(img, t, kinds=None, a=1.0, speed=1.0, fall=0.0, ymax=1100, scale=1.0):
    """Shapes darting about the dawn sky. fall 0..1 drops them to the rooftops."""
    d = ImageDraw.Draw(img, 'RGBA')
    pos = []
    for i, s in enumerate(SWARM):
        if kinds and s['kind'] not in kinds:
            continue
        x = s['cx'] + s['ax'] * math.sin(s['w'] * t * speed + s['ph'])
        y = s['cy'] + s['ay'] * math.sin(1.3 * s['w'] * t * speed + s['ph'] * 1.7)
        if fall > 0:
            fk = ease(min(1, fall * (1.2 + 0.5 * ((i * 37) % 10) / 10)))
            y = lerp(y, ymax + 10, fk)
        if y > ymax + 30:
            continue
        al = int(255 * a)
        sz = s['s'] * scale
        if s['kind'] == 'ball_r':
            ball(d, x, y, 26 * sz, RED, al)
        elif s['kind'] == 'ball_k':
            ball(d, x, y, 26 * sz, IRON, al)
        elif s['kind'] == 'cross':
            cross(d, x, y, 70 * sz, BLOOD, 0.15 * math.sin(t + s['ph']), al)
        else:
            rod(d, x, y, 130 * sz, 26 * sz, 0.9 + 0.2 * math.sin(t * 0.7 + s['ph']), (200, 40, 30), al)
        pos.append((x, y))
    return img, pos


def smoke(img, t, pts, k):
    if k <= 0:
        return img
    arr = to_arr(img)
    for i, (x, y) in enumerate(pts):
        for j in range(4):
            yy = y - 40 - j * 50 * k - 30 * math.sin(t + i)
            arr_k = 0.35 * k * (1 - j / 4)
            glow(arr, x + 18 * math.sin(t * 1.3 + i + j), yy, 40 + 22 * j, (95, 90, 92), arr_k)
    return to_img(arr)


# ---------- S1: hook ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    dawn_sky(img, t)
    img = red_sun(img, 540, 1060, 150)
    img, _ = swarm(img, t, speed=1.6)
    d = ImageDraw.Draw(img, 'RGBA')
    spear(d, lerp(1150, -150, ramp(t, 0.0, 4.5)), 300 + 30 * math.sin(t), 520, math.pi)
    skyline(d)
    shadow_text(d, (W / 2, 540), 'SKY BATTLE', fit_font(d, 'SKY BATTLE', 980, 190), WHITE)
    shadow_text(d, (W / 2, 680), 'NUREMBERG · 1561', F_MED, AMBER)
    top_label(img, 'UNEXPLAINED FILES #18')
    return img

CAPS1 = [(0, 4.5, 'In 1561, the sky over Nuremberg seemed to go to war.', ['1561,', 'Nuremberg', 'war.'])]


# ---------- S2: the date, the dawn ----------
def s2(t):
    img = Image.new('RGB', (W, H), BG)
    dawn_sky(img, t, red=0.6 + 0.4 * ease(ramp(t, 0, 3)))
    sy = lerp(1180, 1010, ease(ramp(t, 0, 4.5)))
    img = red_sun(img, 760, sy, 120, arcs=ramp(t, 2.2, 2.8))
    k = ramp(t, 1.6, 4.5)
    img, _ = swarm(img, t, kinds=['ball_r', 'ball_k'], a=k, speed=1.2, scale=0.5 + 0.5 * k)
    d = ImageDraw.Draw(img, 'RGBA')
    skyline(d)
    shadow_text(d, (W / 2, 420), '14 APRIL', pop_font(t, 0.0, 150), WHITE)
    shadow_text(d, (W / 2, 540), 'AT DAWN · NUREMBERG, GERMANY', F_LABEL, AMBER)
    top_label(img, 'THE MORNING')
    return img

CAPS2 = [(0, 4.5, 'At dawn on 14 April, strange shapes poured from the Sun.', ['dawn', '14', 'April,', 'Sun.'])]


# ---------- S3: the inventory ----------
ITEMS = [('BLOOD-RED CROSSES', 'cross'), ('RED + BLACK BALLS', 'balls'), ('LONG RODS', 'rod'), ('A HUGE BLACK SPEAR', 'spear')]


def s3(t):
    img = Image.new('RGB', (W, H), BG)
    dawn_sky(img, t, red=0.55)
    d = ImageDraw.Draw(img, 'RGBA')
    i = min(int(t / 1.3), 3)
    tt = t - i * 1.3
    label, kind = ITEMS[i]
    cx, cy = 540, 780
    sc = 1 + 0.25 * (1 - ease(ramp(tt, 0, 0.3)))
    if kind == 'cross':
        for j, (ox, oy) in enumerate(((-260, -60), (0, 0), (260, -60), (-130, 200), (130, 200))):
            cross(d, cx + ox, cy + oy, 170 * sc * (0.8 if j else 1.1), BLOOD, 0.1 * math.sin(t * 2 + j))
    elif kind == 'balls':
        for r_ in range(3):
            for c_ in range(4):
                col = RED if (r_ + c_) % 2 else IRON
                ball(d, cx - 330 + c_ * 220, cy - 180 + r_ * 200 + 12 * math.sin(t * 3 + c_), 70 * sc, col)
    elif kind == 'rod':
        for j in range(3):
            rod(d, cx - 220 + j * 220, cy, 420 * sc, 70, 1.05, (200, 40, 30))
            for q in range(3):
                ball(d, cx - 220 + j * 220 + (q - 1) * 70 * math.cos(1.05), cy + (q - 1) * 70 * math.sin(1.05), 22, (255, 120, 80))
    else:
        spear(d, cx + lerp(120, -40, ease(ramp(tt, 0, 1.5))), cy, 900 * sc, math.pi)
    shadow_text(d, (W / 2, 400), label, fit_font(d, label, 960, 110), WHITE)
    shadow_text(d, (W / 2, 500), f'{i + 1} / 4 · FROM THE 1561 REPORT', F_LABEL, AMBER)
    top_label(img, 'WHAT THEY DESCRIBED')
    return img

CAPS3 = [(0, 5.2, 'Blood-red crosses. Red and black balls. Rods. A huge black spear.', ['crosses.', 'balls.', 'Rods.', 'spear.'])]


# ---------- S4: over an hour ----------
def s4(t):
    img = Image.new('RGB', (W, H), BG)
    dawn_sky(img, t, red=0.8)
    img = red_sun(img, 540, 1040, 130)
    img, pos = swarm(img, t * 1.8, speed=2.2)
    arr = to_arr(img)
    for j in range(3):  # flashes where shapes clash
        ft = (t * 1.6 + j * 0.37) % 1.0
        x, y = pos[(j * 7 + int(t * 1.6)) % len(pos)]
        glow(arr, x, y, 60, (255, 200, 140), 1.4 * max(0, 1 - ft * 3))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    skyline(d)
    m = int(lerp(0, 60, ease(ramp(t, 0.2, 3.6))))
    txt = f'{m // 60}:{m % 60:02d}' if m < 60 else '1 HOUR+'
    shadow_text(d, (W / 2, 420), txt, font('InterDisplay-Black.otf', 170), WHITE)
    shadow_text(d, (W / 2, 540), 'THEY SEEMED TO FIGHT', F_LABEL, AMBER)
    top_label(img, 'THE BATTLE')
    return img

CAPS4 = [(0, 4.0, 'They seemed to fight for over an hour.', ['fight', 'hour.'])]


# ---------- S5: fell to earth in smoke ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    dawn_sky(img, t, red=0.8)
    img = red_sun(img, 540, 1040, 130)
    fall = ramp(t, 0.3, 3.2)
    img, pos = swarm(img, 2.0 + t * 0.6, kinds=['ball_r', 'ball_k', 'rod', 'cross'], fall=fall, ymax=1060)
    arr = to_arr(img)
    for (x, y) in pos:  # burning trails
        glow(arr, x, y, 30, (255, 140, 60), 0.7 * fall)
    img = to_img(arr)
    land = [(x, 1060) for x in np.linspace(120, 980, 9)]
    img = smoke(img, t, land, ease(ramp(t, 2.0, 4.8)))
    d = ImageDraw.Draw(img, 'RGBA')
    skyline(d)
    shadow_text(d, (W / 2, 420), 'THEN THEY FELL', pop_font(t, 0.0, 120), WHITE)
    shadow_text(d, (W / 2, 530), '"AS IF THEY ALL BURNED"', F_LABEL, AMBER)
    top_label(img, 'THE END OF IT')
    return img

CAPS5 = [(0, 5.0, 'Then they fell to earth, as if burning, in clouds of smoke.', ['fell', 'burning,', 'smoke.'])]


# ---------- S6: the broadsheet ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.3, ymax=1180)
    z = lerp(1.0, 1.12, ease(t / 5))
    pw, ph_ = 640 * z, 820 * z
    x0, y0 = W / 2 - pw / 2, 730 - ph_ / 2
    d.rectangle([x0 + 14, y0 + 14, x0 + pw + 14, y0 + ph_ + 14], fill=(0, 0, 0, 160))
    d.rectangle([x0, y0, x0 + pw, y0 + ph_], fill=PAPER)
    # framed picture area with only the shapes (no figures)
    bx0, by0, bx1, by1 = x0 + 40 * z, y0 + 150 * z, x0 + pw - 40 * z, y0 + 470 * z
    d.rectangle([bx0, by0, bx1, by1], outline=INK, width=4)
    sx, sy = (bx0 + bx1) / 2, (by0 + by1) / 2
    d.ellipse([sx - 50 * z, sy - 50 * z, sx + 50 * z, sy + 50 * z], outline=INK, width=4, fill=(205, 80, 60))
    rng = np.random.default_rng(9)
    for j in range(14):
        px, py = rng.uniform(bx0 + 30, bx1 - 30), rng.uniform(by0 + 30, by1 - 30)
        if abs(px - sx) < 70 * z and abs(py - sy) < 70 * z:
            continue
        if j % 3 == 0:
            cross(d, px, py, 34 * z, (150, 30, 25))
        else:
            ball(d, px, py, 12 * z, (150, 30, 25) if j % 2 else INK)
    d.text((W / 2, y0 + 80 * z), 'NUREMBERG · 14 APRIL 1561', font=font('Inter-Bold.otf', int(36 * z)), fill=INK, anchor='mm')
    for j in range(7):  # lines of print
        y = y0 + (520 + j * 36) * z
        d.rectangle([x0 + 50 * z, y, x0 + pw - (50 + (j * 53) % 120) * z, y + 14 * z], fill=(90, 80, 70))
    d.text((W / 2, y0 + ph_ - 50 * z), 'HANNS GLASER · LETTER-PAINTER', font=font('Inter-Bold.otf', int(30 * z)), fill=INK, anchor='mm')
    a = ramp(t, 2.2, 2.5)
    shadow_text(d, (W / 2, 260), 'A WARNING FROM GOD?', fit_font(d, 'A WARNING FROM GOD?', 980, 100), WHITE)
    shadow_text(d, (W / 2, 1232), 'THE PRINT IS KEPT TODAY IN ZÜRICH', F_LABEL, AMBER, a)
    top_label(img, 'THE BROADSHEET (ILLUSTRATION)')
    return img

CAPS6 = [(0, 4.5, 'Printer Hans Glaser called it a warning from God.', ['Hans', 'Glaser', 'warning'])]


# ---------- S7: real photo, a halo display ----------
def s7(t):
    img = photo(PHOTO_DISPLAY, t, 5.0, zoom=(1.0, 1.1), pan=(0.45, 0.45, 0.45, 0.5), dim=0.85)
    d = ImageDraw.Draw(img, 'RGBA')
    # mark the two mock suns (sun dogs) once the zoom settles; positions measured on the frame
    a = ramp(t, 1.8, 2.2)
    if a > 0:
        k = ease(t / 5.0)
        z = lerp(1.0, 1.1, k)
        sw, sh = 1920, 1275
        s = max(W / sw, 1300 / sh) * z
        fx, fy = 0.45, lerp(0.45, 0.5, k)
        cx0 = min(max(fx * sw - W / s / 2, 0), sw - W / s)
        cy0 = min(max(fy * sh - 1300 / s / 2, 0), sh - 1300 / s)
        for (px, py) in ((512, 770), (1218, 795)):
            x, y = (px - cx0) * s, (py - cy0) * s
            d.ellipse([x - 55, y - 55, x + 55, y + 55], outline=AMBER + (int(255 * a),), width=6)
        sx, sy = (860 - cx0) * s, (820 - cy0) * s
        d.text((sx, sy + 150), 'MOCK SUNS', font=F_MED, fill=AMBER + (int(255 * a),), anchor='mm')
    d.rounded_rectangle([90, 250, 990, 470], radius=28, fill=(0, 0, 0, 150))
    shadow_text(d, (W / 2, 330), 'SUN HALO DISPLAY', fit_font(d, 'SUN HALO DISPLAY', 860, 110), WHITE)
    shadow_text(d, (W / 2, 425), 'RINGS · ARCS · EXTRA SUNS', F_LABEL, AMBER)
    top_label(img, 'REAL PHOTO · SOUTH POLE, NOAA')
    return img

CAPS7 = [(0, 5.0, 'Many scholars suspect something natural: a rare sun halo display.', ['natural:', 'sun', 'halo'])]


# ---------- S8: ice crystals ----------
def hexagon(cx, cy, r, rot=0.0):
    return [(cx + r * math.cos(rot + k * math.pi / 3), cy + r * math.sin(rot + k * math.pi / 3)) for k in range(6)]


def s8(t):
    sw = 2.4
    if t < sw:
        img = photo(PHOTO_SUNDOG, t, sw, zoom=(1.6, 1.9), pan=(0.42, 0.37, 0.42, 0.37), dim=0.9)
        d = ImageDraw.Draw(img, 'RGBA')
        shadow_text(d, (W / 2, 330), 'MOCK SUN', pop_font(t, 0.0, 130), WHITE)
        shadow_text(d, (W / 2, 440), 'ALSO CALLED A SUN DOG', F_LABEL, AMBER)
        top_label(img, 'REAL PHOTO · NOAA, 1979')
        return img
    tt = t - sw
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    cx, cy, r = 600, 780, 190
    d.polygon(hexagon(cx, cy, r, math.pi / 6 + 0.05 * tt), fill=(150, 200, 235, 70), outline=CYAN + (255,))
    # light in from the left, bent and sent out 22 degrees off its path
    k1 = ease(ramp(tt, 0.0, 0.8))
    k2 = ease(ramp(tt, 0.8, 1.6))
    inx, iny = cx - r * 0.87, cy - 40
    d.line([(60, iny), (lerp(60, inx, k1), iny)], fill=(255, 240, 200), width=8)
    ang = math.radians(22)
    outx, outy = cx + r * 0.87, cy + 40
    if k1 >= 1:
        d.line([(inx, iny), (lerp(inx, outx, k2), lerp(iny, outy, k2))], fill=(255, 240, 200, 200), width=6)
    if k2 >= 1:
        k3 = ease(ramp(tt, 1.6, 2.4))
        L = 400 * k3
        d.line([(outx, outy), (outx + L * math.cos(ang), outy + L * math.sin(ang))], fill=AMBER, width=8)
        d.line([(outx, outy), (outx + 400, outy)], fill=(150, 160, 175, 120), width=3)
        if k3 > 0.6:
            d.arc([outx - 220, outy - 220, outx + 220, outy + 220], 0, 22, fill=AMBER, width=5)
            d.text((outx + 250, outy + 50), '22°', font=F_MED, fill=AMBER, anchor='lm')
    d.text((cx, cy + r + 60), 'SIX-SIDED ICE CRYSTAL', font=F_LABEL, fill=CYAN, anchor='mm')
    d.text((120, iny - 40), 'SUNLIGHT', font=F_SMALL, fill=WHITE, anchor='lm')
    shadow_text(d, (W / 2, 330), 'ICE, NOT FIRE', pop_font(tt, 0.0, 120), WHITE)
    shadow_text(d, (W / 2, 440), 'HIGH THIN CLOUD, MILLIONS OF CRYSTALS', F_LABEL, AMBER)
    top_label(img, 'HOW IT WORKS')
    return img

CAPS8 = [(0, 5.5, 'Six-sided ice crystals bend sunlight into mock suns, 22 degrees out.', ['ice', 'crystals', 'mock', 'suns,', '22'])]


# ---------- S9: a low Sun builds a halo display, piece by piece ----------
def s9(t):
    img = Image.new('RGB', (W, H), BG)
    dawn_sky(img, t, red=0.7)
    sx, sy, R = 540, 900, 300
    img = red_sun(img, sx, sy, 55, arcs=0)
    arr = to_arr(img)
    st = [ramp(t, 0.2, 0.8), ramp(t, 1.0, 1.5), ramp(t, 1.8, 2.4), ramp(t, 2.6, 3.2), ramp(t, 3.6, 4.2)]
    # 22-degree halo ring
    if st[0] > 0:
        for q in np.linspace(0, 2 * math.pi, 140):
            glow(arr, sx + R * math.cos(q), sy + R * math.sin(q), 9, (255, 170, 140), 0.32 * st[0])
    # mock suns
    for dx in (-R, R):
        glow(arr, sx + dx, sy, 30, (255, 120, 80), 1.3 * st[1])
        glow(arr, sx + dx, sy, 12, (255, 240, 220), 1.6 * st[1])
    # parhelic circle (horizontal band through the sun) + pillar = cross
    if st[2] > 0:
        for x in range(0, W, 8):
            glow(arr, x, sy, 7, (255, 220, 200), 0.45 * st[2])
    if st[3] > 0:
        for y in range(sy - 420, sy + 120, 8):
            glow(arr, sx, y, 9, (255, 190, 150), 0.6 * st[3])
    # upper tangent arc (wings above the ring)
    if st[4] > 0:
        for q in np.linspace(-1, 1, 80):
            x = sx + q * 330
            y = sy - R - 10 + 120 * q * q
            glow(arr, x, y, 8, (255, 200, 170), 0.6 * st[4])
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    skyline(d, base=1180)
    if st[1] > 0.5:
        d.text((sx - R, sy - 75), 'BALLS?', font=F_LABEL, fill=AMBER + (int(255 * st[1]),), anchor='mm')
        d.text((sx + R, sy - 75), 'BALLS?', font=F_LABEL, fill=AMBER + (int(255 * st[1]),), anchor='mm')
    if st[3] > 0.5:
        d.text((sx + 70, sy - 380), 'CROSS?', font=F_LABEL, fill=AMBER + (int(255 * st[3]),), anchor='lm')
    if st[4] > 0.5:
        d.text((sx - 300, sy - R - 20), 'ARCS?', font=F_LABEL, fill=AMBER + (int(255 * st[4]),), anchor='mm')
    title = ['HALO', 'MOCK SUNS', 'A LINE OF LIGHT', 'A CROSS', 'ARCS'][max(i for i in range(5) if st[i] > 0 or i == 0)]
    shadow_text(d, (W / 2, 330), title, fit_font(d, title, 960, 120), WHITE)
    top_label(img, 'LOW SUN + ICE CRYSTALS (DRAWN)')
    return img

CAPS9 = [(0, 5.0, 'A low Sun can add arcs, pillars, even a cross of light.', ['low', 'Sun', 'arcs,', 'pillars,', 'cross'])]


# ---------- S10: Basel 1566, the loop, the end ----------
def s10(t):
    img = Image.new('RGB', (W, H), BG)
    end_a = 1 - ramp(t, 9.6, 9.9)
    if t < 5.05:
        dawn_sky(img, t, red=0.5)
        d = ImageDraw.Draw(img, 'RGBA')
        rng = np.random.default_rng(66)
        for j in range(24):
            x = rng.uniform(80, 1000) + 60 * math.sin(t * 2 + j)
            y = rng.uniform(560, 1000) + 40 * math.cos(t * 1.7 + j)
            ball(d, x, y, rng.uniform(18, 34), INK if j % 3 else (230, 110, 40))
        # Basel: river, twin-towered church on the bank
        d.rectangle([0, 1080, W, H], fill=(10, 8, 14))
        for cx in (430, 520):
            d.rectangle([cx - 28, 820, cx + 28, 1080], fill=(10, 8, 14))
            d.polygon([(cx - 32, 820), (cx + 32, 820), (cx, 720)], fill=(10, 8, 14))
        d.rectangle([380, 940, 700, 1080], fill=(10, 8, 14))
        d.rectangle([0, 1100, W, 1180], fill=(20, 34, 56))
        shadow_text(d, (W / 2, 330), 'BASEL · 1566', pop_font(t, 0.0, 130), WHITE)
        shadow_text(d, (W / 2, 440), '7 AUGUST · BLACK BALLS "IN BATTLE"', F_LABEL, AMBER)
        top_label(img, 'IT HAPPENED AGAIN')
        return img
    tt = t - 5.05
    dawn_sky(img, t, red=0.9)
    img = red_sun(img, 540, 1040, 140)
    img, _ = swarm(img, t * 1.6, speed=1.6, a=end_a)
    d = ImageDraw.Draw(img, 'RGBA')
    spear(d, lerp(1150, -150, ramp(tt, 0.0, 5.0)), 300, 520, math.pi, int(255 * end_a))
    skyline(d)
    if tt < 1.9:
        shadow_text(d, (W / 2, 470), "HALOS DON'T SMOKE", fit_font(d, "HALOS DON'T SMOKE", 960, 120), WHITE, end_a)
    else:
        shadow_text(d, (W / 2, 470), 'SO WHAT FOUGHT?', fit_font(d, 'SO WHAT FOUGHT?', 960, 150), WHITE, ramp(tt, 1.9, 2.1) * end_a)
        shadow_text(d, (W / 2, 600), 'NUREMBERG · 1561', F_MED, AMBER, ramp(tt, 1.9, 2.1) * end_a)
    top_label(img, 'STILL DEBATED', end_a)
    a2 = ramp(t, 9.9, 10.3)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, 5.05, 'In 1566, Basel saw black balls battle in the sky too.', ['1566,', 'Basel', 'battle']),
          (5.05, 10.0, "But halos don't fall and smoke. So what fought over Nuremberg?", ["don't", 'smoke.', 'fought', 'Nuremberg?'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 4.5, CAPS2),
    ('s03', s3, 5.2, CAPS3),
    ('s04', s4, 4.0, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 4.5, CAPS6),
    ('s07', s7, 5.0, CAPS7),
    ('s08', s8, 5.5, CAPS8),
    ('s09', s9, 5.0, CAPS9),
    ('s10', s10, 15.0, CAPS10),
]

OUTRO = 'Rare halo, or something else? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'In 1561, the sky over Nuremberg seemed to go to war.': 'In fifteen sixty-one, the sky over Nuremberg seemed to go to war.',
    'At dawn on 14 April, strange shapes poured from the Sun.': 'At dawn on the fourteenth of April, strange shapes poured from the Sun.',
    'Six-sided ice crystals bend sunlight into mock suns, 22 degrees out.': 'Six-sided ice crystals bend sunlight into mock suns, twenty-two degrees out.',
    'In 1566, Basel saw black balls battle in the sky too.': 'In fifteen sixty-six, Basel saw black balls battle in the sky too.',
    "But halos don't fall and smoke. So what fought over Nuremberg?": "But halos don't fall and smoke. So what fought over Nuremberg?",
}


def SFX(tr, G):
    tr.wind([(0, 0.5), (G('s02', 0), 0.35), (G('s06', 0), 0.25), (G('s07', 0), 0.4), (G('s09', 0), 0.35),
             (G('s10', 0), 0.45), (G('s10', 14.5), 0.3), (G('s10', 15.0), 0.0)])
    tr.rumble(G('s01', 0.0), G('s01', 4.5), 0.25)
    tr.boom(G('s01', 0.2), 0.5)
    tr.whoosh(G('s01', 0.5), G('s01', 3.5), 0.3, 200, 2200)
    tr.rumble(G('s02', 1.5), G('s02', 4.5), 0.12)
    for k in range(4):
        tr.boom(G('s03', k * 1.3), 0.28, 1.5)
    tr.rumble(G('s04', 0.0), G('s04', 4.0), 0.25)
    tr.boom(G('s04', 0.8), 0.35, 1.8)
    tr.boom(G('s04', 2.2), 0.35, 1.8)
    tr.whoosh(G('s05', 0.3), G('s05', 3.0), 0.3, 200, 1800)
    tr.boom(G('s05', 3.0), 0.5)
    tr.crackle(G('s05', 2.8), G('s05', 5.0), 0.12)
    tr.whoosh(G('s07', 0.0), G('s07', 2.0), 0.1, 300, 1200)
    tr.snaps(G('s08', 2.4), G('s08', 4.0), 10, 0.12)
    tr.whoosh(G('s09', 0.2), G('s09', 4.2), 0.12, 400, 1600)
    tr.rumble(G('s10', 0.0), G('s10', 5.05), 0.15)
    tr.boom(G('s10', 5.05), 0.45)
    tr.whoosh(G('s10', 5.2), G('s10', 9.0), 0.25, 200, 2200)
