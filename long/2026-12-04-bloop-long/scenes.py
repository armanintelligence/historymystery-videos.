"""Long video: The Bloop (1997), full story (1920x1080). Build with HM_FORMAT=long.
Visuals: ocean cross-sections, hydrophone moorings, maps, spectrograms, ice, ships as objects, text cards.
No living beings are drawn: no whales, squid, people or birds. Facts and sources: see meta.json."""
import math, os, pickle, numpy as np
from PIL import Image, ImageDraw
from lib import *

assert W == 1920, 'build with HM_FORMAT=long'
HERE_EP = os.path.dirname(os.path.abspath(__file__))
ANT = pickle.load(open(os.path.join(HERE_EP, 'antarctica.pkl'), 'rb'))
SOUTH_I = [p for p in GEO['i']['land'] if p[:, 1].min() < -25]
RED = (255, 90, 70)
ICE, ICE_DK, ICE_UW = (226, 238, 246), (170, 196, 214), (120, 170, 200, 150)
VB = 830  # bottom of the visual area (captions sit below)
F_TITLE = font('InterDisplay-Black.otf', 170)


def new(bg=BG):
    img = Image.new('RGB', (W, H), bg)
    return img, ImageDraw.Draw(img, 'RGBA')


def A(c, a):
    return c + (int(255 * max(0, min(1, a))),)


def card(d, x0, y0, x1, y1, a=1.0):
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(0, 0, 0, int(170 * a)))


def fit_font(d, s, maxw, big=F_MED, small=F_LABEL):
    return big if d.textlength(s, font=big) <= maxw else small


# ---------- shared drawing ----------
def ocean_section(d, t, surf=200, floor=780):
    for i in range(0, surf, 6):
        k = i / surf
        d.rectangle([0, i, W, i + 6], fill=(int(6 + 8 * k), int(9 + 14 * k), int(18 + 26 * k)))
    for i in range(surf, H, 8):
        k = (i - surf) / (H - surf)
        d.rectangle([0, i, W, i + 8], fill=(int(10 - 6 * k), int(40 - 30 * k), int(70 - 52 * k)))
    pts = [(x, surf + 6 * math.sin(x / 70 + t * 1.6)) for x in range(0, W + 20, 20)]
    d.line(pts, fill=(90, 150, 190), width=4)
    fl = [(x, floor + 22 * math.sin(x / 160) + 12 * math.sin(x / 47 + 1)) for x in range(0, W + 20, 20)]
    d.polygon(fl + [(W, H), (0, H)], fill=(26, 24, 30))


def hydrophone(d, x, y, floor=780, a=1.0, lit=0.0, s=1.0):
    """Moored autonomous hydrophone (an object): anchor, cable, float, sensor."""
    al = int(255 * a)
    d.line([x, floor + 6, x, y], fill=(150, 160, 175, al), width=max(2, int(3 * s)))
    d.rectangle([x - 18 * s, floor, x + 18 * s, floor + 18 * s], fill=(90, 90, 100, al))
    d.ellipse([x - 22 * s, y - 60 * s, x + 22 * s, y - 16 * s], fill=(230, 120, 40, al))
    col = tuple(int(lerp(c1, c2, lit)) for c1, c2 in zip((140, 150, 165), CYAN))
    d.rounded_rectangle([x - 12 * s, y - 14 * s, x + 12 * s, y + 40 * s], radius=int(8 * s), fill=col + (al,))


def rings(d, x, y, t, t0, speed=520, n=4, gap=0.3, life=2.4, col=AMBER, width=6):
    for i in range(n):
        tt = t - t0 - i * gap
        if 0 < tt < life:
            r = 20 + tt * speed
            d.ellipse([x - r, y - r, x + r, y + r], outline=A(col, 0.9 * (1 - tt / life)), width=width)


def deep_bg(t, seed=9):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    for i in range(0, H, 8):
        k = i / H
        d.rectangle([0, i, W, i + 8], fill=(int(6 - 3 * k), int(22 - 14 * k), int(44 - 28 * k)))
    rng = np.random.default_rng(seed)
    for x, y, r in rng.uniform(0, 1, (220, 3)):
        yy = (y * H + t * 30 * (0.5 + r)) % H
        rr = 1 + 2 * r
        c = int(90 + 60 * r)
        d.ellipse([x * W - rr, yy - rr, x * W + rr, yy + rr], fill=(c, c + 10, c + 25))
    return img


# polar (south-pole) map
class Polar:
    def __init__(self, pc, pr, l0):
        self.pc, self.pr, self.l0 = pc, pr, l0

    def xy(self, lon, lat):
        lo = np.radians(np.asarray(lon, dtype=float) - self.l0)
        r = self.pr * np.cos(np.radians(lat))
        return self.pc[0] + r * np.sin(lo), self.pc[1] - r * np.cos(lo)


_cache = {}


def polar_map(P):
    key = ('polar', P.pc, P.pr, P.l0)
    if key not in _cache:
        img = Image.new('RGB', (W, H), WATER)
        d = ImageDraw.Draw(img)
        for la in (-40, -50, -60, -70, -80):
            r = P.pr * math.cos(math.radians(la))
            d.ellipse([P.pc[0] - r, P.pc[1] - r, P.pc[0] + r, P.pc[1] + r], outline=(22, 34, 52), width=2)
        for p in ANT + SOUTH_I:
            x, y = P.xy(p[:, 0], p[:, 1])
            pts = list(zip(x.tolist(), y.tolist()))
            if len(pts) > 2:
                d.polygon(pts, fill=(52, 62, 80), outline=(110, 128, 150))
        _cache[key] = img
    return _cache[key].copy()


def cam_map(cam, ant=False):
    key = ('cam', cam.lon0, cam.lat0, cam.s, ant)
    if key not in _cache:
        img = draw_map(Image.new('RGB', (W, H)), cam)
        if ant:
            d = ImageDraw.Draw(img)
            for p in ANT:
                x, y = cam.xy(p[:, 0], p[:, 1])
                pts = list(zip(x.tolist(), y.tolist()))
                if len(pts) > 2:
                    d.polygon(pts, fill=LAND, outline=COAST)
        _cache[key] = img
    return _cache[key].copy()


def spectrogram(shape_fn, w, h, reveal=1.0, seed=5, width=0.06):
    """Illustrative spectrogram image. shape_fn(x in 0..1) -> centre frequency 0..1."""
    rng = np.random.default_rng(seed)
    nx, ny = max(w // 5, 2), max(h // 5, 2)
    noise = rng.random((ny, nx)).astype(np.float32)
    xx = np.linspace(0, 1, nx)[None, :]
    yy = np.linspace(1, 0, ny)[:, None]
    fc = shape_fn(xx)
    band = np.exp(-((yy - fc) / width) ** 2) * (0.35 + 0.65 * np.sin(np.pi * np.clip(xx * 1.05, 0, 1)) ** 0.5)
    v = np.clip(0.18 * noise + 1.1 * band, 0, 1)
    v[:, int(reveal * nx):] = 0
    rgb = np.stack([30 + 225 * v, 20 + 130 * v ** 1.2, 40 + 20 * v], -1)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)


RISE = lambda x: 0.16 + 0.42 * x ** 1.3
FALL = lambda x: 0.62 - 0.40 * x ** 0.8


def iceberg(d, x, y, w, h, a=1.0):
    d.polygon([(x - w / 2, y), (x - w / 3, y - h), (x + w / 5, y - h * 1.1), (x + w / 2, y)], fill=A(ICE, a))
    d.polygon([(x - w / 2, y), (x + w / 2, y), (x + w * 0.3, y + h * 2.6), (x - w * 0.4, y + h * 2.3)], fill=(120, 170, 200, int(120 * a)))


# =====================================================================
# 1. cold open
def c01(t):
    img, d = new()
    ocean_section(d, t)
    HX, HY = 1180, 560
    lit = math.exp(-(t - 3.0) * 1.4) if t >= 3.0 else 0.0
    hydrophone(d, HX, HY, lit=lit)
    for i in range(6):
        tt = t - 1.0 - i * 0.3
        if tt > 0:
            r = 300 + tt * 560
            d.arc([-900 - r, HY - r, -900 + r, HY + r], -50, 50, fill=A(AMBER, 0.85 * max(0, 1 - tt / 4.5)), width=7)
    if lit > 0:
        arr = to_arr(img); glow(arr, HX, HY + 12, 70, CYAN, 0.9 * lit); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.3, 0.8) * (1 - ramp(t, 9.0, 9.4))
    text_c(d, (560, 420), '1997', F_HUGE, A(WHITE, a))
    a2 = ramp(t, 9.4, 9.8)
    if a2 > 0:
        card(d, 560, 330, 1360, 470, a2)
        text_c(d, (W / 2, 400), 'UNEXPLAINED', F_HUGE, A(RED, a2))
    top_label(img, 'PACIFIC OCEAN · 1997', ramp(t, 0.1, 0.5))
    return img

CAP01 = [(0, 5, 'In 1997, underwater microphones in the Pacific Ocean recorded a sound that nobody could explain.', ['1997,', 'Pacific', 'explain.']),
         (5, 10, 'It was ultra-low, extremely loud, and it reached sensors more than five thousand kilometres away.', ['ultra-low,', 'loud,', 'five', 'thousand']),
         (10, 15, 'Some people wondered if it came from something alive: something huge, hiding in the deep.', ['alive:', 'huge,'])]


