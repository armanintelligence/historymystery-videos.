"""Episode: The Bloop (1997). Visuals: ocean cross-sections, hydrophones, maps, a spectrogram,
bar chart, text cards, icebergs. No living beings are drawn: no whales, squid or people."""
import math, os, pickle, numpy as np
from PIL import Image, ImageDraw
from lib import *

HERE_EP = os.path.dirname(os.path.abspath(__file__))
ANT = pickle.load(open(os.path.join(HERE_EP, 'antarctica.pkl'), 'rb'))
SOUTH = [p for p in GEO['i']['land'] if p[:, 1].min() < -30]
RED = (255, 90, 70)

# ---------- shared drawing helpers ----------
SURF = 330          # sea surface y in cross-sections
FLOOR = 1120        # sea floor y

def ocean_section(t, d, surf=SURF):
    """Sky strip, water gradient and sea floor, drawn on an RGB image's Draw."""
    for i in range(0, surf, 6):
        k = i / surf
        d.rectangle([0, i, W, i + 6], fill=(int(6 + 8 * k), int(9 + 14 * k), int(18 + 26 * k)))
    for i in range(surf, H, 8):
        k = (i - surf) / (H - surf)
        d.rectangle([0, i, W, i + 8], fill=(int(10 - 6 * k), int(40 - 30 * k), int(70 - 52 * k)))
    pts = [(x, surf + 6 * math.sin(x / 70 + t * 1.6)) for x in range(0, W + 20, 20)]
    d.line(pts, fill=(90, 150, 190), width=4)
    floor = [(x, FLOOR + 30 * math.sin(x / 160) + 18 * math.sin(x / 47 + 1)) for x in range(0, W + 20, 20)]
    d.polygon(floor + [(W, H), (0, H)], fill=(26, 24, 30))

def hydrophone(d, x, y, a=1.0, lit=0.0):
    """A moored hydrophone: anchor, cable, float and sensor (an object)."""
    al = int(255 * a)
    d.line([x, FLOOR + 10, x, y], fill=(150, 160, 175, al), width=3)
    d.rectangle([x - 18, FLOOR, x + 18, FLOOR + 20], fill=(90, 90, 100, al))
    d.ellipse([x - 22, y - 60, x + 22, y - 16], fill=(230, 120, 40, al))
    col = tuple(int(lerp(c1, c2, lit)) for c1, c2 in zip((140, 150, 165), CYAN))
    d.rounded_rectangle([x - 12, y - 14, x + 12, y + 40], radius=8, fill=col + (al,))

def rings(d, x, y, t, t0, speed=520, n=4, gap=0.3, life=2.4, col=AMBER, width=6):
    for i in range(n):
        tt = t - t0 - i * gap
        if tt > 0 and tt < life:
            r = 20 + tt * speed
            a = max(0.0, 1 - tt / life)
            d.ellipse([x - r, y - r, x + r, y + r], outline=col + (int(230 * a),), width=width)

PC, PR, PL0 = (560, 800), 900, -100

def polar(lon, lat):
    lo = np.radians(np.asarray(lon) - PL0)
    r = PR * np.cos(np.radians(lat))
    return PC[0] + r * np.sin(lo), PC[1] - r * np.cos(lo)

def polar_map():
    img = Image.new('RGB', (W, H), WATER)
    d = ImageDraw.Draw(img)
    for la in (-60, -70, -80):
        r = PR * math.cos(math.radians(la))
        d.ellipse([PC[0] - r, PC[1] - r, PC[0] + r, PC[1] + r], outline=(22, 34, 52), width=2)
    for p in ANT + SOUTH:
        x, y = polar(p[:, 0], p[:, 1])
        pts = list(zip(x.tolist(), y.tolist()))
        if len(pts) > 2:
            d.polygon(pts, fill=(52, 62, 80), outline=(110, 128, 150))
    arr = to_arr(img)
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    fade = np.clip((yy - 1160) / 120, 0, 1)
    arr = arr * (1 - fade) + np.array(BG, np.float32) * fade
    return to_img(arr)

