"""Episode: The Nazca Lines. Were the giant desert lines made to be seen from the sky?
Visuals: all drawn in code (no free photo without an animal or bird figure was available):
an aerial desert with straight lines, a trapezoid, a spiral and a zigzag (geometric geoglyphs only,
never the animal, bird or human figures), a map zoom to Nazca, line and shape counters, how the lines
were made (dark stones moved aside), a dry horizon, a plane passing over, the theories, the 2024 AI
survey (empty boxes only) and the footpath finding.
No people, animals or birds."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *

PALE = (226, 200, 162)
DARK = (112, 70, 48)
TW, TH = 1800, 3200
NAZCA = (-75.13, -14.74)

# geoglyph geometry in texture coordinates
TRAP = [(300, 2550), (610, 2700), (1330, 1150), (1262, 1108)]
RAYC = (1380, 2080)
RAYS = [(0, 1300), (0, 2950), (420, 3200), (1800, 620), (1800, 2950), (930, 0), (1800, 1700), (60, 520)]
LONGL = [((80, 180), (1720, 1420)), ((0, 760), (1800, 1040)), ((260, 3200), (1500, 0))]
SPIRAL_C = (1500, 1450)
ZIG = [(820, 2980), (900, 2860), (980, 2980), (1060, 2860), (1140, 2980), (1220, 2860), (1300, 2980)]


def _noise(rng, shape, cells):
    a = rng.random((cells[1], cells[0])).astype(np.float32)
    im = Image.fromarray((a * 255).astype(np.uint8)).resize(shape, Image.BICUBIC)
    return np.asarray(im, np.float32) / 255.0


def _make():
    rng = np.random.default_rng(30)
    n = (0.45 * _noise(rng, (TW, TH), (9, 16)) + 0.35 * _noise(rng, (TW, TH), (40, 70)) +
         0.2 * _noise(rng, (TW, TH), (220, 390)))
    grain = rng.normal(0, 1, (TH, TW)).astype(np.float32)
    base = np.array(DARK, np.float32)
    desert = base[None, None, :] * (0.72 + 0.55 * n[..., None]) + grain[..., None] * 6
    # dry stream beds
    m = Image.new('L', (TW, TH), 0)
    d = ImageDraw.Draw(m)
    for k, (x0, ph) in enumerate(((150, 0.3), (1650, 1.7), (980, 2.9))):
        pts = [(x0 + 120 * math.sin(y / 260 + ph) + 50 * math.sin(y / 70 + k), y) for y in range(0, TH + 40, 40)]
        d.line(pts, fill=150, width=34)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(14)), np.float32)[..., None] / 255.0
    desert = desert * (1 - 0.35 * m) + np.array((150, 112, 84), np.float32) * 0.35 * m
    plain = np.clip(desert, 0, 255).astype(np.uint8)
    # geoglyph mask
    g = Image.new('L', (TW, TH), 0)
    d = ImageDraw.Draw(g)
    d.polygon(TRAP, fill=255)
    for p in RAYS:
        d.line([RAYC, p], fill=255, width=9)
    for a, b in LONGL:
        d.line([a, b], fill=255, width=12)
    pts = []
    for i in range(400):
        th = i / 400 * 6 * math.pi
        r = 12 + 150 * i / 400
        pts.append((SPIRAL_C[0] + r * math.cos(th), SPIRAL_C[1] + r * math.sin(th)))
    d.line(pts, fill=255, width=10)
    d.line(ZIG, fill=255, width=10)
    g = np.asarray(g.filter(ImageFilter.GaussianBlur(1.6)), np.float32)[..., None] / 255.0
    pale = np.array(PALE, np.float32) * (0.9 + 0.15 * n[..., None]) + grain[..., None] * 4
    lines = np.clip(desert * (1 - g) + pale * g, 0, 255).astype(np.uint8)
    return Image.fromarray(lines), Image.fromarray(plain)


_TEX = {}
def tex(kind='lines'):
    if not _TEX:
        _TEX['lines'], _TEX['plain'] = _make()
    return _TEX[kind]


_FADE = None
def _fade():
    global _FADE
    if _FADE is None:
        y = np.arange(H, dtype=np.float32)
        _FADE = np.clip((y - 1060) / 220, 0, 1)[:, None, None]
    return _FADE


def view(cx, cy, z, dim=1.0, kind='lines'):
    """Aerial view of the drawn desert; returns (img, to_screen)."""
    s = 0.6 * z
    w, h = W / s, H / s
    x0 = min(max(cx - w / 2, 0), TW - w)
    y0 = min(max(cy - VIS_CY / s, 0), TH - h)
    img = tex(kind).resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))
    a = np.asarray(img, np.float32) * dim
    f = _fade()
    a = a * (1 - f) + np.array(BG, np.float32) * f
    img = Image.fromarray(a.astype(np.uint8))
    return img, (lambda x, y: ((x - x0) * s, (y - y0) * s))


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
    for dx, dy in ((4, 4), (-2, 3), (3, -2), (0, 6)):
        d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, int(210 * a)), anchor='mm')
    d.text((x, y), s, font=f, fill=fill + (int(255 * a),), anchor='mm')


def trap_glow(img, ts, t, a=1.0):
    pts = [ts(*p) for p in TRAP]
    al = int((150 + 100 * math.sin(t * 5)) * a)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).line(pts + [pts[0]], fill=AMBER + (al,), width=9, joint='curve')
    o = np.asarray(ov, np.float32).copy()
    o[..., 3] *= (1 - _fade()[..., 0])
    img.paste(Image.fromarray(o.astype(np.uint8), 'RGBA'), (0, 0), Image.fromarray(o[..., 3].astype(np.uint8)))
    return ImageDraw.Draw(img, 'RGBA')


# ---------- S1: hook ----------
def s1(t):
    z = lerp(1.75, 1.35, ease(ramp(t, 0, 4.5)))
    img, ts = view(900, 1880, z, dim=1.0)
    d = trap_glow(img, ts, t)
    if t < 2.4:
        d.rounded_rectangle([40, 480, W - 40, 880], radius=30, fill=(0, 0, 0, 140))
        shadow_text(d, (W / 2, 600), 'MADE FOR', fit_font(d, 'MADE FOR', 960, 170), WHITE)
        shadow_text(d, (W / 2, 770), 'THE SKY?', fit_font(d, 'THE SKY?', 960, 170), AMBER)
    else:
        a = ramp(t, 2.4, 2.55)
        d.rounded_rectangle([60, 500, W - 60, 860], radius=30, fill=(0, 0, 0, int(140 * a)))
        shadow_text(d, (W / 2, 630), 'NAZCA LINES', fit_font(d, 'NAZCA LINES', 920, 150), WHITE, a)
        shadow_text(d, (W / 2, 780), 'PERU', F_MED, AMBER, a)
    top_label(img, 'UNEXPLAINED FILES #30')
    return img

CAPS1 = [(0, 4.5, "Ancient lines cross Peru's desert, and most only make sense from the sky.", ['lines', 'sky.'])]


# ---------- S2: map zoom ----------
def s2(t):
    k = ease(ramp(t, 0.0, 3.0))
    s = math.exp(lerp(math.log(11), math.log(700), k))
    lon0 = lerp(-62.0, NAZCA[0], ease(ramp(t, 0.0, 1.6)))
    lat0 = lerp(-18.0, NAZCA[1], ease(ramp(t, 0.0, 1.6)))
    cam = Cam(lon0, lat0, s)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*NAZCA)
    x, y = float(x), float(y)
    rr = 14 + 6 * math.sin(t * 8)
    arr = to_arr(img); glow(arr, x, y, 60 + 40 * k, AMBER, 0.45); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=AMBER + (235,))
    shadow_text(d, (W / 2, 300), 'SOUTH AMERICA' if s < 120 else 'NAZCA, PERU',
                fit_font(d, 'SOUTH AMERICA', 960, 120), WHITE)
    shadow_text(d, (W / 2, 420), '~2,000 YEARS OLD', F_MED, AMBER, ramp(t, 3.0, 3.3))
    shadow_text(d, (W / 2, 1030), 'MADE ~500 BC – AD 500 · UNESCO', F_SMALL, CYAN, ramp(t, 3.6, 3.9))
    top_label(img, 'SOUTHERN PERU')
    return img

CAPS2 = [(0, 5.0, 'These are the Nazca Lines, made about 2,000 years ago.', ['Nazca', '2,000'])]


# ---------- S3: counts ----------
def s3(t):
    img, ts = view(lerp(900, 1000, t / 5.5), 1600, 1.05, dim=0.45)
    d = ImageDraw.Draw(img, 'RGBA')
    n1 = int(800 * ease(ramp(t, 0.2, 2.0)))
    shadow_text(d, (W / 2, 360), f'{n1}+', fit_font(d, '800+', 900, 230), AMBER)
    shadow_text(d, (W / 2, 500), 'STRAIGHT LINES', F_MED, WHITE, ramp(t, 0.2, 0.5))
    a = ramp(t, 2.3, 2.6)
    n2 = int(300 * ease(ramp(t, 2.3, 3.6)))
    shadow_text(d, (W / 2, 680), f'{n2}+', fit_font(d, '300+', 900, 200), CYAN, a)
    shadow_text(d, (W / 2, 800), 'GEOMETRIC SHAPES', F_MED, WHITE, a)
    # triangle, trapezoid, spiral icons
    for i in range(3):
        ai = ramp(t, 3.4 + i * 0.4, 3.7 + i * 0.4)
        if ai <= 0:
            continue
        cx, cy = 240 + i * 300, 1000
        col = AMBER + (int(255 * ai),)
        if i == 0:
            d.polygon([(cx, cy - 80), (cx - 80, cy + 60), (cx + 80, cy + 60)], outline=col, width=8)
        elif i == 1:
            d.polygon([(cx - 40, cy - 70), (cx + 40, cy - 70), (cx + 95, cy + 60), (cx - 95, cy + 60)], outline=col, width=8)
        else:
            pts = [(cx + (6 + 70 * j / 120) * math.cos(j / 120 * 5 * math.pi + t * 2), cy + (6 + 70 * j / 120) * math.sin(j / 120 * 5 * math.pi + t * 2)) for j in range(121)]
            d.line(pts, fill=col, width=7)
    top_label(img, 'ON THE NAZCA PAMPA')
    return img

CAPS3 = [(0, 5.5, 'Over 800 straight lines, and over 300 geometric shapes.', ['800', '300'])]


# ---------- S4: how they were made ----------
_STONES = None
def stones():
    global _STONES
    if _STONES is None:
        rng = np.random.default_rng(4)
        _STONES = [(rng.uniform(-20, W + 20), rng.uniform(240, 1120), rng.uniform(9, 20), rng.uniform(0, 6.28), rng.uniform(0.75, 1.1)) for _ in range(900)]
    return _STONES


def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 240, W, 1120], fill=PALE)
    k = ease(ramp(t, 0.8, 3.6))
    half = 150 * k
    for x, y, r, ang, sh in stones():
        if abs(x - 540) < 160:
            side = -1 if x < 540 else 1
            tx = 540 + side * (175 + (160 - abs(x - 540)) * 0.25)
            if abs(x - 540) < half + 10:
                x = lerp(x, tx, k)
        col = tuple(int(c * sh) for c in DARK)
        pts = [(x + r * math.cos(ang + j * 1.25) * (1 + 0.25 * math.sin(j * 3)), y + r * math.sin(ang + j * 1.25) * 0.8) for j in range(5)]
        d.polygon(pts, fill=col)
    a = ramp(t, 0.2, 0.5)
    d.rounded_rectangle([90, 280, W - 90, 520], radius=26, fill=(0, 0, 0, int(150 * a)))
    shadow_text(d, (W / 2, 350), 'MOVE THE DARK STONES', fit_font(d, 'MOVE THE DARK STONES', 860, 90), WHITE, a)
    shadow_text(d, (W / 2, 455), 'PALE GROUND BELOW', F_MED, AMBER, ramp(t, 2.6, 2.9))
    top_label(img, 'HOW THEY WERE MADE')
    return img

CAPS4 = [(0, 6.0, 'They were made by moving dark stones aside, exposing paler ground.', ['dark', 'paler'])]


# ---------- S5: no rain ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    hz = 640
    for y in range(240, hz):
        q = (y - 240) / (hz - 240)
        d.line([0, y, W, y], fill=(int(lerp(40, 230, q)), int(lerp(80, 170, q)), int(lerp(140, 120, q))))
    arr = to_arr(img); glow(arr, 820, 360, 150, (255, 220, 150), 0.8); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([770, 310, 870, 410], fill=(255, 236, 190))
    d.rectangle([0, hz, W, 1120], fill=DARK)
    for i in range(14):
        y = hz + (1120 - hz) * (i / 14) ** 1.8
        d.line([0, y, W, y], fill=(130, 86, 60, 90), width=2)
    # a straight line running to the horizon in perspective
    sh = 0.5 + 0.5 * math.sin(t * 3)
    d.polygon([(500, 1120), (580, 1120), (543, hz), (537, hz)], fill=PALE)
    d.polygon([(0, hz), (W, hz), (W, hz - 18), (700, hz - 40), (420, hz - 22), (0, hz - 30)], fill=(90, 60, 50))
    # rain drop, crossed out
    a = ramp(t, 1.4, 1.7)
    if a > 0:
        cx, cy = 270, 400
        d.ellipse([cx - 55, cy - 20, cx + 55, cy + 90], fill=CYAN + (int(230 * a),))
        d.polygon([(cx - 48, cy + 10), (cx + 48, cy + 10), (cx, cy - 90)], fill=CYAN + (int(230 * a),))
        b = ramp(t, 2.0, 2.2)
        d.line([cx - 95, cy - 95, cx + 95, cy + 125], fill=(255, 80, 70, int(255 * b)), width=16)
    shadow_text(d, (W / 2, 790), 'ALMOST NO RAIN', fit_font(d, 'ALMOST NO RAIN', 960, 130), WHITE, ramp(t, 0.2, 0.5))
    shadow_text(d, (W / 2, 920), 'AMONG THE DRIEST PLACES ON EARTH', F_LABEL, AMBER, ramp(t, 2.6, 2.9))
    top_label(img, 'WHY THEY SURVIVED')
    return img

CAPS5 = [(0, 5.0, 'Almost no rain falls here, so the lines have survived for centuries.', ['rain', 'survived'])]


# ---------- S6: seen from the air ----------
def plane(d, x, y, sc, col):
    p = lambda pts: [(x + a * sc, y + b * sc) for a, b in pts]
    d.polygon(p([(-8, -70), (8, -70), (10, 60), (-10, 60)]), fill=col)
    d.polygon(p([(-95, -5), (95, -5), (95, 12), (-95, 12)]), fill=col)
    d.polygon(p([(-35, 48), (35, 48), (35, 60), (-35, 60)]), fill=col)
    d.ellipse(p([(-10, -80), (10, -60)]), fill=col)


def s6(t):
    img, ts = view(lerp(1250, 1100, t / 4.5), lerp(1700, 1450, t / 4.5), 1.2, dim=0.9)
    d = ImageDraw.Draw(img, 'RGBA')
    q = ramp(t, 0.0, 4.5)
    px, py = lerp(1180, -150, q), lerp(1050, 250, q)
    plane(d, px + 90, py + 120, 1.0, (0, 0, 0, 90))  # shadow on the ground
    plane(d, px, py, 1.25, (225, 230, 238, 255))
    shadow_text(d, (W / 2, 330), 'SEEN FROM THE AIR', fit_font(d, 'SEEN FROM THE AIR', 960, 110), WHITE, ramp(t, 0.2, 0.5))
    shadow_text(d, (W / 2, 450), '1930s', F_HUGE, AMBER, ramp(t, 1.8, 2.1))
    top_label(img, 'MADE FAMOUS BY PILOTS')
    return img

CAPS6 = [(0, 4.5, 'Pilots flying over in the 1930s made them world famous.', ['Pilots', '1930s'])]


# ---------- S7: theories ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 300), 'WHY BUILD THEM?', fit_font(d, 'WHY BUILD THEM?', 960, 130), WHITE)
    rows = [(500, 'A STAR CALENDAR?', AMBER), (730, 'A RITUAL FOR RAIN?', CYAN), (960, 'PATHS TO WALK?', PALE)]
    for i, (y, lab, col) in enumerate(rows):
        a = ramp(t, 0.6 + i * 1.6, 0.9 + i * 1.6)
        if a <= 0:
            continue
        sl = (1 - a) * 200
        d.rounded_rectangle([60 + sl, y - 90, W - 60 + sl, y + 90], radius=24, fill=(20, 30, 48, int(235 * a)), outline=col + (int(200 * a),), width=4)
        ix = 190 + sl
        if i == 0:
            for j, (dx, dy) in enumerate(((-40, -30), (10, -50), (45, -10), (-10, 20), (35, 40))):
                r = 7 + 3 * math.sin(t * 6 + j)
                d.ellipse([ix + dx - r, y + dy - r, ix + dx + r, y + dy + r], fill=WHITE + (int(255 * a),))
            d.line([ix - 45, y - 30, ix + 10, y - 50, ix + 45, y - 10], fill=AMBER + (int(160 * a),), width=3)
        elif i == 1:
            d.ellipse([ix - 40, y - 15, ix + 40, y + 65], fill=CYAN + (int(255 * a),))
            d.polygon([(ix - 35, y + 5), (ix + 35, y + 5), (ix, y - 70)], fill=CYAN + (int(255 * a),))
        else:
            for j in range(7):
                qx = ix - 60 + j * 20
                qy = y + 40 * math.sin(j * 0.9 + t * 2)
                d.ellipse([qx - 7, qy - 7, qx + 7, qy + 7], fill=PALE + (int(255 * a),))
        shadow_text(d, (640 + sl, y), lab, fit_font(d, lab, 700, 64), col, a)
    top_label(img, 'THE THEORIES')
    return img

CAPS7 = [(0, 6.0, 'A star calendar, a ritual for rain, or paths to walk?', ['star', 'rain,', 'walk?'])]


# ---------- S8: the 2024 AI survey ----------
_BOX = None
def boxes():
    global _BOX
    if _BOX is None:
        rng = np.random.default_rng(8)
        _BOX = [(rng.uniform(80, W - 140), rng.uniform(560, 1060), rng.uniform(0, 1)) for _ in range(40)]
    return _BOX


def s8(t):
    img, ts = view(600, lerp(2300, 2150, t / 6), 1.6, dim=0.7, kind='plain')
    d = ImageDraw.Draw(img, 'RGBA')
    sy = 520 + ((t * 300) % 600)
    for x in range(0, W, 90):
        d.line([x, 520, x, 1120], fill=CYAN + (40,), width=2)
    for y in range(520, 1121, 90):
        d.line([0, y, W, y], fill=CYAN + (40,), width=2)
    d.line([0, sy, W, sy], fill=CYAN + (200,), width=5)
    k = ramp(t, 0.6, 4.2)
    for x, y, r in boxes():
        if r < k:
            d.rectangle([x, y, x + 60, y + 60], outline=AMBER + (230,), width=5)
            d.text((x + 30, y + 30), '?', font=F_SMALL, fill=AMBER + (230,), anchor='mm')
    n = int(303 * ease(ramp(t, 0.6, 4.2)))
    shadow_text(d, (W / 2, 290), f'{n}', fit_font(d, '303', 900, 200), AMBER)
    shadow_text(d, (W / 2, 410), 'NEW FIGURES FOUND', F_MED, WHITE, ramp(t, 0.3, 0.6))
    shadow_text(d, (W / 2, 490), 'IN 6 MONTHS · AI + FIELD WORK', F_LABEL, CYAN, ramp(t, 2.4, 2.7))
    top_label(img, '2024 STUDY · PNAS')
    return img

CAPS8 = [(0, 6.0, 'A 2024 study used AI to find 303 new figures in just six months.', ['AI', '303'])]


# ---------- S9: beside the footpaths ----------
def s9(t):
    img, ts = view(1100, lerp(600, 500, t / 6), 1.8, dim=0.75, kind='plain')
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.3, 2.3))
    pts = [(x, 820 + 110 * math.sin(x / 210)) for x in range(-20, int(lerp(-20, W + 40, k)), 12)]
    for x, y in pts[::2]:
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=PALE + (235,))
    for i, x in enumerate((180, 470, 760, 980)):
        a = ramp(t, 2.0 + i * 0.35, 2.3 + i * 0.35)
        if a <= 0:
            continue
        y = 820 + 110 * math.sin(x / 210)
        side = -1 if i % 2 == 0 else 1
        by = y + side * 120
        d.line([x, y, x, by], fill=CYAN + (int(150 * a),), width=3)
        d.rectangle([x - 34, by - 34, x + 34, by + 34], outline=AMBER + (int(240 * a),), width=5)
    shadow_text(d, (W / 2, 300), 'BESIDE OLD FOOTPATHS', fit_font(d, 'BESIDE OLD FOOTPATHS', 960, 110), WHITE, ramp(t, 0.2, 0.5))
    shadow_text(d, (W / 2, 420), '~43 M FROM THE TRAIL', F_MED, AMBER, ramp(t, 3.4, 3.7))
    shadow_text(d, (W / 2, 1060), 'SMALL FIGURES, SEEN FROM THE GROUND', F_SMALL, CYAN, ramp(t, 3.8, 4.1))
    top_label(img, 'THE TWIST')
    return img

CAPS9 = [(0, 6.0, 'The smaller ones sit beside ancient footpaths, easy to see while walking.', ['footpaths,', 'walking.'])]


# ---------- S10: loop ----------
def s10(t):
    z = lerp(1.35, 1.1, ease(ramp(t, 0, 10)))
    img, ts = view(900, 1880, z, dim=0.8 + 0.1 * math.sin(t * 1.5))
    d = trap_glow(img, ts, t, 0.8)
    a1 = ramp(t, 0.2, 0.5) * (1 - ramp(t, 3.6, 3.9))
    a2 = ramp(t, 3.9, 4.2)
    d.rounded_rectangle([60, 240, W - 60, 500], radius=30, fill=(0, 0, 0, int(140 * max(a1, a2))))
    shadow_text(d, (W / 2, 330), 'THE GIANT LINES', fit_font(d, 'THE GIANT LINES', 940, 120), WHITE, a1)
    shadow_text(d, (W / 2, 440), 'MADE FOR THE SKY?', F_MED, AMBER, a1)
    shadow_text(d, (W / 2, 330), 'STAR CALENDAR', fit_font(d, 'STAR CALENDAR', 940, 120), WHITE, a2)
    shadow_text(d, (W / 2, 440), 'OR SACRED PATH?', F_MED, AMBER, a2)
    top_label(img, 'NAZCA LINES · PERU')
    return img

CAPS10 = [(0, 10.0, 'So were the giant lines really made for the sky?', ['giant', 'sky?'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 5.0, CAPS2),
    ('s03', s3, 5.5, CAPS3),
    ('s04', s4, 6.0, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 4.5, CAPS6),
    ('s07', s7, 6.0, CAPS7),
    ('s08', s8, 6.0, CAPS8),
    ('s09', s9, 6.0, CAPS9),
    ('s10', s10, 10.0, CAPS10),
]

OUTRO = 'Star calendar, or sacred path? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'These are the Nazca Lines, made about 2,000 years ago.': 'These are the Nazca Lines, made about two thousand years ago.',
    'Over 800 straight lines, and over 300 geometric shapes.': 'Over eight hundred straight lines, and over three hundred geometric shapes.',
    'Pilots flying over in the 1930s made them world famous.': 'Pilots flying over in the nineteen thirties made them world famous.',
    'A 2024 study used AI to find 303 new figures in just six months.': 'A twenty twenty-four study used A.I. to find three hundred and three new figures in just six months.',
}


def SFX(tr, G):
    tr.wind([(0, 0.4), (G('s02', 0), 0.3), (G('s04', 0), 0.25), (G('s05', 0), 0.55), (G('s06', 0), 0.35),
             (G('s07', 0), 0.25), (G('s09', 0), 0.4), (G('s10', 0), 0.45), (G('s10', 9.5), 0.3), (G('s10', 10.0), 0.0)])
    tr.boom(G('s01', 0.0), 0.4)
    tr.boom(G('s01', 2.4), 0.45)
    tr.whoosh(G('s02', 0.0), G('s02', 3.0), 0.2, 200, 1500)
    tr.boom(G('s03', 0.2), 0.3)
    tr.boom(G('s03', 2.3), 0.3)
    tr.crackle(G('s04', 0.8), G('s04', 3.6), 0.12)
    tr.rumble(G('s04', 0.8), G('s04', 3.6), 0.1)
    tr.whoosh(G('s05', 1.9), G('s05', 2.3), 0.12, 400, 1800)
    tr.rumble(G('s06', 0.0), G('s06', 4.5), 0.3)
    tr.whoosh(G('s06', 0.5), G('s06', 4.2), 0.25, 300, 1200)
    tr.whoosh(G('s07', 0.6), G('s07', 1.0), 0.12, 300, 1600)
    tr.whoosh(G('s07', 2.2), G('s07', 2.6), 0.12, 300, 1600)
    tr.whoosh(G('s07', 3.8), G('s07', 4.2), 0.12, 300, 1600)
    tr.whoosh(G('s08', 0.0), G('s08', 2.0), 0.1, 1200, 400)
    tr.boom(G('s08', 4.2), 0.3)
    tr.boom(G('s09', 3.4), 0.25)
    tr.rumble(G('s10', 0.0), G('s10', 10.0), 0.1)
