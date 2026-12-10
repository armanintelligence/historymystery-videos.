"""Episode: The Geminids. The big December meteor shower that comes from a rock (asteroid 3200 Phaethon), not a comet.
Visuals: drawn meteor showers from a radiant, a drawn rocky asteroid, an orbit diagram, an atmosphere diagram,
a sodium-vs-dust filter comparison, a debris-stream diagram, and two real photos: Geminids over Gemini North
(International Gemini Observatory/NOIRLab/NSF/AURA, CC BY 4.0) and Arecibo radar images of Phaethon (Arecibo/NASA/NSF,
public domain). See photos/2026-12-11-geminids/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 90, 70)
ROCK = (78, 86, 102)
ROCK_LIT = (150, 162, 184)
ROCK_DARK = (34, 38, 48)
SODIUM = (255, 200, 70)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-11-geminids')
PHOTO_SKY = os.path.join(PH, 'geminids-gemini-north.jpg')
PHOTO_RADAR = os.path.join(PH, 'phaethon-radar.jpg')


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


# ---------- the asteroid: a rounded, spinning-top shaped grey-blue rock ----------
_rng = np.random.default_rng(32)
NOISE = _rng.uniform(-1, 1, 56)
ANG = np.linspace(0, 2 * math.pi, 56, endpoint=False)
CRATERS = [(_rng.uniform(-0.6, 0.6), _rng.uniform(-0.55, 0.55), _rng.uniform(0.06, 0.16)) for _ in range(9)]
CRACKS = [[(_rng.uniform(-0.5, 0.5), _rng.uniform(-0.5, 0.5))] for _ in range(6)]
for c in CRACKS:
    for _ in range(4):
        x, y = c[-1]
        c.append((x + _rng.uniform(-0.18, 0.18), y + _rng.uniform(-0.18, 0.18)))


def _outline(cx, cy, R, rot, sq=0.86):
    pts = []
    for th, n in zip(ANG, NOISE):
        r = R * (1 + 0.06 * n + 0.05 * math.sin(3 * th + rot))
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th) * sq))
    return pts


def asteroid(img, cx, cy, R, rot=0.0, heat=0.0, cracks=0.0, glow_k=0.5):
    """Draw Phaethon-like rock lit from the upper left. heat 0..1 tints it red-hot."""
    if glow_k > 0:
        arr = to_arr(img)
        glow(arr, cx, cy, R * 1.1, (120, 160, 230) if heat < 0.3 else (255, 120, 60), 0.12 * glow_k + 0.25 * heat)
        img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    hot = lambda c, h: tuple(int(lerp(c[i], (255, 110, 50)[i], h)) for i in range(3))
    d.polygon(_outline(cx, cy, R, rot), fill=hot(ROCK_DARK, heat * 0.5))
    d.polygon(_outline(cx - R * 0.05, cy - R * 0.06, R * 0.93, rot), fill=hot(ROCK, heat * 0.6))
    d.polygon(_outline(cx - R * 0.14, cy - R * 0.16, R * 0.70, rot), fill=hot(ROCK_LIT, heat * 0.55))
    for (u, v, s) in CRATERS:
        x = cx + (u * math.cos(rot * 0.3) - 0.0) * R
        y = cy + v * R * 0.86
        if (x - cx) ** 2 + ((y - cy) / 0.86) ** 2 > (R * 0.8) ** 2:
            continue
        rr = s * R
        d.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=hot(ROCK_DARK, heat * 0.4) + (150,))
        d.arc([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], 200, 340, fill=hot(ROCK_LIT, heat * 0.5) + (200,), width=3)
    if cracks > 0:
        for c in CRACKS:
            pts = [(cx + u * R, cy + v * R * 0.86) for u, v in c]
            n = max(2, int(len(pts) * cracks))
            d.line(pts[:n], fill=(255, 200, 90, int(230 * cracks)), width=5)
    return img


# ---------- meteors radiating from a point ----------
def meteors(img, t, rad, n=26, seed=7, speed=1.0, period=1.6, length=260, ymax=1180, bright=1.0):
    """Streaks flying outward from the radiant `rad`. Each has its own phase so the first frame is already full."""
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
        life = math.sin(math.pi * q)  # fades in and out along its path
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
    """One bright meteor crossing from (x0,y0) to (x1,y1) between t0 and t1."""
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


RAD = (560, 520)


# ---------- S1: hook ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.9, ymax=1180)
    img = meteors(img, t, RAD, n=34, period=1.3, length=300)
    img = fireball(img, t, 120, 240, 960, 860, -0.2, 1.6, 12)
    img = fireball(img, t, 1000, 300, 280, 980, 2.2, 3.8, 10)
    d = ImageDraw.Draw(img, 'RGBA')
    hills(d)
    img = asteroid(img, 540 + 10 * math.sin(t), 900, 120 * (1 + 0.04 * t), rot=0.4 * t, glow_k=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    f = fit_font(d, 'FROM A ROCK?', 980, 170)
    shadow_text(d, (W / 2, 560), 'FROM A ROCK?', f, WHITE)
    shadow_text(d, (W / 2, 700), 'NOT A COMET', F_MED, AMBER)
    top_label(img, 'UNEXPLAINED FILES #17')
    return img

CAPS1 = [(0, 5.0, "December's big meteor shower comes from a rock, not a comet.", ['meteor', 'rock,', 'comet.'])]


# ---------- S2: real photo, the shower ----------
def s2(t):
    img = photo(PHOTO_SKY, t, 5.0, zoom=(1.05, 1.3), pan=(0.4, 0.4, 0.55, 0.35), dim=0.9)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([110, 320, 970, 560], radius=28, fill=(0, 0, 0, 150))
    n = int(round(lerp(0, 120, ease(ramp(t, 0.2, 3.0)))))
    shadow_text(d, (W / 2, 410), f'UP TO {n}', F_HUGE, WHITE)
    shadow_text(d, (W / 2, 515), 'METEORS AN HOUR · DARK SKY', F_LABEL, AMBER)
    top_label(img, 'REAL PHOTO · GEMINIDS, 2020')
    return img

CAPS2 = [(0, 5.0, 'Under dark skies, up to 120 meteors an hour.', ['dark', '120', 'meteors'])]


# ---------- S3: speed + 1862 ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # layered atmosphere
    for i, (y, c) in enumerate(((1180, (20, 40, 70)), (1000, (16, 30, 54)), (820, (12, 22, 40)))):
        d.rectangle([0, y - 180, W, y], fill=c)
    draw_stars(d, t, 0.6, ymax=640)
    d.text((60, 1130), 'AIR', font=F_SMALL, fill=GREY, anchor='lm')
    img = fireball(img, t, 980, 230, 150, 1150, 0.0, 2.2, 14)
    img = fireball(img, t, 900, 180, 250, 1100, 2.6, 4.4, 12)
    d = ImageDraw.Draw(img, 'RGBA')
    v = int(round(lerp(0, 35, ease(ramp(t, 0.1, 1.8)))))
    if t < 2.6:
        shadow_text(d, (W / 2, 420), f'{v} km/s', F_HUGE, WHITE)
        shadow_text(d, (W / 2, 530), 'ABOUT 126,000 KM PER HOUR', F_LABEL, AMBER)
    else:
        shadow_text(d, (W / 2, 420), '1862', pop_font(t, 2.6, 160), WHITE)
        shadow_text(d, (W / 2, 540), 'FIRST SEEN · GROWING STRONGER', F_LABEL, AMBER)
    top_label(img, 'THE GEMINIDS')
    return img

CAPS3 = [(0, 5.0, 'About 35 kilometres a second. First seen in 1862.', ['35', 'kilometres', '1862.'])]


# ---------- S4: most showers come from comets ----------
def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.5, ymax=1180)
    # a comet moving along an orbit, leaving a dust trail behind
    cx, cy, A, B = 540, 760, 430, 230
    d.ellipse([cx - A, cy - B, cx + A, cy + B], outline=(60, 74, 100), width=2)
    arr = to_arr(img)
    glow(arr, cx - A * 0.82, cy, 34, (255, 200, 110), 1.6)
    glow(arr, cx - A * 0.82, cy, 12, (255, 250, 220), 2.0)
    th = 0.5 + 0.55 * t
    for j in range(60):
        a = th - j * 0.03
        x, y = cx + A * math.cos(a), cy + B * math.sin(a)
        glow(arr, x, y, 10, (170, 190, 220), 0.35 * (1 - j / 60))
    hx, hy = cx + A * math.cos(th), cy + B * math.sin(th)
    sx, sy = cx - A * 0.82, cy
    ux, uy = hx - sx, hy - sy
    nrm = math.hypot(ux, uy); ux, uy = ux / nrm, uy / nrm
    for i in range(30):
        k = i / 29
        glow(arr, hx + ux * 260 * k, hy + uy * 260 * k, 18 + 40 * k, (120, 200, 255), 0.35 * (1 - k) ** 1.3)
    glow(arr, hx, hy, 26, (160, 220, 255), 1.4)
    glow(arr, hx, hy, 8, (255, 255, 255), 2.0)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((hx, hy - 60), 'COMET', font=F_LABEL, fill=CYAN, anchor='mm')
    d.text((cx, cy + B + 50), 'DUST LEFT ALONG ITS PATH', font=F_SMALL, fill=GREY, anchor='mm')
    a = ramp(t, 0.1, 0.3)
    shadow_text(d, (W / 2, 330), 'ICE + DUST', pop_font(t, 0.1, 120), WHITE, a)
    shadow_text(d, (W / 2, 440), 'MOST SHOWERS COME FROM COMETS', F_LABEL, AMBER, ramp(t, 1.2, 1.4))
    top_label(img, 'HOW SHOWERS NORMALLY WORK')
    return img

CAPS4 = [(0, 5.0, 'Most meteor showers come from icy comets shedding dust.', ['icy', 'comets', 'dust.'])]


# ---------- S5: Phaethon, real radar photo ----------
def s5(t):
    sw = 2.8
    if t < sw:
        img = Image.new('RGB', (W, H), BG)
        d = ImageDraw.Draw(img, 'RGBA')
        draw_stars(d, t, 0.6, ymax=1180)
        # a moving dot found in satellite data: grid of frames
        for gx in range(3):
            for gy in range(2):
                x0, y0 = 120 + gx * 290, 560 + gy * 290
                d.rectangle([x0, y0, x0 + 260, y0 + 260], outline=(60, 74, 100), width=3)
                rng = np.random.default_rng(gx * 7 + gy)
                for _ in range(14):
                    px, py = rng.uniform(10, 250), rng.uniform(10, 250)
                    d.ellipse([x0 + px - 2, y0 + py - 2, x0 + px + 2, y0 + py + 2], fill=(150, 160, 180))
                i = gy * 3 + gx
                mx, my = x0 + 40 + i * 30, y0 + 200 - i * 26
                on = t > i * 0.3
                if on:
                    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=AMBER)
                    if t > 1.9:
                        d.ellipse([mx - 22, my - 22, mx + 22, my + 22], outline=AMBER, width=3)
        shadow_text(d, (W / 2, 330), '1983', pop_font(t, 0.0, 150), WHITE)
        shadow_text(d, (W / 2, 450), 'SPOTTED IN SATELLITE DATA', F_LABEL, AMBER)
        top_label(img, 'THE CULPRIT')
        return img
    tt = t - sw
    # zoom onto one radar frame (row 2, column 3 of the NASA image)
    img = photo(PHOTO_RADAR, tt, 6.0 - sw, zoom=(1.5, 2.6), pan=(0.42, 0.40, 0.43, 0.39), dim=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 330), 'PHAETHON', pop_font(tt, 0.0, 130), WHITE)
    shadow_text(d, (W / 2, 450), 'ASTEROID · 5.8 KM WIDE', F_LABEL, AMBER)
    top_label(img, 'REAL RADAR IMAGE · ARECIBO, 2017')
    return img

CAPS5 = [(0, 6.0, 'In 1983, a satellite found the source: asteroid Phaethon.', ['1983,', 'satellite', 'Phaethon.'])]


# ---------- S6: the orbit ----------
SUN = (420, 880)
AU = 190


def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.45, ymax=1180)
    for r_au, nm in ((0.387, 'MERCURY'), (1.0, 'EARTH')):
        R = r_au * AU
        d.ellipse([SUN[0] - R, SUN[1] - R, SUN[0] + R, SUN[1] + R], outline=(70, 86, 116), width=2)
        d.text((SUN[0] + R * 0.72 + 8, SUN[1] + R * 0.72), nm, font=F_SMALL, fill=GREY, anchor='lm')
    # Phaethon: a = 1.271 AU, e = 0.89 (q = 0.14 AU); the orbit is drawn in the plane, simplified
    a_, e_ = 1.271, 0.89
    q_ = a_ * (1 - e_)
    def pos(E):
        x = a_ * (math.cos(E) - e_)
        y = a_ * math.sqrt(1 - e_ * e_) * math.sin(E)
        ang = math.radians(-120)
        X, Y = x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang)
        return SUN[0] + X * AU, SUN[1] - Y * AU
    pts = [pos(E) for E in np.linspace(0, 2 * math.pi, 300)]
    d.line(pts + [pts[0]], fill=AMBER + (150,), width=4)
    arr = to_arr(img)
    glow(arr, *SUN, 40, (255, 200, 110), 1.6)
    glow(arr, *SUN, 14, (255, 250, 220), 2.0)
    # moving body: fast near the Sun (Kepler's equation solved loosely)
    M = lerp(math.pi * 0.75, math.pi * 2.15, ease(ramp(t, 0.0, 4.6)))
    E = M
    for _ in range(30):
        E = M + e_ * math.sin(E)
    px, py = pos(E)
    glow(arr, px, py, 16, (200, 220, 255), 1.6)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((px + 26, py), 'PHAETHON', font=F_SMALL, fill=WHITE, anchor='lm')
    if t > 2.0:
        qx, qy = pos(0)
        a = ramp(t, 2.0, 2.3)
        d.line([SUN, (qx, qy)], fill=CYAN + (int(255 * a),), width=4)
        d.text((qx - 20, qy + 70), 'ONLY 20.9 MILLION KM', font=F_LABEL, fill=CYAN + (int(255 * a),), anchor='rm')
    shadow_text(d, (W / 2, 330), 'EVERY 524 DAYS', pop_font(t, 0.0, 110), WHITE)
    shadow_text(d, (W / 2, 430), 'CLOSER TO THE SUN THAN MERCURY', F_LABEL, AMBER, ramp(t, 1.6, 1.9))
    top_label(img, 'ITS ORBIT (SIMPLIFIED)')
    return img

CAPS6 = [(0, 5.0, 'It dives closer to the Sun than Mercury.', ['closer', 'Sun', 'Mercury.'])]


# ---------- S7: heat ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.4, ymax=1180)
    arr = to_arr(img)
    glow(arr, -40, 760, 260, (255, 190, 100), 1.8)
    glow(arr, -40, 760, 90, (255, 250, 220), 2.0)
    img = to_img(arr)
    heat = ease(ramp(t, 0.3, 2.6))
    cr = ease(ramp(t, 2.4, 4.0))
    sh = 4 * cr * math.sin(t * 40)
    img = asteroid(img, 600 + sh, 760, 230, rot=0.3 * t, heat=heat, cracks=cr, glow_k=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    deg = int(round(lerp(0, 750, heat)))
    shadow_text(d, (W / 2, 330), f'{deg} °C', pop_font(t, 0.0, 130, 0.2), WHITE)
    shadow_text(d, (W / 2, 440), 'HOT ENOUGH TO CRACK ROCK' if t > 2.4 else 'ITS SURFACE NEAR THE SUN', F_LABEL, AMBER)
    top_label(img, 'BAKED BY THE SUN')
    return img

CAPS7 = [(0, 5.0, 'Baked to about 750 degrees, it grows a small tail.', ['750', 'degrees,', 'tail.'])]


# ---------- S8: sodium, not dust ----------
def tail_panel(img, x0, y0, w, h, t, kind):
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=18, fill=(10, 16, 28), outline=(70, 86, 116), width=3)
    arr = to_arr(img)
    cx, cy = x0 + 90, y0 + h / 2
    glow(arr, cx, cy, 14, (230, 235, 245), 1.4)
    if kind == 'na':
        k = ease(ramp(t, 0.6, 2.2))
        for i in range(40):
            q = i / 39
            if q > k:
                break
            glow(arr, cx + (w - 150) * q, cy + 20 * q * math.sin(q * 3 + t), 16 + 26 * q, SODIUM, 0.45 * (1 - q) ** 1.1)
    img2 = to_img(arr)
    img.paste(img2)
    return img


def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.35, ymax=1180)
    img = tail_panel(img, 90, 560, 900, 220, t, 'na')
    img = tail_panel(img, 90, 860, 900, 220, t, 'dust')
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((110, 540), 'SODIUM FILTER', font=F_LABEL, fill=SODIUM, anchor='ls')
    d.text((110, 840), 'DUST FILTER', font=F_LABEL, fill=CYAN, anchor='ls')
    if t > 2.4:
        a = ramp(t, 2.4, 2.6)
        shadow_text(d, (640, 970), 'NOTHING', pop_font(t, 2.4, 90), RED, a)
        shadow_text(d, (640, 670), 'BRIGHT TAIL', F_MED, WHITE, a)
    shadow_text(d, (W / 2, 330), 'NOT DUST', pop_font(t, 0.0, 140), WHITE)
    shadow_text(d, (W / 2, 440), 'NASA · SOHO + STEREO · 2023', F_LABEL, AMBER)
    top_label(img, 'THE TWIST')
    return img

CAPS8 = [(0, 6.0, 'In 2023, NASA found the tail is sodium gas, not dust.', ['2023,', 'sodium', 'gas,', 'not', 'dust.'])]


# ---------- S9: a billion tons ----------
def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.4, ymax=1180)
    cx, cy, A, B = 540, 780, 460, 240
    arr = to_arr(img)
    rng = np.random.default_rng(3)
    k = ease(ramp(t, 0.0, 2.5))
    for i in range(520):
        th = rng.uniform(0, 2 * math.pi)
        if rng.uniform() > k:
            continue
        r = 1 + rng.normal(0, 0.05)
        x, y = cx + A * r * math.cos(th + 0.05 * t), cy + B * r * math.sin(th + 0.05 * t)
        arr[int(y) - 1:int(y) + 2, int(x) - 1:int(x) + 2] += np.array((180, 170, 150), np.float32) * rng.uniform(0.4, 1.0)
    img = to_img(arr)
    img = asteroid(img, cx + A * math.cos(0.9 + 0.05 * t), cy + B * math.sin(0.9 + 0.05 * t), 34, rot=t, glow_k=0.6)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((cx, cy), 'GEMINID DEBRIS STREAM', font=F_SMALL, fill=GREY, anchor='mm')
    tons = int(lerp(0, 1_000_000_000, ease(ramp(t, 0.3, 2.6))))
    f = fit_font(d, '1,000,000,000', 960, 130)
    shadow_text(d, (W / 2, 330), f'{tons:,}', f, WHITE)
    shadow_text(d, (W / 2, 440), 'TONS · FAR MORE THAN IT SHEDS TODAY', F_LABEL, AMBER)
    top_label(img, 'THE MISSING SOURCE')
    return img

CAPS9 = [(0, 6.0, 'Yet its debris stream holds about a billion tons.', ['billion', 'tons.'])]


# ---------- S10: break-up? peak night, loop + end ----------
FRAGS = [(np.random.default_rng(i).uniform(0, 2 * math.pi), np.random.default_rng(i + 50).uniform(0.6, 1.4)) for i in range(14)]


def s10(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.8, ymax=1180)
    end_a = 1 - ramp(t, 9.0, 9.3)
    if t < 3.6:
        # an idea, drawn: a piece breaking off thousands of years ago
        k = ease(ramp(t, 1.0, 3.6))
        img = asteroid(img, 540, 780, 200, rot=0.6 * t, glow_k=0.7)
        d = ImageDraw.Draw(img, 'RGBA')
        for ang, sp in FRAGS:
            r = 220 + k * 380 * sp
            x, y = 540 + math.cos(ang) * r, 780 + math.sin(ang) * r * 0.8
            s = 16 * sp
            d.polygon([(x - s, y), (x, y - s * 0.8), (x + s, y + s * 0.2), (x - s * 0.3, y + s)], fill=ROCK_LIT + (int(255 * (1 - 0.5 * k)),))
        shadow_text(d, (W / 2, 330), 'A BREAK-UP?', pop_font(t, 0.0, 130), WHITE)
        shadow_text(d, (W / 2, 440), 'A FEW THOUSAND YEARS AGO · STILL A MYSTERY', F_SMALL, AMBER)
        top_label(img, 'ONE IDEA')
        return img
    tt = t - 3.6
    img = meteors(img, tt, RAD, n=30, period=1.4, length=280, bright=end_a)
    img = fireball(img, tt, 150, 260, 940, 900, 0.4, 2.0, 12)
    d = ImageDraw.Draw(img, 'RGBA')
    # thin crescent moon setting low in the west, behind the hills
    mx, my = 900, 1010 + 70 * ease(ramp(tt, 0, 5))
    d.ellipse([mx - 34, my - 34, mx + 34, my + 34], fill=(240, 236, 220))
    d.ellipse([mx - 46, my - 40, mx + 22, my + 28], fill=BG)
    hills(d)
    if tt < 2.6:
        shadow_text(d, (W / 2, 470), '13–14 DEC', pop_font(tt, 0.0, 150), WHITE, end_a)
        shadow_text(d, (W / 2, 590), 'PEAK NIGHT · THIN MOON SETS EARLY', F_LABEL, AMBER, end_a)
    else:
        f = fit_font(d, 'WHY A ROCK?', 960, 160)
        shadow_text(d, (W / 2, 470), 'WHY A ROCK?', f, WHITE, ramp(tt, 2.6, 2.8) * end_a)
    top_label(img, 'LOOK UP', end_a)
    a2 = ramp(t, 9.3, 9.7)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, 3.6, 'Did it break apart thousands of years ago? Nobody knows.', ['break', 'apart', 'Nobody', 'knows.']),
          (3.6, 10.0, 'Peak night: 13 December. So how does a rock make a meteor shower?', ['13', 'December.', 'rock', 'meteor', 'shower?'])]


SCENES = [
    ('s01', s1, 5.0, CAPS1),
    ('s02', s2, 5.0, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 6.0, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 5.0, CAPS7),
    ('s08', s8, 6.0, CAPS8),
    ('s09', s9, 6.0, CAPS9),
    ('s10', s10, 14.0, CAPS10),
]

OUTRO = 'Ancient break-up, or something stranger? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'Under dark skies, up to 120 meteors an hour.': 'Under dark skies, up to a hundred and twenty meteors an hour.',
    'About 35 kilometres a second. First seen in 1862.': 'About thirty-five kilometres a second. First seen in eighteen sixty-two.',
    'In 1983, a satellite found the source: asteroid Phaethon.': 'In nineteen eighty-three, a satellite found the source: asteroid Fay-uh-thon.',
    'Baked to about 750 degrees, it grows a small tail.': 'Baked to about seven hundred and fifty degrees, it grows a small tail.',
    'In 2023, NASA found the tail is sodium gas, not dust.': 'In twenty twenty-three, NASA found the tail is sodium gas, not dust.',
    'Peak night: 13 December. So how does a rock make a meteor shower?': 'Peak night: the thirteenth of December. So how does a rock make a meteor shower?',
}


def SFX(tr, G):
    tr.wind([(0, 0.5), (G('s02', 0), 0.4), (G('s04', 0), 0.3), (G('s06', 0), 0.3), (G('s08', 0), 0.3),
             (G('s10', 0), 0.45), (G('s10', 13.5), 0.3), (G('s10', 14.0), 0.0)])
    tr.whoosh(G('s01', 0.0), G('s01', 1.6), 0.35, 300, 2600)
    tr.boom(G('s01', 1.5), 0.4)
    tr.whoosh(G('s01', 2.2), G('s01', 3.8), 0.3, 300, 2600)
    tr.rumble(G('s01', 0.0), G('s01', 5.0), 0.15)
    tr.whoosh(G('s02', 0.2), G('s02', 3.0), 0.12, 400, 1800)
    tr.whoosh(G('s03', 0.0), G('s03', 2.2), 0.3, 250, 3000)
    tr.boom(G('s03', 2.6), 0.3)
    tr.whoosh(G('s03', 2.6), G('s03', 4.4), 0.25, 250, 3000)
    tr.whoosh(G('s04', 0.2), G('s04', 4.5), 0.1, 300, 1200)
    tr.boom(G('s05', 0.0), 0.3)
    tr.boom(G('s05', 2.8), 0.4)
    tr.whoosh(G('s06', 0.5), G('s06', 4.4), 0.2, 200, 2500)
    tr.crackle(G('s07', 1.0), G('s07', 5.0), 0.08)
    tr.snaps(G('s07', 2.4), G('s07', 4.2), 14, 0.3)
    tr.boom(G('s08', 2.4), 0.45)
    tr.rumble(G('s09', 0.0), G('s09', 6.0), 0.14)
    tr.boom(G('s10', 1.0), 0.55)
    tr.rumble(G('s10', 1.0), G('s10', 4.0), 0.2)
    tr.whoosh(G('s10', 4.4), G('s10', 6.0), 0.3, 300, 2600)