POLAR_BASE = None

def polar_base():
    global POLAR_BASE
    if POLAR_BASE is None:
        POLAR_BASE = polar_map()
    return POLAR_BASE.copy()

# ---------- S1: hook ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    ocean_section(t, d)
    HX, HY = 700, 720
    lit = math.exp(-max(t - 2.6, 0) * 1.5) if t >= 2.6 else 0.0
    hydrophone(d, HX, HY, 1.0, lit)
    # a huge sound wave rolling in from far away (left)
    for i in range(5):
        tt = t - 1.0 - i * 0.28
        if tt > 0:
            r = 200 + tt * 520
            a = max(0.0, 1 - tt / 4.5)
            d.arc([-700 - r, HY - r, -700 + r, HY + r], -60, 60, fill=AMBER + (int(220 * a),), width=7)
    if lit > 0:
        arr = to_arr(img)
        glow(arr, HX, HY + 12, 70, CYAN, 0.9 * lit)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.3, 0.8)
    text_c(d, (W / 2, 520), '1997', F_HUGE, WHITE + (int(255 * a),))
    a2 = ramp(t, 3.2, 3.6)
    if a2 > 0:
        d.rounded_rectangle([200, 900, 880, 1010], radius=18, outline=RED + (int(255 * a2),), width=6)
        text_c(d, (W / 2, 955), 'UNEXPLAINED', F_MED, RED + (int(255 * a2),))
    top_label(img, 'PACIFIC OCEAN · 1997', ramp(t, 0.1, 0.5))
    return img

CAPS1 = [(0.0, 6.5, 'In 1997, underwater microphones in the Pacific recorded a sound so loud that nobody could explain it.',
          ['1997,', 'underwater', 'microphones', 'loud', 'explain'])]

# ---------- S2: NOAA listening for volcanoes ----------
CAM_P = Cam(-105, -15, 11)
PHONES = [(-110, 8), (-95, 8), (-125, 0), (-105, 0), (-110, -8), (-95, -8)]
VENTS = [(-104, 10), (-104.5, 2), (-108, -8), (-111, -16), (-113, -26), (-112, -36)]

def pacific(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM_P)
    return img

PAC_BASE = None

def pac_base():
    global PAC_BASE
    if PAC_BASE is None:
        PAC_BASE = pacific(0)
    return PAC_BASE.copy()

def s2(t):
    img = pac_base()
    d = ImageDraw.Draw(img, 'RGBA')
    d.text(CAM_P.xy(-135, -25), 'PACIFIC OCEAN', font=F_LABEL, fill=(90, 120, 160), anchor='mm')
    d.text(CAM_P.xy(-62, -12), 'SOUTH\nAMERICA', font=F_SMALL, fill=(120, 135, 160), anchor='mm', align='center')
    for i, (lo, la) in enumerate(PHONES):
        a = ramp(t, 0.3 + i * 0.15, 0.6 + i * 0.15)
        if a <= 0:
            continue
        x, y = CAM_P.xy(lo, la)
        ph = ((t + i * 0.37) % 1.6) / 1.6
        r = 14 + 46 * ph
        d.ellipse([x - r, y - r, x + r, y + r], outline=CYAN + (int(180 * a * (1 - ph)),), width=3)
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=CYAN + (int(255 * a),))
    a = ramp(t, 1.4, 1.8)
    if a > 0:
        x, y = CAM_P.xy(-110, 8)
        d.text((x, y - 40), 'NOAA HYDROPHONES', font=F_LABEL, fill=CYAN + (int(255 * a),), anchor='ms')
    a2 = ramp(t, 3.0, 3.4)
    for i, (lo, la) in enumerate(VENTS):
        x, y = CAM_P.xy(lo, la)
        aa = ramp(t, 3.0 + i * 0.12, 3.3 + i * 0.12)
        if aa > 0:
            d.polygon([(x - 16, y + 12), (x + 16, y + 12), (x, y - 16)], fill=AMBER + (int(255 * aa),))
    if a2 > 0:
        x, y = CAM_P.xy(-112, -40)
        d.text((x, y + 20), 'UNDERWATER VOLCANOES', font=F_LABEL, fill=AMBER + (int(255 * a2),), anchor='mt')
    top_label(img, 'LISTENING TO THE OCEAN')
    return img

