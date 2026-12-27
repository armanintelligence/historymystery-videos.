"""Episode: Bhangarh Fort. Why does a government sign ban entry after sunset?
Visuals: three real photos (all CC BY-SA, cropped so no people, animals or figures are in frame):
the fort gate and palace (Navjot Singh), the ruined town from above (Harsh.barala), and the ASI guide map
(Vipin11144, cropped above its "you are here" figure). Plus a drawn map zoom, a fort rising for 1573,
the shadow legend (fort, hut, sun; no figures), a curse card with a falling boulder, a timeline,
a famine field and a "which is it?" loop.
See photos/2026-12-28-bhangarh/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

STONE = (150, 112, 88)
STONE_D = (100, 74, 58)
HILL = (44, 62, 48)
NIGHT = (10, 14, 30)
RED = (255, 80, 70)
GREEN = (90, 170, 100)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-28-bhangarh')
P_GATE = os.path.join(PH, 'gate.jpg')
P_TOWN = os.path.join(PH, 'town.jpg')
P_PLAN = os.path.join(PH, 'plan.jpg')
BHAN = (76.2906, 27.0947)
JAIPUR = (75.79, 26.91)
DELHI = (77.21, 28.61)
ALWAR = (76.60, 27.55)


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
    d.rounded_rectangle([50, y0, W - 50, y1], radius=30, fill=(0, 0, 0, int(150 * a)))


def fort(d, x0, x1, base, h, rows_shown=99, fill=STONE, a=255):
    """Stone fort wall with crenellations and two round bastions, built up row by row."""
    rows = int(h // 40)
    for r in range(min(rows, rows_shown)):
        y = base - (r + 1) * 40
        off = 30 if r % 2 else 0
        x = x0 - off
        while x < x1:
            xa, xb = max(x, x0), min(x + 58, x1)
            if xb > xa:
                sh = 1.0 - 0.08 * ((r * 3 + int(x) // 60) % 3)
                c = tuple(int(v * sh) for v in fill)
                d.rectangle([xa, y + 2, xb - 2, y + 38], fill=c + (a,))
            x += 60
    if rows_shown >= rows:
        top = base - rows * 40
        for x in range(int(x0), int(x1) - 30, 70):
            d.rectangle([x, top - 36, x + 40, top], fill=fill + (a,))
        for bx in (x0 + 40, x1 - 40):
            d.rectangle([bx - 60, top - 60, bx + 60, base], fill=STONE_D + (a,))
            for k in range(3):
                d.rectangle([bx - 60 + k * 45, top - 96, bx - 60 + k * 45 + 30, top - 60], fill=STONE_D + (a,))


# ---------- S1: hook (real photo of the gate) ----------
def s1(t):
    img = photo(P_GATE, t, 4.5, zoom=(1.05, 1.25), pan=(0.62, 0.62, 0.6, 0.56), dim=0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.4:
        box(d, 480, 900)
        shadow_text(d, (W / 2, 600), 'NO ENTRY', fit_font(d, 'NO ENTRY', 960, 170), WHITE)
        shadow_text(d, (W / 2, 780), 'AFTER SUNSET', fit_font(d, 'AFTER SUNSET', 960, 150), AMBER)
    else:
        a = ramp(t, 2.4, 2.55)
        sc = 1 + 0.25 * (1 - ease(ramp(t, 2.4, 2.7)))
        box(d, 500, 880, a)
        shadow_text(d, (W / 2, 620), 'EMPTY', fit_font(d, 'EMPTY', 940, int(170 * sc)), WHITE, a)
        shadow_text(d, (W / 2, 770), 'SINCE 1783', fit_font(d, 'SINCE 1783', 940, int(150 * sc)), AMBER, a)
    top_label(img, 'UNEXPLAINED FILES #34')
    return img

CAPS1 = [(0, 4.5, 'A government sign bans anyone from entering this fort after sunset.',
          ['bans', 'fort', 'after', 'sunset.'])]


# ---------- S2: map zoom to Bhangarh ----------
def s2(t):
    k = ease(ramp(t, 0.0, 3.4))
    s = math.exp(lerp(math.log(32), math.log(750), k))
    lon0 = lerp(79.0, BHAN[0] - 0.05, ease(ramp(t, 0.0, 2.2)))
    lat0 = lerp(22.5, BHAN[1] + 0.25, ease(ramp(t, 0.0, 2.2)))
    cam = Cam(lon0, lat0, s)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    # Sariska Tiger Reserve, approximate outline
    ga = ramp(t, 2.0, 2.8)
    if ga > 0:
        pts = []
        for i in range(24):
            ang = i / 24 * 2 * math.pi
            r = 0.16 + 0.025 * math.sin(3 * ang)
            x, y = cam.xy(76.42 + r * 1.15 * math.cos(ang), 27.32 + r * math.sin(ang))
            pts.append((float(x), float(y)))
        d.polygon(pts, fill=GREEN + (int(90 * ga),), outline=GREEN + (int(220 * ga),))
        cx, cy = cam.xy(76.42, 27.36)
        shadow_text(d, (float(cx), float(cy)), 'SARISKA TIGER RESERVE', F_SMALL, GREEN, ga)
    for (lon, lat), lab, col, al in ((DELHI, 'DELHI', WHITE, ramp(t, 1.2, 1.5)), (JAIPUR, 'JAIPUR', WHITE, ramp(t, 1.6, 1.9)),
                                     (BHAN, 'BHANGARH', AMBER, ramp(t, 2.4, 2.7))):
        x, y = cam.xy(lon, lat); x, y = float(x), float(y)
        if not (-200 < x < W + 200 and -200 < y < H + 200):
            continue
        if col == AMBER:
            arr = to_arr(img); glow(arr, x, y, 50, AMBER, 0.6); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
            rr = 16 + 6 * math.sin(t * 8)
        else:
            rr = 10
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (240,))
        if al > 0:
            shadow_text(d, (x, y + (-50 if col == WHITE else 70)), lab, F_LABEL, col, al)
    shadow_text(d, (W / 2, 300), 'INDIA', fit_font(d, 'INDIA', 960, 130), WHITE, ramp(t, 0.1, 0.4) * (1 - ramp(t, 1.6, 1.9)))
    shadow_text(d, (W / 2, 300), 'RAJASTHAN', fit_font(d, 'RAJASTHAN', 960, 130), WHITE, ramp(t, 1.9, 2.2))
    top_label(img, 'ARAVALLI HILLS, INDIA')
    return img

CAPS2 = [(0, 4.5, 'This is Bhangarh, in Rajasthan, at the edge of a tiger reserve.', ['Bhangarh,', 'Rajasthan,', 'tiger'])]


# ---------- S3: 1573, the fort rises ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.polygon([(0, 900), (200, 640), (420, 760), (700, 560), (1080, 780), (1080, 1100), (0, 1100)], fill=HILL)
    d.rectangle([0, 1080, W, 1220], fill=(60, 50, 40))
    rows = int(9 * ease(ramp(t, 0.3, 2.8))) + (1 if t > 2.8 else 0)
    fort(d, 150, 930, 1080, 320, rows_shown=rows)
    yr = int(lerp(1500, 1573, ease(ramp(t, 0.2, 2.6))))
    shadow_text(d, (W / 2, 300), f'{yr}', fit_font(d, '1573', 900, 220), AMBER)
    shadow_text(d, (W / 2, 420), 'FOUNDED, BY MOST ACCOUNTS', F_LABEL, WHITE, ramp(t, 2.0, 2.3))
    shadow_text(d, (W / 2, 1150), 'FOR PRINCE MADHO SINGH', F_LABEL, CYAN, ramp(t, 3.0, 3.3))
    top_label(img, 'THE BEGINNING')
    return img

CAPS3 = [(0, 5.0, 'Most accounts say it was founded in 1573, for Prince Madho Singh.', ['1573,', 'Madho', 'Singh.'])]


# ---------- S4: the town plan (real ASI guide map) ----------
def s4(t):
    img = photo(P_PLAN, t, 5.0, zoom=(1.25, 1.45), pan=(0.22, 0.8, 0.55, 0.2), dim=0.9)
    d = ImageDraw.Draw(img, 'RGBA')
    items = [('5 GATES', AMBER), ('A BAZAAR', WHITE), ('HAVELIS', WHITE), ('A ROYAL PALACE', CYAN)]
    box(d, 230, 230 + 90 * len(items) + 40, ramp(t, 0.1, 0.4))
    for i, (s_, col) in enumerate(items):
        q = ramp(t, 0.3 + i * 0.8, 0.6 + i * 0.8)
        shadow_text(d, (W / 2 - (1 - ease(q)) * 200, 300 + i * 90), s_, F_MED, col, q)
    top_label(img, 'REAL PHOTO · ASI GUIDE MAP')
    return img

CAPS4 = [(0, 5.0, 'A walled town: five gates, a bazaar, havelis and a palace.', ['five', 'gates,', 'bazaar,', 'palace.'])]


# ---------- S5: legend one, the shadow ----------
def s5(t):
    k = ease(ramp(t, 0.6, 3.6))
    # sky darkens from evening to dusk
    sky = tuple(int(lerp(a_, b_, k)) for a_, b_ in zip((40, 50, 80), NIGHT))
    img = Image.new('RGB', (W, H), sky)
    d = ImageDraw.Draw(img, 'RGBA')
    sx, sy = lerp(260, 120, k), lerp(520, 880, k)
    arr = to_arr(img); glow(arr, sx, sy, 140, (255, 150, 70), 0.6 * (1 - 0.5 * k)); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([sx - 50, sy - 50, sx + 50, sy + 50], fill=(255, 180, 100))
    ground = 1000
    d.rectangle([0, ground, W, 1220], fill=(50, 44, 40))
    # the fort on the left, a small hut on the right
    fort(d, 120, 470, ground, 360, fill=(120, 92, 74))
    hx = 820
    d.rectangle([hx - 60, ground - 100, hx + 60, ground], fill=(110, 84, 60))
    d.polygon([(hx - 85, ground - 100), (hx, ground - 170), (hx + 85, ground - 100)], fill=(150, 120, 70))
    d.rectangle([hx - 16, ground - 60, hx + 16, ground], fill=(30, 22, 16))
    # the shadow stretches east as the sun sinks
    tip = lerp(500, 900, k)
    d.polygon([(470, ground), (470, ground + 4), (tip, ground + 60), (tip, ground + 10)], fill=(0, 0, 0, 170))
    d.rectangle([470, ground, tip, ground + 40], fill=(0, 0, 0, 120))
    touch = ramp(t, 3.6, 3.75)
    if touch > 0:
        d.rectangle([0, 0, W, H], fill=RED + (int(70 * touch * (0.6 + 0.4 * math.sin(t * 12))),))
    a = ramp(t, 0.1, 0.4)
    box(d, 220, 440, a)
    shadow_text(d, (W / 2, 280), 'THE LEGEND', F_LABEL, CYAN, a)
    shadow_text(d, (W / 2, 370), 'NO SHADOW ON MY HOME', fit_font(d, 'NO SHADOW ON MY HOME', 900, 90), WHITE, a)
    top_label(img, 'AS THE STORY GOES')
    return img

CAPS5 = [(0, 5.5, 'Legend says a holy man warned: let no shadow touch my home.', ['holy', 'man', 'shadow'])]


# ---------- S6: legend two, the curse ----------
def s6(t):
    img = Image.new('RGB', (W, H), NIGHT)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.7, ymax=900)
    d.polygon([(0, 640), (1080, 1060), (1080, 1220), (0, 1220)], fill=(48, 44, 46))
    # boulder rolls down the slope
    k = ease(ramp(t, 0.4, 2.6))
    bx = lerp(140, 860, k)
    by = 640 + (bx / 1080) * 420 - 80
    rot = k * 7
    d.ellipse([bx - 80, by - 80, bx + 80, by + 80], fill=(120, 110, 100))
    for j in range(3):
        ang = rot + j * 2.1
        d.line([bx, by, bx + 60 * math.cos(ang), by + 60 * math.sin(ang)], fill=(80, 72, 66), width=8)
    shadow_text(d, (W / 2, 300), "A SORCERER'S", fit_font(d, "A SORCERER'S", 940, 130), WHITE, ramp(t, 0.1, 0.4))
    shadow_text(d, (W / 2, 450), 'CURSE', fit_font(d, 'CURSE', 940, 170), RED, ramp(t, 0.5, 0.8))
    a = ramp(t, 3.0, 3.3)
    if a > 0:
        d.rounded_rectangle([160, 1110, 920, 1200], radius=24, fill=(0, 0, 0, int(180 * a)))
        shadow_text(d, (W / 2, 1155), 'LEGENDS · NOT HISTORY', F_LABEL, AMBER, a)
    top_label(img, 'A SECOND TALE')
    return img

CAPS6 = [(0, 5.0, "Another tale blames a sorcerer's curse. Both are legends.", ["sorcerer's", 'curse.', 'legends.'])]


# ---------- S7: what history records ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    y = 800
    x0, x1 = 120, 960
    d.line([x0, y, x0 + (x1 - x0) * ease(ramp(t, 0.0, 1.2)), y], fill=GREY + (220,), width=6)
    events = [(0.0, '1573', 'FOUNDED', WHITE, 0.3), (0.42, '1630', 'DECLINE BEGINS', AMBER, 1.4), (0.85, '1720', 'ANNEXED', CYAN, 2.8)]
    for fx, yr, lab, col, t0 in events:
        q = ramp(t, t0, t0 + 0.3)
        if q <= 0:
            continue
        x = x0 + 60 + fx * (x1 - x0 - 120)
        r = max(3, 18 * ease(q) + (4 * math.sin(t * 8) if col != WHITE else 0))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (255,))
        up = (events.index((fx, yr, lab, col, t0)) % 2 == 0)
        shadow_text(d, (x, y + (-90 if up else 90)), yr, F_MED, col, q)
        shadow_text(d, (x, y + (-160 if up else 160)), lab, F_SMALL, WHITE, q)
    shadow_text(d, (W / 2, 300), 'THE RECORDS', fit_font(d, 'THE RECORDS', 900, 140), WHITE)
    shadow_text(d, (W / 2, 410), 'A SLOW FADE, NOT ONE NIGHT', F_LABEL, GREY, ramp(t, 3.4, 3.7))
    top_label(img, 'WHAT HISTORY SAYS')
    return img

CAPS7 = [(0, 5.5, 'Records show a slow decline after 1630, then annexation in 1720.', ['slow', 'decline', '1630,', '1720.'])]


# ---------- S8: the famine of 1783 ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    arr = to_arr(img); glow(arr, 540, 560, 260, (255, 160, 70), 0.4 * (0.85 + 0.15 * math.sin(t * 3))); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.3, 3.0))
    ground = 900
    soil = tuple(int(lerp(a_, b_, k)) for a_, b_ in zip((80, 70, 50), (150, 110, 70)))
    d.rectangle([0, ground, W, 1220], fill=soil)
    # cracks spread across the dry field
    rng = np.random.default_rng(17)
    for c in range(int(26 * k)):
        x, y = rng.uniform(0, W), rng.uniform(ground + 20, 1200)
        pts = [(x, y)]
        for _ in range(4):
            x += rng.uniform(-60, 60); y += rng.uniform(-20, 30)
            pts.append((x, y))
        d.line(pts, fill=(70, 50, 34), width=4)
    # crops wilt (plants)
    for i in range(12):
        x = 60 + i * 88
        droop = k * 60
        col = tuple(int(lerp(a_, b_, k)) for a_, b_ in zip((90, 170, 80), (150, 130, 70)))
        d.line([x, ground, x, ground - 110 + droop * 0.4], fill=col, width=7)
        d.line([x, ground - 110 + droop * 0.4, x + 30, ground - 80 + droop], fill=col, width=6)
        d.line([x, ground - 70 + droop * 0.3, x - 28, ground - 40 + droop * 0.8], fill=col, width=6)
    yr = int(lerp(1720, 1783, ease(ramp(t, 0.0, 2.2))))
    shadow_text(d, (W / 2, 300), f'{yr}', fit_font(d, '1783', 900, 220), AMBER)
    shadow_text(d, (W / 2, 430), 'FAMINE', fit_font(d, 'FAMINE', 900, 110), RED, ramp(t, 2.0, 2.3))
    a = ramp(t, 3.4, 3.7)
    if a > 0:
        d.rounded_rectangle([140, 1110, 940, 1200], radius=24, fill=(0, 0, 0, int(180 * a)))
        shadow_text(d, (W / 2, 1155), 'UNINHABITED EVER SINCE', F_LABEL, WHITE, a)
    top_label(img, 'THE END OF A TOWN')
    return img

CAPS8 = [(0, 5.5, 'Then came the famine of 1783. Nobody has lived inside since.', ['famine', '1783.', 'Nobody'])]


# ---------- S9: why the sign? (real photo of the ruins) ----------
def s9(t):
    img = photo(P_TOWN, t, 6.0, zoom=(1.0, 1.2), pan=(0.5, 0.45, 0.45, 0.6), dim=0.75)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.1, 0.4)
    box(d, 230, 430, a)
    shadow_text(d, (W / 2, 290), 'NO ENTRY', fit_font(d, 'NO ENTRY', 900, 100), WHITE, a)
    shadow_text(d, (W / 2, 380), 'SUNSET → SUNRISE', F_MED, AMBER, a)
    items = [('UNLIT RUINS', 1.4), ('UNEVEN GROUND', 2.2), ('WILDLIFE NEARBY', 3.0)]
    for i, (s_, t0) in enumerate(items):
        q = ramp(t, t0, t0 + 0.3)
        if q <= 0:
            continue
        y = 640 + i * 120
        d.rounded_rectangle([200, y - 46, 880, y + 46], radius=22, fill=(0, 0, 0, int(170 * q)), outline=CYAN + (int(255 * q),), width=4)
        shadow_text(d, (W / 2 + (1 - ease(q)) * 200, y), s_, F_LABEL, CYAN, q)
    top_label(img, 'REAL PHOTO · BHANGARH RUINS')
    return img

CAPS9 = [(0, 6.0, "The sign? Officially, it's for safety: unlit ruins and wild animals.", ['safety:', 'unlit', 'wild', 'animals.'])]


# ---------- S10: loop back to the gate ----------
def s10(t):
    img = photo(P_GATE, t, 10.0, zoom=(1.3, 1.05), pan=(0.6, 0.56, 0.62, 0.62), dim=0.78 + 0.05 * math.sin(t * 1.5))
    d = ImageDraw.Draw(img, 'RGBA')
    a1 = ramp(t, 0.2, 0.5) * (1 - ramp(t, 3.2, 3.5))
    box(d, 240, 520, max(a1, ramp(t, 3.5, 3.8)))
    shadow_text(d, (W / 2, 340), 'CURSED?', fit_font(d, 'CURSED?', 940, 150), RED, a1)
    a2 = ramp(t, 3.5, 3.8)
    shadow_text(d, (W / 2, 330), 'OR JUST CLOSED', fit_font(d, 'OR JUST CLOSED', 940, 120), WHITE, a2)
    shadow_text(d, (W / 2, 450), 'FOR THE NIGHT?', F_MED, AMBER, a2)
    top_label(img, 'REAL PHOTO · BHANGARH FORT')
    return img

CAPS10 = [(0, 10.0, 'So is Bhangarh cursed, or just closed for the night?', ['Bhangarh', 'cursed,', 'night?'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 4.5, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 5.5, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 5.5, CAPS7),
    ('s08', s8, 5.5, CAPS8),
    ('s09', s9, 6.0, CAPS9),
    ('s10', s10, 9.0, CAPS10),
]

SPOKEN = {
    'This is Bhangarh, in Rajasthan, at the edge of a tiger reserve.': 'This is Bhaan-gar, in Rajasthan, at the edge of a tiger reserve.',
    'Most accounts say it was founded in 1573, for Prince Madho Singh.': 'Most accounts say it was founded in fifteen seventy-three, for Prince Maadho Singh.',
    'Records show a slow decline after 1630, then annexation in 1720.': 'Records show a slow decline after sixteen thirty, then annexation in seventeen twenty.',
    'Then came the famine of 1783. Nobody has lived inside since.': 'Then came the famine of seventeen eighty-three. Nobody has lived inside since.',
    'So is Bhangarh cursed, or just closed for the night?': 'So is Bhaan-gar cursed, or just closed for the night?',
}
OUTRO = 'Curse, or common sense? Tell me in the comments, and follow for a new mystery every day.'


def SFX(tr, G):
    tr.wind([(0, 0.45), (G('s02', 0), 0.3), (G('s03', 0), 0.35), (G('s05', 0), 0.55), (G('s06', 0), 0.5),
             (G('s07', 0), 0.25), (G('s08', 0), 0.5), (G('s09', 0), 0.4), (G('s10', 0), 0.5),
             (G('s10', 8.5), 0.3), (G('s10', 9.0), 0.0)])
    tr.rumble(G('s01', 0.0), G('s01', 4.5), 0.25)
    tr.boom(G('s01', 2.4), 0.45)
    tr.whoosh(G('s02', 0.0), G('s02', 3.4), 0.2, 200, 1500)
    tr.snaps(G('s03', 0.3), G('s03', 2.8), 30, 0.15)
    tr.boom(G('s03', 2.8), 0.3, 2.5)
    tr.whoosh(G('s04', 0.0), G('s04', 3.0), 0.12, 400, 1800)
    tr.boom(G('s05', 3.6), 0.45, 3.0)
    tr.rumble(G('s06', 0.4), G('s06', 2.6), 0.4)
    tr.boom(G('s06', 2.6), 0.5, 2.5)
    tr.whoosh(G('s07', 0.0), G('s07', 1.2), 0.12, 1200, 300)
    tr.snaps(G('s08', 0.3), G('s08', 3.0), 25, 0.12)
    tr.boom(G('s08', 2.0), 0.35)
    tr.whoosh(G('s09', 1.4), G('s09', 3.3), 0.1, 400, 1600)
    tr.rumble(G('s10', 0.0), G('s10', 9.0), 0.08)
