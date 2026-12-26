"""Long video: The Lost City of Atlantis, the full story (1920x1080). Build with HM_FORMAT=long.
Visuals: a drawn ring city flooding in a night storm (labelled illustration), Plato's dialogues as drawn
scrolls, real-coastline maps (Egypt to Athens, the Atlantic and Mediterranean), a top-down diagram of the
ring city from the Critias, timelines, a drawn 1882 book (generic, not the real cover), a spreading-ridge
cross-section, and real public-domain images: NASA/ISS Strait of Gibraltar, NOAA Atlantic seafloor relief,
NSF Lost City carbonate chimneys, NASA ASTER and ISS views of Santorini, NASA ISS and SRTM views of the
Richat Structure. No people, no figures, no animals or birds. No music.
Facts: Plato (Timaeus via Fordham sourcebook; Critias via MIT Classics), History.com, Live Science,
Public Domain Review, Smithsonian, PBS NOVA, Discover, EGU GMPV blog, NOAA, AIP, NSF, Univ. of Washington,
NASA Earth Observatory."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

assert W == 1920, 'build with HM_FORMAT=long'
VB = 830
HERE_EP = os.path.dirname(os.path.abspath(__file__))
PH_S = os.path.join(HERE_EP, '..', '..', 'photos', '2026-12-19-atlantis')
PH_L = os.path.join(HERE_EP, '..', '..', 'photos', '2026-12-27-atlantis-long')
PHOTO_GIB = os.path.join(PH_S, 'gibraltar-iss.jpg')
PHOTO_FLOOR = os.path.join(PH_S, 'atlantic-floor.jpg')
PHOTO_THERA = os.path.join(PH_S, 'santorini-iss.jpg')
PHOTO_ASTER = os.path.join(PH_L, 'santorini-aster.jpg')
PHOTO_LOST = os.path.join(PH_L, 'lost-city.jpg')
PHOTO_RICHAT = os.path.join(PH_L, 'richat-iss.jpg')
PHOTO_RSRTM = os.path.join(PH_L, 'richat-srtm.jpg')

RED = (255, 80, 70)
GREEN = (120, 220, 140)
SEA2 = (20, 70, 100)
STONE = (150, 135, 110)
GRASS = (60, 92, 58)
PARCH = (226, 206, 160)
INK = (70, 50, 30)
F_TITLE = font('InterDisplay-Black.otf', 130)
F_SUB = font('InterDisplay-Bold.otf', 48)

ATHENS = (23.73, 37.98)
EGYPT = (31.2, 30.0)
GIBR = (-5.6, 35.95)
THERA = (25.4, 36.4)
CRETE = (24.9, 35.2)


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


def P(cam, ll):
    return tuple(map(float, cam.xy(*ll)))


def city(d, cam, ll, name, side='r', col=WHITE, a=1.0):
    x, y = P(cam, ll)
    d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=A(col, a))
    off = {'r': ((x + 22, y), 'lm'), 'l': ((x - 22, y), 'rm'), 'b': ((x, y + 38), 'mm'), 't': ((x, y - 38), 'mm')}[side]
    d.text(off[0], name, font=F_LABEL, fill=A(col, a), anchor=off[1])


def credit(d, s):
    tw = d.textlength(s, font=F_SMALL)
    d.rounded_rectangle([W - 44 - tw, VB - 34, W - 18, VB + 12], radius=10, fill=(0, 0, 0, 170))
    d.text((W - 30, VB + 6), s, font=F_SMALL, fill=A((200, 206, 216), 1.0), anchor='rb')


def top_shade(d):
    d.rectangle([0, 0, W, 108], fill=(0, 0, 0, 120))


def inset(img, path, t, dur, box, zoom=(1.0, 1.12), pan=(0.5, 0.5, 0.5, 0.5), dim=0.95, border=AMBER):
    """A real photo fitted into box=(x0, y0, x1, y1) with a slow zoom. Returns the box."""
    x0, y0, x1, y1 = box
    bw, bh = int(x1 - x0), int(y1 - y0)
    src = load_photo(path)
    sw, sh = src.size
    k = ease(min(max(t / dur, 0), 1))
    z = lerp(zoom[0], zoom[1], k)
    s = max(bw / sw, bh / sh) * z
    cw, ch = bw / s, bh / s
    fx, fy = lerp(pan[0], pan[2], k), lerp(pan[1], pan[3], k)
    cx0 = min(max(fx * sw - cw / 2, 0), sw - cw)
    cy0 = min(max(fy * sh - ch / 2, 0), sh - ch)
    crop = src.transform((bw, bh), Image.EXTENT, (cx0, cy0, cx0 + cw, cy0 + ch), Image.BICUBIC)
    if dim < 1:
        crop = Image.fromarray((np.asarray(crop, np.float32) * dim).astype(np.uint8))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([x0 + 12, y0 + 12, x1 + 12, y1 + 12], fill=(0, 0, 0, 140))
    img.paste(crop, (int(x0), int(y0)))
    d.rectangle([x0, y0, x1, y1], outline=border, width=4)
    return box


def photo_xy(path, t, dur, zoom, pan, top, bottom, px, py):
    """Where photo pixel (px, py) lands on screen for photo(...) with the same arguments."""
    src = load_photo(path)
    sw, sh = src.size
    bw, bh = W, bottom - top
    k = ease(t / dur)
    z = lerp(zoom[0], zoom[1], k)
    s = max(bw / sw, bh / sh) * z
    cw, ch = bw / s, bh / s
    fx, fy = lerp(pan[0], pan[2], k), lerp(pan[1], pan[3], k)
    x0 = min(max(fx * sw - cw / 2, 0), sw - cw)
    y0 = min(max(fy * sh - ch / 2, 0), sh - ch)
    return (px - x0) * s, top + (py - y0) * s, s


def bolt(img, t, times, x_range=(300, 1600), seed=1, flash=40):
    d = ImageDraw.Draw(img, 'RGBA')
    for t0 in times:
        if t0 < t < t0 + 0.13:
            rng = np.random.default_rng(int(t0 * 10) + seed)
            x, y = rng.uniform(*x_range), 120
            pts = [(x, y)]
            for _ in range(8):
                x += rng.uniform(-50, 50); y += rng.uniform(40, 60)
                pts.append((x, y))
            d.line(pts, fill=(235, 235, 255), width=6)
            d.rectangle([0, 0, W, H], fill=(255, 255, 255, flash))


# ---------- the drawn ring city ----------
def ring_island(img, cx, cy, scale, flood, t, oblique=0.36):
    """Plato's ring city (illustration): central hill with a small temple, then alternating rings of water
    and land. flood (0..1) drowns it from the outside in."""
    d = ImageDraw.Draw(img, 'RGBA')
    rings = [(1.00, GRASS), (0.80, SEA2), (0.66, STONE), (0.52, SEA2), (0.40, STONE), (0.28, SEA2), (0.17, (170, 150, 120))]
    R = 440 * scale
    for r, col in rings:
        rx, ry = R * r, R * r * oblique
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    d.polygon([(cx - 16 * scale, cy + R * 0.28 * oblique), (cx + 16 * scale, cy + R * 0.28 * oblique),
               (cx + 16 * scale, cy + R * oblique), (cx - 16 * scale, cy + R * oblique)], fill=SEA2)
    s = scale
    d.rectangle([cx - 60 * s, cy - 70 * s, cx + 60 * s, cy - 10 * s], fill=(205, 190, 160))
    d.polygon([(cx - 72 * s, cy - 70 * s), (cx, cy - 108 * s), (cx + 72 * s, cy - 70 * s)], fill=(225, 210, 175))
    for k in range(5):
        x = cx - 48 * s + k * 24 * s
        d.line([(x, cy - 68 * s), (x, cy - 12 * s)], fill=(140, 125, 100), width=max(2, int(5 * s)))
    if flood > 0:
        rr = lerp(1.08, 0.0, flood)
        n = 90
        outer = [(cx + R * 1.6 * math.cos(2 * math.pi * i / n), cy + R * 1.6 * oblique * math.sin(2 * math.pi * i / n)) for i in range(n)]
        inner = [(cx + R * rr * (1 + 0.04 * math.sin(7 * i * 2 * math.pi / n + t * 4)) * math.cos(2 * math.pi * i / n),
                  cy + R * rr * oblique * (1 + 0.04 * math.sin(7 * i * 2 * math.pi / n + t * 4)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
        mask = Image.new('L', (W, H), 0)
        md = ImageDraw.Draw(mask)
        md.polygon(outer, fill=255)
        md.polygon(inner, fill=0)
        sea = Image.new('RGB', (W, H), (16, 46, 74))
        img.paste(sea, (0, 0), mask.point(lambda v: int(v * 0.92)))
        d = ImageDraw.Draw(img, 'RGBA')
        d.line(inner + [inner[0]], fill=(220, 235, 245, 200), width=6)
    return img


def storm_city(t, flood, cx=640, cy=640, scale=1.25):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    hz = 520
    for y in range(0, hz, 6):
        k = y / hz
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(8, 30, k)), int(lerp(12, 40, k)), int(lerp(24, 62, k))))
    for i in range(6):
        yy = 150 + i * 60 + 10 * math.sin(t * 0.8 + i)
        x0 = -300 + ((t * 50 + i * 260) % 600)
        d.ellipse([x0, yy - 45, x0 + 2200, yy + 45], fill=(30, 36, 52, 120))
    for y in range(hz, H, 6):
        k = (y - hz) / (H - hz)
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(16, 8, k)), int(lerp(42, 22, k)), int(lerp(70, 40, k))))
    img = ring_island(img, cx, cy, scale, flood, t)
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(22):
        x = (i * 100 + t * 170) % (W + 200) - 100
        y = hz + 14 + 14 * math.sin(i * 1.7 + t * 2)
        d.arc([x - 70, y - 26, x + 70, y + 26], 180, 360, fill=(200, 220, 235, 170), width=5)
    rng = np.random.default_rng(4)
    for _ in range(220):
        x0, sp, ph = rng.uniform(0, W + 300), rng.uniform(800, 1200), rng.uniform(0, 2)
        y = (ph * 600 + t * sp) % VB
        d.line([(x0 - y * 0.15, y), (x0 - y * 0.15 - 12, y + 36)], fill=(170, 190, 215, 100), width=2)
    return img


def scroll(d, cx, cy, w, h, rot, title, a=255, torn=False):
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    c, s = math.cos(rot), math.sin(rot)
    if torn:
        pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, 0.05 * h), (w * 0.3, 0.12 * h), (w * 0.1, 0.02 * h),
               (-w * 0.12, 0.15 * h), (-w * 0.32, 0.04 * h), (-w / 2, 0.1 * h)]
    Pp = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]
    d.polygon(Pp, fill=PARCH + (a,), outline=(150, 120, 80, a))
    rolls = (-h / 2,) if torn else (-h / 2, h / 2)
    for sy in rolls:
        p0 = (cx + (-w / 2 - 20) * c - sy * s, cy + (-w / 2 - 20) * s + sy * c)
        p1 = (cx + (w / 2 + 20) * c - sy * s, cy + (w / 2 + 20) * s + sy * c)
        d.line([p0, p1], fill=(120, 85, 50, a), width=24)
    yy = -h / 2 + 70
    d.text((cx - yy * s, cy + yy * c), title, font=font('InterDisplay-Black.otf', 50), fill=INK + (a,), anchor='mm')
    nl = 3 if torn else 6
    for i in range(nl):
        yy = -h / 2 + 140 + i * 50
        x0, x1 = -w / 2 + 40, w / 2 - 40 - (i * 37 % 90)
        if torn and i == nl - 1:
            x1 = -w * 0.05
        d.line([(cx + x0 * c - yy * s, cy + x0 * s + yy * c), (cx + x1 * c - yy * s, cy + x1 * s + yy * c)], fill=INK + (int(a * 0.5),), width=4)


def arc_pts(p0, p1, q, lift=120, n=40):
    out = []
    for i in range(n + 1):
        k = i / n * q
        out.append((lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k) - lift * math.sin(math.pi * k)))
    return out


# ======================= SCENES =======================

# ---------- 1. hook ----------
def c01(t):
    img = storm_city(t, lerp(0.15, 0.6, ease(ramp(t, 0, 14))), cx=600, cy=650)
    bolt(img, t, (0.05, 1.9, 4.4, 7.8, 11.5))
    d = ImageDraw.Draw(img, 'RGBA')
    card(d, 1120, 200, 1860, 520)
    if t < 5.0:
        shadow_text(d, (1490, 300), 'SANK IN', F_TITLE, WHITE)
        shadow_text(d, (1490, 430), 'ONE NIGHT?', F_TITLE, RED, ramp(t, 0.15, 0.3))
    elif t < 9.5:
        shadow_text(d, (1490, 300), 'PLATO', pop(t, 5.0, 130), WHITE)
        shadow_text(d, (1490, 430), '~360 BC', pop(t, 5.2, 110), AMBER, ramp(t, 5.2, 5.4))
    else:
        shadow_text(d, (1490, 300), 'REAL', pop(t, 9.5, 130), WHITE)
        shadow_text(d, (1490, 430), 'OR INVENTED?', pop(t, 9.7, 96), CYAN, ramp(t, 9.7, 9.9))
    shadow_text(d, (1490, 590), 'THE LOST CITY OF ATLANTIS', F_SUB, AMBER)
    d.text((W - 30, VB + 6), 'ILLUSTRATION', font=F_SMALL, fill=GREY, anchor='rb')
    top_label(img, 'ATLANTIS · THE FULL STORY')
    return img

CAP01 = [(0, 5.0, 'In a single day and night, a mighty island empire sank beneath the sea.', ['single', 'day', 'night,', 'sank']),
         (5.0, 9.5, "That's how Plato told the story of Atlantis, about 2,400 years ago.", ['Plato', 'Atlantis,']),
         (9.5, 15.0, 'So was it real? Here is what Plato actually wrote, and what the seafloor shows.', ['real?', 'Plato', 'seafloor'])]


# ---------- 2. only one source ----------
def c02(t):
    img = Image.new('RGB', (W, H), BG)
    arr = to_arr(img)
    glow(arr, 700, 480, 380, (80, 60, 30), 0.6)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for i, (title, x, rot) in enumerate((('TIMAEUS', 470, -0.06), ('CRITIAS', 930, 0.05))):
        k = ease(ramp(t, 0.2 + i * 0.6, 0.8 + i * 0.6))
        if k > 0:
            scroll(d, x, lerp(900, 470, k), 380, 520, rot * k, title, int(255 * k))
    card(d, 1240, 220, 1860, 470)
    shadow_text(d, (1550, 300), 'ONE SOURCE', pop(t, 0.2, 80), WHITE)
    shadow_text(d, (1550, 400), 'PLATO · c. 360 BC', F_SUB, AMBER, ramp(t, 4.0, 4.3))
    d.text((700, VB + 6), "PLATO'S TWO DIALOGUES · ILLUSTRATION", font=F_SMALL, fill=GREY, anchor='mb')
    top_label(img, 'CHAPTER 1 · ONE SOURCE')
    return img

CAP02 = [(0, 4.0, 'Every story about Atlantis goes back to one writer: the Greek philosopher Plato.', ['one', 'writer:', 'Plato.']),
         (4.0, 8.5, 'Around 360 BC, he described it in two dialogues, the Timaeus and the Critias.', ['360', 'Timaeus', 'Critias.'])]


# ---------- 3. nothing earlier ----------
def c03(t):
    img, d = new()
    y = 470
    x0, x1 = 160, 1760
    xp = 1380
    d.line([(x0, y), (x1, y)], fill=(70, 80, 100), width=10)
    q = ease(ramp(t, 0.3, 2.5))
    for i in range(9):
        x = x0 + 40 + i * 120
        if x > xp - 60:
            break
        a = ramp(t, 0.3 + i * 0.15, 0.5 + i * 0.15)
        d.rounded_rectangle([x - 38, y - 140, x + 38, y - 40], radius=8, fill=A((60, 66, 80), a))
        for j in range(4):
            d.line([x - 24, y - 120 + j * 20, x + 24, y - 120 + j * 20], fill=A((110, 116, 130), a), width=3)
        tick(d, x, y + 70, False, ramp(t, 2.6 + i * 0.12, 2.8 + i * 0.12), 20)
    d.ellipse([xp - 18, y - 18, xp + 18, y + 18], fill=AMBER)
    d.text((xp, y - 70), 'PLATO', font=F_MED, fill=AMBER, anchor='mm')
    d.text((xp, y + 70), 'c. 360 BC', font=F_LABEL, fill=WHITE, anchor='mm')
    d.text((x0 + 500, y - 185), 'EARLIER GREEK WRITINGS', font=F_LABEL, fill=GREY, anchor='mm')
    a = ramp(t, 2.6, 2.9)
    card(d, 360, 620, 1560, 790, a)
    shadow_text(d, (960, 705), 'NO TRACE OF ATLANTIS BEFORE PLATO', pop(t, 2.6, 56), RED, a)
    top_label(img, 'NO EARLIER RECORD')
    return img

CAP03 = [(0, 5.5, 'Historians have found no trace of the story in any source older than Plato.', ['no', 'trace', 'older'])]


# ---------- 4. from Egypt to Athens ----------
def c04(t):
    img = Image.new('RGB', (W, H), BG)
    cam = Cam(27.0, 34.0, lerp(70, 74, ease(ramp(t, 0, 12))))
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    e = P(cam, EGYPT)
    a_ = P(cam, ATHENS)
    pts = arc_pts(e, a_, ease(ramp(t, 3.0, 6.0)), 150)
    if len(pts) > 1:
        d.line(pts, fill=AMBER, width=8)
        ex, ey = pts[-1]
        d.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=AMBER)
    city(d, cam, EGYPT, 'EGYPT', 'r', CYAN, ramp(t, 0.3, 0.6))
    city(d, cam, ATHENS, 'ATHENS', 'l', WHITE, ramp(t, 5.8, 6.1))
    chain = ['EGYPTIAN PRIESTS', 'SOLON', 'CRITIAS', 'PLATO']
    for i, w_ in enumerate(chain):
        a = ramp(t, 3.0 + i * 1.6, 3.3 + i * 1.6)
        if a > 0:
            x = 1300
            yy = 200 + i * 130
            d.rounded_rectangle([x - 20, yy - 40, x + 540, yy + 40], radius=18, fill=(0, 0, 0, int(180 * a)))
            d.text((x + 260, yy), w_, font=F_SUB, fill=A(AMBER if w_ == 'PLATO' else WHITE, a), anchor='mm')
            if i:
                d.text((x + 260, yy - 66), '↓', font=F_LABEL, fill=A(GREY, a), anchor='mm')
    top_label(img, 'CHAPTER 2 · THE STORY')
    return img

CAP04 = [(0, 3.0, 'In the dialogues, a speaker named Critias says the tale came from Egypt.', ['Critias', 'Egypt.']),
         (3.0, 6.5, 'Egyptian priests told it to Solon, the famous lawmaker of Athens…', ['priests', 'Solon,']),
         (6.5, 10.0, '…and from Solon, the story was passed down to Plato.', ['passed', 'down', 'Plato.'])]


# ---------- 5. Pillars of Heracles (real photo) ----------
def c05(t):
    img, d = new()
    box = inset(img, PHOTO_GIB, t, 12.0, (110, 160, 1110, 790), zoom=(1.0, 1.2), pan=(0.5, 0.5, 0.45, 0.48))
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.8, 1.1)
    d.text((300, 300), 'SPAIN', font=F_MED, fill=A(WHITE, a), anchor='mm')
    d.text((380, 700), 'AFRICA', font=F_MED, fill=A(WHITE, a), anchor='mm')
    L = 330 * ease(ramp(t, 4.0, 5.2))
    if L > 5:
        y = 520
        d.line([(640, y), (640 - L, y)], fill=AMBER, width=10)
        d.polygon([(640 - L - 34, y), (640 - L + 6, y - 24), (640 - L + 6, y + 24)], fill=AMBER)
        d.text((640 - L / 2, y - 44), 'TO THE ATLANTIC', font=F_LABEL, fill=AMBER, anchor='mm')
    card(d, 1180, 180, 1860, 420)
    shadow_text(d, (1520, 260), 'PILLARS OF HERACLES', F_SUB, WHITE)
    shadow_text(d, (1520, 345), 'TODAY: STRAIT OF GIBRALTAR', F_LABEL, AMBER)
    a2 = ramp(t, 7.5, 7.8)
    if a2 > 0:
        card(d, 1180, 470, 1860, 740, a2)
        shadow_text(d, (1520, 550), 'BIGGER THAN', F_SUB, WHITE, a2)
        shadow_text(d, (1520, 650), 'LIBYA + ASIA', pop(t, 7.5, 80), CYAN, a2)
    credit(d, 'Strait of Gibraltar from the ISS: NASA / Chris Hadfield (public domain)')
    top_label(img, 'WHERE PLATO PUT IT')
    return img

CAP05 = [(0, 4.0, 'The priests spoke of an island in front of the Pillars of Heracles…', ['island', 'Pillars', 'Heracles…']),
         (4.0, 7.5, '…the strait we now call Gibraltar, out in the Atlantic Ocean.', ['Gibraltar,', 'Atlantic']),
         (7.5, 12.0, 'Plato says it was larger than Libya and Asia put together.', ['larger', 'Libya', 'Asia'])]


# ---------- 6. the war ----------
CAM_MED = Cam(2.0, 37.5, 26)


def c06(t):
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, CAM_MED)
    d = ImageDraw.Draw(img, 'RGBA')
    ax, ay = P(CAM_MED, (-22.0, 33.5))
    k = 0.75 + 0.25 * math.sin(t * 3)
    d.ellipse([ax - 150, ay - 90, ax + 150, ay + 90], fill=(255, 150, 60, int(70 * k)), outline=A(AMBER, 0.8), width=4)
    d.text((ax, ay), 'ATLANTIS?', font=F_SUB, fill=AMBER, anchor='mm')
    d.text((ax, ay + 120), "PLATO'S STORY, NOT A REAL ISLAND", font=F_SMALL, fill=GREY, anchor='mm')
    targets = [(10.0, 42.0), (15.0, 37.5), (2.0, 40.0), (12.0, 33.0), (23.73, 37.98)]
    q = ease(ramp(t, 0.5, 4.0))
    for i, tg in enumerate(targets):
        tx, ty = P(CAM_MED, tg)
        pts = arc_pts((ax + 140, ay - 20), (tx, ty), q, 60 + 20 * i)
        if len(pts) > 1:
            d.line(pts, fill=A(RED, 0.85), width=5)
    athx, athy = P(CAM_MED, ATHENS)
    city(d, CAM_MED, ATHENS, 'ATHENS', 'r', WHITE)
    a = ramp(t, 4.5, 4.8)
    if a > 0:
        r = 30 + 8 * math.sin(t * 6)
        d.ellipse([athx - r, athy - r, athx + r, athy + r], outline=A(CYAN, a), width=6)
        card(d, 1240, 560, 1860, 780, a)
        shadow_text(d, (1550, 630), 'ATHENS WINS', pop(t, 4.5, 64), CYAN, a)
        shadow_text(d, (1550, 720), 'ACCORDING TO PLATO', F_LABEL, WHITE, a)
    top_label(img, 'THE WAR')
    return img

CAP06 = [(0, 4.5, "From there, Atlantis's kings attacked the lands of Europe and Asia…", ['attacked', 'Europe', 'Asia…']),
         (4.5, 8.5, '…until Athens led the fight back, and defeated them.', ['Athens', 'defeated'])]


# ---------- 7. 9,000 years ----------
def c07(t):
    img, d = new()
    y = 520
    xA, xS, xN = 200, 1450, 1740
    q = ease(ramp(t, 0.3, 4.0))
    d.line([(xA, y), (xN, y)], fill=(70, 80, 100), width=10)
    d.line([(xS - (xS - xA) * q, y), (xS, y)], fill=AMBER, width=12)
    for x, lab, sub, col, ta in ((xS, 'SOLON', 'c. 600 BC', WHITE, 0.0), (xN, 'TODAY', '', GREY, 0.0), (xA, 'ATLANTIS?', '9,000 YEARS EARLIER', RED, 3.8)):
        a = ramp(t, ta, ta + 0.3)
        if a <= 0:
            continue
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=A(col, a))
        d.text((x, y - 70), lab, font=F_LABEL, fill=A(col, a), anchor='mm')
        if sub:
            d.text((x + (120 if x < 400 else 0), y + 66), sub, font=F_SMALL, fill=A(col, a), anchor='mm')
    n = int(9000 * q / 100) * 100
    shadow_text(d, (W / 2, 260), f'{n:,}', font('InterDisplay-Black.otf', 170), AMBER)
    d.text((W / 2, 380), 'YEARS BEFORE SOLON', font=F_MED, fill=WHITE, anchor='mm')
    a = ramp(t, 5.0, 5.3)
    card(d, 460, 640, 1460, 790, a)
    shadow_text(d, (960, 715), 'MORE THAN 11,000 YEARS AGO', pop(t, 5.0, 60), CYAN, a)
    top_label(img, 'THE DATE')
    return img

CAP07 = [(0, 5.0, 'And all this, Critias says, happened nine thousand years before Solon.', ['nine', 'thousand', 'years']),
         (5.0, 8.5, "That's more than eleven thousand years before today.", ['eleven', 'thousand'])]


# ---------- 8. the ring city (diagram) ----------
def c08(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    cx, cy = 600, 470
    rings = [(340, GRASS, None), (290, SEA2, 'SEA'), (240, STONE, 'LAND'), (190, SEA2, 'SEA'), (145, STONE, 'LAND'), (100, SEA2, 'SEA'), (60, (190, 165, 125), 'ISLAND')]
    for i, (r, col, lab) in enumerate(rings):
        a = ramp(t, 0.3 + i * 0.5, 0.6 + i * 0.5)
        if a <= 0:
            continue
        rr = r * (0.85 + 0.15 * ease(a))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=A(col, a))
    a = ramp(t, 8.5, 8.8)
    if a > 0:
        for ang in (0.6, 2.2, 3.8, 5.2):
            x0, y0 = cx + 60 * math.cos(ang), cy + 60 * math.sin(ang)
            x1, y1 = cx + 290 * math.cos(ang), cy + 290 * math.sin(ang)
            d.line([(x0, y0), (x1, y1)], fill=A((215, 200, 170), a), width=10)
    r0 = 60 + 6 * math.sin(t * 5)
    if t > 4.0:
        d.ellipse([cx - r0 - 6, cy - r0 - 6, cx + r0 + 6, cy + r0 + 6], outline=AMBER, width=5)
    card(d, 1120, 160, 1860, 400)
    if t < 4.0:
        shadow_text(d, (1490, 240), 'THE RING CITY', pop(t, 0.0, 72), WHITE)
        shadow_text(d, (1490, 330), "FROM PLATO'S CRITIAS", F_LABEL, AMBER)
    elif t < 8.5:
        shadow_text(d, (1490, 240), 'CENTRAL ISLAND', pop(t, 4.0, 64), WHITE)
        shadow_text(d, (1490, 330), '5 STADIA ≈ 1 KM ACROSS', F_LABEL, AMBER)
    else:
        shadow_text(d, (1490, 240), '3 SEA · 2 LAND', pop(t, 8.5, 72), CYAN)
        shadow_text(d, (1490, 330), 'LINKED BY BRIDGES', F_LABEL, AMBER)
    d.text((W - 30, VB + 6), "DIAGRAM FROM PLATO'S TEXT · NOT TO SCALE", font=F_SMALL, fill=GREY, anchor='rb')
    top_label(img, 'CHAPTER 3 · THE RING CITY')
    return img

CAP08 = [(0, 4.0, 'In the Critias, Plato describes the capital city in amazing detail.', ['capital', 'detail.']),
         (4.0, 8.5, 'At its heart was an island, five stadia, or almost a kilometre, across…', ['five', 'stadia,', 'kilometre,']),
         (8.5, 13.0, '…ringed by three bands of sea and two of land, joined by bridges.', ['three', 'sea', 'two', 'land,', 'bridges.'])]


# ---------- 9. canal and walls ----------
def c09(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    cx, cy = 600, 470
    walls = [(300, (181, 140, 70), 'BRASS'), (220, (190, 196, 204), 'TIN'), (130, (220, 90, 50), 'ORICHALCUM')]
    d.ellipse([cx - 340, cy - 340, cx + 340, cy + 340], fill=SEA2)
    for r in (260, 175):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=STONE)
        d.ellipse([cx - r + 40, cy - r + 40, cx + r - 40, cy + r - 40], fill=SEA2)
    d.ellipse([cx - 95, cy - 95, cx + 95, cy + 95], fill=(190, 165, 125))
    qc = ease(ramp(t, 0.3, 3.0))
    d.rectangle([cx - 18, cy + 95, cx + 18, cy + 95 + (VB - cy - 95) * qc], fill=SEA2)
    d.rectangle([cx - 18, cy + 95, cx + 18, cy + 95 + (VB - cy - 95) * qc], outline=CYAN, width=3)
    for i, (r, col, lab) in enumerate(walls):
        a = ramp(t, 4.5 + i * 1.8, 4.9 + i * 1.8)
        if a <= 0:
            continue
        glowk = 1.0 + (0.5 * math.sin(t * 6) if lab == 'ORICHALCUM' else 0)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=A(col, a), width=int(14 * glowk))
    if t > 8.1:
        arr = to_arr(img)
        glow(arr, cx, cy, 160, (255, 90, 40), 0.25 * ramp(t, 8.1, 8.6))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    card(d, 1120, 160, 1860, 400)
    if t < 4.5:
        shadow_text(d, (1490, 240), 'CANAL TO THE SEA', pop(t, 0.3, 64), WHITE)
        shadow_text(d, (1490, 330), '300 FT WIDE · 50 STADIA LONG', F_LABEL, CYAN)
    else:
        shadow_text(d, (1490, 240), 'THREE WALLS', pop(t, 4.5, 64), WHITE)
        shadow_text(d, (1490, 330), 'BRASS · TIN · ORICHALCUM', F_LABEL, AMBER)
    for i, (r, col, lab) in enumerate(walls):
        a = ramp(t, 4.5 + i * 1.8, 4.9 + i * 1.8)
        if a > 0:
            y = 490 + i * 90
            d.ellipse([1180, y - 18, 1216, y + 18], fill=A(col, a))
            d.text((1240, y), lab, font=F_SUB, fill=A(WHITE, a), anchor='lm')
    d.text((W - 30, VB + 6), "DIAGRAM FROM PLATO'S TEXT · NOT TO SCALE", font=F_SMALL, fill=GREY, anchor='rb')
    top_label(img, 'METAL WALLS')
    return img

CAP09 = [(0, 4.5, 'A canal three hundred feet wide ran out to the open sea.', ['canal', 'three', 'hundred', 'feet']),
         (4.5, 8.0, 'Its outer wall was coated in brass, the next one in tin…', ['brass,', 'tin…']),
         (8.0, 12.0, '…and the inner wall, Plato says, flashed with the red light of orichalcum.', ['red', 'light', 'orichalcum.'])]


# ---------- 10. the great plain ----------
def c10(t):
    img, d = new()
    d.rectangle([0, 110, W, VB], fill=(10, 24, 40))
    x0, y0, x1, y1 = 360, 230, 1560, 730
    q = ease(ramp(t, 0.3, 2.5))
    xe = lerp(x0, x1, q)
    d.rectangle([x0, y0, xe, y1], fill=(54, 84, 52))
    for i in range(1, 12):
        xx = x0 + i * 100
        if xx < xe:
            d.line([(xx, y0), (xx, y1)], fill=(40, 110, 150), width=3)
    for j in range(1, 5):
        d.line([(x0, y0 + j * 100), (xe, y0 + j * 100)], fill=(40, 110, 150), width=3)
    d.rectangle([x0, y0, xe, y1], outline=CYAN, width=4)
    a = ramp(t, 2.0, 2.3)
    d.text(((x0 + x1) / 2, y0 - 40), '3,000 STADIA', font=F_SUB, fill=A(AMBER, a), anchor='mm')
    d.text((x1 + 40, (y0 + y1) / 2), '2,000', font=F_SUB, fill=A(AMBER, a), anchor='lm')
    d.text((x1 + 40, (y0 + y1) / 2 + 55), 'STADIA', font=F_LABEL, fill=A(AMBER, a), anchor='lm')
    a2 = ramp(t, 4.0, 4.3)
    card(d, 560, 380, 1360, 560, a2)
    shadow_text(d, (960, 470), 'HUNDREDS OF KILOMETRES', pop(t, 4.0, 56), WHITE, a2)
    d.text((W - 30, VB + 6), "PLATO'S PLAIN, CUT BY CANALS · DIAGRAM", font=F_SMALL, fill=GREY, anchor='rb')
    top_label(img, 'THE GREAT PLAIN')
    return img

CAP10 = [(0, 6.5, 'Beyond the city lay a vast plain, three thousand by two thousand stadia: hundreds of kilometres.', ['plain,', 'three', 'thousand', 'hundreds'])]


# ---------- 11. pride and punishment ----------
def c11(t):
    img = Image.new('RGB', (W, H), BG)
    arr = to_arr(img)
    glow(arr, 700, 480, 380, (60, 50, 30), 0.6)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 1.0, 3.0))
    ang = 0.22 * k
    cx, cy = 700, 320
    d.line([(cx, cy), (cx, cy + 420)], fill=STONE, width=12)
    d.polygon([(cx - 120, cy + 440), (cx + 120, cy + 440), (cx + 60, cy + 400), (cx - 60, cy + 400)], fill=STONE)
    L = 340
    x0, y0 = cx - L * math.cos(ang), cy - L * math.sin(ang)
    x1, y1 = cx + L * math.cos(ang), cy + L * math.sin(ang)
    d.line([(x0, y0), (x1, y1)], fill=STONE, width=12)
    for (x, y, lab, col) in ((x0, y0, 'VIRTUE', CYAN), (x1, y1, 'GREED', RED)):
        d.line([(x, y), (x, y + 80)], fill=STONE, width=4)
        d.chord([x - 90, y + 50, x + 90, y + 140], 0, 180, fill=col)
        d.text((x, y + 180), lab, font=F_SUB, fill=col, anchor='mm')
    card(d, 1240, 200, 1860, 440)
    if t < 5.0:
        shadow_text(d, (1550, 280), 'GREED', pop(t, 1.0, 80), RED)
        shadow_text(d, (1550, 380), 'AND LUST FOR POWER', F_LABEL, WHITE)
    else:
        shadow_text(d, (1550, 280), 'PUNISHMENT', pop(t, 5.0, 72), AMBER)
        shadow_text(d, (1550, 380), 'ZEUS CALLS THE GODS', F_LABEL, WHITE)
    top_label(img, 'CHAPTER 4 · THE FALL')
    return img

CAP11 = [(0, 5.0, 'But over time, Plato says, the people of Atlantis grew greedy and hungry for power.', ['greedy', 'power.']),
         (5.0, 8.5, 'So Zeus, king of the Greek gods, called the gods together to punish them.', ['Zeus,', 'punish'])]


# ---------- 12. the unfinished dialogue ----------
def c12(t):
    img = Image.new('RGB', (W, H), BG)
    arr = to_arr(img)
    glow(arr, 700, 480, 380, (80, 60, 30), 0.5)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    scroll(d, 700, 470, 560, 600, -0.03, 'CRITIAS', 255, torn=True)
    a = ramp(t, 1.5, 1.8)
    d.text((700, 760), '"...he spake as follows—"', font=F_SUB, fill=A(WHITE, a), anchor='mm')
    card(d, 1240, 260, 1860, 500)
    shadow_text(d, (1550, 340), 'IT JUST STOPS', pop(t, 0.3, 64), WHITE)
    shadow_text(d, (1550, 430), 'MID-SENTENCE', F_SUB, RED, ramp(t, 1.0, 1.3))
    a2 = ramp(t, 4.5, 4.8)
    card(d, 1240, 540, 1860, 680, a2)
    shadow_text(d, (1550, 610), 'NO ENDING EVER FOUND', F_LABEL, AMBER, a2)
    top_label(img, 'THE LAST LINE')
    return img

CAP12 = [(0, 4.5, 'And then the Critias simply stops, in the middle of a sentence.', ['stops,', 'middle', 'sentence.']),
         (4.5, 7.5, 'No ending has ever been found.', ['No', 'ending'])]


# ---------- 13. the sinking ----------
def c13(t):
    img = storm_city(t, lerp(0.2, 1.0, ease(ramp(t, 0.5, 11.0))), cx=760, cy=660)
    bolt(img, t, (0.4, 2.6, 5.0, 8.2))
    d = ImageDraw.Draw(img, 'RGBA')
    shake = 6 * math.sin(t * 40) * (1 - ramp(t, 0, 4.5))
    card(d, 1240, 170, 1860, 430)
    if t < 4.5:
        shadow_text(d, (1550 + shake, 250), 'EARTHQUAKES', pop(t, 0.3, 72), WHITE)
        shadow_text(d, (1550, 350), 'AND FLOODS', F_SUB, CYAN)
    elif t < 8.5:
        shadow_text(d, (1550, 250), 'ONE DAY', pop(t, 4.5, 80), WHITE)
        shadow_text(d, (1550, 350), 'AND NIGHT', F_SUB, RED)
    else:
        shadow_text(d, (1550, 250), 'A SEA OF MUD', pop(t, 8.5, 68), AMBER)
        shadow_text(d, (1550, 350), 'TOO SHALLOW TO SAIL', F_LABEL, WHITE)
    d.text((W - 30, VB + 6), 'ILLUSTRATION', font=F_SMALL, fill=GREY, anchor='rb')
    top_label(img, 'THE SINKING · FROM THE TIMAEUS')
    return img

CAP13 = [(0, 4.5, 'The sinking comes from the Timaeus: violent earthquakes and floods…', ['Timaeus:', 'earthquakes', 'floods…']),
         (4.5, 8.5, '…and in a single day and night of misfortune, Atlantis vanished into the sea.', ['single', 'day', 'night', 'vanished']),
         (8.5, 12.5, 'Afterwards, Plato wrote, a shoal of mud made that sea impossible to sail.', ['mud', 'impossible'])]


# ---------- 14. what historians think ----------
def c14(t):
    img, d = new()
    arr = to_arr(img)
    glow(arr, 960, 470, 420, (40, 50, 80), 0.5)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 220), 'MOST HISTORIANS:', pop(t, 0.0, 64), GREY)
    a = ramp(t, 1.8, 2.1)
    shadow_text(d, (W / 2, 350), 'PLATO MADE IT UP', pop(t, 1.8, 110), AMBER, a)
    for i, s in enumerate(('A LESSON ABOUT PRIDE', 'A PICTURE OF AN IDEAL SOCIETY')):
        aa = ramp(t, 3.0 + i * 0.8, 3.3 + i * 0.8)
        tick(d, 560, 490 + i * 80, True, aa, 22)
        d.text((610, 490 + i * 80), s, font=F_SUB, fill=A(WHITE, aa), anchor='lm')
    a3 = ramp(t, 7.0, 7.3)
    card(d, 360, 680, 1560, 800, a3)
    if t < 11.0:
        shadow_text(d, (960, 740), 'EVEN ANCIENT GREEKS ARGUED: HISTORY OR METAPHOR?', F_LABEL, CYAN, a3)
    else:
        shadow_text(d, (960, 740), 'IN THE STORY, ATLANTIS IS THE VILLAIN', pop(t, 11.0, 40, name='InterDisplay-Bold.otf'), RED, a3)
    top_label(img, 'CHAPTER 5 · A LESSON, NOT A MAP?')
    return img

CAP14 = [(0, 1.8, 'So what do historians make of it?', ['historians']),
         (1.8, 7.0, 'Most think Plato invented Atlantis, as a tale about pride and an ideal society.', ['invented', 'pride', 'ideal']),
         (7.0, 11.0, 'Even the ancient Greeks argued over whether it was history or metaphor.', ['history', 'metaphor.']),
         (11.0, 15.5, 'As archaeologist Ken Feder notes, in Plato\'s story Atlantis is not a place to be honoured or copied at all.', ['Feder', 'not', 'honoured'])]


# ---------- 15a. Bacon and Verne ----------
def c15a(t):
    img, d = new()
    arr = to_arr(img)
    glow(arr, 960, 470, 420, (60, 50, 30), 0.5)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for i, (yr, ttl, sub, x, t0) in enumerate((('1627', 'THE NEW ATLANTIS', 'FRANCIS BACON', 520, 0.8),
                                               ('NOVEL', '20,000 LEAGUES', 'JULES VERNE', 1400, 4.8))):
        a = ramp(t, t0, t0 + 0.4)
        if a <= 0:
            continue
        off = 50 * (1 - ease(a))
        d.rectangle([x - 260 + 14, 220 + off + 14, x + 260 + 14, 720 + off + 14], fill=(0, 0, 0, int(120 * a)))
        d.rectangle([x - 260, 220 + off, x + 260, 720 + off], fill=A((222, 212, 186), a))
        d.rectangle([x - 236, 244 + off, x + 236, 330 + off], fill=A((40, 34, 30), a))
        d.text((x, 287 + off), yr, font=F_SUB, fill=A((240, 230, 210), a), anchor='mm')
        d.text((x, 400 + off), ttl, font=font('InterDisplay-Black.otf', 44), fill=A((40, 30, 24), a), anchor='mm')
        for j in range(5):
            d.line([x - 200, 470 + off + j * 42, x + 200 - (80 if j % 3 == 2 else 0), 470 + off + j * 42], fill=A((150, 136, 110), a), width=6)
        shadow_text(d, (x, 775), sub, F_LABEL, AMBER, a)
    a3 = ramp(t, 8.0, 8.3)
    if a3 > 0:
        card(d, 1150, 440, 1650, 560, a3)
        shadow_text(d, (1400, 500), 'DROWNED RUINS', pop(t, 8.0, 52), CYAN, a3)
    d.text((W - 30, VB + 6), 'DRAWINGS, NOT THE REAL BOOKS', font=F_SMALL, fill=GREY, anchor='rb')
    top_label(img, 'CHAPTER 6 · HOW THE LEGEND GREW')
    return img

CAP15A = [(0, 1.5, "Plato's island never quite went away.", ['never']),
          (1.5, 4.8, 'In 1627, Francis Bacon wrote The New Atlantis, about an imagined perfect island.', ['1627,', 'Bacon', 'New', 'Atlantis,']),
          (4.8, 8.0, "And in Jules Verne's Twenty Thousand Leagues Under the Seas…", ['Verne']),
          (8.0, 10.0, '…Captain Nemo visits its drowned ruins.', ['Nemo', 'drowned', 'ruins.'])]


# ---------- 15. 1882: the legend reborn ----------
def book(d, x0, y0, x1, y1, a=1.0):
    d.rectangle([x0 + 16, y0 + 16, x1 + 16, y1 + 16], fill=(0, 0, 0, int(130 * a)))
    d.rectangle([x0, y0, x1, y1], fill=A((90, 40, 34), a))
    d.rectangle([x0, y0, x0 + 34, y1], fill=A((60, 26, 22), a))
    d.rectangle([x0 + 70, y0 + 40, x1 - 36, y1 - 40], outline=A((210, 170, 90), a), width=4)
    cx = (x0 + 34 + x1) / 2
    d.text((cx, y0 + 160), 'ATLANTIS', font=font('InterDisplay-Black.otf', 70), fill=A((230, 195, 110), a), anchor='mm')
    d.text((cx, y0 + 240), 'THE ANTEDILUVIAN', font=F_LABEL, fill=A((230, 195, 110), a), anchor='mm')
    d.text((cx, y0 + 285), 'WORLD', font=F_LABEL, fill=A((230, 195, 110), a), anchor='mm')
    d.text((cx, y1 - 90), '1882', font=F_SUB, fill=A((230, 195, 110), a), anchor='mm')


def c15(t):
    img, d = new()
    k = ease(ramp(t, 0.0, 0.8))
    book(d, 260, 150 + 60 * (1 - k), 760, 800 + 60 * (1 - k), k)
    d.text((510, VB + 6), 'DRAWING, NOT THE REAL COVER', font=F_SMALL, fill=GREY, anchor='mb')
    card(d, 980, 160, 1860, 400)
    shadow_text(d, (1420, 240), 'IGNATIUS DONNELLY', pop(t, 2.0, 60), WHITE, ramp(t, 2.0, 2.2))
    shadow_text(d, (1420, 330), 'FORMER US CONGRESSMAN · MINNESOTA', F_LABEL, AMBER, ramp(t, 2.0, 2.2))
    a = ramp(t, 7.5, 7.8)
    if a > 0:
        card(d, 980, 440, 1860, 590, a)
        shadow_text(d, (1420, 515), 'CLAIM: ALL CIVILISATION CAME FROM ATLANTIS', F_LABEL, RED, a)
    a2 = ramp(t, 11.0, 11.3)
    if a2 > 0:
        for i in range(6):
            aa = ramp(t, 11.0 + i * 0.25, 11.2 + i * 0.25)
            x = 1020 + i * 135
            d.rectangle([x, 640, x + 100, 790], fill=A((50 + i * 15, 60, 90 - i * 6), aa))
            d.rectangle([x, 640, x + 14, 790], fill=A((30, 34, 48), aa))
    top_label(img, '1882 · THE LEGEND REBORN')
    return img

CAP15 = [(0, 2.0, 'But the modern legend really took off in 1882.', ['1882.']),
         (2.0, 5.0, 'Ignatius Donnelly, a former US congressman from Minnesota, published…', ['Donnelly,', 'congressman']),
         (5.0, 7.5, '…Atlantis: The Antediluvian World.', ['Antediluvian']),
         (7.5, 11.0, "He claimed that the world's great ancient civilisations all came from Atlantis.", ['all', 'came', 'Atlantis.']),
         (11.0, 14.5, 'His book set off a frenzy of attempts to find the lost island.', ['frenzy', 'find'])]


# ---------- 16. the Atlantic floor (NOAA relief map) ----------
RIDGE = [(962, 329), (945, 441), (979, 539), (945, 637), (840, 679), (741, 749), (690, 819), (682, 889), (775, 1029)]
GIB_PX = (1358, 667)
F16 = dict(zoom=(1.0, 1.12), pan=(0.5, 0.27, 0.52, 0.3), top=0, bottom=VB + 40)


def c16(t):
    dur = 19.0
    img = photo(PHOTO_FLOOR, t, dur, dim=0.85, **F16)
    d = ImageDraw.Draw(img, 'RGBA')
    q = ease(ramp(t, 6.5, 10.0))
    pts = [photo_xy(PHOTO_FLOOR, t, dur, F16['zoom'], F16['pan'], 0, VB + 40, px, py)[:2] for px, py in RIDGE]
    total = len(pts) - 1
    for i in range(total):
        k = min(max(q * total - i, 0), 1)
        if k <= 0:
            break
        x0, y0 = pts[i]; x1, y1 = pts[i + 1]
        d.line([(x0, y0), (lerp(x0, x1, k), lerp(y0, y1, k))], fill=AMBER, width=8)
    if q > 0.6:
        x, y = pts[3]
        aa = ramp(q, 0.6, 1.0)
        tw = d.textlength('MID-ATLANTIC RIDGE', font=F_SUB)
        d.rounded_rectangle([x - 44 - tw, y - 34, x - 16, y + 34], radius=12, fill=(0, 0, 0, int(170 * aa)))
        d.text((x - 30, y), 'MID-ATLANTIC RIDGE', font=F_SUB, fill=A(AMBER, aa), anchor='rm')
    top_shade(d)
    gx, gy, _ = photo_xy(PHOTO_FLOOR, t, dur, F16['zoom'], F16['pan'], 0, VB + 40, *GIB_PX)
    r = 22 + 4 * math.sin(t * 6)
    d.ellipse([gx - r, gy - r, gx + r, gy + r], outline=WHITE, width=5)
    d.rounded_rectangle([gx - 90, gy + 30, gx + 90, gy + 66], radius=8, fill=(0, 0, 0, 160))
    d.text((gx, gy + 48), 'GIBRALTAR', font=F_SMALL, fill=WHITE, anchor='mm')
    card(d, 1260, 140, 1880, 360)
    if t < 2.5:
        shadow_text(d, (1570, 210), 'A SUNKEN', pop(t, 0.0, 64), WHITE)
        shadow_text(d, (1570, 300), 'CONTINENT?', F_SUB, RED)
    elif t < 6.5:
        shadow_text(d, (1570, 210), 'MAPPED IN THE 1950s', pop(t, 2.5, 50), WHITE)
        shadow_text(d, (1570, 300), 'MARIE THARP · BRUCE HEEZEN', F_LABEL, CYAN)
    elif t < 13.0:
        shadow_text(d, (1570, 210), 'A VOLCANIC', pop(t, 6.5, 64), WHITE)
        shadow_text(d, (1570, 300), 'MOUNTAIN RANGE', F_SUB, AMBER)
    else:
        shadow_text(d, (1570, 210), 'A RIFT VALLEY', pop(t, 13.0, 64), WHITE)
        shadow_text(d, (1570, 300), 'FOUND BY MARIE THARP', F_LABEL, CYAN)
    credit(d, 'Atlantic seafloor relief: NOAA (public domain)')
    top_label(img, 'CHAPTER 7 · WHAT THE SEAFLOOR SAYS')
    return img

CAP16 = [(0, 2.5, 'So, is there a sunken continent out in the Atlantic?', ['sunken', 'continent']),
         (2.5, 6.5, 'In the 1950s, Marie Tharp and Bruce Heezen mapped the Atlantic floor from ship soundings.', ['Marie', 'Tharp', 'Heezen']),
         (6.5, 11.0, 'What they found down the middle of the ocean was a huge volcanic mountain range…', ['volcanic', 'mountain', 'range…']),
         (11.0, 13.0, '…the Mid-Atlantic Ridge.', ['Mid-Atlantic', 'Ridge.']),
         (13.0, 19.0, 'Tharp spotted a deep rift valley along its crest. Heezen first dismissed it as "girl talk". She was right.', ['rift', 'valley', '"girl', 'talk".', 'right.'])]


# ---------- 17. spreading ridge (cross-section) ----------
def c17(t):
    img, d = new()
    d.rectangle([0, 200, W, 640], fill=(12, 38, 66))
    def crust_y(x):
        return 560 - 170 * math.exp(-((x - 960) / 240) ** 2)
    top = [(x, crust_y(x)) for x in range(0, W + 1, 20)]
    d.polygon(top + [(W, 680), (0, 680)], fill=(60, 52, 58))
    d.rectangle([0, 680, W, VB], fill=(120, 50, 25))
    arr = to_arr(img)
    for i in range(6):
        yy = 820 - ((t * 120 + i * 70) % 420)
        glow(arr, 960 + 10 * math.sin(t * 3 + i), yy, 40, (255, 110, 30), 0.7)
    glow(arr, 960, 400, 60, (255, 150, 60), 0.5 + 0.2 * math.sin(t * 5))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    shift = (t * 40) % 80
    for k in range(-11, 12):
        for side in (-1, 1):
            x = 960 + side * (40 + abs(k) * 80 + shift)
            if 0 < x < W:
                d.line([(x, crust_y(x) + 10), (x, 670)], fill=(90, 80, 88), width=3)
    for side in (-1, 1):
        x0 = 960 + side * 260
        x1 = 960 + side * (440 + 20 * math.sin(t * 3))
        d.line([(x0, 610), (x1, 610)], fill=CYAN, width=10)
        d.polygon([(x1 + side * 30, 610), (x1 - side * 4, 590), (x1 - side * 4, 630)], fill=CYAN)
    d.text((960, 300), 'NEW VOLCANIC SEAFLOOR', font=F_LABEL, fill=AMBER, anchor='mm')
    d.text((960, 760), 'MAGMA RISES FROM BELOW', font=F_LABEL, fill=WHITE, anchor='mm')
    a = ramp(t, 4.0, 4.3)
    if a > 0:
        card(d, 60, 130, 700, 250, a)
        shadow_text(d, (380, 190), '2–5 CM A YEAR', pop(t, 4.0, 64), CYAN, a)
    a2 = ramp(t, 7.5, 7.8)
    if a2 > 0:
        card(d, 1220, 130, 1860, 250, a2)
        shadow_text(d, (1540, 190), 'NO ROOM FOR A LOST CONTINENT', F_LABEL, RED, a2)
    d.text((W - 30, VB + 6), 'DIAGRAM · NOT TO SCALE', font=F_SMALL, fill=GREY, anchor='rb')
    top_label(img, 'THE ATLANTIC IS WIDENING')
    return img

CAP17 = [(0, 4.0, 'Here two plates pull apart, and molten rock rises to make new seafloor.', ['plates', 'molten', 'new']),
         (4.0, 7.5, 'NOAA says the Atlantic widens by two to five centimetres a year.', ['two', 'five', 'centimetres']),
         (7.5, 12.0, 'Geologists say plate tectonics leaves no room for a sunken continent where Plato put Atlantis.', ['plate', 'tectonics', 'no', 'room'])]


# ---------- 18. the real Lost City (NSF photo) ----------
def c18(t):
    img, d = new()
    arr = to_arr(img)
    glow(arr, 600, 480, 420, (30, 60, 90), 0.5)
    img = to_img(arr)
    inset(img, PHOTO_LOST, t, 23.0, (110, 175, 1040, 786), zoom=(1.0, 1.15), pan=(0.5, 0.5, 0.45, 0.45), dim=1.0, border=CYAN)
    d = ImageDraw.Draw(img, 'RGBA')
    card(d, 1120, 150, 1860, 390)
    if t < 2.5:
        shadow_text(d, (1490, 230), 'A REAL', pop(t, 0.0, 72), WHITE)
        shadow_text(d, (1490, 320), '"LOST CITY"', F_SUB, CYAN)
    elif t < 9.0:
        shadow_text(d, (1490, 230), 'DECEMBER 2000', pop(t, 2.5, 60), WHITE)
        shadow_text(d, (1490, 320), 'THE ATLANTIS MASSIF', F_LABEL, AMBER)
    else:
        shadow_text(d, (1490, 230), '≈60 M TALL', pop(t, 9.0, 72), WHITE)
        shadow_text(d, (1490, 320), 'CARBONATE VENT TOWERS', F_LABEL, AMBER)
    a16 = ramp(t, 16.0, 16.3) * (1 - ramp(t, 20.3, 20.5))
    if a16 > 0:
        card(d, 1120, 440, 1860, 640, a16)
        shadow_text(d, (1490, 505), 'UP TO ~90 °C', pop(t, 16.0, 56), RED, a16)
        shadow_text(d, (1490, 580), '100,000+ YEARS?', F_SUB, WHITE, a16)
    a = ramp(t, 20.5, 20.8)
    if a > 0:
        card(d, 1120, 440, 1860, 640, a)
        shadow_text(d, (1490, 505), 'BUILT BY CHEMISTRY', pop(t, 20.5, 50), GREEN, a)
        shadow_text(d, (1490, 580), 'NOT BY PEOPLE', F_SUB, WHITE, a)
    credit(d, 'Lost City carbonate growths: NSF / Univ. of Washington / WHOI (public domain)')
    top_label(img, 'THE LOST CITY · MID-ATLANTIC')
    return img

CAP18 = [(0, 2.5, 'But there really is a Lost City down there.', ['Lost', 'City']),
         (2.5, 5.5, 'In December 2000, scientists on the research ship Atlantis…', ['December', '2000,', 'Atlantis…']),
         (5.5, 9.0, '…found white towers on an undersea mountain…', ['white', 'towers']),
         (9.0, 13.0, '…called the Atlantis Massif. They are carbonate vents, the tallest about sixty metres high.', ['Atlantis', 'Massif.', 'sixty', 'metres']),
         (13.0, 16.0, 'Scientists named it the Lost City.', ['Lost', 'City.']),
         (16.0, 18.0, 'Warm fluid, up to about ninety degrees Celsius…', ['ninety']),
         (18.0, 20.5, '…may have seeped out here for a hundred thousand years or more.', ['hundred', 'thousand']),
         (20.5, 23.0, "It's real, but chemistry built it, not people.", ['chemistry', 'not', 'people.'])]


# ---------- 19. Thera (NASA ASTER image) ----------
def c19(t):
    img, d = new()
    inset(img, PHOTO_ASTER, t, 17.0, (240, 140, 920, 818), zoom=(1.0, 1.12), pan=(0.5, 0.5, 0.45, 0.5), dim=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 12.5, 12.8)
    if a > 0:
        d.text((560, 470), 'FLOODED', font=F_SUB, fill=A(AMBER, a), anchor='mm')
        d.text((560, 525), 'CALDERA', font=F_SUB, fill=A(AMBER, a), anchor='mm')
    card(d, 1080, 160, 1860, 400)
    if t < 4.5:
        shadow_text(d, (1470, 240), 'SANTORINI', pop(t, 0.0, 80), WHITE)
        shadow_text(d, (1470, 330), 'ANCIENT THERA · GREECE', F_LABEL, AMBER)
    elif t < 9.5:
        shadow_text(d, (1470, 240), 'c. 1600 BC', pop(t, 4.5, 80), RED)
        shadow_text(d, (1470, 330), 'ONE OF HISTORY\'S BIGGEST ERUPTIONS', F_LABEL, WHITE)
    else:
        shadow_text(d, (1470, 240), '≈4× KRAKATAU', pop(t, 9.5, 80), RED)
        shadow_text(d, (1470, 330), 'VOLCANIC MATERIAL THROWN OUT', F_LABEL, WHITE)
    a2 = ramp(t, 12.5, 12.8)
    if a2 > 0:
        card(d, 1080, 450, 1860, 640, a2)
        shadow_text(d, (1470, 545), 'PART OF THE ISLAND FELL INTO THE SEA', F_LABEL, CYAN, a2)
    credit(d, 'Santorini: NASA / ASTER (public domain)')
    top_label(img, 'CHAPTER 8 · A VOLCANO IN THE AEGEAN')
    return img

CAP19 = [(0, 4.5, 'The strongest real-world candidate is far from the Atlantic: the Greek island of Santorini.', ['Santorini.', 'real-world']),
         (4.5, 9.5, 'Around 1600 BC, it blew apart in one of the largest volcanic eruptions in human history.', ['1600', 'largest', 'eruptions']),
         (9.5, 12.5, 'It threw out about four times more material than Krakatau.', ['four', 'times', 'Krakatau.']),
         (12.5, 17.0, 'Part of the island collapsed into the sea, leaving this flooded caldera.', ['collapsed', 'caldera.'])]


# ---------- 20. Akrotiri, buried in ash ----------
def c20(t):
    img, d = new()
    d.rectangle([0, 110, W, 300], fill=(26, 30, 42))
    k = ease(ramp(t, 0.3, 5.0))
    ground = 760
    for i in range(7):
        x = 230 + i * 220
        h = 120 + (i * 53 % 90)
        d.rectangle([x, ground - h, x + 160, ground], fill=(170, 150, 120))
        for wy in range(ground - h + 25, ground - 20, 50):
            d.rectangle([x + 30, wy, x + 60, wy + 28], fill=(70, 56, 44))
            d.rectangle([x + 100, wy, x + 130, wy + 28], fill=(70, 56, 44))
    d.rectangle([0, ground, W, VB], fill=(90, 74, 58))
    ash_top = lerp(ground, 300, k)
    d.rectangle([0, ash_top, W, ground], fill=(205, 198, 182, 235))
    for j in range(int((ground - ash_top) / 40)):
        yy = ground - 20 - j * 40
        d.line([(0, yy), (W, yy + 6 * math.sin(j))], fill=(185, 176, 160), width=3)
    rng = np.random.default_rng(8)
    for _ in range(160):
        x0, sp, ph = rng.uniform(0, W), rng.uniform(80, 160), rng.uniform(0, 1)
        y = 110 + (ph * 600 + t * sp) % max(ash_top - 110, 1)
        d.ellipse([x0 - 3, y - 3, x0 + 3, y + 3], fill=(210, 205, 195, 170))
    card(d, 1180, 140, 1860, 330)
    if t < 5.0:
        shadow_text(d, (1520, 205), 'AKROTIRI', pop(t, 0.0, 72), WHITE)
        shadow_text(d, (1520, 285), "GREECE'S OWN POMPEII", F_LABEL, AMBER)
    elif t < 9.5:
        shadow_text(d, (1520, 205), 'NO VICTIMS FOUND', pop(t, 5.0, 56), CYAN)
        shadow_text(d, (1520, 285), 'MOST SEEM TO HAVE ESCAPED', F_LABEL, WHITE)
    elif t < 13.5:
        shadow_text(d, (1520, 205), '1969 BOOK', pop(t, 9.5, 72), AMBER)
        shadow_text(d, (1520, 285), 'SANTORINI = ATLANTIS?', F_LABEL, WHITE)
    else:
        shadow_text(d, (1520, 205), 'THE SPARK?', pop(t, 13.5, 72), AMBER)
        shadow_text(d, (1520, 285), 'A MEMORY BEHIND THE MYTH', F_LABEL, WHITE)
    d.text((W - 30, VB + 6), 'ILLUSTRATION · TOWN BURIED BY ASH', font=F_SMALL, fill=GREY, anchor='rb')
    top_label(img, 'A BRONZE AGE TOWN')
    return img

CAP20 = [(0, 5.0, "A Bronze Age town there, Akrotiri, was buried under ash and pumice: Greece's own Pompeii.", ['Akrotiri,', 'ash', 'Pompeii.']),
         (5.0, 9.5, 'Yet no victims have been found. Most people seem to have fled in time.', ['no', 'victims', 'fled']),
         (9.5, 13.5, 'In 1969, a seismologist and an archaeologist argued in a book that Santorini was Atlantis.', ['1969,', 'Santorini', 'Atlantis.']),
         (13.5, 18.0, 'Some scholars think memories of this disaster could have inspired the tale.', ['memories', 'inspired'])]


# ---------- 21. why it doesn't fit ----------
CAM_FIT = Cam(8.0, 36.5, 30)


def c21(t):
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, CAM_FIT)
    d = ImageDraw.Draw(img, 'RGBA')
    tx, ty = P(CAM_FIT, THERA)
    gx, gy = P(CAM_FIT, GIBR)
    r = 22 + 5 * math.sin(t * 6)
    d.ellipse([tx - r, ty - r, tx + r, ty + r], outline=AMBER, width=6)
    d.text((tx, ty - 50), 'THERA', font=F_LABEL, fill=AMBER, anchor='mm')
    d.ellipse([gx - r, gy - r, gx + r, gy + r], outline=CYAN, width=6)
    d.text((gx, gy + 50), "PLATO'S PILLARS", font=F_LABEL, fill=CYAN, anchor='mm')
    q = ease(ramp(t, 0.5, 2.0))
    d.line([(gx, gy), (lerp(gx, tx, q), lerp(gy, ty, q))], fill=A(WHITE, 0.6), width=4)
    rows = [('WRONG SEA', 2.2), ('WRONG SIZE', 3.4), ('DATE OFF BY ~8,000 YEARS', 4.6)]
    card(d, 1180, 545, 1880, 825, ramp(t, 2.0, 2.3))
    for i, (s, t0) in enumerate(rows):
        a = ramp(t, t0, t0 + 0.2)
        y = 600 + i * 85
        tick(d, 1230, y, False, a, 22)
        d.text((1280, y), s, font=pop(t, t0, 44, name='InterDisplay-Bold.otf'), fill=A(WHITE, a), anchor='lm')
    top_label(img, "BUT IT DOESN'T FIT")
    return img

CAP21 = [(0, 3.4, "But the details don't match: the wrong sea, the wrong size…", ['wrong', 'sea,', 'size…']),
         (3.4, 7.0, '…and a date about eight thousand years off.', ['eight', 'thousand'])]


# ---------- 22. the Eye of the Sahara (NASA images) ----------
def c22(t):
    if t < 12.5:
        img = photo(PHOTO_RICHAT, t, 12.5, zoom=(1.0, 1.25), pan=(0.5, 0.5, 0.52, 0.5), top=0, bottom=VB + 40, dim=0.85)
        d = ImageDraw.Draw(img, 'RGBA')
        top_shade(d)
        card(d, 1240, 150, 1880, 380)
        if t < 5.0:
            shadow_text(d, (1560, 230), 'RICHAT STRUCTURE', pop(t, 0.0, 56), WHITE)
            shadow_text(d, (1560, 315), 'MAURITANIA · "EYE OF THE SAHARA"', F_SMALL, AMBER)
        elif t < 9.5:
            shadow_text(d, (1560, 230), '≈40 KM WIDE', pop(t, 5.0, 72), WHITE)
            shadow_text(d, (1560, 315), 'RINGS LIKE PLATO\'S CITY?', F_LABEL, CYAN)
        else:
            shadow_text(d, (1560, 230), 'GEMINI 4', pop(t, 9.5, 72), WHITE)
            shadow_text(d, (1560, 315), 'SEEN FROM ORBIT', F_LABEL, CYAN)
        credit(d, 'Richat Structure from the ISS: NASA (public domain)')
        top_label(img, 'CHAPTER 9 · THE EYE OF THE SAHARA')
        return img
    tt = t - 12.5
    img = photo(PHOTO_RSRTM, tt, 6.0, zoom=(1.0, 1.15), pan=(0.45, 0.75, 0.45, 0.72), top=0, bottom=VB + 40, dim=0.85)
    d = ImageDraw.Draw(img, 'RGBA')
    top_shade(d)
    card(d, 1180, 150, 1880, 380)
    shadow_text(d, (1530, 230), 'NASA: AN ERODED DOME', pop(tt, 0.0, 52), WHITE)
    shadow_text(d, (1530, 315), 'UPLIFT + EROSION, NO BUILDERS', F_LABEL, GREEN)
    credit(d, 'Richat Structure, 3D view: NASA / JPL / NIMA (public domain)')
    top_label(img, 'THE GEOLOGY')
    return img

CAP22 = [(0, 5.0, 'Online, another candidate is popular: the Richat Structure in Mauritania, the "Eye of the Sahara".', ['Richat', 'Structure', 'Sahara".']),
         (5.0, 9.5, "It's about forty kilometres wide, with rings that look a lot like Plato's city.", ['forty', 'kilometres', 'rings']),
         (9.5, 12.5, 'Astronauts photographing it from Gemini 4 helped make it famous.', ['Gemini', '4', 'famous.']),
         (12.5, 18.5, 'But NASA says it is a deeply eroded geological dome, shaped by uplift and erosion, not by builders.', ['eroded', 'dome,', 'not', 'builders.'])]


# ---------- 23. loop back + end ----------
def c23(t):
    img = storm_city(t, lerp(0.15, 0.7, ease(ramp(t, 0, 12))), cx=600, cy=650)
    bolt(img, t, (0.3, 5.0, 10.0))
    d = ImageDraw.Draw(img, 'RGBA')
    fo = 1 - ramp(t, 14.2, 14.6)
    card(d, 1120, 200, 1860, 540, fo)
    if t < 4.0:
        shadow_text(d, (1490, 300), 'SANK IN', F_TITLE, WHITE, fo)
        shadow_text(d, (1490, 430), 'ONE NIGHT?', F_TITLE, RED, fo * ramp(t, 0.2, 0.4))
    elif t < 9.5:
        shadow_text(d, (1490, 300), 'NO CONTINENT', pop(t, 4.0, 90), WHITE, fo)
        shadow_text(d, (1490, 430), 'ONE STORYTELLER', pop(t, 4.2, 80), AMBER, fo * ramp(t, 4.2, 4.4))
    else:
        shadow_text(d, (1490, 300), '2,400 YEARS', pop(t, 9.5, 100), WHITE, fo)
        shadow_text(d, (1490, 430), 'STILL SEARCHING', pop(t, 9.7, 80), CYAN, fo * ramp(t, 9.7, 9.9))
    d.text((W - 30, VB + 6), 'ILLUSTRATION', font=F_SMALL, fill=A(GREY, fo), anchor='rb')
    top_label(img, 'CHAPTER 10 · THE VERDICT', fo)
    a2 = ramp(t, 14.6, 15.0)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(215 * a2)))
        text_c(d, (W / 2, 380), 'FOLLOW', F_HUGE, A(WHITE, a2))
        text_c(d, (W / 2, 500), 'for more unexplained history', F_MED, A(AMBER, a2))
    return img

CAP23 = [(0, 4.0, 'So, did Atlantis really sink in a single day and night?', ['single', 'day', 'night?']),
         (4.0, 9.5, 'The seafloor shows no lost continent, and the story leads back to one storyteller.', ['no', 'lost', 'continent,', 'one']),
         (9.5, 14.5, "Yet 2,400 years later, Plato's island is still the most famous lost city in the world.", ['2,400', 'famous', 'lost', 'city'])]


SCENES = [
    ('c01', c01, 15.0, CAP01), ('c02', c02, 8.5, CAP02), ('c03', c03, 5.5, CAP03), ('c04', c04, 10.0, CAP04),
    ('c05', c05, 12.0, CAP05), ('c06', c06, 8.5, CAP06), ('c07', c07, 8.5, CAP07), ('c08', c08, 13.0, CAP08),
    ('c09', c09, 12.0, CAP09), ('c10', c10, 6.5, CAP10), ('c11', c11, 8.5, CAP11), ('c12', c12, 7.5, CAP12),
    ('c13', c13, 12.5, CAP13), ('c14', c14, 15.5, CAP14), ('c15a', c15a, 10.0, CAP15A), ('c15', c15, 14.5, CAP15), ('c16', c16, 19.0, CAP16),
    ('c17', c17, 12.0, CAP17), ('c18', c18, 23.0, CAP18), ('c19', c19, 17.0, CAP19), ('c20', c20, 18.0, CAP20),
    ('c21', c21, 7.0, CAP21), ('c22', c22, 18.5, CAP22), ('c23', c23, 16.0, CAP23),
]

OUTRO = "Real place, or Plato's invention? Tell me in the comments, and follow for a new mystery every day."

SPOKEN = {
    'Warm fluid, up to about ninety degrees Celsius…': 'Warm fluid, up to about ninety degrees Celsius,',
    "But the details don't match: the wrong sea, the wrong size…": "But the details don't match: the wrong sea, the wrong size,",
    "That's how Plato told the story of Atlantis, about 2,400 years ago.":
        "That's how Plato told the story of Atlantis, about two thousand four hundred years ago.",
    'Around 360 BC, he described it in two dialogues, the Timaeus and the Critias.':
        'Around three hundred and sixty BC, he described it in two dialogues, the Timaeus and the Critias.',
    'Egyptian priests told it to Solon, the famous lawmaker of Athens…':
        'Egyptian priests told it to Solon, the famous lawmaker of Athens,',
    '…and from Solon, the story was passed down to Plato.':
        'and from Solon, the story was passed down to Plato.',
    'The priests spoke of an island in front of the Pillars of Heracles…':
        'The priests spoke of an island in front of the Pillars of Heracles:',
    '…the strait we now call Gibraltar, out in the Atlantic Ocean.':
        'the strait we now call Gibraltar, out in the Atlantic Ocean.',
    "From there, Atlantis's kings attacked the lands of Europe and Asia…":
        "From there, Atlantis's kings attacked the lands of Europe and Asia,",
    '…until Athens led the fight back, and defeated them.':
        'until Athens led the fight back, and defeated them.',
    'At its heart was an island, five stadia, or almost a kilometre, across…':
        'At its heart was an island, five stadia, or almost a kilometre, across,',
    '…ringed by three bands of sea and two of land, joined by bridges.':
        'ringed by three bands of sea and two of land, joined by bridges.',
    'Its outer wall was coated in brass, the next one in tin…':
        'Its outer wall was coated in brass, the next one in tin,',
    '…and the inner wall, Plato says, flashed with the red light of orichalcum.':
        'and the inner wall, Plato says, flashed with the red light of oh-RICK-al-kum.',
    'The sinking comes from the Timaeus: violent earthquakes and floods…':
        'The sinking comes from the Timaeus: violent earthquakes and floods,',
    '…and in a single day and night of misfortune, Atlantis vanished into the sea.':
        'and in a single day and night of misfortune, Atlantis vanished into the sea.',
    'But the modern legend really took off in 1882.': 'But the modern legend really took off in eighteen eighty-two.',
    'In 1627, Francis Bacon wrote The New Atlantis, about an imagined perfect island.':
        'In sixteen twenty-seven, Francis Bacon wrote The New Atlantis, about an imagined perfect island.',
    'Ignatius Donnelly, a former US congressman from Minnesota, published…':
        'Ignatius Donnelly, a former U.S. congressman from Minnesota, published',
    '…Atlantis: The Antediluvian World.': 'Atlantis, The Antediluvian World.',
    "And in Jules Verne's Twenty Thousand Leagues Under the Seas…": "And in Jules Verne's Twenty Thousand Leagues Under the Seas,",
    '…Captain Nemo visits its drowned ruins.': 'Captain Nemo visits its drowned ruins.',
    'In the 1950s, Marie Tharp and Bruce Heezen mapped the Atlantic floor from ship soundings.':
        'In the nineteen fifties, Marie Tharp and Bruce Hay-zen mapped the Atlantic floor from ship soundings.',
    'What they found down the middle of the ocean was a huge volcanic mountain range…':
        'What they found down the middle of the ocean was a huge volcanic mountain range:',
    '…the Mid-Atlantic Ridge.': 'the Mid-Atlantic Ridge.',
    'NOAA says the Atlantic widens by two to five centimetres a year.':
        'Noah says the Atlantic widens by two to five centimetres a year.',
    'In December 2000, scientists on the research ship Atlantis…':
        'In December two thousand, scientists on the research ship Atlantis',
    '…found white towers on an undersea mountain…': 'found white towers on an undersea mountain',
    '…called the Atlantis Massif. They are carbonate vents, the tallest about sixty metres high.':
        'called the Atlantis Massif. They are carbonate vents, the tallest about sixty metres high.',
    'Around 1600 BC, it blew apart in one of the largest volcanic eruptions in human history.':
        'Around sixteen hundred BC, it blew apart in one of the largest volcanic eruptions in human history.',
    "A Bronze Age town there, Akrotiri, was buried under ash and pumice: Greece's own Pompeii.":
        "A Bronze Age town there, Akro-teery, was buried under ash and pumice: Greece's own Pompeii.",
    'Online, another candidate is popular: the Richat Structure in Mauritania, the "Eye of the Sahara".':
        'Online, another candidate is popular: the Ree-shat Structure in Mauritania, the Eye of the Sahara.',
    'In 1969, a seismologist and an archaeologist argued in a book that Santorini was Atlantis.':
        'In nineteen sixty-nine, a seismologist and an archaeologist argued in a book that Santorini was Atlantis.',
    'Astronauts photographing it from Gemini 4 helped make it famous.': 'Astronauts photographing it from Gemini Four helped make it famous.',
    'Tharp spotted a deep rift valley along its crest. Heezen first dismissed it as "girl talk". She was right.':
        'Tharp spotted a deep rift valley along its crest. Hay-zen first dismissed it as girl talk. She was right.',
    "As archaeologist Ken Feder notes, in Plato's story Atlantis is not a place to be honoured or copied at all.":
        "As archaeologist Ken Feeder notes, in Plato's story, Atlantis is not a place to be honoured or copied at all.",
    "Yet 2,400 years later, Plato's island is still the most famous lost city in the world.":
        "Yet two thousand four hundred years later, Plato's island is still the most famous lost city in the world.",
}


def SFX(tr, G):
    tr.wind([(0, 0.5), (G('c02', 0), 0.15), (G('c04', 0), 0.2), (G('c05', 0), 0.25), (G('c06', 0), 0.2), (G('c08', 0), 0.15),
             (G('c11', 0), 0.15), (G('c13', 0), 0.6), (G('c14', 0), 0.15), (G('c16', 0), 0.2), (G('c17', 0), 0.2),
             (G('c18', 0), 0.15), (G('c19', 0), 0.25), (G('c20', 0), 0.35), (G('c21', 0), 0.2), (G('c22', 0), 0.45),
             (G('c23', 0), 0.5), (G('c23', 15.0), 0.2), (G('c23', 16.0), 0.0)])
    tr.waves(G('c01', 0), G('c01', 15.0), 0.4)
    tr.rumble(G('c01', 0), G('c01', 6.0), 0.3)
    for k in (0.05, 1.9, 4.4, 7.8, 11.5):
        tr.boom(G('c01', k), 0.8 if k < 1 else 0.45, 3.5)
    tr.whoosh(G('c02', 0.2), G('c02', 1.6), 0.12, 300, 1800)
    for i in range(9):
        tr.snaps(G('c03', 2.6 + i * 0.12), G('c03', 2.75 + i * 0.12), 2, 0.12)
    tr.whoosh(G('c04', 3.0), G('c04', 6.0), 0.15, 300, 2200)
    tr.waves(G('c05', 0), G('c05', 12.0), 0.3)
    tr.whoosh(G('c05', 4.0), G('c05', 5.2), 0.15, 400, 2400)
    tr.boom(G('c05', 7.5), 0.3)
    tr.whoosh(G('c06', 0.5), G('c06', 4.0), 0.15, 200, 1200)
    tr.boom(G('c06', 4.5), 0.4, 3.0)
    tr.rumble(G('c07', 0.3), G('c07', 4.0), 0.2)
    tr.boom(G('c07', 5.0), 0.3)
    tr.waves(G('c08', 0), G('c08', 13.0), 0.2)
    tr.waves(G('c09', 0), G('c09', 4.0), 0.25)
    tr.gurgle(G('c09', 0.3), G('c09', 3.0), 0.15)
    for k in (4.5, 6.3, 8.1):
        tr.boom(G('c09', k), 0.25, 1.8)
    tr.whoosh(G('c10', 0.3), G('c10', 2.5), 0.12, 300, 1500)
    tr.rumble(G('c11', 1.0), G('c11', 3.0), 0.2)
    tr.boom(G('c11', 5.0), 0.45, 3.0)
    tr.snaps(G('c12', 0.3), G('c12', 1.0), 6, 0.15)
    tr.boom(G('c12', 4.5), 0.25)
    tr.waves(G('c13', 0), G('c13', 12.5), 0.5)
    tr.rumble(G('c13', 0), G('c13', 5.0), 0.45)
    for k in (0.4, 2.6, 5.0, 8.2):
        tr.boom(G('c13', k), 0.55, 3.5)
    tr.gurgle(G('c13', 8.5), G('c13', 12.0), 0.2)
    tr.boom(G('c14', 1.8), 0.3)
    tr.whoosh(G('c15', 0.0), G('c15', 0.8), 0.12, 500, 2500)
    for k in range(6):
        tr.snaps(G('c15', 11.0 + k * 0.25), G('c15', 11.15 + k * 0.25), 2, 0.12)
    tr.waves(G('c16', 0), G('c16', 15.0), 0.25)
    tr.rumble(G('c16', 6.5), G('c16', 10.0), 0.2)
    tr.rumble(G('c17', 0), G('c17', 12.0), 0.35)
    tr.gurgle(G('c17', 0.5), G('c17', 11.0), 0.12)
    tr.gurgle(G('c18', 0.0), G('c18', 16.0), 0.18)
    tr.boom(G('c18', 13.0), 0.25)
    tr.waves(G('c19', 0), G('c19', 4.5), 0.3)
    tr.boom(G('c19', 4.5), 0.85, 4.0)
    tr.rumble(G('c19', 4.5), G('c19', 9.5), 0.4)
    tr.waves(G('c19', 9.5), G('c19', 14.0), 0.4)
    tr.rumble(G('c20', 0.3), G('c20', 5.0), 0.3)
    tr.crackle(G('c20', 0.3), G('c20', 5.0), 0.1)
    tr.waves(G('c21', 0), G('c21', 7.0), 0.2)
    for k in (2.2, 3.4, 4.6):
        tr.boom(G('c21', k), 0.22)
    tr.whoosh(G('c22', 9.5), G('c22', 10.3), 0.12, 400, 2000)
    tr.waves(G('c23', 0), G('c23', 16.0), 0.4)
    for k in (0.3, 5.0, 10.0):
        tr.boom(G('c23', k), 0.45, 3.5)