CAPS2 = [(0.0, 3.0, 'Scientists at NOAA were listening for underwater volcanoes.', ['NOAA', 'volcanoes.'])]

# ---------- S3: spectrogram + x16 ----------
SPX0, SPY0, SPW, SPH = 110, 330, 860, 470
rng3 = np.random.default_rng(5)
_noise = rng3.random((SPH // 5, SPW // 5)).astype(np.float32)
_xx = np.linspace(0, 1, SPW // 5)[None, :]
_yy = np.linspace(1, 0, SPH // 5)[:, None]        # 0 = low freq at bottom
_fc = 0.16 + 0.42 * _xx ** 1.3                   # frequency rising over time
_band = np.exp(-((_yy - _fc) / 0.06) ** 2) * (0.35 + 0.65 * np.sin(np.pi * np.clip(_xx * 1.05, 0, 1)) ** 0.5)
SPEC = np.clip(0.18 * _noise + 1.1 * _band, 0, 1)

def spec_img(reveal):
    v = SPEC.copy()
    v[:, int(reveal * v.shape[1]):] = 0
    rgb = np.stack([30 + 225 * v, 20 + 130 * v ** 1.2, 40 + 20 * v], -1)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((SPW, SPH), Image.BILINEAR)
    return im

def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sq = ease(ramp(t, 3.4, 4.6))           # squash x16
    w = int(lerp(SPW, SPW / 4.5, sq))
    im = spec_img(ramp(t, 0.3, 3.2)).resize((max(w, 2), SPH), Image.BILINEAR)
    x0 = int(W / 2 - w / 2)
    img.paste(im, (x0, SPY0))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([x0, SPY0, x0 + w, SPY0 + SPH], outline=GREY, width=2)
    a = 1 - ramp(t, 3.4, 3.8)
    if a > 0:
        d.text((SPX0, SPY0 + SPH + 20), 'TIME →  about 1 minute', font=F_SMALL, fill=GREY + (int(255 * a),))
        d.text((SPX0, SPY0 - 16), 'PITCH ↑  very low', font=F_SMALL, fill=GREY + (int(255 * a),), anchor='ls')
    a2 = ramp(t, 4.4, 4.7)
    if a2 > 0:
        text_c(d, (W / 2 + 290, SPY0 + SPH / 2), '×16', F_HUGE, CYAN + (int(255 * a2),))
        text_c(d, (W / 2 - 300, SPY0 + SPH / 2), 'SPED\nUP', F_MED, CYAN + (int(255 * a2),))
    a3 = ramp(t, 4.9, 5.2)
    if a3 > 0:
        s = 1 + 0.08 * math.exp(-(t - 4.9) * 4)
        text_c(d, (W / 2, 1030), '“BLOOP”', font(('InterDisplay-Black.otf'), int(150 * s)), AMBER + (int(255 * a3),))
    top_label(img, 'THE RECORDING')
    return img

CAPS3 = [(0.0, 3.4, 'Instead, they caught a deep, ultra-low sound that lasted about a minute.', ['ultra-low', 'minute.']),
         (3.4, 6.5, 'Sped up sixteen times, it sounded like a giant bloop.', ['sixteen', 'bloop.'])]

# ---------- S4: heard 5,000 km away ----------
SRC = (-100, -52)

def s4(t):
    img = pac_base()
    d = ImageDraw.Draw(img, 'RGBA')
    sx, sy = CAM_P.xy(*SRC)
    rings(d, sx, sy, t, 0.2, speed=330, n=5, gap=0.45, life=3.2)
    d.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=AMBER)
    d.text((sx + 30, sy), '?', font=F_MED, fill=AMBER, anchor='lm')
    for i, (lo, la) in enumerate(PHONES):
        x, y = CAM_P.xy(lo, la)
        dist = math.hypot(x - sx, y - sy)
        hit = 0.2 + (dist - 20) / 330
        lit = 1.0 if t > hit else 0.0
        r = 10 + 8 * lit
        d.ellipse([x - r, y - r, x + r, y + r], fill=(CYAN if lit else GREY) + (255,))
    # distance line to the nearest sensor
    k = ease(ramp(t, 2.6, 3.6))
    tx, ty = CAM_P.xy(-105, 0)
    if k > 0:
        ex, ey = lerp(sx, tx, k), lerp(sy, ty, k)
        d.line([sx, sy, ex, ey], fill=WHITE, width=4)
    a = ramp(t, 3.5, 3.9)
    if a > 0:
        mx, my = (sx + tx) / 2, (sy + ty) / 2
        d.rounded_rectangle([mx - 330, my - 50, mx - 20, my + 50], radius=16, fill=(0, 0, 0, int(190 * a)))
        d.text((mx - 175, my), 'OVER 5,000 km', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='mm')
    top_label(img, 'HEARD ACROSS THE OCEAN')
    return img

CAPS4 = [(0.0, 5.0, 'Sensors more than five thousand kilometres away picked it up.', ['five', 'thousand', 'kilometres'])]

# ---------- S5: louder than a blue whale (bar chart, no animal drawn) ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    base = 1110
    d.line([120, base, 960, base], fill=GREY, width=3)
    k1 = ease(ramp(t, 0.3, 1.3)); k2 = ease(ramp(t, 1.6, 3.2))
    h1, h2 = 260 * k1, 780 * k2
    d.rectangle([200, base - h1, 450, base], fill=CYAN)
    d.rectangle([630, base - h2, 880, base], fill=AMBER)
    a1 = ramp(t, 0.8, 1.2)
    text_c(d, (325, base - h1 - 70), 'BLUE WHALE', F_LABEL, CYAN + (int(255 * a1),))
    text_c(d, (325, base - h1 - 30), 'call', F_SMALL, GREY + (int(255 * a1),))
    a2 = ramp(t, 2.6, 3.0)
    text_c(d, (755, base - h2 - 40), 'THE BLOOP', F_LABEL, AMBER + (int(255 * a2),))
    if t > 3.2:
        arr = to_arr(img)
        glow(arr, 755, base - h2, 120, (255, 150, 60), 0.35 * (0.7 + 0.3 * math.sin(t * 4)))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    top_label(img, 'HOW LOUD?')
    return img

CAPS5 = [(0.0, 5.0, 'It was far louder than the call of a blue whale.', ['louder', 'blue', 'whale.'])]

# ---------- S6: the theories (text only) ----------
rng6 = np.random.default_rng(9)
SNOW = rng6.uniform(0, 1, (160, 3))

def deep_bg(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    for i in range(0, H, 8):
        k = i / H
        d.rectangle([0, i, W, i + 8], fill=(int(6 - 3 * k), int(22 - 14 * k), int(44 - 28 * k)))
    for x, y, r in SNOW:
        yy = (y * H + t * 30 * (0.5 + r)) % H
        rr = 1 + 2 * r
        c = int(90 + 60 * r)
        d.ellipse([x * W - rr, yy - rr, x * W + rr, yy + rr], fill=(c, c + 10, c + 25))
    return img

def s6(t):
    img = deep_bg(t)
    d = ImageDraw.Draw(img, 'RGBA')
    cards = [('SECRET MILITARY TEST?', 0.3, 400), ('A GIANT SQUID?', 2.2, 640), ('A CREATURE UNKNOWN TO SCIENCE?', 4.0, 880)]
    for txt, t0, y in cards:
        a = ramp(t, t0, t0 + 0.4)
        if a <= 0:
            continue
        off = (1 - ease(a)) * 60
        f = F_MED if d.textlength(txt, font=F_MED) < 900 else F_LABEL
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([W / 2 - tw / 2 - 40, y - 60 + off, W / 2 + tw / 2 + 40, y + 60 + off], radius=20,
                            fill=(10, 16, 30, int(220 * a)), outline=AMBER + (int(255 * a),), width=4)
        text_c(d, (W / 2, y + off), txt, f, WHITE + (int(255 * a),))
    top_label(img, 'THE THEORIES')
    return img

CAPS6 = [(0.0, 2.0, 'People wondered.', ['wondered.']),
         (2.0, 4.0, 'A secret military test? A giant squid?', ['military', 'giant', 'squid?']),
         (4.0, 6.5, 'A creature unknown to science?', ['unknown'])]

# ---------- S7: hydrophones near Antarctica ----------
SCOTIA = [(-45, -58), (-38, -56), (-50, -60.5)]
EVENTS = [(-80, -71), (-120, -73.5), (-62, -64.5), (-150, -76.5), (-95, -72)]

def s7(t):
    img = polar_base()
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = polar(-25, -80)
    d.text(polar(30, -78), 'ANTARCTICA', font=F_LABEL, fill=(150, 165, 190), anchor='mm')
    d.text(polar(-62, -49), 'SOUTH\nAMERICA', font=F_SMALL, fill=(130, 145, 170), anchor='mm', align='center')
    for i, (lo, la) in enumerate(SCOTIA):
        a = ramp(t, 0.4 + i * 0.2, 0.7 + i * 0.2)
        if a > 0:
            px, py = polar(lo, la)
            d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=CYAN + (int(255 * a),))
    a = ramp(t, 1.2, 1.6)
    if a > 0:
        px, py = polar(-44, -58)
        d.text((px - 10, py + 30), 'NOAA\nHYDROPHONES', font=F_SMALL, fill=CYAN + (int(255 * a),), anchor='ma', align='center')
    for i, (lo, la) in enumerate(EVENTS):
        t0 = 3.0 + i * 0.7
        px, py = polar(lo, la)
        rings(d, px, py, t, t0, speed=200, n=2, gap=0.25, life=1.6, width=4)
        if t > t0:
            d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=AMBER)
    top_label(img, 'YEARS LATER · ANTARCTICA')
    return img

CAPS7 = [(0.0, 3.0, 'Years later, NOAA placed hydrophones closer to Antarctica,', ['Antarctica,']),
         (3.0, 6.5, 'and heard sounds just like it, again and again.', ['again'])]

# ---------- S8: the iceberg cracks ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    surf = 560
    for i in range(0, surf, 6):
        k = i / surf
        d.rectangle([0, i, W, i + 6], fill=(int(10 + 14 * k), int(14 + 24 * k), int(26 + 40 * k)))
    for i in range(surf, H, 8):
        k = (i - surf) / (H - surf)
        d.rectangle([0, i, W, i + 8], fill=(int(12 - 8 * k), int(48 - 36 * k), int(80 - 60 * k)))
    ice, ice_dk, ice_uw = (226, 238, 246), (170, 196, 214), (120, 170, 200, 150)
    # main shelf (glacier front) on the left, underwater part
    d.polygon([(0, surf), (700, surf), (660, 1060), (0, 1100)], fill=ice_uw)
    d.polygon([(0, 330), (560, 330), (600, 400), (700, surf), (0, surf)], fill=ice)
    d.polygon([(560, 330), (600, 400), (700, surf), (640, surf)], fill=ice_dk)
    # the block that breaks off
    k = ease(ramp(t, 2.6, 5.5))
    ang = -k * 0.55
    cx, cy = 820, surf + 40
    blk = [(700, surf - 0), (640, 330), (760, 300), (900, 340), (930, surf), (900, 900), (720, 960)]
    def rot(p):
        dx, dy = p[0] - cx, p[1] - cy
        c, s = math.cos(ang), math.sin(ang)
        return (cx + dx * c - dy * s + 140 * k, cy + dx * s + dy * c + 80 * k)
    pts = [rot(p) for p in blk]
    d.polygon(pts, fill=ice)
    d.polygon([rot(p) for p in [(700, surf), (930, surf), (900, 900), (720, 960)]], fill=ice_uw)
    # crack line growing before it breaks
    c = ramp(t, 0.6, 2.6)
    if c > 0 and k < 0.05:
        crack = [(650, 330), (668, 380), (655, 430), (684, 480), (676, 530), (700, surf)]
        n = max(2, int(c * len(crack)))
        d.line(crack[:n], fill=(40, 60, 80), width=6)
    # sound radiating through the water
    rings(d, 700, surf + 180, t, 2.6, speed=380, n=5, gap=0.35, life=2.6)
    # water line redrawn on top
    pts = [(x, surf + 7 * math.sin(x / 60 + t * 2 + 3 * k)) for x in range(0, W + 20, 20)]
    d.line(pts, fill=(130, 180, 210, 200), width=4)
    a = ramp(t, 4.0, 4.4)
    if a > 0:
        d.rounded_rectangle([250, 1010, 830, 1100], radius=18, fill=(0, 0, 0, int(170 * a)))
        text_c(d, (W / 2, 1055), 'ICEQUAKE', F_MED, AMBER + (int(255 * a),))
    top_label(img, 'THE ANSWER')
    return img

CAPS8 = [(0.0, 3.5, 'The source was ice: an iceberg cracking and breaking away from an Antarctic glacier.', ['ice:', 'cracking', 'breaking']),
         (3.5, 6.5, 'Scientists call it an icequake.', ['icequake.'])]

# ---------- S9: where it came from ----------
def s9(t):
    img = polar_base()
    d = ImageDraw.Draw(img, 'RGBA')
    d.text(polar(30, -78), 'ANTARCTICA', font=F_LABEL, fill=(150, 165, 190), anchor='mm')
    # arc of the likely source region along the coast
    k = ease(ramp(t, 0.5, 2.8))
    lons = np.linspace(-58, -190, 120)
    lats = np.interp(lons, [-190, -175, -150, -120, -95, -75, -62, -58], [-71.3, -72, -74, -72, -70, -68, -64, -63])
    n = max(2, int(k * len(lons)))
    x, y = polar(lons[:n], lats[:n])
    d.line(list(zip(x.tolist(), y.tolist())), fill=AMBER + (220,), width=14, joint='curve')
    a1 = ramp(t, 0.4, 0.8)
    bx, by = polar(-58, -63)
    d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=WHITE + (int(255 * a1),))
    d.text((bx + 10, by - 34), 'BRANSFIELD STRAIT', font=F_SMALL, fill=WHITE + (int(255 * a1),), anchor='ms')
    a2 = ramp(t, 2.6, 3.0)
    rx, ry = polar(-185, -73)
    d.text((rx + 40, ry - 50), 'ROSS SEA', font=F_SMALL, fill=WHITE + (int(255 * a2),), anchor='ms')
    a3 = ramp(t, 3.4, 3.8)
    if a3 > 0:
        d.rounded_rectangle([170, 250, 910, 350], radius=18, fill=(0, 0, 0, int(170 * a3)))
        text_c(d, (W / 2, 300), 'LIKELY SOURCE ZONE', F_LABEL, AMBER + (int(255 * a3),))
    top_label(img, 'WHERE IT CAME FROM', 1 - ramp(t, 3.3, 3.5))
    return img

CAPS9 = [(0.0, 3.6, 'It most likely came from somewhere between Bransfield Strait and the Ross Sea.', ['Bransfield', 'Strait', 'Ross', 'Sea.']),
         (3.6, 6.5, 'The sea monster was Antarctic ice, breaking apart.', ['monster', 'ice,'])]

# ---------- S10: end ----------
def s10(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    ocean_section(t, d, surf=560)
    # icebergs drifting on the surface (objects)
    for bx, bw, bh, sp in ((180, 160, 70, 6), (620, 260, 110, 4), (930, 120, 50, 7)):
        x = bx + t * sp
        top = [(x - bw / 2, 560), (x - bw / 3, 560 - bh), (x + bw / 5, 560 - bh * 1.1), (x + bw / 2, 560)]
        d.polygon(top, fill=(226, 238, 246))
        d.polygon([(x - bw / 2, 560), (x + bw / 2, 560), (x + bw * 0.3, 560 + bh * 3), (x - bw * 0.4, 560 + bh * 2.6)], fill=(120, 170, 200, 120))
    hydrophone(d, 820, 880, 1.0, 0.5 + 0.5 * math.sin(t * 3))
    a = ramp(t, 0.4, 0.8) * (1 - ramp(t, 3.8, 4.1))
    text_c(d, (W / 2, 330), 'STILL LISTENING', F_MED, CYAN + (int(255 * a),))
    top_label(img, 'THE DEEP OCEAN', 1 - ramp(t, 3.8, 4.1))
    a2 = ramp(t, 4.0, 4.4)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(160 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0.0, 4.0, 'Most of the deep ocean is still unexplored, so the hydrophones keep listening.', ['unexplored,', 'listening.'])]

SCENES = [
    ('s01', s1, 6.5, CAPS1),
    ('s02', s2, 4.5, CAPS2),
    ('s03', s3, 6.5, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 6.5, CAPS6),
    ('s07', s7, 6.5, CAPS7),
    ('s08', s8, 6.5, CAPS8),
    ('s09', s9, 6.5, CAPS9),
    ('s10', s10, 7.0, CAPS10),
]

SPOKEN = {
    'In 1997, underwater microphones in the Pacific recorded a sound so loud that nobody could explain it.':
        'In nineteen ninety-seven, underwater microphones in the Pacific recorded a sound so loud, that nobody could explain it.',
    'Scientists at NOAA were listening for underwater volcanoes.': 'Scientists at Noah were listening for underwater volcanoes.',
    'Years later, NOAA placed hydrophones closer to Antarctica,': 'Years later, Noah placed hydrophones closer to Antarctica,',
    'Instead, they caught a deep, ultra-low sound that lasted about a minute.': 'Instead, they caught a deep, ultra low sound, that lasted about a minute.',
    'Sped up sixteen times, it sounded like a giant bloop.': 'Sped up sixteen times, it sounded like a giant... bloop.',
}


def SFX(tr, G):
    # natural sounds only: wind at the surface, ocean waves, deep rumble, ice cracking and splitting
    tr.wind([(0, 0.5), (G('s02', 0), 0.3), (G('s06', 0), 0.2), (G('s08', 0), 0.7), (G('s09', 0), 0.4),
             (G('s10', 0), 0.6), (G('s10', 6.5), 0.6), (G('s10', 7.0), 0.0)])
    tr.waves(G('s01', 0), G('s02', 0.5), 0.18)
    tr.rumble(G('s01', 1.0), G('s01', 6.0), 0.45)          # the deep sound arriving
    tr.rumble(G('s03', 0.3), G('s03', 3.2), 0.35)          # the low recording
    tr.gurgle(G('s03', 4.8), G('s03', 5.9), 0.3)           # watery "bloop"
    tr.rumble(G('s04', 0.2), G('s04', 3.6), 0.22)
    tr.rumble(G('s05', 1.6), G('s05', 4.5), 0.3)
    tr.rumble(G('s07', 3.0), G('s07', 6.5), 0.18)
    tr.snaps(G('s08', 0.6), G('s08', 2.6), 30, 0.25)       # ice cracking
    tr.boom(G('s08', 2.6), 0.8, 4.0)                        # the berg splits away
    tr.waves(G('s08', 3.0), G('s09', 1.0), 0.22)
    tr.waves(G('s10', 0), G('s10', 7.0), 0.2)
