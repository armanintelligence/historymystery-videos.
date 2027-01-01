"""Episode: The Quadrantids. The January meteor shower named after a constellation that no longer exists
(Quadrans Muralis, 1795-1922), whose parent, 2003 EH1, may be a dead comet that broke up about 500 years ago.
Visuals: drawn meteor showers from a radiant, a drawn star map (Big Dipper, Arcturus, the old Quadrant outline),
a 24-hour peak dial, a logbook page, a survey blink grid, an orbit diagram, a drawn rocky nucleus and comet,
and one real photo: a Quadrantid meteor on Ladd Observatory's all-sky camera (Ladd Observatory, CC BY-SA 4.0).
See photos/2027-01-02-quadrantids/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 90, 70)
ROCK = (78, 86, 102)
ROCK_LIT = (150, 162, 184)
ROCK_DARK = (34, 38, 48)
PAPER = (222, 208, 176)
INK = (70, 52, 36)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2027-01-02-quadrantids')
PHOTO_SKY = os.path.join(PH, 'quad2011.jpg')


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
    for dx, dy in ((4, 4), (-2, 3), (3, -2)):
        d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, int(200 * a)), anchor='mm')
    d.text((x, y), s, font=f, fill=fill + (int(255 * a),), anchor='mm')


def pop_font(t, t0, size, k=0.35):
    sc = 1 + k * (1 - ease(ramp(t, t0, t0 + 0.3)))
    return font('InterDisplay-Black.otf', int(size * sc))


# ---------- a rocky, comet-like nucleus ----------
_rng = np.random.default_rng(41)
NOISE = _rng.uniform(-1, 1, 56)
ANG = np.linspace(0, 2 * math.pi, 56, endpoint=False)
CRATERS = [(_rng.uniform(-0.6, 0.6), _rng.uniform(-0.55, 0.55), _rng.uniform(0.06, 0.16)) for _ in range(9)]


def _outline(cx, cy, R, rot, sq=0.78):
    pts = []
    for th, n in zip(ANG, NOISE):
        r = R * (1 + 0.08 * n + 0.07 * math.sin(2 * th + rot))
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th) * sq))
    return pts


def rock(img, cx, cy, R, rot=0.0, glow_k=0.5, glow_col=(120, 160, 230)):
    if glow_k > 0:
        arr = to_arr(img)
        glow(arr, cx, cy, R * 1.1, glow_col, 0.18 * glow_k)
        img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.polygon(_outline(cx, cy, R, rot), fill=ROCK_DARK)
    d.polygon(_outline(cx - R * 0.05, cy - R * 0.06, R * 0.93, rot), fill=ROCK)
    d.polygon(_outline(cx - R * 0.15, cy - R * 0.15, R * 0.68, rot), fill=ROCK_LIT)
    for (u, v, s) in CRATERS:
        x, y = cx + u * R, cy + v * R * 0.78
        if (x - cx) ** 2 + ((y - cy) / 0.78) ** 2 > (R * 0.8) ** 2:
            continue
        rr = s * R
        d.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=ROCK_DARK + (150,))
        d.arc([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], 200, 340, fill=ROCK_LIT + (200,), width=3)
    return img


# ---------- meteors radiating from a point ----------
def meteors(img, t, rad, n=26, seed=7, speed=1.0, period=1.6, length=260, ymax=1180, bright=1.0):
    rng = np.random.default_rng(seed)
    d = ImageDraw.Draw(img, 'RGBA')
    heads = []
    for i in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(60, 420)
        ph = rng.uniform(0, 1)
        sp = rng.uniform(0.7, 1.3) * speed
        L = length * rng.uniform(0.6, 1.4)
        col = (255, 245, 225) if rng.uniform() < 0.6 else ((200, 235, 255) if rng.uniform() < 0.5 else (255, 215, 150))
        q = ((t / period) * sp + ph) % 1.0
        r = r0 + q * 700
        hx, hy = rad[0] + math.cos(ang) * r, rad[1] + math.sin(ang) * r
        if hy > ymax or hy < 0 or hx < -50 or hx > W + 50:
            continue
        life = math.sin(math.pi * q)
        segs = 10
        for k in range(segs):
            a0, a1 = k / segs, (k + 1) / segs
            p0 = (hx - math.cos(ang) * L * life * (1 - a0), hy - math.sin(ang) * L * life * (1 - a0))
            p1 = (hx - math.cos(ang) * L * life * (1 - a1), hy - math.sin(ang) * L * life * (1 - a1))
            al = int(255 * bright * life * a1 ** 1.5)
            d.line([p0, p1], fill=col + (al,), width=max(1, int(1 + 4 * a1)))
        heads.append((hx, hy, life))
    arr = to_arr(img)
    for hx, hy, life in heads:
        if life > 0.3:
            glow(arr, hx, hy, 9, (255, 240, 210), 1.2 * life * bright)
    return to_img(arr)


def fireball(img, t, x0, y0, x1, y1, t0, t1, width=10):
    k = ramp(t, t0, t1)
    if k <= 0 or k >= 1:
        return img
    hx, hy = lerp(x0, x1, k), lerp(y0, y1, k)
    d = ImageDraw.Draw(img, 'RGBA')
    tx, ty = lerp(x0, x1, max(0, k - 0.45)), lerp(y0, y1, max(0, k - 0.45))
    for j in range(14):
        a0, a1 = j / 14, (j + 1) / 14
        d.line([(lerp(tx, hx, a0), lerp(ty, hy, a0)), (lerp(tx, hx, a1), lerp(ty, hy, a1))],
               fill=(255, 235, 200, int(255 * a1 ** 1.4)), width=max(2, int(width * a1)))
    arr = to_arr(img)
    glow(arr, hx, hy, 34, (255, 210, 150), 1.4)
    glow(arr, hx, hy, 12, (255, 255, 240), 2.0)
    return to_img(arr)


def hills(d, y=1120, col=(14, 20, 32)):
    pts = [(0, H)]
    for i in range(0, 41):
        x = i * W / 40
        pts.append((x, y - 40 * math.sin(x / 170) - 25 * math.sin(x / 63 + 1) - 30))
    pts.append((W, H))
    d.polygon(pts, fill=col)
    # a few conifers (plants are fine)
    for x, h in ((90, 120), (150, 90), (880, 140), (950, 100), (1010, 130)):
        base = y - 40 * math.sin(x / 170) - 25 * math.sin(x / 63 + 1) - 24
        conifer(d, x, base, h, col)


# ---------- the star map: Big Dipper, Arcturus and the old Mural Quadrant ----------
# Simplified star positions on screen (not to exact scale). Radiant sits between the Dipper's handle and Draco/Bootes.
def _m(p):
    """Squeeze the sketch into y=520..1125, below the headlines."""
    return (p[0], 520 + (p[1] - 300) * 0.85)


DIPPER = [_m(p) for p in [(300, 330), (430, 300), (470, 420), (350, 450), (520, 500), (580, 560), (650, 650)]]  # bowl 0-3, handle 3->6
DIPPER_LINES = [(0, 1), (1, 2), (2, 3), (3, 0), (2, 4), (4, 5), (5, 6)]
ARCTURUS = _m((560, 1010))
BOOTES = [ARCTURUS] + [_m(p) for p in [(500, 880), (560, 760), (680, 770), (700, 900)]]
BOOTES_LINES = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]
QUAD = [_m(p) for p in [(760, 700), (880, 640), (930, 760), (840, 820)]]  # the old Quadrans Muralis stars (schematic)
RAD = _m((800, 740))
QC = _m((760, 820))
QR = 190 * 0.85


def star_map(img, t, quad_a=1.0, erase=0.0, labels=True, dim=1.0):
    d = ImageDraw.Draw(img, 'RGBA')
    c = (120, 160, 210, int(170 * dim))
    for a, b in DIPPER_LINES:
        d.line([DIPPER[a], DIPPER[b]], fill=c, width=3)
    for a, b in BOOTES_LINES:
        d.line([BOOTES[a], BOOTES[b]], fill=c, width=3)
    arr = to_arr(img)
    for x, y in DIPPER + BOOTES[1:]:
        glow(arr, x, y, 7, (235, 240, 255), 1.3 * dim)
    glow(arr, *ARCTURUS, 14, (255, 190, 120), 1.6 * dim)
    qa = quad_a * (1 - erase)
    for x, y in QUAD:
        glow(arr, x, y, 5, (200, 220, 255), 0.9 * qa)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    if qa > 0:
        # dashed quarter-circle outline of the old constellation (a wall quadrant instrument)
        cx, cy, R = QC[0], QC[1], QR
        n = 24
        for i in range(n):
            if i % 2:
                continue
            a0, a1 = -math.pi / 2 + (i / n) * (math.pi / 2), -math.pi / 2 + ((i + 1) / n) * (math.pi / 2)
            d.line([(cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))],
                   fill=AMBER + (int(230 * qa),), width=5)
        for i in range(8):
            if i % 2:
                continue
            d.line([(cx, cy - R * i / 8), (cx, cy - R * (i + 1) / 8)], fill=AMBER + (int(230 * qa),), width=5)
            d.line([(cx + R * i / 8, cy), (cx + R * (i + 1) / 8, cy)], fill=AMBER + (int(230 * qa),), width=5)
    if labels:
        d.text((250, 500), 'BIG DIPPER', font=F_SMALL, fill=GREY + (int(255 * dim),), anchor='lm')
        d.text((ARCTURUS[0] + 30, ARCTURUS[1]), 'ARCTURUS', font=F_SMALL, fill=GREY + (int(255 * dim),), anchor='lm')
        d.text((440, 960), 'BOÖTES', font=F_SMALL, fill=GREY + (int(255 * dim),), anchor='rm')
    return img


# ---------- S1: hook ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.9, ymax=1180)
    img = star_map(img, t, quad_a=0.55 + 0.35 * math.sin(t * 4), labels=False, dim=0.55)
    img = meteors(img, t, RAD, n=34, period=1.3, length=300)
    img = fireball(img, t, RAD[0] - 40, RAD[1] - 30, 80, 1080, -0.2, 1.5, 12)
    img = fireball(img, t, RAD[0] + 20, RAD[1] - 40, 1060, 240, 2.0, 3.5, 10)
    d = ImageDraw.Draw(img, 'RGBA')
    hills(d)
    f = fit_font(d, 'GHOST', 980, 230)
    shadow_text(d, (W / 2, 420), 'GHOST', f, WHITE)
    f2 = fit_font(d, 'CONSTELLATION', 980, 130)
    shadow_text(d, (W / 2, 560), 'CONSTELLATION', f2, AMBER)
    top_label(img, 'UNEXPLAINED FILES #39')
    return img

CAPS1 = [(0, 4.5, 'These meteors fly from a constellation that no longer exists.', ['meteors', 'constellation', 'no', 'longer', 'exists.'])]


# ---------- S2: real photo ----------
PSRC = (765, 510)


def s2(t):
    dur = 5.0
    img = photo(PHOTO_SKY, t, dur, zoom=(1.0, 1.25), pan=(0.56, 0.3, 0.56, 0.22), dim=0.95)
    # work out where the meteor streak (photo px ~ 385,128 -> 480,95) lands on screen, to ring it
    k = ease(t / dur)
    z = lerp(1.0, 1.25, k)
    s = max(W / PSRC[0], 1300 / PSRC[1]) * z
    cw, ch = W / s, 1300 / s
    fx, fy = 0.56 * PSRC[0], lerp(0.3, 0.22, k) * PSRC[1]
    x0 = min(max(fx - cw / 2, 0), PSRC[0] - cw)
    y0 = min(max(fy - ch / 2, 0), PSRC[1] - ch)
    mx, my = ((432 - x0) * s, (112 - y0) * s)
    d = ImageDraw.Draw(img, 'RGBA')
    ra = ramp(t, 0.3, 0.6)
    R = 150 + 10 * math.sin(t * 5)
    d.ellipse([mx - R, my - R * 0.6, mx + R, my + R * 0.6], outline=AMBER + (int(255 * ra),), width=6)
    d.rounded_rectangle([110, 700, 970, 940], radius=28, fill=(0, 0, 0, 160))
    n = int(round(lerp(0, 120, ease(ramp(t, 0.2, 3.0)))))
    shadow_text(d, (W / 2, 790), f'UP TO {n}', F_HUGE, WHITE)
    shadow_text(d, (W / 2, 895), 'METEORS AN HOUR · NASA', F_LABEL, AMBER)
    top_label(img, 'REAL PHOTO · A QUADRANTID METEOR')
    return img

CAPS2 = [(0, 4.2, 'The Quadrantids: up to 120 meteors an hour.', ['Quadrantids:', '120', 'meteors'])]


# ---------- S3: the short peak ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.4, ymax=1180)
    cx, cy, R = 540, 800, 280
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(70, 86, 116), width=6)
    for h in range(24):
        a = -math.pi / 2 + h / 24 * 2 * math.pi
        r0 = R - (30 if h % 6 == 0 else 16)
        d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + R * math.cos(a), cy + R * math.sin(a))], fill=GREY, width=4 if h % 6 == 0 else 2)
    for h, s in ((0, '0'), (6, '6'), (12, '12'), (18, '18')):
        a = -math.pi / 2 + h / 24 * 2 * math.pi
        d.text((cx + (R - 70) * math.cos(a), cy + (R - 70) * math.sin(a)), s, font=F_LABEL, fill=GREY, anchor='mm')
    # the ~6 hour window sweeps in
    k = ease(ramp(t, 0.3, 2.2))
    a0 = -math.pi / 2
    a1 = a0 + k * (6 / 24) * 2 * math.pi
    d.pieslice([cx - R + 14, cy - R + 14, cx + R - 14, cy + R - 14], math.degrees(a0), math.degrees(a1), fill=AMBER + (170,))
    d.text((cx, cy + R + 60), 'ONE DAY = 24 HOURS', font=F_SMALL, fill=GREY, anchor='mm')
    hrs = int(round(6 * k))
    shadow_text(d, (W / 2, 330), f'ONLY ~{hrs} HOURS', pop_font(t, 0.0, 120), WHITE)
    shadow_text(d, (W / 2, 440), 'THE SHARP PEAK IS EASY TO MISS', F_LABEL, AMBER, ramp(t, 1.5, 1.8))
    top_label(img, 'A VERY SHORT PEAK')
    return img

CAPS3 = [(0, 3.6, 'But the peak lasts only about six hours.', ['six', 'hours.'])]


# ---------- S4: 1795, the Mural Quadrant ----------
def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.45, ymax=1180)
    img = star_map(img, t, quad_a=ease(ramp(t, 0.8, 2.4)))
    d = ImageDraw.Draw(img, 'RGBA')
    if t > 2.2:
        a = ramp(t, 2.2, 2.5)
        d.text((930, 1010), 'QUADRANS', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='mm')
        d.text((930, 1050), 'MURALIS', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='mm')
    shadow_text(d, (W / 2 + 60, 330), '1795', pop_font(t, 0.0, 150), WHITE)
    shadow_text(d, (W / 2 + 60, 440), 'A NEW CONSTELLATION: THE MURAL QUADRANT', F_SMALL, AMBER)
    top_label(img, 'THE NAME')
    return img

CAPS4 = [(0, 5.2, 'In 1795, it was named the Mural Quadrant.', ['1795,', 'Mural', 'Quadrant.'])]


# ---------- S5: 1922, gone ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.45, ymax=1180)
    er = ease(ramp(t, 0.5, 2.0))
    img = star_map(img, t, quad_a=1.0, erase=er)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 3.0:
        shadow_text(d, (W / 2 + 60, 330), '1922', pop_font(t, 0.0, 150), WHITE)
        shadow_text(d, (W / 2 + 60, 440), 'LEFT OFF THE OFFICIAL LIST OF 88', F_LABEL, AMBER)
        if 0.5 < t < 2.4:
            a = ramp(t, 0.5, 0.7) * (1 - ramp(t, 2.0, 2.4))
            shadow_text(d, (RAD[0] + 30, RAD[1] - 20), 'DELETED', pop_font(t, 0.5, 80), RED, a)
    else:
        a = ramp(t, 3.0, 3.3)
        R = 40 + 12 * math.sin(t * 6)
        d.ellipse([RAD[0] - R, RAD[1] - R, RAD[0] + R, RAD[1] + R], outline=CYAN + (int(255 * a),), width=5)
        for i in range(8):
            ang = i * math.pi / 4
            d.line([(RAD[0] + 60 * math.cos(ang), RAD[1] + 60 * math.sin(ang)), (RAD[0] + 120 * math.cos(ang), RAD[1] + 120 * math.sin(ang))],
                   fill=CYAN + (int(220 * a),), width=4)
        shadow_text(d, (W / 2, 330), 'NOW: BOÖTES', pop_font(t, 3.0, 120), WHITE, a)
        shadow_text(d, (W / 2, 440), 'NEAR THE BIG DIPPER\'S HANDLE', F_LABEL, AMBER, a)
    top_label(img, 'A CONSTELLATION THAT VANISHED')
    return img

CAPS5 = [(0, 4.6, 'In 1922, it was dropped from the official list.', ['1922,', 'dropped', 'official'])]


# ---------- S6: first seen, 1825 ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.4, ymax=1180)
    # an old logbook page, drawn
    ang = -4
    page = Image.new('RGBA', (640, 560), PAPER + (255,))
    pd = ImageDraw.Draw(page, 'RGBA')
    for y in range(90, 540, 52):
        pd.line([(40, y), (600, y)], fill=INK + (60,), width=2)
    pd.text((320, 50), 'JANUARY 1825', font=font('Inter-Bold.otf', 46), fill=INK, anchor='mm')
    k = ease(ramp(t, 0.4, 3.2))
    rng = np.random.default_rng(5)
    for row in range(7):
        y = 118 + row * 52
        L = rng.uniform(300, 540)
        w = L * min(1, max(0, k * 7 - row))
        if w > 0:
            x = 50
            while x < 50 + w:
                seg = rng.uniform(30, 90)
                pd.line([(x, y), (min(x + seg, 50 + w), y)], fill=INK + (200,), width=5)
                x += seg + 14
    # small sketched streaks in the margin
    for i in range(3):
        if k > 0.3 + i * 0.2:
            pd.line([(560 - i * 30, 470 - i * 40), (610 - i * 30, 420 - i * 40)], fill=INK, width=4)
    page = page.rotate(ang, expand=True, resample=Image.BICUBIC)
    img.paste(page, (int(540 - page.width / 2), 560), page)
    d = ImageDraw.Draw(img, 'RGBA')
    img = fireball(img, t, 980, 220, 620, 560, 0.2, 1.6, 9)
    img = fireball(img, t, 120, 300, 480, 620, 1.9, 3.3, 9)
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 330), '1825', pop_font(t, 0.0, 150), WHITE)
    shadow_text(d, (W / 2, 440), 'FIRST REPORTED · ITALY', F_LABEL, AMBER)
    top_label(img, 'FIRST SEEN')
    return img

CAPS6 = [(0, 3.6, 'First reported in 1825.', ['First', '1825.'])]


# ---------- S7: 178 years, then 2003 EH1 ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.5, ymax=1180)
    sw = 3.9
    if t < sw:
        # a question mark of faint dust with no source
        rng = np.random.default_rng(9)
        arr = to_arr(img)
        for i in range(260):
            th = rng.uniform(0, 2 * math.pi)
            r = 1 + rng.normal(0, 0.06)
            x, y = 540 + 420 * r * math.cos(th + 0.05 * t), 800 + 220 * r * math.sin(th + 0.05 * t)
            glow(arr, x, y, 4, (180, 170, 150), 0.5)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        d.text((540, 800), '?', font=font('InterDisplay-Black.otf', 220), fill=CYAN + (200,), anchor='mm')
        yrs = int(round(lerp(0, 178, ease(ramp(t, 0.1, 2.0)))))
        shadow_text(d, (W / 2, 330), f'{yrs} YEARS', pop_font(t, 0.0, 130), WHITE)
        shadow_text(d, (W / 2, 440), 'NO KNOWN SOURCE', F_LABEL, AMBER)
        top_label(img, 'WHERE DO THEY COME FROM?')
        return img
    tt = t - sw
    for gx in range(3):
        for gy in range(2):
            x0, y0 = 120 + gx * 290, 580 + gy * 290
            d.rectangle([x0, y0, x0 + 260, y0 + 260], outline=(60, 74, 100), width=3)
            rng = np.random.default_rng(gx * 7 + gy + 100)
            for _ in range(14):
                px, py = rng.uniform(10, 250), rng.uniform(10, 250)
                d.ellipse([x0 + px - 2, y0 + py - 2, x0 + px + 2, y0 + py + 2], fill=(150, 160, 180))
            i = gy * 3 + gx
            mx, my = x0 + 50 + i * 28, y0 + 190 - i * 22
            if tt > i * 0.25:
                d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=AMBER)
                if tt > 1.7:
                    d.ellipse([mx - 22, my - 22, mx + 22, my + 22], outline=AMBER, width=3)
    shadow_text(d, (W / 2, 330), '2003 EH1', pop_font(tt, 0.0, 130), WHITE)
    shadow_text(d, (W / 2, 440), 'FOUND · MARCH 2003 · LOWELL OBSERVATORY', F_SMALL, AMBER)
    top_label(img, 'THE SUSPECT')
    return img

CAPS7 = [(0, 3.9, 'For 178 years: no known source.', ['178', 'years:', 'no', 'source.']),
         (3.9, 9.6, 'Then a survey found it: 2003 EH1.', ['survey', '2003', 'EH1.'])]


# ---------- S8: its orbit ----------
SUN = (540, 840)


def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.45, ymax=1180)
    # Earth's orbit seen at an angle (flattened), and a steeply tilted orbit (simplified sketch)
    d.ellipse([SUN[0] - 190, SUN[1] - 60, SUN[0] + 190, SUN[1] + 60], outline=CYAN + (200,), width=3)
    d.text((SUN[0] + 200, SUN[1] + 40), 'EARTH', font=F_SMALL, fill=CYAN, anchor='lm')
    def pos(th):
        # tall ellipse: near the Sun at the bottom-left, far out at the top
        a, b = 300, 110
        x = b * math.cos(th)
        y = a * math.sin(th)
        rot = math.radians(14)
        X, Y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
        return SUN[0] - 150 + X, SUN[1] - 190 + Y
    pts = [pos(th) for th in np.linspace(0, 2 * math.pi, 240)]
    d.line(pts + [pts[0]], fill=AMBER + (170,), width=4)
    arr = to_arr(img)
    glow(arr, *SUN, 34, (255, 200, 110), 1.6)
    glow(arr, *SUN, 12, (255, 250, 220), 2.0)
    th = math.pi * 0.2 + 1.2 * t
    px, py = pos(th)
    glow(arr, px, py, 14, (200, 220, 255), 1.6)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((px + 24, py), '2003 EH1', font=F_SMALL, fill=WHITE, anchor='lm')
    d.text((SUN[0], SUN[1] + 110), 'SUN', font=F_SMALL, fill=GREY, anchor='mm')
    if t < 2.6:
        shadow_text(d, (W / 2, 330), '~3 KM WIDE', pop_font(t, 0.0, 120), WHITE)
        shadow_text(d, (W / 2, 440), 'ABOUT TWO MILES ACROSS', F_LABEL, AMBER)
    else:
        shadow_text(d, (W / 2, 330), '5.5 YEARS', pop_font(t, 2.6, 130), WHITE)
        shadow_text(d, (W / 2, 440), 'ONE TRIP AROUND THE SUN', F_LABEL, AMBER)
    top_label(img, 'ITS ORBIT (SIMPLIFIED)')
    return img

CAPS8 = [(0, 5.0, 'About three kilometres wide.', ['three', 'kilometres'])]


# ---------- S9: asteroid or dead comet? 500 years ago ----------
FRAGS = [(np.random.default_rng(i).uniform(0, 2 * math.pi), np.random.default_rng(i + 50).uniform(0.6, 1.4)) for i in range(14)]


def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.5, ymax=1180)
    sw = 3.8
    if t < sw:
        # left: rock; right: the same rock with an icy coma (fading): which is it?
        img = rock(img, 330, 820, 150, rot=0.4 * t, glow_k=0.6)
        arr = to_arr(img)
        cA = 0.6 + 0.4 * math.sin(t * 3)
        glow(arr, 760, 820, 170, (120, 200, 255), 0.5 * cA)
        for i in range(25):
            q = i / 24
            glow(arr, 760 + 240 * q, 820 - 260 * q, 24 + 50 * q, (120, 200, 255), 0.35 * (1 - q) * cA)
        img = to_img(arr)
        img = rock(img, 760, 820, 110, rot=-0.3 * t, glow_k=0)
        d = ImageDraw.Draw(img, 'RGBA')
        d.text((330, 1020), 'ASTEROID?', font=F_LABEL, fill=WHITE, anchor='mm')
        d.text((760, 1020), 'DEAD COMET?', font=F_LABEL, fill=CYAN, anchor='mm')
        shadow_text(d, (W / 2, 330), 'ROCK OR ICE?', pop_font(t, 0.0, 130), WHITE)
        shadow_text(d, (W / 2, 440), 'IT MAY HAVE RUN OUT OF ICE', F_LABEL, AMBER, ramp(t, 1.2, 1.5))
        top_label(img, 'THE PUZZLE')
        return img
    tt = t - sw
    # a comet breaking apart, long ago (an idea, drawn)
    k = ease(ramp(tt, 0.6, 3.0))
    arr = to_arr(img)
    for i in range(30):
        q = i / 29
        glow(arr, 540 + 380 * q, 780 - 330 * q, 30 + 60 * q, (120, 200, 255), 0.35 * (1 - q) ** 1.3 * (1 - 0.6 * k))
    img = to_img(arr)
    img = rock(img, 540, 780, 120, rot=0.5 * tt, glow_k=0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    for ang, sp in FRAGS:
        r = 130 + k * 360 * sp
        x, y = 540 + math.cos(ang) * r, 780 + math.sin(ang) * r * 0.8
        s = 16 * sp
        d.polygon([(x - s, y), (x, y - s * 0.8), (x + s, y + s * 0.2), (x - s * 0.3, y + s)], fill=ROCK_LIT + (int(255 * (1 - 0.5 * k)),))
    shadow_text(d, (W / 2, 330), '~500 YEARS AGO', pop_font(tt, 0.0, 110), WHITE)
    shadow_text(d, (W / 2, 440), 'COMET C/1490 Y1 · SEEN IN CHINA, KOREA, JAPAN', F_SMALL, AMBER)
    top_label(img, 'ONE IDEA')
    return img

CAPS9 = [(0, 3.8, 'An asteroid, or a dead comet out of ice?', ['asteroid,', 'dead', 'comet']),
         (3.8, 8.6, 'Maybe a piece of a comet that broke up 500 years ago.', ['piece', 'broke', '500'])]


# ---------- S10: look up, loop + end ----------
def s10(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.8, ymax=1180)
    end_a = 1 - ramp(t, 11.6, 11.9)
    img = star_map(img, t, quad_a=(0.5 + 0.3 * math.sin(t * 3)) * end_a, labels=False, dim=0.5 * end_a)
    img = meteors(img, t, RAD, n=30, period=1.4, length=280, bright=end_a)
    img = fireball(img, t, RAD[0] - 20, RAD[1] - 20, 120, 1040, 0.4, 2.0, 12)
    img = fireball(img, t, RAD[0] + 20, RAD[1] - 40, 1040, 260, 5.2, 6.8, 10)
    d = ImageDraw.Draw(img, 'RGBA')
    # thin waning crescent rising low in the east (lit on the left side)
    mx, my = 200, 1060 - 40 * ease(ramp(t, 0, 10))
    d.ellipse([mx - 34, my - 34, mx + 34, my + 34], fill=(240, 236, 220, int(255 * end_a)))
    d.ellipse([mx - 20, my - 40, mx + 48, my + 28], fill=BG + (int(255 * end_a),))
    hills(d)
    if t < 3.7:
        shadow_text(d, (W / 2, 420), '3–4 JANUARY', pop_font(t, 0.0, 130), WHITE, end_a)
        shadow_text(d, (W / 2, 540), 'PEAK NIGHT · THIN CRESCENT MOON', F_LABEL, AMBER, end_a)
    else:
        f = fit_font(d, 'GHOST CONSTELLATION?', 980, 130)
        shadow_text(d, (W / 2, 420), 'GHOST', fit_font(d, 'GHOST', 980, 200), WHITE, ramp(t, 3.7, 3.9) * end_a)
        shadow_text(d, (W / 2, 560), 'CONSTELLATION', fit_font(d, 'CONSTELLATION', 980, 120), AMBER, ramp(t, 3.7, 3.9) * end_a)
    top_label(img, 'LOOK UP', end_a)
    a2 = ramp(t, 11.9, 12.3)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, 3.7, 'Peak night: January 3rd to 4th.', ['January', '3rd', '4th.']),
          (3.7, 14.6, 'A lost constellation, and maybe a dead comet.', ['lost', 'constellation,', 'dead', 'comet.'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 4.2, CAPS2),
    ('s03', s3, 3.6, CAPS3),
    ('s04', s4, 4.6, CAPS4),
    ('s05', s5, 4.4, CAPS5),
    ('s06', s6, 3.4, CAPS6),
    ('s07', s7, 9.6, CAPS7),
    ('s08', s8, 5.0, CAPS8),
    ('s09', s9, 8.6, CAPS9),
    ('s10', s10, 14.6, CAPS10),
]

OUTRO = 'Dead comet, or asteroid? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'The Quadrantids: up to 120 meteors an hour.': 'The Quadrantids: up to a hundred and twenty meteors an hour.',
    'In 1795, it was named the Mural Quadrant.': 'In seventeen ninety-five, it was named the Mural Quadrant.',
    'In 1922, it was dropped from the official list.': 'In nineteen twenty-two, it was dropped from the official list.',
    'First reported in 1825.': 'First reported in eighteen twenty-five.',
    'For 178 years: no known source.': 'For a hundred and seventy-eight years: no known source.',
    'Then a survey found it: 2003 EH1.': 'Then a survey found it: twenty oh three, E H one.',
    'Maybe a piece of a comet that broke up 500 years ago.': 'Maybe a piece of a comet that broke up five hundred years ago.',
    'Peak night: January 3rd to 4th.': 'Peak night: the third to the fourth of January.',
}


def SFX(tr, G):
    tr.wind([(0, 0.5), (G('s02', 0), 0.4), (G('s04', 0), 0.3), (G('s06', 0), 0.35), (G('s08', 0), 0.3),
             (G('s10', 0), 0.45), (G('s10', 14.1), 0.3), (G('s10', 14.6), 0.0)])
    tr.whoosh(G('s01', 0.0), G('s01', 1.5), 0.35, 300, 2600)
    tr.boom(G('s01', 1.4), 0.4)
    tr.whoosh(G('s01', 2.0), G('s01', 3.5), 0.3, 300, 2600)
    tr.rumble(G('s01', 0.0), G('s01', 5.0), 0.15)
    tr.whoosh(G('s02', 0.2), G('s02', 3.0), 0.12, 400, 1800)
    tr.whoosh(G('s03', 0.3), G('s03', 2.2), 0.15, 200, 1200)
    tr.boom(G('s04', 0.0), 0.3)
    tr.boom(G('s05', 0.0), 0.35)
    tr.rumble(G('s05', 0.5), G('s05', 2.0), 0.15)
    tr.whoosh(G('s06', 0.2), G('s06', 1.6), 0.25, 300, 2600)
    tr.whoosh(G('s06', 2.0), G('s06', 3.3), 0.25, 300, 2600)
    tr.rumble(G('s07', 0.0), G('s07', 3.9), 0.12)
    tr.boom(G('s07', 3.9), 0.4)
    tr.whoosh(G('s08', 0.2), G('s08', 4.6), 0.15, 200, 2000)
    tr.boom(G('s09', 3.8), 0.5)
    tr.rumble(G('s09', 3.8), G('s09', 7.0), 0.2)
    tr.snaps(G('s09', 4.0), G('s09', 6.2), 12, 0.25)
    tr.whoosh(G('s10', 0.4), G('s10', 2.0), 0.3, 300, 2600)
    tr.whoosh(G('s10', 5.2), G('s10', 6.8), 0.25, 300, 2600)