# 2. title
def c02(t):
    img = deep_bg(t)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.2, 0.9)
    text_c(d, (W / 2, 380), 'THE BLOOP', F_TITLE, A(WHITE, a))
    text_c(d, (W / 2, 530), "The ocean's loudest mystery, and the science that solved it", F_MED, A(AMBER, ramp(t, 0.8, 1.4)))
    return img

CAP02 = [(0, 5.5, 'This is the story of the Bloop… and how scientists finally tracked it down.', ['Bloop…', 'tracked'])]


# =====================================================================
# 3. how the ocean carries sound (SOFAR diagram)
SURF3, FLOOR3, AXIS3 = 150, 800, 400

def c03(t):
    img, d = new()
    for i in range(SURF3, FLOOR3, 6):
        k = (i - SURF3) / (FLOOR3 - SURF3)
        d.rectangle([0, i, W, i + 6], fill=(int(lerp(22, 6, k)), int(lerp(62, 18, k)), int(lerp(96, 40, k))))
    d.rectangle([0, FLOOR3, W, VB], fill=(26, 24, 30))
    # sound-speed profile (left panel)
    px0 = 140
    a1 = ramp(t, 0.3, 1.0)
    ys = np.linspace(SURF3 + 10, FLOOR3 - 10, 80)
    xs = px0 + 220 + 0.0028 * (ys - AXIS3) ** 2 - 0.0000012 * np.maximum(AXIS3 - ys, 0) ** 3 * 0
    xs = px0 + 120 + 170 * (np.abs(ys - AXIS3) / (FLOOR3 - AXIS3)) ** 1.1 * np.where(ys < AXIS3, 1.7, 1.0)
    d.line(list(zip(xs.tolist(), ys.tolist())), fill=A(CYAN, a1), width=5)
    d.text((px0, SURF3 + 6), 'speed of sound →', font=F_SMALL, fill=A(GREY, a1), anchor='lt')
    a2 = ramp(t, 2.0, 2.5)
    d.text((W - 80, SURF3 + 40), 'warmer, less salty', font=F_LABEL, fill=A(AMBER, a2), anchor='ra')
    d.text((W - 80, FLOOR3 - 50), 'colder, saltier', font=F_LABEL, fill=A(CYAN, a2), anchor='rs')
    # channel axis
    a3 = ramp(t, 5.0, 5.5)
    for x in range(560, W - 60, 40):
        d.line([x, AXIS3, x + 20, AXIS3], fill=A(WHITE, 0.6 * a3), width=3)
    card(d, W - 700, 600, W - 60, 680, a3)
    d.text((W - 380, 640), 'SOUND CHANNEL · about 1 km down (varies)', font=F_SMALL, fill=A(WHITE, a3), anchor='mm')
    # rays from a source on the axis
    sx = 600
    k = ramp(t, 5.5, 12.0)
    for j, amp in enumerate((40, 90, 150)):
        n = int(k * 300)
        if n < 2:
            break
        xx = np.linspace(sx, W - 60, 300)[:n]
        yy = AXIS3 + amp * np.sin((xx - sx) / (160 + j * 50))
        d.line(list(zip(xx.tolist(), yy.tolist())), fill=A(AMBER, 0.9 - j * 0.2), width=4)
    arr = to_arr(img); glow(arr, sx, AXIS3, 16, (255, 150, 60), 1.4 * ramp(t, 5.3, 5.6)); img = to_img(arr)
    top_label(img, 'CHAPTER 1 · HOW THE OCEAN CARRIES SOUND')
    return img

CAP03 = [(0, 2.5, 'Sound behaves strangely in the ocean.', ['strangely']),
         (2.5, 6.0, 'The water is layered: warmer, less salty water on top, colder and saltier water below.', ['warmer,', 'colder']),
         (6.0, 10.5, 'Those layers bend sound up and down, and trap it in a channel deep below the surface.', ['bend', 'trap', 'channel']),
         (10.5, 15.0, 'Inside it, low sounds lose very little energy. Some can cross entire ocean basins.', ['little', 'energy.', 'entire'])]


# 4. WWII test
def c04(t):
    img, d = new()
    for i in range(SURF3, FLOOR3, 6):
        k = (i - SURF3) / (FLOOR3 - SURF3)
        d.rectangle([0, i, W, i + 6], fill=(int(lerp(22, 6, k)), int(lerp(62, 18, k)), int(lerp(96, 40, k))))
    d.rectangle([0, FLOOR3, W, VB], fill=(26, 24, 30))
    hx, cx = 260, 1660
    hydrophone(d, hx, AXIS3, floor=FLOOR3)
    d.text((hx, SURF3 + 30), 'HYDROPHONE', font=F_LABEL, fill=CYAN, anchor='mt')
    d.text((hx, SURF3 + 74), 'off Woods Hole, Massachusetts', font=F_SMALL, fill=GREY, anchor='mt')
    tb = 3.0
    arr = to_arr(img)
    if t >= tb:
        glow(arr, cx, AXIS3, 120, (255, 180, 90), 1.6 * math.exp(-(t - tb) * 1.5))
        glow(arr, cx, AXIS3, 30, (255, 240, 220), 2.0 * math.exp(-(t - tb) * 3))
    img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 2.2, 2.6)
    d.text((cx, SURF3 + 30), 'SMALL CHARGE', font=F_LABEL, fill=A(AMBER, a), anchor='mt')
    d.text((cx, SURF3 + 74), 'about 4 pounds of explosive', font=F_SMALL, fill=A(GREY, a), anchor='mt')
    k = ramp(t, tb, tb + 5.0)
    if t > tb:
        x = lerp(cx, hx, k)
        for j in range(4):
            xx = x + j * 60
            if hx <= xx <= cx:
                d.arc([xx - 60, AXIS3 - 120, xx + 60, AXIS3 + 120], 120, 240, fill=A(AMBER, 0.9 - j * 0.2), width=6)
    if k >= 1:
        arr = to_arr(img); glow(arr, hx, AXIS3 + 12, 60, CYAN, 0.9 * math.exp(-(t - tb - 5) * 1.2)); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    a3 = ramp(t, 8.5, 9.0)
    d.line([hx + 60, 690, cx - 60, 690], fill=A(WHITE, a3), width=4)
    for x in (hx + 60, cx - 60):
        d.line([x, 672, x, 708], fill=A(WHITE, a3), width=4)
    card(d, W / 2 - 260, 640, W / 2 + 260, 740, a3)
    text_c(d, (W / 2, 690), 'ABOUT 900 MILES', F_MED, A(AMBER, a3))
    a4 = ramp(t, 11.0, 11.5)
    if a4 > 0:
        card(d, 460, 220, 1460, 360, a4)
        text_c(d, (W / 2, 290), 'SOFAR = SOund Fixing And Ranging', F_MED, A(WHITE, a4))
    top_label(img, 'THE SECOND WORLD WAR · 1944')
    return img

CAP04 = [(0, 3.0, 'Scientists proved this during the Second World War.', ['Second', 'World', 'War.']),
         (3.0, 8.0, 'A hydrophone off Woods Hole, Massachusetts, heard a small explosive charge…', ['Woods', 'Hole,', 'explosive']),
         (8.0, 11.0, '…set off about nine hundred miles away.', ['nine', 'hundred', 'miles']),
         (11.0, 14.5, 'The layer became known as the SOFAR channel: sound fixing and ranging.', ['SOFAR', 'channel:'])]


# 5. timeline: SOFAR -> SOSUS -> NOAA listens
TL5 = [('1944', 'SOFAR channel found', 'sound travels far', 0.5),
       ('COLD WAR', 'SOSUS', 'Navy listens for submarines', 3.0),
       ('1991', 'NOAA starts listening', 'sea-floor quakes and volcanoes', 7.0)]

def c05(t):
    img, d = new()
    x0, x1, ty = 260, 1660, 470
    d.line([x0, ty, x1, ty], fill=GREY, width=4)
    for i, (yr, a_, b_, t0) in enumerate(TL5):
        x = lerp(x0 + 80, x1 - 80, i / 2)
        a = ramp(t, t0, t0 + 0.4)
        if a <= 0:
            continue
        rings(d, x, ty, t, t0, speed=90, n=3, gap=0.5, life=2.0, col=CYAN, width=3)
        d.ellipse([x - 14, ty - 14, x + 14, ty + 14], fill=A(AMBER, a))
        d.text((x, ty - 70), yr, font=F_MED, fill=A(WHITE, a), anchor='ms')
        d.text((x, ty + 70), a_, font=F_LABEL, fill=A(CYAN, a), anchor='mt')
        d.text((x, ty + 118), b_, font=F_SMALL, fill=A(GREY, a), anchor='mt')
    a = ramp(t, 4.6, 5.0) * (1 - ramp(t, 6.8, 7.0))
    if a > 0:
        card(d, 640, 150, 1280, 260, a)
        text_c(d, (W / 2, 205), 'TOP SECRET', F_MED, A(RED, a))
    top_label(img, 'LISTENING TO THE DEEP')
    return img

CAP05 = [(0, 3.0, 'During the Cold War, the US Navy used this channel to listen for submarines…', ['Cold', 'War,', 'submarines…']),
         (3.0, 7.0, '…with a secret network of hydrophones called SOSUS.', ['secret', 'SOSUS.']),
         (7.0, 12.0, 'From 1991, NOAA scientists began listening too, for undersea earthquakes and volcanoes.', ['1991,', 'NOAA', 'earthquakes', 'volcanoes.'])]


