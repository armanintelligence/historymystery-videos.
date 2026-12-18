"""Episode: Atlantis. Plato wrote that it sank 'in a single day and night'. What did he actually write,
and what does the Atlantic seafloor say?
Visuals: a drawn ring city flooding in a night storm (labelled illustration), Plato's two dialogues as
drawn scrolls, a real-coastline map of Egypt to Athens, a NASA/ISS photo of the Strait of Gibraltar, a
top-down diagram of Plato's ring city, a 9,000-year timeline, NOAA's Atlantic seafloor relief map with the
Mid-Atlantic Ridge, a spreading-ridge cross-section, and an ISS photo of Thera's (Santorini's) caldera.
No people, animals or birds. No music.
Facts: Penn Museum Expedition (Hartmann), History.com (Atlantis; Top 6 theories), World History
Encyclopedia, EGU GMPV blog (Aug 2026), NOAA Ocean Exploration (mid-ocean ridge), Smithsonian Ocean."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 80, 70)
SEA = (14, 40, 66)
SEA2 = (20, 70, 100)
STONE = (150, 135, 110)
GRASS = (60, 92, 58)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-19-atlantis')
PHOTO_GIB = os.path.join(PH, 'gibraltar-iss.jpg')
PHOTO_FLOOR = os.path.join(PH, 'atlantic-floor.jpg')
PHOTO_THERA = os.path.join(PH, 'santorini-iss.jpg')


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


# ---------- drawn pieces ----------
def storm_sky(img, t, horizon=900):
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(0, horizon, 6):
        k = y / horizon
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(8, 30, k)), int(lerp(12, 40, k)), int(lerp(24, 62, k))))
    # heavy cloud bands
    for i in range(7):
        yy = 230 + i * 70 + 12 * math.sin(t * 0.8 + i)
        x0 = -200 + ((t * 40 + i * 190) % 400)
        d.ellipse([x0, yy - 50, x0 + 1500, yy + 50], fill=(30, 36, 52, 120))


def ring_island(d, cx, cy, scale, flood, t, oblique=0.38, a=255):
    """Plato's ring city: a central hill and temple, then alternating rings of water and land.
    oblique < 1 squashes it for a 3/4 view. flood (0..1) drowns it from the outside in."""
    rings = [(1.00, GRASS), (0.80, SEA2), (0.66, STONE), (0.52, SEA2), (0.40, STONE), (0.28, SEA2), (0.17, (170, 150, 120))]
    R = 440 * scale
    for r, col in rings:
        rx, ry = R * r, R * r * oblique
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col + (a,))
    # a canal cut to the sea
    d.polygon([(cx - 16 * scale, cy + R * 0.28 * oblique), (cx + 16 * scale, cy + R * 0.28 * oblique),
               (cx + 16 * scale, cy + R * oblique), (cx - 16 * scale, cy + R * oblique)], fill=SEA2 + (a,))
    # little temple on the central hill
    s = scale
    if oblique < 1:
        d.rectangle([cx - 60 * s, cy - 70 * s, cx + 60 * s, cy - 10 * s], fill=(205, 190, 160, a))
        d.polygon([(cx - 72 * s, cy - 70 * s), (cx, cy - 108 * s), (cx + 72 * s, cy - 70 * s)], fill=(225, 210, 175, a))
        for k in range(5):
            x = cx - 48 * s + k * 24 * s
            d.line([(x, cy - 68 * s), (x, cy - 12 * s)], fill=(140, 125, 100, a), width=max(2, int(5 * s)))
    # flood: sea creeps inward
    if flood > 0:
        rr = lerp(1.08, 0.0, flood)
        n = 90
        outer = [(cx + R * 1.5 * math.cos(2 * math.pi * i / n), cy + R * 1.5 * oblique * math.sin(2 * math.pi * i / n)) for i in range(n)]
        inner = [(cx + R * rr * (1 + 0.04 * math.sin(7 * i * 2 * math.pi / n + t * 4)) * math.cos(2 * math.pi * i / n),
                  cy + R * rr * oblique * (1 + 0.04 * math.sin(7 * i * 2 * math.pi / n + t * 4)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
        mask = Image.new('L', (W, H), 0)
        md = ImageDraw.Draw(mask)
        md.polygon(outer, fill=255)
        md.polygon(inner, fill=0)
        return mask, inner
    return None, None


def stormy_sinking(t, flood):
    img = Image.new('RGB', (W, H), BG)
    storm_sky(img, t, 900)
    d = ImageDraw.Draw(img, 'RGBA')
    # sea
    for y in range(820, 1300, 6):
        k = (y - 820) / 480
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(16, 8, k)), int(lerp(42, 22, k)), int(lerp(70, 40, k))))
    cx, cy = 540, 1000
    mask, inner = ring_island(d, cx, cy, 1.3, flood, t)
    if mask is not None:
        sea = Image.new('RGB', (W, H), (16, 46, 74))
        img.paste(sea, (0, 0), mask.point(lambda v: int(v * 0.92)))
        d = ImageDraw.Draw(img, 'RGBA')
        # foam on the advancing edge
        d.line(inner + [inner[0]], fill=(220, 235, 245, 200), width=6)
    # breaking waves at the horizon and around
    for i in range(14):
        x = (i * 90 + t * 160) % (W + 200) - 100
        y = 840 + 18 * math.sin(i * 1.7 + t * 2)
        d.arc([x - 70, y - 30, x + 70, y + 30], 180, 360, fill=(200, 220, 235, 180), width=5)
    # rain
    rng = np.random.default_rng(4)
    for _ in range(150):
        x0, sp, ph = rng.uniform(0, W + 200), rng.uniform(900, 1300), rng.uniform(0, 2)
        y = (ph * 700 + t * sp) % 1100 + 200
        d.line([(x0 - y * 0.12, y), (x0 - y * 0.12 - 14, y + 40)], fill=(170, 190, 215, 110), width=2)
    return img


def lightning(img, t, times, seed=1):
    d = ImageDraw.Draw(img, 'RGBA')
    for t0 in times:
        if t0 < t < t0 + 0.13:
            rng = np.random.default_rng(int(t0 * 10) + seed)
            x, y = rng.uniform(250, 830), 240
            pts = [(x, y)]
            for _ in range(9):
                x += rng.uniform(-45, 45); y += rng.uniform(40, 70)
                pts.append((x, y))
            d.line(pts, fill=(235, 235, 255), width=6)
            d.rectangle([0, 0, W, 1300], fill=(255, 255, 255, 45))


# ---------- S1: hook ----------
def s1(t):
    img = stormy_sinking(t, lerp(0.15, 0.55, ease(ramp(t, 0, 5.5))))
    lightning(img, t, (0.05, 1.7, 3.3, 4.6))
    d = ImageDraw.Draw(img, 'RGBA')
    label_box(d, 230, 520, 160)
    if t < 2.9:
        f = fit_font(d, 'SANK IN ONE DAY', 940, 160)
        shadow_text(d, (W / 2, 340), 'SANK IN ONE DAY', f, WHITE)
        shadow_text(d, (W / 2, 460), 'ATLANTIS · AS PLATO TOLD IT', F_LABEL, AMBER)
    else:
        f0 = fit_font(d, 'OR NEVER EXISTED?', 900, 150)
        sc2 = 1 + 0.15 * (1 - ease(ramp(t, 2.9, 3.2)))
        shadow_text(d, (W / 2, 340), 'OR NEVER EXISTED?', font('InterDisplay-Black.otf', int(f0.size * sc2 / 1.15)), CYAN)
        shadow_text(d, (W / 2, 460), 'WHAT THE SEAFLOOR SAYS', F_LABEL, AMBER)
    d.text((W / 2, 1250), 'ILLUSTRATION', font=F_SMALL, fill=(255, 255, 255, 150), anchor='mm')
    top_label(img, 'UNEXPLAINED FILES #25')
    return img

CAPS1 = [(0, 2.9, 'Plato wrote that Atlantis sank in a single day and night.', ['Atlantis', 'single', 'day']),
         (2.9, 5.5, 'But was it ever real?', ['ever', 'real?'])]


# ---------- S2: one source ----------
PARCH = (226, 206, 160)
INK = (70, 50, 30)


def scroll(d, cx, cy, w, h, rot, title, a=255):
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    c, s = math.cos(rot), math.sin(rot)
    P = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]
    d.polygon(P, fill=PARCH + (a,), outline=(150, 120, 80, a))
    for sy in (-h / 2, h / 2):  # rollers
        p0 = (cx + (-w / 2 - 20) * c - sy * s, cy + (-w / 2 - 20) * s + sy * c)
        p1 = (cx + (w / 2 + 20) * c - sy * s, cy + (w / 2 + 20) * s + sy * c)
        d.line([p0, p1], fill=(120, 85, 50, a), width=26)
    yy = -h / 2 + 80
    d.text((cx - yy * s, cy + yy * c), title, font=font('InterDisplay-Black.otf', 58), fill=INK + (a,), anchor='mm')
    for i in range(6):
        yy = -h / 2 + 160 + i * (h - 220) / 6
        x0, x1 = -w / 2 + 40, w / 2 - 40 - (i * 37 % 90)
        d.line([(cx + x0 * c - yy * s, cy + x0 * s + yy * c), (cx + x1 * c - yy * s, cy + x1 * s + yy * c)], fill=INK + (int(a * 0.5),), width=4)


def s2(t):
    img = Image.new('RGB', (W, H), BG)
    arr = to_arr(img)
    glow(arr, 540, 850, 430, (80, 60, 30), 0.6)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for i, (title, x, rot) in enumerate((('TIMAEUS', 305, -0.06), ('CRITIAS', 775, 0.05))):
        k = ease(ramp(t, 0.2 + i * 0.45, 0.7 + i * 0.45))
        if k > 0:
            scroll(d, x, lerp(1100, 850, k), 400, 520, rot * k, title, int(255 * k))
    label_box(d, 220, 470, 150)
    if t < 3.0:
        headline(d, t, 'ONLY ONE SOURCE', 'PLATO · ABOUT 360 BC', 0.0, 140, y=310)
    else:
        headline(d, t, 'NO EARLIER RECORD', 'NO TEXT BEFORE PLATO MENTIONS IT', 3.0, 130, CYAN, y=310, big_col=CYAN)
    d.text((W / 2, 1180), "PLATO'S TWO DIALOGUES · ILLUSTRATION", font=F_SMALL, fill=GREY, anchor='mm')
    top_label(img, 'THE SOURCE')
    return img

CAPS2 = [(0, 4.0, 'The only source is Plato, around 360 BC.', ['only', 'Plato,', '360'])]


# ---------- S3: Egypt to Athens ----------
SAIS = (30.77, 30.97)
ATHENS = (23.73, 37.98)


def s3(t):
    img = Image.new('RGB', (W, H), BG)
    z = lerp(70, 78, ease(t / 5.5))
    cam = Cam(27.2, 34.4, z, cy=800)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    sx, sy = cam.xy(*SAIS)
    ax, ay = cam.xy(*ATHENS)
    q = ease(ramp(t, 0.6, 2.6))
    # arc from Sais to Athens
    pts = []
    for i in range(41):
        k = i / 40 * q
        x = lerp(sx, ax, k)
        y = lerp(sy, ay, k) - 140 * math.sin(math.pi * k)
        pts.append((x, y))
    if len(pts) > 1:
        d.line(pts, fill=AMBER, width=8)
        ex, ey = pts[-1]
        d.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=AMBER)
    for (x, y, lab, ta) in ((sx, sy, 'SAIS, EGYPT', 0.2), (ax, ay, 'ATHENS', 2.4)):
        a = ramp(t, ta, ta + 0.3)
        if a > 0:
            r = 16 + 4 * math.sin(t * 6)
            d.ellipse([x - r, y - r, x + r, y + r], outline=CYAN + (int(255 * a),), width=5)
            d.text((x, y + 48), lab, font=F_MED, fill=WHITE + (int(255 * a),), anchor='mm')
    # the chain of tellers
    chain = ['PRIESTS', 'SOLON', 'CRITIAS', 'PLATO']
    for i, w_ in enumerate(chain):
        a = ramp(t, 2.8 + i * 0.5, 3.1 + i * 0.5)
        if a > 0:
            x = 170 + i * 250
            d.rounded_rectangle([x - 110, 1150, x + 110, 1215], radius=18, fill=(0, 0, 0, int(170 * a)))
            d.text((x, 1183), w_, font=F_LABEL, fill=(AMBER if w_ == 'PLATO' else WHITE) + (int(255 * a),), anchor='mm')
            if i:
                d.text((x - 125, 1183), '›', font=F_MED, fill=GREY + (int(255 * a),), anchor='mm')
    label_box(d, 220, 470, 150)
    headline(d, t, 'A STORY FROM EGYPT', 'TOLD TO SOLON, PASSED DOWN TO PLATO', 0.0, 130, y=310)
    top_label(img, 'THE STORY')
    return img

CAPS3 = [(0, 4.5, 'He said Solon heard it from priests in Egypt.', ['Solon', 'Egypt.'])]


# ---------- S4: Pillars of Hercules (real photo) ----------
S4_ARGS = dict(zoom=(1.05, 1.35), pan=(0.5, 0.5, 0.48, 0.48), top=200, bottom=1300)


def s4(t):
    img = photo(PHOTO_GIB, t, 6.5, dim=0.9, **S4_ARGS)
    d = ImageDraw.Draw(img, 'RGBA')
    for (px, py, lab) in ((330, 235, 'SPAIN'), (380, 540, 'AFRICA')):
        x, y, _ = photo_xy(PHOTO_GIB, t, 6.5, S4_ARGS['zoom'], S4_ARGS['pan'], 200, 1300, px, py)
        d.text((x, y), lab, font=F_MED, fill=WHITE + (220,), anchor='mm')
    a = ramp(t, 0.8, 1.1)
    # arrow pointing west, out to the Atlantic
    x, y, _ = photo_xy(PHOTO_GIB, t, 6.5, S4_ARGS['zoom'], S4_ARGS['pan'], 200, 1300, 470, 340)
    L = 260 * ease(ramp(t, 0.8, 1.6))
    if L > 5:
        d.line([(x, y), (x - L, y)], fill=AMBER + (int(255 * a),), width=10)
        d.polygon([(x - L - 34, y), (x - L + 6, y - 24), (x - L + 6, y + 24)], fill=AMBER + (int(255 * a),))
        d.text((x - L / 2, y - 44), 'ATLANTIC', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='mm')
    label_box(d, 240, 500, 150)
    if t < 3.2:
        headline(d, t, 'PILLARS OF HERCULES', 'TODAY: THE STRAIT OF GIBRALTAR', 0.0, 130, y=330)
    else:
        headline(d, t, 'LIBYA + ASIA', "PLATO: ATLANTIS WAS BIGGER THAN BOTH", 3.2, 160, CYAN, y=330, big_col=CYAN)
    top_label(img, 'REAL PHOTO · NASA / ISS')
    return img

CAPS4 = [(0, 5.5, 'Beyond the Strait of Gibraltar, it was bigger than Libya and Asia.', ['Gibraltar,', 'Libya', 'Asia.'])]


# ---------- S5: the ring city (diagram) ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 520, W, 1300], fill=(10, 30, 52))
    cx, cy = 540, 880
    rings = [(330, GRASS, None), (270, SEA2, 'WATER'), (220, STONE, 'LAND'), (170, SEA2, 'WATER'), (125, STONE, 'LAND'), (85, SEA2, 'WATER'), (50, (190, 165, 125), 'HILL')]
    rot = 0.05 * t
    for i, (r, col, lab) in enumerate(rings):
        a = ramp(t, 0.15 + i * 0.35, 0.45 + i * 0.35)
        if a <= 0:
            continue
        rr = r * (0.85 + 0.15 * ease(a))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (int(255 * a),))
    # canal to the sea
    if t > 2.6:
        a = ramp(t, 2.6, 2.9)
        d.rectangle([cx - 14, cy + 50, cx + 14, cy + 340], fill=SEA2 + (int(255 * a),))
    nw = sum(1 for r, c, l in rings if l == 'WATER' and t > 0.15 + rings.index((r, c, l)) * 0.35)
    nl = sum(1 for r, c, l in rings if l == 'LAND' and t > 0.15 + rings.index((r, c, l)) * 0.35)
    if t > 3.2:
        a = ramp(t, 3.2, 3.5)
        d.text((W / 2, 1235), f'{nw} RINGS OF WATER · {nl} OF LAND', font=font('InterDisplay-Bold.otf', 52), fill=CYAN + (int(255 * a),), anchor='mm')
    label_box(d, 220, 470, 150)
    headline(d, t, 'THE RING CITY', "PLATO'S CAPITAL, AS HE DESCRIBED IT", 0.0, 150, y=310)
    d.text((W / 2, 505), 'DIAGRAM FROM PLATO\'S TEXT', font=F_SMALL, fill=GREY, anchor='mm')
    top_label(img, 'THE CAPITAL')
    return img

CAPS5 = [(0, 4.0, 'Its capital: rings of land and water.', ['rings', 'land', 'water.'])]


# ---------- S6: 9,000 years (timeline) ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    y = 860
    xA, xP, xN = 110, 830, 970
    q = ease(ramp(t, 0.3, 3.0))
    d.line([(xA, y), (xN, y)], fill=(70, 80, 100), width=10)
    d.line([(xP - (xP - xA) * q, y), (xP, y)], fill=AMBER, width=12)
    for x, lab, sub, col, ta in ((xP, 'PLATO', '~360 BC', WHITE, 0.0), (xN, 'TODAY', '', GREY, 0.0), (xA, 'ATLANTIS?', '9,000+ YRS EARLIER', RED, 2.8)):
        a = ramp(t, ta, ta + 0.3)
        if a <= 0:
            continue
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=col + (int(255 * a),))
        d.text((x if x > 200 else x + 120, y - 70), lab, font=F_LABEL, fill=col + (int(255 * a),), anchor='mm')
        if sub:
            d.text((x if x > 200 else x + 170, y + 66), sub, font=F_SMALL, fill=col + (int(255 * a),), anchor='mm')
    n = int(9000 * q / 100) * 100
    f = font('InterDisplay-Black.otf', 190)
    shadow_text(d, (W / 2, 640), f'{n:,}', f, AMBER)
    d.text((W / 2, 760), 'YEARS', font=F_MED, fill=WHITE, anchor='mm')
    if t > 3.4:
        a = ramp(t, 3.4, 3.7)
        shadow_text(d, (W / 2, 1060), 'OVER 11,000 YEARS AGO', font('InterDisplay-Black.otf', 80), CYAN, a)
    label_box(d, 220, 470, 150)
    headline(d, t, 'DEEP TIME', "BEFORE PLATO'S OWN DAY", 0.0, 150, y=310)
    top_label(img, 'THE DATE')
    return img

CAPS6 = [(0, 4.5, 'He set it over 9,000 years before his time.', ['9,000', 'years'])]


# ---------- S7: the Atlantic floor (real NOAA relief map) ----------
# photo is 1920x2400; ridge runs down the middle of the North Atlantic
# ridge traced from its known course (lat/lon) onto this map: ~17 px per degree of longitude, ~14 per degree of latitude,
# checked against Gibraltar, the Canaries, Cape Verde and Iceland
RIDGE = [(962, 329), (945, 441), (979, 539), (945, 637), (840, 679), (741, 749), (690, 819), (682, 889), (775, 1029)]
GIB = (1358, 667)
S7_ARGS = dict(zoom=(1.6, 2.0), pan=(0.5, 0.3, 0.52, 0.33), top=200, bottom=1300)


def s7(t):
    img = photo(PHOTO_FLOOR, t, 6.0, dim=0.85, **S7_ARGS)
    d = ImageDraw.Draw(img, 'RGBA')
    q = ease(ramp(t, 1.2, 3.0))
    pts = [photo_xy(PHOTO_FLOOR, t, 6.0, S7_ARGS['zoom'], S7_ARGS['pan'], 200, 1300, px, py)[:2] for px, py in RIDGE]
    seg = []
    total = len(pts) - 1
    for i in range(total):
        k = min(max(q * total - i, 0), 1)
        if k <= 0:
            break
        x0, y0 = pts[i]; x1, y1 = pts[i + 1]
        seg.append(((x0, y0), (lerp(x0, x1, k), lerp(y0, y1, k))))
    for p0, p1 in seg:
        d.line([p0, p1], fill=AMBER, width=8)
    if q > 0.6:
        a = ramp(q, 0.6, 1.0)
        x, y = pts[3]
        d.text((x + 30, y), 'MID-ATLANTIC RIDGE', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='lm')
    gx, gy, _ = photo_xy(PHOTO_FLOOR, t, 6.0, S7_ARGS['zoom'], S7_ARGS['pan'], 200, 1300, *GIB)
    r = 26 + 4 * math.sin(t * 6)
    d.ellipse([gx - r, gy - r, gx + r, gy + r], outline=WHITE, width=5)
    d.text((gx, gy + 54), 'GIBRALTAR', font=F_SMALL, fill=WHITE, anchor='mm')
    label_box(d, 240, 500, 160)
    if t < 2.6:
        headline(d, t, 'THE OCEAN FLOOR', 'MAPPED BY SHIPS AND SATELLITES', 0.0, 140, y=330)
    else:
        headline(d, t, 'NO SUNKEN CONTINENT', 'NOTHING CONTINENT-SIZED OFF GIBRALTAR', 2.6, 130, RED, y=330, big_col=RED)
    top_label(img, 'REAL MAP · NOAA SEAFLOOR RELIEF')
    return img

CAPS7 = [(0, 6.0, 'But maps of the Atlantic floor show no sunken continent there.', ['Atlantic', 'no', 'continent'])]


# ---------- S8: spreading ridge (cross-section) ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # water
    d.rectangle([0, 520, W, 1060], fill=(12, 38, 66))
    # crust profile: ridge in the middle
    def crust_y(x):
        return 900 - 150 * math.exp(-((x - 540) / 170) ** 2)
    top = [(x, crust_y(x)) for x in range(0, W + 1, 20)]
    d.polygon(top + [(W, 1060), (0, 1060)], fill=(60, 52, 58))
    d.rectangle([0, 1060, W, 1300], fill=(120, 50, 25))
    # magma rising in the middle
    arr = to_arr(img)
    for i in range(6):
        yy = 1220 - ((t * 120 + i * 70) % 420)
        glow(arr, 540 + 10 * math.sin(t * 3 + i), yy, 40, (255, 110, 30), 0.7)
    glow(arr, 540, 760, 60, (255, 150, 60), 0.5 + 0.2 * math.sin(t * 5))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    # stripes of new seafloor moving apart
    shift = (t * 40) % 80
    for k in range(-6, 7):
        for side in (-1, 1):
            x = 540 + side * (40 + abs(k) * 80 + shift)
            if 0 < x < W:
                d.line([(x, crust_y(x) + 10), (x, 1050)], fill=(90, 80, 88), width=3)
    # arrows
    for side in (-1, 1):
        x0 = 540 + side * 200
        x1 = 540 + side * (330 + 20 * math.sin(t * 3))
        d.line([(x0, 1000), (x1, 1000)], fill=CYAN, width=10)
        d.polygon([(x1 + side * 30, 1000), (x1 - side * 4, 980), (x1 - side * 4, 1020)], fill=CYAN)
    d.text((540, 660), 'NEW VOLCANIC SEAFLOOR', font=F_LABEL, fill=AMBER, anchor='mm')
    d.text((W / 2, 1150), 'MAGMA RISES FROM BELOW', font=F_SMALL, fill=WHITE, anchor='mm')
    label_box(d, 220, 470, 150)
    if t < 2.6:
        headline(d, t, 'A VOLCANIC SEAM', 'DOWN THE MIDDLE OF THE ATLANTIC', 0.0, 140, y=310)
    else:
        headline(d, t, '2–5 CM A YEAR', 'THE ATLANTIC IS SLOWLY WIDENING', 2.6, 160, CYAN, y=310, big_col=CYAN)
    d.text((W / 2, 505), 'DIAGRAM · NOT TO SCALE', font=F_SMALL, fill=GREY, anchor='mm')
    top_label(img, 'THE GEOLOGY')
    return img

CAPS8 = [(0, 4.5, 'Instead, a volcanic ridge is making new seafloor.', ['volcanic', 'new', 'seafloor.'])]


# ---------- S9: Thera (real photo) ----------
S9_ARGS = dict(zoom=(1.05, 1.4), pan=(0.45, 0.5, 0.38, 0.55), top=200, bottom=1300)


def s9(t):
    img = photo(PHOTO_THERA, t, 6.5, dim=0.9, **S9_ARGS)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.6, 0.9)
    x, y, zs = photo_xy(PHOTO_THERA, t, 6.5, S9_ARGS['zoom'], S9_ARGS['pan'], 200, 1300, 560, 330)
    d.line([(x - 120, y + 130), (x - 12, y + 12)], fill=AMBER + (int(255 * a),), width=8)
    d.text((x - 150, y + 170), 'CALDERA CLIFFS', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='mm')
    label_box(d, 240, 500, 160)
    if t < 3.2:
        headline(d, t, 'THERA · ~1600 BC', 'A HUGE ERUPTION IN THE AEGEAN SEA', 0.0, 140, y=330)
    else:
        headline(d, t, 'A REAL MEMORY?', 'ITS TSUNAMI MAY HAVE HURT MINOAN CRETE', 3.2, 150, CYAN, y=330, big_col=CYAN)
    top_label(img, 'REAL PHOTO · SANTORINI FROM THE ISS')
    return img

CAPS9 = [(0, 6.5, "Some link it to Thera's eruption, around 1600 BC, which may have hit Minoan Crete.", ["Thera's", '1600', 'Minoan'])]


# ---------- S10: parable, loop, end ----------
T_PAR, T_END = 4.5, 9.5


def s10(t):
    if t < T_PAR:
        img = Image.new('RGB', (W, H), BG)
        arr = to_arr(img)
        glow(arr, 540, 880, 420, (60, 50, 30), 0.6)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        d.rectangle([0, 980, W, 1300], fill=(10, 30, 52))
        ring_island(d, 540, 1000, 0.9, 0, t)
        # tipping scale: pride outweighs
        k = ease(ramp(t, 0.8, 2.0))
        ang = 0.22 * k
        cx, cy = 540, 650
        d.line([(cx, cy), (cx, cy + 220)], fill=STONE, width=10)
        L = 300
        x0, y0 = cx - L * math.cos(ang), cy - L * math.sin(ang)
        x1, y1 = cx + L * math.cos(ang), cy + L * math.sin(ang)
        d.line([(x0, y0), (x1, y1)], fill=STONE, width=10)
        for (x, y, lab, col) in ((x0, y0, 'VIRTUE', CYAN), (x1, y1, 'PRIDE', RED)):
            d.line([(x, y), (x, y + 70)], fill=STONE, width=4)
            d.chord([x - 80, y + 40, x + 80, y + 120], 0, 180, fill=col)
            d.text((x, y + 150), lab, font=F_LABEL, fill=col, anchor='mm')
        label_box(d, 220, 470, 150)
        headline(d, t, 'A MORAL TALE?', 'MOST HISTORIANS THINK PLATO INVENTED IT', 0.0, 150, y=310)
        top_label(img, 'THE VERDICT')
        return img
    tt = t - T_PAR
    img = stormy_sinking(t, lerp(0.15, 0.7, ease(ramp(tt, 0, 4))))
    lightning(img, t, (T_PAR + 0.1, T_PAR + 2.2), seed=5)
    d = ImageDraw.Draw(img, 'RGBA')
    end_a = 1 - ramp(t, T_END, T_END + 0.3)
    label_box(d, 230, 520, int(160 * end_a))
    shadow_text(d, (W / 2, 340), 'REAL PLACE', fit_font(d, 'REAL PLACE', 940, 150), WHITE, end_a)
    shadow_text(d, (W / 2, 460), "OR PLATO'S STORY?", font('InterDisplay-Black.otf', 80), AMBER, end_a * ramp(tt, 0.4, 0.7))
    top_label(img, 'ATLANTIS', end_a)
    a2 = ramp(t, T_END + 0.3, T_END + 0.7)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, T_PAR, 'Most historians say Plato invented it, as a lesson about pride.', ['invented', 'pride.']),
          (T_PAR, T_END, 'So did Atlantis really sink in a single day?', ['Atlantis', 'single', 'day?'])]


SCENES = [
    ('s01', s1, 5.5, CAPS1),
    ('s02', s2, 5.5, CAPS2),
    ('s03', s3, 5.5, CAPS3),
    ('s04', s4, 6.5, CAPS4),
    ('s05', s5, 5.5, CAPS5),
    ('s06', s6, 5.5, CAPS6),
    ('s07', s7, 6.0, CAPS7),
    ('s08', s8, 6.0, CAPS8),
    ('s09', s9, 6.5, CAPS9),
    ('s10', s10, 12.0, CAPS10),
]

OUTRO = "Real place, or Plato's invention? Comment below, and follow for a new mystery every day."

SPOKEN = {
    'The only source is Plato, around 360 BC.': 'The only source is Plato, around three hundred and sixty BC.',
    'He set it over 9,000 years before his time.': 'He set it over nine thousand years before his time.',
    "Some link it to Thera's eruption, around 1600 BC, which may have hit Minoan Crete.": "Some link it to Thera's eruption, around sixteen hundred BC, which may have hit Minoan Crete.",
}


def SFX(tr, G):
    tr.wind([(0, 0.45), (G('s02', 0), 0.2), (G('s03', 0), 0.2), (G('s04', 0), 0.25), (G('s05', 0), 0.15), (G('s06', 0), 0.15),
             (G('s07', 0), 0.2), (G('s08', 0), 0.2), (G('s09', 0), 0.3), (G('s10', 0), 0.2), (G('s10', 4.5), 0.45), (G('s10', 11.5), 0.15), (G('s10', 12.0), 0.0)])
    tr.boom(G('s01', 0.0), 0.9, 3.5)
    tr.waves(G('s01', 0.0), G('s01', 5.5), 0.45)
    tr.rumble(G('s01', 0.0), G('s01', 5.5), 0.3)
    for t0 in (1.7, 3.3, 4.6):
        tr.boom(G('s01', t0), 0.35, 1.8)
    tr.whoosh(G('s02', 0.2), G('s02', 1.4), 0.15, 300, 1800)
    tr.whoosh(G('s03', 0.6), G('s03', 2.6), 0.18, 300, 2200)
    tr.waves(G('s04', 0.0), G('s04', 6.5), 0.3)
    tr.whoosh(G('s04', 0.8), G('s04', 1.6), 0.2, 400, 2400)
    tr.waves(G('s05', 0.0), G('s05', 5.5), 0.2)
    tr.boom(G('s06', 3.4), 0.3, 2.0)
    tr.waves(G('s07', 0.0), G('s07', 6.0), 0.2)
    tr.boom(G('s07', 2.6), 0.35, 2.0)
    tr.rumble(G('s08', 0.0), G('s08', 6.0), 0.35)
    tr.gurgle(G('s08', 0.5), G('s08', 5.5), 0.12)
    tr.boom(G('s09', 0.0), 0.6, 3.0)
    tr.rumble(G('s09', 0.0), G('s09', 3.5), 0.3)
    tr.waves(G('s09', 3.2), G('s09', 6.5), 0.4)
    tr.boom(G('s10', 4.5), 0.7, 3.0)
    tr.waves(G('s10', 4.5), G('s10', 11.0), 0.45)
    tr.boom(G('s10', 6.7), 0.3, 1.5)
