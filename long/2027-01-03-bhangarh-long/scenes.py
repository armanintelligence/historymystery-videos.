"""Long video: Bhangarh Fort, the full story (1920x1080). Build with HM_FORMAT=long.
Visuals: real photos (all CC BY-SA / CC BY, checked and cropped so no people, animals, birds or figures are in
frame): the fort gate and palace (Navjot Singh), the ruined town from above (Harsh.barala), the ASI guide map
(Vipin11144, cropped above its 'you are here' figure), the ASI plaque (Sky4saket, cropped below the emblem), the
valley with its temples and chhatri (Tushmit, cropped to leave out visitors) and the hill behind the ruins
(Vikramdeep Sidhu, cropped to leave out visitors). Plus drawn scenes: a map zoom, the ASI sign (translated), the
fort rising for 1573, a lake inscription, a three-walls-five-gates diagram, the shadow legend (fort, hut, sun; no
figures), roofless houses, the rolling-rock legend (rock only), timelines, a map of Amber and Bhangarh, an El Nino
ocean diagram, a drought field, and a night fort. No people, no animals or birds. No music.
Facts: ASI Jaipur Circle (web page and 2010-11 site plaque), Wikipedia (Bhangarh; Chalisa famine), Ancient History
Sites, WorldAtlas, Atlas Obscura, Outlook Traveller, Mental Floss, Incredible India, India Meteorological Department."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

assert W == 1920, 'build with HM_FORMAT=long'
VB = 830
HERE_EP = os.path.dirname(os.path.abspath(__file__))
PH_S = os.path.join(HERE_EP, '..', '..', 'photos', '2026-12-28-bhangarh')
PH_L = os.path.join(HERE_EP, '..', '..', 'photos', '2027-01-03-bhangarh-long')
P_GATE = os.path.join(PH_S, 'gate.jpg')
P_TOWN = os.path.join(PH_S, 'town.jpg')
P_PLAN = os.path.join(PH_S, 'plan.jpg')
P_PLAQUE = os.path.join(PH_L, 'plaque.jpg')
P_VALLEY = os.path.join(PH_L, 'valley.jpg')
P_HILL = os.path.join(PH_L, 'hill.jpg')

RED = (255, 80, 70)
GREEN = (120, 220, 140)
STONE = (150, 112, 88)
STONE_D = (100, 74, 58)
HILL = (44, 62, 48)
NIGHT = (10, 14, 30)
PARCH = (226, 206, 160)
INK = (70, 50, 30)
F_TITLE = font('InterDisplay-Black.otf', 130)
F_SUB = font('InterDisplay-Bold.otf', 48)

BHAN = (76.2906, 27.0947)
JAIPUR = (75.79, 26.91)
AMBER_FORT = (75.85, 26.99)
DELHI = (77.21, 28.61)
ALWAR = (76.60, 27.55)

C_GATE = 'Photo: Navjot Singh / Wikimedia Commons (CC BY-SA 3.0)'
C_TOWN = 'Photo: Harsh.barala / Wikimedia Commons (CC BY-SA 3.0)'
C_PLAN = 'Photo: Vipin11144 / Wikimedia Commons (CC BY-SA 4.0)'
C_PLAQUE = 'Photo: Sky4saket / Wikimedia Commons (CC BY-SA 3.0)'
C_VALLEY = 'Photo: Tushmit / Wikimedia Commons (CC BY-SA 4.0)'
C_HILL = 'Photo: Vikramdeep Sidhu / Wikimedia Commons (CC BY 2.0)'


# ---------- shared helpers ----------
def new(bg=BG):
    img = Image.new('RGB', (W, H), bg)
    return img, ImageDraw.Draw(img, 'RGBA')


def A(c, a):
    return tuple(c[:3]) + (int(255 * max(0, min(1, a))),)


def card(d, x0, y0, x1, y1, a=1.0):
    if a > 0:
        d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(0, 0, 0, int(175 * a)))


def shadow_text(d, xy, s, f, fill, a=1.0, anchor='mm'):
    if a <= 0:
        return
    x, y = xy
    for dx, dy in ((4, 4), (-2, 3), (3, -2)):
        d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, int(200 * a)), anchor=anchor)
    d.text((x, y), s, font=f, fill=A(fill, a), anchor=anchor)


def pop(t, t0, size, dur=0.25, name='InterDisplay-Black.otf'):
    sc = 1 + 0.35 * (1 - ease(ramp(t, t0, t0 + dur)))
    return font(name, int(size * sc))


def fit(d, s, maxw, start, name='InterDisplay-Black.otf'):
    size = start
    while size > 30:
        f = font(name, size)
        if d.textlength(s, font=f) <= maxw:
            return f
        size -= 4
    return font(name, 30)


def credit(d, s):
    tw = d.textlength(s, font=F_SMALL)
    d.rounded_rectangle([W - 44 - tw, VB - 34, W - 18, VB + 12], radius=10, fill=(0, 0, 0, 170))
    d.text((W - 30, VB + 6), s, font=F_SMALL, fill=A((200, 206, 216), 1.0), anchor='rb')


def note(d, s, a=1.0):
    d.text((W - 30, VB + 6), s, font=F_SMALL, fill=A(GREY, a), anchor='rb')


def top_shade(d):
    d.rectangle([0, 0, W, 108], fill=(0, 0, 0, 120))


def inset(img, path, t, dur, box, zoom=(1.0, 1.12), pan=(0.5, 0.5, 0.5, 0.5), dim=0.95, border=AMBER):
    x0, y0, x1, y1 = box
    bw, bh = int(x1 - x0), int(y1 - y0)
    src = load_photo(path)
    sw, sh = src.size
    k = ease(min(max(t / dur, 0), 1))
    z = lerp(zoom[0], zoom[1], k)
    s = max(bw / sw, bh / sh) * z
    cw, ch = bw / s, bh / s
    fx, fy = lerp(pan[0], pan[2], k), lerp(pan[1], pan[3], k)
    cx0 = min(max(fx * sw - cw / 2, 0), sw - cw)
    cy0 = min(max(fy * sh - ch / 2, 0), sh - ch)
    crop = src.transform((bw, bh), Image.EXTENT, (cx0, cy0, cx0 + cw, cy0 + ch), Image.BICUBIC)
    if dim < 1:
        crop = Image.fromarray((np.asarray(crop, np.float32) * dim).astype(np.uint8))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([x0 + 12, y0 + 12, x1 + 12, y1 + 12], fill=(0, 0, 0, 140))
    img.paste(crop, (int(x0), int(y0)))
    d.rectangle([x0, y0, x1, y1], outline=border, width=4)


def P(cam, ll):
    return tuple(map(float, cam.xy(*ll)))


def dot(d, cam, ll, name, side='r', col=WHITE, a=1.0, r=10):
    x, y = P(cam, ll)
    d.ellipse([x - r, y - r, x + r, y + r], fill=A(col, a))
    off = {'r': ((x + 22, y), 'lm'), 'l': ((x - 22, y), 'rm'), 'b': ((x, y + 40), 'mm'), 't': ((x, y - 40), 'mm')}[side]
    shadow_text(d, off[0], name, F_LABEL, col, a, off[1])


def fort(d, x0, x1, base, h, rows_shown=99, fill=STONE, a=255, bh=40):
    """Stone fort wall with crenellations and two square bastions, built up row by row."""
    rows = int(h // bh)
    bw = int(bh * 1.5)
    for r in range(min(rows, rows_shown)):
        y = base - (r + 1) * bh
        off = bw // 2 if r % 2 else 0
        x = x0 - off
        while x < x1:
            xa, xb = max(x, x0), min(x + bw - 2, x1)
            if xb > xa:
                sh = 1.0 - 0.08 * ((r * 3 + int(x) // 60) % 3)
                c = tuple(int(v * sh) for v in fill)
                d.rectangle([xa, y + 2, xb - 2, y + bh - 2], fill=c + (a,))
            x += bw
    if rows_shown >= rows:
        top = base - rows * bh
        for x in range(int(x0), int(x1) - 30, int(bh * 1.75)):
            d.rectangle([x, top - bh * 0.9, x + bh, top], fill=fill + (a,))
        for bx in (x0 + bh, x1 - bh):
            d.rectangle([bx - bh * 1.5, top - bh * 1.5, bx + bh * 1.5, base], fill=STONE_D + (a,))
            for k in range(3):
                d.rectangle([bx - bh * 1.5 + k * bh * 1.12, top - bh * 2.4, bx - bh * 1.5 + k * bh * 1.12 + bh * 0.75, top - bh * 1.5], fill=STONE_D + (a,))


def hills_bg(d, col=HILL, base=760):
    d.polygon([(0, base - 180), (260, base - 380), (520, base - 250), (860, base - 470), (1240, base - 300), (1560, base - 430),
               (1920, base - 220), (1920, base), (0, base)], fill=col)


def sky(d, top, bottom, c0, c1):
    for y in range(top, bottom, 6):
        k = (y - top) / max(bottom - top, 1)
        d.rectangle([0, y, W, y + 6], fill=tuple(int(lerp(a, b, k)) for a, b in zip(c0, c1)))


# ======================= SCENES =======================

# ---------- 1. hook: the gate (real photo) ----------
def c01(t):
    img = photo(P_GATE, t, 15.0, zoom=(1.05, 1.3), pan=(0.5, 0.55, 0.45, 0.6), bottom=VB + 40, dim=0.72)
    d = ImageDraw.Draw(img, 'RGBA')
    top_shade(d)
    card(d, 1060, 190, 1860, 530)
    if t < 5.0:
        shadow_text(d, (1460, 300), 'NO ENTRY', F_TITLE, WHITE)
        shadow_text(d, (1460, 430), 'AFTER SUNSET', fit(d, 'AFTER SUNSET', 760, 110), AMBER, ramp(t, 0.1, 0.25))
    elif t < 9.5:
        shadow_text(d, (1460, 300), 'EMPTY', pop(t, 5.0, 130), WHITE)
        shadow_text(d, (1460, 430), 'SINCE 1783', pop(t, 5.2, 110), AMBER, ramp(t, 5.2, 5.4))
    else:
        shadow_text(d, (1460, 300), 'CURSED?', pop(t, 9.5, 130), RED)
        shadow_text(d, (1460, 430), 'THE FULL STORY', pop(t, 9.7, 86), CYAN, ramp(t, 9.7, 9.9))
    shadow_text(d, (1460, 600), 'BHANGARH FORT · RAJASTHAN', F_SUB, AMBER)
    credit(d, C_GATE)
    top_label(img, 'BHANGARH FORT · THE FULL STORY')
    return img

CAP01 = [(0, 5.0, 'A government sign warns: do not enter this fort before sunrise or after sunset.', ['sign', 'before', 'sunrise', 'sunset.']),
         (5.0, 9.5, 'And for more than two hundred years, nobody has lived inside its walls.', ['two', 'hundred', 'nobody']),
         (9.5, 15.0, 'Is Bhangarh cursed? Here are the legends, the records, and the science.', ['cursed?', 'legends,', 'records,', 'science.'])]


# ---------- 2. map zoom ----------
def c02(t):
    k = ease(ramp(t, 0.0, 6.0))
    s = math.exp(lerp(math.log(34), math.log(430), k))
    lon0 = lerp(79.5, BHAN[0] + 0.15, ease(ramp(t, 0.0, 4.0)))
    lat0 = lerp(22.5, BHAN[1] + 0.35, ease(ramp(t, 0.0, 4.0)))
    cam = Cam(lon0, lat0, s)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    ga = ramp(t, 8.0, 8.6)
    if ga > 0:
        pts = []
        for i in range(24):
            ang = i / 24 * 2 * math.pi
            r = 0.16 + 0.025 * math.sin(3 * ang)
            x, y = cam.xy(76.42 + r * 1.15 * math.cos(ang), 27.32 + r * math.sin(ang))
            pts.append((float(x), float(y)))
        d.polygon(pts, fill=(90, 170, 100, int(80 * ga)), outline=(90, 170, 100, int(220 * ga)))
        shadow_text(d, P(cam, (76.42, 27.40)), 'SARISKA TIGER RESERVE', F_SMALL, GREEN, ga)
    for ll, lab, side, t0 in ((DELHI, 'DELHI', 'r', 1.0), (JAIPUR, 'JAIPUR', 'l', 2.0), (ALWAR, 'ALWAR', 'r', 3.0)):
        x, y = P(cam, ll)
        if -200 < x < W + 200 and -200 < y < H + 200:
            dot(d, cam, ll, lab, side, WHITE, ramp(t, t0, t0 + 0.3))
    x, y = P(cam, BHAN)
    arr = to_arr(img); glow(arr, x, y, 50, AMBER, 0.6); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    rr = 16 + 6 * math.sin(t * 8)
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=AMBER)
    shadow_text(d, (x + 34, y + 30), 'BHANGARH', F_SUB, AMBER, ramp(t, 3.5, 3.8), 'lm')
    card(d, 1300, 160, 1860, 330)
    if t < 4.0:
        shadow_text(d, (1580, 245), 'RAJASTHAN, INDIA', pop(t, 0.2, 52), WHITE)
    elif t < 8.0:
        shadow_text(d, (1580, 215), '≈240 KM', pop(t, 4.0, 60), AMBER)
        shadow_text(d, (1580, 285), 'FROM DELHI', F_LABEL, WHITE)
    else:
        shadow_text(d, (1580, 215), 'ARAVALLI HILLS', pop(t, 8.0, 56), WHITE)
        shadow_text(d, (1580, 285), 'NEAR A TIGER RESERVE', F_LABEL, GREEN)
    top_label(img, 'CHAPTER 1 · THE FORT IN THE HILLS')
    return img

CAP02 = [(0, 4.0, 'Bhangarh lies in the Aravalli hills of Rajasthan, in north-west India…', ['Aravalli', 'Rajasthan,']),
         (4.0, 8.0, '…between Jaipur and Alwar, about two hundred and forty kilometres from Delhi.', ['Jaipur', 'Alwar,', 'Delhi.']),
         (8.0, 12.0, 'It sits near the Sariska Tiger Reserve, among rocky hills, beside a small river.', ['Sariska', 'Tiger', 'river.'])]


# ---------- 3. inside the walls (real photo) ----------
def c03(t):
    img = photo(P_VALLEY, t, 9.5, zoom=(1.0, 1.18), pan=(0.5, 0.45, 0.42, 0.6), bottom=VB + 40, dim=0.85)
    d = ImageDraw.Draw(img, 'RGBA')
    top_shade(d)
    a = ramp(t, 4.0, 4.3)
    if a > 0:
        card(d, 1240, 170, 1860, 400, a)
        shadow_text(d, (1550, 250), 'A WHOLE TOWN', pop(t, 4.0, 62), WHITE, a)
        shadow_text(d, (1550, 335), 'IN RUINS', F_SUB, AMBER, a)
    credit(d, C_VALLEY)
    top_label(img, 'REAL PHOTO · INSIDE THE WALLS')
    return img

CAP03 = [(0, 4.0, 'Walk in today and you find an entire town in ruins…', ['entire', 'town']),
         (4.0, 9.5, '…streets, shops, temples and a palace, all silent, and many of them roofless.', ['silent,', 'roofless.'])]


# ---------- 4. the sign (drawn, translated) ----------
def sign_board(d, cx, cy, w, h, a=1.0, lines=()):
    d.rectangle([cx - 10, cy + h / 2, cx + 10, cy + h / 2 + 200], fill=A((90, 80, 70), a))
    d.rounded_rectangle([cx - w / 2 + 14, cy - h / 2 + 14, cx + w / 2 + 14, cy + h / 2 + 14], radius=18, fill=(0, 0, 0, int(140 * a)))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=18, fill=A((236, 226, 200), a), outline=A((150, 40, 30), a), width=10)
    for i, (s, col, f) in enumerate(lines):
        d.text((cx, cy - h / 2 + 80 + i * 66), s, font=f, fill=A(col, a), anchor='mm')


def c04(t):
    img, d = new()
    sky(d, 110, 600, (20, 24, 44), (70, 50, 60))
    arr = to_arr(img); glow(arr, 1500, 560, 200, (255, 140, 60), 0.5); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    hills_bg(d, (34, 40, 44), 640)
    d.rectangle([0, 640, W, VB + 60], fill=(44, 38, 34))
    k = ease(ramp(t, 0.2, 1.0))
    f1 = font('InterDisplay-Black.otf', 40)
    f2 = font('Inter-Bold.otf', 36)
    lines = [('ARCHAEOLOGICAL SURVEY OF INDIA', (40, 40, 40), f2),
             ('ENTRY BEFORE SUNRISE', (170, 30, 20), f1),
             ('AND AFTER SUNSET', (170, 30, 20), f1),
             ('IS STRICTLY PROHIBITED', (170, 30, 20), f1),
             ('LEGAL ACTION WILL BE TAKEN', (40, 40, 40), f2)]
    shown = lines[:1 + int(ramp(t, 4.0, 7.5) * 3.99)] if t < 11.0 else lines
    sign_board(d, 700, 420 + 40 * (1 - k), 900, 420, k, shown)
    note(d, 'DRAWING · ENGLISH TRANSLATION OF THE HINDI NOTICE')
    card(d, 1300, 170, 1860, 400)
    if t < 13.5:
        shadow_text(d, (1580, 250), 'THE NOTICE', pop(t, 0.2, 64), WHITE)
        shadow_text(d, (1580, 335), 'WRITTEN IN HINDI', F_LABEL, AMBER)
    else:
        shadow_text(d, (1580, 250), "INDIA'S MOST", pop(t, 13.5, 56), WHITE)
        shadow_text(d, (1580, 335), 'HAUNTED PLACE?', F_SUB, RED)
    top_label(img, 'CHAPTER 2 · THE SIGN')
    return img

CAP04 = [(0, 4.0, 'At the entrance, the Archaeological Survey of India put up a notice in Hindi.', ['Archaeological', 'Survey', 'Hindi.']),
         (4.0, 8.0, 'Translated, it says entering before sunrise and after sunset is strictly prohibited…', ['before', 'sunrise', 'after', 'sunset']),
         (8.0, 11.0, '…and that legal action will be taken against anyone who ignores it.', ['legal', 'action']),
         (11.0, 13.5, 'It even bans grazing animals inside the village after sunset.', ['grazing', 'after', 'sunset.']),
         (13.5, 17.0, "That one sign helped make Bhangarh famous as India's most haunted place.", ['most', 'haunted'])]


# ---------- 5. 1573, the fort rises ----------
def c05(t):
    img, d = new()
    sky(d, 110, 640, (14, 22, 40), (40, 50, 70))
    hills_bg(d, HILL, 700)
    d.rectangle([0, 700, W, VB + 60], fill=(60, 50, 40))
    rows = int(8 * ease(ramp(t, 0.3, 5.0))) + (1 if t > 5.0 else 0)
    fort(d, 380, 1180, 700, 320, rows_shown=rows)
    yr = int(lerp(1550, 1573, ease(ramp(t, 4.0, 5.0))))
    card(d, 1300, 160, 1860, 420)
    if t < 4.0:
        shadow_text(d, (1580, 250), 'LATE 1500s', pop(t, 0.2, 72), WHITE)
        shadow_text(d, (1580, 340), 'SAYS THE ASI PLAQUE', F_LABEL, AMBER)
    elif t < 8.5:
        shadow_text(d, (1580, 250), f'{yr}', font('InterDisplay-Black.otf', 120), AMBER)
        shadow_text(d, (1580, 360), 'RAJA BHAGWANT DAS · AMBER', F_LABEL, WHITE)
    elif t < 11.0:
        shadow_text(d, (1580, 250), 'MADHO SINGH', pop(t, 8.5, 72), CYAN)
        shadow_text(d, (1580, 340), 'HIS SON', F_LABEL, WHITE)
    else:
        shadow_text(d, (1580, 240), 'BROTHER OF', pop(t, 11.0, 56), WHITE)
        shadow_text(d, (1580, 320), 'MAN SINGH', F_SUB, AMBER)
        shadow_text(d, (1580, 380), "AKBAR'S GENERAL", F_LABEL, WHITE)
    note(d, 'ILLUSTRATION')
    top_label(img, 'CHAPTER 3 · A TOWN FOR A PRINCE')
    return img

CAP05 = [(0, 4.0, "The Survey's own plaque says Bhangarh was founded in the late sixteenth century…", ['plaque', 'sixteenth']),
         (4.0, 8.5, '…by Raja Bhagwant Das, ruler of Amber. Most accounts give the year 1573.', ['Bhagwant', 'Das,', '1573.']),
         (8.5, 11.0, 'He made it the seat of his son, Madho Singh…', ['Madho', 'Singh…']),
         (11.0, 15.0, '…younger brother of Man Singh, the famous general of the Mughal emperor Akbar.', ['Man', 'Singh,', 'Akbar.'])]


# ---------- 6. the lake inscription ----------
def c06(t):
    img, d = new()
    sky(d, 110, 470, (16, 24, 44), (44, 60, 84))
    hills_bg(d, (40, 56, 46), 520)
    for y in range(520, VB + 60, 6):
        k = (y - 520) / 370
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(30, 14, k)), int(lerp(70, 34, k)), int(lerp(100, 56, k))))
    for i in range(14):
        x = (i * 150 + t * 40) % (W + 200) - 100
        y = 560 + (i % 5) * 50
        d.line([(x, y), (x + 80, y)], fill=(120, 160, 190, 120), width=3)
    # the stone slab on the bank
    k = ease(ramp(t, 0.3, 1.2))
    sx, sy = 560, 560
    d.polygon([(sx - 200, sy + 120), (sx + 200, sy + 120), (sx + 180, sy + 180), (sx - 180, sy + 180)], fill=(70, 60, 50))
    d.rounded_rectangle([sx - 150, sy - 230 + 40 * (1 - k), sx + 150, sy + 130], radius=30, fill=A((170, 160, 140), k))
    for j in range(8):
        yy = sy - 190 + j * 38 + 40 * (1 - k)
        d.line([(sx - 110, yy), (sx + 110 - (j * 29 % 70), yy)], fill=A((100, 90, 76), k), width=6)
    note(d, 'ILLUSTRATION · NOT THE REAL STONE')
    card(d, 1180, 170, 1860, 420)
    if t < 4.0:
        shadow_text(d, (1520, 250), 'A STONE INSCRIPTION', pop(t, 0.2, 54), WHITE)
        shadow_text(d, (1520, 340), 'BY A LAKE, ~5 KM AWAY', F_LABEL, AMBER)
    elif t < 9.0:
        shadow_text(d, (1520, 250), 'DIWAN', pop(t, 4.0, 90), AMBER)
        shadow_text(d, (1520, 345), "A MINISTER AT AKBAR'S COURT", F_LABEL, WHITE)
    else:
        shadow_text(d, (1520, 250), 'A SOLDIER TOO', pop(t, 9.0, 72), WHITE)
        shadow_text(d, (1520, 345), 'CAMPAIGNS WITH HIS FAMILY', F_LABEL, AMBER)
    top_label(img, 'WHO WAS MADHO SINGH?')
    return img

CAP06 = [(0, 4.0, 'A stone inscription beside a lake about five kilometres away…', ['inscription', 'lake']),
         (4.0, 9.0, "…records that Madho Singh served as a diwan, a minister, at Akbar's court.", ['diwan,', 'minister,', 'court.']),
         (9.0, 12.5, 'He also fought in many campaigns beside his father and his brother.', ['campaigns', 'father', 'brother.'])]


# ---------- 7. the ASI plaque (real photo) ----------
def c07(t):
    img, d = new()
    arr = to_arr(img); glow(arr, 560, 470, 420, (80, 60, 30), 0.5); img = to_img(arr)
    inset(img, P_PLAQUE, t, 11.0, (200, 140, 880, 790), zoom=(1.0, 1.15), pan=(0.5, 0.35, 0.5, 0.6), dim=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    items = [('WALLS · GATES', WHITE, 0.6), ('A BAZAAR', WHITE, 1.6), ('HAVELIS (MANSIONS)', WHITE, 2.6),
             ('TEMPLES', AMBER, 5.2), ('A ROYAL PALACE', CYAN, 6.2), ('CHHATRIS (DOMED PAVILIONS)', WHITE, 7.2), ('A TOMB', WHITE, 8.6)]
    card(d, 1000, 150, 1860, 150 + 60 + 80 * len(items), ramp(t, 0.2, 0.5))
    for i, (s, col, t0) in enumerate(items):
        q = ramp(t, t0, t0 + 0.3)
        if q > 0:
            d.text((1050 - 60 * (1 - ease(q)), 215 + i * 80), s, font=F_SUB, fill=A(col, q), anchor='lm')
    credit(d, C_PLAQUE)
    top_label(img, 'REAL PHOTO · ASI PLAQUE AT BHANGARH, 2010–11')
    return img

CAP07 = [(0, 5.0, 'The plaque lists what was built here: walls, gates, a bazaar, and mansions called havelis…', ['walls,', 'gates,', 'bazaar,', 'havelis…']),
         (5.0, 11.0, '…temples, a royal palace, domed pavilions called chhatris, and a tomb.', ['…temples,', 'palace,', 'chhatris,', 'tomb.'])]


# ---------- 8. three walls, five gates (diagram) ----------
GATES = ['AJMERI', 'LAHORI', 'HANUMAN', 'PHULBARI', 'DELHI']


def c08(t):
    img, d = new()
    cx, cy = 800, 470
    rings = [(440, 310, (70, 60, 50), 0.3), (320, 220, (90, 76, 62), 1.2), (190, 130, (110, 92, 74), 2.1)]
    for i, (rx, ry, col, t0) in enumerate(rings):
        a = ramp(t, t0, t0 + 0.5)
        if a <= 0:
            continue
        sc = 0.85 + 0.15 * ease(a)
        d.ellipse([cx - rx * sc, cy - ry * sc, cx + rx * sc, cy + ry * sc], outline=A(STONE, a), width=16)
        d.text((cx, cy - ry * sc + 40), f'WALL {i + 1}', font=F_SMALL, fill=A(GREY, a), anchor='mm')
    d.rectangle([cx - 60, cy - 40, cx + 60, cy + 40], fill=A((200, 170, 130), ramp(t, 2.6, 3.0)))
    d.text((cx, cy + 70), 'PALACE', font=F_SMALL, fill=A(WHITE, ramp(t, 2.6, 3.0)), anchor='mm')
    # five gates on the outer wall, north to south along its left side
    for i, g in enumerate(GATES):
        a = ramp(t, 5.0 + i * 1.0, 5.3 + i * 1.0)
        if a <= 0:
            continue
        y = cy + (i - 2) * 130
        x = cx - 440 * math.sqrt(max(0, 1 - ((y - cy) / 310) ** 2))
        r = 20 + 4 * math.sin(t * 6)
        d.rectangle([x - r, y - r, x + r, y + r], fill=A(AMBER, a))
        shadow_text(d, (x - 40, y), g, F_LABEL, AMBER, a, 'rm')
    if t > 4.6:
        a = ramp(t, 4.6, 4.9)
        d.text((800, 130), 'N ↑', font=F_SUB, fill=A(WHITE, a), anchor='mm')
    card(d, 1300, 160, 1860, 400)
    if t < 5.0:
        shadow_text(d, (1580, 240), 'THREE WALLS', pop(t, 0.3, 64), WHITE)
        shadow_text(d, (1580, 330), 'ONE INSIDE THE OTHER', F_LABEL, AMBER)
    else:
        shadow_text(d, (1580, 240), 'FIVE GATES', pop(t, 5.0, 64), AMBER)
        shadow_text(d, (1580, 330), 'NORTH TO SOUTH', F_LABEL, WHITE)
    note(d, 'DIAGRAM FROM THE ASI PLAQUE · NOT TO SCALE')
    top_label(img, 'THE DEFENCES')
    return img

CAP08 = [(0, 4.5, 'The whole town was guarded by three walls, one inside the other.', ['three', 'walls,']),
         (4.5, 6.5, 'The outer wall had five gates…', ['five', 'gates…']),
         (6.5, 11.5, '…from north to south: the Ajmeri, Lahori, Hanuman, Phulbari and Delhi gates.', ['Ajmeri,', 'Lahori,', 'Hanuman,', 'Phulbari', 'Delhi'])]


# ---------- 9. the bazaar (ASI guide map, real photo) ----------
def c09(t):
    img, d = new()
    inset(img, P_PLAN, t, 14.5, (110, 150, 1150, 790), zoom=(1.0, 1.35), pan=(0.5, 0.45, 0.52, 0.62), dim=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    card(d, 1240, 170, 1860, 420)
    if t < 4.5:
        shadow_text(d, (1550, 250), 'JAUHARI BAZAAR', pop(t, 0.3, 56), AMBER)
        shadow_text(d, (1550, 340), 'THE MAIN STREET', F_LABEL, WHITE)
    elif t < 10.0:
        shadow_text(d, (1550, 250), 'TWO-STOREY', pop(t, 4.5, 64), WHITE)
        shadow_text(d, (1550, 340), 'SHOPS IN ROWS', F_LABEL, AMBER)
    else:
        shadow_text(d, (1550, 250), 'PUROHIT JI KI HAVELI', pop(t, 10.0, 50), WHITE)
        shadow_text(d, (1550, 340), "THE PRIESTS' MANSION", F_LABEL, AMBER)
    credit(d, C_PLAN)
    top_label(img, 'REAL PHOTO · ASI GUIDE MAP')
    return img

CAP09 = [(0, 4.5, 'A main street ran up the valley, through the Jauhari Bazaar…', ['Jauhari', 'Bazaar…']),
         (4.5, 10.0, '…lined with rows of two-storey shops, toward the temples and the palace.', ['two-storey', 'shops,']),
         (10.0, 14.5, 'The map also marks mansions like the Purohit ji ki Haveli, home of the temple priests.', ['Purohit', 'Haveli,', 'priests.'])]


# ---------- 10. the palace (real photo) ----------
def c10(t):
    img = photo(P_GATE, t, 12.0, zoom=(1.2, 1.55), pan=(0.42, 0.55, 0.42, 0.55), bottom=VB + 40, dim=0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    top_shade(d)
    card(d, 1240, 170, 1860, 420)
    if t < 3.5:
        shadow_text(d, (1550, 250), 'THE ROYAL PALACE', pop(t, 0.2, 56), WHITE)
        shadow_text(d, (1550, 340), 'AT THE TOP OF THE TOWN', F_LABEL, AMBER)
    else:
        q = ramp(t, 3.5, 6.0)
        n = 7 - int(3 * ease(q))
        shadow_text(d, (1550, 250), f'{n} STOREYS', pop(t, 3.5, 72), AMBER if n == 7 else RED)
        shadow_text(d, (1550, 340), 'SAID TO HAVE BEEN 7 · NOW 4', F_LABEL, WHITE)
    credit(d, C_GATE)
    top_label(img, 'REAL PHOTO · THE PALACE')
    return img

CAP10 = [(0, 3.5, 'At the top of the town stood the royal palace.', ['royal', 'palace.']),
         (3.5, 9.0, 'It is said to have risen seven storeys. Only four survive today.', ['seven', 'storeys.', 'four']),
         (9.0, 12.0, 'Two more walls of its own guarded it, across the valley.', ['Two', 'walls'])]


# ---------- 11. temples (real photo) ----------
def c11(t):
    img = photo(P_VALLEY, t, 10.0, zoom=(1.35, 1.6), pan=(0.62, 0.62, 0.66, 0.62), bottom=VB + 40, dim=0.82)
    d = ImageDraw.Draw(img, 'RGBA')
    top_shade(d)
    names = [('GOPINATH', 0.4), ('SOMESHWAR', 1.2), ('KESHAV RAI', 2.0), ('MANGLA DEVI', 2.8)]
    card(d, 1300, 150, 1860, 150 + 50 + 76 * 4 + 90, ramp(t, 0.2, 0.5))
    for i, (s, t0) in enumerate(names):
        q = ramp(t, t0, t0 + 0.3)
        if q > 0:
            d.text((1340, 210 + i * 76), s, font=F_SUB, fill=A(WHITE, q), anchor='lm')
    a = ramp(t, 4.5, 4.8)
    d.text((1340, 210 + 4 * 76 + 10), 'NAGARA STYLE', font=F_SUB, fill=A(AMBER, a), anchor='lm')
    credit(d, C_VALLEY)
    top_label(img, 'REAL PHOTO · TEMPLES IN THE VALLEY')
    return img

CAP11 = [(0, 4.5, 'Its main temples were Gopinath, Someshwar, Keshav Rai and Mangla Devi…', ['Gopinath,', 'Someshwar,', 'Keshav', 'Mangla']),
         (4.5, 10.0, '…all built in the Nagara style, the temple style of northern India.', ['Nagara', 'northern'])]


# ---------- 12. legend one: the shadow ----------
def c12(t):
    k = ease(ramp(t, 9.0, 17.0))
    img, d = new()
    sky(d, 110, 700, tuple(int(lerp(a, b, k)) for a, b in zip((50, 60, 90), (14, 18, 36))),
        tuple(int(lerp(a, b, k)) for a, b in zip((200, 130, 80), (50, 30, 40))))
    sx, sy = lerp(300, 120, k), lerp(300, 640, k)
    arr = to_arr(img); glow(arr, sx, sy, 160, (255, 150, 70), 0.6 * (1 - 0.5 * k)); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([sx - 50, sy - 50, sx + 50, sy + 50], fill=(255, 190, 110))
    ground = 700
    # the hill on the right with the small hut (no figures)
    d.polygon([(1050, ground), (1500, 470), (1920, 430), (1920, ground)], fill=(50, 56, 44))
    d.rectangle([0, ground, W, VB + 60], fill=(50, 44, 40))
    hx, hy = 1500, 470
    d.rectangle([hx - 60, hy - 90, hx + 60, hy], fill=(110, 84, 60))
    d.polygon([(hx - 85, hy - 90), (hx, hy - 160), (hx + 85, hy - 90)], fill=(150, 120, 70))
    d.rectangle([hx - 16, hy - 55, hx + 16, hy], fill=(30, 22, 16))
    # the fort grows taller after the condition is broken
    grow = ease(ramp(t, 12.0, 14.5))
    fh = lerp(240, 400, grow)
    fort(d, 240, 760, ground, fh, fill=(120, 92, 74))
    # the shadow stretches toward the hut as the sun sinks
    tip = lerp(800, 1440, ease(ramp(t, 13.0, 17.5)))
    tip_y = ground - (max(tip - 1050, 0) / 450) * 230
    d.polygon([(760, ground), (tip, tip_y), (tip, tip_y + 40), (760, ground + 40)], fill=(0, 0, 0, 160))
    touch = ramp(t, 17.5, 17.8)
    if touch > 0:
        d.rectangle([0, 0, W, H], fill=RED + (int(60 * touch * (0.6 + 0.4 * math.sin(t * 10))),))
    card(d, 560, 140, 1360, 330)
    if t < 4.0:
        shadow_text(d, (960, 200), 'LEGEND 1', pop(t, 0.2, 56), CYAN)
        shadow_text(d, (960, 275), 'THE SHADOW', F_SUB, WHITE)
    elif t < 13.0:
        shadow_text(d, (960, 200), 'THE CONDITION', pop(t, 4.0, 56), CYAN)
        shadow_text(d, (960, 275), 'NO SHADOW ON MY HOME', F_SUB, WHITE)
    else:
        shadow_text(d, (960, 200), 'BUILT HIGHER', pop(t, 13.0, 56), AMBER)
        shadow_text(d, (960, 275), 'THE SHADOW FALLS', F_SUB, RED)
    d.text((1500, 520), "THE ASCETIC'S HOME", font=F_SMALL, fill=WHITE, anchor='mm')
    note(d, 'ILLUSTRATION OF A LEGEND')
    top_label(img, 'CHAPTER 4 · THE LEGENDS')
    return img

CAP12 = [(0, 4.0, 'So where does the curse come from? There are two famous legends.', ['curse', 'two', 'legends.']),
         (4.0, 8.5, 'In the first, an ascetic called Balu Nath lived on the hill above the town.', ['Balu', 'Nath']),
         (8.5, 13.0, 'He allowed the fort to be built on one condition: its shadow must never touch his home.', ['shadow', 'never']),
         (13.0, 18.0, 'But later rulers built higher. The shadow fell on his home, and the town was doomed.', ['higher.', 'shadow', 'doomed.'])]


# ---------- 13. roofless houses ----------
def c13(t):
    img, d = new()
    sky(d, 110, 600, (14, 18, 36), (36, 40, 60))
    draw_stars(d, t, 0.5, ymax=500)
    hills_bg(d, (30, 38, 34), 640)
    d.rectangle([0, 640, W, VB + 60], fill=(48, 42, 38))
    for i in range(7):
        x = 160 + i * 240
        h = 150 + (i * 37 % 70)
        d.rectangle([x, 700 - h, x + 180, 700], fill=(150, 118, 92))
        for wx in (x + 30, x + 110):
            d.rectangle([wx, 700 - h + 40, wx + 40, 700 - h + 90], fill=(40, 30, 24))
        d.rectangle([x + 70, 700 - 80, x + 110, 700], fill=(40, 30, 24))
        # each roof lifts off and fades
        q = ramp(t, 1.0 + i * 0.5, 2.2 + i * 0.5)
        if q < 1:
            y = 700 - h - 60 * ease(q)
            d.polygon([(x - 20, y), (x + 90, y - 70), (x + 200, y)], fill=A((110, 80, 60), 1 - q))
    card(d, 1240, 160, 1860, 380)
    shadow_text(d, (1550, 235), 'NO ROOFS', pop(t, 0.2, 72), WHITE)
    shadow_text(d, (1550, 320), 'AS THE LEGEND GOES', F_LABEL, AMBER)
    note(d, 'ILLUSTRATION OF A LEGEND')
    top_label(img, 'THE CURSE, AS THE STORY GOES')
    return img

CAP13 = [(0, 7.0, "Legend says that is why Bhangarh's houses have no roofs, and why new roofs never last.", ['no', 'roofs,', 'never'])]


# ---------- 14. legend two: the rolling rock ----------
def c14(t):
    img, d = new(NIGHT)
    draw_stars(d, t, 0.7, ymax=VB)
    d.polygon([(0, 260), (1920, 820), (1920, VB + 60), (0, VB + 60)], fill=(48, 44, 46))
    fort(d, 1380, 1860, 760, 240, fill=(96, 76, 64), bh=32)
    # an oil jar tips over (object only), then the rock rolls
    jq = ramp(t, 5.0, 6.0)
    jx, jy = 260, 300
    ang = -1.2 * ease(jq)
    c, s = math.cos(ang), math.sin(ang)
    jar = [(-30, 0), (30, 0), (40, -60), (20, -90), (-20, -90), (-40, -60)]
    d.polygon([(jx + x * c - y * s, jy + x * s + y * c) for x, y in jar], fill=(150, 110, 60))
    if jq > 0.5:
        for i in range(6):
            q = ramp(t, 5.5 + i * 0.1, 6.3 + i * 0.1)
            d.ellipse([jx - 70 - i * 12, jy - 10 + q * 30, jx - 50 - i * 12, jy + 10 + q * 30], fill=(210, 170, 80, int(200 * (1 - q * 0.5))))
    k = ease(ramp(t, 7.5, 11.5))
    bx = lerp(200, 1250, k)
    by = 260 + (bx / 1920) * 560 - 85
    rot = k * 9
    glow_k = ramp(t, 6.0, 7.5)
    if glow_k > 0:
        arr = to_arr(img); glow(arr, bx, by, 110, (255, 190, 90), 0.5 * glow_k); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([bx - 85, by - 85, bx + 85, by + 85], fill=(120, 110, 100))
    for j in range(3):
        a_ = rot + j * 2.1
        d.line([bx, by, bx + 64 * math.cos(a_), by + 64 * math.sin(a_)], fill=(80, 72, 66), width=8)
    card(d, 560, 130, 1360, 320)
    if t < 5.0:
        shadow_text(d, (960, 190), 'LEGEND 2', pop(t, 0.2, 56), CYAN)
        shadow_text(d, (960, 265), 'THE ENCHANTED OIL', F_SUB, WHITE)
    elif t < 14.5:
        shadow_text(d, (960, 190), 'POURED ON A ROCK', pop(t, 5.0, 56), AMBER)
        shadow_text(d, (960, 265), 'THE ROCK ROLLS', F_SUB, WHITE)
    else:
        shadow_text(d, (960, 190), 'LEGENDS', pop(t, 14.5, 64), AMBER)
        shadow_text(d, (960, 265), 'NOT HISTORY', F_SUB, RED)
    note(d, 'ILLUSTRATION OF A LEGEND')
    top_label(img, 'A SECOND TALE')
    return img

CAP14 = [(0, 5.0, 'The second legend tells of a sorcerer who tried to win a princess with an enchanted oil.', ['sorcerer', 'princess', 'oil.']),
         (5.0, 7.5, 'She saw through the trick and poured the oil onto a rock.', ['oil', 'rock.']),
         (7.5, 12.0, 'The rock rolled down the hill and crushed him. As he died, he cursed the town.', ['crushed', 'cursed']),
         (12.0, 14.5, 'In some tellings, an army sacked the town soon after.', ['army', 'sacked']),
         (14.5, 17.0, "Storytellers don't even agree on the princess's name.", ['name.']),
         (17.0, 20.0, 'And historians have found no evidence for either tale.', ['no', 'evidence'])]


# ---------- 15. the records: 1573 to Ajab Singh ----------
def timeline(d, t, events, y=520, x0=160, x1=1760):
    d.line([(x0, y), (x0 + (x1 - x0) * ease(ramp(t, 0.0, 1.2)), y)], fill=(80, 90, 110), width=8)
    for i, (fx, top, sub, col, t0) in enumerate(events):
        q = ramp(t, t0, t0 + 0.3)
        if q <= 0:
            continue
        x = x0 + fx * (x1 - x0)
        r = max(3, 18 * ease(q) + (4 * math.sin(t * 8) if col != WHITE else 0))
        d.ellipse([x - r, y - r, x + r, y + r], fill=A(col, 1))
        up = i % 2 == 0
        shadow_text(d, (x, y + (-80 if up else 80)), top, F_MED, col, q)
        shadow_text(d, (x, y + (-150 if up else 150)), sub, F_LABEL, WHITE, q)


def c15(t):
    img, d = new()
    timeline(d, t, [(0.08, '1573', 'FOUNDED', WHITE, 0.3),
                    (0.36, 'CHHATRA SINGH', 'RULES NEXT', CYAN, 2.5),
                    (0.55, '1630', 'DECLINE BEGINS', AMBER, 5.0),
                    (0.76, 'AJAB SINGH', 'MUGHAL MANSABDAR', GREY, 9.0),
                    (0.94, 'HARI SINGH', 'RULES BHANGARH', CYAN, 17.0)])
    shadow_text(d, (W / 2, 190), 'THE RECORDS', pop(t, 0.0, 80), WHITE)
    top_label(img, 'CHAPTER 5 · WHAT THE RECORDS SAY')
    return img

CAP15 = [(0, 2.5, 'The records tell a slower story.', ['slower']),
         (2.5, 5.0, "Madho Singh's son, Chhatra Singh, ruled next.", ['Chhatra', 'Singh,']),
         (5.0, 9.0, 'After his death in 1630, Bhangarh slowly began to decline.', ['1630,', 'decline.']),
         (9.0, 13.5, 'His son, Ajab Singh, founded a new settlement named after himself.', ['Ajab', 'new']),
         (13.5, 17.0, 'Ajab Singh was a mansabdar, an officer ranked in the Mughal system.', ['mansabdar,', 'Mughal']),
         (17.0, 19.5, 'His son, Hari Singh, later ruled Bhangarh.', ['Hari', 'Singh,'])]


# ---------- 16. 1720: taken by force (map) ----------
def c16(t):
    cam = Cam(76.05, 27.15, lerp(520, 560, ease(ramp(t, 0, 10))))
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    dot(d, cam, AMBER_FORT, 'AMBER', 'l', CYAN, ramp(t, 0.5, 0.8))
    dot(d, cam, JAIPUR, 'JAIPUR (TODAY)', 'b', GREY, ramp(t, 1.0, 1.3), 7)
    dot(d, cam, BHAN, 'BHANGARH', 'r', AMBER, 1.0, 14)
    q = ease(ramp(t, 4.5, 7.5))
    if q > 0:
        x0, y0 = P(cam, AMBER_FORT)
        x1, y1 = P(cam, BHAN)
        pts = [(lerp(x0, x1, k * q), lerp(y0, y1, k * q) - 80 * math.sin(math.pi * k * q)) for k in np.linspace(0, 1, 30)]
        d.line(pts, fill=RED, width=9)
        ex, ey = pts[-1]
        d.ellipse([ex - 14, ey - 14, ex + 14, ey + 14], fill=RED)
    card(d, 1240, 560, 1860, 790)
    if t < 4.5:
        shadow_text(d, (1550, 640), 'MUGHAL POWER', pop(t, 0.2, 56), WHITE)
        shadow_text(d, (1550, 720), 'WEAKENS', F_SUB, AMBER)
    else:
        shadow_text(d, (1550, 640), '1720', pop(t, 4.5, 90), RED)
        shadow_text(d, (1550, 725), 'TAKEN BY SAWAI JAI SINGH II', F_LABEL, WHITE)
    top_label(img, 'TAKEN BY FORCE')
    return img

CAP16 = [(0, 4.5, 'As the Mughal Empire weakened after the death of the emperor Aurangzeb…', ['Mughal', 'weakened']),
         (4.5, 10.0, '…Sawai Jai Singh the Second, ruler of Amber, took Bhangarh by force, in 1720.', ['Jai', 'Singh', 'force,', '1720.'])]


# ---------- 17. El Nino (ocean diagram on a real-coastline map) ----------
def ocean_map(img, lon0, lat0, s):
    cam = Cam(lon0, lat0, s)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 110, W, VB + 60], fill=(12, 30, 52))
    for p in GEO['l']['land']:
        for shift in (0, 360):
            lo, la = p[:, 0] + shift, p[:, 1]
            if lo.max() < lon0 - 130 or lo.min() > lon0 + 130 or la.max() < lat0 - 70 or la.min() > lat0 + 70:
                continue
            x, y = cam.xy(lo, la)
            pts = list(zip(x.tolist(), y.tolist()))
            if len(pts) > 2:
                d.polygon(pts, fill=LAND, outline=COAST)
    return cam


def c17(t):
    img = Image.new('RGB', (W, H), BG)
    cam = ocean_map(img, 165, 8, 7.2)

    d = ImageDraw.Draw(img, 'RGBA')
    # warm water patch in the central and eastern equatorial Pacific
    wq = ramp(t, 5.0, 8.0)
    if wq > 0:
        arr = to_arr(img)
        for lon in range(190, 272, 8):
            x, y = P(cam, (lon, 0))
            glow(arr, x, y, 46, (255, 90, 40), 0.55 * wq * (0.9 + 0.1 * math.sin(t * 3 + lon)))
        img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
        x, y = P(cam, (230, -14))
        shadow_text(d, (x, y), 'WARMER THAN USUAL', F_LABEL, (255, 140, 90), wq)
    d.line([P(cam, (40, 0)), P(cam, (300, 0))], fill=(120, 140, 170, 120), width=2)
    d.text(P(cam, (52, 3)), 'EQUATOR', font=F_SMALL, fill=GREY, anchor='lb')
    ix, iy = P(cam, (79, 22))
    d.ellipse([ix - 14, iy - 14, ix + 14, iy + 14], fill=AMBER)
    shadow_text(d, (ix, iy - 50), 'INDIA', F_LABEL, AMBER)
    px, py = P(cam, (200, 24))
    shadow_text(d, (px, py), 'PACIFIC OCEAN', F_SUB, CYAN)
    mq = ramp(t, 11.5, 12.0)
    if mq > 0:
        # monsoon clouds over India shrink
        sh = 1 - 0.6 * ease(ramp(t, 12.0, 15.0))
        for k, (dx, dy) in enumerate(((-60, -120), (0, -140), (60, -118))):
            r = 46 * sh
            d.ellipse([ix + dx - r, iy + dy - r * 0.7, ix + dx + r, iy + dy + r * 0.7], fill=(170, 180, 200, int(220 * mq)))
        card(d, 90, 560, 760, 790, mq)
        shadow_text(d, (425, 640), 'WEAKER MONSOON', pop(t, 11.5, 56), AMBER, mq)
        shadow_text(d, (425, 720), '(INDIA METEOROLOGICAL DEPT.)', F_SMALL, WHITE, mq)
    card(d, 1240, 140, 1860, 330)
    if t < 5.0:
        shadow_text(d, (1550, 205), 'FROM 1780', pop(t, 2.5, 64), WHITE)
        shadow_text(d, (1550, 280), 'UNUSUAL EL NIÑO EVENTS', F_LABEL, AMBER)
    else:
        shadow_text(d, (1550, 205), 'EL NIÑO', pop(t, 5.0, 72), (255, 120, 80))
        shadow_text(d, (1550, 280), 'A WARM PACIFIC', F_LABEL, WHITE)
    note(d, 'DIAGRAM · NOT TO SCALE')
    top_label(img, 'CHAPTER 6 · THE FAMINE')
    return img

CAP17 = [(0, 2.5, 'Then the weather itself turned against the region.', ['weather']),
         (2.5, 5.0, 'From 1780, a series of unusual El Niño events began.', ['1780,', 'El', 'Niño']),
         (5.0, 9.0, 'El Niño is a warming of the central and eastern Pacific Ocean, far from India.', ['warming', 'Pacific']),
         (9.0, 13.0, "India's weather service says El Niño generally weakens the summer monsoon…", ['weakens', 'monsoon…']),
         (13.0, 16.0, '…the rains that farmers depend on.', ['rains', 'farmers']),
         (16.0, 20.0, 'Not every El Niño brings drought. But in the 1780s, drought spread across the region.', ['drought.', '1780s,', 'drought'])]


# ---------- 18. the Chalisa famine ----------
def c18(t):
    img, d = new()
    arr = to_arr(img); glow(arr, 960, 300, 300, (255, 160, 70), 0.35 * (0.85 + 0.15 * math.sin(t * 3))); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.3, 6.0))
    ground = 560
    soil = tuple(int(lerp(a, b, k)) for a, b in zip((80, 70, 50), (150, 110, 70)))
    d.rectangle([0, ground, W, VB + 60], fill=soil)
    rng = np.random.default_rng(17)
    for c in range(int(40 * k)):
        x, y = rng.uniform(0, W), rng.uniform(ground + 20, VB + 40)
        pts = [(x, y)]
        for _ in range(4):
            x += rng.uniform(-70, 70); y += rng.uniform(-20, 30)
            pts.append((x, y))
        d.line(pts, fill=(70, 50, 34), width=4)
    for i in range(18):
        x = 80 + i * 100
        droop = k * 60
        col = tuple(int(lerp(a, b, k)) for a, b in zip((90, 170, 80), (150, 130, 70)))
        d.line([x, ground, x, ground - 110 + droop * 0.4], fill=col, width=7)
        d.line([x, ground - 110 + droop * 0.4, x + 30, ground - 80 + droop], fill=col, width=6)
        d.line([x, ground - 70 + droop * 0.3, x - 28, ground - 40 + droop * 0.8], fill=col, width=6)
    card(d, 560, 140, 1360, 400)
    if t < 6.5:
        yr = int(lerp(1780, 1783, ease(ramp(t, 0.0, 2.0))))
        shadow_text(d, (960, 240), f'{yr}–84' if yr == 1783 else f'{yr}', font('InterDisplay-Black.otf', 110), AMBER)
        shadow_text(d, (960, 340), 'THE CHALISA FAMINE · RAJPUTANA', F_LABEL, WHITE)
    elif t < 10.5:
        shadow_text(d, (960, 240), '"OF THE FORTIETH"', pop(t, 6.5, 64), WHITE)
        shadow_text(d, (960, 340), 'YEAR 1840 · VIKRAM SAMVAT CALENDAR', F_LABEL, AMBER)
    elif t < 15.0:
        n = int(11 * ease(ramp(t, 10.5, 12.5)))
        shadow_text(d, (960, 240), f'UP TO {n} MILLION', font('InterDisplay-Black.otf', 84), RED)
        shadow_text(d, (960, 340), 'MAY HAVE DIED, WITH A FAMINE IN THE SOUTH', F_LABEL, WHITE)
    else:
        n = int(30 * ease(ramp(t, 15.0, 16.5)))
        shadow_text(d, (960, 240), f'>{n}%', font('InterDisplay-Black.otf', 110), RED)
        shadow_text(d, (960, 340), 'OF VILLAGES AROUND DELHI EMPTIED', F_LABEL, WHITE)
    note(d, 'ILLUSTRATION')
    top_label(img, 'DROUGHT')
    return img

CAP18 = [(0, 4.0, 'In 1783 and 1784, the Chalisa famine struck North India…', ['1783', 'Chalisa', 'famine']),
         (4.0, 6.5, "…including Rajputana, the land of today's Rajasthan.", ['Rajputana,', 'Rajasthan.']),
         (6.5, 10.5, 'Its name means "of the fortieth": the year 1840 in the Vikram Samvat calendar.', ['1840', 'Vikram', 'Samvat']),
         (10.5, 15.0, 'Together with a famine in the south, it may have killed up to eleven million people.', ['eleven', 'million']),
         (15.0, 19.0, 'Around Delhi, more than thirty per cent of villages were left empty.', ['thirty', 'per', 'cent'])]


# ---------- 19. empty ever since (real photo) ----------
def c19(t):
    img = photo(P_TOWN, t, 13.5, zoom=(1.0, 1.2), pan=(0.5, 0.35, 0.5, 0.55), bottom=VB + 40, dim=0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    top_shade(d)
    card(d, 1240, 170, 1860, 420)
    if t < 4.5:
        shadow_text(d, (1550, 250), 'EMPTY', pop(t, 0.2, 90), WHITE)
        shadow_text(d, (1550, 350), 'SINCE 1783', F_SUB, AMBER)
    elif t < 10.0:
        shadow_text(d, (1550, 250), 'A NEW VILLAGE', pop(t, 4.5, 60), WHITE)
        shadow_text(d, (1550, 345), 'OUTSIDE THE OLD WALLS', F_LABEL, CYAN)
    else:
        shadow_text(d, (1550, 250), '≈1,250 PEOPLE', pop(t, 10.0, 64), WHITE)
        shadow_text(d, (1550, 345), 'CENSUS OF 2001', F_LABEL, CYAN)
    credit(d, C_TOWN)
    top_label(img, 'REAL PHOTO · THE RUINED TOWN')
    return img

CAP19 = [(0, 4.5, "After the famine of 1783, nobody lived inside Bhangarh's walls again.", ['1783,', 'nobody']),
         (4.5, 10.0, 'A village of the same name grew up nearby, outside the old town.', ['village', 'nearby,']),
         (10.0, 13.5, 'In the 2001 census, that village had about 1,250 people.', ['2001', '1,250'])]


# ---------- 20. why the sign? (real photo) ----------
def c20(t):
    img = photo(P_HILL, t, 16.0, zoom=(1.0, 1.15), pan=(0.5, 0.45, 0.5, 0.6), bottom=VB + 40, dim=0.78)
    d = ImageDraw.Draw(img, 'RGBA')
    top_shade(d)
    card(d, 1180, 150, 1870, 330)
    if t < 4.5:
        shadow_text(d, (1525, 210), 'PROTECTED', pop(t, 0.2, 64), WHITE)
        shadow_text(d, (1525, 285), 'MONUMENT SINCE 1951', F_LABEL, AMBER)
    else:
        shadow_text(d, (1525, 210), 'THE OFFICIAL REASON', pop(t, 4.5, 50), WHITE)
        shadow_text(d, (1525, 285), 'SAFETY', F_SUB, CYAN)
    items = [('ACCIDENTS IN AN UNLIT RUIN', 6.5), ('WILD ANIMALS', 8.5)]
    for i, (s, t0) in enumerate(items):
        q = ramp(t, t0, t0 + 0.3)
        if q > 0:
            y = 420 + i * 110
            d.rounded_rectangle([1180, y - 44, 1870, y + 44], radius=22, fill=(0, 0, 0, int(170 * q)), outline=A(CYAN, q), width=4)
            shadow_text(d, (1525 + (1 - ease(q)) * 120, y), s, F_LABEL, CYAN, q)
    a = ramp(t, 11.5, 11.8)
    if a > 0:
        card(d, 1180, 660, 1870, 780, a)
        shadow_text(d, (1525, 720), '"EVEN CITY PARKS CLOSE AT DUSK"', F_LABEL, AMBER, a)
    credit(d, C_HILL)
    top_label(img, 'CHAPTER 7 · WHY THE SIGN?')
    return img

CAP20 = [(0, 4.5, 'So why the sign? Since 1951, the ruins have been a protected monument.', ['1951,', 'protected']),
         (4.5, 11.5, 'Officially, the night ban is about safety: accidents in an unlit ruin, and wild animals.', ['safety:', 'accidents', 'wild', 'animals.']),
         (11.5, 15.5, 'As one writer put it: even city parks close at dusk.', ['parks', 'dusk.'])]


# ---------- 21. the verdict: the fort at night, then the loop ----------
def c21(t):
    img, d = new(NIGHT)
    draw_stars(d, t, 0.9, ymax=VB)
    arr = to_arr(img); glow(arr, 1500, 260, 60, (230, 230, 210), 0.5); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([1470, 230, 1530, 290], fill=(235, 232, 215))
    hills_bg(d, (22, 28, 30), 700)
    d.rectangle([0, 700, W, VB + 60], fill=(30, 26, 26))
    fort(d, 220, 1060, 700, 300, fill=(80, 64, 56))
    fo = 1 - ramp(t, 18.5, 18.9)
    card(d, 1150, 330, 1860, 620, fo)
    if t < 6.0:
        shadow_text(d, (1505, 420), 'DECLINE · WAR', pop(t, 0.2, 72), WHITE, fo)
        shadow_text(d, (1505, 530), 'AND DROUGHT', pop(t, 0.4, 72), AMBER, fo * ramp(t, 0.4, 0.6))
    elif t < 11.0:
        shadow_text(d, (1505, 420), 'ONE SMALL SIGN', pop(t, 6.0, 64), WHITE, fo)
        shadow_text(d, (1505, 530), 'A FAMOUS GHOST TOWN', F_SUB, CYAN, fo)
    elif t < 14.0:
        shadow_text(d, (1505, 420), 'REAL HISTORY', pop(t, 11.0, 72), WHITE, fo)
        shadow_text(d, (1505, 530), 'LIVING LEGENDS', F_SUB, AMBER, fo)
    else:
        shadow_text(d, (1505, 420), 'CURSED?', pop(t, 14.0, 96), RED, fo)
        shadow_text(d, (1505, 530), 'OR JUST CLOSED?', pop(t, 14.3, 64), WHITE, fo * ramp(t, 14.3, 14.5))
    note(d, 'ILLUSTRATION', fo)
    top_label(img, 'CHAPTER 8 · THE VERDICT', fo)
    a2 = ramp(t, 18.9, 19.3)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(215 * a2)))
        text_c(d, (W / 2, 380), 'FOLLOW', F_HUGE, A(WHITE, a2))
        text_c(d, (W / 2, 500), 'for more unexplained history', F_MED, A(AMBER, a2))
    return img

CAP21 = [(0, 6.0, 'So is Bhangarh cursed? The records point to a slow decline, a war, and a terrible drought.', ['slow', 'decline,', 'war,', 'drought.']),
         (6.0, 11.0, "But the legends, and one small sign, made it India's most famous ghost town.", ['legends,', 'sign,', 'ghost']),
         (11.0, 14.0, 'The empty streets are real history. The curse lives on in the stories people tell.', ['history.', 'stories']),
         (14.0, 19.0, 'So: cursed, or just closed for the night?', ['cursed,', 'closed', 'night?'])]


SCENES = [
    ('c01', c01, 15.0, CAP01), ('c02', c02, 12.0, CAP02), ('c03', c03, 9.5, CAP03), ('c04', c04, 17.0, CAP04),
    ('c05', c05, 15.0, CAP05), ('c06', c06, 12.5, CAP06), ('c07', c07, 11.0, CAP07), ('c08', c08, 11.5, CAP08),
    ('c09', c09, 14.5, CAP09), ('c10', c10, 12.0, CAP10), ('c11', c11, 10.0, CAP11), ('c12', c12, 18.0, CAP12),
    ('c13', c13, 7.0, CAP13), ('c14', c14, 20.0, CAP14), ('c15', c15, 19.5, CAP15), ('c16', c16, 10.0, CAP16),
    ('c17', c17, 20.0, CAP17), ('c18', c18, 19.0, CAP18), ('c19', c19, 13.5, CAP19), ('c20', c20, 15.5, CAP20),
    ('c21', c21, 20.0, CAP21),
]

OUTRO = 'A curse, or drought and history? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'Is Bhangarh cursed? Here are the legends, the records, and the science.':
        'Is Bhaan-gar cursed? Here are the legends, the records, and the science.',
    'Bhangarh lies in the Aravalli hills of Rajasthan, in north-west India…':
        'Bhaan-gar lies in the Ara-vully hills of Rajasthan, in north-west India,',
    '…between Jaipur and Alwar, about two hundred and forty kilometres from Delhi.':
        'between Jaipur and Al-war, about two hundred and forty kilometres from Delhi.',
    'It sits near the Sariska Tiger Reserve, among rocky hills, beside a small river.':
        'It sits near the Sa-riska Tiger Reserve, among rocky hills, beside a small river.',
    'Walk in today and you find an entire town in ruins…': 'Walk in today and you find an entire town in ruins:',
    '…streets, shops, temples and a palace, all silent, and many of them roofless.':
        'streets, shops, temples and a palace, all silent, and many of them roofless.',
    'Translated, it says entering before sunrise and after sunset is strictly prohibited…':
        'Translated, it says entering before sunrise and after sunset is strictly prohibited,',
    '…and that legal action will be taken against anyone who ignores it.':
        'and that legal action will be taken against anyone who ignores it.',
    "That one sign helped make Bhangarh famous as India's most haunted place.":
        "That one sign helped make Bhaan-gar famous as India's most haunted place.",
    "The Survey's own plaque says Bhangarh was founded in the late sixteenth century…":
        "The Survey's own plaque says Bhaan-gar was founded in the late sixteenth century,",
    '…by Raja Bhagwant Das, ruler of Amber. Most accounts give the year 1573.':
        'by Raaja Bhug-vunt Daas, ruler of Um-er. Most accounts give the year fifteen seventy-three.',
    'He made it the seat of his son, Madho Singh…': 'He made it the seat of his son, Maadho Singh,',
    '…younger brother of Man Singh, the famous general of the Mughal emperor Akbar.':
        'younger brother of Maan Singh, the famous general of the Mughal emperor Akbar.',
    'A stone inscription beside a lake about five kilometres away…': 'A stone inscription beside a lake about five kilometres away',
    "…records that Madho Singh served as a diwan, a minister, at Akbar's court.":
        "records that Maadho Singh served as a dee-waan, a minister, at Akbar's court.",
    'The plaque lists what was built here: walls, gates, a bazaar, and mansions called havelis…':
        'The plaque lists what was built here: walls, gates, a bazaar, and mansions called ha-vay-lees,',
    '…temples, a royal palace, domed pavilions called chhatris, and a tomb.':
        'temples, a royal palace, domed pavilions called chut-rees, and a tomb.',
    '…from north to south: the Ajmeri, Lahori, Hanuman, Phulbari and Delhi gates.':
        'from north to south: the Ujmer-ee, Laa-hori, Hanu-maan, Phool-baari and Delhi gates.',
    'The outer wall had five gates…': 'The outer wall had five gates,',
    'A main street ran up the valley, through the Jauhari Bazaar…': 'A main street ran up the valley, through the Jow-haree Bazaar,',
    '…lined with rows of two-storey shops, toward the temples and the palace.':
        'lined with rows of two-storey shops, toward the temples and the palace.',
    'Its main temples were Gopinath, Someshwar, Keshav Rai and Mangla Devi…':
        'Its main temples were Go-pee-naath, So-mesh-war, Kay-shuv Rye and Mung-la Day-vee,',
    '…all built in the Nagara style, the temple style of northern India.':
        'all built in the Naa-gara style, the temple style of northern India.',
    'In the first, an ascetic called Balu Nath lived on the hill above the town.':
        'In the first, an ascetic called Baa-loo Naath lived on the hill above the town.',
    "Legend says that is why Bhangarh's houses have no roofs, and why new roofs never last.":
        "Legend says that is why Bhaan-gar's houses have no roofs, and why new roofs never last.",
    "Madho Singh's son, Chhatra Singh, ruled next.": "Maadho Singh's son, Chutra Singh, ruled next.",
    'After his death in 1630, Bhangarh slowly began to decline.': 'After his death in sixteen thirty, Bhaan-gar slowly began to decline.',
    'His son, Ajab Singh, founded a new settlement named after himself.': 'His son, Ujub Singh, founded a new settlement named after himself.',
    'As the Mughal Empire weakened after the death of the emperor Aurangzeb…':
        'As the Mughal Empire weakened after the death of the emperor Orang-zeb,',
    '…Sawai Jai Singh the Second, ruler of Amber, took Bhangarh by force, in 1720.':
        'Sa-wye Jai Singh the Second, ruler of Um-er, took Bhaan-gar by force, in seventeen twenty.',
    'From 1780, a series of unusual El Niño events began.': 'From seventeen eighty, a series of unusual El Neen-yo events began.',
    'El Niño is a warming of the central and eastern Pacific Ocean, far from India.':
        'El Neen-yo is a warming of the central and eastern Pacific Ocean, far from India.',
    "India's weather service says El Niño generally weakens the summer monsoon…":
        "India's weather service says El Neen-yo generally weakens the summer monsoon,",
    '…the rains that farmers depend on.': 'the rains that farmers depend on.',
    'In 1783 and 1784, the Chalisa famine struck North India…':
        'In seventeen eighty-three and seventeen eighty-four, the Chaa-lee-saa famine struck North India,',
    "…including Rajputana, the land of today's Rajasthan.": "including Raaj-poo-taana, the land of today's Rajasthan.",
    'Its name means "of the fortieth": the year 1840 in the Vikram Samvat calendar.':
        'Its name means, of the fortieth: the year eighteen forty in the Vikram Sumvut calendar.',
    "After the famine of 1783, nobody lived inside Bhangarh's walls again.":
        "After the famine of seventeen eighty-three, nobody lived inside Bhaan-gar's walls again.",
    'So why the sign? Since 1951, the ruins have been a protected monument.':
        'So why the sign? Since nineteen fifty-one, the ruins have been a protected monument.',
    'So is Bhangarh cursed? The records point to a slow decline, a war, and a terrible drought.':
        'So is Bhaan-gar cursed? The records point to a slow decline, a war, and a terrible drought.',
    'His son, Hari Singh, later ruled Bhangarh.': 'His son, Hurry Singh, later ruled Bhaan-gar.',
    'Ajab Singh was a mansabdar, an officer ranked in the Mughal system.': 'Ujub Singh was a mun-sub-daar, an officer ranked in the Mughal system.',
    'The map also marks mansions like the Purohit ji ki Haveli, home of the temple priests.':
        'The map also marks mansions like the Poo-roh-hit jee kee Ha-vay-lee, home of the temple priests.',
    'Not every El Niño brings drought. But in the 1780s, drought spread across the region.':
        'Not every El Neen-yo brings drought. But in the seventeen eighties, drought spread across the region.',
    'In the 2001 census, that village had about 1,250 people.': 'In the two thousand and one census, that village had about twelve hundred and fifty people.',
}


def SFX(tr, G):
    tr.wind([(0, 0.45), (G('c02', 0), 0.2), (G('c03', 0), 0.35), (G('c04', 0), 0.4), (G('c05', 0), 0.25), (G('c06', 0), 0.2),
             (G('c07', 0), 0.15), (G('c08', 0), 0.15), (G('c10', 0), 0.3), (G('c11', 0), 0.3), (G('c12', 0), 0.45), (G('c13', 0), 0.5),
             (G('c14', 0), 0.5), (G('c15', 0), 0.15), (G('c16', 0), 0.2), (G('c17', 0), 0.2), (G('c18', 0), 0.55), (G('c19', 0), 0.45),
             (G('c20', 0), 0.35), (G('c21', 0), 0.5), (G('c21', 19.0), 0.2), (G('c21', 20.0), 0.0)])
    tr.rumble(G('c01', 0.0), G('c01', 5.0), 0.25)
    tr.boom(G('c01', 0.05), 0.6, 3.0)
    tr.boom(G('c01', 5.0), 0.35)
    tr.boom(G('c01', 9.5), 0.45, 3.0)
    tr.whoosh(G('c02', 0.0), G('c02', 6.0), 0.15, 200, 1500)
    tr.boom(G('c04', 0.2), 0.3)
    tr.snaps(G('c05', 0.3), G('c05', 5.0), 40, 0.14)
    tr.boom(G('c05', 5.0), 0.3, 2.5)
    tr.waves(G('c06', 0), G('c06', 9.0), 0.2)
    tr.gurgle(G('c06', 0.3), G('c06', 8.0), 0.1)
    tr.whoosh(G('c07', 0.2), G('c07', 1.2), 0.1, 400, 1800)
    for i in range(3):
        tr.boom(G('c08', 0.3 + i * 0.9), 0.2, 1.5)
    for i in range(5):
        tr.snaps(G('c08', 5.0 + i), G('c08', 5.15 + i), 2, 0.12)
    tr.whoosh(G('c09', 0.0), G('c09', 3.0), 0.1, 400, 1600)
    tr.boom(G('c10', 3.5), 0.3)
    tr.rumble(G('c12', 13.0), G('c12', 17.8), 0.3)
    tr.boom(G('c12', 17.5), 0.5, 3.0)
    for i in range(7):
        tr.snaps(G('c13', 1.0 + i * 0.5), G('c13', 1.3 + i * 0.5), 3, 0.1)
    tr.gurgle(G('c14', 5.0), G('c14', 6.5), 0.15)
    tr.rumble(G('c14', 7.5), G('c14', 11.5), 0.45)
    tr.boom(G('c14', 11.5), 0.5, 2.5)
    tr.whoosh(G('c15', 0.0), G('c15', 1.2), 0.1, 1200, 300)
    tr.boom(G('c16', 7.5), 0.45, 3.0)
    tr.rumble(G('c16', 4.5), G('c16', 7.5), 0.25)
    tr.waves(G('c17', 0), G('c17', 16.0), 0.25)
    tr.snaps(G('c18', 0.3), G('c18', 6.0), 35, 0.12)
    tr.boom(G('c18', 10.5), 0.35)
    tr.crackle(G('c19', 0), G('c19', 10.0), 0.05)
    tr.whoosh(G('c20', 6.5), G('c20', 9.0), 0.1, 400, 1600)
    tr.rumble(G('c21', 0.0), G('c21', 19.0), 0.08)
    tr.boom(G('c21', 14.0), 0.4, 3.0)
