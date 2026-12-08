"""Episode: The Dyatlov Pass incident, 1959, and what science now says (the 2021 slab-avalanche study).
Visuals: a torn ridge tent half-buried in snow, a map of the northern Urals, the mountain, a slope diagram,
a case file, a snow-slope cross-section with the tent cut and a sliding slab, a particle simulation.
Drawn scenes only (no free photo of the pass without people was found).
No people, no figures, no bodies, no animals or birds: the hikers are only ever a number and a dashed track."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 90, 70)
SNOW = (150, 164, 190)
SNOW_HI = (190, 202, 224)
SNOW_SH = (96, 110, 140)
CANVAS = (112, 104, 88)
CANVAS_D = (78, 72, 62)
ROCK = (52, 50, 56)
PASS = (59.45, 61.75)  # Dyatlov Pass, lon/lat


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


def pop(t, t0, size, dur=0.25):
    """Font that starts 40% larger and settles: a punchy entrance."""
    sc = 1 + 0.4 * (1 - ease(ramp(t, t0, t0 + dur)))
    return font('InterDisplay-Black.otf', int(size * sc))


def night_sky(img, t, ymax=900, moon=(860, 300)):
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(0, ymax, 6):
        k = y / ymax
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(7, 22, k)), int(lerp(11, 30, k)), int(lerp(20, 52, k))))
    draw_stars(d, t, 0.8, ymax=ymax)
    if moon:
        arr = to_arr(img)
        glow(arr, *moon, 90, (120, 150, 200), 0.5)
        glow(arr, *moon, 34, (230, 235, 245), 1.8)
        img = to_img(arr)
    return img


_rs = np.random.default_rng(21)
FLAKES = np.c_[_rs.uniform(0, W, 260), _rs.uniform(0, 1300, 260), _rs.uniform(0.5, 1.0, 260), _rs.uniform(1.5, 4.0, 260)]


def blowing_snow(d, t, speed=520, a=1.0, ymax=1300):
    for x0, y0, v, r in FLAKES:
        x = (x0 - t * speed * v) % (W + 80) - 40
        y = (y0 + t * speed * 0.22 * v + 18 * math.sin(t * 3 + x0)) % ymax
        d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 240, 250, int(170 * a * v)))


# ---------- the tent: a long ridge tent, side view, half buried ----------
def tent(img, cx, cy, s, cut=0.0, flat=0.0):
    d = ImageDraw.Draw(img, 'RGBA')
    h = 200 * s * (1 - 0.75 * flat)
    A, B = (cx - 380 * s, cy), (cx - 200 * s, cy)
    P = (cx - 290 * s, cy - h)
    Q, R = (cx + 300 * s, cy - h * 0.93), (cx + 390 * s, cy)
    d.polygon([A, B, P], fill=CANVAS_D)
    d.polygon([P, Q, R, B], fill=CANVAS)
    d.line([P, Q], fill=(140, 130, 110), width=max(2, int(4 * s)))
    # seams
    for u in (0.25, 0.5, 0.75):
        d.line([(lerp(P[0], Q[0], u), lerp(P[1], Q[1], u)), (lerp(B[0], R[0], u), lerp(B[1], R[1], u))], fill=(96, 90, 76), width=2)

    def pt(u, v):
        top = (lerp(P[0], Q[0], u), lerp(P[1], Q[1], u))
        bot = (lerp(B[0], R[0], u), lerp(B[1], R[1], u))
        return lerp(top[0], bot[0], v), lerp(top[1], bot[1], v)
    if cut > 0:
        # a long slash, opened from inside
        us = np.linspace(0.22, 0.22 + 0.5 * min(cut, 1), 14)
        jag = [0.0, 0.03, -0.02, 0.025, -0.03, 0.02, -0.01, 0.03, -0.02, 0.01, -0.025, 0.02, 0.0, 0.0]
        w = 0.06 * min(1, cut * 1.3)
        upper = [pt(u, 0.32 + 0.35 * (u - 0.22) + j - w * math.sin(math.pi * i / 13)) for i, (u, j) in enumerate(zip(us, jag))]
        lower = [pt(u, 0.32 + 0.35 * (u - 0.22) + j + w * math.sin(math.pi * i / 13)) for i, (u, j) in enumerate(zip(us, jag))]
        d.polygon(upper + lower[::-1], fill=(10, 9, 9))
        d.line(upper, fill=AMBER + (200,), width=max(2, int(4 * s)))
        d.line(lower, fill=AMBER + (140,), width=max(2, int(3 * s)))
    # snow drifted over the base and the roof
    mound = [(cx - 470 * s, cy + 30 * s)]
    for i in range(13):
        x = lerp(cx - 470 * s, cx + 480 * s, i / 12)
        y = cy - (40 + 25 * math.sin(i * 1.7)) * s - 60 * s * math.sin(math.pi * i / 12) * (0.4 + flat)
        mound.append((x, y))
    mound.append((cx + 480 * s, cy + 30 * s))
    d.polygon(mound, fill=SNOW)
    d.line(mound[1:-1], fill=SNOW_HI, width=max(2, int(5 * s)))
    d.polygon([P, (P[0] + 120 * s, P[1] + 10 * s), (P[0] + 60 * s, P[1] + 30 * s)], fill=SNOW_HI)
    return img


def snow_ground(img, y_left, y_right, ybot=H):
    d = ImageDraw.Draw(img, 'RGBA')
    d.polygon([(0, y_left), (W, y_right), (W, ybot), (0, ybot)], fill=SNOW_SH)
    for i in range(30):
        k = min(i / 14, 1.0)
        d.polygon([(0, y_left + 40 * i), (W, y_right + 40 * i), (W, y_right + 40 * i + 40), (0, y_left + 40 * i + 40)],
                  fill=(int(lerp(120, 34, k)), int(lerp(134, 44, k)), int(lerp(162, 68, k))))


def far_ridge(d, y0, col=(44, 54, 78), seed=2):
    rng = np.random.default_rng(seed)
    pts = [(0, H)]
    for i in range(11):
        pts.append((i * W / 10, y0 - rng.uniform(0, 90)))
    pts.append((W, H))
    d.polygon(pts, fill=col)


# ---------- S1: hook ----------
def s1(t):
    img = night_sky(Image.new('RGB', (W, H), BG), t, 760, None)
    d = ImageDraw.Draw(img, 'RGBA')
    far_ridge(d, 690)
    snow_ground(img, 800, 900)
    s = 1.12 + 0.05 * t
    img = tent(img, 540, 930, s, cut=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    blowing_snow(d, t, 640)
    if t < 2.6:
        f = fit_font(d, 'CUT FROM INSIDE', 1000, 150)
        shadow_text(d, (W / 2, 330), 'CUT FROM INSIDE', f, WHITE)
        shadow_text(d, (W / 2, 455), 'THE TENT · 1959', F_MED, AMBER)
    else:
        shadow_text(d, (W / 2, 330), '9 HIKERS', pop(t, 2.6, 150), WHITE)
        shadow_text(d, (W / 2, 455), 'NONE SURVIVED', F_MED, RED, ramp(t, 2.7, 2.9))
    top_label(img, 'UNEXPLAINED FILES #15')
    return img

CAPS1 = [(0, 5.0, 'In 1959, nine hikers slashed their tent open from the inside.', ['1959,', 'nine', 'slashed', 'inside.'])]


# ---------- S2: map of the northern Urals ----------
URAL = [(66.0, 68.4), (65.0, 67.2), (63.5, 66.0), (62.0, 65.0), (60.2, 63.6), (59.5, 62.4), (59.45, 61.75), (59.3, 60.6),
        (59.4, 59.3), (59.6, 58.0), (59.1, 56.6), (58.6, 55.2), (58.9, 53.8), (58.4, 52.3)]


def s2(t):
    img = Image.new('RGB', (W, H), BG)
    k = ease(ramp(t, 0.0, 4.2))
    sc = 13 * (64 / 13) ** k
    cam = Cam(lerp(52, PASS[0], k), lerp(60.0, PASS[1], k), sc)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    pts = [tuple(map(float, cam.xy(lo, la))) for lo, la in URAL]
    d.line(pts, fill=(150, 120, 90), width=10)
    for x, y in pts:
        d.polygon([(x - 16, y + 10), (x + 16, y + 10), (x, y - 18)], fill=(190, 160, 120))
    mx, my = map(float, cam.xy(37.62, 55.75))
    if -50 < mx < W + 50:
        d.ellipse([mx - 9, my - 9, mx + 9, my + 9], fill=WHITE)
        d.text((mx + 18, my), 'MOSCOW', font=F_SMALL, fill=WHITE, anchor='lm')
    ux, uy = map(float, cam.xy(61.2, 64.2))
    d.text((ux + 20, uy), 'URAL MOUNTAINS', font=F_SMALL, fill=(220, 190, 150), anchor='lm')
    px, py = map(float, cam.xy(*PASS))
    q = (t % 0.8) / 0.8
    r = 26 + 50 * q
    d.ellipse([px - r, py - r, px + r, py + r], outline=AMBER + (int(255 * (1 - q)),), width=6)
    d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=AMBER)
    d.text((px - 30, py - 40), 'DYATLOV PASS', font=F_LABEL, fill=AMBER, anchor='rm')
    shadow_text(d, (W / 2, 300), 'NORTHERN URALS', F_MED, WHITE)
    shadow_text(d, (W / 2, 385), 'NIGHT OF 1–2 FEBRUARY 1959', F_LABEL, AMBER)
    top_label(img, 'RUSSIA')
    return img

CAPS2 = [(0, 5.0, "One February night, high in Russia's northern Ural Mountains.", ['February', 'night,', 'Ural'])]


# ---------- S3: the mountain's name ----------
def s3(t):
    img = night_sky(Image.new('RGB', (W, H), BG), t, 900, (170, 700))
    d = ImageDraw.Draw(img, 'RGBA')
    far_ridge(d, 820, (34, 42, 64), 5)
    z = 1 + 0.06 * t
    pts = []
    for i in range(41):
        x = lerp(-200, W + 200, i / 40)
        u = (x - 540) / (560 * z)
        y = 1180 - 420 * z * math.exp(-u * u * 1.6) - 10 * math.sin(i * 2.3)
        pts.append((x, y))
    d.polygon([(-200, H)] + pts + [(W + 200, H)], fill=SNOW_SH)
    d.line(pts, fill=SNOW_HI, width=6)
    d.rectangle([0, 1180, W, H], fill=(40, 52, 78))
    blowing_snow(d, t, 420, 0.8)
    NAME = 'KHOLAT SYAKHL'
    n = int(min(len(NAME), 1 + t / 0.09))
    shadow_text(d, (W / 2, 330), NAME[:n], fit_font(d, NAME, 980, 130), WHITE)
    a = ramp(t, 1.6, 1.8)
    if a > 0:
        shadow_text(d, (W / 2, 470), '“DEAD MOUNTAIN”', pop(t, 1.6, 110), RED, a)
        shadow_text(d, (W / 2, 570), 'IN THE LOCAL MANSI LANGUAGE', F_LABEL, AMBER, ramp(t, 2.0, 2.2))
    top_label(img, "THE MOUNTAIN'S NAME")
    return img

CAPS3 = [(0, 4.5, 'The local name for this mountain means Dead Mountain.', ['Dead', 'Mountain.'])]


# ---------- S4: the escape downhill ----------
T0, T1 = (190, 600), (880, 1090)


def s4(t):
    img = night_sky(Image.new('RGB', (W, H), BG), t, 700, None)
    d = ImageDraw.Draw(img, 'RGBA')
    far_ridge(d, 560, (34, 42, 64), 7)
    d.polygon([(0, 520), (W, 1010), (W, H), (0, H)], fill=SNOW_SH)
    d.line([(0, 520), (W, 1010)], fill=SNOW_HI, width=5)
    # forest edge with the old cedar (plants are fine)
    for i, x in enumerate((760, 820, 990, 1040, 1080, 940)):
        base = 520 + 490 * x / W + 30
        conifer(d, x, base, 150 + 40 * (i % 3), (24, 44, 40))
    conifer(d, T1[0], T1[1] + 20, 260, (30, 58, 48))
    d.text((T1[0] - 30, T1[1] + 60), 'CEDAR · FOREST EDGE', font=F_SMALL, fill=(150, 210, 170), anchor='rm')
    # tent, small, at the top
    img = tent(img, T0[0], T0[1] - 6, 0.25, cut=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((T0[0] - 40, T0[1] - 90), 'TENT', font=F_SMALL, fill=AMBER, anchor='lm')
    # dashed track
    k = ease(ramp(t, 0.3, 3.6))
    for j in range(40):
        q0, q1 = j / 40, (j + 0.5) / 40
        if q0 > k:
            break
        x0, y0 = lerp(T0[0] + 90, T1[0] - 40, q0), lerp(T0[1] + 30, T1[1] - 10, q0) + 14 * math.sin(q0 * 9)
        x1, y1 = lerp(T0[0] + 90, T1[0] - 40, min(q1, k)), lerp(T0[1] + 30, T1[1] - 10, min(q1, k)) + 14 * math.sin(min(q1, k) * 9)
        d.line([x0, y0, x1, y1], fill=WHITE, width=6)
    km = lerp(0, 1.5, k)
    shadow_text(d, (W / 2, 290), f'≈{km:.1f} KM', F_HUGE, WHITE)
    shadow_text(d, (W / 2, 390), 'DOWNHILL, IN THE DARK', F_LABEL, AMBER)
    a1 = ramp(t, 3.0, 3.2)
    if a1 > 0:
        shadow_text(d, (330, 840), 'SOME IN', pop(t, 3.0, 64), RED, a1)
        shadow_text(d, (330, 910), 'ONLY SOCKS', pop(t, 3.0, 64), RED, a1)
    a2 = ramp(t, 3.9, 4.1)
    if a2 > 0:
        shadow_text(d, (330, 1010), 'DOWN TO −30°C', F_MED, WHITE, a2)
    blowing_snow(d, t, 560, 0.7)
    top_label(img, 'THE ESCAPE')
    return img

CAPS4 = [(0, 5.5, 'They fled downhill into deep cold, some in only socks.', ['fled', 'downhill', 'socks.'])]


# ---------- S5: what the searchers found ----------
_rc = np.random.default_rng(8)


def crack_path(seed, x0, y0, n=22, step=46):
    r = np.random.default_rng(seed)
    pts, x, y, a = [(x0, y0)], x0, y0, r.uniform(-0.3, 0.3)
    for _ in range(n):
        a += r.uniform(-0.7, 0.7)
        x += step * math.cos(a)
        y += step * math.sin(a) * 0.7 + 8
        pts.append((x, y))
    return pts

CRACKS = [crack_path(s, 540, 760) for s in (1, 2, 3, 4)]
CRACKS = [[(540 + (x - 540) * sg, min(max(y, 640), 1220)) for x, y in c] for c, sg in zip(CRACKS, (1, -1, 1, -1))]


def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 600, W, 1250], fill=(70, 84, 112))
    for i in range(12):
        d.line([(0, 610 + i * 55), (W, 600 + i * 55 + 20 * math.sin(i))], fill=(84, 98, 128), width=3)
    # timeline
    d.line([140, 300, 940, 300], fill=(90, 104, 130), width=4)
    a1 = ramp(t, 0.0, 0.2)
    d.ellipse([140 - 14, 300 - 14, 140 + 14, 300 + 14], fill=AMBER)
    d.text((140, 350), '26 FEB 1959', font=F_LABEL, fill=AMBER, anchor='lm')
    d.text((140, 395), 'TENT FOUND', font=F_SMALL, fill=WHITE, anchor='lm')
    kk = ease(ramp(t, 0.6, 1.6))
    d.line([140, 300, lerp(140, 940, kk), 300], fill=AMBER, width=6)
    if kk > 0.98:
        d.ellipse([940 - 14, 300 - 14, 940 + 14, 300 + 14], fill=AMBER)
        d.text((940, 350), 'MONTHS LATER', font=F_LABEL, fill=AMBER, anchor='rm')
        d.text((940, 395), 'THE LAST FOUR, IN A RAVINE', font=F_SMALL, fill=WHITE, anchor='rm')
    # cracks spreading through the ice
    kc = ease(ramp(t, 1.8, 3.4))
    for c in CRACKS:
        n = int(len(c) * kc)
        if n > 1:
            d.line(c[:n], fill=(20, 24, 34), width=9)
            d.line(c[:n], fill=(200, 220, 245), width=2)
    for i, (w_, t0) in enumerate((('BROKEN RIBS', 2.0), ('FRACTURED SKULLS', 2.8))):
        a = ramp(t, t0, t0 + 0.15)
        if a > 0:
            shadow_text(d, (W / 2, 620 + i * 130), w_, pop(t, t0, 96), RED, a)
    top_label(img, 'WHAT SEARCHERS FOUND')
    return img

CAPS5 = [(0, 5.0, 'Some were later found with broken ribs and fractured skulls.', ['broken', 'ribs', 'fractured', 'skulls.'])]


# ---------- S6: the official answer, then the theories ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sw = 3.0
    if t < sw:
        # a case file
        x0, y0, x1, y1 = 170, 520, 910, 1140
        d.rounded_rectangle([x0 + 20, y0 - 50, x0 + 300, y0 + 20], 14, fill=(170, 140, 90))
        d.rounded_rectangle([x0, y0, x1, y1], 18, fill=(196, 164, 108))
        d.text((x0 + 50, y0 + 60), 'CRIMINAL CASE · SVERDLOVSK · 1959', font=F_SMALL, fill=(90, 70, 40), anchor='lm')
        for i in range(8):
            ln = 0.5 + 0.45 * ((i * 37) % 10) / 10
            d.rounded_rectangle([x0 + 50, y0 + 130 + i * 52, x0 + 50 + (x1 - x0 - 100) * ln, y0 + 150 + i * 52], 6, fill=(150, 124, 80))
        a = ramp(t, 1.0, 1.1)
        if a > 0:
            sc = 1 + 0.6 * (1 - ease(ramp(t, 1.0, 1.25)))
            f = font('InterDisplay-Black.otf', int(120 * sc))
            stamp = Image.new('RGBA', (900, 260), (0, 0, 0, 0))
            sd = ImageDraw.Draw(stamp)
            sd.rounded_rectangle([20, 20, 880, 240], 20, outline=RED + (230,), width=12)
            sd.text((450, 130), 'CASE CLOSED', font=f, fill=RED + (230,), anchor='mm')
            stamp = stamp.rotate(12, expand=True, resample=Image.BICUBIC)
            img.paste(stamp, (int(540 - stamp.width / 2), int(860 - stamp.height / 2)), stamp)
            d = ImageDraw.Draw(img, 'RGBA')
        shadow_text(d, (W / 2, 300), '“A COMPELLING', F_MED, AMBER)
        shadow_text(d, (W / 2, 385), 'NATURAL FORCE”', F_MED, AMBER)
        top_label(img, 'THE OFFICIAL ANSWER')
        return img
    tt = t - sw
    draw_stars(d, t, 0.5, ymax=1180)
    words = ['MISSILE TEST?', 'RADIATION?', 'UFO?', 'YETI?']
    for i, w_ in enumerate(words):
        t0 = i * 0.45
        a = ramp(tt, t0, t0 + 0.12)
        if a > 0:
            shadow_text(d, (W / 2, 420 + i * 150), w_, pop(tt, t0, 110, 0.2), WHITE if i % 2 else CYAN, a)
    top_label(img, 'THE THEORIES')
    return img

CAPS6 = [(0, 5.0, 'Soviet investigators blamed a compelling natural force.', ['Soviet', 'compelling', 'natural', 'force.'])]


# ---------- the cross-section used by S7 and S8 ----------
SL = 500 / 1080  # slope, about 25 degrees


Y0 = 680
def yg(x): return Y0 + SL * x         # ground
def ys(x): return yg(x) - 100          # snow surface
XB = 440                               # back wall of the cut
YP = ys(XB) + 70                       # platform level
XJ = (YP - (Y0 - 100)) / SL            # where the platform meets the surface


def section(img, t, cut=1.0, load=0.0, load_x1=XB):
    d = ImageDraw.Draw(img, 'RGBA')
    d.polygon([(0, yg(0)), (W, yg(W)), (W, H), (0, H)], fill=(58, 50, 50))
    for i in range(6):
        d.line([(0, yg(0) + 40 + i * 50), (W, yg(W) + 40 + i * 50)], fill=(70, 60, 58), width=3)
    yc = lerp(ys(XB), YP, cut)
    xj = (yc - (Y0 - 100)) / SL
    snow = [(0, ys(0)), (XB, ys(XB)), (XB, yc), (xj, yc), (W, ys(W)), (W, yg(W)), (0, yg(0))]
    d.polygon(snow, fill=SNOW)
    d.line(snow[:5], fill=SNOW_HI, width=5)
    if load > 0:
        th = 46 * load
        d.polygon([(0, ys(0)), (load_x1, ys(load_x1)), (load_x1, ys(load_x1) - th * lerp(0.7, 1.0, load_x1 / XB)), (0, ys(0) - th * 0.7)], fill=(205, 215, 235))
    # slope angle marker
    ax, ay = 820, yg(820)
    d.arc([ax - 150, ay - 150, ax + 150, ay + 150], 180, 180 + 25, fill=CYAN, width=5)
    d.line([ax - 190, ay, ax, ay], fill=CYAN, width=3)
    d.text((ax - 200, ay + 40), 'SLOPE UNDER 30°', font=F_SMALL, fill=CYAN, anchor='lm')
    return xj


def s7(t):
    img = night_sky(Image.new('RGB', (W, H), BG), t, 1100, None)
    k = ease(ramp(t, 0.6, 2.8))
    section(img, t, cut=k)
    if k > 0.6:
        img = tent(img, 525, YP + 4, 0.26, cut=0.0)
    d = ImageDraw.Draw(img, 'RGBA')
    if k > 0.6:
        d.text((525, YP - 90), 'TENT', font=F_SMALL, fill=AMBER, anchor='mm')
    shadow_text(d, (W / 2, 300), '2021 STUDY', F_HUGE, WHITE)
    shadow_text(d, (W / 2, 400), 'EPFL + ETH ZURICH, SWITZERLAND', F_LABEL, AMBER)
    a = ramp(t, 2.6, 2.9)
    if a > 0:
        d.line([XB - 10, YP - 120, XB - 10, YP], fill=AMBER + (int(255 * a),), width=5)
        shadow_text(d, (300, 1060), 'A FLAT STEP CUT', F_MED, AMBER, a)
        shadow_text(d, (300, 1135), 'INTO THE SLOPE', F_MED, AMBER, a)
    blowing_snow(d, t, 300, 0.4)
    top_label(img, 'A SIMPLER ANSWER')
    return img

CAPS7 = [(0, 6.0, 'In 2021, scientists found a simpler answer: they had cut into the slope.', ['2021,', 'simpler', 'cut', 'slope.'])]


# ---------- S8: wind loads the slope, a small slab breaks loose ----------
def s8(t):
    img = night_sky(Image.new('RGB', (W, H), BG), t, 1100, None)
    load = ease(ramp(t, 0.2, 2.6))
    section(img, t, 1.0, load, 250 if t > 3.0 else XB)
    d = ImageDraw.Draw(img, 'RGBA')
    # wind arrows along the slope
    if t < 3.0:
        for i in range(5):
            q = ((t * 0.9 + i / 5) % 1.0)
            x = lerp(W, 0, q)
            y = ys(x) - 150 - 40 * i
            d.line([x, y, x - 120, y - 120 * SL], fill=CYAN + (170,), width=4)
            d.polygon([(x - 140, y - 140 * SL), (x - 112, y - 112 * SL - 14), (x - 112, y - 112 * SL + 14)], fill=CYAN + (170,))
    # the slab
    slide = ease(ramp(t, 3.4, 4.3))
    th = 46
    x0s = 250
    dx = slide * 190
    flat = ease(ramp(t, 4.0, 4.4))
    img = tent(img, 525, YP + 4, 0.26, flat=flat)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 3.9:
        d.text((525, YP - 90), 'TENT', font=F_SMALL, fill=AMBER, anchor='mm')
    if t > 3.0:
        ca = ramp(t, 3.0, 3.2)
        d.line([x0s, ys(x0s) - th * 0.7, x0s - 6, ys(x0s) + 4], fill=RED + (int(255 * ca),), width=7)

        def bot(x):
            return YP if XB < x < XJ else ys(x)
        xs = np.linspace(x0s + dx, XB + dx, 24)
        top = [(x, bot(x) - th * lerp(0.7, 1.0, (x - x0s - dx) / (XB - x0s))) for x in xs]
        bottom = [(x, bot(x)) for x in xs[::-1]]
        d.polygon(top + bottom, fill=(222, 230, 246))
        d.line(top, fill=RED, width=4)
    if slide > 0.75:
        q = ramp(t, 4.1, 4.6)
        arr = to_arr(img)
        glow(arr, 560, YP - 20, 140, (255, 255, 255), 0.6 * (1 - q))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    hrs = int(lerp(0, 9, ease(ramp(t, 0.2, 2.6))))
    if t < 3.0:
        shadow_text(d, (W / 2, 300), f'+{hrs} HOURS', F_HUGE, WHITE)
        shadow_text(d, (W / 2, 400), 'WIND PILES SNOW ABOVE THE CUT', F_LABEL, CYAN)
    else:
        shadow_text(d, (W / 2, 300), 'A SMALL SLAB', pop(t, 3.0, 120), WHITE)
        shadow_text(d, (W / 2, 400), 'BREAKS LOOSE, ONTO THE TENT', F_LABEL, AMBER, ramp(t, 3.2, 3.4))
    blowing_snow(d, t, 380, 0.5)
    top_label(img, 'HOW IT COULD HAVE HAPPENED')
    return img

CAPS8 = [(0, 6.0, 'Hours later, wind-loaded snow could have sent a small slab onto the tent.', ['Hours', 'later,', 'small', 'slab'])]


# ---------- S9: the simulation, then 2022 ----------
_rp = np.random.default_rng(3)
PART = np.c_[_rp.uniform(0, 1, 900), _rp.uniform(0, 1, 900)]


def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    for gx in range(0, W, 60):
        d.line([gx, 480, gx, 1200], fill=(22, 32, 50), width=1)
    for gy in range(480, 1201, 60):
        d.line([0, gy, W, gy], fill=(22, 32, 50), width=1)
    # a block of snow particles sliding down a simulated slope and breaking up
    d.line([(0, 640), (W, 1140)], fill=GREY, width=4)
    q = ease(ramp(t % 2.6 if t < 2.6 else 2.6, 0.2, 2.4))
    for u, v in PART:
        bx = 120 + u * 300 + q * 520 + q * q * 60 * (v - 0.5) * 4
        by = 640 + SL * bx - 14 - v * 110 * (1 - 0.6 * q) - q * q * 30 * u
        col = (110, 210, 255) if v > 0.5 else (200, 230, 255)
        d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=col)
    if t < 2.8:
        shadow_text(d, (W / 2, 290), 'FROZEN', pop(t, 0.0, 150), WHITE)
        shadow_text(d, (W / 2, 400), "THE FILM'S SNOW CODE, REUSED", F_LABEL, AMBER)
        d.text((W / 2, 1200), '+ CAR-CRASH TEST DATA FOR THE IMPACT', font=F_SMALL, fill=CYAN, anchor='mm')
        top_label(img, 'TESTING THE IDEA')
    else:
        a = ramp(t, 2.8, 2.95)
        d.rectangle([0, 0, W, 470], fill=BG + (255,))
        shadow_text(d, (W / 2, 290), '2022', pop(t, 2.8, 150), WHITE, a)
        shadow_text(d, (W / 2, 400), 'FRESH SLAB AVALANCHES SEEN NEARBY', F_LABEL, AMBER, a)
        top_label(img, 'BACK ON THE MOUNTAIN')
    return img

CAPS9 = [(0, 5.0, 'They modelled it with snow code from the film Frozen.', ['modelled', 'Frozen.'])]


# ---------- S10: loop back to the tent + end ----------
def s10(t):
    img = night_sky(Image.new('RGB', (W, H), BG), t, 760, None)
    d = ImageDraw.Draw(img, 'RGBA')
    far_ridge(d, 690)
    snow_ground(img, 800, 900)
    s = lerp(1.2, 0.95, ease(ramp(t, 0, 5.0)))
    img = tent(img, 540, 930, s, cut=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    blowing_snow(d, t, 700)
    fo = 1 - ramp(t, 5.4, 5.7)
    if t < 2.6:
        shadow_text(d, (W / 2, 330), 'AVALANCHE?', pop(t, 0.2, 140), WHITE, ramp(t, 0.2, 0.35) * fo)
    else:
        f = fit_font(d, 'OR SOMETHING ELSE?', 1000, 120)
        shadow_text(d, (W / 2, 330), 'OR SOMETHING ELSE?', f, WHITE, ramp(t, 2.6, 2.8) * fo)
    top_label(img, 'STILL DEBATED', fo)
    a2 = ramp(t, 5.8, 6.2)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, 5.5, 'Some experts still doubt it. So why did nine hikers cut their way out?', ['doubt', 'nine', 'cut'])]


SCENES = [
    ('s01', s1, 5.0, CAPS1),
    ('s02', s2, 5.0, CAPS2),
    ('s03', s3, 4.5, CAPS3),
    ('s04', s4, 5.5, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 6.0, CAPS7),
    ('s08', s8, 6.0, CAPS8),
    ('s09', s9, 5.0, CAPS9),
    ('s10', s10, 11.5, CAPS10),
]

OUTRO = 'Avalanche, or something else? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'In 1959, nine hikers slashed their tent open from the inside.': 'In nineteen fifty-nine, nine hikers slashed their tent open from the inside.',
    'In 2021, scientists found a simpler answer: they had cut into the slope.': 'In twenty twenty-one, scientists found a simpler answer: they had cut into the slope.',
}


def SFX(tr, G):
    tr.wind([(0, 0.9), (G('s02', 0), 0.4), (G('s03', 0), 0.7), (G('s04', 0), 0.8), (G('s05', 0), 0.35),
             (G('s06', 0), 0.25), (G('s07', 0), 0.5), (G('s08', 0), 0.75), (G('s09', 0), 0.3),
             (G('s10', 0), 0.9), (G('s10', 11.0), 0.3), (G('s10', 11.5), 0.0)])
    tr.whoosh(G('s01', 0.0), G('s01', 1.2), 0.25, 3000, 800)
    tr.rumble(G('s01', 0.0), G('s01', 5.0), 0.15)
    tr.boom(G('s01', 2.6), 0.45)
    tr.whoosh(G('s02', 0.2), G('s02', 4.0), 0.15, 200, 1500)
    tr.boom(G('s03', 1.6), 0.35)
    tr.whoosh(G('s04', 0.3), G('s04', 3.5), 0.12, 300, 1200)
    tr.boom(G('s04', 3.0), 0.3)
    tr.snaps(G('s05', 1.8), G('s05', 3.4), 40, 0.25)
    tr.boom(G('s05', 2.0), 0.3)
    tr.boom(G('s05', 2.8), 0.35)
    tr.boom(G('s06', 1.0), 0.5)
    tr.whoosh(G('s06', 3.0), G('s06', 4.6), 0.12, 500, 2500)
    tr.whoosh(G('s07', 0.6), G('s07', 2.8), 0.1, 2000, 600)
    tr.snaps(G('s08', 3.0), G('s08', 3.3), 12, 0.35)
    tr.rumble(G('s08', 3.2), G('s08', 6.0), 0.5)
    tr.boom(G('s08', 4.1), 0.6)
    tr.whoosh(G('s09', 0.2), G('s09', 2.4), 0.12, 400, 1500)
    tr.boom(G('s09', 2.8), 0.4)
    tr.whoosh(G('s10', 0.0), G('s10', 5.0), 0.15, 1500, 300)
