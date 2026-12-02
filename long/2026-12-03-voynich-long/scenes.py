"""Long video: The Voynich Manuscript, full story (1920x1080). Build with HM_FORMAT=long.
Visuals: an old book with an invented 'unknown script', plant, star, pool and medallion pages, maps
(Prague, Rome, Frascati), a letter, coins, a chest of books, timelines, a cipher grid, word statistics,
a radiocarbon chart and theory cards. No people, animals or birds; the manuscript's figure pages are
never shown or imitated (the bath pages are drawn as empty pools and tubes). Natural sounds only."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *
from narration import CAPS as _CAPS, SPOKEN

assert W == 1920, 'build with HM_FORMAT=long'

RED = (255, 90, 70)
PARCH = (226, 208, 170)
PARCH_D = (196, 174, 132)
INK = (78, 56, 38)
UV = (170, 110, 255)
PRAGUE = (14.42, 50.08)
ROME = (12.50, 41.90)
FRASCATI = (12.68, 41.81)
VB = 830
PW, PH = 420, 600
F_TITLE = font('InterDisplay-Black.otf', 128)
F_MID = font('InterDisplay-Bold.otf', 54)

T = {}  # narration timing, filled below


def k(sc, i):
    return T[sc][1][i]


def A(c, a):
    return c + (int(255 * max(0.0, min(1.0, a))),)


def mix(c1, c2, q):
    return tuple(int(lerp(a, b, q)) for a, b in zip(c1, c2))


def new(bg=BG):
    img = Image.new('RGB', (W, H), bg)
    return img, ImageDraw.Draw(img, 'RGBA')


def card(d, x0, y0, x1, y1, a=1.0, outline=None):
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(0, 0, 0, int(175 * a)),
                        outline=A(outline, a) if outline else None, width=5 if outline else 0)


def desk_bg(img):
    d = ImageDraw.Draw(img)
    for i in range(0, H, 8):
        d.rectangle([0, i, W, i + 8], fill=mix((10, 14, 24), (22, 18, 18), i / H))


# ---------- invented "unknown script" (generic loops and strokes, not copied from the manuscript) ----------
def glyph(d, x, y, s, kind, col, w=2):
    if kind == 0:
        d.ellipse([x, y - s * 0.55, x + s * 0.5, y], outline=col, width=w); return s * 0.62
    if kind == 1:
        d.ellipse([x, y - s * 0.5, x + s * 0.45, y], outline=col, width=w)
        d.line([x + s * 0.45, y - s * 0.4, x + s * 0.5, y], fill=col, width=w); return s * 0.66
    if kind == 2:
        d.line([x + s * 0.1, y - s * 0.5, x + s * 0.1, y], fill=col, width=w); return s * 0.3
    if kind == 3:
        d.arc([x, y - s * 0.55, x + s * 0.5, y], 60, 300, fill=col, width=w); return s * 0.5
    if kind == 4:
        d.ellipse([x, y - s * 0.62, x + s * 0.34, y - s * 0.31], outline=col, width=w)
        d.ellipse([x, y - s * 0.31, x + s * 0.34, y], outline=col, width=w); return s * 0.46
    if kind == 5:
        d.ellipse([x, y - s * 0.55, x + s * 0.42, y - s * 0.15], outline=col, width=w)
        d.line([x + s * 0.42, y - s * 0.35, x + s * 0.25, y + s * 0.3], fill=col, width=w); return s * 0.56
    if kind == 6:
        d.line([x + s * 0.1, y, x + s * 0.1, y - s * 1.25], fill=col, width=w)
        d.line([x + s * 0.55, y, x + s * 0.55, y - s * 1.1], fill=col, width=w)
        d.arc([x + s * 0.1, y - s * 1.5, x + s * 0.55, y - s * 0.9], 180, 360, fill=col, width=w)
        d.line([x - s * 0.1, y - s * 0.55, x + s * 0.8, y - s * 0.55], fill=col, width=w); return s * 0.92
    d.arc([x, y - s * 0.5, x + s * 0.4, y], 200, 520, fill=col, width=w)
    d.line([x + s * 0.4, y - s * 0.5, x + s * 0.55, y - s * 0.75], fill=col, width=w); return s * 0.6


P_GLYPH = [.2, .14, .14, .12, .1, .1, .07, .13]


def word(d, x, y, s, rng, col, w=2, ks=None):
    if ks is None:
        n = int(rng.integers(2, 7))
        ks = rng.choice(8, n, p=P_GLYPH)
    x0 = x
    for kk in ks:
        x += glyph(d, x, y, s, int(kk), col, w)
    return x - x0


def text_lines(d, x0, x1, y0, y1, s, lh, rng, col, w=2):
    y = y0
    while y <= y1:
        x = x0 + rng.uniform(0, 8)
        while True:
            save = rng.bit_generator.state
            n = int(rng.integers(2, 7))
            rng.bit_generator.state = save
            if x + n * s * 0.7 > x1:
                break
            x += word(d, x, y, s, rng, col, w) + s * 0.55
        y += lh


# ---------- page drawings ----------
def page_base(seed, side):
    rng = np.random.default_rng(seed)
    img = Image.new('RGB', (PW, PH), PARCH)
    arr = to_arr(img)
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    edge = xx / PW if side == 'L' else 1 - xx / PW
    spine = (1 - edge) ** 6
    noise = rng.normal(0, 4, (PH, PW)).astype(np.float32)
    arr -= (18 * edge ** 3 + 40 * spine + noise)[..., None] * np.array([1, 1.1, 1.4], np.float32)
    img = to_img(arr)
    d = ImageDraw.Draw(img)
    for _ in range(5):
        cx, cy, r = rng.uniform(40, PW - 40), rng.uniform(40, PH - 40), rng.uniform(25, 70)
        d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=mix(PARCH, PARCH_D, rng.uniform(0.15, 0.35)))
    return img, rng


def plant(d, cx, top, base, rng, seed, sc=1.0):
    leaf = (92, 128, 70); leaf_d = (66, 98, 52)
    for _ in range(7):
        a = rng.uniform(0.3, 2.8); L = rng.uniform(40, 95) * sc
        d.line([cx, base, cx + L * math.cos(a), base + L * math.sin(a) * 0.9], fill=(140, 96, 60), width=4)
    d.ellipse([cx - 32 * sc, base - 14 * sc, cx + 32 * sc, base + 22 * sc], fill=(150, 104, 66))
    d.line([cx, base, cx + rng.uniform(-15, 15) * sc, top], fill=leaf_d, width=6)
    nl = 6
    for i in range(nl):
        y = base - (base - top) * (0.14 + i * 0.13)
        for sgn in (-1, 1):
            L = rng.uniform(55, 95) * (1 - i * 0.08) * sc
            x2 = cx + sgn * L
            d.ellipse([min(cx, x2), y - 16 * sc, max(cx, x2), y + 12 * sc], fill=leaf, outline=leaf_d, width=2)
    fc = [(70, 96, 160), (170, 70, 60), (200, 160, 70)][seed % 3]
    for q in range(9):
        a = q * 2 * math.pi / 9
        px, py = cx + 30 * sc * math.cos(a), top + 30 * sc * math.sin(a)
        d.ellipse([px - 18 * sc, py - 18 * sc, px + 18 * sc, py + 18 * sc], fill=fc, outline=INK, width=2)
    d.ellipse([cx - 16 * sc, top - 16 * sc, cx + 16 * sc, top + 16 * sc], fill=(200, 170, 90), outline=INK, width=2)


def plant_page(seed, side):
    img, rng = page_base(seed, side)
    d = ImageDraw.Draw(img)
    text_lines(d, 40, PW - 40, 70, 150, 17, 30, rng, INK)
    plant(d, PW / 2 + rng.uniform(-30, 30), 190, 470, rng, seed)
    text_lines(d, 40, PW - 40, 540, 575, 17, 30, rng, INK)
    return img


def star(d, x, y, r, col):
    pts = []
    for q in range(16):
        rr = r if q % 2 == 0 else r * 0.42
        a = q * math.pi / 8
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def wheel(d, cx, cy, R, rng, small=False):
    for r, col in ((R, (90, 120, 170)), (R * 0.81, (210, 190, 140)), (R * 0.6, (90, 120, 170)), (R * 0.38, (220, 200, 150))):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=INK, width=2)
    for q in range(16):
        a = q * math.pi / 8
        d.line([cx + R * 0.38 * math.cos(a), cy + R * 0.38 * math.sin(a), cx + R * math.cos(a), cy + R * math.sin(a)], fill=INK, width=2)
    for q in range(16):
        a = (q + 0.5) * math.pi / 8
        star(d, cx + R * 0.7 * math.cos(a), cy + R * 0.7 * math.sin(a), R * 0.06, (236, 200, 90))
    star(d, cx, cy, R * 0.22, (236, 190, 80))
    if not small:
        for q in range(16):
            a = (q + 0.5) * math.pi / 8
            word(d, cx + R * 0.86 * math.cos(a) - 10, cy + R * 0.9 * math.sin(a) + 5, 12, rng, INK, 2)


def star_page(seed, side):
    img, rng = page_base(seed, side)
    d = ImageDraw.Draw(img)
    wheel(d, PW / 2, PH / 2, 185, rng)
    text_lines(d, 40, PW - 40, 60, 80, 17, 30, rng, INK)
    text_lines(d, 40, PW - 40, 530, 570, 17, 30, rng, INK)
    return img


def text_page(seed, side):
    img, rng = page_base(seed, side)
    d = ImageDraw.Draw(img)
    text_lines(d, 42, PW - 42, 70, PH - 50, 18, 33, rng, INK)
    for y in range(90, PH - 60, 132):
        star(d, 22, y - 6, 9, (200, 150, 70))
    return img


def pools(d, x0, y0, w, h, a=1.0):
    """Empty green pools joined by tubes (no figures)."""
    g = (96, 150, 110); tube = (160, 120, 90)
    p = [(x0 + w * 0.25, y0 + h * 0.3), (x0 + w * 0.72, y0 + h * 0.45), (x0 + w * 0.38, y0 + h * 0.78)]
    for (ax, ay), (bx, by) in ((p[0], p[1]), (p[1], p[2]), (p[0], p[2])):
        d.line([ax, ay, (ax + bx) / 2, min(ay, by) - h * 0.12, bx, by], fill=A(tube, a), width=max(3, int(w * 0.03)), joint='curve')
    for (px, py) in p:
        rx, ry = w * 0.2, h * 0.1
        d.ellipse([px - rx, py - ry, px + rx, py + ry], fill=A(g, a), outline=A(INK, a), width=2)
        d.arc([px - rx * 0.7, py - ry * 0.5, px + rx * 0.7, py + ry * 0.5], 200, 340, fill=A((150, 200, 160), a), width=2)


def pool_page(seed, side):
    img, rng = page_base(seed, side)
    d = ImageDraw.Draw(img)
    text_lines(d, 40, PW - 40, 60, 110, 17, 30, rng, INK)
    pools(d, 30, 140, PW - 60, 360)
    text_lines(d, 40, PW - 40, 530, 570, 17, 30, rng, INK)
    return img


def roots(d, cx, cy, s, rng, a=1.0):
    """Pharmacy-style root and leaf sketch."""
    for _ in range(9):
        ang = rng.uniform(0.4, 2.7); L = rng.uniform(30, 70) * s
        d.line([cx, cy, cx + L * math.cos(ang), cy + L * math.sin(ang)], fill=A((140, 96, 60), a), width=max(2, int(4 * s)))
    d.ellipse([cx - 26 * s, cy - 12 * s, cx + 26 * s, cy + 16 * s], fill=A((150, 104, 66), a))
    for sgn in (-1, 1):
        d.ellipse([cx + min(0, sgn * 60 * s), cy - 70 * s, cx + max(0, sgn * 60 * s), cy - 40 * s], fill=A((92, 128, 70), a), outline=A((66, 98, 52), a), width=2)
    d.line([cx, cy, cx, cy - 75 * s], fill=A((66, 98, 52), a), width=max(2, int(4 * s)))


PAGES = [text_page(1, 'L'), plant_page(2, 'R'), plant_page(3, 'L'), text_page(4, 'R'),
         star_page(5, 'L'), plant_page(6, 'R'), text_page(7, 'L'), plant_page(8, 'R'),
         pool_page(9, 'L'), star_page(10, 'R'), plant_page(11, 'L'), plant_page(12, 'R')]


def book_img(left, right):
    im = Image.new('RGBA', (2 * PW + 40, PH + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 2 * PW + 39, PH + 29], radius=14, fill=(88, 60, 40, 255))
    d.rounded_rectangle([8, 8, 2 * PW + 31, PH + 21], radius=10, fill=(176, 158, 122, 255))
    im.paste(left, (20, 15)); im.paste(right, (20 + PW, 15))
    d.line([20 + PW, 15, 20 + PW, PH + 15], fill=(110, 90, 64, 255), width=3)
    return im


def paste_img(img, im, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if im.mode != 'RGBA':
        im = im.convert('RGBA')
    if alpha < 1.0:
        r, g, b, a_ = im.split()
        a_ = a_.point(lambda v: int(v * alpha))
        im = Image.merge('RGBA', (r, g, b, a_))
    img.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def pin(d, x, y, t0, t, label=None, col=AMBER, side='r', sub=None):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    q = ((t - t0) % 1.2) / 1.2
    pr = 30 + 40 * q
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=A(col, 0.8 * a * (1 - q)), width=4)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=A(col, a))
    if label:
        anc = 'lm' if side == 'r' else 'rm'
        xx = x + 30 if side == 'r' else x - 30
        d.text((xx, y), label, font=F_LABEL, fill=A(WHITE, a), anchor=anc)
        if sub:
            d.text((xx, y + 40), sub, font=F_SMALL, fill=A(GREY, a), anchor=anc)


def coin(d, x, y, a=1.0):
    d.ellipse([x - 46, y - 15, x + 46, y + 15], fill=(150, 104, 30, int(255 * a)))
    d.ellipse([x - 46, y - 21, x + 46, y + 9], fill=(232, 176, 70, int(255 * a)), outline=(170, 120, 40, int(255 * a)), width=2)


def letter(d, lx, ly, a=1.0, w=380, h=440, seed=12):
    d.polygon([(lx, ly), (lx + w, ly + 18), (lx + w - 20, ly + h), (lx - 20, ly + h - 18)], fill=A((236, 226, 200), a))
    rng = np.random.default_rng(seed)
    for i in range(int((h - 80) / 34)):
        yy = ly + 46 + i * 34
        ww = rng.uniform(w * 0.6, w * 0.82)
        d.line([lx + 26 - i * 1.5, yy + i * 0.5, lx + 26 + ww - i * 1.5, yy + 16 + i * 0.5], fill=A((90, 80, 70), 0.85 * a), width=4)


BOOK_A = book_img(PAGES[0], PAGES[1])
BOOK_B = book_img(PAGES[8], PAGES[9])


# ================= INTRO =================
def c01(t):
    img = Image.new('RGB', (W, H), BG); desk_bg(img)
    arr = to_arr(img)
    glow(arr, W / 2, 470, 560, (255, 150, 60), 0.2)
    img = to_img(arr)
    paste_img(img, BOOK_A, W / 2, 470, 0.98 + 0.04 * t / T['c01'][0])
    arr = to_arr(img)
    s0, s1 = k('c01', 1) - 0.2, k('c01', 2)
    if s0 < t < s1:
        sx = lerp(520, 1400, ramp(t, s0, s1))
        glow(arr, sx, 420, 170, (255, 170, 80), 0.35)
    img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.6, 1.1) * (1 - ramp(t, k('c01', 1) - 0.4, k('c01', 1)))
    if a > 0:
        card(d, 90, 400, 470, 540, a)
        text_c(d, (280, 470), '≈600 YEARS', F_MID, A(WHITE, a))
    a2 = ramp(t, k('c01', 2) + 1.2, k('c01', 2) + 1.6)
    if a2 > 0:
        card(d, 620, 400, 1300, 540, a2, RED)
        text_c(d, (W / 2, 470), 'UNREAD', F_HUGE, A(RED, a2))
    top_label(img, 'YALE UNIVERSITY · USA', ramp(t, 0.2, 0.6))
    return img


def c02(t):
    img, d = new()
    rng = np.random.default_rng(5)
    a0 = ramp(t, 0.1, 0.8)
    x = 300
    while x < 1600:
        x += word(d, x, 250, 40, rng, A(AMBER, 0.55 * a0), 3) + 30
    text_c(d, (W / 2, 420), 'THE VOYNICH', F_TITLE, A(WHITE, ramp(t, 0.2, 0.9)))
    text_c(d, (W / 2, 560), 'MANUSCRIPT', F_TITLE, A(WHITE, ramp(t, 0.4, 1.1)))
    text_c(d, (W / 2, 700), '600 years old · still unread · investigated with science', F_MID, A(AMBER, ramp(t, 1.2, 1.8)))
    return img


# ================= CHAPTER 1 · THE BOOK =================
def c03(t):
    img = Image.new('RGB', (W, H), BG); desk_bg(img)
    d = ImageDraw.Draw(img, 'RGBA')
    k1, k2, k3, k4 = k('c03', 1), k('c03', 2), k('c03', 3), k('c03', 4)
    # stacked pages
    px, py = 520, 430
    if t < k4:
        for i in range(6, 0, -1):
            d.rectangle([px - 210 + i * 6, py - 300 + i * 6, px + 210 + i * 6, py + 300 + i * 6], fill=mix(PARCH_D, (60, 50, 40), i / 8))
        img.paste(PAGES[3], (px - 210, py - 300))
        d = ImageDraw.Draw(img, 'RGBA')
        a = ramp(t, k1 + 1.0, k1 + 1.5)
        if a > 0:
            d.line([px - 210, py + 325, px + 210, py + 325], fill=A(CYAN, a), width=4)
            d.text((px, py + 338), '≈16 cm', font=F_SMALL, fill=A(CYAN, a), anchor='mt')
            d.line([px - 240, py - 300, px - 240, py + 300], fill=A(CYAN, a), width=4)
            d.text((px - 255, py), '≈22 cm', font=F_SMALL, fill=A(CYAN, a), anchor='rm')
        rows = [('MS 408', 'Beinecke Library, Yale', 0.6), ('≈240 PAGES', 'of parchment', k1 + 0.3), ('CALFSKIN', 'about 14–15 skins', k2 + 0.3)]
        for i, (s, sub, t0) in enumerate(rows):
            a = ramp(t, t0, t0 + 0.4)
            if a <= 0:
                continue
            y = 220 + i * 190
            card(d, 960, y - 70, 1760, y + 80, a)
            d.text((1000, y - 10), s, font=F_MED, fill=A(AMBER if i else WHITE, a), anchor='lm')
            d.text((1000, y + 48), sub, font=F_SMALL, fill=A(GREY, a), anchor='lm')
    else:
        # foldout: six panels opening
        e = ease(ramp(t, k4 + 0.3, k4 + 3.0))
        pw, ph = 250, 360
        x0 = W / 2 - 3 * pw
        n = 1 + e * 5
        for i in range(6):
            vis = min(max(n - i, 0), 1)
            if vis <= 0:
                continue
            ww = pw * vis
            x = x0 + i * pw
            col = mix((150, 135, 105), PARCH, vis)
            d.rectangle([x, 290, x + ww, 290 + ph], fill=col, outline=INK, width=2)
            if vis > 0.9:
                rng = np.random.default_rng(40 + i)
                if i % 2 == 0:
                    wheel(d, x + pw / 2, 290 + ph / 2, 100, rng, small=True)
                else:
                    plant(d, x + pw / 2, 360, 560, rng, i, 0.6)
        a = ramp(t, k4 + 2.8, k4 + 3.2)
        text_c(d, (W / 2, 200), 'ONE FOLDOUT · SIX PANELS WIDE', F_MED, A(AMBER, a))
    top_label(img, 'CHAPTER 1 · THE BOOK')
    return img


GLYPH_LINE = [[0, 1, 4], [6, 2, 2, 1], [3, 0, 7, 5], [4, 1], [6, 0, 2, 7, 5], [3, 4, 1]]


def c04(t):
    img, d = new()
    k1, k2, k3 = k('c04', 1), k('c04', 2), k('c04', 3)
    # big line of script being written
    n_tot = sum(len(w_) for w_ in GLYPH_LINE)
    shown = int(ramp(t, 0.4, k1 + 2.0) * n_tot + 0.001)
    x, cnt = 230, 0
    for wi, w_ in enumerate(GLYPH_LINE):
        for g in w_:
            if cnt < shown:
                x += glyph(d, x, 400, 110, g, (235, 220, 190), 7)
            else:
                x += 110 * 0.6
            cnt += 1
        if t > k1 and wi < len(GLYPH_LINE) - 1:
            a = ramp(t, k1 + 0.4, k1 + 0.8)
            d.line([x + 10, 440, x + 50, 440], fill=A(CYAN, a), width=5)
        x += 60
    a = ramp(t, k1 + 0.8, k1 + 1.2) * (1 - ramp(t, k2 - 0.3, k2))
    d.text((W / 2, 480), 'spaces between “words”', font=F_LABEL, fill=A(CYAN, a), anchor='mt')
    # comparison
    a2 = ramp(t, k2 + 0.3, k2 + 0.7)
    if a2 > 0:
        card(d, 300, 520, 1620, 800, a2)
        d.text((360, 590), 'LATIN', font=F_SMALL, fill=A(GREY, a2), anchor='lm')
        for i, ch in enumerate('a c o i 9'.split()):
            d.text((560 + i * 110, 590), ch, font=F_MED, fill=A(WHITE, a2), anchor='mm')
        d.text((360, 720), 'VOYNICH', font=F_SMALL, fill=A(GREY, a2), anchor='lm')
        for i, g in enumerate([1, 3, 0, 2, 5]):
            glyph(d, 540 + i * 110, 750, 70, g, A(AMBER, a2), 5)
        a3 = ramp(t, k3, k3 + 0.4)
        for i, g in enumerate([6, 4, 7]):
            glyph(d, 1180 + i * 130, 750, 80, g, A(RED, a3), 5)
        d.text((1300, 600), 'no match', font=F_LABEL, fill=A(RED, a3), anchor='mm')
    a4 = ramp(t, k3 + 2.0, k3 + 2.4)
    text_c(d, (W / 2, 190), '“VOYNICHESE”', F_MED, A(AMBER, a4))
    top_label(img, 'AN UNKNOWN SCRIPT')
    return img


SECTIONS = [('PLANTS', 1), ('ASTRONOMY · ASTROLOGY', 1), ('BATHS: POOLS & TUBES', 1), ('COSMOLOGICAL CHARTS', 2), ('HERBS & ROOTS', 2), ('TEXT · RECIPES?', 3)]


def c05(t):
    img, d = new()
    starts = [k('c05', 1), k('c05', 1) + 0.9, k('c05', 1) + 2.4, k('c05', 2), k('c05', 2) + 2.2, k('c05', 3)]
    cw, ch = 520, 300
    for i, (name, _) in enumerate(SECTIONS):
        a = ease(ramp(t, starts[i], starts[i] + 0.5))
        if a <= 0:
            continue
        c, r = i % 3, i // 3
        x0 = 150 + c * (cw + 40); y0 = 140 + r * (ch + 40)
        d.rounded_rectangle([x0, y0 + (1 - a) * 30, x0 + cw, y0 + ch + (1 - a) * 30], radius=22, fill=A((20, 28, 44), a), outline=A((60, 80, 110), a), width=3)
        cx, cy = x0 + cw / 2, y0 + 130 + (1 - a) * 30
        rng = np.random.default_rng(70 + i)
        sub = Image.new('RGBA', (cw - 40, 210), (0, 0, 0, 0)); sd = ImageDraw.Draw(sub)
        sx, sy = sub.width / 2, 105
        if i == 0:
            plant(sd, sx, 30, 170, rng, 4, 0.5)
        elif i == 1:
            wheel(sd, sx, sy, 95, rng, small=True)
        elif i == 2:
            pools(sd, sx - 140, 5, 280, 200)
        elif i == 3:
            for q in range(3):
                wheel(sd, sx - 140 + q * 140, sy, 55, rng, small=True)
        elif i == 4:
            for q in range(3):
                roots(sd, sx - 140 + q * 140, 150, 0.9, rng)
        else:
            text_lines(sd, 40, sub.width - 40, 40, 190, 20, 36, rng, (220, 205, 175))
            for y in range(40, 200, 72):
                star(sd, 18, y - 6, 9, (230, 170, 80))
        paste_img(img, sub, cx, cy, 1.0, a)
        d = ImageDraw.Draw(img, 'RGBA')
        d.text((cx, y0 + ch - 34 + (1 - a) * 30), name, font=F_SMALL, fill=A(AMBER, a), anchor='mm')
    a0 = ramp(t, 0.4, 0.8) * (1 - ramp(t, starts[0] - 0.3, starts[0]))
    text_c(d, (W / 2, 470), '6 SECTIONS', F_HUGE, A(WHITE, a0))
    top_label(img, 'WHAT IS INSIDE')
    return img


def c06(t):
    img = Image.new('RGB', (W, H), BG); desk_bg(img)
    show = [PAGES[1], PAGES[5], PAGES[7], PAGES[10], PAGES[11]]
    sc = 0.72
    for j, pg in enumerate(show):
        a = ease(ramp(t, 0.3 + j * 0.5, 0.9 + j * 0.5))
        if a <= 0:
            continue
        x = 260 + j * 350
        y = 490 + (j % 2) * 40 + (1 - a) * 60
        paste_img(img, pg, x, y, sc, a)
        if a > 0.7 and t > k('c06', 1):
            d = ImageDraw.Draw(img, 'RGBA')
            text_c(d, (x, y - PH * sc / 2 - 30), '?', F_MED, A(AMBER, ramp(t, k('c06', 1) + j * 0.3, k('c06', 1) + 0.3 + j * 0.3)))
    d = ImageDraw.Draw(img, 'RGBA')
    n = int(lerp(1, 113, ease(ramp(t, 0.4, 3.2))))
    card(d, 760, 110, 1160, 190)
    text_c(d, (W / 2, 150), f'{n} PLANTS', F_MID, WHITE)
    top_label(img, 'PLANTS NO ONE CAN NAME')
    return img


# ================= CHAPTER 2 · A TRAIL OF OWNERS =================
def c07(t):
    k1, k2, k3 = k('c07', 1), k('c07', 2), k('c07', 3)
    e = ease(ramp(t, 0.0, 4.0))
    cam = Cam(lerp(8, PRAGUE[0], e), lerp(48, PRAGUE[1], e), math.exp(lerp(math.log(14), math.log(70), e)))
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*PRAGUE)
    pin(d, x, y, 3.6, t, 'PRAGUE', side='r')
    a = ramp(t, 0.3, 0.8) * (1 - ramp(t, 3.4, 3.9))
    text_c(d, (W / 2, 450), '≈1600', F_BIG, A(WHITE, 0.92 * a))
    a2 = ramp(t, k1 + 0.3, k1 + 0.7)
    if a2 > 0:
        card(d, 160, 160, 760, 320, a2)
        text_c(d, (460, 215), 'EMPEROR RUDOLF II', F_LABEL, A(WHITE, a2))
        text_c(d, (460, 275), 'reigned 1576–1612', F_SMALL, A(GREY, a2))
    if t > k3:
        n = int(600 * ease(ramp(t, k3 + 0.2, k3 + 3.0)))
        cs = int(12 * ease(ramp(t, k3 + 0.2, k3 + 3.0)))
        for i in range(cs):
            coin(d, 1560, 800 - i * 22)
        card(d, 1330, 800 - cs * 22 - 140, 1790, 800 - cs * 22 - 40)
        text_c(d, (1560, 800 - cs * 22 - 90), f'{n} DUCATS?', F_MID, AMBER)
    top_label(img, 'CHAPTER 2 · A TRAIL OF OWNERS')
    return img


def c08(t):
    img = Image.new('RGB', (W, H), BG); desk_bg(img)
    k1, k2 = k('c08', 1), k('c08', 2)
    pg = PAGES[0].copy()
    pd = ImageDraw.Draw(pg, 'RGBA')
    # the erased name area at the bottom of the first page
    pd.rectangle([40, 520, 380, 575], fill=PARCH)
    uv = ramp(t, k1 + 0.2, k1 + 1.4)
    wipe = ramp(t, 1.5, 3.0)
    ink_a = (1 - wipe) * (1 - uv) + uv
    col = mix(INK, (90, 40, 150), uv)
    pd.text((210, 548), 'Jacobi de Tepenecz', font=font('Inter-SemiBold.otf', 30), fill=A(col, max(ink_a, 0.08 if t > 3 else ink_a)), anchor='mm')
    if t < 1.5:
        pass
    sc = 1.15
    if uv > 0:
        arr = to_arr(pg)
        arr = arr * (1 - 0.45 * uv) + np.array(UV, np.float32)[None, None, :] * 0.25 * uv
        pg = to_img(arr)
        pd = ImageDraw.Draw(pg, 'RGBA')
        pd.text((210, 548), 'Jacobi de Tepenecz', font=font('Inter-SemiBold.otf', 30), fill=A((230, 210, 255), uv), anchor='mm')
    paste_img(img, pg, 560, 470, sc)
    arr = to_arr(img)
    if uv > 0:
        glow(arr, 560, 470 + (548 - 300) * sc, 200, UV, 0.45 * uv)
    img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    # eraser sweep
    if 1.5 < t < 3.0:
        ex = 560 + (lerp(40, 380, wipe) - 210) * sc
        d.rounded_rectangle([ex - 30, 470 + 225 * sc, ex + 30, 470 + 275 * sc], radius=8, fill=(230, 160, 160, 220))
    a = ramp(t, k1 + 1.4, k1 + 1.8)
    if a > 0:
        card(d, 1040, 260, 1800, 420, a)
        text_c(d, (1420, 315), 'JACOBUS HORČICKÝ', F_LABEL, A(WHITE, a))
        text_c(d, (1420, 370), 'de Tepenec', F_LABEL, A(UV, a))
    a2 = ramp(t, k2 + 0.3, k2 + 0.7)
    if a2 > 0:
        card(d, 1040, 470, 1800, 640, a2)
        text_c(d, (1420, 525), 'court chemist & pharmacist', F_LABEL, A(AMBER, a2))
        text_c(d, (1420, 585), 'died 1622', F_LABEL, A(GREY, a2))
    top_label(img, 'AN ERASED NAME · FOLIO 1')
    return img


OWNERS = [('RUDOLF II?', 'Prague', 'reported buyer'), ('HORČICKÝ', 'Prague', 'died 1622'), ('BARESCH', 'Prague', 'alchemist · by 1637'),
          ('MARCI', 'Prague', 'inherits it'), ('KIRCHER', 'Rome', '1660s')]


def chain(d, t, shown):
    x0, x1, y = 230, 1690, 470
    d.line([x0, y, x1, y], fill=(60, 80, 110), width=4)
    for i, (n_, place, sub) in enumerate(OWNERS):
        a = min(max(shown - i, 0), 1)
        x = lerp(x0, x1, i / (len(OWNERS) - 1))
        if a <= 0:
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(40, 55, 80))
            continue
        d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=A(AMBER if i < 4 else CYAN, a))
        up = i % 2 == 0
        yy = y - 70 if up else y + 70
        if up:
            d.text((x, yy - 48), n_, font=F_LABEL, fill=A(WHITE, a), anchor='ms')
            d.text((x, yy), sub, font=F_SMALL, fill=A(GREY, a), anchor='ms')
        else:
            d.text((x, yy), n_, font=F_LABEL, fill=A(WHITE, a), anchor='mt')
            d.text((x, yy + 48), sub, font=F_SMALL, fill=A(GREY, a), anchor='mt')


def c09(t):
    img, d = new()
    k1, k2 = k('c09', 1), k('c09', 2)
    shown = 2 + ramp(t, 0.3, 1.0) + ramp(t, k2 + 0.3, k2 + 1.0)
    chain(d, t, shown)
    a = ramp(t, k1 + 0.5, k1 + 0.9) * (1 - ramp(t, k2 - 0.3, k2))
    if a > 0:
        card(d, 560, 680, 1360, 790, a)
        text_c(d, (W / 2, 735), 'a letter to Rome, asking for help', F_LABEL, A(CYAN, a))
    top_label(img, 'WHO OWNED IT?')
    return img


def c10(t):
    k1, k2 = k('c10', 1), k('c10', 2)
    cam = Cam(13.6, 46.0, 72, cy=470)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    px, py = cam.xy(*PRAGUE); rx, ry = cam.xy(*ROME)
    pin(d, px, py, 0.2, t, 'Prague', side='r')
    pin(d, rx, ry, 1.6, t, 'Rome', side='l', col=CYAN)
    e = ease(ramp(t, 0.6, 2.6))
    pts = []
    for q in np.linspace(0, e, 40):
        mx = lerp(px, rx, q) + 140 * math.sin(math.pi * q)
        pts.append((mx, lerp(py, ry, q)))
    if len(pts) > 1:
        d.line(pts, fill=A(AMBER, 0.9), width=5)
    # the letter, and what it says
    a = ease(ramp(t, k1, k1 + 0.6))
    if a > 0:
        letter(d, lerp(1900, 1180, a), 160, a, 420, 470)
        d.text((lerp(1900, 1180, a) + 190, 670), 'Marci’s letter · 1660s', font=F_SMALL, fill=A(WHITE, a), anchor='mm')
    a2 = ramp(t, k1 + 2.0, k1 + 2.4)
    if a2 > 0:
        card(d, 150, 640, 700, 760, a2)
        text_c(d, (425, 700), '“600 DUCATS”', F_MID, A(AMBER, a2))
    a3 = ramp(t, k2 + 0.8, k2 + 1.2)
    if a3 > 0:
        card(d, 150, 150, 760, 300, a3)
        text_c(d, (455, 205), 'ROGER BACON?', F_MID, A(WHITE, a3))
        text_c(d, (455, 265), 'English thinker, 1200s', F_SMALL, A(GREY, a3))
    top_label(img, 'PRAGUE → ROME')
    return img


def timeline_axis(d, y0, y1, a, x0=160, x1=1760, step=50, labels=None):
    def X(yr):
        return x0 + (yr - y0) / (y1 - y0) * (x1 - x0)
    d.line([x0, 560, x1, 560], fill=A(GREY, a), width=4)
    for yr in range(int(math.ceil(y0 / step) * step), y1 + 1, step):
        x = X(yr)
        d.line([x, 548, x, 572], fill=A(GREY, a), width=3)
        if labels is None or yr in labels:
            d.text((x, 600), str(yr), font=F_SMALL, fill=A(GREY, a), anchor='mt')
    return X


def c11(t):
    img, d = new()
    X = timeline_axis(d, 1650, 1925, 1.0, step=25, labels={1650, 1700, 1750, 1800, 1850, 1900})
    xa, xb = X(1666), X(1912)
    d.ellipse([xa - 16, 544, xa + 16, 576], fill=AMBER)
    d.text((xa, 500), '1660s', font=F_LABEL, fill=WHITE, anchor='ms')
    e = ease(ramp(t, 0.5, T['c11'][0] - 1.2))
    arr = to_arr(img)
    for q in np.linspace(0, e, max(1, int(24 * e))):
        glow(arr, lerp(xa + 40, xb - 40, q), 560, 70, (90, 100, 130), 0.18)
    img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 1.0, 1.5)
    text_c(d, (W / 2, 330), '≈250 YEARS OF SILENCE', F_MED, A(WHITE, a))
    a2 = ramp(t, T['c11'][0] - 1.4, T['c11'][0] - 1.0)
    d.ellipse([xb - 16, 544, xb + 16, 576], fill=A(CYAN, a2))
    d.text((xb, 500), '1912', font=F_LABEL, fill=A(CYAN, a2), anchor='ms')
    top_label(img, 'THE TRAIL GOES COLD')
    return img


# ================= CHAPTER 3 · THE BOOK DEALER =================
def chest(d, cx, base, a, open_k):
    w, h = 520, 260
    d.rectangle([cx - w / 2, base - h, cx + w / 2, base], fill=A((96, 64, 38), a), outline=A((60, 40, 24), a), width=4)
    for i in range(3):
        d.line([cx - w / 2, base - h + 60 + i * 70, cx + w / 2, base - h + 60 + i * 70], fill=A((70, 46, 28), a), width=3)
    rng = np.random.default_rng(3)
    lid_h = 170 * open_k
    if open_k > 0:
        d.polygon([(cx - w / 2 + 6, base - h), (cx + w / 2 - 6, base - h), (cx + w / 2 - 20, base - h - lid_h), (cx - w / 2 + 20, base - h - lid_h)],
                  fill=A((80, 54, 32), a), outline=A((60, 40, 24), a))
    if open_k > 0:
        cols = [(120, 50, 40), (60, 70, 100), (90, 80, 50), (110, 90, 70), (70, 50, 40), (130, 110, 80)]
        x = cx - w / 2 + 20
        i = 0
        while x < cx + w / 2 - 40:
            bw = rng.uniform(30, 50); bh = rng.uniform(80, 130) * open_k
            d.rectangle([x, base - h - bh + 20, x + bw, base - h + 20], fill=A(cols[i % 6], a), outline=A((40, 30, 20), a))
            x += bw + 4; i += 1
    if open_k < 0.05:
        d.rectangle([cx - w / 2 - 10, base - h - 18, cx + w / 2 + 10, base - h], fill=A((110, 74, 44), a))


def c12(t):
    k1, k2, k3 = k('c12', 1), k('c12', 2), k('c12', 3)
    if True:
        e = ease(ramp(t, 0.0, 3.5))
        cam = Cam(lerp(11, FRASCATI[0], e), lerp(45, FRASCATI[1], e), math.exp(lerp(math.log(20), math.log(260), e)))
        img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
        d = ImageDraw.Draw(img, 'RGBA')
        x, y = cam.xy(*FRASCATI)
        pin(d, x, y, 3.2, t, 'Villa Mondragone', side='r', sub='Frascati')
        rx, ry = cam.xy(*ROME)
        a = ramp(t, 3.3, 3.6)
        if a > 0 and abs(rx - x) > 60:
            d.ellipse([rx - 9, ry - 9, rx + 9, ry + 9], fill=A(CYAN, a))
            d.text((rx - 22, ry), 'Rome', font=F_LABEL, fill=A(WHITE, a), anchor='rm')
    a1 = 1 - ramp(t, 2.2, 2.7)
    text_c(d, (W / 2, 450), '1912', F_BIG, A(WHITE, 0.92 * a1))
    a2 = ramp(t, k2 - 0.2, k2 + 0.3)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(238 * a2)))
        chest(d, 700, 760, a2, ease(ramp(t, k2 + 0.4, k2 + 1.6)))
        card(d, 1100, 300, 1760, 440, a2)
        text_c(d, (1430, 350), 'A SECRET SALE', F_MID, A(AMBER, a2))
        text_c(d, (1430, 410), 'by the Jesuits, 1912', F_SMALL, A(GREY, a2))
    a3 = ramp(t, k3 + 0.2, k3 + 0.7)
    if a3 > 0:
        paste_img(img, BOOK_A, 700, 360, 0.38, a3)
        d = ImageDraw.Draw(img, 'RGBA')
        letter(d, 860, 300, a3, 150, 180, 7)
    top_label(img, 'CHAPTER 3 · THE BOOK DEALER')
    return img


def c13(t):
    img, d = new()
    k1, k2 = k('c13', 1), k('c13', 2)
    a = ramp(t, 0.3, 0.8) * (1 - ramp(t, k1 - 0.4, k1))
    if a > 0:
        paste_img(img, BOOK_B, W / 2, 500, 0.75, a)
        d = ImageDraw.Draw(img, 'RGBA')
        card(d, 560, 120, 1360, 230, a)
        text_c(d, (W / 2, 175), 'A LOST WORK BY ROGER BACON?', F_LABEL, A(AMBER, a))
    a2 = ramp(t, k1 + 0.1, k1 + 0.5)
    if a2 > 0:
        card(d, 460, 220, 1460, 560, a2)
        text_c(d, (W / 2, 300), '1921', F_HUGE, A(WHITE, a2))
        text_c(d, (W / 2, 410), 'WILLIAM NEWBOLD:', F_LABEL, A(GREY, a2))
        text_c(d, (W / 2, 475), '“DECODED”', F_MED, A(CYAN, a2))
        a3 = ramp(t, k2 + 2.5, k2 + 2.9)
        if a3 > 0:
            d.rounded_rectangle([700, 600, 1220, 720], radius=20, fill=(0, 0, 0, int(200 * a3)), outline=A(RED, a3), width=6)
            text_c(d, (W / 2, 660), 'REJECTED', F_MED, A(RED, a3))
    top_label(img, 'A FALSE DAWN')
    return img


# ================= CHAPTER 4 · THE CODEBREAKERS =================
GRID_RNG = np.random.default_rng(31)
GRID = [[int(GRID_RNG.integers(0, 8)) for _ in range(14)] for _ in range(6)]


def c14(t):
    img, d = new()
    k1, k2, k3 = k('c14', 1), k('c14', 2), k('c14', 3)
    gx0, gy0, cell = 330, 150, 90
    for r in range(6):
        for c in range(14):
            x, y = gx0 + c * cell, gy0 + r * cell
            d.rectangle([x + 3, y + 3, x + cell - 3, y + cell - 3], fill=(16, 24, 40), outline=(40, 56, 84), width=2)
            glyph(d, x + 26, y + 64, 44, GRID[r][c], (210, 200, 180), 3)
    sy = gy0 + (t * 200) % (6 * cell)
    arr = to_arr(img)
    for c in range(14):
        glow(arr, gx0 + c * cell + cell / 2, sy, 40, (110, 210, 255), 0.22)
    img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.line([gx0, sy, gx0 + 14 * cell, sy], fill=A(CYAN, 0.8), width=3)
    a = ramp(t, 0.4, 0.8)
    card(d, 460, 725, 1460, 805, a)
    text_c(d, (W / 2, 765), 'WILLIAM & ELIZEBETH FRIEDMAN · WWII CODEBREAKERS', F_SMALL, A(WHITE, a))
    a2 = ramp(t, k2 + 0.6, k2 + 0.9) * (1 - ramp(t, k3 - 0.3, k3))
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(120 * a2)))
        d.rounded_rectangle([660, 380, 1260, 510], radius=22, fill=(0, 0, 0, int(200 * a2)), outline=A(RED, a2), width=6)
        text_c(d, (W / 2, 445), 'NOT CRACKED', F_MED, A(RED, a2))
    a3 = ramp(t, k3 + 0.3, k3 + 0.7)
    if a3 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(150 * a3)))
        card(d, 460, 340, 1460, 560, a3)
        text_c(d, (W / 2, 410), 'FRIEDMAN’S VIEW:', F_LABEL, A(GREY, a3))
        text_c(d, (W / 2, 490), 'AN INVENTED LANGUAGE', F_MED, A(AMBER, a3))
    top_label(img, 'CHAPTER 4 · THE CODEBREAKERS')
    return img


ZWORDS = [[0, 1, 4, 5], [6, 2, 1], [3, 0, 7], [4, 2, 2, 1], [6, 0, 5], [3, 4], [1, 7, 0], [2, 6, 1], [5, 0], [7, 3, 1], [0, 6], [4, 5, 2], [1, 1, 3], [6, 7], [2, 0, 4]]


def c15(t):
    img, d = new()
    k1, k2, k3, k4, k5, k6 = [k('c15', i) for i in range(1, 7)]
    # Zipf-style bars: frequency of the most common words (illustrative shape)
    gx0, gyb, bw = 240, 630, 74
    grow = ease(ramp(t, k1 + 0.2, k1 + 3.0))
    for i, wk in enumerate(ZWORDS):
        h = 420 / (i + 1) ** 0.95 * grow
        x = gx0 + i * (bw + 14)
        d.rectangle([x, gyb - h, x + bw, gyb], fill=A(AMBER if i < 3 else (70, 90, 120), 0.9))
        sub = Image.new('RGBA', (bw + 60, 70), (0, 0, 0, 0)); sd = ImageDraw.Draw(sub)
        word(sd, 6, 52, 30, None, (220, 210, 190), 3, ks=wk)
        sub = sub.rotate(90, expand=True)
        img.paste(sub, (int(x + bw / 2 - sub.width / 2), gyb + 10), sub)
        d = ImageDraw.Draw(img, 'RGBA')
    d.line([gx0 - 10, gyb, gx0 + 15 * (bw + 14), gyb], fill=GREY, width=3)
    d.text((gx0 - 20, 210), 'how often', font=F_SMALL, fill=GREY, anchor='rt')
    a0 = ramp(t, k1 + 1.0, k1 + 1.4)
    d.text((1560, 300), 'ZIPF’S LAW', font=F_MED, fill=A(AMBER, a0), anchor='mm')
    d.text((1560, 370), 'a few words very common,', font=F_SMALL, fill=A(WHITE, a0), anchor='mm')
    d.text((1560, 410), 'most words rare', font=F_SMALL, fill=A(WHITE, a0), anchor='mm')
    a0b = ramp(t, k2 + 0.2, k2 + 0.6)
    d.text((1560, 470), '— like human languages', font=F_SMALL, fill=A(CYAN, a0b), anchor='mm')
    a1 = ramp(t, k3 + 0.2, k3 + 0.6)
    if a1 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(225 * a1)))
        card(d, 560, 140, 1360, 260, a1)
        text_c(d, (W / 2, 180), 'MONTEMURRO & ZANETTE', F_LABEL, A(WHITE, a1))
        text_c(d, (W / 2, 228), 'PLOS ONE · 2013', F_SMALL, A(GREY, a1))
        # keyword network linking sections
        nodes = [(560, 470, 'PLANTS'), (960, 380, 'STARS'), (1360, 470, 'BATHS'), (760, 660, 'HERBS'), (1160, 660, 'RECIPES')]
        links = [(0, 3), (1, 4)]  # strongest links in the paper: herbal-pharmaceutical, astrological-recipes
        a2 = ramp(t, k5 + 0.2, k5 + 1.2)
        if a2 > 0:
            d.text((W / 2, 560), 'shared keywords', font=F_SMALL, fill=A(CYAN, a2), anchor='mm')
        for i, j in links:
            d.line([nodes[i][0], nodes[i][1], nodes[j][0], nodes[j][1]], fill=A(CYAN, 0.6 * a2), width=4)
        for i, (x, y, n_) in enumerate(nodes):
            d.ellipse([x - 95, y - 42, x + 95, y + 42], fill=A((20, 30, 50), a1), outline=A(AMBER, a1), width=4)
            d.text((x, y), n_, font=F_SMALL, fill=A(WHITE, a1), anchor='mm')
        a3 = ramp(t, k6 + 0.3, k6 + 0.7)
        if a3 > 0:
            card(d, 560, 740, 1360, 820, a3)
            text_c(d, (W / 2, 780), 'LANGUAGE-LIKE STRUCTURE', F_LABEL, A(AMBER, a3))
    top_label(img, 'COUNTING THE WORDS')
    return img


# ================= CHAPTER 5 · A MODERN FAKE? =================
SALE = [(1930, 'Voynich dies', 'to Ethel Voynich'), (1960, 'Ethel dies', 'to Anne Nill'), (1961, 'sold to H. P. Kraus', '$24,500'),
        (1969, 'given to Yale', 'listed at $160,000')]


def c16(t):
    img, d = new()
    starts = [0.3, k('c16', 1), k('c16', 2), k('c16', 3)]
    xs = [300, 740, 1180, 1620]
    d.line([xs[0], 470, xs[-1], 470], fill=(60, 80, 110), width=4)
    for i, (yr, a_, b_) in enumerate(SALE):
        a = ramp(t, starts[i], starts[i] + 0.4)
        x = xs[i]
        if a <= 0:
            d.ellipse([x - 10, 460, x + 10, 480], fill=(40, 55, 80))
            continue
        up = i % 2 == 0
        d.ellipse([x - 18, 452, x + 18, 488], fill=A(AMBER if i < 3 else CYAN, a))
        if up:
            d.text((x, 410), str(yr), font=F_MED, fill=A(WHITE, a), anchor='ms')
            d.text((x, 300), a_, font=F_LABEL, fill=A(WHITE, a), anchor='ms')
            d.text((x, 350), b_, font=F_SMALL, fill=A(AMBER if '$' in b_ else GREY, a), anchor='ms')
        else:
            d.text((x, 530), str(yr), font=F_MED, fill=A(WHITE, a), anchor='mt')
            d.text((x, 620), a_, font=F_LABEL, fill=A(CYAN if i == 3 else WHITE, a), anchor='mt')
            d.text((x, 670), b_, font=F_SMALL, fill=A(AMBER if '$' in b_ else GREY, a), anchor='mt')
    top_label(img, 'CHAPTER 5 · A MODERN FAKE?')
    return img


def c17(t):
    img = Image.new('RGB', (W, H), BG); desk_bg(img)
    d = ImageDraw.Draw(img, 'RGBA')
    k1, k2, k3 = k('c17', 1), k('c17', 2), k('c17', 3)
    a0 = ramp(t, 0.3, 0.7) * (1 - ramp(t, k1 - 0.3, k1))
    if a0 > 0:
        card(d, 560, 330, 1360, 560, a0, RED)
        text_c(d, (W / 2, 410), 'FORGED BY', F_MED, A(WHITE, a0))
        text_c(d, (W / 2, 490), 'VOYNICH HIMSELF?', F_MED, A(RED, a0))
    a1 = ramp(t, k1, k1 + 0.4)
    if a1 > 0 and t < k3:
        card(d, 560, 140, 1360, 260, a1)
        text_c(d, (W / 2, 180), 'UNIVERSITY OF ARIZONA · 2009', F_LABEL, A(WHITE, a1))
        text_c(d, (W / 2, 228), 'team led by Greg Hodgins', F_SMALL, A(GREY, a1))
    if t >= k2 - 0.2 and t < k3:
        a = ramp(t, k2 - 0.2, k2 + 0.3)
        for i in range(4):
            x = 360 + i * 330
            pg = PAGES[[1, 3, 4, 7][i]]
            paste_img(img, pg, x, 520, 0.42, a)
            d = ImageDraw.Draw(img, 'RGBA')
            c = ramp(t, k2 + 0.6 + i * 0.5, k2 + 1.0 + i * 0.5)
            if c > 0:
                sx = x + 70
                d.rectangle([sx, 520 - 120, sx + 8, 520 - 120 + 48 * c], fill=A(AMBER, 1))
        a2 = ramp(t, k2 + 2.6, k2 + 3.0)
        card(d, 560, 690, 1360, 790, a2)
        text_c(d, (W / 2, 740), '4 SAMPLES · EACH ≈1 × 6 mm', F_LABEL, A(AMBER, a2))
    if t >= k3:
        a = ramp(t, k3, k3 + 0.4)
        gx0, gx1, gy0, gyb = 360, 1560, 220, 720
        d.line([gx0, gy0, gx0, gyb], fill=A(GREY, a), width=3)
        d.line([gx0, gyb, gx1, gyb], fill=A(GREY, a), width=3)
        d.text((gx0 - 20, gy0), 'carbon-14 left', font=F_SMALL, fill=A(GREY, a), anchor='rt')
        d.text((gx1, gyb + 20), 'time since the calf died →', font=F_SMALL, fill=A(GREY, a), anchor='rt')
        e = ramp(t, k3 + 0.4, k3 + 3.5)
        xs = np.linspace(gx0, gx1, 200)
        ys = gyb - (gyb - gy0 - 20) * np.exp(-(xs - gx0) / (gx1 - gx0) * 2.2)
        n = int(200 * e)
        if n > 1:
            d.line(list(zip(xs[:n].tolist(), ys[:n].tolist())), fill=A(CYAN, a), width=6)
        if e >= 1:
            a3 = ramp(t, k3 + 3.5, k3 + 3.9)
            text_c(d, (1180, 360), 'a steady natural clock', F_LABEL, A(AMBER, a3))
    top_label(img, 'RADIOCARBON DATING')
    return img


def c18(t):
    img, d = new()
    k1, k2, k3, k4 = [k('c18', i) for i in range(1, 5)]
    X = timeline_axis(d, 1200, 2000, 1.0, step=100)
    e = ease(ramp(t, 0.4, 2.0))
    x0, x1 = X(1404), X(1438)
    arr = to_arr(img)
    glow(arr, (x0 + x1) / 2, 560, 60 * e, (255, 150, 60), 0.8 * e)
    img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([x0, 520, x1, 600], fill=A(AMBER, 0.9 * e))
    d.line([(x0 + x1) / 2, 520, (x0 + x1) / 2, 380], fill=A(AMBER, e), width=4)
    card(d, (x0 + x1) / 2 - 330, 200, (x0 + x1) / 2 + 330, 380, e)
    text_c(d, ((x0 + x1) / 2, 290), '1404 – 1438', F_HUGE, A(AMBER, e))
    a1 = ramp(t, k1 + 0.3, k1 + 0.7)
    for yr, lab, t0 in ((1250, 'Roger Bacon', k1 + 0.3), (1912, 'Voynich', k1 + 2.2)):
        a = ramp(t, t0, t0 + 0.4)
        if a <= 0:
            continue
        x = X(yr)
        d.line([x - 22, 538, x + 22, 582], fill=A(RED, a), width=8)
        d.line([x - 22, 582, x + 22, 538], fill=A(RED, a), width=8)
        d.text((x, 650), lab, font=F_LABEL, fill=A(RED, a), anchor='mt')
        d.text((x, 700), 'ruled out', font=F_SMALL, fill=A(GREY, a), anchor='mt')
    a2 = ramp(t, k2 + 0.2, k2 + 0.6) * (1 - ramp(t, k3 - 0.3, k3))
    if a2 > 0:
        card(d, 1180, 190, 1800, 320, a2)
        text_c(d, (1490, 255), 'INKS & PAINTS FIT THE ERA', F_LABEL, A(CYAN, a2))
    a3 = ramp(t, k3 + 0.2, k3 + 0.6)
    if a3 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a3)))
        card(d, 360, 300, 1560, 640, a3)
        text_c(d, (W / 2, 380), 'PARCHMENT: 1404–1438', F_MED, A(AMBER, a3))
        text_c(d, (W / 2, 480), 'WRITING: ?', F_MED, A(WHITE, a3))
        a4 = ramp(t, k4 + 0.3, k4 + 0.7)
        text_c(d, (W / 2, 580), 'still debated', F_LABEL, A(GREY, a4))
    top_label(img, 'THE RESULT')
    return img


# ================= CHAPTER 6 · WHAT IS IT? =================
THEORIES = [('A CIPHER?', CYAN), ('A REAL LANGUAGE?', AMBER), ('AN INVENTED LANGUAGE?', (120, 230, 160)), ('A HOAX?', RED)]


def c19(t):
    img, d = new()
    k1, k2 = k('c19', 1), k('c19', 2)
    starts = [0.9, k1 + 0.2, k1 + 2.4, k2 + 0.3]
    for j, (s, col) in enumerate(THEORIES):
        a = ease(ramp(t, starts[j], starts[j] + 0.5))
        if a <= 0:
            continue
        c, r = j % 2, j // 2
        x0 = 220 + c * 760 + (1 - a) * 60
        y0 = 180 + r * 300
        d.rounded_rectangle([x0, y0, x0 + 720, y0 + 240], radius=26, fill=A((16, 24, 40), a), outline=A(col, a), width=5)
        text_c(d, (x0 + 360, y0 + 120), s, F_MID if len(s) < 18 else font('InterDisplay-Bold.otf', 46), A(col, a))
    top_label(img, 'CHAPTER 6 · WHAT IS IT?')
    return img


CLAIMS = [(300, 220, -4), (760, 300, 3), (1200, 200, -2), (500, 500, 2), (980, 540, -3), (1380, 460, 4)]


def c20(t):
    img, d = new()
    k1 = k('c20', 1)
    rng = np.random.default_rng(9)
    for i, (x, y, rot) in enumerate(CLAIMS):
        a = ramp(t, 0.3 + i * 0.5, 0.6 + i * 0.5)
        if a <= 0:
            continue
        sub = Image.new('RGBA', (400, 240), (0, 0, 0, 0)); sd = ImageDraw.Draw(sub)
        sd.rectangle([0, 0, 399, 239], fill=(230, 226, 214, 255))
        sd.text((200, 50), 'SOLVED!', font=F_MED, fill=(30, 30, 30), anchor='mm')
        for q in range(5):
            sd.rectangle([30, 100 + q * 24, 30 + rng.uniform(220, 340), 112 + q * 24], fill=(150, 145, 135))
        x_a = ramp(t, k1 + 0.3 + i * 0.25, k1 + 0.6 + i * 0.25)
        if x_a > 0:
            sd.line([40, 30, 360, 210], fill=(220, 40, 40, int(255 * x_a)), width=14)
            sd.line([40, 210, 360, 30], fill=(220, 40, 40, int(255 * x_a)), width=14)
        sub = sub.rotate(rot, expand=True, resample=Image.BICUBIC)
        paste_img(img, sub, x + 200, y + 120, 1.0, a)
    d = ImageDraw.Draw(img, 'RGBA')
    a2 = ramp(t, k1 + 2.2, k1 + 2.6)
    if a2 > 0:
        card(d, 560, 380, 1360, 520, a2)
        text_c(d, (W / 2, 450), 'NONE ACCEPTED', F_MED, A(RED, a2))
    top_label(img, 'CLAIMED SOLUTIONS')
    return img


def c21(t):
    img = Image.new('RGB', (W, H), BG); desk_bg(img)
    k1, k2, k3, k4, k5 = [k('c21', i) for i in range(1, 6)]
    L = T['c21'][0]
    arr = to_arr(img)
    glow(arr, W / 2, 470, 500, (110, 210, 255), 0.12)
    img = to_img(arr)
    if t < k1:
        # pages photographed: a scan bar over the open book
        paste_img(img, BOOK_B, W / 2, 470, 0.95)
        d = ImageDraw.Draw(img, 'RGBA')
        sy = lerp(160, 780, (t * 0.4) % 1)
        d.rectangle([520, sy - 4, 1400, sy + 4], fill=A(CYAN, 0.8))
        a = ramp(t, 0.8, 1.2)
        card(d, 1430, 380, 1880, 560, a)
        text_c(d, (1655, 440), 'EVERY PAGE', F_LABEL, A(WHITE, a))
        text_c(d, (1655, 500), 'FREE ONLINE', F_LABEL, A(AMBER, a))
    else:
        kk = ease(ramp(t, k1, k4))
        paste_img(img, BOOK_B, W / 2, 470, lerp(0.95, 0.6, kk))
        d = ImageDraw.Draw(img, 'RGBA')
        a = ramp(t, k1 + 0.2, k1 + 0.6) * (1 - ramp(t, k2 - 0.3, k2))
        if a > 0:
            card(d, 1380, 380, 1860, 560, a)
            text_c(d, (1620, 440), 'FACSIMILE', F_LABEL, A(WHITE, a))
            text_c(d, (1620, 500), 'Yale University Press · 2016', F_SMALL, A(GREY, a))
        a2 = ramp(t, k2 + 0.2, k2 + 0.6) * (1 - ramp(t, k5 - 0.4, k5))
        if a2 > 0:
            card(d, 160, 380, 560, 560, a2)
            text_c(d, (360, 470), '≈600 YEARS', F_MID, A(AMBER, a2))
    d = ImageDraw.Draw(img, 'RGBA')
    top_label(img, 'TODAY · STILL UNREAD', 1 - ramp(t, k5 - 0.4, k5))
    a3 = ramp(t, k5 - 0.2, k5 + 0.3)
    if a3 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(175 * a3)))
        text_c(d, (W / 2, 400), 'FOLLOW', F_HUGE, A(WHITE, a3))
        text_c(d, (W / 2, 520), 'for more unexplained history', F_MED, A(AMBER, a3))
    return img


# ---------- assembly ----------
FNS = [c01, c02, c03, c04, c05, c06, c07, c08, c09, c10, c11, c12, c13, c14, c15, c16, c17, c18, c19, c20, c21]
T.update({
    'c01': (18.59, [0.35, 6.95, 13.78]),
    'c02': (8.64, [0.35, 4.01]),
    'c03': (27.37, [0.35, 6.91, 14.41, 17.34, 22.0]),
    'c04': (19.87, [0.35, 3.02, 8.12, 14.16]),
    'c05': (21.41, [0.35, 4.77, 11.4, 16.89]),
    'c06': (14.13, [0.35, 7.54]),
    'c07': (20.66, [0.35, 6.76, 10.26, 14.63]),
    'c08': (19.41, [0.35, 6.42, 12.99]),
    'c09': (16.77, [0.35, 6.47, 11.2]),
    'c10': (20.87, [0.35, 8.09, 14.18]),
    'c11': (4.78, [0.35]),
    'c12': (23.52, [0.35, 7.7, 13.9, 18.75]),
    'c13': (18.07, [0.35, 5.17, 11.26]),
    'c14': (16.99, [0.35, 4.66, 9.24, 11.48]),
    'c15': (33.47, [0.35, 4.69, 10.1, 12.87, 18.31, 21.62, 28.53]),
    'c16': (26.35, [0.35, 6.93, 10.29, 18.49]),
    'c17': (26.22, [0.35, 5.26, 13.46, 19.56]),
    'c18': (25.97, [0.35, 6.44, 13.4, 18.18, 21.79]),
    'c19': (15.46, [0.35, 4.35, 9.77]),
    'c20': (8.65, [0.35, 4.41]),
    'c21': (28.57, [0.35, 6.72, 13.35, 16.98, 20.63, 25.46]),
})
SCENES = []
for fn in FNS:
    n = fn.__name__
    SCENES.append((n, fn, T[n][0], [(0, 0, s, hl) for s, hl in _CAPS[n]]))

CHAPTERS = [('c01', 'Intro'), ('c03', 'The book'), ('c07', 'A trail of owners'), ('c12', 'The book dealer'),
            ('c14', 'The codebreakers'), ('c16', 'A modern fake?'), ('c19', 'What is it?')]


def SFX(tr, G):
    L = lambda s: T[s][0]
    tr.wind([(0, 0.45), (G('c02', 0), 0.35), (G('c07', 0), 0.55), (G('c10', 0), 0.6), (G('c11', 0), 0.8),
             (G('c12', 0), 0.6), (G('c14', 0), 0.35), (G('c16', 0), 0.4), (G('c19', 0), 0.5), (G('c21', 0), 0.5),
             (G('c21', L('c21') - 1.0), 0.45), (G('c21', L('c21')), 0.0)])
    tr.whoosh(G('c01', 0.3), G('c01', 1.0), 0.10, 800, 4000)
    tr.rumble(G('c01', k('c01', 2) + 1.2), G('c01', k('c01', 2) + 4.0), 0.22)
    tr.rumble(G('c02', 0.2), G('c02', 3.0), 0.15)
    tr.whoosh(G('c03', k('c03', 4) + 0.3), G('c03', k('c03', 4) + 3.0), 0.12, 1200, 6000)
    for j in range(6):
        t0 = [k('c05', 1), k('c05', 1) + 0.9, k('c05', 1) + 2.4, k('c05', 2), k('c05', 2) + 2.2, k('c05', 3)][j]
        tr.whoosh(G('c05', t0), G('c05', t0 + 0.45), 0.08, 1000, 5000)
    tr.waves(G('c05', k('c05', 1) + 2.4), G('c05', k('c05', 2)), 0.05)
    for j in range(5):
        tr.whoosh(G('c06', 0.3 + j * 0.5), G('c06', 0.8 + j * 0.5), 0.08, 1200, 6000)
    tr.whoosh(G('c07', 0.0), G('c07', 3.6), 0.12, 300, 1800)
    tr.snaps(G('c07', k('c07', 3) + 0.2), G('c07', k('c07', 3) + 3.0), 14, 0.12)
    tr.whoosh(G('c08', 1.5), G('c08', 3.0), 0.08, 2000, 7000)
    tr.rumble(G('c08', k('c08', 1) + 0.2), G('c08', k('c08', 1) + 2.0), 0.12)
    tr.whoosh(G('c10', 0.6), G('c10', 2.6), 0.12, 300, 1500)
    tr.whoosh(G('c10', k('c10', 1)), G('c10', k('c10', 1) + 0.6), 0.12, 1200, 6000)
    tr.whoosh(G('c12', 0.0), G('c12', 3.2), 0.12, 300, 1800)
    tr.snaps(G('c12', k('c12', 2) + 0.4), G('c12', k('c12', 2) + 1.6), 10, 0.15)
    tr.rumble(G('c13', k('c13', 2) + 2.5), G('c13', k('c13', 2) + 4.5), 0.2)
    tr.rumble(G('c14', k('c14', 2) + 0.6), G('c14', k('c14', 2) + 2.6), 0.2)
    tr.snaps(G('c17', k('c17', 2) + 0.6), G('c17', k('c17', 2) + 2.6), 6, 0.1)
    tr.rumble(G('c18', 0.4), G('c18', 3.0), 0.22)
    tr.rumble(G('c18', k('c18', 3) + 0.2), G('c18', k('c18', 3) + 2.4), 0.15)
    tr.whoosh(G('c19', 0.9), G('c19', 1.4), 0.08, 400, 2500)
    tr.whoosh(G('c19', k('c19', 2) + 0.3), G('c19', k('c19', 2) + 0.8), 0.08, 400, 2500)
    tr.snaps(G('c20', k('c20', 1) + 0.3), G('c20', k('c20', 1) + 2.0), 8, 0.15)
    tr.rumble(G('c20', k('c20', 1) + 2.2), G('c20', k('c20', 1) + 4.0), 0.18)
    tr.whoosh(G('c21', k('c21', 5) - 0.4), G('c21', k('c21', 5) + 0.2), 0.10, 300, 1500)
