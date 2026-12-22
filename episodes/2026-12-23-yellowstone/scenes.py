"""Episode: The Yellowstone supervolcano. What is the ground under the park really doing?
Visuals: two real photos (aerial Grand Prismatic Spring by Carsten Steger, CC BY-SA 4.0, cropped so the
boardwalk and visitors are removed; Porcelain Basin at Norris Geyser Basin by Acroterion, CC BY-SA 4.0),
plus a drawn map zoom to the caldera, eruption-size timeline, uplift diagram, "overdue?" timeline,
magma-chamber cross-section, seismic survey of the magma cap and an odds counter.
See photos/2026-12-23-yellowstone/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

MAGMA = (255, 95, 40)
CRUST = (52, 44, 40)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-23-yellowstone')
P_PRIS = os.path.join(PH, 'prismatic.jpg')
P_PORC = os.path.join(PH, 'porcelain.jpg')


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


def up_arrow(d, x, y, h, col, a=1.0, w=26):
    al = int(235 * a)
    d.line([x, y, x, y - h + 30], fill=col + (al,), width=8)
    d.polygon([(x - w, y - h + 34), (x + w, y - h + 34), (x, y - h - 6)], fill=col + (al,))


# ---------- S1: hook (real aerial photo of Grand Prismatic Spring) ----------
def s1(t):
    sh = 6 * math.sin(t * 31) * (1 - ramp(t, 0, 2.5))
    img = photo(P_PRIS, t, 4.5, zoom=(1.25, 1.55), pan=(0.47 + sh / 4000, 0.45, 0.5, 0.42), dim=0.9)
    d = ImageDraw.Draw(img, 'RGBA')
    for i, x in enumerate((170, 910)):
        up_arrow(d, x, 1080 - 30 * math.sin(t * 4 + i), 220, AMBER, 0.9)
    if t < 2.4:
        f = fit_font(d, 'A 30 KM', 960, 170)
        d.rounded_rectangle([40, 500, W - 40, 900], radius=30, fill=(0, 0, 0, 135))
        shadow_text(d, (W / 2, 615), 'A 30 KM', f, WHITE)
        shadow_text(d, (W / 2, 780), 'BULGE', fit_font(d, 'BULGE', 960, 170), AMBER)
    else:
        a = ramp(t, 2.4, 2.55)
        d.rounded_rectangle([60, 520, W - 60, 880], radius=30, fill=(0, 0, 0, int(135 * a)))
        shadow_text(d, (W / 2, 650), 'YELLOWSTONE', fit_font(d, 'YELLOWSTONE', 920, 150), WHITE, a)
        shadow_text(d, (W / 2, 800), 'SUPERVOLCANO', F_MED, AMBER, a)
    top_label(img, 'UNEXPLAINED FILES #29')
    return img

CAPS1 = [(0, 4.5, "In 2025, Yellowstone's supervolcano started to swell.", ['2025,', 'swell.'])]


# ---------- S2: map zoom to the caldera ----------
YC = (-110.45, 44.55)
def s2(t):
    k = ease(ramp(t, 0.0, 3.0))
    s = math.exp(lerp(math.log(9), math.log(820), k))
    lon0 = lerp(-98.0, YC[0], ease(ramp(t, 0.0, 1.6)))
    lat0 = lerp(40.0, YC[1], ease(ramp(t, 0.0, 1.6)))
    cam = Cam(lon0, lat0, s)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*YC)
    x, y = float(x), float(y)
    if s < 200:
        rr = 14 + 6 * math.sin(t * 8)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=AMBER + (230,))
        shadow_text(d, (W / 2, 300), 'WYOMING, USA', F_MED, WHITE, ramp(t, 0.2, 0.5))
    a = ramp(t, 2.6, 3.0)
    if a > 0:
        rx, ry = 42.5 * s / 111, 22.5 * s / 111
        arr = to_arr(img); glow(arr, x, y, rx * 0.9, MAGMA, 0.35 * a); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=AMBER + (int(255 * a),), width=7)
        shadow_text(d, (W / 2, 300), 'THE CALDERA', fit_font(d, 'THE CALDERA', 960, 130), WHITE, a)
        shadow_text(d, (W / 2, 420), '~85 × 45 KM', F_MED, AMBER, ramp(t, 3.2, 3.5))
        shadow_text(d, (x + 20, y + ry + 70), 'YELLOWSTONE LAKE', F_SMALL, CYAN, ramp(t, 3.6, 3.9))
    top_label(img, 'YELLOWSTONE NATIONAL PARK')
    return img

CAPS2 = [(0, 5.0, 'Beneath the park lies a crater 85 kilometres long.', ['85', 'kilometres'])]


# ---------- S3: three super-eruptions ----------
ERUPT = [('2.1 MILLION', 'YEARS AGO', 2450), ('1.3 MILLION', 'YEARS AGO', 280), ('640,000', 'YEARS AGO', 1000)]
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    base, maxh = 1080, 560
    for i, (a1, a2, vol) in enumerate(ERUPT):
        t0 = 0.3 + i * 1.6
        k = ease(ramp(t, t0, t0 + 1.1))
        if t < t0:
            continue
        x = 200 + i * 340
        h = maxh * vol / 2450 * k
        col = AMBER if i == 0 else (CYAN if i == 1 else (255, 120, 80))
        arr = to_arr(img); glow(arr, x, base - h, 70, col, 0.5 * k * (1 + 0.6 * math.exp(-(t - t0) * 3))); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
        d.rounded_rectangle([x - 95, base - h, x + 95, base], radius=14, fill=col + (220,))
        n = int(vol * k)
        if k > 0.05:
            shadow_text(d, (x, base - h - 60), f'{n:,} KM³', F_LABEL, WHITE)
        shadow_text(d, (x, base + 45), a1, F_SMALL, WHITE)
        shadow_text(d, (x, base + 85), a2, F_SMALL, GREY)
    d.line([60, base, W - 60, base], fill=GREY + (200,), width=3)
    shadow_text(d, (W / 2, 300), '3 SUPER-ERUPTIONS', fit_font(d, '3 SUPER-ERUPTIONS', 980, 120), WHITE)
    shadow_text(d, (W / 2, 400), 'ROCK AND ASH THROWN OUT', F_LABEL, AMBER)
    top_label(img, 'ITS PAST')
    return img

CAPS3 = [(0, 5.5, 'It has blown apart three times. The last, 640,000 years ago.', ['three', '640,000'])]


# ---------- S4: the bulge ----------
def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.4, 3.4))
    yb = 900
    # ground profile with a bulge (exaggerated)
    pts = []
    for i in range(121):
        x = i * W / 120
        u = (x - 540) / 300
        pts.append((x, yb - 120 * k * math.exp(-u * u)))
    poly = pts + [(W, 1200), (0, 1200)]
    d.polygon(poly, fill=(46, 56, 72))
    d.line(pts, fill=AMBER + (255,), width=6)
    d.line([(0, yb), (W, yb)], fill=GREY + (120,), width=2)
    # GPS stations on the surface
    for gx in (140, 330, 540, 750, 940):
        u = (gx - 540) / 300
        gy = yb - 120 * k * math.exp(-u * u)
        d.line([gx, gy, gx, gy - 50], fill=WHITE + (230,), width=4)
        d.polygon([(gx - 18, gy - 50), (gx + 18, gy - 50), (gx, gy - 74)], fill=CYAN + (235,))
    # magma pocket below, pulsing
    arr = to_arr(img); glow(arr, 540, 1120, 220, MAGMA, 0.35 + 0.1 * math.sin(t * 5)); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.3, 0.6)
    shadow_text(d, (W / 2, 290), '~30 KM WIDE', fit_font(d, '~30 KM WIDE', 960, 130), WHITE, a)
    cm = lerp(0, 2.5, k)
    shadow_text(d, (W / 2, 430), f'+{cm:.1f} CM', F_HUGE, AMBER, a)
    a2 = ramp(t, 3.0, 3.3)
    shadow_text(d, (W / 2, 560), 'JULY 2025 → EARLY 2026', F_LABEL, CYAN, a2)
    shadow_text(d, (W / 2, 1000), 'NORTH RIM, NEAR NORRIS · NOT TO SCALE', F_SMALL, GREY, a)
    top_label(img, 'GPS SAW IT RISE')
    return img

CAPS4 = [(0, 6.0, 'Near Norris, a bulge 30 kilometres wide rose about an inch, then paused in 2026.', ['30', 'inch,', 'paused'])]


# ---------- S5: Norris (real photo) ----------
def s5(t):
    img = photo(P_PORC, t, 5.0, zoom=(1.1, 1.35), pan=(0.3, 0.55, 0.42, 0.5), dim=0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.2, 0.5)
    shadow_text(d, (W / 2, 330), 'MAGMA MOVING?', fit_font(d, 'MAGMA MOVING?', 960, 130), WHITE, a)
    a2 = ramp(t, 2.0, 2.3)
    shadow_text(d, (W / 2, 450), '~15 KM DOWN', F_MED, AMBER, a2)
    for i in range(3):
        y = 1150 - ((t * 120 + i * 90) % 270)
        d.line([200 + i * 340, y + 60, 200 + i * 340, y], fill=AMBER + (int(200 * a2),), width=6)
    top_label(img, 'REAL PHOTO · NORRIS GEYSER BASIN')
    return img

CAPS5 = [(0, 4.5, 'Magma may be moving about 15 kilometres down.', ['Magma', '15'])]


# ---------- S6: overdue? ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    x0, x1, y = 120, 960, 880
    def X(ma):
        return lerp(x0, x1, (2.2 - ma) / 2.2)
    d.line([x0, y, x1, y], fill=GREY + (220,), width=4)
    k = ease(ramp(t, 0.2, 2.0))
    for ma, lab in ((2.1, '2.1M'), (1.3, '1.3M'), (0.64, '640K'), (0.0, 'NOW')):
        px = X(ma)
        if px > lerp(x0, x1, k) + 2:
            continue
        col = AMBER if ma > 0 else CYAN
        d.ellipse([px - 16, y - 16, px + 16, y + 16], fill=col)
        shadow_text(d, (px, y + 60), lab, F_SMALL, WHITE)
    for (a_, b_), lab in (((2.1, 1.3), '800K YRS'), ((1.3, 0.64), '660K YRS')):
        aa = ramp(t, 1.2, 1.6)
        xa, xb = X(a_), X(b_)
        d.arc([xa, y - 160, xb, y + 40], 200, 340, fill=CYAN + (int(220 * aa),), width=4)
        shadow_text(d, ((xa + xb) / 2, y - 175), lab, F_SMALL, CYAN, aa)
    shadow_text(d, (W / 2, 320), 'OVERDUE?', fit_font(d, 'OVERDUE?', 960, 170), WHITE)
    a2 = ramp(t, 2.2, 2.35)
    if a2 > 0:
        sc = 1 + 0.4 * (1 - a2)
        f = font('InterDisplay-Black.otf', int(150 * sc))
        d.rounded_rectangle([300, 440, 780, 620], radius=20, outline=(255, 80, 70, int(255 * a2)), width=10)
        shadow_text(d, (W / 2, 532), 'NO', f, (255, 80, 70), a2)
        shadow_text(d, (W / 2, 1060), 'VOLCANOES KEEP NO SCHEDULE · USGS', F_SMALL, AMBER, a2)
    top_label(img, 'THE BIG MYTH')
    return img

CAPS6 = [(0, 5.0, "Is it overdue? The US Geological Survey says no.", ['overdue?', 'no.'])]


# ---------- S7: mostly solid magma chamber ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 420, W, 1200], fill=CRUST)
    d.line([0, 420, W, 420], fill=(90, 120, 80), width=8)
    cx, cy, rx, ry = 540, 860, 430, 220
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(95, 60, 45), outline=(150, 90, 60), width=4)
    rng = np.random.default_rng(7)
    k = ease(ramp(t, 0.4, 2.4))
    for j in range(260):
        ang, rr = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(0, 1))
        x, y = cx + rx * 0.95 * rr * math.cos(ang), cy + ry * 0.95 * rr * math.sin(ang)
        r = rng.uniform(10, 22)
        molten = j % 9 == 0
        if molten:
            al = int(255 * k * (0.75 + 0.25 * math.sin(t * 6 + j)))
            d.ellipse([x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8], fill=MAGMA + (al,))
        else:
            d.polygon([(x - r, y), (x, y - r * 0.8), (x + r, y + r * 0.2), (x + r * 0.2, y + r)],
                      fill=(120, 110, 105, int(200 * k)))
    a = ramp(t, 0.3, 0.6)
    shadow_text(d, (W / 2, 280), '5–15% MOLTEN', fit_font(d, '5–15% MOLTEN', 960, 140), AMBER, a)
    a2 = ramp(t, 2.8, 3.1)
    shadow_text(d, (W / 2, 1150), 'THE REST: HOT, SOLID CRYSTALS', F_LABEL, WHITE, a2)
    shadow_text(d, (W / 2, 470), 'SURFACE', F_SMALL, GREY, a)
    top_label(img, 'INSIDE THE MAGMA CHAMBER')
    return img

CAPS7 = [(0, 5.0, 'Its magma chamber is only 5 to 15 percent molten.', ['15', 'molten.'])]


# ---------- S8: the gas-venting cap found in 2025 ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    ys, yc = 470, 900
    d.rectangle([0, ys, W, 1200], fill=CRUST)
    d.line([0, ys, W, ys], fill=(90, 120, 80), width=8)
    # small artificial quakes from a box at the surface
    sx = 300
    d.rectangle([sx - 60, ys - 70, sx + 60, ys - 10], fill=(150, 160, 175))
    d.rectangle([sx - 60, ys - 10, sx + 60, ys], fill=(90, 95, 105))
    for j in range(4):
        q = ((t * 0.9 + j * 0.25) % 1.0)
        r = 40 + q * 520
        d.arc([sx - r, ys - r, sx + r, ys + r], 0, 180, fill=CYAN + (int(200 * (1 - q)),), width=4)
    # the cap layer
    k = ramp(t, 1.0, 1.6)
    d.rectangle([0, yc - 30, W, yc + 30], fill=(170, 80, 40, int(220 * k)))
    d.rectangle([0, yc + 30, W, 1200], fill=(110, 55, 35, int(200 * k)))
    # gas bubbles rising and venting
    rng = np.random.default_rng(3)
    for j in range(26):
        x = rng.uniform(380, 1040)
        sp = rng.uniform(60, 120)
        y = yc - ((t * sp + rng.uniform(0, 400)) % (yc - ys))
        r = rng.uniform(5, 11)
        d.ellipse([x - r, y - r, x + r, y + r], outline=WHITE + (int(200 * k),), width=3)
    shadow_text(d, (W / 2, 250), '3.8 KM DOWN', fit_font(d, '3.8 KM DOWN', 960, 140), WHITE, ramp(t, 1.0, 1.3))
    shadow_text(d, (W / 2, 352), 'A GAS-VENTING CAP', F_MED, AMBER, ramp(t, 2.0, 2.3))
    shadow_text(d, (W / 2, yc), 'TOP OF THE MAGMA', F_SMALL, WHITE, k)
    shadow_text(d, (sx + 230, ys - 40), 'SEISMIC TRUCK', F_SMALL, CYAN, ramp(t, 0.2, 0.5))
    top_label(img, 'FOUND IN 2025')
    return img

CAPS8 = [(0, 6.0, 'In 2025, scientists found its top just 3.8 kilometres down, venting gas.', ['3.8', 'gas.'])]


# ---------- S9: the odds ----------
def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.5, ymax=1180)
    n = int(lerp(1000, 730000, ease(ramp(t, 0.2, 2.2))))
    shadow_text(d, (W / 2, 520), '1 IN', F_MED, WHITE)
    shadow_text(d, (W / 2, 650), f'{n:,}', fit_font(d, '730,000', 980, 220), AMBER)
    shadow_text(d, (W / 2, 780), 'CHANCE IN ANY YEAR', F_LABEL, WHITE)
    a = ramp(t, 2.8, 3.1)
    # a 1-km asteroid streaks in
    q = ramp(t, 2.6, 4.5)
    ax, ay = lerp(1150, 760, q), lerp(250, 330, q)
    if 0 < q < 1:
        d.line([ax, ay, ax + 260, ay - 60], fill=(255, 220, 170, 120), width=10)
        d.ellipse([ax - 16, ay - 16, ax + 16, ay + 16], fill=(200, 180, 160))
    shadow_text(d, (W / 2, 950), 'ABOUT THE SAME AS A 1-KM', F_LABEL, CYAN, a)
    shadow_text(d, (W / 2, 1000), 'ASTEROID HITTING EARTH', F_LABEL, CYAN, a)
    top_label(img, 'THE REAL ODDS · USGS')
    return img

CAPS9 = [(0, 5.0, 'Yearly odds of a super-eruption: about 1 in 730,000.', ['1', '730,000.'])]


# ---------- S10: loop back ----------
def s10(t):
    img = photo(P_PRIS, t, 10.0, zoom=(1.6, 1.15), pan=(0.5, 0.42, 0.5, 0.45), dim=0.75 + 0.1 * math.sin(t * 1.5))
    d = ImageDraw.Draw(img, 'RGBA')
    a1 = ramp(t, 0.2, 0.5) * (1 - ramp(t, 3.4, 3.7))
    d.rounded_rectangle([60, 240, W - 60, 500], radius=30, fill=(0, 0, 0, int(130 * max(a1, ramp(t, 3.7, 4.0)))))
    shadow_text(d, (W / 2, 330), 'WHY DID IT RISE?', fit_font(d, 'WHY DID IT RISE?', 940, 130), WHITE, a1)
    shadow_text(d, (W / 2, 440), 'THE 2025 BULGE', F_MED, AMBER, a1)
    a2 = ramp(t, 3.7, 4.0)
    shadow_text(d, (W / 2, 330), 'BREATHING', fit_font(d, 'BREATHING', 940, 130), WHITE, a2)
    shadow_text(d, (W / 2, 440), 'OR WAKING UP?', F_MED, AMBER, a2)
    top_label(img, 'REAL PHOTO · GRAND PRISMATIC SPRING')
    return img

CAPS10 = [(0, 10.0, 'So why did the ground above it start to rise?', ['ground', 'rise?'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 5.0, CAPS2),
    ('s03', s3, 5.5, CAPS3),
    ('s04', s4, 6.0, CAPS4),
    ('s05', s5, 4.5, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 5.0, CAPS7),
    ('s08', s8, 6.0, CAPS8),
    ('s09', s9, 5.0, CAPS9),
    ('s10', s10, 10.0, CAPS10),
]

OUTRO = 'Breathing, or waking up? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    "In 2025, Yellowstone's supervolcano started to swell.": "In twenty twenty-five, Yellowstone's supervolcano started to swell.",
    'Beneath the park lies a crater 85 kilometres long.': 'Beneath the park lies a crater eighty-five kilometres long.',
    'It has blown apart three times. The last, 640,000 years ago.': 'It has blown apart three times. The last, six hundred and forty thousand years ago.',
    'Near Norris, a bulge 30 kilometres wide rose about an inch, then paused in 2026.': 'Near Norris, a bulge thirty kilometres wide rose about an inch, then paused in twenty twenty-six.',
    'Magma may be moving about 15 kilometres down.': 'Magma may be moving about fifteen kilometres down.',
    'Its magma chamber is only 5 to 15 percent molten.': 'Its magma chamber is only five to fifteen percent molten.',
    'In 2025, scientists found its top just 3.8 kilometres down, venting gas.': 'In twenty twenty-five, scientists found its top just three point eight kilometres down, venting gas.',
    'Yearly odds of a super-eruption: about 1 in 730,000.': 'Yearly odds of a super-eruption? About one in seven hundred and thirty thousand.',
}


def SFX(tr, G):
    tr.wind([(0, 0.35), (G('s02', 0), 0.3), (G('s05', 0), 0.45), (G('s06', 0), 0.25), (G('s09', 0), 0.3),
             (G('s10', 0), 0.4), (G('s10', 9.5), 0.3), (G('s10', 10.0), 0.0)])
    tr.rumble(G('s01', 0.0), G('s01', 4.5), 0.3)
    tr.gurgle(G('s01', 0.0), G('s01', 4.5), 0.12)
    tr.boom(G('s01', 2.4), 0.45)
    tr.whoosh(G('s02', 0.0), G('s02', 3.0), 0.2, 200, 1500)
    tr.boom(G('s03', 0.3), 0.7)
    tr.boom(G('s03', 1.9), 0.35)
    tr.boom(G('s03', 3.5), 0.55)
    tr.rumble(G('s04', 0.4), G('s04', 3.4), 0.18)
    tr.gurgle(G('s05', 0.0), G('s05', 4.5), 0.2)
    tr.whoosh(G('s05', 1.8), G('s05', 2.6), 0.1, 400, 1800)
    tr.boom(G('s06', 2.2), 0.5)
    tr.rumble(G('s07', 0.0), G('s07', 5.0), 0.15)
    tr.rumble(G('s08', 0.0), G('s08', 6.0), 0.12)
    tr.gurgle(G('s08', 1.0), G('s08', 6.0), 0.12)
    tr.whoosh(G('s09', 2.6), G('s09', 4.5), 0.18, 1800, 300)
    tr.gurgle(G('s10', 0.0), G('s10', 10.0), 0.12)
    tr.rumble(G('s10', 0.0), G('s10', 10.0), 0.1)
