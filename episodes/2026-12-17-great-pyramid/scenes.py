"""Episode: The Great Pyramid's missing white casing. It once shone white; where did the shell go?
Visuals: a drawn reconstruction of the cased pyramid in the desert, a map of Giza and Tura across the Nile,
a cross-section (rough core, white casing, capstone), a height counter, a timeline of stone robbing, blocks
carried to a generic Cairo skyline, the 1303 earthquake, and two real photos (Wikimedia Commons, CC BY,
both cropped to the pyramid and sky so no people appear). No people, animals or birds. No music.
Facts: National Museums Scotland, Live Science (citing Mark Lehner, Mohamed Megahed, BBC), Smarthistory,
World History Encyclopedia."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 80, 70)
GOLD = (255, 205, 90)
SAND = (214, 182, 128)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-17-great-pyramid')
PHOTO_KHUFU = os.path.join(PH, 'kheops.jpg')
PHOTO_KHAFRE = os.path.join(PH, 'khafre-sw.jpg')

GIZA = (31.134, 29.979)
TURA = (31.285, 29.935)
NILE = [(31.205, 30.30), (31.215, 30.20), (31.225, 30.10), (31.228, 30.04), (31.226, 29.99), (31.236, 29.95),
        (31.248, 29.90), (31.255, 29.84), (31.262, 29.76), (31.27, 29.68)]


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


def label_box(d, y0, y1, a=150):
    d.rounded_rectangle([70, y0, W - 70, y1], radius=30, fill=(0, 0, 0, a))


def headline(d, t, big, sub, t0=0.0, big_size=140, sub_col=AMBER, y=330, a=1.0, big_col=WHITE):
    f = fit_font(d, big, 940, big_size)
    sc = 1 + 0.3 * (1 - ease(ramp(t, t0, t0 + 0.3)))
    f = font('InterDisplay-Black.otf', max(40, int(f.size * sc)))
    shadow_text(d, (W / 2, y), big, f, big_col, a)
    if sub:
        shadow_text(d, (W / 2, y + 115), sub, F_LABEL, sub_col, a)


# ---------- sky and desert ----------
def desert_sky(img, t, horizon, warm=1.0, night=0.0):
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(0, int(horizon), 6):
        k = y / max(horizon, 1)
        top = (lerp(30, 8, night), lerp(60, 12, night), lerp(110, 26, night))
        bot = (lerp(lerp(150, 255, warm), 40, night), lerp(lerp(180, 160, warm), 34, night), lerp(lerp(210, 100, warm), 50, night))
        c = tuple(int(lerp(top[i], bot[i], k ** 1.5)) for i in range(3))
        d.rectangle([0, y, W, y + 6], fill=c)
    if night > 0:
        draw_stars(d, t, night, ymax=int(horizon * 0.7))


def desert(img, horizon, ybot=1300, seed=3):
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(int(horizon), ybot, 6):
        k = (y - horizon) / max(ybot - horizon, 1)
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(190, 120, k)), int(lerp(158, 96, k)), int(lerp(110, 62, k))))
    rng = np.random.default_rng(seed)
    for _ in range(14):
        x, y = rng.uniform(0, W), rng.uniform(horizon + 20, ybot)
        r = rng.uniform(60, 200)
        d.arc([x - r, y - r * 0.15, x + r, y + r * 0.15], 190, 350, fill=(225, 195, 140, 120), width=3)


# ---------- the drawn pyramid ----------
def pyramid(img, cx, base, hw, h, cut=0.0, glint=0.0, t=0.0, shake=0.0, cap_gold=False):
    """Pyramid seen from a corner. cut = fraction of the height (from the base) already stripped of casing:
    0 = fully cased (white), 1 = bare stepped core. glint = sun reflection strength on the lit face."""
    ax, ay = cx + hw * 0.08 + shake, base - h
    L, F, R = (cx - hw + shake, base), (cx + hw * 0.22 + shake, base + hw * 0.06), (cx + hw + shake, base - hw * 0.02)
    m_l = Image.new('L', (W, H), 0)
    m_r = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m_l).polygon([(ax, ay), L, F], fill=255)
    ImageDraw.Draw(m_r).polygon([(ax, ay), F, R], fill=255)
    ml = np.asarray(m_l, np.float32)[..., None] / 255
    mr = np.asarray(m_r, np.float32)[..., None] / 255
    arr = to_arr(img)
    ys = np.arange(H, dtype=np.float32)[:, None, None]
    xs = np.arange(W, dtype=np.float32)[None, :, None]
    # core: sandy with course lines and block joints
    course = max(6.0, h / 70)
    row = np.floor((base - ys) / course)
    line = (((base - ys) % course) < max(1.5, course * 0.18)).astype(np.float32)
    joint = (((xs + row * 37) % (course * 2.6)) < max(1.2, course * 0.12)).astype(np.float32)
    rough = 0.88 + 0.12 * np.sin(row * 2.3 + np.floor((xs + row * 37) / (course * 2.6)) * 1.7)
    core_l = np.array([205, 168, 116], np.float32) * rough * (1 - 0.35 * line) * (1 - 0.25 * joint)
    core_r = np.array([140, 110, 76], np.float32) * rough * (1 - 0.35 * line) * (1 - 0.25 * joint)
    # casing: smooth white limestone
    gy = np.clip((ys - ay) / max(h, 1), 0, 1)
    case_l = np.array([246, 242, 232], np.float32) * (1.0 - 0.06 * gy) + np.zeros_like(xs)
    case_r = np.array([176, 176, 172], np.float32) * (1.0 - 0.05 * gy) + np.zeros_like(xs)
    ycut = base - cut * h
    rng_edge = 6 * np.sin(xs * 0.11) + 4 * np.sin(xs * 0.37 + 1)
    has_case = (ys < ycut + rng_edge).astype(np.float32)
    face_l = case_l * has_case + core_l * (1 - has_case)
    face_r = case_r * has_case + core_r * (1 - has_case)
    arr = arr * (1 - ml - mr) + face_l * ml + face_r * mr
    if cap_gold:
        ch = h * 0.07
        cl = np.array(GOLD, np.float32)
        capm = Image.new('L', (W, H), 0)
        ImageDraw.Draw(capm).polygon([(ax, ay), (lerp(ax, L[0], 0.07), lerp(ay, L[1], 0.07)), (lerp(ax, F[0], 0.07), lerp(ay, F[1], 0.07)), (lerp(ax, R[0], 0.07), lerp(ay, R[1], 0.07))], fill=255)
        cm = np.asarray(capm, np.float32)[..., None] / 255
        arr = arr * (1 - cm) + cl * cm
    if glint > 0:
        gx, gyy = lerp(ax, L[0], 0.42), lerp(ay, L[1], 0.42)
        glow(arr, gx, gyy, hw * 0.35, (255, 250, 230), 0.55 * glint)
        glow(arr, ax, ay + 6, hw * 0.12, (255, 255, 240), 0.9 * glint)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.line([(ax, ay), F], fill=(255, 255, 255, 70) if cut < 0.95 else (90, 70, 50, 120), width=2)
    return img, (ax, ay), L, F, R


# ---------- S1: the hook ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    desert_sky(img, t, 960, warm=0.9)
    desert(img, 960)
    arr = to_arr(img)
    glow(arr, 880, 330, 160, (255, 210, 140), 0.9)
    img = to_img(arr)
    sc = lerp(1.0, 1.08, ease(ramp(t, 0, 6)))
    cut = ease(ramp(t, 3.2, 5.0))
    g = (1 - cut) * (0.8 + 0.4 * math.sin(t * 3.2))
    img, apex, *_ = pyramid(img, 540, 990, 440 * sc, 600 * sc, cut=cut, glint=g, t=t)
    d = ImageDraw.Draw(img, 'RGBA')
    if 0.0 < t < 0.12 or 3.2 < t < 3.32:
        d.rectangle([0, 0, W, 1300], fill=(255, 255, 255, 90))
    label_box(d, 230, 520, 150)
    if t < 3.2:
        f = fit_font(d, 'IT WAS WHITE', 940, 170)
        shadow_text(d, (W / 2, 340), 'IT WAS WHITE', f, WHITE)
        shadow_text(d, (W / 2, 460), 'THE GREAT PYRAMID · 4,500 YEARS AGO', F_LABEL, AMBER)
    else:
        f0 = fit_font(d, 'WHERE DID IT GO?', 900, 130)
        sc2 = 1 + 0.15 * (1 - ease(ramp(t, 3.2, 3.5)))
        shadow_text(d, (W / 2, 340), 'WHERE DID IT GO?', font('InterDisplay-Black.otf', int(f0.size * sc2 / 1.15)), CYAN)
        shadow_text(d, (W / 2, 460), 'ITS SMOOTH WHITE SHELL VANISHED', F_LABEL, AMBER)
    d.text((W / 2, 1110), 'RECONSTRUCTION · ILLUSTRATION', font=F_SMALL, fill=(255, 255, 255, 150), anchor='mm')
    top_label(img, 'UNEXPLAINED FILES #23')
    return img

CAPS1 = [(0, 3.2, 'The Great Pyramid was once smooth, white and shining.', ['white', 'shining.']),
         (3.2, 6.0, 'So where did its shell go?', ['shell', 'go?'])]


# ---------- S2: map, Giza and Tura ----------
def P(cam, ll):
    x, y = cam.xy(*ll)
    return float(x), float(y)


def s2(t):
    k = ease(ramp(t, 0, 3.0))
    cam = Cam(lerp(31.22, 31.21, k), lerp(30.02, 29.96, k), lerp(1500, 3200, k), cy=820)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    pts = [P(cam, p) for p in NILE]
    riv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(riv).line(pts, fill=(60, 140, 210, 255), width=int(lerp(14, 26, k)))
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rectangle([0, 520, W, 1250], fill=255)
    for i in range(40):
        ImageDraw.Draw(m).rectangle([0, 520 + i, W, 520 + i], fill=int(255 * i / 40))
        ImageDraw.Draw(m).rectangle([0, 1250 - i, W, 1250 - i], fill=int(255 * i / 40))
    rm = Image.fromarray((np.asarray(riv)[..., 3].astype(np.float32) * np.asarray(m, np.float32) / 255).astype(np.uint8))
    img.paste(riv, (0, 0), rm)
    d = ImageDraw.Draw(img, 'RGBA')
    gx, gy = P(cam, GIZA)
    for i in range(2):
        q = (t * 0.7 + i * 0.5) % 1.0
        r = 16 + 110 * q
        d.ellipse([gx - r, gy - r, gx + r, gy + r], outline=AMBER + (int(230 * (1 - q)),), width=4)
    d.ellipse([gx - 11, gy - 11, gx + 11, gy + 11], fill=AMBER)
    d.text((gx - 24, gy + 50), 'GIZA', font=F_MED, fill=WHITE, anchor='rm')
    if True:
        a = ramp(t, 1.4, 1.8)
        tx, ty = P(cam, TURA)
        d.ellipse([tx - 10, ty - 10, tx + 10, ty + 10], fill=CYAN + (int(255 * a),))
        d.text((tx + 10, ty + 60), 'TURA', font=F_MED, fill=CYAN + (int(255 * a),), anchor='mm')
        d.text(((gx + pts[5][0]) / 2 + 40, gy - 90), 'NILE', font=F_SMALL, fill=(140, 200, 255, int(255 * a)), anchor='mm')
        q = ease(ramp(t, 3.2, 4.6))
        if q > 0:
            n = 14
            for i in range(int(n * q)):
                k0, k1 = i / n, (i + 0.55) / n
                d.line([(lerp(tx, gx, k0), lerp(ty, gy, k0)), (lerp(tx, gx, k1), lerp(ty, gy, k1))], fill=CYAN, width=7)
        d.text((W / 2, 1180), 'SIMPLIFIED MAP', font=F_SMALL, fill=GREY, anchor='mm')
    else:
        d.text((W / 2, 1180), 'SIMPLIFIED MAP', font=F_SMALL, fill=GREY, anchor='mm')
    label_box(d, 230, 500, 150)
    if t < 2.8:
        headline(d, t, '~4,500 YEARS AGO', 'BUILT FOR KING KHUFU', 0.0, 130, y=320)
    else:
        headline(d, t, 'TURA LIMESTONE', 'FINE WHITE STONE FROM ACROSS THE NILE', 2.8, 130, CYAN, y=320)
    top_label(img, 'GIZA, EGYPT')
    return img

CAPS2 = [(0, 5.6, "King Khufu's pyramid wore a shell of white limestone from Tura.", ["Khufu's", 'white', 'Tura.'])]


# ---------- S3: cross-section ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1120, W, 1300], fill=(70, 58, 42))
    cx, base, hw, h = 540, 1120, 430, 560
    steps = 14
    for i in range(steps):
        y1 = base - i * h / steps
        y0 = y1 - h / steps
        w1 = hw * (1 - i / steps) - 34
        if w1 <= 0:
            break
        d.rectangle([cx - w1, y0, cx + w1, y1], fill=(150, 120, 84), outline=(110, 86, 60), width=2)
        for x in np.arange(cx - w1, cx + w1, 60) + (i % 2) * 30:
            if x < cx + w1:
                d.line([(x, y0), (x, y1)], fill=(110, 86, 60), width=2)
    # casing blocks slide in course by course
    q = ease(ramp(t, 0.3, 3.0))
    n_in = q * steps
    for side in (-1, 1):
        for i in range(steps):
            fi = min(max(n_in - i, 0), 1)
            if fi <= 0:
                continue
            y1 = base - i * h / steps
            y0 = y1 - h / steps
            xo0 = cx + side * hw * (1 - i / steps)
            xo1 = cx + side * hw * (1 - (i + 1) / steps)
            xi0 = cx + side * (hw * (1 - i / steps) - 34)
            off = side * 160 * (1 - ease(fi))
            poly = [(xo0 + off, y1), (xo1 + off, y0), (xi0 + off - side * 0, y0), (xi0 + off, y1)]
            d.polygon(poly, fill=(240, 236, 226, int(255 * fi)), outline=(200, 196, 186, int(255 * fi)))
    if t > 3.2:
        a = ramp(t, 3.2, 3.6)
        ay = base - h
        cap = [(cx, ay - 6), (cx - hw / steps - 6, ay + h / steps + 4), (cx + hw / steps + 6, ay + h / steps + 4)]
        drop = 120 * (1 - ease(ramp(t, 3.2, 3.8)))
        cap = [(x, y - drop) for x, y in cap]
        d.polygon(cap, fill=GOLD + (int(255 * a),))
        arr = to_arr(img)
        glow(arr, cx, ay + 20 - drop, 60, (255, 200, 90), 0.9 * a * (0.8 + 0.3 * math.sin(t * 6)))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        d.text((cx + 130, ay - 10 - drop), 'CAPSTONE', font=F_SMALL, fill=GOLD + (int(255 * a),), anchor='lm')
    a = ramp(t, 1.0, 1.4)
    d.text((cx, 1000), 'ROUGH CORE', font=F_MED, fill=WHITE + (int(255 * a),), anchor='mm')
    d.text((W / 2, 1232), 'WHITE = POLISHED CASING', font=F_SMALL, fill=AMBER + (int(255 * a),), anchor='mm')
    d.text((W / 2, 1180), 'CROSS-SECTION · SIMPLIFIED', font=F_SMALL, fill=GREY, anchor='mm')
    label_box(d, 220, 460, 150)
    if t < 3.2:
        headline(d, t, 'A WHITE SHELL', 'OVER A ROUGH STONE CORE', 0.0, 140, y=300)
    else:
        headline(d, t, 'A GOLDEN TIP?', 'THE CAPSTONE MAY HAVE BEEN COVERED IN GOLD', 3.2, 140, GOLD, y=300, big_col=GOLD)
    top_label(img, 'HOW IT WAS BUILT')
    return img

CAPS3 = [(0, 6.0, 'Polished smooth, with a tip that may have been gold.', ['Polished', 'gold.'])]


# ---------- S4: it gleamed; 146.5 m; 3,800 years ----------
def s4(t):
    img = Image.new('RGB', (W, H), BG)
    desert_sky(img, t, 1020, warm=0.25)
    desert(img, 1020, seed=7)
    arr = to_arr(img)
    sx = lerp(200, 900, t / 6)
    glow(arr, sx, 300, 90, (255, 250, 220), 1.1)
    img = to_img(arr)
    s = lerp(0.82, 0.9, ease(ramp(t, 0, 6)))
    img, apex, L, F, R = pyramid(img, 560, 1050, 420 * s, 640 * s, cut=0.0, glint=0.6 + 0.6 * abs(math.sin(t * 1.6)), t=t)
    d = ImageDraw.Draw(img, 'RGBA')
    # height bar
    q = ease(ramp(t, 0.3, 2.6))
    x = 150
    d.line([(x, 1050), (x, 1050 - (1050 - apex[1]) * q)], fill=AMBER, width=8)
    d.line([(x - 20, 1050), (x + 20, 1050)], fill=AMBER, width=6)
    if q > 0.98:
        d.line([(x - 20, apex[1]), (x + 20, apex[1])], fill=AMBER, width=6)
    label_box(d, 220, 470, 150)
    if t < 3.0:
        headline(d, t, f'{146.5 * q:.1f} M', 'ORIGINAL HEIGHT · ABOUT 481 FEET', 0.0, 170, y=310)
    else:
        n = int(lerp(0, 3800, ease(ramp(t, 3.0, 4.4))))
        headline(d, t, f'{n:,}+ YEARS', 'THE TALLEST HUMAN-MADE STRUCTURE', 3.0, 150, y=310)
    top_label(img, 'AS IT WAS')
    return img

CAPS4 = [(0, 6.0, 'At 146 metres, the tallest human-made structure for 3,800 years.', ['146', 'tallest', '3,800'])]


# ---------- S5: today (real photo) ----------
def s5(t):
    img = photo(PHOTO_KHUFU, t, 5.0, zoom=(1.0, 1.18), pan=(0.5, 0.45, 0.5, 0.55), top=200, bottom=1300, dim=0.9)
    d = ImageDraw.Draw(img, 'RGBA')
    if t > 1.4:
        a = ramp(t, 1.4, 1.7)
        r = 150 + 8 * math.sin(t * 5)
        d.ellipse([560 - r, 900 - r, 560 + r, 900 + r], outline=AMBER + (int(255 * a),), width=7)
        d.text((560, 900 + r + 40), 'BARE CORE BLOCKS', font=F_SMALL, fill=AMBER + (int(255 * a),), anchor='mm')
    label_box(d, 240, 500, 140)
    headline(d, t, 'TODAY', 'ROUGH STEPS · THE SHELL IS GONE', 0.0, 190, RED, y=330)
    top_label(img, 'REAL PHOTO · GREAT PYRAMID')
    return img

CAPS5 = [(0, 5.0, 'Today, almost all of that white shell is gone.', ['Today,', 'gone.'])]


# ---------- S6: timeline of stone robbing ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    desert_sky(img, t, 900, warm=0.7, night=0.5)
    desert(img, 900, 1000, seed=4)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1000, W, 1300], fill=BG)
    q = ease(ramp(t, 0.5, 5.0))
    img, *_ = pyramid(img, 540, 930, 300, 420, cut=lerp(0.0, 0.88, q), glint=0.3 * (1 - q), t=t)
    d = ImageDraw.Draw(img, 'RGBA')
    x0, x1, y = 120, 960, 1110
    d.line([(x0, y), (x1, y)], fill=GREY, width=4)
    for xx, lab in ((x0, '1330s BC'), (lerp(x0, x1, 0.5), 'AD 1'), (x1, 'AD 1100s')):
        d.line([(xx, y - 14), (xx, y + 14)], fill=GREY, width=4)
        d.text((xx, y + 48), lab, font=F_SMALL, fill=WHITE, anchor='mm')
    px = lerp(x0, x1, q)
    d.line([(x0, y), (px, y)], fill=AMBER, width=8)
    d.ellipse([px - 14, y - 14, px + 14, y + 14], fill=AMBER)
    rng = np.random.default_rng(int(t * 8))
    if 0.5 < t < 5.0:
        for _ in range(4):
            bx = rng.uniform(300, 780)
            by = rng.uniform(700, 900)
            d.rectangle([bx - 12, by - 8, bx + 12, by + 8], fill=(240, 236, 226, 200))
    label_box(d, 220, 470, 150)
    if t < 3.0:
        headline(d, t, '3,000+ YEARS AGO', 'THE STRIPPING BEGAN', 0.0, 120, y=310)
    else:
        headline(d, t, 'UNTIL THE 1100s', 'BLOCK BY BLOCK, FOR CENTURIES', 3.0, 130, y=310)
    top_label(img, 'WHERE IT WENT')
    return img

CAPS6 = [(0, 6.0, 'People stripped it from over 3,000 years ago until the 1100s.', ['stripped', '3,000', '1100s.'])]


# ---------- S7: blocks to Cairo ----------
def skyline(d, x0, x1, base, a=255):
    rng = np.random.default_rng(12)
    x = x0
    col = (232, 226, 212, a)
    while x < x1:
        w = rng.uniform(50, 110)
        hh = rng.uniform(80, 220)
        d.rectangle([x, base - hh, x + w, base], fill=col, outline=(170, 160, 140, a))
        for wy in np.arange(base - hh + 20, base - 20, 40):
            d.rectangle([x + w * 0.3, wy, x + w * 0.45, wy + 18], fill=(90, 80, 70, a))
        if rng.uniform() < 0.3:
            d.pieslice([x + 5, base - hh - w * 0.45, x + w - 5, base - hh + w * 0.45], 180, 360, fill=col)
        x += w + rng.uniform(4, 16)
    d.rectangle([x0 - 10, base - 60, x1 + 10, base], fill=(210, 200, 180, a))
    for bx in np.arange(x0, x1, 40):
        d.rectangle([bx, base - 80, bx + 22, base - 60], fill=(210, 200, 180, a))


def s7(t):
    img = Image.new('RGB', (W, H), BG)
    desert_sky(img, t, 980, warm=0.8, night=0.25)
    desert(img, 980, seed=9)
    img, apex, L, F, R = pyramid(img, 830, 990, 210, 300, cut=0.75, t=t)
    d = ImageDraw.Draw(img, 'RGBA')
    skyline(d, 40, 500, 1000)
    d.text((270, 1060), 'CAIRO', font=F_MED, fill=WHITE, anchor='mm')
    d.text((830, 1060), 'GIZA', font=F_MED, fill=AMBER, anchor='mm')
    for i in range(9):
        ph = (t * 0.55 + i / 9) % 1.0
        if t < 0.3 and ph > t:
            continue
        sx, sy = 780, 900
        ex, ey = 300 + (i % 3) * 60, 860
        x = lerp(sx, ex, ph)
        y = lerp(sy, ey, ph) - 260 * math.sin(math.pi * ph)
        d.rectangle([x - 22, y - 14, x + 22, y + 14], fill=(244, 240, 230), outline=(180, 176, 166))
    d.text((W / 2, 1170), 'ILLUSTRATION · NOT TO SCALE', font=F_SMALL, fill=GREY, anchor='mm')
    label_box(d, 220, 470, 150)
    headline(d, t, 'REUSED', 'AS BUILDING STONE FOR THE CITY OF CAIRO', 0.0, 190, y=310)
    top_label(img, 'WHERE IT WENT')
    return img

CAPS7 = [(0, 5.5, 'Much of it ended up in the buildings of Cairo.', ['buildings', 'Cairo.'])]


# ---------- S8: the 1303 earthquake ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    desert_sky(img, t, 980, warm=0.6, night=0.6)
    desert(img, 980, seed=5)
    sh = 14 * math.sin(t * 47) * (ramp(t, 0.4, 0.6) - ramp(t, 3.4, 4.6)) if t > 0.4 else 0
    img, apex, L, F, R = pyramid(img, 540, 1010, 380, 540, cut=lerp(0.55, 0.72, ease(ramp(t, 0.6, 3.6))), t=t, shake=sh)
    d = ImageDraw.Draw(img, 'RGBA')
    if t > 0.6:
        rng = np.random.default_rng(5)
        for i in range(12):
            t0 = 0.6 + rng.uniform(0, 2.8)
            if t < t0:
                continue
            k = min((t - t0) / 1.0, 1)
            sx = rng.uniform(240, 700)
            sy = rng.uniform(560, 760)
            x = sx + rng.uniform(-80, 80) * k
            y = sy + (1040 - sy) * k ** 2
            d.rectangle([x - 18, y - 11, x + 18, y + 11], fill=(240, 236, 226), outline=(170, 166, 156))
        for i in range(5):
            yy = 1030 + i * 40
            d.line([(0, yy + sh), (W, yy - sh)], fill=(120, 96, 64, 120), width=3)
    label_box(d, 220, 470, 150)
    headline(d, t, 'AD 1303', 'AN EARTHQUAKE LOOSENED MORE STONES', 0.0, 190, RED, y=310)
    top_label(img, 'THE EARTHQUAKE')
    return img

CAPS8 = [(0, 5.0, 'In 1303, an earthquake loosened even more of them.', ['1303,', 'earthquake'])]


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


# ---------- S9: the proof (real photo, Khafre) ----------
def s9(t):
    img = photo(PHOTO_KHAFRE, t, 6.0, zoom=(1.0, 1.45), pan=(0.5, 0.55, 0.5, 0.42), top=200, bottom=1300, dim=0.92)
    d = ImageDraw.Draw(img, 'RGBA')
    if t > 1.0:
        a = ramp(t, 1.0, 1.3)
        cx, cy, zs = photo_xy(PHOTO_KHAFRE, t, 6.0, (1.0, 1.45), (0.5, 0.55, 0.5, 0.42), 200, 1300, 950, 450)
        r = 62 * zs + 6 * math.sin(t * 5)
        d.ellipse([cx - r * 1.5, cy - r, cx + r * 1.5, cy + r], outline=AMBER + (int(255 * a),), width=7)
        d.text((cx, cy + r + 40), 'ORIGINAL CASING', font=F_SMALL, fill=AMBER + (int(255 * a),), anchor='mm')
    label_box(d, 240, 470, 140)
    if t < 3.2:
        headline(d, t, 'THE PROOF', "KHAFRE'S PYRAMID STILL HAS ITS CASING AT THE TOP", 0.0, 170, y=320)
    else:
        headline(d, t, 'NEXT DOOR', 'AND A FEW STONES SURVIVE AT KHUFU\'S BASE', 3.2, 170, CYAN, y=320)
    top_label(img, "REAL PHOTO · PYRAMID OF KHAFRE")
    return img

CAPS9 = [(0, 6.0, "Next door, Khafre's pyramid still has casing at its top.", ["Khafre's", 'casing'])]


# ---------- S10: loop, question, end ----------
T_LOOP, T_END = 4.0, 10.2


def s10(t):
    if t < T_LOOP:
        img = Image.new('RGB', (W, H), BG)
        desert_sky(img, t, 960, warm=0.9)
        desert(img, 960)
        q = ease(ramp(t, 0.4, 3.4))
        img, *_ = pyramid(img, 540, 990, 440, 600, cut=1 - q, glint=q * (0.8 + 0.4 * math.sin(t * 3.2)), t=t)
        d = ImageDraw.Draw(img, 'RGBA')
        label_box(d, 230, 500, 150)
        if t < 1.8:
            headline(d, t, 'ONLY THE CORE', 'IS WHAT YOU SEE TODAY', 0.0, 140, y=320)
        else:
            headline(d, t, 'THE WHITE SHELL', 'LIVES ON IN THE STONES OF CAIRO', 1.8, 130, y=320)
        top_label(img, 'WHAT WE KNOW')
        return img
    tt = t - T_LOOP
    img = Image.new('RGB', (W, H), BG)
    desert_sky(img, t, 960, warm=0.9)
    desert(img, 960)
    arr = to_arr(img)
    glow(arr, 880, 330, 160, (255, 210, 140), 0.9)
    img = to_img(arr)
    img, *_ = pyramid(img, 540, 990, 440, 600, cut=0.0, glint=0.8 + 0.4 * math.sin(t * 3.2), t=t)
    d = ImageDraw.Draw(img, 'RGBA')
    end_a = 1 - ramp(t, T_END, T_END + 0.3)
    label_box(d, 230, 520, int(150 * end_a))
    shadow_text(d, (W / 2, 340), 'RESTORE IT?', fit_font(d, 'RESTORE IT?', 940, 170), WHITE, end_a)
    shadow_text(d, (W / 2, 460), 'OR LEAVE IT AS IT IS?', font('InterDisplay-Black.otf', 64), AMBER, end_a * ramp(tt, 0.5, 0.8))
    top_label(img, 'THE GREAT PYRAMID · GIZA', end_a)
    a2 = ramp(t, T_END + 0.3, T_END + 0.7)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, T_LOOP, 'So where did its white shell go?', ['white', 'shell']),
          (T_LOOP, 13.0, "Into the walls of Cairo, stone by stone.", ['walls', 'Cairo,'])]


SCENES = [
    ('s01', s1, 6.0, CAPS1),
    ('s02', s2, 5.6, CAPS2),
    ('s03', s3, 6.0, CAPS3),
    ('s04', s4, 6.0, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 6.0, CAPS6),
    ('s07', s7, 5.5, CAPS7),
    ('s08', s8, 5.0, CAPS8),
    ('s09', s9, 6.0, CAPS9),
    ('s10', s10, 13.0, CAPS10),
]

OUTRO = 'Restore it, or leave it? Comment below, and follow for a new mystery every day.'

SPOKEN = {
    "King Khufu's pyramid wore a shell of white limestone from Tura.": "King Khufu's pyramid wore a shell of white limestone from Toora.",
    'At 146 metres, the tallest human-made structure for 3,800 years.': 'At a hundred and forty-six metres, the tallest human-made structure for three thousand eight hundred years.',
    'People stripped it from over 3,000 years ago until the 1100s.': 'People stripped it, from over three thousand years ago until the eleven hundreds.',
    'In 1303, an earthquake loosened even more of them.': 'In thirteen oh three, an earthquake loosened even more of them.',
    "Next door, Khafre's pyramid still has casing at its top.": "Next door, Kafra's pyramid still has casing at its top.",
}


def SFX(tr, G):
    tr.wind([(0, 0.35), (G('s02', 0), 0.2), (G('s03', 0), 0.25), (G('s04', 0), 0.4), (G('s05', 0), 0.45), (G('s06', 0), 0.3),
             (G('s07', 0), 0.3), (G('s08', 0), 0.2), (G('s09', 0), 0.45), (G('s10', 0), 0.35), (G('s10', 12.4), 0.15), (G('s10', 13.0), 0.0)])
    tr.boom(G('s01', 0.0), 0.6, 3.0)
    tr.boom(G('s01', 3.2), 0.45, 2.5)
    tr.snaps(G('s01', 3.3), G('s01', 5.0), 18, 0.14)
    tr.whoosh(G('s02', 0.0), G('s02', 2.8), 0.22, 300, 2200)
    tr.boom(G('s02', 2.8), 0.3, 2.0)
    tr.waves(G('s02', 2.8), G('s02', 5.6), 0.15)
    tr.snaps(G('s03', 0.3), G('s03', 3.0), 22, 0.16)
    tr.boom(G('s03', 3.6), 0.3, 2.0)
    tr.whoosh(G('s04', 0.3), G('s04', 2.6), 0.18, 200, 1800)
    tr.boom(G('s04', 3.0), 0.35, 2.5)
    tr.boom(G('s05', 0.0), 0.45, 2.5)
    tr.snaps(G('s06', 0.5), G('s06', 5.0), 40, 0.14)
    tr.rumble(G('s06', 0.5), G('s06', 5.0), 0.12)
    tr.snaps(G('s07', 0.2), G('s07', 5.5), 30, 0.14)
    tr.whoosh(G('s07', 0.0), G('s07', 1.6), 0.15, 300, 1500)
    tr.boom(G('s08', 0.4), 0.8, 3.5)
    tr.rumble(G('s08', 0.4), G('s08', 4.4), 0.45)
    tr.snaps(G('s08', 0.8), G('s08', 4.2), 30, 0.2)
    tr.boom(G('s09', 0.0), 0.35, 2.0)
    tr.whoosh(G('s10', 0.3), G('s10', 3.4), 0.18, 300, 2400)
    tr.boom(G('s10', 4.0), 0.5, 3.0)
