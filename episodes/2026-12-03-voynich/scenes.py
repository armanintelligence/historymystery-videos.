"""Episode: The Voynich Manuscript. Visuals: an old book with an unknown script, plant and star-chart pages,
maps (Rome, Prague), a letter, coins, a radiocarbon timeline, a cipher grid and theory cards.
No people, animals or birds; the manuscript's figure pages are never shown or imitated."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED_X = (255, 90, 70)
PARCH = (226, 208, 170)
PARCH_D = (196, 174, 132)
INK = (78, 56, 38)
FRASCATI = (12.68, 41.81)
ROME = (12.50, 41.90)
PRAGUE = (14.42, 50.08)
PW, PH = 420, 600           # one page
BX, BY = 540, 700           # book centre (spine)


def mix(c1, c2, k):
    return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))


# ---------- invented "unknown script" (generic loops and strokes) ----------
def glyph(d, x, y, s, kind, col, w=2):
    """Draw one invented character with its baseline at y. Returns its advance width."""
    if kind == 0:   # o
        d.ellipse([x, y - s * 0.55, x + s * 0.5, y], outline=col, width=w); return s * 0.62
    if kind == 1:   # a with tail
        d.ellipse([x, y - s * 0.5, x + s * 0.45, y], outline=col, width=w)
        d.line([x + s * 0.45, y - s * 0.4, x + s * 0.5, y], fill=col, width=w); return s * 0.66
    if kind == 2:   # i
        d.line([x + s * 0.1, y - s * 0.5, x + s * 0.1, y], fill=col, width=w); return s * 0.3
    if kind == 3:   # c
        d.arc([x, y - s * 0.55, x + s * 0.5, y], 60, 300, fill=col, width=w); return s * 0.5
    if kind == 4:   # 8
        d.ellipse([x, y - s * 0.62, x + s * 0.34, y - s * 0.31], outline=col, width=w)
        d.ellipse([x, y - s * 0.31, x + s * 0.34, y], outline=col, width=w); return s * 0.46
    if kind == 5:   # 9 with descender
        d.ellipse([x, y - s * 0.55, x + s * 0.42, y - s * 0.15], outline=col, width=w)
        d.line([x + s * 0.42, y - s * 0.35, x + s * 0.25, y + s * 0.3], fill=col, width=w); return s * 0.56
    if kind == 6:   # tall looped stroke
        d.line([x + s * 0.1, y, x + s * 0.1, y - s * 1.25], fill=col, width=w)
        d.line([x + s * 0.55, y, x + s * 0.55, y - s * 1.1], fill=col, width=w)
        d.arc([x + s * 0.1, y - s * 1.5, x + s * 0.55, y - s * 0.9], 180, 360, fill=col, width=w)
        d.line([x - s * 0.1, y - s * 0.55, x + s * 0.8, y - s * 0.55], fill=col, width=w); return s * 0.92
    # 7: hooked e
    d.arc([x, y - s * 0.5, x + s * 0.4, y], 200, 520, fill=col, width=w)
    d.line([x + s * 0.4, y - s * 0.5, x + s * 0.55, y - s * 0.75], fill=col, width=w); return s * 0.6


def word(d, x, y, s, rng, col, w=2):
    n = int(rng.integers(2, 7))
    ks = rng.choice(8, n, p=[.2, .14, .14, .12, .1, .1, .07, .13])
    x0 = x
    for k in ks:
        x += glyph(d, x, y, s, int(k), col, w)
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
    edge = xx / PW if side == 'L' else 1 - xx / PW         # darker towards outer edge
    spine = (1 - edge) ** 6
    noise = rng.normal(0, 4, (PH, PW)).astype(np.float32)
    arr -= (18 * edge ** 3 + 40 * spine + noise)[..., None] * np.array([1, 1.1, 1.4], np.float32)
    img = to_img(arr)
    d = ImageDraw.Draw(img)
    for _ in range(5):
        cx, cy, r = rng.uniform(40, PW - 40), rng.uniform(40, PH - 40), rng.uniform(25, 70)
        d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=mix(PARCH, PARCH_D, rng.uniform(0.15, 0.35)))
    return img, rng


def plant_page(seed, side):
    img, rng = page_base(seed, side)
    d = ImageDraw.Draw(img)
    text_lines(d, 40, PW - 40, 70, 150, 17, 30, rng, INK)
    cx = PW / 2 + rng.uniform(-30, 30)
    top, base = 190, 470
    leaf = (92, 128, 70); leaf_d = (66, 98, 52)
    # roots
    for _ in range(7):
        a = rng.uniform(0.3, 2.8); L = rng.uniform(40, 95)
        d.line([cx, base, cx + L * math.cos(a), base + L * math.sin(a) * 0.9], fill=(140, 96, 60), width=4)
    d.ellipse([cx - 32, base - 14, cx + 32, base + 22], fill=(150, 104, 66))
    # stem and leaves
    d.line([cx, base, cx + rng.uniform(-15, 15), top], fill=leaf_d, width=6)
    for i in range(6):
        y = base - 40 - i * 42
        for sgn in (-1, 1):
            L = rng.uniform(55, 95) * (1 - i * 0.08)
            x2 = cx + sgn * L
            d.ellipse([min(cx, x2), y - 16, max(cx, x2), y + 12], fill=leaf, outline=leaf_d, width=2)
    # flower head
    fc = [(70, 96, 160), (170, 70, 60), (200, 160, 70)][seed % 3]
    for k in range(9):
        a = k * 2 * math.pi / 9
        px, py = cx + 30 * math.cos(a), top + 30 * math.sin(a)
        d.ellipse([px - 18, py - 18, px + 18, py + 18], fill=fc, outline=INK, width=2)
    d.ellipse([cx - 16, top - 16, cx + 16, top + 16], fill=(200, 170, 90), outline=INK, width=2)
    text_lines(d, 40, PW - 40, 540, 575, 17, 30, rng, INK)
    return img


def star(d, x, y, r, col):
    pts = []
    for k in range(16):
        rr = r if k % 2 == 0 else r * 0.42
        a = k * math.pi / 8
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def star_page(seed, side):
    img, rng = page_base(seed, side)
    d = ImageDraw.Draw(img)
    cx, cy = PW / 2, PH / 2
    for r, col in ((185, (90, 120, 170)), (150, (210, 190, 140)), (110, (90, 120, 170)), (70, (220, 200, 150))):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=INK, width=2)
    for k in range(16):
        a = k * math.pi / 8
        d.line([cx + 70 * math.cos(a), cy + 70 * math.sin(a), cx + 185 * math.cos(a), cy + 185 * math.sin(a)], fill=INK, width=2)
    for k in range(16):
        a = (k + 0.5) * math.pi / 8
        star(d, cx + 130 * math.cos(a), cy + 130 * math.sin(a), 11, (236, 200, 90))
    star(d, cx, cy, 40, (236, 190, 80))
    for k in range(16):
        a = (k + 0.5) * math.pi / 8
        word(d, cx + 160 * math.cos(a) - 10, cy + 168 * math.sin(a) + 5, 12, rng, INK, 2)
    text_lines(d, 40, PW - 40, 60, 80, 17, 30, rng, INK)
    text_lines(d, 40, PW - 40, 530, 570, 17, 30, rng, INK)
    return img


def text_page(seed, side):
    img, rng = page_base(seed, side)
    d = ImageDraw.Draw(img)
    text_lines(d, 42, PW - 42, 70, PH - 50, 18, 33, rng, INK)
    # a small star-flower marker in the margin, like the recipe pages
    for y in range(90, PH - 60, 132):
        star(d, 22, y - 6, 9, (200, 150, 70))
    return img


PAGES = [text_page(1, 'L'), plant_page(2, 'R'), plant_page(3, 'L'), text_page(4, 'R'),
         star_page(5, 'L'), plant_page(6, 'R'), text_page(7, 'L'), plant_page(8, 'R'),
         text_page(9, 'L'), star_page(10, 'R')]


def book_img(left, right):
    """Open book image (with cover border), size (2*PW+40, PH+30)."""
    im = Image.new('RGBA', (2 * PW + 40, PH + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 2 * PW + 39, PH + 29], radius=14, fill=(88, 60, 40, 255))
    d.rounded_rectangle([8, 8, 2 * PW + 31, PH + 21], radius=10, fill=(176, 158, 122, 255))
    im.paste(left, (20, 15)); im.paste(right, (20 + PW, 15))
    d.line([20 + PW, 15, 20 + PW, PH + 15], fill=(110, 90, 64, 255), width=3)
    return im


def paste_book(img, bk, cx, cy, scale=1.0):
    if scale != 1.0:
        bk = bk.resize((int(bk.width * scale), int(bk.height * scale)), Image.BILINEAR)
    img.paste(bk, (int(cx - bk.width / 2), int(cy - bk.height / 2)), bk)


def desk_bg(img, t=0.0):
    d = ImageDraw.Draw(img)
    for i in range(0, H, 8):
        k = i / H
        d.rectangle([0, i, W, i + 8], fill=mix((10, 14, 24), (22, 18, 18), k))


def pin(d, x, y, t0, t, label=None, col=AMBER, side='r'):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    pr = 30 + 40 * ((t - t0) % 1.2) / 1.2
    pa = int(200 * a * (1 - ((t - t0) % 1.2) / 1.2))
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=col + (pa,), width=4)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=col + (int(255 * a),))
    if label:
        if side == 'r':
            d.text((x + 30, y), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='lm')
        else:
            d.text((x - 30, y), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='rm')


# ---------- S1: hook ----------
BOOK1 = book_img(PAGES[0], PAGES[1])


def s1(t):
    img = Image.new('RGB', (W, H), BG)
    desk_bg(img)
    arr = to_arr(img)
    glow(arr, BX, BY, 520, (255, 150, 60), 0.22)
    img = to_img(arr)
    paste_book(img, BOOK1, BX, BY + 20, 0.98 + 0.03 * t / 7)
    arr = to_arr(img)
    # amber light sweeping across the script
    sx = lerp(80, 1000, ramp(t, 0.3, 3.6))
    if 0.3 < t < 3.9:
        glow(arr, sx, BY - 60, 150, (255, 170, 80), 0.35)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.5, 1.0)
    if a > 0:
        d.rounded_rectangle([200, 228, 880, 352], radius=20, fill=(0, 0, 0, int(170 * a)))
        text_c(d, (W / 2, 290), '≈600 YEARS OLD', F_MED, WHITE + (int(255 * a),))
    a2 = ramp(t, 3.9, 4.2)
    if a2 > 0:
        d.rounded_rectangle([220, 1020, 860, 1130], radius=18, fill=(0, 0, 0, int(190 * a2)), outline=RED_X + (int(255 * a2),), width=6)
        text_c(d, (W / 2, 1075), 'UNREADABLE', F_MED, RED_X + (int(255 * a2),))
    top_label(img, 'THE VOYNICH MANUSCRIPT', ramp(t, 0.1, 0.5))
    return img

CAPS1 = [(0.0, 3.8, 'This book is about 600 years old…', ['600', 'years']),
         (3.8, 7.0, '…and no one has ever been able to read it.', ['no', 'one', 'read'])]


# ---------- S2: flipping pages ----------
FLIP = 0.75


def s2(t):
    img = Image.new('RGB', (W, H), BG)
    desk_bg(img)
    i = min(int(max(t - 0.4, 0) / FLIP), 3)
    ph = (max(t - 0.4, 0) - i * FLIP) / FLIP if t - 0.4 < 4 * FLIP else 1.0
    if t - 0.4 >= 4 * FLIP:
        i, ph = 4, 0.0
    L, R = PAGES[(2 * i) % 10], PAGES[(2 * i + 1) % 10]
    nL, nR = PAGES[(2 * i + 2) % 10], PAGES[(2 * i + 3) % 10]
    flipping = 0 < ph < 1 and i < 4
    bk = book_img(L, nR if flipping else R)
    if flipping:
        e = ease(ph)
        c = math.cos(e * math.pi)
        wpx = max(int(PW * abs(c)), 1)
        if c > 0:
            pg = R.resize((wpx, PH)); x = 20 + PW
        else:
            pg = nL.resize((wpx, PH)); x = 20 + PW - wpx
        shade = Image.new('RGB', pg.size, (0, 0, 0))
        pg = Image.blend(pg, shade, 0.35 * (1 - abs(c)))
        bk.paste(pg, (x, 15))
    paste_book(img, bk, BX, BY + 20, 1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    n = int(lerp(1, 240, ease(ramp(t, 0.4, 3.6))))
    d.rounded_rectangle([290, 232, 790, 352], radius=20, fill=(0, 0, 0, 170))
    text_c(d, (W / 2, 292), f'≈{n} PAGES', F_MED, WHITE)
    a = ramp(t, 3.4, 3.8)
    if a > 0:
        d.rounded_rectangle([190, 1030, 890, 1120], radius=18, fill=(0, 0, 0, int(190 * a)))
        text_c(d, (W / 2, 1075), 'SCRIPT: UNIDENTIFIED', F_LABEL, AMBER + (int(255 * a),))
    top_label(img, 'BEINECKE MS 408')
    return img

CAPS2 = [(0.0, 5.5, 'About 240 handwritten pages, in a script nobody has ever identified.', ['240', 'script', 'identified.'])]


# ---------- S3: plants and star charts ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    desk_bg(img)
    d = ImageDraw.Draw(img, 'RGBA')
    show = [PAGES[1], PAGES[5], PAGES[7]]
    k1 = 1 - ramp(t, 3.4, 3.9)
    sc = 0.62
    for j, pg in enumerate(show):
        a = ease(ramp(t, 0.2 + j * 0.45, 0.7 + j * 0.45)) * k1
        if a <= 0:
            continue
        p = pg.resize((int(PW * sc), int(PH * sc)))
        x = 40 + j * 340 + (1 - a) * 80
        y = 380 + (j % 2) * 120
        img.paste(Image.blend(Image.new('RGB', p.size, (10, 14, 24)), p, a), (int(x), y))
        if a > 0.6:
            d = ImageDraw.Draw(img, 'RGBA')
            text_c(d, (x + p.width / 2, y - 40), '?', F_MED, AMBER + (int(255 * a),))
    k2 = ease(ramp(t, 3.7, 4.4))
    if k2 > 0:
        p = PAGES[4].resize((int(PW * 1.2), int(PH * 1.2)))
        p = Image.blend(Image.new('RGB', p.size, (10, 14, 24)), p, k2)
        img.paste(p, (int(W / 2 - p.width / 2), 300))
        arr = to_arr(img)
        glow(arr, W / 2, 300 + p.height / 2, 120, (255, 200, 90), 0.25 * k2 * (0.8 + 0.2 * math.sin(t * 3)))
        img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    top_label(img, 'PLANTS NO ONE CAN NAME' if t < 3.7 else 'CHARTS OF THE STARS')
    return img

CAPS3 = [(0.0, 3.7, "It's full of drawings of plants that have never been clearly identified…", ['plants', 'never', 'identified…']),
         (3.7, 6.5, '…and strange charts of the stars.', ['strange', 'stars.'])]


# ---------- S4: 1912, near Rome ----------
def s4(t):
    k = ease(ramp(t, 0.0, 3.0))
    s = math.exp(lerp(math.log(14), math.log(150), k))
    cam = Cam(lerp(10, FRASCATI[0], k), lerp(47, FRASCATI[1], k), s)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*FRASCATI)
    pin(d, x, y, 2.6, t, 'Frascati', side='r')
    rx, ry = cam.xy(*ROME)
    a = ramp(t, 2.9, 3.2)
    if a > 0 and abs(rx - x) > 40:
        d.ellipse([rx - 9, ry - 9, rx + 9, ry + 9], fill=CYAN + (int(255 * a),))
        d.text((rx - 22, ry), 'Rome', font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='rm')
    a2 = 1 - ramp(t, 2.2, 2.7)
    if a2 > 0:
        text_c(d, (W / 2, 520), '1912', F_BIG, WHITE + (int(235 * a2),))
    a3 = ramp(t, 3.4, 3.8)
    if a3 > 0:
        d.rounded_rectangle([160, 990, 920, 1120], radius=20, fill=(0, 0, 0, int(180 * a3)))
        text_c(d, (W / 2, 1030), 'BOUGHT FROM A JESUIT COLLEGE', F_LABEL, AMBER + (int(255 * a3),))
        text_c(d, (W / 2, 1080), 'by book dealer Wilfrid Voynich', F_LABEL, WHITE + (int(255 * a3),))
    top_label(img, 'ITALY · 1912')
    return img

CAPS4 = [(0.0, 6.0, 'In 1912, book dealer Wilfrid Voynich bought it from a Jesuit college near Rome.', ['1912,', 'Wilfrid', 'Voynich', 'Rome.'])]


# ---------- S5: the letter, Prague, 600 ducats ----------
def coin(d, x, y, a):
    d.ellipse([x - 46, y - 15, x + 46, y + 15], fill=(150, 104, 30, int(255 * a)))
    d.ellipse([x - 46, y - 21, x + 46, y + 9], fill=(232, 176, 70, int(255 * a)), outline=(170, 120, 40, int(255 * a)), width=2)


def s5(t):
    cam = Cam(15.5, 48.5, 60)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*PRAGUE)
    pin(d, x, y, 0.2, t, 'Prague', side='l')
    # the letter
    a = ease(ramp(t, 0.6, 1.2))
    if a > 0:
        lx, ly = lerp(1300, 610, a), 250
        d.polygon([(lx, ly), (lx + 400, ly + 20), (lx + 380, ly + 470), (lx - 20, ly + 450)], fill=(236, 226, 200, int(255 * a)))
        rng = np.random.default_rng(12)
        for i in range(10):
            yy = ly + 50 + i * 36
            ww = rng.uniform(250, 330)
            d.line([lx + 30 - i * 1.6, yy + i * 0.5, lx + 30 + ww - i * 1.6, yy + 18 + i * 0.5], fill=(90, 80, 70, int(220 * a)), width=4)
        d.text((lx + 200, ly + 440), '17th century', font=F_SMALL, fill=(90, 80, 70, int(255 * a)), anchor='mm')
    # coin stack counting to 600
    n = int(600 * ease(ramp(t, 2.6, 4.8)))
    cs = int(14 * ease(ramp(t, 2.6, 4.8)))
    for i in range(cs):
        coin(d, 250, 1090 - i * 20, 1.0)
    if t > 2.6:
        d.rounded_rectangle([40, 1090 - cs * 20 - 150, 460, 1090 - cs * 20 - 40], radius=18, fill=(0, 0, 0, 170))
        text_c(d, (250, 1090 - cs * 20 - 95), f'{n} DUCATS', F_MED, AMBER)
    a3 = ramp(t, 1.4, 1.8)
    if a3 > 0:
        d.rounded_rectangle([590, 1000, 1030, 1110], radius=18, fill=(0, 0, 0, int(180 * a3)))
        text_c(d, (810, 1035), 'EMPEROR RUDOLF II', F_LABEL, WHITE + (int(255 * a3),))
        text_c(d, (810, 1078), 'reported buyer', F_SMALL, GREY + (int(255 * a3),))
    top_label(img, 'A LETTER FOUND INSIDE')
    return img

CAPS5 = [(0.0, 3.0, 'A letter kept with it says Emperor Rudolf the Second', ['letter', 'Rudolf']),
         (3.0, 6.0, 'once paid 600 gold ducats for it.', ['600', 'gold', 'ducats'])]


# ---------- S6: radiocarbon dating ----------
TY0, TY1 = 1300, 2030
TX0, TX1 = 110, 970


def tx(year):
    return TX0 + (year - TY0) / (TY1 - TY0) * (TX1 - TX0)


def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # question card
    a0 = 1 - ramp(t, 2.6, 3.0)
    if a0 > 0:
        text_c(d, (W / 2, 560), 'A MODERN FAKE?', F_MED, WHITE + (int(255 * a0),))
        # vellum sample strip being cut
        k = ramp(t, 0.6, 2.2)
        d.rounded_rectangle([340, 680, 740, 980], radius=8, fill=PARCH + (int(255 * a0),))
        d.rectangle([700, 720, 712, lerp(720, 940, k)], fill=(0, 0, 0, int(120 * a0)))
        d.text((W / 2, 1040), 'tiny samples of the vellum', font=F_LABEL, fill=CYAN + (int(255 * a0),), anchor='mm')
    a = ramp(t, 2.8, 3.3)
    if a > 0:
        yb = 780
        d.line([TX0, yb, TX1, yb], fill=GREY + (int(255 * a),), width=4)
        for yr in range(1300, 2001, 100):
            x = tx(yr)
            d.line([x, yb - 12, x, yb + 12], fill=GREY + (int(255 * a),), width=3)
            d.text((x, yb + 44), str(yr), font=F_SMALL, fill=GREY + (int(255 * a),), anchor='mm')
        # dated range
        k = ease(ramp(t, 3.4, 4.6))
        if k > 0:
            x0, x1 = tx(1404), tx(1438)
            arr = to_arr(img)
            glow(arr, (x0 + x1) / 2, yb, 60 * k, (255, 150, 60), 0.7 * k)
            img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
            d.rectangle([x0, yb - 40, x1, yb + 40], fill=AMBER + (int(230 * k),))
            d.line([(x0 + x1) / 2, yb - 40, (x0 + x1) / 2, 560], fill=AMBER + (int(255 * k),), width=4)
            d.rounded_rectangle([130, 420, 950, 560], radius=20, fill=(0, 0, 0, int(170 * k)))
            text_c(d, (W / 2, 490), '1404 – 1438', F_HUGE, AMBER + (int(255 * k),))
        k2 = ramp(t, 5.0, 5.4)
        if k2 > 0:
            x = tx(1912)
            d.line([x, yb - 40, x, yb + 160], fill=CYAN + (int(255 * k2),), width=4)
            d.ellipse([x - 10, yb - 10, x + 10, yb + 10], fill=CYAN + (int(255 * k2),))
            d.text((x - 16, yb + 140), 'Voynich buys it, 1912', font=F_SMALL, fill=CYAN + (int(255 * k2),), anchor='rm')
            text_c(d, (W / 2, 1060), '→ NOT A MODERN FORGERY', F_LABEL, WHITE + (int(255 * k2),))
    top_label(img, 'RADIOCARBON DATING · 2009')
    return img

CAPS6 = [(0.0, 3.0, 'So, was it a modern fake? In 2009, scientists radiocarbon-dated its vellum…', ['fake?', '2009,', 'radiocarbon-dated']),
         (3.0, 7.0, '…to between 1404 and 1438.', ['1404', '1438.'])]


# ---------- S7: the codebreakers ----------
GRID_RNG = np.random.default_rng(31)
GRID = [[int(GRID_RNG.integers(0, 8)) for _ in range(9)] for _ in range(8)]


def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    gx0, gy0, cell = 135, 300, 90
    for r in range(8):
        for c in range(9):
            x, y = gx0 + c * cell, gy0 + r * cell
            d.rectangle([x + 3, y + 3, x + cell - 3, y + cell - 3], fill=(16, 24, 40), outline=(40, 56, 84), width=2)
            glyph(d, x + 26, y + 64, 44, GRID[r][c], (210, 200, 180), 3)
    # scanning beam
    sy = gy0 + (t * 260) % (8 * cell)
    arr = to_arr(img)
    for c in range(9):
        glow(arr, gx0 + c * cell + cell / 2, sy, 40, (110, 210, 255), 0.25)
    img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.line([gx0, sy, gx0 + 9 * cell, sy], fill=CYAN + (200,), width=3)
    # attempt counter
    a = ramp(t, 0.3, 0.7)
    d.rounded_rectangle([170, 1040, 910, 1130], radius=18, fill=(0, 0, 0, int(190 * a)))
    text_c(d, (W / 2, 1085), 'WWII CODEBREAKERS · FRIEDMAN', F_LABEL, WHITE + (int(255 * a),))
    a2 = ramp(t, 4.3, 4.6)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(120 * a2)))
        d.rounded_rectangle([240, 590, 840, 720], radius=22, fill=(0, 0, 0, int(200 * a2)), outline=RED_X + (int(255 * a2),), width=6)
        text_c(d, (W / 2, 655), 'UNSOLVED', F_MED, RED_X + (int(255 * a2),))
    top_label(img, 'CRACKING THE CODE')
    return img

CAPS7 = [(0.0, 6.5, 'Even William and Elizebeth Friedman, top codebreakers of the Second World War, could not crack it.', ['William', 'Elizebeth', 'Friedman,', 'crack'])]


# ---------- S8: theories ----------
THEORIES = [('A SECRET CODE?', CYAN), ('AN INVENTED LANGUAGE?', AMBER), ('AN ELABORATE HOAX?', (230, 120, 255))]


def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    for j, (s, col) in enumerate(THEORIES):
        a = ease(ramp(t, 0.3 + j * 0.9, 0.8 + j * 0.9))
        if a <= 0:
            continue
        y = 360 + j * 210
        x = lerp(-300, 0, a)
        d.rounded_rectangle([110 + x, y - 75, 970 + x, y + 75], radius=24, fill=(16, 24, 40, int(240 * a)), outline=col + (int(255 * a),), width=5)
        text_c(d, (540 + x, y), s, F_MED if len(s) < 18 else font('InterDisplay-Bold.otf', 54), col + (int(255 * a),))
    a2 = ramp(t, 4.4, 4.8)
    if a2 > 0:
        arr = to_arr(img)
        glow(arr, W / 2, 1030, 160, (255, 150, 60), 0.35 * a2)
        img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
        text_c(d, (W / 2, 1030), 'STILL DEBATED', F_MED, WHITE + (int(255 * a2),))
    top_label(img, 'THE THEORIES')
    return img

CAPS8 = [(0.0, 4.4, 'Is it a secret code, an invented language, or an elaborate hoax?', ['code,', 'invented', 'hoax?']),
         (4.4, 6.5, "After more than a century, it's still debated.", ['century,', 'debated.'])]


# ---------- S9: kept at Yale + end ----------
BOOK9 = book_img(PAGES[8], PAGES[9])


def s9(t):
    img = Image.new('RGB', (W, H), BG)
    desk_bg(img)
    arr = to_arr(img)
    glow(arr, BX, BY, 480, (110, 210, 255), 0.12)
    img = to_img(arr)
    k = ease(ramp(t, 0.6, 3.2))
    paste_book(img, BOOK9, BX, BY + 20, lerp(0.9, 0.62, k))
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.8, 1.2) * (1 - ramp(t, 3.8, 4.1))
    if a > 0:
        d.rounded_rectangle([150, 1000, 930, 1120], radius=20, fill=(0, 0, 0, int(180 * a)))
        text_c(d, (W / 2, 1038), 'BEINECKE LIBRARY · YALE', F_LABEL, AMBER + (int(255 * a),))
        text_c(d, (W / 2, 1082), 'since 1969', F_LABEL, WHITE + (int(255 * a),))
    top_label(img, 'TODAY', 1 - ramp(t, 3.8, 4.1))
    a2 = ramp(t, 4.0, 4.4)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(170 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS9 = [(0.0, 4.0, "Today it's kept at Yale… still waiting for someone to read it.", ['Yale…', 'read'])]


SCENES = [
    ('s01', s1, 7.0, CAPS1),
    ('s02', s2, 5.5, CAPS2),
    ('s03', s3, 6.5, CAPS3),
    ('s04', s4, 6.0, CAPS4),
    ('s05', s5, 6.0, CAPS5),
    ('s06', s6, 7.0, CAPS6),
    ('s07', s7, 6.5, CAPS7),
    ('s08', s8, 6.5, CAPS8),
    ('s09', s9, 7.0, CAPS9),
]

SPOKEN = {
    'This book is about 600 years old…': 'This book is about six hundred years old...',
    'About 240 handwritten pages, in a script nobody has ever identified.': 'About two hundred and forty handwritten pages, in a script nobody has ever identified.',
    'In 1912, book dealer Wilfrid Voynich bought it from a Jesuit college near Rome.': 'In nineteen twelve, book dealer Wilfrid Voynich bought it from a Jesuit college near Rome.',
    'once paid 600 gold ducats for it.': 'once paid six hundred gold ducats for it.',
    'So, was it a modern fake? In 2009, scientists radiocarbon-dated its vellum…': 'So, was it a modern fake? In two thousand and nine, scientists radiocarbon dated its vellum...',
    '…to between 1404 and 1438.': 'to between fourteen oh four, and fourteen thirty-eight.',
    'Even William and Elizebeth Friedman, top codebreakers of the Second World War, could not crack it.': 'Even William and Elizabeth Friedman, top codebreakers of the Second World War, could not crack it.',
}


def SFX(tr, G):
    # quiet room air / wind, page swishes, low rumble; natural sounds only
    tr.wind([(0, 0.45), (G('s04', 0), 0.6), (G('s06', 0), 0.4), (G('s08', 0), 0.55), (G('s09', 6.5), 0.5), (G('s09', 7.0), 0.0)])
    tr.whoosh(G('s01', 0.3), G('s01', 1.0), 0.10, 800, 4000)
    tr.rumble(G('s01', 3.8), G('s01', 6.8), 0.22)
    for i in range(4):
        t0 = 0.4 + i * FLIP
        tr.whoosh(G('s02', t0), G('s02', t0 + FLIP * 0.7), 0.16, 1200, 6000)
        tr.snaps(G('s02', t0 + FLIP * 0.6), G('s02', t0 + FLIP * 0.8), 3, 0.08)
    for j in range(3):
        tr.whoosh(G('s03', 0.2 + j * 0.45), G('s03', 0.6 + j * 0.45), 0.10, 1000, 5000)
    tr.whoosh(G('s04', 0.0), G('s04', 2.6), 0.12, 300, 1800)
    tr.whoosh(G('s05', 0.6), G('s05', 1.2), 0.12, 1200, 6000)
    tr.snaps(G('s05', 2.6), G('s05', 4.8), 14, 0.12)
    tr.whoosh(G('s06', 3.3), G('s06', 3.9), 0.12, 400, 2500)
    tr.rumble(G('s06', 3.4), G('s06', 6.5), 0.18)
    tr.rumble(G('s07', 4.3), G('s07', 6.4), 0.22)
    tr.rumble(G('s08', 4.4), G('s08', 6.4), 0.2)
    tr.whoosh(G('s09', 3.6), G('s09', 4.2), 0.10, 300, 1500)
