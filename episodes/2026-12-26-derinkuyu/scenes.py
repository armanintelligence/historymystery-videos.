"""Episode: Derinkuyu. Who carved a city 85 metres into the rock of Cappadocia?
Visuals: three real photos (a ventilation well looking down and a rolling stone door, both by Nevit Dilmen,
CC BY-SA 3.0, the door photo cropped so the visitors on the stairs are removed; an empty tunnel by
Bjørn Christian Tørrissen, CC BY-SA 3.0), plus a drawn broken basement wall, a map zoom to Cappadocia,
a depth cross-section, a room counter, an air-shaft diagram, a map of the
tunnel to Kaymakli and a "who dug it?" timeline.
See photos/2026-12-26-derinkuyu/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

TUFF = (150, 120, 92)
TUFF_D = (92, 72, 56)
ROOM = (28, 22, 20)
LAMP = (255, 190, 110)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-26-derinkuyu')
P_WELL = os.path.join(PH, 'd9831.jpg')
P_DOOR = os.path.join(PH, 'door.jpg')
P_TUN = os.path.join(PH, 'dmain.jpg')
DERIN = (34.735, 38.374)
KAYMA = (34.754, 38.461)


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
    d.rounded_rectangle([50, y0, W - 50, y1], radius=30, fill=(0, 0, 0, int(140 * a)))


# ---------- S1: hook (real photo, looking down a ventilation well) ----------
def s1(t):
    img = photo(P_WELL, t, 4.5, zoom=(1.15, 1.75), pan=(0.5, 0.68, 0.52, 0.72), dim=0.95)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.3:
        box(d, 480, 900)
        shadow_text(d, (W / 2, 600), 'A LOST CITY', fit_font(d, 'A LOST CITY', 960, 170), WHITE)
        shadow_text(d, (W / 2, 780), '85 M DOWN', fit_font(d, '85 M DOWN', 960, 170), AMBER)
    else:
        a = ramp(t, 2.3, 2.45)
        sc = 1 + 0.25 * (1 - ease(ramp(t, 2.3, 2.6)))
        box(d, 500, 880, a)
        shadow_text(d, (W / 2, 620), 'BEHIND A', fit_font(d, 'BEHIND A', 940, int(150 * sc)), WHITE, a)
        shadow_text(d, (W / 2, 770), 'WALL', fit_font(d, 'WALL', 940, int(170 * sc)), AMBER, a)
    top_label(img, 'UNEXPLAINED FILES #32')
    return img

CAPS1 = [(0, 4.5, 'In 1963, behind a basement wall, someone found a lost city.',
          ['1963,', 'wall,', 'city.'])]


# ---------- S2: the broken basement wall (drawn) ----------
def s2(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # basement wall of stone blocks
    k = ease(ramp(t, 0.6, 1.6))
    _jag = np.random.default_rng(21).uniform(0.86, 1.0, 36)
    hole = [(540 + 280 * math.cos(a) * _jag[i] * k,
             800 + 300 * math.sin(a) * _jag[i] * k) for i, a in enumerate(np.linspace(0, 2 * math.pi, 36, endpoint=False))]
    # what lies behind: a dark passage with a faint lamp-lit stair going down
    d.rectangle([0, 300, W, 1220], fill=(16, 13, 12))
    if k > 0.05:
        arr = to_arr(img); glow(arr, 560, 900, 260, LAMP, 0.55 * k); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
        for i in range(9):
            y = 820 + i * 34
            w_ = 220 - i * 18
            d.rectangle([560 - w_, y, 560 + w_, y + 18], fill=(120, 95, 70, int(220 * k)))
    # wall with a mask so the hole shows the passage
    wall = Image.new('RGB', (W, H), (0, 0, 0))
    wd = ImageDraw.Draw(wall)
    for row in range(14):
        y = 300 + row * 66
        off = 0 if row % 2 == 0 else 90
        for col in range(-1, 7):
            x = off + col * 180
            shade = 96 + ((row * 7 + col * 13) % 5) * 9
            wd.rectangle([x + 4, y + 4, x + 176, y + 62], fill=(shade, shade - 12, shade - 26))
    mask = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, 300, W, 1220], fill=255)
    if k > 0.02:
        md.polygon(hole, fill=0)
    img.paste(wall, (0, 0), mask)
    d = ImageDraw.Draw(img, 'RGBA')
    # flying rubble
    rng = np.random.default_rng(4)
    q = ramp(t, 0.6, 2.4)
    if 0 < q < 1:
        for j in range(26):
            ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(150, 520)
            x = 540 + math.cos(ang) * sp * q
            y = 760 + math.sin(ang) * sp * q + 700 * q * q
            r = rng.uniform(8, 22)
            d.rectangle([x - r, y - r, x + r, y + r], fill=(130, 115, 95, int(255 * (1 - q))))
    d.rectangle([0, 1220, W, H], fill=BG)
    a = ramp(t, 1.8, 2.1)
    shadow_text(d, (W / 2, 260), 'A SECRET PASSAGE', fit_font(d, 'A SECRET PASSAGE', 960, 120), WHITE, a)
    shadow_text(d, (W / 2, 1258), 'IT KEPT GOING DOWN', F_LABEL, AMBER, ramp(t, 3.0, 3.3))
    top_label(img, 'DERINKUYU, 1963')
    return img

CAPS2 = [(0, 5.0, 'A passage led down, and down, and down.', ['passage', 'down.'])]


# ---------- S3: map zoom to Derinkuyu ----------
def s3(t):
    k = ease(ramp(t, 0.0, 3.2))
    s = math.exp(lerp(math.log(14), math.log(900), k))
    lon0 = lerp(30.0, DERIN[0], ease(ramp(t, 0.0, 1.8)))
    lat0 = lerp(40.0, DERIN[1], ease(ramp(t, 0.0, 1.8)))
    cam = Cam(lon0, lat0, s)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*DERIN); x, y = float(x), float(y)
    rr = 16 + 6 * math.sin(t * 8)
    arr = to_arr(img); glow(arr, x, y, 50, AMBER, 0.6); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=AMBER + (240,))
    shadow_text(d, (W / 2, 300), 'TURKEY', fit_font(d, 'TURKEY', 960, 130), WHITE, ramp(t, 0.2, 0.5) * (1 - ramp(t, 2.0, 2.3)))
    a = ramp(t, 2.3, 2.6)
    shadow_text(d, (W / 2, 300), 'CAPPADOCIA', fit_font(d, 'CAPPADOCIA', 960, 130), WHITE, a)
    shadow_text(d, (x, y + 70), 'DERINKUYU', F_LABEL, AMBER, a)
    top_label(img, 'CENTRAL TURKEY')
    return img

CAPS3 = [(0, 4.5, 'This is Derinkuyu, in Cappadocia, Turkey.', ['Derinkuyu,', 'Cappadocia,'])]


# ---------- S5: depth cross-section ----------
SURF = 420
BOT = 1180
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, SURF, W, BOT + 20], fill=TUFF_D)
    for i in range(6):
        d.line([0, SURF + 140 * i + 20, W, SURF + 140 * i + 50], fill=(110, 88, 68), width=3)
    # little houses on the surface
    for hx in (120, 300, 760, 950):
        d.rectangle([hx - 45, SURF - 60, hx + 45, SURF], fill=(190, 170, 150))
        d.polygon([(hx - 55, SURF - 60), (hx + 55, SURF - 60), (hx, SURF - 95)], fill=(140, 90, 70))
    k = ease(ramp(t, 0.3, 3.6))
    reveal = SURF + (BOT - SURF) * k
    # levels of rooms
    for lv in range(18):
        y = SURF + 25 + lv * 41
        if y > reveal:
            break
        for j in range(4):
            x = 190 + ((lv * 137 + j * 211) % 560)
            w_ = 70 + (lv * 31 + j * 17) % 70
            d.rounded_rectangle([x, y, x + w_, y + 27], radius=10, fill=ROOM)
            if (lv + j) % 3 == 0:
                d.ellipse([x + w_ / 2 - 5, y + 10, x + w_ / 2 + 5, y + 20], fill=LAMP + (220,))
        d.line([170, y + 15, 860, y + 15], fill=ROOM + (180,), width=6)
    # stair shaft
    d.rectangle([150, SURF, 176, reveal], fill=ROOM)
    # depth ruler
    d.line([950, SURF, 950, BOT], fill=GREY + (200,), width=3)
    for m in range(0, 90, 10):
        yy = SURF + (BOT - SURF) * m / 85
        d.line([935, yy, 965, yy], fill=GREY + (200,), width=3)
    m = int(85 * k)
    yy = SURF + (BOT - SURF) * k
    d.polygon([(905, yy), (935, yy - 16), (935, yy + 16)], fill=AMBER)
    shadow_text(d, (W / 2, 262), f'{m} M DOWN', fit_font(d, '85 M DOWN', 900, 110), AMBER)
    a = ramp(t, 3.4, 3.7)
    if a > 0:
        d.rounded_rectangle([300, 640, 780, 820], radius=24, fill=(0, 0, 0, int(170 * a)))
        shadow_text(d, (W / 2, 705), 'UP TO 18', F_MED, WHITE, a)
        shadow_text(d, (W / 2, 770), 'LEVELS', F_LABEL, AMBER, a)
    top_label(img, 'CROSS-SECTION · NOT TO SCALE')
    return img

CAPS5 = [(0, 5.5, 'Carved into soft volcanic rock, it goes 85 metres deep.', ['volcanic', '85', 'metres'])]


# ---------- S6: 20,000 people (real photo of an empty tunnel, no figures drawn) ----------
def s6(t):
    img = photo(P_TUN, t, 5.0, zoom=(1.15, 1.5), pan=(0.5, 0.45, 0.55, 0.42), dim=0.85)
    d = ImageDraw.Draw(img, 'RGBA')
    n = int(lerp(0, 20000, ease(ramp(t, 0.2, 2.4))))
    box(d, 230, 560)
    shadow_text(d, (W / 2, 380), f'{n:,}', fit_font(d, '20,000', 960, 220), AMBER)
    shadow_text(d, (W / 2, 500), 'PEOPLE, PLUS LIVESTOCK', F_LABEL, WHITE, ramp(t, 1.0, 1.3))
    a = ramp(t, 2.8, 3.1)
    for i, s_ in enumerate(('ROOMS', 'PASSAGES', 'STAIRWAYS', 'AIR SHAFTS')):
        q = ramp(t, 2.8 + i * 0.35, 3.1 + i * 0.35)
        shadow_text(d, (W / 2, 700 + i * 70), s_, F_LABEL, CYAN, q)
    top_label(img, 'REAL PHOTO · INSIDE DERINKUYU')
    return img

CAPS6 = [(0, 5.0, 'It may have sheltered 20,000 people, and their livestock.', ['20,000', 'livestock.'])]


# ---------- S7: air shafts and wells ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, SURF, W, BOT + 20], fill=TUFF_D)
    shafts = [200, 390, 560, 730, 900]
    k = ease(ramp(t, 0.2, 2.0))
    for i, sx in enumerate(shafts):
        bot = SURF + (BOT - SURF) * (0.55 + 0.45 * ((i * 3) % 5) / 4)
        d.rectangle([sx - 16, SURF, sx + 16, SURF + (bot - SURF) * k], fill=ROOM)
        # air flowing down
        for j in range(4):
            q = ((t * 0.7 + j * 0.25 + i * 0.13) % 1.0)
            y = SURF - 60 + q * (bot - SURF + 60) * k
            d.polygon([(sx - 12, y - 18), (sx + 12, y - 18), (sx, y + 8)], fill=CYAN + (int(220 * (1 - q)),))
    # rooms branching off the shafts
    for lv in range(0, 18, 3):
        y = SURF + 35 + lv * 41
        d.line([100, y, 980, y], fill=ROOM + (int(255 * k),), width=12)
    # a well reaching water
    wa = ramp(t, 2.6, 3.0)
    d.rectangle([0, BOT - 30, W, BOT + 20], fill=(30, 80, 130, int(230 * wa)))
    for j in range(3):
        q = ((t * 1.3 + j * 0.33) % 1.0)
        d.arc([560 - 40 - 80 * q, BOT - 40, 560 + 40 + 80 * q, BOT - 10], 0, 180, fill=CYAN + (int(200 * (1 - q) * wa),), width=3)
    n = int(lerp(0, 50, ease(ramp(t, 0.2, 2.0))))
    shadow_text(d, (W / 2, 262), f'{n}+ AIR SHAFTS', fit_font(d, '50+ AIR SHAFTS', 960, 110), WHITE)
    shadow_text(d, (W / 2, BOT - 70), 'WELLS REACH WATER', F_LABEL, CYAN, wa)
    top_label(img, 'HOW IT BREATHED')
    return img

CAPS7 = [(0, 5.5, 'Over 50 shafts brought air down. Wells reached water.', ['50', 'air', 'water.'])]


# ---------- S8: rolling stone doors (real photo) ----------
def s8(t):
    img = photo(P_DOOR, t, 5.5, zoom=(1.0, 1.25), pan=(0.5, 0.45, 0.48, 0.5), dim=0.9)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.2, 0.5)
    box(d, 200, 470, a)
    shadow_text(d, (W / 2, 290), 'STONE DOORS', fit_font(d, 'STONE DOORS', 960, 130), WHITE, a)
    kg = int(lerp(0, 500, ease(ramp(t, 0.6, 2.2))))
    shadow_text(d, (W / 2, 410), f'UP TO {kg} KG', F_MED, AMBER, a)
    a2 = ramp(t, 3.0, 3.3)
    if a2 > 0:
        # curved arrow showing the door rolling shut
        d.arc([300, 560, 780, 1040], 200, 340, fill=AMBER + (int(240 * a2),), width=10)
        d.polygon([(740, 610), (790, 660), (720, 680)], fill=AMBER + (int(240 * a2),))
        box(d, 1080, 1200, a2)
        shadow_text(d, (W / 2, 1140), 'CLOSED ONLY FROM INSIDE', F_LABEL, WHITE, a2)
    top_label(img, 'REAL PHOTO · A ROLLING DOOR')
    return img

CAPS8 = [(0, 5.5, 'Rolling stone doors, up to 500 kilos, sealed it from inside.', ['500', 'inside.'])]


# ---------- S9: tunnel to Kaymakli ----------
def s9(t):
    cam = Cam(34.745, 38.418, lerp(5200, 6200, ease(ramp(t, 0, 5))), cy=VIS_CY + 130)
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 0, W, H], fill=(32, 36, 44))
    rng = np.random.default_rng(12)
    for j in range(140):
        x = rng.uniform(0, W); y = rng.uniform(260, 1200); r = rng.uniform(20, 70)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(40, 46, 54))
    x1, y1 = cam.xy(*DERIN); x2, y2 = cam.xy(*KAYMA)
    x1, y1, x2, y2 = float(x1), float(y1), float(x2), float(y2)
    k = ease(ramp(t, 0.6, 3.0))
    pts = []
    for i in range(41):
        q = i / 40 * k
        pts.append((lerp(x1, x2, q) + 40 * math.sin(q * 7), lerp(y1, y2, q)))
    if len(pts) > 1:
        d.line(pts, fill=AMBER + (230,), width=8)
        for p in pts[::4]:
            d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=WHITE)
    for (x, y), lab, al in (((x1, y1), 'DERINKUYU', 1.0), ((x2, y2), 'KAYMAKLI', ramp(t, 2.8, 3.1))):
        if al <= 0:
            continue
        arr = to_arr(img); glow(arr, x, y, 40, AMBER, 0.6 * al); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=AMBER + (int(255 * al),))
        shadow_text(d, (x + 150 if lab == 'KAYMAKLI' else x - 150, y), lab, F_LABEL, WHITE, al)
    km = lerp(0, 8, k)
    shadow_text(d, (W / 2, 290), f'~{km:.0f}–9 KM' if k > 0.99 else f'{km:.1f} KM', fit_font(d, '~8–9 KM', 960, 120), AMBER)
    shadow_text(d, (W / 2, 395), 'A TUNNEL TO ANOTHER CITY', F_LABEL, WHITE, ramp(t, 1.0, 1.3))
    shadow_text(d, (W / 2, 1180), 'SCHEMATIC ROUTE', F_SMALL, GREY)
    top_label(img, 'UNDER CAPPADOCIA')
    return img

CAPS9 = [(0, 5.0, 'A tunnel reportedly links it to another underground city.', ['tunnel', 'another'])]


# ---------- S10: who dug it? ----------
def s10(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    x0, x1, y = 100, 980, 820
    d.line([x0, y, x1, y], fill=GREY + (220,), width=4)
    pts = [(0.08, '?', 'OLDER?', (255, 90, 80)), (0.36, '~2,700', 'YEARS AGO', AMBER), (0.76, '780–1180', 'AD', CYAN), (0.95, '1963', 'FOUND', WHITE)]
    for i, (p, a1, a2, col) in enumerate(pts):
        q = ramp(t, 0.3 + i * 0.7, 0.6 + i * 0.7)
        if q <= 0:
            continue
        px = lerp(x0, x1, p)
        sc = 1 + 0.6 * (1 - ease(q))
        r = 16 * sc
        d.ellipse([px - r, y - r, px + r, y + r], fill=col + (int(255 * q),))
        shadow_text(d, (px, y - 70), a1, F_LABEL, col, q)
        shadow_text(d, (px, y + 60), a2, F_SMALL, WHITE, q)
    a = ramp(t, 0.6, 1.0)
    shadow_text(d, (lerp(x0, x1, 0.36), y + 120), 'FIRST CARVED?', F_SMALL, AMBER, a)
    shadow_text(d, (lerp(x0, x1, 0.76), y + 120), 'ENLARGED', F_SMALL, CYAN, ramp(t, 1.7, 2.0))
    shadow_text(d, (W / 2, 300), 'WHO DUG IT?', fit_font(d, 'WHO DUG IT?', 960, 160), WHITE)
    a3 = ramp(t, 3.4, 3.7)
    if a3 > 0:
        d.rounded_rectangle([170, 440, 910, 590], radius=24, outline=(255, 80, 70, int(255 * a3)), width=8)
        shadow_text(d, (W / 2, 515), 'STILL DEBATED', fit_font(d, 'STILL DEBATED', 680, 100), (255, 80, 70), a3)
    top_label(img, 'THE REAL MYSTERY')
    return img

CAPS10 = [(0, 6.5, 'Who dug it first? Maybe the Phrygians, 2,700 years ago. Nobody is sure.', ['first?', 'Phrygians,', 'sure.'])]


# ---------- S11: loop back to the well ----------
def s11(t):
    img = photo(P_WELL, t, 10.0, zoom=(1.75, 1.2), pan=(0.52, 0.72, 0.5, 0.66), dim=0.8 + 0.08 * math.sin(t * 1.5))
    d = ImageDraw.Draw(img, 'RGBA')
    a1 = ramp(t, 0.2, 0.5) * (1 - ramp(t, 3.4, 3.7))
    box(d, 240, 520, max(a1, ramp(t, 3.7, 4.0)))
    shadow_text(d, (W / 2, 330), 'WHO CARVED', fit_font(d, 'WHO CARVED', 940, 140), WHITE, a1)
    shadow_text(d, (W / 2, 450), 'A CITY THIS DEEP?', F_MED, AMBER, a1)
    a2 = ramp(t, 3.7, 4.0)
    shadow_text(d, (W / 2, 330), 'PHRYGIANS', fit_font(d, 'PHRYGIANS', 940, 140), WHITE, a2)
    shadow_text(d, (W / 2, 450), 'OR SOMEONE OLDER?', F_MED, AMBER, a2)
    top_label(img, 'REAL PHOTO · A DERINKUYU AIR SHAFT')
    return img

CAPS11 = [(0, 10.0, 'So who first carved a city this deep, and why?', ['first', 'deep,', 'why?'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 4.0, CAPS2),
    ('s03', s3, 4.5, CAPS3),
    ('s05', s5, 5.5, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 5.5, CAPS7),
    ('s08', s8, 5.5, CAPS8),
    ('s09', s9, 5.0, CAPS9),
    ('s10', s10, 5.5, CAPS10),
    ('s11', s11, 10.0, CAPS11),
]

SPOKEN = {
    'In 1963, behind a basement wall, someone found a lost city.': 'In nineteen sixty-three, behind a basement wall, someone found a lost city.',
    'This is Derinkuyu, in Cappadocia, Turkey.': 'This is Derinkuyu, in Cappadokia, Turkey.',
    'Carved into soft volcanic rock, it goes 85 metres deep.': 'Carved into soft volcanic rock, it goes eighty-five metres deep.',
    'It may have sheltered 20,000 people, and their livestock.': 'It may have sheltered twenty thousand people, and their livestock.',
    'Over 50 shafts brought air down. Wells reached water.': 'Over fifty shafts brought air down. Wells reached water.',
    'Rolling stone doors, up to 500 kilos, sealed it from inside.': 'Rolling stone doors, up to five hundred kilos, sealed it from inside.',
    'Who dug it first? Maybe the Phrygians, 2,700 years ago. Nobody is sure.': 'Who dug it first? Maybe the Frijians, twenty-seven hundred years ago. Nobody is sure.',
}
OUTRO = 'Frijians, or someone older? Tell me in the comments, and follow for a new mystery every day.'


def SFX(tr, G):
    tr.wind([(0, 0.4), (G('s02', 0), 0.2), (G('s03', 0), 0.3), (G('s05', 0), 0.35), (G('s07', 0), 0.5),
             (G('s08', 0), 0.3), (G('s10', 0), 0.25), (G('s11', 0), 0.45), (G('s11', 9.5), 0.3), (G('s11', 10.0), 0.0)])
    tr.rumble(G('s01', 0.0), G('s01', 4.5), 0.3)
    tr.boom(G('s01', 2.3), 0.4)
    tr.boom(G('s02', 0.6), 0.7, 2.5)
    tr.snaps(G('s02', 0.6), G('s02', 2.4), 40, 0.25)
    tr.whoosh(G('s03', 0.0), G('s03', 3.0), 0.2, 200, 1500)
    tr.whoosh(G('s05', 0.3), G('s05', 3.6), 0.15, 1800, 250)
    tr.rumble(G('s05', 0.3), G('s05', 3.6), 0.15)
    tr.gurgle(G('s07', 2.6), G('s07', 5.5), 0.15)
    tr.rumble(G('s08', 2.9), G('s08', 4.2), 0.35)
    tr.boom(G('s08', 4.1), 0.45, 2.0)
    tr.whoosh(G('s09', 0.6), G('s09', 3.0), 0.15, 300, 1600)
    tr.boom(G('s10', 3.4), 0.4)
    tr.gurgle(G('s11', 0.0), G('s11', 10.0), 0.08)
    tr.rumble(G('s11', 0.0), G('s11', 10.0), 0.1)