# =====================================================================
# 6. autonomous hydrophone mooring
def c06(t):
    img, d = new()
    ocean_section(d, t, surf=150, floor=790)
    k = ramp(t, 0.3, 1.2)
    x, y = 960, 380
    hydrophone(d, x, y, floor=790, a=k, lit=0.5 + 0.5 * math.sin(t * 3) if t > 6 else 0.0, s=2.2)
    a = ramp(t, 1.5, 2.0)
    for (lx, ly, s, anc) in ((x + 90, y - 85, 'float', 'lm'), (x + 60, y + 30, 'hydrophone', 'lm'),
                             (x + 30, 600, 'cable', 'lm'), (x + 60, 800, 'anchor on the sea floor', 'lm')):
        d.text((lx, ly), s, font=F_LABEL, fill=A(WHITE, a), anchor=anc)
    a2 = ramp(t, 4.5, 5.0)
    for xx in range(80, 760, 40):
        d.line([xx, y + 10, xx + 20, y + 10], fill=A(AMBER, 0.7 * a2), width=3)
    d.text((80, y - 10), 'SOUND CHANNEL', font=F_LABEL, fill=A(AMBER, a2), anchor='ls')
    a3 = ramp(t, 8.0, 8.4)
    if a3 > 0:
        card(d, 1250, 300, 1800, 470, a3)
        text_c(d, (1525, 350), 'RECORDS ON ITS OWN', F_LABEL, A(CYAN, a3))
        text_c(d, (1525, 410), 'until a ship collects it', F_SMALL, A(WHITE, a3))
    top_label(img, 'CHAPTER 2 · A NEW SET OF EARS')
    return img

CAP06 = [(0, 4.5, "NOAA's Pacific Marine Environmental Laboratory built its own instruments: autonomous hydrophones.", ['autonomous', 'hydrophones.']),
         (4.5, 8.0, 'Each one hung on a cable above an anchor, floating in the sound channel…', ['anchor,', 'sound', 'channel…']),
         (8.0, 11.0, '…and recorded on its own, until a ship came back to collect it.', ['own,'])]


# 7. eastern equatorial Pacific array
CAM_P = Cam(-97, -21, 9.5)
PHONES = [(-110, 8), (-110, 0), (-110, -8), (-95, 8), (-95, 0), (-95, -8)]
RIDGE = [(-104, 12), (-104.5, 4), (-106, -4), (-110, -12), (-112, -22), (-112, -32), (-115, -42), (-118, -52)]

def c07(t):
    img = cam_map(CAM_P)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text(CAM_P.xy(-140, -25), 'PACIFIC OCEAN', font=F_LABEL, fill=(90, 120, 160), anchor='mm')
    d.text(CAM_P.xy(-62, -12), 'SOUTH\nAMERICA', font=F_SMALL, fill=(130, 145, 170), anchor='mm', align='center')
    d.text(CAM_P.xy(-150, 0.8), 'EQUATOR', font=F_SMALL, fill=(70, 90, 120), anchor='ls')
    x0, y0 = CAM_P.xy(-150, 0); x1, _ = CAM_P.xy(-80, 0)
    for xx in range(int(x0), int(x1), 30):
        d.line([xx, y0, xx + 14, y0], fill=(50, 70, 100), width=2)
    for i, (lo, la) in enumerate(PHONES):
        a = ramp(t, 0.5 + i * 0.25, 0.8 + i * 0.25)
        if a <= 0:
            continue
        x, y = CAM_P.xy(lo, la)
        ph = ((t + i * 0.37) % 1.6) / 1.6
        r = 14 + 46 * ph
        d.ellipse([x - r, y - r, x + r, y + r], outline=A(CYAN, 0.7 * a * (1 - ph)), width=3)
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=A(CYAN, a))
    a = ramp(t, 2.2, 2.6)
    if a > 0:
        x, y = CAM_P.xy(-102.5, 8)
        d.text((x, y - 44), 'NOAA AUTONOMOUS HYDROPHONES', font=F_LABEL, fill=A(CYAN, a), anchor='ms')
    k = ramp(t, 5.0, 7.0)
    if k > 0:
        n = max(2, int(k * len(RIDGE)))
        pts = [CAM_P.xy(lo, la) for lo, la in RIDGE[:n]]
        d.line(pts, fill=A(AMBER, 0.8), width=6, joint='curve')
        for p in pts[1::2]:
            d.polygon([(p[0] - 14, p[1] + 10), (p[0] + 14, p[1] + 10), (p[0], p[1] - 14)], fill=AMBER)
        x, y = CAM_P.xy(-118, -52)
        d.text((x - 20, y), 'VOLCANIC SEA FLOOR', font=F_LABEL, fill=A(AMBER, ramp(t, 6.5, 7.0)), anchor='rm')
    top_label(img, 'EASTERN EQUATORIAL PACIFIC')
    return img

CAP07 = [(0, 5.0, 'A set of them was moored across the eastern equatorial Pacific, far from any coast.', ['eastern', 'equatorial', 'Pacific,']),
         (5.0, 9.5, 'Their job was to listen for volcanic activity and earthquakes on the sea floor.', ['volcanic', 'earthquakes'])]


# =====================================================================
# 8. summer 1997
def c08(t):
    img, d = new()
    ocean_section(d, t)
    hx = [420, 960, 1500]
    lits = [0.0, 0.0, 0.0]
    for k_, tp in enumerate((2.0, 4.5, 6.5)):
        if t >= tp:
            for i in range(3):
                lits[i] = max(lits[i], math.exp(-(t - tp - i * 0.25) * 1.6) if t >= tp + i * 0.25 else 0)
            rings(d, -200, 560, t, tp, speed=900, n=2, gap=0.2, life=2.4, width=6)
    for i, x in enumerate(hx):
        hydrophone(d, x, 560, lit=lits[i])
    arr = to_arr(img)
    for i, x in enumerate(hx):
        if lits[i] > 0.02:
            glow(arr, x, 572, 60, CYAN, 0.8 * lits[i])
    img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.3, 0.8)
    card(d, 610, 250, 1310, 380, a)
    text_c(d, (W / 2, 315), 'SUMMER 1997', F_MED, A(WHITE, a))
    top_label(img, 'CHAPTER 3 · THE SOUND')
    return img

CAP08 = [(0, 4.0, 'In the summer of 1997, the array picked up something new.', ['summer', '1997,', 'new.']),
         (4.0, 7.5, 'And it heard it again… and again.', ['again…', 'again.'])]


# 9. spectrogram rising, sped up x16
SPX, SPY, SPW, SPH = 380, 160, 1160, 520

def c09(t):
    img, d = new()
    sq = ease(ramp(t, 8.0, 9.2))
    w = int(lerp(SPW, SPW / 3.5, sq))
    im = spectrogram(RISE, SPW, SPH, ramp(t, 0.5, 5.5)).resize((max(w, 2), SPH), Image.BILINEAR)
    x0 = int(W / 2 - w / 2)
    img.paste(im, (x0, SPY))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([x0, SPY, x0 + w, SPY + SPH], outline=GREY, width=2)
    a = 1 - ramp(t, 8.0, 8.4)
    if a > 0:
        d.text((SPX, SPY + SPH + 16), 'TIME →  about 1 minute', font=F_SMALL, fill=A(GREY, a), anchor='lt')
        d.text((SPX - 16, SPY + SPH), 'PITCH ↑', font=F_SMALL, fill=A(GREY, a), anchor='rs')
        d.text((SPX + SPW, SPY + SPH + 16), 'illustration', font=F_SMALL, fill=A(GREY, a * 0.7), anchor='rt')
    a2 = ramp(t, 9.0, 9.4)
    if a2 > 0:
        text_c(d, (W / 2 + 400, SPY + SPH / 2), '×16', F_HUGE, A(CYAN, a2))
        text_c(d, (W / 2 - 420, SPY + SPH / 2), 'SPED UP', F_MED, A(CYAN, a2))
    a3 = ramp(t, 11.0, 11.3)
    if a3 > 0:
        s = 1 + 0.08 * math.exp(-(t - 11.0) * 4)
        card(d, 640, SPY + SPH + 4, 1280, SPY + SPH + 140, a3)
        text_c(d, (W / 2, SPY + SPH + 72), '“BLOOP”', font('InterDisplay-Black.otf', int(110 * s)), A(AMBER, a3))
    top_label(img, 'WHAT THE HYDROPHONES HEARD')
    return img

CAP09 = [(0, 4.0, 'On a spectrogram, a picture of sound, it rose quickly in pitch over about one minute.', ['spectrogram,', 'rose', 'one', 'minute.']),
         (4.0, 8.0, 'It was ultra-low frequency: a deep, rumbling sound.', ['ultra-low', 'rumbling']),
         (8.0, 11.0, 'Played back sixteen times faster, it sounded like one giant bloop.', ['sixteen', 'bloop.']),
         (11.0, 13.0, 'The name stuck.', ['stuck.'])]


# 10. triangulation
SRC = (-100, -50)

