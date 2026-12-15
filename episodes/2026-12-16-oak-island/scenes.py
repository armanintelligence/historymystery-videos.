"""Episode: The Oak Island Money Pit, Nova Scotia. 200+ years of digging, still no treasure.
Visuals: an earth cross-section with the shaft, log platforms and flooding, a Nova Scotia map, an oak tree
with a block and tackle, an inscribed stone (illustration, invented symbols), a simplified island plan with
the claimed flood tunnel, the 1971 borehole camera, and a geology cross-section (sinkholes, soluble rock,
tides). No people, animals or birds. No real photos: none free and suitable were found.
Facts: The Canadian Encyclopedia, HISTORY (two articles), Wikipedia (Oak Island mystery), Atlas Obscura."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 80, 70)
WATER_C = (60, 150, 230)
SOIL = [(58, 44, 34), (66, 52, 40), (52, 46, 44), (60, 58, 56)]
LOG = (120, 82, 48)
OAK_ISLAND = (-64.297, 44.513)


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


# ---------- sky, ground, the oak ----------
def dusk_sky(img, t, y1):
    d = ImageDraw.Draw(img, 'RGBA')
    y1 = int(y1)
    for y in range(0, y1, 6):
        k = y / max(y1, 1)
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(8, 40, k ** 1.6)), int(lerp(12, 36, k ** 1.6)), int(lerp(24, 58, k ** 1.6))))
    draw_stars(d, t, 0.7, ymax=int(y1 * 0.8))


def oak_tree(d, x, base, s=1.0, sway=0.0, pulley=False, a=255):
    """A broad oak (plant) with an optional block and tackle on a side branch."""
    tr = (48, 36, 28, a)
    d.polygon([(x - 26 * s, base), (x + 26 * s, base), (x + 14 * s, base - 170 * s), (x - 14 * s, base - 170 * s)], fill=tr)
    br = [((0, -150), (-150, -240)), ((0, -160), (170, -250)), ((0, -170), (20, -300)), ((0, -120), (210, -170))]
    for (x0, y0), (x1, y1) in br:
        d.line([(x + x0 * s, base + y0 * s), (x + x1 * s + sway * 6, base + y1 * s)], fill=tr, width=max(3, int(16 * s)))
    rng = np.random.default_rng(4)
    for _ in range(26):
        cx, cy = rng.uniform(-210, 230), rng.uniform(-360, -200)
        r = rng.uniform(55, 90)
        g = int(rng.uniform(46, 70))
        d.ellipse([x + (cx - r) * s + sway * 8, base + (cy - r * 0.8) * s, x + (cx + r) * s + sway * 8, base + (cy + r * 0.8) * s],
                  fill=(26, g, 34, a))
    if pulley:
        px, py = x + 195 * s + sway * 6, base - 166 * s
        rope = py + 150 * s + 6 * math.sin(sway * 3)
        d.line([(px, py), (px, py + 40 * s)], fill=(190, 170, 130, a), width=max(2, int(4 * s)))
        d.rounded_rectangle([px - 22 * s, py + 40 * s, px + 22 * s, py + 100 * s], radius=int(8 * s), fill=(150, 110, 70, a), outline=(220, 190, 140, a), width=3)
        d.ellipse([px - 14 * s, py + 56 * s, px + 14 * s, py + 84 * s], outline=(230, 210, 170, a), width=max(2, int(4 * s)))
        d.line([(px - 8 * s, py + 100 * s), (px - 8 * s, rope)], fill=(190, 170, 130, a), width=max(2, int(4 * s)))
        d.line([(px + 8 * s, py + 100 * s), (px + 8 * s, rope + 20 * s)], fill=(190, 170, 130, a), width=max(2, int(4 * s)))
        return px, py


def ground(img, y0, ybot=1300, seed=2):
    d = ImageDraw.Draw(img, 'RGBA')
    n = len(SOIL)
    for i in range(n):
        ya = y0 + (ybot - y0) * i / n
        d.rectangle([0, ya, W, ybot], fill=SOIL[i])
    rng = np.random.default_rng(seed)
    for _ in range(260):
        x, y = rng.uniform(0, W), rng.uniform(y0 + 10, ybot)
        r = rng.uniform(3, 12)
        c = int(rng.uniform(70, 105))
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(c, c - 8, c - 14, 140))
    d.rectangle([0, y0 - 8, W, y0 + 6], fill=(34, 58, 36))


# ---------- the shaft cross-section ----------
def section(t, surf=620, ppf=6.0, cx=540, wid=150, plats=0, water_top=None, glow_q=0.0, depth_lab=True, tree=True, sky=True, ybot=1300):
    """Earth cross-section with the Money Pit shaft. ppf = pixels per foot. water_top in feet below the surface."""
    img = Image.new('RGB', (W, H), BG)
    if sky:
        dusk_sky(img, t, surf)
    ground(img, surf, ybot)
    d = ImageDraw.Draw(img, 'RGBA')
    bottom = ybot
    d.rectangle([cx - wid / 2, surf, cx + wid / 2, bottom], fill=(16, 14, 14))
    d.line([(cx - wid / 2, surf), (cx - wid / 2, bottom)], fill=(110, 90, 70), width=3)
    d.line([(cx + wid / 2, surf), (cx + wid / 2, bottom)], fill=(110, 90, 70), width=3)
    for i in range(1, plats + 1):
        y = surf + i * 10 * ppf
        if y > bottom:
            break
        d.rectangle([cx - wid / 2 + 3, y - 7, cx + wid / 2 - 3, y + 7], fill=LOG)
        for x in range(int(cx - wid / 2) + 14, int(cx + wid / 2), 28):
            d.ellipse([x - 7, y - 7, x + 7, y + 7], outline=(80, 52, 30), width=2)
    if water_top is not None:
        yw = surf + water_top * ppf
        if yw < bottom:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay, 'RGBA')
            pts = [(x, yw + 5 * math.sin(x / 14 + t * 6)) for x in range(int(cx - wid / 2), int(cx + wid / 2) + 1, 6)]
            ld.polygon(pts + [(cx + wid / 2, bottom), (cx - wid / 2, bottom)], fill=WATER_C + (190,))
            ld.line(pts, fill=(180, 225, 255, 255), width=3)
            img.paste(lay, (0, 0), lay)
            d = ImageDraw.Draw(img, 'RGBA')
    if glow_q > 0:
        arr = to_arr(img)
        glow(arr, cx, bottom - 40, 70, AMBER, glow_q)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    if depth_lab:
        for ft in range(0, 200, 30):
            y = surf + ft * ppf
            if y > bottom - 10:
                break
            d.line([(150, y), (190, y)], fill=GREY, width=3)
            d.text((200, y), f'{ft} FT', font=F_SMALL, fill=GREY, anchor='lm')
    if tree:
        oak_tree(d, cx + 300, surf, 0.8, math.sin(t * 1.3))
    return img


# ---------- S1: hook ----------
def s1(t):
    k = ease(ramp(t, 0, 7.0))
    surge = 0.5 + 0.5 * math.sin(t * 2.6)
    img = section(t, surf=lerp(640, 600, k), ppf=lerp(5.4, 5.8, k), wid=230, plats=8, water_top=lerp(62, 40, k) - 6 * surge,
                  glow_q=1.4 + 0.6 * math.sin(t * 5), tree=False)
    d = ImageDraw.Draw(img, 'RGBA')
    flash = 2.4 < t < 2.55 or 4.6 < t < 4.72
    if flash:
        d.rectangle([0, 0, W, 1300], fill=(255, 255, 255, 60))
    label_box(d, 240, 540, 160)
    f = fit_font(d, '200 YEARS', 940, 175)
    shadow_text(d, (W / 2, 350), '200 YEARS', f, WHITE)
    if t < 3.6:
        shadow_text(d, (W / 2, 475), 'OF DIGGING · STILL NOTHING', font('InterDisplay-Black.otf', 60), AMBER)
    else:
        sc = 1 + 0.4 * (1 - ease(ramp(t, 3.6, 3.9)))
        shadow_text(d, (W / 2, 475), "WHAT'S DOWN THERE?", font('InterDisplay-Black.otf', int(66 * sc)), CYAN)
    top_label(img, 'UNEXPLAINED FILES #22')
    return img

CAPS1 = [(0, 4.2, 'People have dug this one hole for over 200 years.', ['200', 'years.']),
         (4.2, 7.0, "What's down there?", ['down', 'there?'])]


# ---------- S2: map, 1795 ----------
def P(cam, ll):
    x, y = cam.xy(*ll)
    return float(x), float(y)


def s2(t):
    k = ease(ramp(t, 0, 4.2))
    cam = Cam(lerp(-63.2, -64.25, k), lerp(45.0, 44.52, k), lerp(170, 900, k), cy=800)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = P(cam, OAK_ISLAND)
    for i in range(2):
        q = (t * 0.7 + i * 0.5) % 1.0
        r = 18 + 120 * q
        d.ellipse([x - r, y - r, x + r, y + r], outline=AMBER + (int(230 * (1 - q)),), width=4)
    d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=AMBER)
    a = ramp(t, 2.0, 2.4)
    d.text((x + 30, y + 50), 'OAK ISLAND', font=F_MED, fill=WHITE + (int(255 * a),), anchor='lm')
    if k < 0.6:
        hx, hy = P(cam, (-63.57, 44.65))
        d.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=WHITE)
        d.text((hx + 14, hy), 'HALIFAX', font=F_SMALL, fill=WHITE, anchor='lm')
    if t < 2.6:
        headline(d, t, '1795', 'NOVA SCOTIA, CANADA', 0.0, 190)
    else:
        headline(d, t, 'A STRANGE DIP', 'IN THE GROUND, BESIDE AN OLD OAK', 2.6, 140)
    top_label(img, 'MAHONE BAY')
    return img

CAPS2 = [(0, 5.6, '1795: a teenager finds a strange dip in the ground.', ['1795:', 'teenager', 'dip'])]


# ---------- S3: the oak and the tackle ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    dusk_sky(img, t, 900)
    ground(img, 900, 1300, seed=5)
    d = ImageDraw.Draw(img, 'RGBA')
    sc = lerp(1.25, 1.42, ease(ramp(t, 0, 5)))
    # the depression
    dx = 330 + 195 * sc
    d.ellipse([dx - 170, 880, dx + 170, 935], fill=(30, 22, 18))
    d.ellipse([dx - 120, 888, dx + 120, 922], fill=(18, 13, 10))
    px, py = oak_tree(d, 330, 902, sc, math.sin(t * 1.1) * 0.6, pulley=True)
    if t > 1.6:
        a = ramp(t, 1.6, 1.9)
        r = 85 + 6 * math.sin(t * 6)
        cy = py + 70 * sc
        d.ellipse([px - r, cy - r, px + r, cy + r], outline=AMBER + (int(255 * a),), width=6)
        d.text((px + r + 20, cy - 20), 'BLOCK', font=F_SMALL, fill=AMBER + (int(255 * a),), anchor='lm')
        d.text((px + r + 20, cy + 20), '& TACKLE', font=F_SMALL, fill=AMBER + (int(255 * a),), anchor='lm')
    if t > 3.2:
        a = ramp(t, 3.2, 3.5)
        d.line([(dx, 1000), (dx, 945)], fill=CYAN + (int(255 * a),), width=5)
        d.polygon([(dx - 14, 955), (dx + 14, 955), (dx, 935)], fill=CYAN + (int(255 * a),))
        d.text((dx, 1035), 'THE DIP', font=F_SMALL, fill=CYAN + (int(255 * a),), anchor='mm')
    headline(d, t, 'SOMEONE DUG HERE?', 'SIGNS OF A HOIST ON THE OAK ABOVE', 0.0, 110)
    top_label(img, 'AS THE STORY GOES')
    return img

CAPS3 = [(0, 5.0, 'Above it: signs of a block and tackle.', ['block', 'tackle.'])]


# ---------- S4: platforms every 10 feet ----------
def s4(t):
    q = ease(ramp(t, 0.2, 4.6))
    depth = 90 * q
    ppf = 6.6
    scroll = max(0, depth * ppf - 520)
    surf = 700 - scroll
    img = section(t, surf=surf, ppf=ppf, plats=int(depth / 10 + 0.01), tree=False, sky=surf > 0)
    d = ImageDraw.Draw(img, 'RGBA')
    yb = surf + depth * ppf
    if yb < 1300:
        d.rectangle([465, yb - 4, 615, yb + 4], fill=AMBER)
    label_box(d, 240, 520, 170)
    if t < 1.8:
        headline(d, t, 'EVERY 10 FEET', 'A LAYER OF OAK LOGS, SAID THE DIGGERS', 0.0, 130)
    else:
        headline(d, t, f'{int(depth)} FT', 'DOWN, AND DOWN, AND DOWN', 1.8, 190)
    top_label(img, 'THE MONEY PIT')
    return img

CAPS4 = [(0, 5.0, 'Diggers reported log platforms every 10 feet.', ['platforms', '10', 'feet.'])]


# ---------- S5: the inscribed stone ----------
GLYPHS = None


def glyph(d, kind, x, y, s, col):
    w = max(3, int(5 * s))
    if kind == 0:
        d.ellipse([x - 16 * s, y - 16 * s, x + 16 * s, y + 16 * s], outline=col, width=w)
        d.ellipse([x - 4 * s, y - 4 * s, x + 4 * s, y + 4 * s], fill=col)
    elif kind == 1:
        d.polygon([(x, y - 18 * s), (x + 17 * s, y + 14 * s), (x - 17 * s, y + 14 * s)], outline=col, width=w)
    elif kind == 2:
        d.line([(x - 16 * s, y - 16 * s), (x + 16 * s, y + 16 * s)], fill=col, width=w)
        d.line([(x - 16 * s, y + 16 * s), (x + 16 * s, y - 16 * s)], fill=col, width=w)
    elif kind == 3:
        d.line([(x - 16 * s, y), (x + 16 * s, y)], fill=col, width=w)
        for dx in (-10, 0, 10):
            d.ellipse([x + dx * s - 3 * s, y - 14 * s, x + dx * s + 3 * s, y - 8 * s], fill=col)
    elif kind == 4:
        d.rectangle([x - 14 * s, y - 14 * s, x + 14 * s, y + 14 * s], outline=col, width=w)
        d.line([(x, y - 14 * s), (x, y + 14 * s)], fill=col, width=w)
    else:
        d.arc([x - 16 * s, y - 16 * s, x + 16 * s, y + 16 * s], 200, 520, fill=col, width=w)


def s5(t):
    img = Image.new('RGB', (W, H), (12, 12, 16))
    d = ImageDraw.Draw(img, 'RGBA')
    rng = np.random.default_rng(9)
    for _ in range(140):
        x, y = rng.uniform(0, W), rng.uniform(220, 1300)
        r = rng.uniform(6, 22)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(40, 34, 30, 120))
    s = lerp(1.0, 1.1, ease(ramp(t, 0, 6.5)))
    cx, cy = 540, 860
    sw, sh = 380 * s, 220 * s
    stone = [(cx - sw, cy - sh * 0.8), (cx - sw * 0.6, cy - sh), (cx + sw * 0.7, cy - sh * 0.95), (cx + sw, cy - sh * 0.5),
             (cx + sw * 0.95, cy + sh * 0.8), (cx + sw * 0.3, cy + sh), (cx - sw * 0.8, cy + sh * 0.9), (cx - sw * 1.02, cy + sh * 0.2)]
    d.polygon(stone, fill=(46, 52, 46), outline=(90, 100, 88))
    for _ in range(90):
        x, y = rng.uniform(cx - sw * 0.9, cx + sw * 0.9), rng.uniform(cy - sh * 0.8, cy + sh * 0.8)
        d.point((x, y), fill=(70, 80, 70))
    n = int(lerp(0, 24, ease(ramp(t, 0.2, 2.0))))
    rng2 = np.random.default_rng(21)
    kinds = rng2.integers(0, 6, 24)
    for i in range(n):
        gx = cx - sw * 0.72 + (i % 8) * sw * 0.205
        gy = cy - sh * 0.55 + (i // 8) * sh * 0.5
        glyph(d, int(kinds[i]), gx, gy, s * 1.3, (200, 210, 190, 230))
    d.text((cx, cy + sh + 50), 'ILLUSTRATION · NOT THE REAL SYMBOLS', font=F_SMALL, fill=GREY, anchor='mm')
    if t < 2.4:
        headline(d, t, 'AT ~90 FEET', 'A STONE CARVED WITH SYMBOLS', 0.0, 150)
    elif t < 4.6:
        v = lerp(0, 2_000_000, ease(ramp(t, 2.4, 3.6)))
        headline(d, t, f'£{int(v):,}', 'ONE LATER "TRANSLATION": BURIED BELOW', 2.4, 140, AMBER)
    else:
        headline(d, t, 'NOW LOST', 'NOT SEEN SINCE THE EARLY 1900s', 4.6, 170, RED, big_col=RED)
    top_label(img, 'THE INSCRIBED STONE')
    return img

CAPS5 = [(0, 2.6, 'At about 90 feet, a carved stone.', ['90', 'carved', 'stone.']),
         (2.6, 6.5, 'One reading: two million pounds below. Now lost.', ['two', 'million', 'pounds', 'lost.'])]


# ---------- S6: the flood ----------
def s6(t):
    q = ease(ramp(t, 0.6, 4.0))
    wt = lerp(92, 33, q)
    shake = 6 * math.sin(t * 40) * (1 - ramp(t, 0.6, 2.0)) if t > 0.6 else 0
    img = section(t, surf=560 + shake, ppf=7.4, plats=9, water_top=wt if t > 0.5 else None, tree=False)
    d = ImageDraw.Draw(img, 'RGBA')
    if t > 0.5:
        rng = np.random.default_rng(int(t * 20))
        yb = 560 + wt * 7.4
        for _ in range(50):
            x = rng.uniform(470, 610)
            y = yb + rng.uniform(5, 60)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(200, 235, 255, 200))
        for side in (-1, 1):
            for j in range(3):
                yy = 1180 - j * 50
                x0 = 540 + side * 75
                d.line([(x0 + side * 200, yy), (x0, yy - 10)], fill=CYAN + (int(200 * ramp(t, 0.5, 1.0)),), width=6)
                d.polygon([(x0, yy - 10), (x0 + side * 22, yy - 22), (x0 + side * 22, yy + 2)], fill=CYAN)
    label_box(d, 240, 500, 170)
    if t < 2.0:
        headline(d, t, 'FLOODED', 'SEAWATER POURED IN', 0.0, 190, CYAN, y=320)
    else:
        headline(d, t, 'AGAIN AND AGAIN', 'PUMP IT OUT, AND IT FILLS BACK UP', 2.0, 130, CYAN, y=320)
    top_label(img, 'THE TRAP?')
    return img

CAPS6 = [(0, 5.0, 'Then seawater flooded the pit. Again and again.', ['seawater', 'flooded', 'again.'])]


# ---------- S7: the claimed flood tunnel ----------
ISL = [(-430, -40), (-380, -120), (-250, -160), (-90, -140), (40, -170), (200, -150), (330, -90), (420, -20), (400, 60),
       (300, 120), (150, 150), (-20, 130), (-160, 160), (-320, 130), (-420, 60)]


def s7(t):
    img = Image.new('RGB', (W, H), (16, 40, 70))
    d = ImageDraw.Draw(img, 'RGBA')
    for j in range(16):
        y = 240 + j * 70 + 10 * math.sin(t + j)
        d.line([(0, y), (W, y + 6)], fill=(40, 80, 120, 70), width=2)
    s = lerp(1.0, 1.15, ease(ramp(t, 0, 6)))
    cx, cy = 520, 850
    pts = [(cx + x * s, cy + y * s) for x, y in ISL]
    d.polygon([(x + 8, y + 10) for x, y in pts], fill=(10, 24, 40))
    d.polygon(pts, fill=(46, 70, 44), outline=(190, 180, 140))
    rng = np.random.default_rng(3)
    for _ in range(70):
        x, y = rng.uniform(-350, 300), rng.uniform(-110, 100)
        r = rng.uniform(8, 16)
        d.ellipse([cx + (x - r) * s, cy + (y - r) * s, cx + (x + r) * s, cy + (y + r) * s], fill=(34, 58, 34))
    pit = (cx + 230 * s, cy - 40 * s)
    cove = (cx + 410 * s, cy - 10 * s)
    d.arc([cove[0] - 60 * s, cove[1] - 60 * s, cove[0] + 30 * s, cove[1] + 60 * s], 270, 90, fill=(230, 210, 160), width=8)
    d.ellipse([pit[0] - 14, pit[1] - 14, pit[0] + 14, pit[1] + 14], fill=(15, 12, 10), outline=AMBER, width=5)
    d.text((pit[0] - 20, pit[1] - 50), 'MONEY PIT', font=F_SMALL, fill=AMBER, anchor='mm')
    d.text((cove[0] - 30, cove[1] + 95), "SMITH'S COVE", font=F_SMALL, fill=WHITE, anchor='mm')
    q = ease(ramp(t, 0.6, 2.4))
    if q > 0:
        n = 12
        for i in range(int(n * q)):
            k0, k1 = i / n, (i + 0.55) / n
            x0, y0 = lerp(cove[0] - 30 * s, pit[0], k0), lerp(cove[1], pit[1], k0)
            x1, y1 = lerp(cove[0] - 30 * s, pit[0], k1), lerp(cove[1], pit[1], k1)
            d.line([(x0, y0), (x1, y1)], fill=CYAN, width=6)
        d.text(((cove[0] + pit[0]) / 2, pit[1] + 60), '~500 FT TUNNEL?', font=F_SMALL, fill=CYAN, anchor='mm')
    d.text((cx, 1130), 'OAK ISLAND · SIMPLIFIED PLAN · ABOUT 1.6 KM LONG', font=F_SMALL, fill=GREY, anchor='mm')
    if t < 3.0:
        headline(d, t, 'BOOBY TRAP?', 'A SECRET FLOOD TUNNEL FROM THE BEACH', 0.0, 150)
    else:
        headline(d, t, 'COCONUT FIBRE', 'FOUND BY EARLY TREASURE HUNTERS', 3.0, 130, CYAN)
    top_label(img, 'THE TREASURE HUNTERS\' THEORY')
    return img

CAPS7 = [(0, 6.0, 'Hunters blamed a secret flood tunnel from the beach.', ['secret', 'flood', 'tunnel'])]


# ---------- S8: Borehole 10-X, 1971 ----------
def s8(t):
    if t < 3.2:
        q = ease(ramp(t, 0.2, 2.8))
        depth = 200 * q
        ppf = 3.3
        img = section(t, surf=480, ppf=ppf, wid=40, cx=540, tree=False, depth_lab=False, ybot=1300)
        d = ImageDraw.Draw(img, 'RGBA')
        d.rectangle([520, 480, 560, 480 + 215 * ppf], fill=(70, 78, 90))
        d.rectangle([526, 480, 554, 480 + 215 * ppf], fill=(10, 12, 16))
        y = 480 + depth * ppf
        d.line([(540, 480), (540, y)], fill=(200, 200, 200), width=2)
        arr = to_arr(img)
        glow(arr, 540, y + 10, 26, (255, 240, 200), 1.4)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        d.rectangle([532, y - 6, 548, y + 14], fill=(230, 230, 230))
        for ft in (0, 100, 200):
            yy = 480 + ft * ppf
            d.line([(600, yy), (640, yy)], fill=GREY, width=3)
            d.text((650, yy), f'{ft} FT', font=F_SMALL, fill=GREY, anchor='lm')
        label_box(d, 220, 450, 170)
        headline(d, t, f'~{int(depth)} FT', '1971 · BOREHOLE 10-X · A CAMERA GOES DOWN', 0.0, 170, y=300)
        top_label(img, 'THE CAMERA')
        return img
    tt = t - 3.2
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    mx0, my0, mx1, my1 = 140, 560, 940, 1160
    d.rounded_rectangle([mx0 - 24, my0 - 24, mx1 + 24, my1 + 24], radius=30, fill=(40, 44, 52))
    rng = np.random.default_rng(int(t * 30))
    noise = rng.integers(10, 90, ((my1 - my0) // 8, (mx1 - mx0) // 8)).astype(np.uint8)
    nimg = Image.fromarray(noise).resize((mx1 - mx0, my1 - my0), Image.NEAREST).convert('RGB')
    img.paste(nimg, (mx0, my0))
    d = ImageDraw.Draw(img, 'RGBA')
    for j in range(0, my1 - my0, 6):
        d.line([(mx0, my0 + j), (mx1, my0 + j)], fill=(0, 0, 0, 60), width=2)
    d.text((mx0 + 20, my0 + 20), 'REC 1971', font=F_SMALL, fill=(255, 80, 70, 220), anchor='lt')
    headline(d, tt, 'TOO BLURRY', 'NOTHING HAS EVER BEEN CONFIRMED', 0.0, 150, RED)
    top_label(img, 'THE CAMERA')
    return img

CAPS8 = [(0, 3.2, '1971: a camera goes 200 feet down a borehole.', ['1971:', 'camera', '200', 'feet']),
         (3.2, 6.2, 'The images? Too blurry to prove anything.', ['blurry', 'prove'])]


# ---------- S9: the geology ----------
def s9(t):
    img = Image.new('RGB', (W, H), BG)
    dusk_sky(img, t, 560)
    d = ImageDraw.Draw(img, 'RGBA')
    # layers: till, then soluble rock
    d.rectangle([0, 560, W, 760], fill=(70, 56, 42))
    d.rectangle([0, 760, W, 1300], fill=(92, 96, 104))
    for y in range(790, 1300, 46):
        d.line([(0, y), (W, y + 4)], fill=(110, 114, 122), width=2)
    # sea on the right
    tide = 18 * math.sin(t * 1.4)
    d.polygon([(760, 560 + tide), (W, 560 + tide), (W, 760), (820, 760)], fill=(30, 80, 140))
    d.line([(760, 560 + tide), (W, 560 + tide)], fill=(170, 210, 240), width=3)
    # cavities in the rock, filling with water
    cav = [(300, 860, 110, 50), (520, 960, 140, 55), (760, 880, 120, 50), (430, 1110, 160, 60), (720, 1080, 110, 45)]
    fill_q = ease(ramp(t, 1.6, 4.2))
    for i, (x, y, rx, ry) in enumerate(cav):
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(18, 20, 26))
        if fill_q > 0:
            d.ellipse([x - rx * fill_q, y - ry * fill_q, x + rx * fill_q, y + ry * fill_q], fill=WATER_C + (200,))
    # links between cavities and the sea
    if fill_q > 0:
        chain = [(900, 760), (760, 880), (520, 960), (300, 860), (430, 1110), (720, 1080)]
        for (x0, y0), (x1, y1) in zip(chain, chain[1:]):
            d.line([(x0, y0), (lerp(x0, x1, fill_q), lerp(y0, y1, fill_q))], fill=WATER_C + (220,), width=10)
    # the sinkhole funnel, with logs washed in
    d.polygon([(130, 560), (370, 560), (290, 800), (210, 800)], fill=(36, 28, 22))
    la = ramp(t, 3.8, 4.4)
    if la > 0:
        for j, (yy, ang) in enumerate(((620, 8), (690, -10), (760, 5))):
            off = 30 * (1 - la)
            d.line([(170 + j * 8, yy - off - ang), (330 - j * 8, yy - off + ang)], fill=LOG + (int(255 * la),), width=14)
        d.text((250, 840), 'STORM LOGS?', font=F_SMALL, fill=AMBER + (int(255 * la),), anchor='mm')
    d.text((250, 535), 'SINKHOLE', font=F_SMALL, fill=WHITE, anchor='mm')
    d.text((960, 610 + tide), 'TIDE', font=F_SMALL, fill=WHITE, anchor='mm')
    d.text((540, 1215), 'SOLUBLE ROCK: LIMESTONE, ANHYDRITE · SIMPLIFIED', font=F_SMALL, fill=GREY, anchor='mm')
    label_box(d, 220, 470, 150)
    if t < 3.8:
        headline(d, t, 'A SINKHOLE?', 'NATURAL CAVITIES, FILLED BY THE SEA', 0.0, 150, CYAN, y=300)
    else:
        headline(d, t, '"PLATFORMS"?', 'STORMS CAN WASH LOGS INTO SINKHOLES', 3.8, 140, AMBER, y=300)
    top_label(img, 'WHAT GEOLOGISTS SAY')
    return img

CAPS9 = [(0, 3.8, 'Geologists blame natural sinkholes, flooded by tides.', ['natural', 'sinkholes,', 'tides.']),
         (3.8, 6.6, 'Storms can wash logs into them.', ['Storms', 'logs'])]


# ---------- S10: answer, loop, end ----------
T_LOOP, T_END = 3.4, 9.6


def s10(t):
    if t < T_LOOP:
        img = section(t, surf=560, ppf=6.0, plats=9, water_top=34, tree=True)
        d = ImageDraw.Draw(img, 'RGBA')
        d.rectangle([0, 0, W, 1300], fill=(7, 11, 20, 130))
        items = [('LOG LAYERS', AMBER, 0.0), ('A LOST STONE', WHITE, 0.8), ('ENDLESS WATER', CYAN, 1.6)]
        for i, (s, col, t0) in enumerate(items):
            a = ramp(t, t0, t0 + 0.25)
            if a <= 0:
                continue
            sc = 1 + 0.25 * (1 - ease(ramp(t, t0, t0 + 0.3)))
            shadow_text(d, (W / 2, 320 + i * 150), s, font('InterDisplay-Black.otf', int(100 * sc)), col, a)
        shadow_text(d, (W / 2, 790), '= NO PROOF OF TREASURE', font('InterDisplay-Black.otf', 76), WHITE, ramp(t, 2.5, 2.8))
        top_label(img, 'WHAT WE KNOW')
        return img
    tt = t - T_LOOP
    img = section(tt, surf=620, ppf=5.6, wid=230, tree=False, plats=8, water_top=42 - 6 * (0.5 + 0.5 * math.sin(tt * 2.6)), glow_q=1.1 + 0.6 * math.sin(tt * 5))
    d = ImageDraw.Draw(img, 'RGBA')
    end_a = 1 - ramp(t, T_END, T_END + 0.3)
    label_box(d, 240, 540, int(160 * end_a))
    shadow_text(d, (W / 2, 350), 'TREASURE?', fit_font(d, 'TREASURE?', 940, 175), WHITE, end_a)
    shadow_text(d, (W / 2, 475), 'OR JUST A SINKHOLE?', font('InterDisplay-Black.otf', 66), AMBER, end_a * ramp(tt, 0.5, 0.8))
    top_label(img, 'OAK ISLAND · NOVA SCOTIA', end_a)
    a2 = ramp(t, T_END + 0.3, T_END + 0.7)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(T_LOOP, 13.0, "So what's down there: treasure, or a sinkhole?", ['down', 'treasure,', 'sinkhole?'])]


SCENES = [
    ('s01', s1, 7.0, CAPS1),
    ('s02', s2, 5.6, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 6.5, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 6.0, CAPS7),
    ('s08', s8, 6.2, CAPS8),
    ('s09', s9, 6.6, CAPS9),
    ('s10', s10, 13.0, CAPS10),
]

OUTRO = 'Treasure or sinkhole? Comment below, and follow for a new mystery every day.'

SPOKEN = {
    'People have dug this one hole for over 200 years.': 'People have dug this one hole for over two hundred years.',
    '1795: a teenager finds a strange dip in the ground.': 'Seventeen ninety-five. A teenager finds a strange dip in the ground.',
    'Diggers reported log platforms every 10 feet.': 'Diggers reported log platforms every ten feet.',
    'At about 90 feet, a carved stone.': 'At about ninety feet, a carved stone.',
    '1971: a camera goes 200 feet down a borehole.': 'Nineteen seventy-one. A camera goes two hundred feet down a borehole.',
}


def SFX(tr, G):
    tr.wind([(0, 0.3), (G('s02', 0), 0.2), (G('s03', 0), 0.35), (G('s04', 0), 0.15), (G('s06', 0), 0.2),
             (G('s07', 0), 0.3), (G('s08', 0), 0.15), (G('s09', 0), 0.3), (G('s10', 3.4), 0.35), (G('s10', 12.4), 0.15), (G('s10', 13.0), 0.0)])
    tr.boom(G('s01', 0.0), 0.6, 3.0)
    tr.gurgle(G('s01', 0.3), G('s01', 7.0), 0.2)
    tr.boom(G('s01', 2.4), 0.35, 2.5)
    tr.boom(G('s01', 4.6), 0.3, 2.5)
    tr.whoosh(G('s02', 0.0), G('s02', 2.0), 0.2, 300, 2000)
    tr.boom(G('s02', 2.6), 0.3, 2.0)
    tr.snaps(G('s03', 0.5), G('s03', 4.5), 10, 0.12)
    tr.rumble(G('s04', 0.2), G('s04', 4.6), 0.2)
    tr.snaps(G('s04', 0.4), G('s04', 4.6), 20, 0.18)
    tr.boom(G('s05', 0.0), 0.35, 2.0)
    tr.boom(G('s05', 4.6), 0.4, 2.5)
    tr.boom(G('s06', 0.6), 0.7, 3.5)
    tr.rumble(G('s06', 0.6), G('s06', 2.6), 0.35)
    tr.gurgle(G('s06', 0.6), G('s06', 5.0), 0.35)
    tr.waves(G('s07', 0.0), G('s07', 6.0), 0.3)
    tr.whoosh(G('s07', 0.6), G('s07', 2.4), 0.2, 200, 1500)
    tr.rumble(G('s08', 0.2), G('s08', 2.8), 0.2)
    tr.crackle(G('s08', 3.2), G('s08', 6.2), 0.2)
    tr.waves(G('s09', 0.0), G('s09', 6.6), 0.25)
    tr.gurgle(G('s09', 1.6), G('s09', 4.2), 0.25)
    tr.boom(G('s10', 2.5), 0.35, 2.0)
    tr.gurgle(G('s10', 3.4), G('s10', 13.0), 0.2)
    tr.boom(G('s10', 3.4), 0.55, 3.0)
