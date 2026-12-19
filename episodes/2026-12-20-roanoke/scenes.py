"""Episode: The Roanoke Colony. In 1590 John White came back to find his colony gone and one word,
CROATOAN, carved on a post. Where did they go?
Visuals: a drawn palisade post with CROATOAN carved on it in a night storm (labelled illustration), a
real-coastline map of Roanoke Island, an Atlantic map of White's voyage with a year counter, the empty
settlement at dusk (houses taken down), a close-up of the carved post and the 'CRO' tree, a NASA ISS photo
of the Outer Banks with Hatteras Island (Croatoan) marked, a real photo of a bald cypress, a tree-ring
diagram of the 1587-1589 drought, and a soil cross-section of the 2025 Hatteras dig.
No people, animals or birds: the colonists are only ever a number. No music.
Facts: NPS Fort Raleigh (1590 Rescue Voyage; Major Theories; The John White Colony; Fort Raleigh article),
NC DNCR (Origins of the Lost Colony mystery), ScienceDaily / Univ. of Arkansas (Stahle et al., Science 1998),
History.com and Live Science (2025 Hatteras hammerscale finds, M. Horton; skeptics C. Ewen, W. Leeson)."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageOps
from lib import *

RED = (255, 80, 70)
WOOD = (118, 92, 64)
WOOD_D = (78, 60, 44)
WOOD_L = (196, 170, 128)
EARTH = (64, 52, 40)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-20-roanoke')
PHOTO_OBX = os.path.join(PH, 'outer-banks-iss.jpg')
PHOTO_CYP = os.path.join(PH, 'bald-cypress.jpg')

ROANOKE = (-75.68, 35.89)
HATTERAS = (-75.55, 35.30)
ENGLAND = (-4.1, 50.4)


def fit_font(d, s, maxw, start=150):
    size = start
    while size > 40:
        f = font('InterDisplay-Black.otf', size)
        if d.textlength(s, font=f) <= maxw:
            return f
        size -= 6
    return font('InterDisplay-Black.otf', 40)


def shadow_text(d, xy, s, f, fill, a=1.0, anchor='mm'):
    if a <= 0:
        return
    x, y = xy
    for dx, dy in ((4, 4), (-2, 3), (3, -2)):
        d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, int(200 * a)), anchor=anchor)
    d.text((x, y), s, font=f, fill=fill + (int(255 * a),), anchor=anchor)


def label_box(d, y0, y1, a=150):
    d.rounded_rectangle([70, y0, W - 70, y1], radius=30, fill=(0, 0, 0, a))


def headline(d, t, big, sub, t0=0.0, big_size=140, sub_col=AMBER, y=330, a=1.0, big_col=WHITE):
    f = fit_font(d, big, 900, big_size)
    sc = 1 + 0.3 * (1 - ease(ramp(t, t0, t0 + 0.3)))
    f = font('InterDisplay-Black.otf', max(40, int(f.size * sc)))
    shadow_text(d, (W / 2, y), big, f, big_col, a)
    if sub:
        shadow_text(d, (W / 2, y + 115), sub, F_LABEL, sub_col, a)


# ---------- drawn pieces ----------
def storm_sky(img, t, horizon=1000):
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(0, horizon, 6):
        k = y / horizon
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(8, 34, k)), int(lerp(12, 40, k)), int(lerp(24, 60, k))))
    for i in range(7):
        yy = 230 + i * 80 + 12 * math.sin(t * 0.8 + i)
        x0 = -260 + ((t * 45 + i * 190) % 420)
        d.ellipse([x0, yy - 55, x0 + 1550, yy + 55], fill=(30, 36, 52, 120))


def lightning(img, t, times, seed=1, x_range=(150, 930)):
    d = ImageDraw.Draw(img, 'RGBA')
    for t0 in times:
        if t0 < t < t0 + 0.14:
            rng = np.random.default_rng(int(t0 * 10) + seed)
            x, y = rng.uniform(*x_range), 560
            pts = [(x, y)]
            for _ in range(8):
                x += rng.uniform(-45, 45); y += rng.uniform(35, 60)
                pts.append((x, y))
            d.line(pts, fill=(235, 235, 255), width=6)
            d.rectangle([0, 0, W, 1300], fill=(255, 255, 255, 50))


def rain(d, t, n=140, seed=4):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x0, sp, ph = rng.uniform(0, W + 200), rng.uniform(900, 1300), rng.uniform(0, 2)
        y = (ph * 700 + t * sp) % 1150 + 180
        d.line([(x0 - y * 0.12, y), (x0 - y * 0.12 - 14, y + 40)], fill=(170, 190, 215, 100), width=2)


def log(d, x, w, top, base, col=WOOD, a=255, point=True):
    """One sharpened palisade log (a plain wooden stake)."""
    d.rectangle([x - w / 2, top, x + w / 2, base], fill=col + (a,))
    d.line([(x - w / 2 + 4, top), (x - w / 2 + 4, base)], fill=WOOD_D + (a,), width=4)
    d.line([(x + w * 0.18, top + 20), (x + w * 0.18, base)], fill=WOOD_D + (int(a * 0.5),), width=2)
    if point:
        d.polygon([(x - w / 2, top), (x + w / 2, top), (x, top - w * 0.9)], fill=col + (a,))


def palisade(d, base, t, a=255, gap_center=None, scale=1.0, light=1.0):
    rng = np.random.default_rng(7)
    x = -20
    while x < W + 40:
        w = rng.uniform(56, 72) * scale
        h = rng.uniform(330, 380) * scale
        if gap_center is None or abs(x - gap_center) > 250:
            c = tuple(int(v * light * rng.uniform(0.85, 1.05)) for v in WOOD)
            log(d, x, w, base - h, base, c, a)
        x += w + 4


def carved_post(d, cx, top, base, w, letters=1.0, a=255, word='CROATOAN', fsize=78):
    """A tall round log post with a blaze (bark taken off) and a word cut into it."""
    n_str = 40
    for i in range(n_str):
        u = (i + 0.5) / n_str * 2 - 1
        k = 0.45 + 0.6 * math.sqrt(max(0.0, 1 - u * u))
        col = tuple(int(min(255, v * k)) for v in WOOD)
        x0 = cx - w / 2 + i * w / n_str
        d.rectangle([x0, top, x0 + w / n_str + 1, base], fill=col + (a,))
    # sharpened top
    d.polygon([(cx - w / 2, top + 2), (cx + w / 2, top + 2), (cx + w * 0.08, top - w * 0.32), (cx - w * 0.06, top - w * 0.3)], fill=WOOD + (a,))
    d.polygon([(cx - w / 2, top + 2), (cx - w * 0.06, top - w * 0.3), (cx - w * 0.2, top + 2)], fill=WOOD_D + (a,))
    # bark grooves
    for kk in range(9):
        xx = cx - w / 2 + 18 + kk * (w - 36) / 8
        d.line([(xx, top + 20), (xx + 5 * math.sin(kk), base)], fill=WOOD_D + (int(a * 0.8),), width=3)
    # blaze: bark removed, pale wood
    by0, by1 = top + 150, top + 330
    d.rounded_rectangle([cx - w / 2 + 16, by0, cx + w / 2 - 16, by1], radius=40, fill=WOOD_L + (a,))
    for i in range(5):
        yy = by0 + 24 + i * 34
        d.line([(cx - w / 2 + 40, yy), (cx + w / 2 - 40, yy + 6)], fill=(176, 150, 110, int(a * 0.5)), width=2)
    n = int(round(len(word) * letters))
    if n > 0:
        f = font('InterDisplay-Black.otf', fsize)
        full = d.textlength(word, font=f)
        x0 = cx - full / 2
        y = (by0 + by1) / 2
        d.text((x0 + 3, y + 3), word[:n], font=f, fill=(235, 215, 175, a), anchor='lm')
        d.text((x0, y), word[:n], font=f, fill=(58, 40, 26, a), anchor='lm')


def ground(d, y0, col=(26, 32, 30)):
    d.rectangle([0, y0, W, 1300], fill=col)


def post_scene(t, letters=1.0, flashes=(), seed=1):
    img = Image.new('RGB', (W, H), BG)
    storm_sky(img, t, 1100)
    lightning(img, t, flashes, seed=seed)
    d = ImageDraw.Draw(img, 'RGBA')
    ground(d, 1120)
    palisade(d, 1160, t, 255, gap_center=540, scale=1.0, light=0.55)
    carved_post(d, 540, 700, 1250, 480, letters, fsize=74)
    rain(d, t)
    return img, d


# ---------- S1: hook ----------
def s1(t):
    img, d = post_scene(t, 1.0, (0.05, 1.8, 3.6, 4.8))
    label_box(d, 220, 500, 165)
    if t < 2.9:
        headline(d, t, 'ONE WORD LEFT', 'THE LOST COLONY OF ROANOKE · 1590', -1.0, 160, y=320)  # no pop: fully readable on frame 1
    else:
        headline(d, t, 'WHERE DID THEY GO?', 'A WHOLE COLONY VANISHED', 2.9, 130, AMBER, y=320, big_col=CYAN)
    d.text((W / 2, 1232), 'ILLUSTRATION', font=F_SMALL, fill=(255, 255, 255, 150), anchor='mm')
    top_label(img, 'UNEXPLAINED FILES #26')
    return img

CAPS1 = [(0, 2.9, 'In 1590, a whole English colony had vanished.', ['1590,', 'colony', 'vanished.']),
         (2.9, 5.5, 'It left one carved word.', ['one', 'word.'])]


# ---------- S2: Roanoke Island (real coastline map) ----------
def ring(d, x, y, t, col=CYAN, r0=18, a=1.0):
    r = r0 + 4 * math.sin(t * 6)
    d.ellipse([x - r, y - r, x + r, y + r], outline=col + (int(255 * a),), width=6)
    rr = r0 + 40 * ((t * 1.2) % 1)
    d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col + (int(200 * a * (1 - (t * 1.2) % 1)),), width=3)


def s2(t):
    img = Image.new('RGB', (W, H), BG)
    z = lerp(150, 330, ease(ramp(t, 0, 4.0)))
    cam = Cam(lerp(-76.6, -75.75, ease(ramp(t, 0, 4.0))), lerp(35.6, 35.85, ease(ramp(t, 0, 4.0))), z, cy=820)
    draw_map(img, cam, rivers=False)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*ROANOKE)
    a = ramp(t, 0.6, 0.9)
    ring(d, x, y, t, AMBER, 26, a)
    lx = min(max(x - 40, 640), 1000)
    d.text((lx, y + 80), 'ROANOKE ISLAND', font=F_MED, fill=WHITE + (int(255 * a),), anchor='rm')
    ax, ay = cam.xy(-74.9, 35.75)
    d.text((min(ax, W - 120), ay), 'ATLANTIC', font=F_LABEL, fill=GREY, anchor='mm')
    n = int(100 * ease(ramp(t, 0.3, 3.0)))
    label_box(d, 220, 500, 150)
    f = font('InterDisplay-Black.otf', 170)
    shadow_text(d, (W / 2, 330), f'{n}+' if n >= 100 else f'{n}', f, AMBER)
    shadow_text(d, (W / 2, 450), 'SETTLERS · MEN, WOMEN AND CHILDREN', F_LABEL, WHITE)
    d.text((W / 2, 560), 'NORTH CAROLINA · 1587', font=F_LABEL, fill=CYAN, anchor='mm')
    top_label(img, 'THE COLONY')
    return img

CAPS2 = [(0, 5.5, 'In 1587, over a hundred settlers landed on Roanoke Island.', ['hundred', 'Roanoke'])]


# ---------- S3: the voyage and the war ----------
def small_ship(d, x, y, s=1.0, col=(220, 210, 185), a=255):
    d.polygon([(x - 34 * s, y), (x + 34 * s, y), (x + 24 * s, y + 14 * s), (x - 24 * s, y + 14 * s)], fill=(90, 70, 50, a))
    d.line([(x, y), (x, y - 52 * s)], fill=(90, 70, 50, a), width=max(2, int(3 * s)))
    d.polygon([(x - 26 * s, y - 46 * s), (x + 26 * s, y - 46 * s), (x + 22 * s, y - 8 * s), (x - 22 * s, y - 8 * s)], fill=col + (a,))


def s3(t):
    img = Image.new('RGB', (W, H), BG)
    cam = Cam(-40, 43, lerp(13, 14.5, ease(t / 6.5)), cy=830)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    sx, sy = cam.xy(*ROANOKE)
    ex, ey = cam.xy(*ENGLAND)
    q = ease(ramp(t, 0.3, 2.6))
    pts = []
    for i in range(61):
        k = i / 60 * q
        pts.append((lerp(sx, ex, k), lerp(sy, ey, k) - 160 * math.sin(math.pi * k)))
    if len(pts) > 1:
        for i in range(0, len(pts) - 1, 2):
            d.line([pts[i], pts[i + 1]], fill=AMBER, width=7)
        small_ship(d, *pts[-1], 1.0)
    for (x, y, lab) in ((sx, sy, 'ROANOKE'), (ex, ey, 'ENGLAND')):
        r = 14 + 3 * math.sin(t * 6)
        d.ellipse([x - r, y - r, x + r, y + r], outline=CYAN, width=5)
        d.text((x, y + 50), lab, font=F_LABEL, fill=WHITE, anchor='mm')
    label_box(d, 220, 500, 155)
    if t < 3.1:
        headline(d, t, 'GOV. JOHN WHITE', 'SAILS TO ENGLAND FOR SUPPLIES · 1587', 0.0, 140, y=320)
    else:
        yr = 1587 + int(3 * ease(ramp(t, 3.3, 5.4)) + 0.001)
        f = font('InterDisplay-Black.otf', 170)
        shadow_text(d, (W / 2, 315), str(yr), f, CYAN if yr < 1590 else AMBER)
        shadow_text(d, (W / 2, 445), 'WAR WITH SPAIN · THE 1588 ARMADA', F_LABEL, RED)
    top_label(img, 'THE DELAY')
    return img

CAPS3 = [(0, 3.1, 'Their governor sailed to England for supplies.', ['governor', 'England']),
         (3.1, 6.5, 'War with Spain kept him away three years.', ['Spain', 'three', 'years.'])]


# ---------- S4: the return, an empty settlement ----------
def house(d, x, base, w, h, a):
    d.rectangle([x - w / 2, base - h, x + w / 2, base], fill=(96, 76, 56, a))
    d.polygon([(x - w / 2 - 14, base - h), (x + w / 2 + 14, base - h), (x, base - h - h * 0.7)], fill=(70, 58, 44, a))
    d.rectangle([x - 14, base - 50, x + 14, base], fill=(40, 30, 22, a))


def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # dusk sky
    for y in range(0, 1000, 6):
        k = y / 1000
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(10, 90, k ** 2)), int(lerp(14, 60, k ** 2)), int(lerp(28, 60, k ** 2))))
    draw_stars(d, t, 0.4, ymax=520)
    # sound and shore
    d.rectangle([0, 900, W, 1300], fill=(16, 40, 62))
    for i in range(10):
        xx = (i * 130 + t * 60) % (W + 200) - 100
        d.arc([xx - 60, 905 + (i % 3) * 18, xx + 60, 935 + (i % 3) * 18], 180, 360, fill=(120, 150, 175, 120), width=3)
    d.polygon([(0, 1010), (W, 960), (W, 1300), (0, 1300)], fill=(38, 44, 34))
    # the ship arriving on the left
    small_ship(d, lerp(-60, 170, ease(ramp(t, 0, 2.5))), 935, 2.2)
    # enclosure (3/4 view): back logs, houses, front logs
    gone = ease(ramp(t, 1.6, 3.2))
    for i, (x, w, h) in enumerate(((430, 150, 120), (640, 170, 130), (850, 150, 115))):
        house(d, x, 1120, w, h + 40, int(255 * (1 - gone)))
        if gone > 0:
            d.rectangle([x - w / 2, 1100, x + w / 2, 1122], outline=(200, 180, 140, int(220 * gone)), width=4)
            d.text((x, 1060), 'GONE', font=F_SMALL, fill=RED + (int(220 * gone),), anchor='mm')
    rng = np.random.default_rng(3)
    for x in range(300, 1010, 44):
        log(d, x, 38, 1215 - rng.uniform(70, 95), 1225, tuple(int(v * 0.8) for v in WOOD))
    label_box(d, 220, 500, 155)
    if t < 3.0:
        headline(d, t, '18 AUGUST 1590', 'WHITE FINALLY RETURNS', 0.0, 150, y=320)
    else:
        headline(d, t, 'EMPTY', 'HOUSES TAKEN DOWN · NO SIGN OF A FIGHT', 3.0, 170, RED, y=320, big_col=RED)
    d.text((W / 2, 1232), 'ILLUSTRATION', font=F_SMALL, fill=(255, 255, 255, 140), anchor='mm')
    top_label(img, 'THE RETURN')
    return img

CAPS4 = [(0, 6.0, 'When he returned, the houses were taken down. No sign of a fight.', ['returned,', 'taken', 'down.', 'fight.'])]


# ---------- S5: the message ----------
def tree_trunk(d, cx, top, base, w, word='CRO', a=255):
    d.polygon([(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2 + 30, base), (cx - w / 2 - 30, base)], fill=(70, 62, 50, a))
    for k in range(5):
        xx = cx - w / 2 + 12 + k * (w - 24) / 4
        d.line([(xx, top), (xx + (k - 2) * 8, base)], fill=(48, 42, 34, a), width=4)
    by = top + 240
    d.ellipse([cx - w / 2 + 16, by - 70, cx + w / 2 - 16, by + 70], fill=WOOD_L + (a,))
    f = font('InterDisplay-Black.otf', 62)
    d.text((cx + 2, by + 2), word, font=f, fill=(235, 215, 175, a), anchor='mm')
    d.text((cx, by), word, font=f, fill=(58, 40, 26, a), anchor='mm')


def s5(t):
    img = Image.new('RGB', (W, H), BG)
    storm_sky(img, t, 1100)
    d = ImageDraw.Draw(img, 'RGBA')
    ground(d, 1150)
    k = ease(ramp(t, 0.0, 6.0))
    # the CRO tree slides in at the right after the post is read
    ta = ease(ramp(t, 2.0, 2.6))
    if ta > 0:
        tree_trunk(d, lerp(1180, 910, ta), 620, 1260, 230, 'CRO', int(255 * ta))
        d.text((lerp(1180, 910, ta), 1080), '"CRO" ON A TREE', font=F_SMALL, fill=AMBER + (int(255 * ta),), anchor='mm')
    letters = ramp(t, 0.1, 1.6)
    cx = lerp(540, 400, ta)
    carved_post(d, cx, 700, 1260, int(lerp(500, 460, ta)), letters, fsize=int(lerp(76, 68, ta)))
    rain(d, t, 90, seed=9)
    label_box(d, 220, 500, 160)
    if t < 3.2:
        headline(d, t, 'CROATOAN', 'CARVED ON A POST OF THE FORT', 0.0, 170, y=320, big_col=AMBER)
    else:
        headline(d, t, 'NO CROSS', 'THE AGREED SIGN IF THEY WERE FORCED OUT', 3.2, 170, WHITE, y=320, big_col=RED)
    d.text((W / 2, 1232), 'ILLUSTRATION', font=F_SMALL, fill=(255, 255, 255, 140), anchor='mm')
    top_label(img, 'THE MESSAGE')
    return img

CAPS5 = [(0, 6.0, 'Carved on a post: CROATOAN. And no cross, their agreed danger sign.', ['CROATOAN.', 'no', 'cross,'])]


# ---------- S6: Croatoan = Hatteras Island (real ISS photo) ----------
# photo is 1017x495, north points to the upper right; the coast's sharp elbow is Cape Hatteras
CAPE = (620, 410)
_OBX = {}


def obx_img():
    if 'img' not in _OBX:
        im = Image.open(PHOTO_OBX).convert('RGB')
        _OBX['img'] = ImageOps.autocontrast(im, cutoff=1)
    return _OBX['img']


def s6(t):
    img = Image.new('RGB', (W, H), BG)
    src = obx_img()
    sw, sh = src.size
    k = ease(t / 6.5)
    z = lerp(1.0, 1.35, k)
    # panel 1080 x 620 at y=600; crop centred between the middle and the cape
    pw, ph = W, 620
    s = max(pw / sw, ph / sh) * z
    cw, ch = pw / s, ph / s
    fx, fy = lerp(sw * 0.5, CAPE[0], k * 0.6), lerp(sh * 0.5, CAPE[1] - 60, k * 0.6)
    x0 = min(max(fx - cw / 2, 0), sw - cw)
    y0 = min(max(fy - ch / 2, 0), sh - ch)
    crop = src.transform((pw, ph), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
    arr = np.asarray(crop, np.float32) * 0.92
    img.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), (0, 600))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 600, W, 1220], outline=(255, 255, 255, 60), width=2)
    cxp, cyp = (CAPE[0] - x0) * s, 600 + (CAPE[1] - y0) * s
    a = ramp(t, 0.8, 1.1)
    ring(d, cxp, cyp, t, AMBER, 30, a)
    d.line([(cxp - 40, cyp - 40), (cxp - 170, cyp - 150)], fill=AMBER + (int(255 * a),), width=6)
    d.text((cxp - 180, cyp - 180), 'CAPE HATTERAS', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='mm')
    # north arrow: north is to the upper right in this photo
    nx, ny = 960, 690
    d.line([(nx - 30, ny + 30), (nx + 22, ny - 22)], fill=WHITE, width=5)
    d.polygon([(nx + 36, ny - 36), (nx + 4, ny - 26), (nx + 26, ny - 4)], fill=WHITE)
    d.text((nx - 46, ny + 44), 'N', font=F_LABEL, fill=WHITE, anchor='mm')
    d.text((W / 2, 560), 'OUTER BANKS, NORTH CAROLINA · FROM THE ISS', font=F_SMALL, fill=GREY, anchor='mm')
    label_box(d, 220, 500, 155)
    if t < 3.3:
        headline(d, t, 'CROATOAN', "TODAY'S HATTERAS ISLAND, TO THE SOUTH", 0.0, 170, y=320, big_col=AMBER)
    else:
        headline(d, t, 'HATTERAS ISLAND', 'HOME OF THE CROATOAN PEOPLE', 3.3, 140, CYAN, y=320, big_col=CYAN)
    top_label(img, 'REAL PHOTO · NASA / ISS')
    return img

CAPS6 = [(0, 6.5, "Croatoan was an island to the south: today's Hatteras.", ['Croatoan', 'Hatteras.'])]


# ---------- S7: bald cypress (real photo) ----------
S7_ARGS = dict(zoom=(1.0, 1.18), pan=(0.46, 0.45, 0.46, 0.6), top=200, bottom=1300)


def s7(t):
    img = photo(PHOTO_CYP, t, 5.5, dim=0.8, **S7_ARGS)
    d = ImageDraw.Draw(img, 'RGBA')
    label_box(d, 240, 520, 160)
    if t < 2.8:
        headline(d, t, 'ANCIENT TREES', 'BALD CYPRESS · SWAMPS OF THE U.S. SOUTHEAST', 0.0, 150, y=340)
    else:
        yr = int(lerp(1984, 1185, ease(ramp(t, 2.8, 4.8))))
        f = font('InterDisplay-Black.otf', 160)
        shadow_text(d, (W / 2, 335), str(yr), f, CYAN)
        shadow_text(d, (W / 2, 455), 'TREE-RING RECORDS BACK TO AD 1185', F_LABEL, AMBER)
    top_label(img, 'REAL PHOTO · BALD CYPRESS, S. CAROLINA')
    return img

CAPS7 = [(0, 5.5, 'Old bald cypress trees hold a clue in their rings.', ['bald', 'cypress', 'rings.'])]


# ---------- S8: tree-ring diagram ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    cx, cy, SC = 370, 900, 0.8
    rng = np.random.default_rng(12)
    widths = rng.uniform(9, 16, 26)
    drought = (17, 18, 19)  # three thin rings
    for i in drought:
        widths[i] = 3.2
    R = (40 + widths.sum()) * SC
    grow = ease(ramp(t, 0.0, 1.6))
    d.ellipse([cx - R - 26, cy - R - 26, cx + R + 26, cy + R + 26], fill=(70, 54, 38))  # bark
    r = R
    for i in range(len(widths) - 1, -1, -1):
        col = (212, 182, 132) if i % 2 == 0 else (196, 164, 116)
        rr = (40 + widths[:i + 1].sum()) * SC * (0.6 + 0.4 * grow)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col, outline=(150, 112, 72), width=3)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(120, 86, 52))
    hl = ramp(t, 1.4, 1.8)
    if hl > 0:
        r0 = (40 + widths[:drought[0]].sum()) * SC * (0.6 + 0.4 * grow)
        r1 = (40 + widths[:drought[-1] + 1].sum()) * SC * (0.6 + 0.4 * grow)
        pulse = 0.6 + 0.4 * math.sin(t * 7)
        for rr in (r0, r1):
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=RED + (int(255 * hl * pulse),), width=6)
        d.line([(cx + r1, cy), (720, cy)], fill=RED + (int(255 * hl),), width=5)
        d.text((730, cy - 40), '1587–1589', font=F_MED, fill=RED + (int(255 * hl),), anchor='lm')
        d.text((730, cy + 30), 'THIN RINGS', font=F_LABEL, fill=WHITE + (int(255 * hl),), anchor='lm')
        d.text((730, cy + 75), '= DRY YEARS', font=F_LABEL, fill=WHITE + (int(255 * hl),), anchor='lm')
    label_box(d, 220, 500, 155)
    n = int(800 * ease(ramp(t, 1.8, 3.6)))
    f = font('InterDisplay-Black.otf', 170)
    shadow_text(d, (W / 2, 315), f'{n}', f, AMBER)
    shadow_text(d, (W / 2, 445), 'WORST DROUGHT IN 800 YEARS', F_LABEL, WHITE)
    d.text((W / 2, 545), 'DIAGRAM · STAHLE ET AL., SCIENCE, 1998', font=F_SMALL, fill=GREY, anchor='mm')
    top_label(img, 'THE SCIENCE')
    return img

CAPS8 = [(0, 5.5, "They reveal the area's worst drought in 800 years, just as the colony vanished.", ['worst', 'drought', '800'])]


# ---------- S9: the 2025 Hatteras dig (cross-section) ----------
def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # sky strip and sand surface with dune grass (plants)
    d.rectangle([0, 560, W, 640], fill=(22, 34, 52))
    layers = [(640, 700, (186, 164, 120), 'SAND'), (700, 860, (150, 140, 122), 'SHELL LAYER'), (860, 1060, (86, 70, 52), 'OLDER SOIL'), (1060, 1250, (58, 48, 38), '')]
    for y0, y1, col, lab in layers:
        d.rectangle([0, y0, W, y1], fill=col)
    rng = np.random.default_rng(5)
    for _ in range(260):
        x, y = rng.uniform(0, W), rng.uniform(706, 855)
        rx, ry = rng.uniform(5, 13), rng.uniform(3, 7)
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(214, 206, 190))
    for x in range(30, W, 44):
        h = rng.uniform(30, 60)
        d.line([(x, 640), (x - 10, 640 - h)], fill=(110, 130, 70), width=3)
        d.line([(x + 6, 640), (x + 16, 640 - h * 0.8)], fill=(96, 118, 62), width=3)
    for y0, y1, col, lab in layers:
        if lab:
            tw = d.textlength(lab, font=F_SMALL)
            d.rounded_rectangle([76, (y0 + y1) / 2 - 24, 104 + tw, (y0 + y1) / 2 + 24], radius=12, fill=(0, 0, 0, 150))
            d.text((90, (y0 + y1) / 2), lab, font=F_SMALL, fill=(255, 255, 255, 230), anchor='lm')
    # the pit under the shell layer
    pit = [(560, 860), (900, 860), (860, 1020), (600, 1030)]
    d.polygon(pit, fill=(44, 34, 26))
    # dig trench edges revealing it
    rv = ease(ramp(t, 0.2, 1.4))
    d.line([(520, 640), (520, 1060)], fill=(255, 255, 255, int(120 * rv)), width=3)
    d.line([(940, 640), (940, 1060)], fill=(255, 255, 255, int(120 * rv)), width=3)
    # glinting iron flakes (hammerscale)
    arr = to_arr(img)
    ga = ramp(t, 1.0, 1.6)
    for i in range(34):
        x = rng.uniform(610, 860); y = rng.uniform(900, 1005)
        glow(arr, x, y, 7, (120, 150, 190), ga * (0.6 + 0.4 * math.sin(t * 6 + i)))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    if ga > 0:
        d.line([(860, 960), (980, 1130)], fill=CYAN + (int(255 * ga),), width=5)
        d.text((980, 1165), 'IRON FLAKES', font=F_LABEL, fill=CYAN + (int(255 * ga),), anchor='rm')
    label_box(d, 220, 500, 155)
    if t < 3.4:
        headline(d, t, 'HATTERAS DIG · 2025', 'HAMMERSCALE: WASTE FROM FORGING IRON', 0.0, 130, y=320)
    else:
        headline(d, t, 'NOT PROOF YET', 'DATED TO THAT ERA · NOT YET PEER-REVIEWED', 3.4, 150, AMBER, y=320, big_col=RED)
    d.text((W / 2, 1180), 'DIAGRAM · NOT TO SCALE', font=F_SMALL, fill=GREY, anchor='mm')
    top_label(img, 'THE NEW CLUE')
    return img

CAPS9 = [(0, 6.5, 'On Hatteras, archaeologists found iron-working waste from that era.', ['Hatteras,', 'iron-working', 'era.'])]


# ---------- S10: loop and end ----------
T_FOLLOW = 7.6


def s10(t):
    img, d = post_scene(t, 1.0, (0.1, 2.6, 5.0), seed=5)
    end_a = 1 - ramp(t, T_FOLLOW, T_FOLLOW + 0.3)
    label_box(d, 220, 500, int(165 * end_a))
    if t < 3.6:
        headline(d, t, 'WHERE DID THEY GO?', 'STILL UNSOLVED AFTER 400+ YEARS', 0.0, 130, y=320, a=end_a, big_col=CYAN)
    else:
        headline(d, t, 'CROATOAN · DROUGHT?', 'OR SOMEWHERE ELSE?', 3.6, 120, AMBER, y=320, a=end_a)
    d.text((W / 2, 1232), 'ILLUSTRATION', font=F_SMALL, fill=(255, 255, 255, int(150 * end_a)), anchor='mm')
    top_label(img, 'THE LOST COLONY', end_a)
    a2 = ramp(t, T_FOLLOW + 0.3, T_FOLLOW + 0.7)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, 4.5, 'So where did the people behind that one word go?', ['where', 'one', 'word', 'go?'])]


SCENES = [
    ('s01', s1, 5.5, CAPS1),
    ('s02', s2, 5.0, CAPS2),
    ('s03', s3, 6.5, CAPS3),
    ('s04', s4, 6.0, CAPS4),
    ('s05', s5, 6.0, CAPS5),
    ('s06', s6, 6.5, CAPS6),
    ('s07', s7, 5.5, CAPS7),
    ('s08', s8, 5.5, CAPS8),
    ('s09', s9, 6.5, CAPS9),
    ('s10', s10, 10.0, CAPS10),
]

OUTRO = "Croatoan, or the drought? Comment below, and follow for a new mystery every day."

SPOKEN = {
    'In 1590, a whole English colony had vanished.': 'In fifteen ninety, a whole English colony had vanished.',
    'In 1587, over a hundred settlers landed on Roanoke Island.': 'In fifteen eighty-seven, over a hundred settlers landed on Roanoke Island.',
    'Carved on a post: CROATOAN. And no cross, their agreed danger sign.': 'Carved on a post: Croatoan. And no cross, their agreed danger sign.',
    "They reveal the area's worst drought in 800 years, just as the colony vanished.": "They reveal the area's worst drought in eight hundred years, just as the colony vanished.",
}


def SFX(tr, G):
    tr.wind([(0, 0.5), (G('s02', 0), 0.2), (G('s03', 0), 0.2), (G('s04', 0), 0.3), (G('s05', 0), 0.45), (G('s06', 0), 0.2),
             (G('s07', 0), 0.3), (G('s08', 0), 0.15), (G('s09', 0), 0.25), (G('s10', 0), 0.5), (G('s10', 9.5), 0.15), (G('s10', 10.0), 0.0)])
    tr.boom(G('s01', 0.0), 0.95, 3.5)
    tr.rumble(G('s01', 0.0), G('s01', 5.5), 0.3)
    for t0 in (1.8, 3.6, 4.8):
        tr.boom(G('s01', t0), 0.35, 1.8)
    tr.waves(G('s02', 0.0), G('s02', 5.0), 0.25)
    tr.whoosh(G('s02', 0.0), G('s02', 1.0), 0.15, 300, 1800)
    tr.waves(G('s03', 0.0), G('s03', 6.5), 0.3)
    tr.boom(G('s03', 3.1), 0.45, 2.5)
    tr.waves(G('s04', 0.0), G('s04', 6.0), 0.35)
    tr.snaps(G('s04', 1.6), G('s04', 3.0), 18, 0.2)
    tr.boom(G('s04', 3.0), 0.3, 2.0)
    tr.snaps(G('s05', 0.1), G('s05', 1.6), 30, 0.25)
    tr.boom(G('s05', 3.2), 0.4, 2.0)
    tr.waves(G('s06', 0.0), G('s06', 6.5), 0.3)
    tr.whoosh(G('s06', 0.6), G('s06', 1.2), 0.15, 400, 2400)
    tr.snaps(G('s07', 0.5), G('s07', 5.0), 10, 0.12)
    tr.whoosh(G('s08', 0.0), G('s08', 1.4), 0.15, 300, 1500)
    tr.boom(G('s08', 1.6), 0.3, 1.8)
    tr.snaps(G('s09', 0.2), G('s09', 1.4), 25, 0.15)
    tr.boom(G('s09', 3.4), 0.3, 1.8)
    tr.boom(G('s10', 0.1), 0.7, 3.0)
    tr.rumble(G('s10', 0.0), G('s10', 7.5), 0.3)
    tr.boom(G('s10', 2.6), 0.35, 1.8)
    tr.boom(G('s10', 5.0), 0.3, 1.8)