def c10(t):
    img = cam_map(CAM_P)
    d = ImageDraw.Draw(img, 'RGBA')
    sx, sy = CAM_P.xy(*SRC)
    d.text(CAM_P.xy(-62, -12), 'SOUTH\nAMERICA', font=F_SMALL, fill=(130, 145, 170), anchor='mm', align='center')
    t0 = 0.5
    rings(d, sx, sy, t, t0, speed=240, n=1, life=4.0, width=5)
    rings(d, sx, sy, t, t0 + 4.5, speed=240, n=1, life=4.0, width=5)
    for i, (lo, la) in enumerate(PHONES):
        x, y = CAM_P.xy(lo, la)
        dist = math.hypot(x - sx, y - sy)
        hit = t0 + (dist - 20) / 240
        lit = t > hit
        r = 10 + 8 * lit
        d.ellipse([x - r, y - r, x + r, y + r], fill=(CYAN if lit else GREY) + (255,))
    a = ramp(t, 4.5, 5.0)
    if a > 0:
        for lo, la in PHONES:
            x, y = CAM_P.xy(lo, la)
            d.line([x, y, sx, sy], fill=A(CYAN, 0.25 * a), width=2)
        d.ellipse([sx - 16, sy - 16, sx + 16, sy + 16], fill=A(AMBER, a))
        d.text((sx + 34, sy - 6), 'about 50°S, 100°W', font=F_LABEL, fill=A(WHITE, a), anchor='ls')
        d.text((sx + 34, sy + 6), 'remote South Pacific', font=F_SMALL, fill=A(GREY, a), anchor='lt')
    k = ease(ramp(t, 9.0, 10.5))
    tx, ty = CAM_P.xy(-110, 0)
    if k > 0:
        d.line([sx, sy, lerp(sx, tx, k), lerp(sy, ty, k)], fill=WHITE, width=5)
    a5 = ramp(t, 13.2, 13.6)
    if a5 > 0:
        card(d, 1180, 640, 1840, 760, a5)
        text_c(d, (1510, 700), 'ORIGIN: UNKNOWN', F_MED, A(RED, a5))
    a2 = ramp(t, 10.3, 10.7)
    if a2 > 0:
        mx, my = (sx + tx) / 2, (sy + ty) / 2
        card(d, mx - 420, my - 50, mx - 30, my + 50, a2)
        text_c(d, (mx - 225, my), 'OVER 5,000 km', F_MED, A(AMBER, a2))
    top_label(img, 'WHERE DID IT COME FROM?')
    return img

CAP10 = [(0, 4.0, 'The sound reached each hydrophone at a slightly different time.', ['slightly', 'different', 'time.']),
         (4.0, 8.5, 'Comparing those times pointed to a remote corner of the South Pacific, near fifty degrees south…', ['remote', 'South', 'Pacific,']),
         (8.5, 13.0, '…west of the tip of South America, and more than five thousand kilometres from the sensors.', ['five', 'thousand', 'kilometres']),
         (13.0, 17.0, "NOAA's own list of ocean sounds simply said: the origin of the sound is unknown.", ['origin', 'unknown.'])]


# =====================================================================
# 11. louder than the loudest animal (bar chart; no animal drawn)
def c11(t):
    img, d = new()
    base = 760
    d.line([460, base, 1460, base], fill=GREY, width=3)
    k1 = ease(ramp(t, 2.0, 3.0)); k2 = ease(ramp(t, 5.0, 7.0))
    h1, h2 = 170 * k1, 560 * k2
    d.rectangle([560, base - h1, 840, base], fill=CYAN)
    d.rectangle([1080, base - h2, 1360, base], fill=AMBER)
    a1 = ramp(t, 2.6, 3.0)
    text_c(d, (700, base - h1 - 70), 'BLUE WHALE CALL', F_LABEL, A(CYAN, a1))
    text_c(d, (700, base - h1 - 30), 'loudest known animal', F_SMALL, A(GREY, a1))
    a2 = ramp(t, 6.5, 6.9)
    text_c(d, (1220, base - h2 - 34), 'THE BLOOP', F_LABEL, A(AMBER, a2))
    d.text((1460, base + 20), 'illustration, not to scale', font=F_SMALL, fill=A(GREY, ramp(t, 2, 2.4)), anchor='rt')
    if t > 7.0:
        arr = to_arr(img); glow(arr, 1220, base - h2, 140, (255, 150, 60), 0.35 * (0.7 + 0.3 * math.sin(t * 4))); img = to_img(arr)
    top_label(img, 'CHAPTER 4 · A MONSTER?')
    return img

CAP11 = [(0, 2.0, 'To be heard that far, it had to be astonishingly loud.', ['astonishingly', 'loud.']),
         (2.0, 5.0, 'The loudest animal known is the blue whale.', ['blue', 'whale.']),
         (5.0, 8.5, 'The Bloop was much, much louder.', ['much,', 'louder.'])]


# 12. the theories (text only)
def c12(t):
    img = deep_bg(t)
    d = ImageDraw.Draw(img, 'RGBA')
    cards = [('A SECRET MILITARY EXERCISE?', 0.3, 250), ('SHIP ENGINES?', 2.4, 400), ('A GIANT SQUID?', 4.0, 550),
             ('A CREATURE UNKNOWN TO SCIENCE?', 6.0, 700)]
    for txt, t0, y in cards:
        a = ramp(t, t0, t0 + 0.4)
        if a <= 0:
            continue
        off = (1 - ease(a)) * 50
        tw = d.textlength(txt, font=F_MED)
        d.rounded_rectangle([W / 2 - tw / 2 - 40, y - 56 + off, W / 2 + tw / 2 + 40, y + 56 + off], radius=20,
                            fill=(10, 16, 30, int(220 * a)), outline=A(AMBER, a), width=4)
        text_c(d, (W / 2, y + off), txt, F_MED, A(WHITE, a))
    top_label(img, 'THE THEORIES')
    return img

CAP12 = [(0, 4.0, 'Theories spread. A secret military exercise? Ship engines?', ['military', 'Ship', 'engines?']),
         (4.0, 8.0, 'A giant squid? Some sea creature unknown to science?', ['giant', 'squid?', 'unknown']),
         (8.0, 12.5, "Even NOAA's own oceanographer, Christopher Fox, said it had some similarities to animal sounds.", ['Christopher', 'Fox,', 'similarities'])]


# 12b. New Scientist 2002
def c12b(t):
    img = deep_bg(t, seed=12)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.4, 1.0)
    card(d, 200, 230, 1720, 600, a)
    text_c(d, (W / 2, 320), '“Is it even remotely possible that some creature', F_MED, A(WHITE, a))
    text_c(d, (W / 2, 405), 'bigger than any whale is lurking', F_MED, A(WHITE, a))
    text_c(d, (W / 2, 490), 'in the ocean depths?”', F_MED, A(WHITE, a))
    text_c(d, (W / 2, 560), 'David Wolman, New Scientist, 2002', F_LABEL, A(AMBER, a))
    top_label(img, 'THE HEADLINES')
    return img

CAP12b = [(0, 4.0, 'In 2002, the magazine New Scientist put the question plainly.', ['2002,', 'New', 'Scientist']),
          (4.0, 6.5, 'Is it even remotely possible that some creature bigger than any whale…', ['creature', 'bigger', 'whale…']),
          (6.5, 9.0, '…is lurking in the ocean depths?', ['lurking', 'depths?'])]


# 13. why not an animal
def c13(t):
    img = deep_bg(t, seed=13)
    d = ImageDraw.Draw(img, 'RGBA')
    rows = [('GIANT SQUID', 'not known to make sounds at all', 0.4),
            ('LOUDEST KNOWN ANIMAL', 'nowhere near loud enough', 4.0)]
    for i, (h, s, t0) in enumerate(rows):
        a = ramp(t, t0, t0 + 0.4)
        if a <= 0:
            continue
        y = 300 + i * 220
        card(d, 360, y - 80, 1560, y + 80, a)
        d.text((440, y - 10), h, font=F_MED, fill=A(WHITE, a), anchor='ls')
        d.text((440, y + 20), s, font=F_LABEL, fill=A(GREY, a), anchor='lt')
        xa = ramp(t, t0 + 0.8, t0 + 1.2)
        cx, cy = 1460, y
        d.line([cx - 30, cy - 30, cx + 30, cy + 30], fill=A(RED, xa), width=10)
        d.line([cx - 30, cy + 30, cx + 30, cy - 30], fill=A(RED, xa), width=10)
    a = ramp(t, 8.0, 8.4)
    if a > 0:
        text_c(d, (W / 2, 760), 'SO WHAT WAS IT?', F_MED, A(AMBER, a))
    top_label(img, 'CHECKING THE MONSTER IDEA')
    return img

CAP13 = [(0, 4.0, 'But giant squid are not known to make sounds at all.', ['not', 'known', 'sounds']),
         (4.0, 8.0, 'And no animal ever found comes anywhere close to that loudness.', ['no', 'animal']),
         (8.0, 10.0, 'So what was it?', ['what'])]


# =====================================================================
# 14. "Slow Down": another clue
P14 = Polar((960, 1150), 1500, -60)

