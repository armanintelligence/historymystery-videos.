"""Episode: Pompeii, AD 79. Buried in about a day, but which day? August 24 (Pliny's letters) or autumn
(the 2018 charcoal note 'XVI K NOV' = 17 October, autumn fruit, braziers)? Still debated.
Visuals: a drawn night eruption over a generic Roman town, a NASA ISS photo of Vesuvius and the Bay of
Naples, an eruption-column height counter, pumice fall with a depth gauge, the morning pyroclastic
current, manuscript copies with different dates, a drawn wall with the charcoal note, autumn fruit and a
brazier, a CC0 photo of Pompeii's ruins, and a CC BY-SA photo of Vesuvius seen from Pompeii's forum.
No people, animals or birds; never the body casts. No music.
Facts: Michigan Tech volcano pages (Sigurdsson et al.), IFLScience (2025 J. Geol. Soc. study),
National Geographic, History.com, Archaeology Magazine, ANSA, CNN."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 80, 70)
LAVA = (255, 110, 40)
ASH = (120, 110, 105)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-18-pompeii')
PHOTO_ISS = os.path.join(PH, 'vesuvio-golfo.jpg')
PHOTO_VIEW = os.path.join(PH, 'vesuvius-from-pompeii.png')
PHOTO_RUINS = os.path.join(PH, 'composition-ruins.jpg')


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


# ---------- drawn pieces ----------
def night_sky(img, t, horizon, glow_k=1.0):
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(0, int(horizon), 6):
        k = y / max(horizon, 1)
        c = (int(lerp(8, 90 * glow_k + 10, k ** 2)), int(lerp(10, 30 * glow_k + 12, k ** 2)), int(lerp(24, 30, k ** 2)))
        d.rectangle([0, y, W, y + 6], fill=c)
    draw_stars(d, t, 0.6, ymax=int(horizon * 0.35))


def volcano(d, cx, base, hw, h, col=(38, 34, 40)):
    """Vesuvius-like cone (with the older Somma ridge on the left)."""
    pts = [(cx - hw, base), (cx - hw * 0.55, base - h * 0.55), (cx - hw * 0.35, base - h * 0.72), (cx - hw * 0.2, base - h * 0.62),
           (cx - hw * 0.12, base - h), (cx + hw * 0.12, base - h), (cx + hw * 0.6, base - h * 0.35), (cx + hw, base)]
    d.polygon(pts, fill=col)
    return (cx, base - h)


def town(d, x0, x1, base, a=255, seed=4, lit=0.0):
    """Generic Roman town: low flat and tiled roofs, a temple front with columns. No figures."""
    rng = np.random.default_rng(seed)
    x = x0
    while x < x1:
        w = rng.uniform(70, 140)
        hh = rng.uniform(60, 150)
        col = (int(lerp(60, 150, lit)), int(lerp(46, 90, lit)), int(lerp(42, 60, lit)), a)
        d.rectangle([x, base - hh, x + w, base], fill=col)
        if rng.uniform() < 0.6:
            d.polygon([(x - 6, base - hh), (x + w / 2, base - hh - w * 0.22), (x + w + 6, base - hh)], fill=(120, 50, 36, a))
        for wx in np.arange(x + 14, x + w - 20, 34):
            d.rectangle([wx, base - hh + 24, wx + 12, base - hh + 46], fill=(20, 14, 12, a))
        x += w + rng.uniform(2, 10)
    # temple
    tx = (x0 + x1) / 2 - 40
    d.polygon([(tx - 110, base - 190), (tx, base - 250), (tx + 110, base - 190)], fill=(150, 140, 125, a))
    d.rectangle([tx - 110, base - 190, tx + 110, base - 175], fill=(150, 140, 125, a))
    for cxx in np.linspace(tx - 95, tx + 95, 6):
        d.rectangle([cxx - 8, base - 175, cxx + 8, base - 20], fill=(170, 160, 145, a))
    d.rectangle([tx - 125, base - 20, tx + 125, base], fill=(150, 140, 125, a))


def puff(arr, x, y, r, color, k=1.0):
    """Opaque soft blob: blends the array toward `color` (for dark ash, where additive glow would go white)."""
    R = int(r * 2.2) + 2
    x0, x1 = max(int(x) - R, 0), min(int(x) + R, W)
    y0, y1 = max(int(y) - R, 0), min(int(y) + R, H)
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    g = np.clip(1.6 * np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (r * r))), 0, 1).astype(np.float32)[..., None] * k
    arr[y0:y1, x0:x1] = arr[y0:y1, x0:x1] * (1 - g) + np.array(color, np.float32) * g


def column(arr, vx, vy, t, top, spread=1.0, k=1.0):
    """Plinian column: a dark ash plume rising to `top`, with a spreading umbrella. Drawn with glows."""
    n = 26
    for i in range(n):
        q = i / (n - 1)
        y = lerp(vy, top, q)
        r = lerp(40, 120, q) * spread + 14 * math.sin(t * 2 + i)
        x = vx + 30 * math.sin(i * 0.7 + t * 0.8) * q
        puff(arr, x, y, r * 1.3, (118 + 10 * (i % 3), 104, 96), 0.95 * k)
    for j in range(9):
        x = vx + (j - 4) * 105 * spread + 20 * math.sin(t + j)
        puff(arr, x, top + 10 * math.sin(j + t), 150 * spread, (128 + 10 * (j % 2), 114, 106), 0.95 * k)
    glow(arr, vx, vy, 110, LAVA, 0.9 * k)
    glow(arr, vx, vy + 10, 45, (255, 200, 120), 0.7 * k)
    for i in range(8):  # plume lit from below by the vent
        glow(arr, vx + 20 * math.sin(i + t), lerp(vy, top, i / 12), 90 - 6 * i, (150, 55, 15), 0.45 * k * (1 - i / 9))


# ---------- S1: hook ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    night_sky(img, t, 1100, 1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    vx, vy = volcano(d, 560, 1120, 600, 260)
    arr = to_arr(img)
    column(arr, vx, vy, t, lerp(330, 290, ramp(t, 0, 5)), spread=1.25)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    # lightning inside the ash cloud
    for t0 in (0.05, 1.6, 3.1, 4.4):
        if t0 < t < t0 + 0.12:
            rng = np.random.default_rng(int(t0 * 10))
            x, y = rng.uniform(380, 720), 560
            pts = [(x, y)]
            for _ in range(7):
                x += rng.uniform(-40, 40); y += rng.uniform(30, 55)
                pts.append((x, y))
            d.line(pts, fill=(230, 230, 255), width=5)
            d.rectangle([0, 0, W, 1300], fill=(255, 255, 255, 40))
    # pumice falling on the town
    rng = np.random.default_rng(9)
    for _ in range(160):
        x0, sp, ph = rng.uniform(0, W), rng.uniform(180, 320), rng.uniform(0, 3)
        y = (ph * 300 + t * sp) % 760 + 540
        d.ellipse([x0 - 4, y - 4, x0 + 4, y + 4], fill=(180, 170, 160, 200))
    town(d, 0, W, 1300, seed=5, lit=0.35)
    label_box(d, 230, 520, 150)
    if t < 2.8:
        f = fit_font(d, 'BURIED IN A DAY', 940, 160)
        shadow_text(d, (W / 2, 340), 'BURIED IN A DAY', f, WHITE)
        shadow_text(d, (W / 2, 460), 'POMPEII · AD 79', F_LABEL, AMBER)
    else:
        f0 = fit_font(d, 'BUT WHICH DAY?', 900, 150)
        sc2 = 1 + 0.15 * (1 - ease(ramp(t, 2.8, 3.1)))
        shadow_text(d, (W / 2, 340), 'BUT WHICH DAY?', font('InterDisplay-Black.otf', int(f0.size * sc2 / 1.15)), CYAN)
        shadow_text(d, (W / 2, 460), 'THE DATE IS STILL DEBATED', F_LABEL, AMBER)
    d.text((W / 2, 1200), 'ILLUSTRATION', font=F_SMALL, fill=(255, 255, 255, 150), anchor='mm')
    top_label(img, 'UNEXPLAINED FILES #24')
    return img

CAPS1 = [(0, 2.8, 'In 79 AD, Pompeii was buried in about a day.', ['Pompeii', 'day.']),
         (2.8, 5.5, 'But which day? Nobody agrees.', ['which', 'agrees.'])]


# ---------- S2: Vesuvius from space (real photo) ----------
ISS_VX, ISS_VY = 1186 / 1920, 631 / 1272  # Vesuvius summit crater in photo coordinates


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


S2_ARGS = dict(zoom=(1.0, 1.6), pan=(0.55, 0.55, ISS_VX, ISS_VY), top=200, bottom=1300)


def s2(t):
    img = photo(PHOTO_ISS, t, 5.0, dim=0.95, **S2_ARGS)
    d = ImageDraw.Draw(img, 'RGBA')
    src = load_photo(PHOTO_ISS)
    cx, cy, zs = photo_xy(PHOTO_ISS, t, 5.0, S2_ARGS['zoom'], S2_ARGS['pan'], 200, 1300, ISS_VX * src.size[0], ISS_VY * src.size[1])
    a = ramp(t, 0.6, 0.9)
    r = 70 * zs + 8 * math.sin(t * 5)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=AMBER + (int(255 * a),), width=7)
    d.text((cx, cy + r + 44), 'VESUVIUS', font=F_MED, fill=AMBER + (int(255 * a),), anchor='mm')
    label_box(d, 240, 500, 140)
    if t < 2.5:
        headline(d, t, 'MOUNT VESUVIUS', 'SEEN FROM SPACE · BAY OF NAPLES, ITALY', 0.0, 130, y=330)
    else:
        headline(d, t, '~8 KM AWAY', 'POMPEII SAT SOUTH-EAST OF THE SUMMIT', 2.5, 160, CYAN, y=330)
    top_label(img, 'REAL PHOTO · NASA / ISS')
    return img

CAPS2 = [(0, 5.0, 'Pompeii sat 8 kilometres from Vesuvius.', ['Pompeii', 'Vesuvius.'])]


# ---------- S3: the column rises ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(0, 1300, 6):
        k = y / 1300
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(20, 120, k)), int(lerp(40, 150, k)), int(lerp(80, 190, k))))
    q = ease(ramp(t, 0.3, 4.2))
    base_y, top_y = 1250, 560
    vx, vy = volcano(d, 620, base_y, 420, 170, col=(70, 64, 66))
    arr = to_arr(img)
    ctop = lerp(vy, top_y, q)
    column(arr, vx, vy, t, ctop, spread=0.45 + 0.55 * q, k=0.4 + 0.6 * q)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    # altitude scale
    x = 150
    d.line([(x, base_y), (x, top_y)], fill=(255, 255, 255, 120), width=3)
    for km in (10, 20, 30):
        yy = lerp(base_y, top_y, km / 33)
        d.line([(x - 14, yy), (x + 14, yy)], fill=WHITE, width=3)
        d.text((x + 26, yy), f'{km} KM', font=F_SMALL, fill=WHITE, anchor='lm')
    d.line([(x, base_y), (x, ctop)], fill=AMBER, width=9)
    label_box(d, 220, 470, 150)
    if t < 1.2:
        headline(d, t, 'AROUND MIDDAY', 'THE FIRST DAY OF THE ERUPTION', 0.0, 140, y=310)
    else:
        km = 33 * q
        headline(d, t, f'{km:.0f} KM HIGH', 'ASH AND PUMICE INTO THE STRATOSPHERE', 1.2, 170, y=310)
    d.text((W / 2, 505), 'ILLUSTRATION · HEIGHT FROM VOLCANO STUDIES', font=F_SMALL, fill=(220, 220, 230), anchor='mm')
    top_label(img, 'THE ERUPTION')
    return img

CAPS3 = [(0, 6.0, 'At midday, ash and pumice shot over 30 kilometres high.', ['midday,', 'pumice', '30'])]


# ---------- S4: pumice rain, depth gauge ----------
def s4(t):
    img = Image.new('RGB', (W, H), BG)
    night_sky(img, t, 1300, 0.4)
    d = ImageDraw.Draw(img, 'RGBA')
    q = ease(ramp(t, 0.2, 5.6))
    depth = lerp(0, 110, q)
    town(d, 0, W, 1250, seed=8, lit=0.2)
    d.rectangle([0, 1250 - depth, W, 1300], fill=(150, 140, 128))
    rng = np.random.default_rng(int(t * 30))
    for _ in range(40):
        x = rng.uniform(0, W)
        y = 1250 - depth + rng.uniform(0, depth)
        d.ellipse([x - 5, y - 4, x + 5, y + 4], fill=(185, 176, 162))
    rng = np.random.default_rng(3)
    for _ in range(260):
        x0, sp, ph = rng.uniform(0, W), rng.uniform(260, 420), rng.uniform(0, 3)
        y = (ph * 400 + t * sp) % 760 + 520
        if y < 1250 - depth:
            d.ellipse([x0 - 5, y - 5, x0 + 5, y + 5], fill=(200, 190, 178, 220))
    # depth gauge
    gx = 980
    d.rectangle([gx - 10, 1250 - 200, gx + 10, 1250], fill=(0, 0, 0, 120))
    d.rectangle([gx - 10, 1250 - depth, gx + 10, 1250], fill=AMBER)
    label_box(d, 220, 470, 150)
    if t < 3.0:
        headline(d, t, 'UP TO 15 CM', 'OF PUMICE EVERY HOUR', 0.0, 170, y=310)
    else:
        n = lerp(0.5, 1.4, ease(ramp(t, 3.0, 4.0)))
        headline(d, t, f'{n:.1f}' + ('+' if n >= 1.4 else '') + ' METRES', 'OF PUMICE PILED UP OVER POMPEII', 3.0, 160, y=310)
    d.text((W / 2, 505), 'ILLUSTRATION', font=F_SMALL, fill=GREY, anchor='mm')
    top_label(img, 'THE FIRST NIGHT')
    return img

CAPS4 = [(0, 6.0, 'Pumice fell all night, up to 15 centimetres an hour.', ['Pumice', 'night,', '15'])]


# ---------- S5: the morning current ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    night_sky(img, t, 1100, 0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    vx, vy = volcano(d, 300, 1100, 520, 380)
    arr = to_arr(img)
    q = ease(ramp(t, 0.4, 5.0))
    # glowing current pouring down the slope toward the town (right)
    for i in range(30):
        k = i / 29
        if k > q:
            break
        x = lerp(vx, 1100, k)
        y = lerp(vy + 40, 1150, k ** 0.8)
        puff(arr, x, y, 70 + 120 * k, (150, 120, 105), 0.9)
        glow(arr, x, y + 40, 40 + 50 * k, LAVA, 0.3)
    glow(arr, vx, vy, 90, LAVA, 0.8)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    town(d, 560, W, 1300, seed=2, lit=0.15 + 0.5 * q)
    label_box(d, 220, 470, 150)
    if t < 2.6:
        headline(d, t, 'ABOUT 7 AM', 'THE NEXT MORNING', 0.0, 170, RED, y=310)
    else:
        headline(d, t, 'HOT GAS AND ASH', 'A GLOWING AVALANCHE SWEPT INTO THE CITY', 2.6, 140, RED, y=310)
    d.text((W / 2, 505), 'ILLUSTRATION', font=F_SMALL, fill=GREY, anchor='mm')
    top_label(img, 'THE SECOND DAY')
    return img

CAPS5 = [(0, 6.0, 'At about 7 next morning, an avalanche of hot gas and ash swept in.', ['7', 'avalanche'])]


# ---------- S6: Pliny's letters, copied and recopied ----------
PARCH = (226, 206, 160)
INK = (70, 50, 30)


def page(d, cx, cy, w, h, rot_off, date, a=255, hl=False):
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    c, s = math.cos(rot_off), math.sin(rot_off)
    P = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]
    d.polygon(P, fill=PARCH + (a,), outline=(150, 120, 80, a))
    for i in range(7):
        yy = -h / 2 + 60 + i * (h - 160) / 7
        for x0 in (-w / 2 + 40,):
            x1 = w / 2 - 40 - (i * 37 % 90)
            p0 = (cx + x0 * c - yy * s, cy + x0 * s + yy * c)
            p1 = (cx + x1 * c - yy * s, cy + x1 * s + yy * c)
            d.line([p0, p1], fill=INK + (int(a * 0.5),), width=4)
    yy = h / 2 - 70
    p = (cx - yy * s, cy + yy * c)
    d.text(p, date, font=font('InterDisplay-Black.otf', 52), fill=(RED if hl else INK) + (a,), anchor='mm')


def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    arr = to_arr(img)
    glow(arr, 540, 820, 420, (80, 60, 30), 0.6)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 3.0:
        sc = lerp(1.0, 1.06, t / 3)
        page(d, 540, 830, 520 * sc, 640 * sc, -0.03, '24 AUGUST', hl=True)
        label_box(d, 220, 470, 150)
        headline(d, t, "PLINY'S LETTERS", 'AN EYEWITNESS ACROSS THE BAY', 0.0, 130, y=310)
        top_label(img, 'THE DATE')
    else:
        dates = ['24 AUG', '30 OCT', '1 NOV', '23 NOV']
        for i, dt in enumerate(dates):
            k = ease(ramp(t, 3.0 + i * 0.35, 3.4 + i * 0.35))
            if k <= 0:
                continue
            cx = lerp(540, 300 + (i % 2) * 480, k)
            cy = lerp(830, 680 + (i // 2) * 420, k)
            page(d, cx, cy, 380, 400, (i - 1.5) * 0.06 * k, dt, a=int(255 * k), hl=(i == 0))
        label_box(d, 220, 470, 150)
        headline(d, t, 'COPIES DISAGREE', 'DATES FOUND IN DIFFERENT COPIES · ILLUSTRATION', 3.0, 130, CYAN, y=310)
        top_label(img, 'THE DATE')
    return img

CAPS6 = [(0, 3.0, "That date, August 24th, comes from Pliny the Younger's letters.", ['August', '24th,', 'Pliny']),
         (3.0, 6.5, 'But only copies survive, and they disagree.', ['copies', 'disagree.'])]


# ---------- S7: the 2018 charcoal note ----------
def wall(img, seed=1):
    arr = to_arr(img)
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, 7, (H, W, 1)).astype(np.float32)
    base = np.array([198, 182, 150], np.float32)
    ys = np.arange(H)[:, None, None]
    m = ((ys > 200) & (ys < 1300)).astype(np.float32)
    arr = arr * (1 - m) + (base + noise) * m
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for _ in range(18):
        x, y = rng.uniform(0, W), rng.uniform(260, 1250)
        d.line([(x, y), (x + rng.uniform(-80, 80), y + rng.uniform(20, 90))], fill=(120, 100, 80, 90), width=2)
    d.rectangle([0, 1100, W, 1300], fill=(150, 60, 50))
    return img


def s7(t):
    img = Image.new('RGB', (W, H), BG)
    img = wall(img)
    d = ImageDraw.Draw(img, 'RGBA')
    q = ramp(t, 0.5, 2.4)
    s = 'XVI K NOV'
    f = font('InterDisplay-Bold.otf', 150)
    tw = d.textlength(s, font=f)
    x0 = W / 2 - tw / 2
    # reveal left to right like a hand-written charcoal stroke
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).rectangle([0, 0, x0 + tw * q + 10, H], fill=255)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((W / 2, 820), s, font=f, fill=(35, 32, 30, 235), anchor='mm')
    img.paste(layer, (0, 0), Image.fromarray((np.asarray(layer)[..., 3].astype(np.float32) * np.asarray(mask, np.float32) / 255).astype(np.uint8)))
    d = ImageDraw.Draw(img, 'RGBA')
    if t > 3.0:
        a = ramp(t, 3.0, 3.3)
        r = 260 + 6 * math.sin(t * 5)
        d.ellipse([540 - r * 1.4, 820 - r * 0.6, 540 + r * 1.4, 820 + r * 0.6], outline=AMBER + (int(255 * a),), width=7)
        shadow_text(d, (W / 2, 1010), '= 17 OCTOBER', font('InterDisplay-Black.otf', 90), AMBER, a)
    label_box(d, 220, 470, 170)
    if t < 3.0:
        headline(d, t, '2018 DISCOVERY', 'A CHARCOAL NOTE ON A POMPEII WALL', 0.0, 140, y=310)
    else:
        headline(d, t, 'MID-OCTOBER?', '16 DAYS BEFORE THE 1ST OF NOVEMBER', 3.0, 150, CYAN, y=310, big_col=CYAN)
    d.text((W / 2, 505), 'DRAWN RECONSTRUCTION OF THE NOTE', font=F_SMALL, fill=GREY, anchor='mm')
    top_label(img, 'THE CLUE')
    return img

CAPS7 = [(0, 6.0, 'In 2018, a charcoal note on a wall said October 17th.', ['charcoal', 'October', '17th.'])]


# ---------- S8: autumn clues ----------
def pomegranate(d, x, y, r, a=255):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(190, 40, 50, a))
    d.polygon([(x - r * 0.25, y - r * 0.9), (x, y - r * 1.3), (x + r * 0.25, y - r * 0.9)], fill=(150, 30, 40, a))
    d.ellipse([x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2], fill=(255, 140, 140, int(a * 0.5)))


def walnut(d, x, y, r, a=255):
    d.ellipse([x - r, y - r * 0.85, x + r, y + r * 0.85], fill=(150, 110, 70, a))
    d.line([(x, y - r * 0.85), (x, y + r * 0.85)], fill=(100, 70, 40, a), width=4)
    for k in (-0.5, 0.5):
        d.arc([x - r * 0.9, y - r * 0.6 + k * r * 0.6, x + r * 0.9, y + r * 0.4 + k * r * 0.6], 200, 340, fill=(110, 80, 50, a), width=3)


def fig(d, x, y, r, a=255):
    d.polygon([(x, y - r * 1.2), (x + r * 0.9, y + r * 0.2), (x + r * 0.6, y + r), (x - r * 0.6, y + r), (x - r * 0.9, y + r * 0.2)], fill=(110, 60, 110, a))
    d.ellipse([x - r * 0.9, y - r * 0.2, x + r * 0.9, y + r], fill=(110, 60, 110, a))


def brazier(d, arr_fn, x, y, s, t, a=255):
    d.polygon([(x - 120 * s, y), (x + 120 * s, y), (x + 90 * s, y + 70 * s), (x - 90 * s, y + 70 * s)], fill=(140, 110, 70, a))
    for lx in (-80, 0, 80):
        d.line([(x + lx * s, y + 70 * s), (x + lx * 1.3 * s, y + 200 * s)], fill=(140, 110, 70, a), width=int(12 * s))
    for i in range(7):
        cx = x + (i - 3) * 30 * s
        d.ellipse([cx - 22 * s, y - 24 * s, cx + 22 * s, y + 10 * s], fill=(255, int(100 + 60 * math.sin(t * 6 + i)), 40, a))


def s8(t):
    img = Image.new('RGB', (W, H), BG)
    arr = to_arr(img)
    glow(arr, 540, 880, 450, (90, 50, 20), 0.7)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    items = [(0.3, lambda a: pomegranate(d, 300, 680, 95, a), 'POMEGRANATES', (300, 820)),
             (0.9, lambda a: walnut(d, 780, 680, 85, a), 'WALNUTS', (780, 820)),
             (1.5, lambda a: fig(d, 300, 990, 70, a), 'FIGS', (300, 1110)),
             (2.1, lambda a: brazier(d, None, 780, 940, 0.75, t, a), 'HEATING BRAZIERS', (780, 1130))]
    for t0, draw, lab, (lx, ly) in items:
        a = int(255 * ramp(t, t0, t0 + 0.25))
        if a > 0:
            draw(a)
            d.text((lx, ly), lab, font=F_SMALL, fill=WHITE + (a,), anchor='mm')
    label_box(d, 220, 470, 150)
    headline(d, t, 'AUTUMN CLUES', 'FOUND IN THE RUINS', 0.0, 150, y=310)
    top_label(img, 'THE CLUES')
    return img

CAPS8 = [(0, 5.5, 'Autumn fruit and heating braziers seemed to agree.', ['Autumn', 'braziers'])]


# ---------- S9: but... (real photo, ruins) ----------
def s9(t):
    img = photo(PHOTO_RUINS, t, 6.5, zoom=(1.0, 1.25), pan=(0.45, 0.5, 0.6, 0.45), top=200, bottom=1300, dim=0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    label_box(d, 240, 500, 160)
    if t < 3.4:
        headline(d, t, '2023 TEST', 'A NEW CHARCOAL NOTE LASTED 10+ MONTHS', 0.0, 170, y=330)
        if t > 1.2:
            a = ramp(t, 1.2, 1.5)
            shadow_text(d, (W / 2, 900), 'THE NOTE MAY BE OLDER THAN 79 AD', F_LABEL, AMBER, a)
    else:
        headline(d, t, 'NO AGREEMENT', 'A 2025 CONFERENCE IN POMPEII', 3.4, 160, RED, y=330, big_col=RED)
    top_label(img, 'REAL PHOTO · POMPEII RUINS')
    return img

CAPS9 = [(0, 6.5, 'But a 2023 test showed charcoal lasts, so the note may be older.', ['2023', 'older.'])]


# ---------- S10: loop, question, end ----------
T_LOOP, T_END = 4.0, 10.0
S10_ARGS = dict(zoom=(1.0, 1.3), pan=(0.4, 0.5, 0.33, 0.4), top=200, bottom=1300)


def s10(t):
    if t < T_LOOP:
        img = photo(PHOTO_VIEW, t, T_LOOP, dim=0.85, **S10_ARGS)
        d = ImageDraw.Draw(img, 'RGBA')
        label_box(d, 240, 500, 150)
        headline(d, t, 'BURIED IN A DAY', 'BUT WHICH ONE?', 0.0, 150, CYAN, y=330)
        top_label(img, 'REAL PHOTO · VESUVIUS FROM POMPEII')
        return img
    tt = t - T_LOOP
    img = Image.new('RGB', (W, H), BG)
    night_sky(img, t, 1100, 1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    vx, vy = volcano(d, 560, 1120, 600, 260)
    arr = to_arr(img)
    column(arr, vx, vy, t, 300, spread=1.25)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    town(d, 0, W, 1300, seed=5, lit=0.35)
    end_a = 1 - ramp(t, T_END, T_END + 0.3)
    label_box(d, 230, 520, int(150 * end_a))
    shadow_text(d, (W / 2, 340), 'AUGUST', fit_font(d, 'AUGUST', 940, 150), WHITE, end_a)
    shadow_text(d, (W / 2, 460), 'OR OCTOBER?', font('InterDisplay-Black.otf', 80), AMBER, end_a * ramp(tt, 0.4, 0.7))
    top_label(img, 'POMPEII · AD 79', end_a)
    a2 = ramp(t, T_END + 0.3, T_END + 0.7)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, T_LOOP, 'So which day was Pompeii really buried?', ['which', 'day'])]


SCENES = [
    ('s01', s1, 5.5, CAPS1),
    ('s02', s2, 5.0, CAPS2),
    ('s03', s3, 6.0, CAPS3),
    ('s04', s4, 6.0, CAPS4),
    ('s05', s5, 6.0, CAPS5),
    ('s06', s6, 6.5, CAPS6),
    ('s07', s7, 6.0, CAPS7),
    ('s08', s8, 5.5, CAPS8),
    ('s09', s9, 6.5, CAPS9),
    ('s10', s10, 12.5, CAPS10),
]

OUTRO = 'August, or October? Comment below, and follow for a new mystery every day.'

SPOKEN = {
    'In 79 AD, Pompeii was buried in about a day.': 'In seventy-nine AD, Pompeii was buried in about a day.',
    'Pompeii sat 8 kilometres from Vesuvius.': 'Pompeii sat eight kilometres from Vesuvius.',
    'At midday, ash and pumice shot over 30 kilometres high.': 'At midday, ash and pumice shot over thirty kilometres high.',
    'Pumice fell all night, up to 15 centimetres an hour.': 'Pumice fell all night, up to fifteen centimetres an hour.',
    'At about 7 next morning, an avalanche of hot gas and ash swept in.': 'At about seven next morning, an avalanche of hot gas and ash swept in.',
    "That date, August 24th, comes from Pliny the Younger's letters.": "That date, August the twenty-fourth, comes from Pliny the Younger's letters.",
    'In 2018, a charcoal note on a wall said October 17th.': 'In twenty eighteen, a charcoal note on a wall said October the seventeenth.',
    'But a 2023 test showed charcoal lasts, so the note may be older.': 'But a twenty twenty-three test showed charcoal lasts, so the note may be older.',
}


def SFX(tr, G):
    tr.wind([(0, 0.35), (G('s02', 0), 0.25), (G('s03', 0), 0.3), (G('s04', 0), 0.35), (G('s05', 0), 0.45), (G('s06', 0), 0.2),
             (G('s07', 0), 0.2), (G('s08', 0), 0.2), (G('s09', 0), 0.4), (G('s10', 0), 0.35), (G('s10', 12.0), 0.15), (G('s10', 12.5), 0.0)])
    tr.boom(G('s01', 0.0), 0.9, 3.5)
    tr.rumble(G('s01', 0.0), G('s01', 5.5), 0.35)
    for t0 in (1.6, 3.1, 4.4):
        tr.boom(G('s01', t0), 0.3, 1.5)
    tr.snaps(G('s01', 0.3), G('s01', 5.3), 30, 0.12)
    tr.whoosh(G('s02', 0.0), G('s02', 2.5), 0.2, 300, 2200)
    tr.boom(G('s02', 2.5), 0.3, 2.0)
    tr.rumble(G('s03', 0.3), G('s03', 4.2), 0.4)
    tr.boom(G('s03', 0.3), 0.6, 3.0)
    tr.snaps(G('s04', 0.2), G('s04', 6.0), 90, 0.14)
    tr.rumble(G('s04', 0.0), G('s04', 6.0), 0.15)
    tr.boom(G('s05', 0.4), 0.8, 3.5)
    tr.rumble(G('s05', 0.4), G('s05', 5.5), 0.5)
    tr.crackle(G('s05', 1.0), G('s05', 6.0), 0.15)
    tr.whoosh(G('s06', 3.0), G('s06', 4.4), 0.18, 400, 2400)
    tr.snaps(G('s07', 0.5), G('s07', 2.4), 14, 0.12)
    tr.boom(G('s07', 3.0), 0.35, 2.0)
    tr.crackle(G('s08', 2.1), G('s08', 5.5), 0.14)
    tr.boom(G('s09', 3.4), 0.35, 2.0)
    tr.whoosh(G('s10', 0.0), G('s10', 2.0), 0.15, 300, 1800)
    tr.boom(G('s10', 4.0), 0.6, 3.0)
    tr.rumble(G('s10', 4.0), G('s10', 10.0), 0.25)
