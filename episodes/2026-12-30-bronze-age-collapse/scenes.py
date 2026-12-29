"""Episode: The Bronze Age collapse. Within a few decades around 1200 BC, almost every great power of the
eastern Mediterranean fell. Why?
Visuals: three real photos (all CC BY-SA, no people, animals or figures in frame):
Ugarit's royal palace (Dosseman, cropped to leave out an info sign), the Midas Mound at Gordion (Carole Raddato)
and the Great Temple at Hattusa (China Crisis, cropped below the road to leave out grazing cattle and a walker).
Plus a drawn burning citadel (hook and loop), a map of the falling powers with a year counter, ships on the sea
(no figures, plain prows), a juniper tree-ring cross-section, a simplified pollen trend and a row of dominoes.
See photos/2026-12-30-bronze-age-collapse/credits.json. No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 80, 70)
GREEN = (90, 170, 100)
STONE = (58, 46, 44)
STONE_D = (34, 26, 26)
FIRE1 = (255, 120, 40)
FIRE2 = (255, 200, 80)
SEA = (16, 40, 70)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-30-bronze-age-collapse')
P_UGARIT = os.path.join(PH, 'ugarit_c.jpg')
P_MIDAS = os.path.join(PH, 'midas.jpg')
P_HATTUSA = os.path.join(PH, 'hattusa_c.jpg')

MYCENAE = (22.756, 37.731)
HATTUSA = (34.615, 40.020)
UGARIT = (35.784, 35.602)
MEMPHIS = (31.25, 29.85)
BABYLON = (44.42, 32.54)
GORDION = (31.99, 39.65)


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


def box(d, y0, y1, a=1.0):
    if a > 0:
        d.rounded_rectangle([50, y0, W - 50, y1], radius=30, fill=(0, 0, 0, int(150 * a)))


# ---------- the burning citadel (drawn) ----------
_SKY = {}

def fire_sky(heat=1.0):
    key = round(heat, 2)
    if key not in _SKY:
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        top = np.array((10, 8, 18), np.float32)
        mid = np.array((110, 34, 20), np.float32) * heat + np.array(BG, np.float32) * (1 - heat)
        k = np.clip((y - 0.05) / 0.6, 0, 1)[..., None]
        col = top * (1 - k) + mid * k
        col = np.where(y[..., None] > 0.62, np.array(BG, np.float32), col)
        _SKY[key] = np.broadcast_to(col, (H, W, 3)).copy()
    return _SKY[key].copy()


TOWERS = [(150, 250, 640), (330, 420, 590), (520, 640, 520), (720, 810, 600), (880, 980, 650)]


def citadel(d, t, burn=1.0):
    base = 1190
    # hill
    d.polygon([(0, 900), (200, 820), (540, 760), (880, 800), (W, 880), (W, base), (0, base)], fill=(22, 16, 18))
    # walls between towers
    d.rectangle([150, 760, 980, 900], fill=STONE)
    for x in range(150, 980, 46):
        d.rectangle([x, 740, x + 26, 762], fill=STONE)
    # towers
    for x0, x1, top in TOWERS:
        d.rectangle([x0, top, x1, 900], fill=STONE)
        for x in range(x0, x1, 30):
            d.rectangle([x, top - 22, x + 18, top + 2], fill=STONE)
        d.rectangle([(x0 + x1) // 2 - 12, top + 60, (x0 + x1) // 2 + 12, top + 110], fill=(255, 150, 60, int(200 * burn)))
    # gate
    d.rectangle([505, 790, 575, 900], fill=STONE_D)
    d.pieslice([505, 760, 575, 820], 180, 360, fill=STONE_D)
    d.rectangle([515, 800, 565, 900], fill=(255, 140, 50, int(170 * burn)))


def flames(d, t, burn=1.0, seed=7):
    rng = np.random.default_rng(seed)
    spots = [(200, 640), (375, 590), (580, 520), (765, 600), (930, 650), (290, 760), (460, 760), (680, 760), (850, 760)]
    for i, (x, y) in enumerate(spots):
        for j in range(5):
            ph = rng.uniform(0, 6.28)
            h = (110 + 60 * math.sin(t * 9 + ph + j)) * burn * (1.25 if j < 2 else 0.8)
            w = 34 + 12 * math.sin(t * 7 + ph)
            xo = x + (j - 2) * 22 + 8 * math.sin(t * 11 + ph)
            col = FIRE1 if j % 2 == 0 else FIRE2
            d.polygon([(xo - w / 2, y), (xo + w / 2, y), (xo + 6 * math.sin(t * 13 + ph), y - h)], fill=col + (int(220 * burn),))


def smoke(d, t, burn=1.0):
    for i in range(9):
        x0 = 160 + i * 100
        for k in range(6):
            ph = (t * 0.35 + k / 6 + i * 0.13) % 1.0
            y = 640 - ph * 520
            r = 40 + ph * 120
            x = x0 + 50 * math.sin(ph * 4 + i)
            a = int(70 * (1 - ph) * burn)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(40, 34, 36, a))


def embers(d, t, burn=1.0, seed=3):
    rng = np.random.default_rng(seed)
    for _ in range(70):
        x0 = rng.uniform(80, 1000); sp = rng.uniform(80, 220); ph = rng.uniform(0, 1)
        y = 880 - ((t * sp + ph * 700) % 700)
        x = x0 + 20 * math.sin(t * 2 + ph * 9)
        r = rng.uniform(2, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=FIRE2 + (int(230 * burn),))


def burning(t, heat=1.0, burn=1.0):
    arr = fire_sky(heat)
    glow(arr, 560, 700, 520, (255, 110, 40), 0.55 * burn * (0.85 + 0.15 * math.sin(t * 6)))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    smoke(d, t, burn)
    citadel(d, t, burn)
    flames(d, t, burn)
    embers(d, t, burn)
    # ground below the hill fades into navy for the caption box
    d.rectangle([0, 1190, W, H], fill=BG)
    return img, d


# ---------- S1: hook ----------
def s1(t):
    img, d = burning(t)
    if t < 2.2:
        box(d, 300, 640)
        shadow_text(d, (W / 2, 420), '1177 BC', fit_font(d, '1177 BC', 960, 220), AMBER)
        shadow_text(d, (W / 2, 565), 'EMPIRES FELL', fit_font(d, 'EMPIRES FELL', 940, 130), WHITE)
    else:
        a = ramp(t, 2.2, 2.35)
        sc = 1 + 0.25 * (1 - ease(ramp(t, 2.2, 2.5)))
        box(d, 320, 620, a)
        shadow_text(d, (W / 2, 470), 'ALL AT ONCE?', fit_font(d, 'ALL AT ONCE?', 940, int(150 * sc)), RED, a)
    top_label(img, 'UNEXPLAINED FILES #36')
    return img

CAPS1 = [(0, 4.5, 'Within decades, almost every great power of the Bronze Age fell.',
          ['decades,', 'every', 'great', 'power', 'fell.'])]


# ---------- S2: map of the falling powers with a year counter ----------
def s2(t):
    k = ease(ramp(t, 0.0, 2.0))
    s = lerp(24, 36, k)
    cam = Cam(lerp(30.0, 30.5, k), lerp(33.0, 34.6, k), s, cy=760)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    for (lon, lat), lab, t0, dy in ((MYCENAE, 'MYCENAE', 1.0, 55), (HATTUSA, 'HATTUSA', 1.9, -50), (UGARIT, 'UGARIT', 2.8, 55)):
        x, y = cam.xy(lon, lat); x, y = float(x), float(y)
        hit = ramp(t, t0, t0 + 0.15)
        col = AMBER if hit == 0 else RED
        if 0 < t - t0 < 0.6:
            arr = to_arr(img); glow(arr, x, y, 90, (255, 120, 50), 1.0 - (t - t0) / 0.6); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=col + (240,))
        if hit > 0:
            r = 26
            d.line([x - r, y - r, x + r, y + r], fill=RED + (int(255 * hit),), width=9)
            d.line([x - r, y + r, x + r, y - r], fill=RED + (int(255 * hit),), width=9)
        shadow_text(d, (x, y + dy), lab, F_LABEL, WHITE if hit == 0 else RED, ramp(t, 0.4, 0.7))
    x, y = cam.xy(*MEMPHIS)
    d.ellipse([float(x) - 12, float(y) - 12, float(x) + 12, float(y) + 12], fill=WHITE + (220,))
    shadow_text(d, (float(x), float(y) + 50), 'EGYPT', F_LABEL, WHITE, ramp(t, 0.4, 0.7))
    yr = int(round(lerp(1250, 1150, ease(ramp(t, 0.3, 3.6))) / 5) * 5)
    shadow_text(d, (W / 2, 300), f'{yr} BC', fit_font(d, '1250 BC', 900, 170), AMBER)
    shadow_text(d, (W / 2, 420), 'CITIES DESTROYED', F_MED, RED, ramp(t, 1.0, 1.3))
    top_label(img, 'THE EASTERN MEDITERRANEAN')
    return img

CAPS2 = [(0, 5.5, 'By about 1150 BC, Mycenaean Greece, the Hittites and Ugarit had fallen.',
          ['1150', 'BC,', 'Mycenaean', 'Hittites', 'Ugarit'])]


# ---------- S3: Ugarit (real photo) ----------
def s3(t):
    img = photo(P_UGARIT, t, 5.5, zoom=(1.0, 1.2), pan=(0.5, 0.6, 0.45, 0.5), dim=0.75)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.1, 0.4)
    box(d, 230, 430, a)
    shadow_text(d, (W / 2, 300), "UGARIT'S LAST LETTERS", fit_font(d, "UGARIT'S LAST LETTERS", 900, 90), WHITE, a)
    shadow_text(d, (W / 2, 385), 'ABOUT 1190–1185 BC', F_LABEL, AMBER, a)
    items = [('ENEMY SHIPS', RED, 1.1), ('DROUGHT', AMBER, 2.0), ('FAMINE', AMBER, 2.9)]
    for i, (s_, col, t0) in enumerate(items):
        q = ramp(t, t0, t0 + 0.3)
        if q <= 0:
            continue
        y = 720 + i * 120
        d.rounded_rectangle([230, y - 50, 850, y + 50], radius=24, fill=(0, 0, 0, int(175 * q)), outline=col + (int(255 * q),), width=4)
        shadow_text(d, (W / 2 + (1 - ease(q)) * 200, y), s_, F_MED, col, q)
    top_label(img, 'REAL PHOTO · UGARIT, SYRIA')
    return img

CAPS3 = [(0, 5.5, "Ugarit's last letters warn of enemy ships, drought and famine.",
          ['Ugarit', 'enemy', 'ships,', 'drought', 'famine.'])]


# ---------- S4: ships off Egypt ----------
def ship(d, x, y, sc, a=255):
    hull = [(x - 90 * sc, y), (x + 90 * sc, y), (x + 70 * sc, y + 28 * sc), (x - 70 * sc, y + 28 * sc)]
    d.polygon(hull, fill=(70, 50, 36, a))
    d.line([x - 90 * sc, y, x - 104 * sc, y - 26 * sc], fill=(70, 50, 36, a), width=max(2, int(8 * sc)))
    d.line([x + 90 * sc, y, x + 104 * sc, y - 26 * sc], fill=(70, 50, 36, a), width=max(2, int(8 * sc)))
    d.line([x, y, x, y - 130 * sc], fill=(90, 70, 50, a), width=max(2, int(6 * sc)))
    d.rectangle([x - 55 * sc, y - 120 * sc, x + 55 * sc, y - 50 * sc], fill=(220, 210, 190, a))
    for k in range(-3, 4):
        xo = x + k * 22 * sc
        d.line([xo, y + 20 * sc, xo - 14 * sc, y + 46 * sc], fill=(60, 44, 32, a), width=max(1, int(4 * sc)))


def s4(t):
    img = Image.new('RGB', (W, H), BG)
    arr = to_arr(img)
    glow(arr, 820, 560, 320, (255, 150, 70), 0.35)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    hz = 700
    d.rectangle([0, hz, W, 1220], fill=SEA)
    for i in range(16):
        y = hz + 20 + i * 30
        off = (t * 60 + i * 37) % 120
        for x in range(-120, W + 120, 120):
            d.arc([x + off - 50, y - 8, x + off + 50, y + 8], 200, 340, fill=(60, 110, 160, 160), width=3)
    # Egyptian coast on the left: a low shore with palms (plants)
    d.polygon([(0, hz - 30), (190, hz - 10), (260, hz + 40), (230, 1220), (0, 1220)], fill=(120, 100, 70))
    for px in (60, 150):
        d.line([px, hz - 20, px + 10, hz - 150], fill=(90, 70, 50), width=8)
        for ang in (-150, -110, -70, -30):
            r = math.radians(ang)
            d.line([px + 10, hz - 150, px + 10 + 70 * math.cos(r), hz - 150 + 70 * math.sin(r) + 30], fill=GREEN, width=7)
    shadow_text(d, (130, hz + 120), 'EGYPT', F_LABEL, WHITE, ramp(t, 0.3, 0.6))
    # a fleet sails in from the right
    k = ease(ramp(t, 0.0, 3.5))
    fleet = [(0, 0, 1.4), (230, -70, 1.0), (-60, 170, 1.6), (300, 110, 1.2), (420, -30, 0.85)]
    for dx, dy, sc in fleet:
        x = lerp(1400 + dx, 600 + dx * 0.7, k)
        y = hz + 120 + dy + 6 * math.sin(t * 2 + dx)
        ship(d, x, y, sc)
    if t < 2.6:
        shadow_text(d, (W / 2, 300), 'AROUND 1177 BC', fit_font(d, 'AROUND 1177 BC', 900, 120), AMBER, ramp(t, 0.1, 0.4))
        shadow_text(d, (W / 2, 420), "THE 'SEA PEOPLES'", F_MED, WHITE, ramp(t, 1.0, 1.3))
    else:
        a = ramp(t, 2.6, 2.9)
        sc = 1 + 0.2 * (1 - ease(ramp(t, 2.6, 2.9)))
        shadow_text(d, (W / 2, 300), 'EGYPT SURVIVED', fit_font(d, 'EGYPT SURVIVED', 900, int(110 * sc)), WHITE, a)
        shadow_text(d, (W / 2, 420), 'BUT WEAKENED', F_MED, RED, ramp(t, 3.0, 3.3))
    top_label(img, 'INVADERS FROM THE SEA')
    return img

CAPS4 = [(0, 6.0, "Around 1177 BC, Egypt fought off the 'Sea Peoples', but only just.",
          ['1177', 'BC,', 'Egypt', "'Sea", "Peoples',"])]


# ---------- S5: the Midas Mound at Gordion (real photo) ----------
def s5(t):
    img = photo(P_MIDAS, t, 5.0, zoom=(1.0, 1.18), pan=(0.5, 0.4, 0.55, 0.32), dim=0.82)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.1, 0.4)
    box(d, 230, 420, a)
    shadow_text(d, (W / 2, 300), 'A CLUE IN THE WOOD', fit_font(d, 'A CLUE IN THE WOOD', 900, 100), WHITE, a)
    shadow_text(d, (W / 2, 380), 'GORDION, TURKEY', F_LABEL, AMBER, a)
    for i, (s_, col, t0) in enumerate((('53 m TALL TOMB', WHITE, 1.4), ('JUNIPER TIMBERS INSIDE', CYAN, 2.6))):
        q = ramp(t, t0, t0 + 0.3)
        if q <= 0:
            continue
        y = 880 + i * 115
        d.rounded_rectangle([150, y - 48, 930, y + 48], radius=22, fill=(0, 0, 0, int(170 * q)), outline=col + (int(255 * q),), width=4)
        shadow_text(d, (W / 2 + (1 - ease(q)) * 200, y), s_, F_LABEL, col, q)
    top_label(img, 'REAL PHOTO · THE MIDAS MOUND')
    return img

CAPS5 = [(0, 5.0, 'The clue: juniper timbers inside this tomb at Gordion, Turkey.',
          ['juniper', 'timbers', 'Gordion,', 'Turkey.'])]


# ---------- S6: tree rings ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    z = lerp(1.0, 1.15, ease(ramp(t, 0.0, 4.5)))
    cx, cy = 540 - 100 * (z - 1) * 4, 850
    R = 290 * z
    d.ellipse([cx - R - 18, cy - R - 18, cx + R + 18, cy + R + 18], fill=(90, 60, 40))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(214, 170, 120))
    rng = np.random.default_rng(12)
    widths = list(rng.uniform(0.8, 1.4, 34))
    for j in (26, 27, 28):
        widths[j] = 0.22
    tot = sum(widths)
    hi = ramp(t, 1.6, 2.0)
    r = 0
    for j, wj in enumerate(widths):
        r += wj / tot * R
        dry = j in (26, 27, 28)
        col = (150, 104, 64, 255)
        wd = 3
        if dry and hi > 0:
            col = RED + (int(150 + 105 * hi),)
            wd = 6
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=wd)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(120, 80, 50))
    # pointer to the dry rings
    if hi > 0:
        rr = sum(widths[:27]) / tot * R
        px, py = cx + rr * 0.71, cy - rr * 0.71
        d.line([px, py, 960, 560], fill=RED + (int(255 * hi),), width=5)
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=RED + (int(255 * hi),))
    shadow_text(d, (W / 2, 290), '3 YEARS OF DROUGHT', fit_font(d, '3 YEARS OF DROUGHT', 920, 110), WHITE, ramp(t, 0.1, 0.4))
    yr = ramp(t, 2.2, 2.5)
    shadow_text(d, (W / 2, 400), 'ABOUT 1198–1196 BC', F_MED, AMBER, yr)
    shadow_text(d, (W / 2, 475), 'NARROW RINGS = DRY YEARS', F_LABEL, CYAN, ramp(t, 0.6, 0.9))
    top_label(img, 'TREE RINGS · CORNELL, 2023')
    return img

CAPS6 = [(0, 5.5, 'Their rings show three straight years of severe drought, from about 1198 BC.',
          ['three', 'severe', 'drought,', '1198'])]


# ---------- S7: Hattusa abandoned (real photo band) ----------
def s7(t):
    img = photo(P_HATTUSA, t, 5.0, zoom=(1.0, 1.12), pan=(0.3, 0.5, 0.62, 0.5), top=470, bottom=980, dim=0.85, fade=120)
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 290), 'HATTUSA', fit_font(d, 'HATTUSA', 900, 160), WHITE, ramp(t, 0.1, 0.4))
    shadow_text(d, (W / 2, 400), 'THE HITTITE CAPITAL', F_LABEL, AMBER, ramp(t, 0.6, 0.9))
    q = ramp(t, 2.0, 2.2)
    if q > 0:
        sc = 1 + 0.3 * (1 - ease(ramp(t, 2.0, 2.35)))
        f = fit_font(d, 'ABANDONED', 900, int(130 * sc))
        d.rounded_rectangle([140, 1035, 940, 1175], radius=26, fill=(0, 0, 0, int(170 * q)), outline=RED + (int(255 * q),), width=5)
        shadow_text(d, (W / 2, 1105), 'ABANDONED', f, RED, q)
    top_label(img, 'REAL PHOTO · HATTUSA, TURKEY')
    return img

CAPS7 = [(0, 5.0, 'Around then, the Hittite capital, Hattusa, was abandoned.',
          ['Hittite', 'capital,', 'Hattusa,', 'abandoned.'])]


# ---------- S8: pollen from the Sea of Galilee (simplified trend) ----------
def tree(d, x, base, h, col, a=255):
    d.line([x, base, x, base - h * 0.45], fill=(100, 72, 50, a), width=max(3, int(h * 0.07)))
    r = h * 0.32
    d.ellipse([x - r, base - h * 0.45 - r * 1.4, x + r, base - h * 0.45 + r * 0.4], fill=col + (a,))


def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    x0, x1, yb, yt = 150, 960, 1080, 640
    d.line([x0, yb, x1, yb], fill=GREY + (220,), width=4)
    d.line([x0, yb, x0, yt - 30], fill=GREY + (220,), width=4)
    for fx, lab in ((0.0, '1400 BC'), (0.4, '1250'), (0.8, '1100'), (1.0, '1050 BC')):
        x = x0 + fx * (x1 - x0)
        d.line([x, yb, x, yb + 12], fill=GREY + (220,), width=3)
        d.text((x, yb + 40), lab, font=F_SMALL, fill=GREY + (255,), anchor='mm')
    # shaded crisis window 1250-1100 BC
    ca = ramp(t, 2.4, 2.8)
    if ca > 0:
        d.rectangle([x0 + 0.4 * (x1 - x0), yt - 30, x0 + 0.8 * (x1 - x0), yb - 2], fill=RED + (int(50 * ca),))
        d.text((x0 + 0.6 * (x1 - x0), yt - 5), 'CRISIS', font=F_SMALL, fill=RED + (int(255 * ca),), anchor='mm')
    k = ease(ramp(t, 0.3, 3.2))
    pts = []
    for i in range(int(90 * k) + 1):
        fx = i / 90
        lvl = 0.9 if fx < 0.4 else 0.9 - 0.6 * min((fx - 0.4) / 0.4, 1.0)
        lvl += 0.03 * math.sin(fx * 37)
        pts.append((x0 + fx * (x1 - x0), yb - 30 - lvl * 360))
    if len(pts) > 1:
        d.line(pts, fill=GREEN + (255,), width=8)
        arr = to_arr(img); glow(arr, pts[-1][0], pts[-1][1], 30, GREEN, 0.7); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    # small trees shrink with the curve (plants only)
    shrink = 1 - 0.55 * ease(ramp(t, 1.5, 3.4))
    for i, col in enumerate(((70, 140, 80), (110, 150, 90), (70, 140, 80))):
        tree(d, 780 + i * 70, 600, 110 * shrink, col)
    shadow_text(d, (W / 2, 290), 'TREE POLLEN', fit_font(d, 'TREE POLLEN', 900, 130), WHITE)
    shadow_text(d, (W / 2, 400), 'OAKS · PINES · OLIVES', F_LABEL, GREEN, ramp(t, 0.6, 0.9))
    shadow_text(d, (W / 2, 470), 'SIMPLIFIED TREND · SEA OF GALILEE CORE', F_SMALL, GREY, ramp(t, 1.0, 1.3))
    top_label(img, 'THE DROUGHT SPREAD')
    return img

CAPS8 = [(0, 5.5, 'Sea of Galilee pollen shows forests and olive groves shrinking.',
          ['pollen', 'Galilee', 'forests', 'olive', 'shrinking.'])]


# ---------- S9: dominoes ----------
DOMS = [('DROUGHT', AMBER), ('FAMINE', AMBER), ('QUAKES', CYAN), ('INVADERS', RED), ('REVOLTS', WHITE)]


def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    base = 1080
    d.line([60, base, 1020, base], fill=GREY + (200,), width=4)
    hgt, wd, gap = 300, 56, 200
    for i, (lab, col) in enumerate(DOMS):
        x = 110 + i * gap
        t0 = 1.0 + i * 0.55
        k = ease(ramp(t, t0, t0 + 0.45))
        ang = math.radians(lerp(0, 28 if i < len(DOMS) - 1 else 82, k))
        # rotate a rectangle around its bottom-right corner
        px, py = x + wd, base
        corners = [(x, base), (x + wd, base), (x + wd, base - hgt), (x, base - hgt)]
        rot = []
        for cx_, cy_ in corners:
            dx, dy = cx_ - px, cy_ - py
            rot.append((px + dx * math.cos(ang) - dy * math.sin(ang), py + dx * math.sin(ang) + dy * math.cos(ang)))
        d.polygon(rot, fill=(30, 38, 54), outline=col + (255,))
        d.line(rot + [rot[0]], fill=col + (255,), width=5)
        hitk = ramp(t, t0, t0 + 0.25)
        lc = tuple(int(lerp(v, w_, hitk)) for v, w_ in zip(col, RED)) if i < 4 else col
        d.text((x + wd / 2, base + 50), lab, font=F_SMALL, fill=lc + (int(255 * ramp(t, 0.3 + i * 0.12, 0.6 + i * 0.12)),), anchor='mm')
    shadow_text(d, (W / 2, 300), 'A PERFECT STORM?', fit_font(d, 'A PERFECT STORM?', 920, 120), WHITE, ramp(t, 0.1, 0.4))
    shadow_text(d, (W / 2, 420), 'ONE CRISIS FEEDS THE NEXT', F_LABEL, AMBER, ramp(t, 3.6, 3.9))
    top_label(img, 'A SYSTEMS COLLAPSE')
    return img

CAPS9 = [(0, 5.5, 'Drought, famine, quakes, invaders, revolts: each may have fed the next.',
          ['Drought,', 'famine,', 'quakes,', 'invaders,', 'revolts'])]


# ---------- S10: loop back to the burning citadel ----------
def s10(t):
    burn = 0.75 + 0.1 * math.sin(t * 1.3)
    img, d = burning(t + 7.0, heat=0.85, burn=burn)
    a1 = ramp(t, 0.2, 0.5) * (1 - ramp(t, 3.2, 3.5))
    box(d, 300, 640, max(a1, ramp(t, 3.5, 3.8)))
    shadow_text(d, (W / 2, 470), 'ONE CAUSE?', fit_font(d, 'ONE CAUSE?', 940, 160), AMBER, a1)
    a2 = ramp(t, 3.5, 3.8)
    shadow_text(d, (W / 2, 420), 'OR ALL', fit_font(d, 'OR ALL', 940, 140), WHITE, a2)
    shadow_text(d, (W / 2, 550), 'AT ONCE?', fit_font(d, 'AT ONCE?', 940, 110), RED, a2)
    top_label(img, 'THE BRONZE AGE COLLAPSE')
    return img

CAPS10 = [(0, 10.0, 'So what ended the Bronze Age world? Historians still debate it.',
           ['Bronze', 'Age', 'world?', 'debate'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 5.5, CAPS2),
    ('s03', s3, 5.5, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 5.5, CAPS6),
    ('s07', s7, 5.0, CAPS7),
    ('s08', s8, 5.5, CAPS8),
    ('s09', s9, 5.5, CAPS9),
    ('s10', s10, 9.0, CAPS10),
]

SPOKEN = {
    'By about 1150 BC, Mycenaean Greece, the Hittites and Ugarit had fallen.':
        'By about eleven-fifty B.C., Mycenaean Greece, the Hittites and Oo-ga-rit had fallen.',
    "Ugarit's last letters warn of enemy ships, drought and famine.":
        "Oo-ga-rit's last letters warn of enemy ships, drought and famine.",
    "Around 1177 BC, Egypt fought off the 'Sea Peoples', but only just.":
        'Around eleven seventy-seven B.C., Egypt fought off the Sea Peoples, but only just.',
    'The clue: juniper timbers inside this tomb at Gordion, Turkey.':
        'The clue: juniper timbers inside this tomb at Gor-dee-on, Turkey.',
    'Their rings show three straight years of severe drought, from about 1198 BC.':
        'Their rings show three straight years of severe drought, from about eleven ninety-eight B.C.',
    'Around then, the Hittite capital, Hattusa, was abandoned.':
        'Around then, the Hittite capital, Hat-too-sha, was abandoned.',
}
OUTRO = 'Drought, or the Sea Peoples? Tell me below, and follow for a new mystery every day.'


def SFX(tr, G):
    tr.wind([(0, 0.4), (G('s02', 0), 0.3), (G('s03', 0), 0.4), (G('s04', 0), 0.3), (G('s05', 0), 0.45),
             (G('s06', 0), 0.25), (G('s07', 0), 0.5), (G('s08', 0), 0.3), (G('s09', 0), 0.3), (G('s10', 0), 0.4),
             (G('s10', 8.5), 0.3), (G('s10', 9.0), 0.0)])
    tr.crackle(G('s01', 0.0), G('s01', 4.5), 0.3)
    tr.rumble(G('s01', 0.0), G('s01', 4.5), 0.3)
    tr.boom(G('s01', 0.0), 0.5)
    tr.boom(G('s01', 2.2), 0.4)
    tr.whoosh(G('s02', 0.0), G('s02', 2.0), 0.15, 200, 1500)
    for t0 in (1.0, 1.9, 2.8):
        tr.boom(G('s02', t0), 0.3, 2.0)
    tr.whoosh(G('s03', 0.0), G('s03', 2.0), 0.12, 400, 1800)
    tr.waves(G('s04', 0.0), G('s04', 5.0), 0.25)
    tr.snaps(G('s04', 0.5), G('s04', 3.5), 14, 0.1)
    tr.whoosh(G('s05', 0.0), G('s05', 2.4), 0.12, 300, 1400)
    tr.snaps(G('s06', 0.2), G('s06', 1.2), 6, 0.14)
    tr.boom(G('s06', 1.6), 0.25, 2.0)
    tr.rumble(G('s07', 1.6), G('s07', 4.5), 0.18)
    tr.boom(G('s07', 2.0), 0.35, 2.5)
    tr.whoosh(G('s08', 0.0), G('s08', 3.2), 0.1, 1200, 300)
    for i in range(5):
        tr.snaps(G('s09', 1.0 + i * 0.55 + 0.4), G('s09', 1.0 + i * 0.55 + 0.5), 2, 0.25)
    tr.crackle(G('s10', 0.0), G('s10', 9.0), 0.18)
    tr.rumble(G('s10', 0.0), G('s10', 9.0), 0.1)