def c14(t):
    if t < 8.0:
        img, d = new()
        w, h = 1160, 470
        im = spectrogram(FALL, w, h, ramp(t, 2.0, 7.0), seed=14, width=0.05)
        img.paste(im, (380, 200))
        d = ImageDraw.Draw(img, 'RGBA')
        d.rectangle([380, 200, 380 + w, 200 + h], outline=GREY, width=2)
        d.text((380, 200 + h + 16), 'TIME →  about 7 minutes', font=F_SMALL, fill=GREY, anchor='lt')
        d.text((380 + w, 200 + h + 16), 'illustration', font=F_SMALL, fill=A(GREY, 0.7), anchor='rt')
        a = ramp(t, 0.3, 0.7)
        card(d, 700, 110, 1220, 185, a)
        text_c(d, (W / 2, 148), '19 MAY 1997', F_LABEL, A(WHITE, a))
        a2 = ramp(t, 5.0, 5.4)
        if a2 > 0:
            text_c(d, (1250, 330), '“SLOW DOWN”', F_MED, A(AMBER, a2))
        fade = 1 - ramp(t, 7.6, 8.0)
        if fade < 1:
            img = Image.fromarray((np.asarray(img, np.float32) * fade).astype(np.uint8))
        top_label(img, 'CHAPTER 5 · CLUES IN THE ICE')
        return img
    img = polar_map(P14)
    d = ImageDraw.Draw(img, 'RGBA')
    tt = t - 8.0
    x, y = P14.xy(-60, -62)
    a = ramp(tt, 0.3, 0.7)
    rings(d, x, y, tt, 0.4, speed=160, n=3, gap=0.4, life=1.8)
    d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=A(AMBER, a))
    d.text((x + 34, y - 10), 'near 62°S, 60°W', font=F_LABEL, fill=A(WHITE, a), anchor='ls')
    d.text((x + 34, y + 4), 'off the Antarctic Peninsula', font=F_SMALL, fill=A(GREY, a), anchor='lt')
    d.text(P14.xy(-60, -75), 'ANTARCTICA', font=F_LABEL, fill=(150, 165, 190), anchor='mm')
    a2 = ramp(tt, 1.5, 2.0)
    if a2 > 0:
        card(d, 380, 150, 1540, 260, a2)
        text_c(d, (W / 2, 205), 'MOST LIKELY: AN ICEBERG RUNNING AGROUND', F_MED, A(CYAN, a2))
    top_label(img, 'CHAPTER 5 · CLUES IN THE ICE')
    return img

CAP14 = [(0, 3.0, 'There were clues. On May 19th, 1997, the same array caught another strange sound.', ['May', '19th,', 'another']),
         (3.0, 7.0, 'It slowly dropped in pitch for about seven minutes. Researchers named it Slow Down.', ['seven', 'minutes.', 'Slow', 'Down.']),
         (7.0, 12.0, 'NOAA traced it to the Antarctic Peninsula: most likely a giant iceberg running aground.', ['Antarctic', 'Peninsula:', 'iceberg', 'aground.'])]


# 15. Fox quote
def c15(t):
    img = deep_bg(t, seed=15)
    d = ImageDraw.Draw(img, 'RGBA')
    iceberg(d, 300 + t * 6, 820, 260, 90, 0.5)
    iceberg(d, 1600 - t * 4, 820, 200, 70, 0.4)
    a = ramp(t, 0.4, 1.0)
    card(d, 220, 230, 1700, 560, a)
    text_c(d, (W / 2, 320), '“We’re suspecting that it’s ice off the coast', F_MED, A(WHITE, a))
    text_c(d, (W / 2, 405), 'of Antarctica, in which case it’s darn loud.”', F_MED, A(WHITE, a))
    text_c(d, (W / 2, 495), 'Christopher Fox, NOAA, 2001', F_LABEL, A(AMBER, a))
    top_label(img, 'A SUSPICION')
    return img

CAP15 = [(0, 3.0, 'Christopher Fox already had a suspicion about the Bloop.', ['suspicion']),
         (3.0, 8.0, "In 2001 he said: we're suspecting that it's ice off the coast of Antarctica, in which case it's darn loud.", ['ice', 'Antarctica,', 'darn', 'loud.']),
         (8.0, 11.0, 'To find out, someone would have to listen right next to the ice.', ['next', 'ice.'])]


# 16. December 2005 expedition
CAM_A = Cam(-48, -60.5, 55)
DEPLOY = [(-58.6, -62.6), (-57.7, -62.4), (-59.6, -62.9), (-56.7, -62.0), (-60.6, -63.3), (-62.5, -60.0), (-64.5, -58.5)]
SCOTIA = [(-48, -58.5), (-44, -57.5), (-40, -58.8), (-46, -60.2), (-42, -56.2)]

def c16(t):
    img = cam_map(CAM_A, ant=True)
    d = ImageDraw.Draw(img, 'RGBA')
    lab = lambda lo, la, s, f=F_SMALL, c=(140, 160, 190): d.text(CAM_A.xy(lo, la), s, font=f, fill=c, anchor='mm')
    lab(-63.5, -65.6, 'ANTARCTIC PENINSULA')
    lab(-64, -57.6, 'DRAKE PASSAGE', F_LABEL, (90, 120, 160))
    lab(-40, -60.6, 'SCOTIA SEA', F_LABEL, (90, 120, 160))
    lab(-36.5, -55.3, 'SOUTH GEORGIA')
    a = ramp(t, 0.3, 0.7)
    card(d, 1400, 130, 1840, 230, a)
    text_c(d, (1620, 180), 'DECEMBER 2005', F_LABEL, A(WHITE, a))
    kx, ky = CAM_A.xy(-58.4, -62.1)
    a1 = ramp(t, 1.0, 1.4)
    d.ellipse([kx - 9, ky - 9, kx + 9, ky + 9], fill=A(WHITE, a1))
    d.text((kx + 14, ky - 30), 'King George Island', font=F_SMALL, fill=A(WHITE, a1), anchor='ls')
    # icebreaker (an object) path and drops
    path = [(-58.4, -62.4)] + DEPLOY
    k = ramp(t, 4.0, 10.0)
    seg = k * (len(path) - 1); j = min(int(seg), len(path) - 2); f = seg - j
    if t > 4.0:
        bx = lerp(path[j][0], path[j + 1][0], f); by = lerp(path[j][1], path[j + 1][1], f)
        x, y = CAM_A.xy(bx, by)
        d.polygon([(x - 26, y - 6), (x + 22, y - 6), (x + 30, y - 16), (x + 30, y + 6), (x - 20, y + 10)], fill=(220, 80, 60))
        d.rectangle([x - 12, y - 22, x + 6, y - 6], fill=(235, 235, 240))
    for i, p in enumerate(DEPLOY):
        if seg >= i + 1 - 0.01:
            x, y = CAM_A.xy(*p)
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=CYAN)
    a2 = ramp(t, 10.0, 10.4)
    if a2 > 0:
        x, y = CAM_A.xy(-59, -63.6)
        d.text((x, y + 20), '7 HYDROPHONES', font=F_LABEL, fill=A(CYAN, a2), anchor='mt')
    for i, p in enumerate(SCOTIA):
        a3 = ramp(t, 11.5 + i * 0.2, 11.8 + i * 0.2)
        if a3 > 0:
            x, y = CAM_A.xy(*p)
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=A(AMBER, a3))
    a4 = ramp(t, 12.5, 12.9)
    if a4 > 0:
        x, y = CAM_A.xy(-40, -61.5)
        d.text((x, y), 'more, 2007–2008', font=F_SMALL, fill=A(AMBER, a4), anchor='mm')
    top_label(img, 'TO THE ANTARCTIC')
    return img

CAP16 = [(0, 4.0, 'So in December 2005, a NOAA team led by geophysicist Robert Dziak went south.', ['December', '2005,', 'Robert', 'Dziak']),
         (4.0, 7.0, 'From King George Island, an icebreaker carried seven hydrophones…', ['King', 'George', 'seven']),
         (7.0, 10.0, '…into Bransfield Strait and Drake Passage.', ['Bransfield', 'Drake']),
         (10.0, 14.0, 'More followed in the Scotia Sea. Between 2005 and 2009, they listened to the ice.', ['Scotia', 'Sea.', '2009,', 'ice.'])]


# =====================================================================
# 17. icequakes
def c17(t):
    img, d = new()
    surf = 420
    for i in range(0, surf, 6):
        k = i / surf
        d.rectangle([0, i, W, i + 6], fill=(int(10 + 14 * k), int(14 + 24 * k), int(26 + 40 * k)))
    for i in range(surf, VB + 260, 8):
        k = (i - surf) / (VB + 260 - surf)
        d.rectangle([0, i, W, i + 8], fill=(int(12 - 8 * k), int(48 - 36 * k), int(80 - 60 * k)))
    # glacier front (left)
    d.polygon([(0, surf), (760, surf), (720, 800), (0, 830)], fill=ICE_UW)
    d.polygon([(0, 200), (620, 200), (660, 260), (760, surf), (0, surf)], fill=ICE)
    d.polygon([(620, 200), (660, 260), (760, surf), (700, surf)], fill=ICE_DK)
    k = ease(ramp(t, 3.0, 6.0))
    ang = -k * 0.5
    cx, cy = 880, surf + 40
    blk = [(760, surf), (700, 200), (820, 170), (960, 210), (990, surf), (960, 720), (780, 770)]
    def rot(p):
        dx, dy = p[0] - cx, p[1] - cy
        c, s = math.cos(ang), math.sin(ang)
        return (cx + dx * c - dy * s + 150 * k, cy + dx * s + dy * c + 60 * k)
    d.polygon([rot(p) for p in blk], fill=ICE)
    d.polygon([rot(p) for p in [(760, surf), (990, surf), (960, 720), (780, 770)]], fill=ICE_UW)
    c = ramp(t, 0.8, 3.0)
    if c > 0 and k < 0.05:
        crack = [(710, 200), (728, 250), (715, 300), (744, 350), (736, 390), (760, surf)]
        n = max(2, int(c * len(crack)))
        d.line(crack[:n], fill=(40, 60, 80), width=6)
    rings(d, 760, surf + 160, t, 3.0, speed=420, n=6, gap=0.35, life=2.6)
    pts = [(x, surf + 7 * math.sin(x / 60 + t * 2 + 3 * k)) for x in range(0, W + 20, 20)]
    d.line(pts, fill=(130, 180, 210, 200), width=4)
    a = ramp(t, 6.0, 6.4) * (1 - ramp(t, 11.0, 11.4))
    if a > 0:
        card(d, 1220, 230, 1800, 340, a)
        text_c(d, (1510, 285), 'ICEQUAKE', F_MED, A(AMBER, a))
    a2 = ramp(t, 11.4, 11.8) * (1 - ramp(t, 14.3, 14.6))
    a6 = ramp(t, 14.6, 15.0)
    if a6 > 0:
        card(d, 1120, 200, 1860, 380, a6)
        text_c(d, (1490, 260), 'BUSIEST IN', F_LABEL, A(WHITE, a6))
        text_c(d, (1490, 325), 'SOUTHERN SUMMER', F_MED, A(AMBER, a6))
    if a2 > 0:
        card(d, 1120, 200, 1860, 380, a2)
        text_c(d, (1490, 270), '5,000 – 6,000', F_MED, A(AMBER, a2))
        text_c(d, (1490, 335), 'icequakes recorded by 2013', F_LABEL, A(WHITE, a2))
    top_label(img, 'CHAPTER 6 · THE ICE SPEAKS')
    return img

CAP17 = [(0, 3.0, 'The ice turned out to be very noisy.', ['noisy.']),
         (3.0, 8.0, 'When ice cracks and breaks, it sends out short, powerful bursts of sound, much like an earthquake.', ['cracks', 'breaks,', 'earthquake.']),
         (8.0, 11.0, 'These are icequakes. At first, Dziak thought he was hearing a volcano.', ['icequakes.', 'volcano.']),
         (11.0, 14.5, 'By 2013, the team had recorded somewhere between five and six thousand of them.', ['five', 'six', 'thousand']),
         (14.5, 17.5, 'They were busiest in the southern summer, and quietest in winter.', ['summer,', 'winter.'])]


# 18. iceberg A53a
TRACK = [(-50, -66.5), (-54, -64.5), (-56.5, -63.4), (-58.5, -62.8), (-56, -61.6), (-51, -60.5), (-46, -58.8),
         (-41, -56.6), (-37.5, -55.0)]

def c18(t):
    img = cam_map(CAM_A, ant=True)
    d = ImageDraw.Draw(img, 'RGBA')
    lab = lambda lo, la, s, f=F_SMALL, c=(140, 160, 190): d.text(CAM_A.xy(lo, la), s, font=f, fill=c, anchor='mm')
    lab(-45, -66.3, 'WEDDELL SEA', F_LABEL, (90, 120, 160))
    lab(-36.5, -55.3, 'SOUTH GEORGIA')
    k = ramp(t, 3.5, 11.0)
    n = k * (len(TRACK) - 1)
    j = min(int(n), len(TRACK) - 2); f = n - j
    pts = [CAM_A.xy(*p) for p in TRACK[:j + 1]]
    hx, hy = CAM_A.xy(lerp(TRACK[j][0], TRACK[j + 1][0], f), lerp(TRACK[j][1], TRACK[j + 1][1], f))
    pts.append((hx, hy))
    if len(pts) > 1:
        for i in range(len(pts) - 1):
            d.line([pts[i], pts[i + 1]], fill=A(CYAN, 0.8), width=5)
    broke = t > 11.0
    if not broke:
        d.polygon([(hx - 22, hy - 8), (hx - 6, hy - 16), (hx + 24, hy - 6), (hx + 16, hy + 12), (hx - 18, hy + 10)], fill=ICE)
    else:
        rng = np.random.default_rng(18)
        e = ramp(t, 11.0, 12.5)
        for _ in range(14):
            ox, oy = rng.uniform(-1, 1, 2)
            px, py = hx + ox * 60 * e, hy + oy * 40 * e
            s = rng.uniform(4, 9)
            d.polygon([(px - s, py), (px, py - s), (px + s, py), (px, py + s)], fill=ICE)
        rings(d, hx, hy, t, 11.0, speed=260, n=4, gap=0.3, life=2.0)
    a = ramp(t, 0.3, 0.7)
    card(d, 120, 130, 700, 300, a)
    text_c(d, (410, 190), 'ICEBERG A53a', F_MED, A(WHITE, a))
    text_c(d, (410, 255), 'about 55 × 25 km', F_LABEL, A(AMBER, a))
    a2 = ramp(t, 4.0, 4.4) * (1 - ramp(t, 9.5, 9.9))
    if a2 > 0:
        x, y = CAM_A.xy(-60.5, -63.6)
        d.text((x, y + 20), '2007: through Bransfield Strait', font=F_SMALL, fill=A(WHITE, a2), anchor='mt')
    a3 = ramp(t, 11.2, 11.6)
    if a3 > 0:
        card(d, 1240, 330, 1840, 430, a3)
        text_c(d, (1540, 380), 'FEBRUARY 2008: BREAK-UP', F_LABEL, A(AMBER, a3))
    d.text((1840, 820), 'track is approximate', font=F_SMALL, fill=A(GREY, 0.8), anchor='rs')
    top_label(img, 'FOLLOWING ONE ICEBERG')
    return img

CAP18 = [(0, 3.5, 'They followed one iceberg, called A53a, to the very end.', ['A53a,', 'end.']),
         (3.5, 8.0, 'About fifty-five kilometres long, it drifted out of the Weddell Sea and through Bransfield Strait in 2007.', ['fifty-five', 'Weddell', '2007.']),
         (8.0, 11.0, 'When it ran aground on a shallow bank, the hydrophones heard it hum, on and off, for six days.', ['aground', 'hum,', 'six', 'days.']),
         (11.0, 14.5, 'Then, in February 2008, near South Georgia Island, it broke apart.', ['February', '2008,', 'broke', 'apart.'])]


# 19. 214 supertankers
def tanker(d, x, y, s=1.0, a=1.0):
    d.polygon([(x - 26 * s, y), (x + 26 * s, y), (x + 20 * s, y + 9 * s), (x - 22 * s, y + 9 * s)], fill=A((180, 70, 60), a))
    d.rectangle([x + 10 * s, y - 9 * s, x + 20 * s, y], fill=A((225, 228, 235), a))

def c19(t):
    img, d = new()
    n = int(214 * ease(ramp(t, 1.0, 6.0)))
    cols = 18
    for i in range(n):
        r, c = divmod(i, cols)
        x = 230 + c * 60
        y = 160 + r * 40
        tanker(d, x, y, 0.9)
    a = ramp(t, 0.3, 0.7)
    card(d, 1360, 170, 1820, 470, a)
    text_c(d, (1590, 260), f'{max(n, 0)}', F_HUGE, A(AMBER, a))
    text_c(d, (1590, 350), 'supertankers', F_LABEL, A(WHITE, a))
    text_c(d, (1590, 410), 'of sound energy', F_SMALL, A(GREY, a))
    a2 = ramp(t, 2.0, 2.4)
    card(d, 1360, 520, 1820, 620, a2)
    text_c(d, (1590, 570), 'in about 20 minutes', F_LABEL, A(CYAN, a2))
    a3 = ramp(t, 7.5, 7.9)
    if a3 > 0:
        card(d, 220, 690, 1820, 800, a3)
        text_c(d, (W / 2, 745), 'CAN BE LOUDER THAN HUMAN NOISE', F_MED, A(WHITE, a3))
    a4 = ramp(t, 11.5, 11.9)
    if a4 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a4)))
        text_c(d, (W / 2, 360), '“It surprised me how much energy', F_MED, A(WHITE, a4))
        text_c(d, (W / 2, 445), 'was being released.”', F_MED, A(WHITE, a4))
        text_c(d, (W / 2, 530), 'Robert Dziak, NOAA, 2013', F_LABEL, A(AMBER, a4))
    top_label(img, 'HOW LOUD IS ICE?')
    return img

CAP19 = [(0, 4.0, 'Its break-up lasted about twenty minutes, and the team measured the energy.', ['twenty', 'minutes,', 'energy.']),
         (4.0, 7.5, 'It released as much sound energy as about two hundred and fourteen supertankers.', ['two', 'hundred', 'fourteen', 'supertankers.']),
         (7.5, 11.5, 'Breaking ice in the Southern Ocean, they wrote, can be much louder than noise from human sources.', ['much', 'louder', 'human']),
         (11.5, 14.5, 'Dziak said: it surprised me how much energy was being released.', ['surprised'])]


# =====================================================================
# 20. spectrograms compared
def c20(t):
    img, d = new()
    w, h = 720, 420
    a1 = ramp(t, 0.3, 0.8)
    if a1 > 0:
        img.paste(spectrogram(RISE, w, h, ramp(t, 0.3, 2.5), seed=5), (160, 220))
    if t > 2.0:
        img.paste(spectrogram(lambda x: 0.14 + 0.40 * x ** 1.25, w, h, ramp(t, 2.0, 4.5), seed=21, width=0.07), (1040, 220))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([160, 220, 160 + w, 220 + h], outline=GREY, width=2)
    d.rectangle([1040, 220, 1040 + w, 220 + h], outline=A(GREY, ramp(t, 2.0, 2.4)), width=2)
    text_c(d, (520, 180), 'THE BLOOP · 1997', F_LABEL, A(AMBER, a1))
    text_c(d, (1400, 180), 'ICEQUAKE · SCOTIA SEA', F_LABEL, A(CYAN, ramp(t, 2.0, 2.4)))
    d.text((1760, 660), 'illustration', font=F_SMALL, fill=A(GREY, 0.7), anchor='rt')
    a3 = ramp(t, 4.8, 5.2)
    if a3 > 0:
        card(d, 610, 370, 1310, 490, a3)
        text_c(d, (W / 2, 430), 'VERY SIMILAR', F_MED, A(WHITE, a3))
    a4 = ramp(t, 8.0, 8.4)
    if a4 > 0:
        card(d, 260, 700, 1660, 800, a4)
        text_c(d, (W / 2, 750), 'ICEQUAKES FROM LARGE, CRACKING ICEBERGS', F_MED, A(AMBER, a4))
    top_label(img, 'CHAPTER 7 · THE ANSWER')
    return img

CAP20 = [(0, 4.5, 'And some of the icequakes they recorded looked very much like the Bloop.', ['very', 'much', 'Bloop.']),
         (4.5, 8.0, 'Their spectrograms were very similar.', ['spectrograms', 'similar.']),
         (8.0, 10.5, "NOAA's conclusion: the 1997 sounds were consistent with icequakes…", ['icequakes…']),
         (10.5, 13.0, '…made by large icebergs as they crack and fracture.', ['icebergs', 'crack', 'fracture.'])]


# 21. source zone
P21 = Polar((960, 900), 1250, -120)

def c21(t):
    img = polar_map(P21)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text(P21.xy(-110, -78), 'ANTARCTICA', font=F_LABEL, fill=(150, 165, 190), anchor='mm')
    d.text(P21.xy(-70, -46), 'SOUTH\nAMERICA', font=F_SMALL, fill=(130, 145, 170), anchor='mm', align='center')
    k = ease(ramp(t, 0.5, 4.5))
    lons = np.linspace(-58, -190, 140)
    lats = np.interp(lons, [-190, -175, -150, -120, -95, -75, -62, -58], [-71.3, -72, -74, -72.5, -70.5, -68.5, -64, -63])
    n = max(2, int(k * len(lons)))
    x, y = P21.xy(lons[:n], lats[:n])
    d.line(list(zip(x.tolist(), y.tolist())), fill=A(AMBER, 0.85), width=14, joint='curve')
    a1 = ramp(t, 0.4, 0.8)
    bx, by = P21.xy(-58, -63)
    d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=A(WHITE, a1))
    d.text((bx + 20, by - 20), 'BRANSFIELD STRAIT', font=F_SMALL, fill=A(WHITE, a1), anchor='ls')
    a2 = ramp(t, 4.0, 4.4)
    rx, ry = P21.xy(-178, -75)
    d.text((rx + 30, ry + 6), 'ROSS SEA', font=F_SMALL, fill=A(WHITE, a2), anchor='lm')
    a3 = ramp(t, 6.0, 6.4)
    cx, cy = P21.xy(-189.8, -71.3)
    if a3 > 0:
        rings(d, cx, cy, t, 6.0, speed=120, n=3, gap=0.4, life=1.6, col=CYAN, width=4)
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=A(CYAN, a3))
        d.text((cx - 20, cy - 16), 'CAPE ADARE', font=F_SMALL, fill=A(CYAN, a3), anchor='rs')
    sx, sy = P21.xy(*SRC)
    a4 = ramp(t, 1.0, 1.4)
    d.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], outline=A(GREY, a4), width=3)
    d.text((sx + 18, sy), 'first estimate', font=F_SMALL, fill=A(GREY, a4), anchor='lm')
    a5 = ramp(t, 10.0, 10.4)
    if a5 > 0:
        card(d, 80, 140, 740, 250, a5)
        text_c(d, (410, 195), 'BY 2012: ICE, NOT A MONSTER', F_LABEL, A(AMBER, a5))
    top_label(img, 'WHERE THE BLOOP CAME FROM')
    return img

CAP21 = [(0, 2.0, 'From the direction the sound arrived…', ['direction']),
         (2.0, 4.5, '…the icebergs were most likely between Bransfield Strait and the Ross Sea…', ['Bransfield', 'Strait', 'Ross', 'Sea…']),
         (4.5, 8.5, '…or possibly at Cape Adare, a place well known for the sounds of ice.', ['Cape', 'Adare,', 'ice.']),
         (8.5, 12.0, 'By 2012, NOAA’s icequake explanation had replaced the monster theories.', ['2012,', 'icequake', 'replaced'])]


# 22. how ice reached the equator
def c22(t):
    img, d = new()
    for i in range(150, 800, 6):
        k = (i - 150) / 650
        d.rectangle([0, i, W, i + 6], fill=(int(lerp(22, 6, k)), int(lerp(62, 18, k)), int(lerp(96, 40, k))))
    d.rectangle([0, 800, W, VB], fill=(26, 24, 30))
    d.polygon([(0, 150), (230, 150), (260, 240), (200, 520), (0, 560)], fill=ICE_UW)
    d.polygon([(0, 90), (220, 90), (250, 150), (0, 150)], fill=ICE)
    hydrophone(d, 1740, 400, floor=800, lit=0.5 + 0.5 * math.sin(t * 4) if t > 7.5 else 0.0)
    d.text((140, 590), 'ANTARCTICA', font=F_LABEL, fill=WHITE, anchor='mt')
    d.text((1740, 120), 'NEAR THE EQUATOR', font=F_LABEL, fill=CYAN, anchor='mt')
    k = ramp(t, 1.0, 7.5)
    xs = np.linspace(260, 1720, 400)
    n = int(k * 400)
    if n > 1:
        yy = 400 + 110 * np.sin((xs[:n] - 260) / 140) * np.exp(-(xs[:n] - 260) / 3000) - 0 * xs[:n]
        yy = yy + np.interp(xs[:n], [260, 600], [-60, 0])
        d.line(list(zip(xs[:n].tolist(), yy.tolist())), fill=AMBER, width=5)
    a = ramp(t, 4.0, 4.4)
    d.line([300, 700, 1680, 700], fill=A(WHITE, a), width=3)
    card(d, W / 2 - 260, 650, W / 2 + 260, 750, a)
    text_c(d, (W / 2, 700), 'OVER 5,000 km', F_MED, A(AMBER, a))
    top_label(img, 'HOW THE SOUND TRAVELLED SO FAR')
    return img

CAP22 = [(0, 3.5, 'So how could ice near Antarctica be heard by microphones near the equator?', ['ice', 'equator?']),
         (3.5, 7.5, 'Icequakes are powerful, and low sounds travel enormous distances in seawater.', ['powerful,', 'enormous']),
         (7.5, 11.0, 'The same physics that carried a small wartime blast nine hundred miles.', ['same', 'physics']),
         (11.0, 14.0, 'Sounds from breaking ice can travel thousands of kilometres.', ['thousands'])]


# 23. ending
def c23(t):
    img, d = new()
    ocean_section(d, t, surf=420, floor=800)
    for bx, bw, bh, sp in ((260, 240, 90, 6), (900, 380, 140, 4), (1500, 200, 70, 7)):
        iceberg(d, bx + t * sp, 420, bw, bh)
    hydrophone(d, 1240, 650, floor=800, lit=0.5 + 0.5 * math.sin(t * 3))
    a = ramp(t, 0.5, 1.0) * (1 - ramp(t, 7.5, 8.0))
    if a > 0:
        card(d, 480, 130, 1440, 250, a)
        text_c(d, (W / 2, 190), 'MORE ICEQUAKES AS THE PLANET WARMS', F_LABEL, A(CYAN, a))
    a2 = ramp(t, 8.0, 8.4) * (1 - ramp(t, 13.6, 14.0))
    if a2 > 0:
        card(d, 400, 130, 1520, 260, a2)
        text_c(d, (W / 2, 195), 'THE MONSTER WAS THE ICE', F_MED, A(AMBER, a2))
    top_label(img, 'STILL LISTENING', 1 - ramp(t, 13.6, 14.0))
    a3 = ramp(t, 14.0, 14.5)
    if a3 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(170 * a3)))
        text_c(d, (W / 2, 380), 'FOLLOW', F_HUGE, A(WHITE, a3))
        text_c(d, (W / 2, 500), 'for more unexplained history', F_MED, A(AMBER, a3))
    return img

CAP23 = [(0, 3.0, 'NOAA notes that as the planet warms, more and more icequakes happen every year.', ['warms,', 'more', 'icequakes']),
         (3.0, 6.0, 'Dziak suspects that as the ice melts, the oceans themselves could get louder.', ['melts,', 'louder.']),
         (6.0, 9.5, "The sea monster of 1997 was the sound of Antarctica's ice, breaking apart.", ['monster', "Antarctica's", 'ice,']),
         (9.5, 12.0, 'And down in the deep, the ice is still talking.', ['still', 'talking.'])]


SCENES = [
    ('c01', c01, 15.0, CAP01), ('c02', c02, 5.5, CAP02), ('c03', c03, 15.0, CAP03), ('c04', c04, 14.5, CAP04),
    ('c05', c05, 12.0, CAP05), ('c06', c06, 11.0, CAP06), ('c07', c07, 9.5, CAP07), ('c08', c08, 7.5, CAP08),
    ('c09', c09, 13.0, CAP09), ('c10', c10, 17.5, CAP10), ('c11', c11, 8.5, CAP11), ('c12', c12, 12.5, CAP12), ('c12b', c12b, 9.0, CAP12b),
    ('c13', c13, 10.0, CAP13), ('c14', c14, 12.0, CAP14), ('c15', c15, 11.0, CAP15), ('c16', c16, 14.0, CAP16),
    ('c17', c17, 17.5, CAP17), ('c18', c18, 14.5, CAP18), ('c19', c19, 14.5, CAP19), ('c20', c20, 13.0, CAP20),
    ('c21', c21, 13.0, CAP21), ('c22', c22, 14.0, CAP22), ('c23', c23, 16.0, CAP23),
]

SPOKEN = {
    'In 1997, underwater microphones in the Pacific Ocean recorded a sound that nobody could explain.':
        'In nineteen ninety-seven, underwater microphones in the Pacific Ocean recorded a sound that nobody could explain.',
    'It was ultra-low, extremely loud, and it reached sensors more than five thousand kilometres away.':
        'It was ultra low, extremely loud, and it reached sensors more than five thousand kilometres away.',
    'Some people wondered if it came from something alive: something huge, hiding in the deep.':
        'Some people wondered if it came from something alive. Something huge, hiding in the deep.',
    'The layer became known as the SOFAR channel: sound fixing and ranging.':
        'The layer became known as the so-far channel: sound fixing, and ranging.',
    '…set off about nine hundred miles away.': 'set off about nine hundred miles away.',
    'During the Cold War, the US Navy used this channel to listen for submarines…':
        'During the Cold War, the U.S. Navy used this channel to listen for submarines,',
    '…with a secret network of hydrophones called SOSUS.': 'with a secret network of hydrophones, called so-sus.',
    'From 1991, NOAA scientists began listening too, for undersea earthquakes and volcanoes.':
        'From nineteen ninety-one, Noah scientists began listening too, for undersea earthquakes and volcanoes.',
    "NOAA's Pacific Marine Environmental Laboratory built its own instruments: autonomous hydrophones.":
        "Noah's Pacific Marine Environmental Laboratory built its own instruments: autonomous hydrophones.",
    'Each one hung on a cable above an anchor, floating in the sound channel…':
        'Each one hung on a cable above an anchor, floating in the sound channel,',
    '…and recorded on its own, until a ship came back to collect it.': 'and recorded on its own, until a ship came back to collect it.',
    'In the summer of 1997, the array picked up something new.': 'In the summer of nineteen ninety-seven, the array picked up something new.',
    'It was ultra-low frequency: a deep, rumbling sound.': 'It was ultra low frequency: a deep, rumbling sound.',
    'Played back sixteen times faster, it sounded like one giant bloop.': 'Played back sixteen times faster, it sounded like one giant... bloop.',
    'Comparing those times pointed to a remote corner of the South Pacific, near fifty degrees south…':
        'Comparing those times pointed to a remote corner of the South Pacific, near fifty degrees south,',
    '…west of the tip of South America, and more than five thousand kilometres from the sensors.':
        'west of the tip of South America, and more than five thousand kilometres from the sensors.',
    "Even NOAA's own oceanographer, Christopher Fox, said it had some similarities to animal sounds.":
        "Even Noah's own oceanographer, Christopher Fox, said it had some similarities to animal sounds.",
    'There were clues. On May 19th, 1997, the same array caught another strange sound.':
        'There were clues. On May the nineteenth, nineteen ninety-seven, the same array caught another strange sound.',
    'NOAA traced it to the Antarctic Peninsula: most likely a giant iceberg running aground.':
        'Noah traced it to the Antarctic Peninsula: most likely, a giant iceberg running aground.',
    "In 2001 he said: we're suspecting that it's ice off the coast of Antarctica, in which case it's darn loud.":
        "In two thousand and one, he said: we're suspecting that it's ice off the coast of Antarctica, in which case, it's darn loud.",
    'So in December 2005, a NOAA team led by geophysicist Robert Dziak went south.':
        'So in December two thousand and five, a Noah team led by geophysicist Robert Jack went south.',
    'More followed in the Scotia Sea. Between 2005 and 2009, they listened to the ice.':
        'More followed in the Scotia Sea. Between two thousand and five, and two thousand and nine, they listened to the ice.',
    'These are icequakes. At first, Dziak thought he was hearing a volcano.':
        'These are icequakes. At first, Jack thought he was hearing a volcano.',
    'By 2013, the team had recorded somewhere between five and six thousand of them.':
        'By twenty thirteen, the team had recorded somewhere between five and six thousand of them.',
    'They followed one iceberg, called A53a, to the very end.': 'They followed one iceberg, called A fifty-three A, to the very end.',
    'About fifty-five kilometres long, it drifted out of the Weddell Sea and through Bransfield Strait in 2007.':
        'About fifty-five kilometres long, it drifted out of the Weddell Sea, and through Bransfield Strait, in two thousand and seven.',
    'Then, in February 2008, near South Georgia Island, it broke apart.':
        'Then, in February two thousand and eight, near South Georgia Island, it broke apart.',
    "NOAA's conclusion: the 1997 sounds were consistent with icequakes…":
        "Noah's conclusion: the nineteen ninety-seven sounds were consistent with icequakes,",
    '…made by large icebergs as they crack and fracture.': 'made by large icebergs, as they crack and fracture.',
    'From the direction the sound arrived…': 'From the direction the sound arrived,',
    '…the icebergs were most likely between Bransfield Strait and the Ross Sea…':
        'the icebergs were most likely between Bransfield Strait and the Ross Sea,',
    '…or possibly at Cape Adare, a place well known for the sounds of ice.': 'or possibly at Cape Adair, a place well known for the sounds of ice.',
    'By 2012, NOAA’s icequake explanation had replaced the monster theories.':
        "By twenty twelve, Noah's icequake explanation had replaced the monster theories.",
    'NOAA notes that as the planet warms, more and more icequakes happen every year.':
        'Noah notes that as the planet warms, more and more icequakes happen every year.',
    "The sea monster of 1997 was the sound of Antarctica's ice, breaking apart.":
        "The sea monster of nineteen ninety-seven was the sound of Antarctica's ice, breaking apart.",
    "NOAA's own list of ocean sounds simply said: the origin of the sound is unknown.":
        "Noah's own list of ocean sounds simply said: the origin of the sound is unknown.",
    'In 2002, the magazine New Scientist put the question plainly.': 'In two thousand and two, the magazine New Scientist put the question plainly.',
    'Dziak said: it surprised me how much energy was being released.': 'Jack said: it surprised me how much energy was being released.',
    'Dziak suspects that as the ice melts, the oceans themselves could get louder.': 'Jack suspects that as the ice melts, the oceans themselves could get louder.',
    'From King George Island, an icebreaker carried seven hydrophones…': 'From King George Island, an icebreaker carried seven hydrophones,',
    'Is it even remotely possible that some creature bigger than any whale…': 'Is it even remotely possible, that some creature bigger than any whale,',
    '…is lurking in the ocean depths?': 'is lurking in the ocean depths?',
}


def SFX(tr, G):
    # natural sounds only: wind, ocean waves, deep rumble, ice cracking and splitting, distant blast
    tr.wind([(0, 0.5), (G('c02', 0), 0.5), (G('c03', 0), 0.25), (G('c08', 0), 0.35), (G('c12', 0), 0.3),
             (G('c15', 0), 0.8), (G('c17', 0), 0.7), (G('c20', 0), 0.3), (G('c23', 0), 0.6),
             (G('c23', 15.0), 0.6), (G('c23', 16.0), 0.0)])
    tr.waves(G('c01', 0), G('c01', 15.0), 0.18)
    tr.rumble(G('c01', 1.0), G('c01', 7.0), 0.45)
    tr.rumble(G('c03', 5.5), G('c03', 12.0), 0.12)
    tr.boom(G('c04', 3.0), 0.5, 3.0)
    tr.rumble(G('c04', 3.0), G('c04', 8.0), 0.15)
    tr.waves(G('c06', 0), G('c06', 11.0), 0.1)
    for tp in (2.0, 4.5, 6.5):
        tr.rumble(G('c08', tp), G('c08', tp + 1.8), 0.3)
    tr.rumble(G('c09', 0.5), G('c09', 5.5), 0.35)
    tr.gurgle(G('c09', 10.8), G('c09', 12.0), 0.3)
    tr.rumble(G('c10', 0.5), G('c10', 8.5), 0.2)
    tr.rumble(G('c11', 5.0), G('c11', 8.0), 0.3)
    tr.rumble(G('c14', 2.0), G('c14', 7.0), 0.2)
    tr.waves(G('c15', 0), G('c15', 11.0), 0.15)
    tr.waves(G('c16', 0), G('c16', 14.0), 0.12)
    tr.snaps(G('c17', 0.8), G('c17', 3.0), 30, 0.25)
    tr.boom(G('c17', 3.0), 0.8, 4.0)
    tr.waves(G('c17', 3.5), G('c17', 14.5), 0.2)
    tr.rumble(G('c18', 8.0), G('c18', 11.0), 0.18)
    tr.snaps(G('c18', 10.6), G('c18', 11.4), 20, 0.2)
    tr.boom(G('c18', 11.0), 0.55, 3.0)
    tr.rumble(G('c19', 1.0), G('c19', 6.0), 0.2)
    tr.rumble(G('c22', 1.0), G('c22', 7.5), 0.2)
    tr.waves(G('c23', 0), G('c23', 16.0), 0.2)
