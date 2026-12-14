"""Episode: The Titanic, 1912. Why the "unsinkable" ship sank in under 3 hours.
Visuals: a drawn liner (ship only, lit portholes, no people) at night, a North Atlantic route map, the real
1912 photo of the suspected iceberg (public domain, photos/2026-12-15-titanic), a top-down glancing-blow
diagram, a hull schematic with 16 compartments, six thin tears, a rivet cross-section, the breakup and a
depth gauge. No people, animals or birds. Facts: History.com, NIST, Live Science, National Geographic."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 80, 70)
ICE = (215, 232, 245)
WATER_C = (60, 150, 230)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-15-titanic')
PHOTO_ICE = os.path.join(PH, 'iceberg-1912.jpg')
HAS_ICE = os.path.exists(PHOTO_ICE)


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


def pop_font(t, t0, size, k=0.35):
    sc = 1 + k * (1 - ease(ramp(t, t0, t0 + 0.3)))
    return font('InterDisplay-Black.otf', int(size * sc))


def label_box(d, y0, y1, a=150):
    d.rounded_rectangle([70, y0, W - 70, y1], radius=30, fill=(0, 0, 0, a))


def headline(d, t, big, sub, t0=0.0, big_size=140, sub_col=AMBER, y=330, a=1.0):
    f = fit_font(d, big, 940, big_size)
    sc = 1 + 0.3 * (1 - ease(ramp(t, t0, t0 + 0.3)))
    f = font('InterDisplay-Black.otf', max(40, int(f.size * sc)))
    shadow_text(d, (W / 2, y), big, f, WHITE, a)
    if sub:
        shadow_text(d, (W / 2, y + 115), sub, F_LABEL, sub_col, a)


# ---------- night sky and sea ----------
def night_sky(img, t, ymax=1050):
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(0, ymax, 6):
        k = y / ymax
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(6, 30, k ** 1.8)), int(lerp(10, 40, k ** 1.8)), int(lerp(20, 62, k ** 1.8))))
    draw_stars(d, t, 0.8, ymax=int(ymax * 0.85))
    return img


def sea(img, t, y0, ybot=H):
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(0, ybot - y0, 6):
        k = min(i / 400, 1)
        d.rectangle([0, y0 + i, W, y0 + i + 6], fill=(int(lerp(28, 8, k)), int(lerp(40, 16, k)), int(lerp(58, 30, k))))
    for j in range(16):
        yy = y0 + 8 + (j ** 1.55) * 9
        if yy > ybot:
            break
        amp, ph = 2 + j * 0.7, t * (1.0 + 0.08 * j) + j * 1.7
        pts = [(x, yy + amp * math.sin(x / (60 + 9 * j) + ph)) for x in range(-20, W + 40, 24)]
        d.line(pts, fill=(150, 175, 200, 30 + 4 * j), width=2 + j // 5)


def front_water(img, t, wl, alpha=255):
    d = ImageDraw.Draw(img, 'RGBA')
    pts = [(x, wl + 5 * math.sin(x / 70 + t * 2.2) + 3 * math.sin(x / 31 - t * 3.1)) for x in range(-20, W + 40, 16)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=(20, 30, 46, alpha))
    d.line(pts, fill=(170, 195, 220, 120), width=3)
    for j in range(10):
        yy = wl + 30 + j ** 1.6 * 14
        pts2 = [(x, yy + (2 + j) * math.sin(x / (50 + 8 * j) + t * 1.4 + j)) for x in range(-20, W + 40, 24)]
        d.line(pts2, fill=(120, 150, 185, 40), width=2)


def far_iceberg(d, x, y, s=1.0, a=1.0):
    pts = [(-90, 0), (-70, -30), (-40, -38), (-15, -80), (10, -70), (30, -40), (70, -28), (95, 0)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=(150, 170, 190, int(200 * a)))


# ---------- the liner, side view, bow to the right ----------
HULL_C = (22, 24, 30)
FUNNEL = (205, 150, 70)
SUPER = (222, 220, 210)
LIGHT = (255, 214, 130)
FUNNEL_X = (-230, -100, 30, 160)
BREAK_X = -165  # between the third and fourth funnels


def liner_layer(cx, wl, s, ang, t, lights=1.0, clip=None):
    """RGBA layer with the liner. ang in degrees (positive = bow down). clip = ('bow'|'stern', x)."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, 'RGBA')
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(x, y):
        return (cx + s * (x * ca - y * sa), wl + s * (x * sa + y * ca))

    def poly(pts, fill):
        d.polygon([P(*p) for p in pts], fill=fill)

    def line(pts, fill, w):
        d.line([P(*p) for p in pts], fill=fill, width=max(1, int(w * s)))

    # masts and wires behind
    line([(-430, -75), (-422, -330)], (120, 110, 100, 255), 5)
    line([(415, -82), (405, -345)], (120, 110, 100, 255), 5)
    line([(-422, -322), (405, -338)], (110, 110, 110, 150), 2)
    # funnels
    for fx in FUNNEL_X:
        poly([(fx - 24, -138), (fx + 24, -138), (fx + 24 - 20, -272), (fx - 24 - 20, -272)], FUNNEL + (255,))
        poly([(fx + 24 - 16.5, -246), (fx - 24 - 16.5, -246), (fx - 24 - 20, -272), (fx + 24 - 20, -272)], (18, 18, 20, 255))
    # superstructure
    poly([(-390, -76), (340, -79), (340, -116), (-390, -114)], SUPER + (255,))
    poly([(-310, -114), (260, -116), (260, -140), (-310, -139)], SUPER + (255,))
    # hull
    poly([(-500, -78), (-492, -20), (-470, 30), (-440, 46), (470, 46), (505, 0), (518, -88), (300, -80), (0, -74), (-300, -76)], HULL_C + (255,))
    poly([(-482, 10), (503, 8), (470, 46), (-440, 46), (-470, 30)], (140, 42, 32, 255))
    line([(-500, -78), (-300, -76), (0, -74), (300, -80), (518, -88)], (200, 170, 100, 255), 2)
    # lights
    if lights > 0:
        rng = np.random.default_rng(5)
        for row, (y, x0, x1, step) in enumerate(((-58, -470, 480, 13), (-36, -460, 470, 16), (-97, -380, 330, 11), (-127, -300, 250, 12))):
            for x in range(x0, x1, step):
                ph = rng.uniform(0, 6.28)
                fl = 0.75 + 0.25 * math.sin(t * 9 + ph * 3)
                if rng.uniform() < 0.25:
                    continue
                a = int(255 * lights * fl)
                px, py = P(x, y)
                r = max(1.2, 2.3 * s)
                d.rectangle([px - r, py - r, px + r, py + r], fill=LIGHT + (a,))
    if clip:
        side, xc = clip
        m = Image.new('L', (W, H), 0)
        md = ImageDraw.Draw(m)
        if side == 'bow':
            reg = [(xc, -500), (700, -500), (700, 200), (xc, 200)]
        else:
            reg = [(-700, -500), (xc, -500), (xc, 200), (-700, 200)]
        md.polygon([P(*p) for p in reg], fill=255)
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.split()[3]), np.asarray(m))))
    return lay


def light_glow(img, cx, wl, s, ang, a=1.0):
    """Soft warm glow around the lit decks."""
    if a <= 0:
        return img
    arr = to_arr(img)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for x in range(-400, 420, 80):
        y = -80
        px, py = cx + s * (x * ca - y * sa), wl + s * (x * sa + y * ca)
        glow(arr, px, py, 70 * s, (255, 190, 110), 0.18 * a)
    return to_img(arr)


def sinking_scene(t, ang, wl=1040, cx=560, s=1.0, lights=1.0, berg=True):
    img = night_sky(Image.new('RGB', (W, H), BG), t, wl)
    sea(img, t, wl)
    d = ImageDraw.Draw(img, 'RGBA')
    if berg:
        far_iceberg(d, 150, wl + 2, 0.9, 0.8)
    img = light_glow(img, cx, wl, s, ang, lights)
    lay = liner_layer(cx, wl, s, ang, t, lights)
    img.paste(lay, (0, 0), lay)
    front_water(img, t, wl)
    return img


# ---------- S1: hook ----------
def s1(t):
    ang = 6.5 + 1.8 * ease(ramp(t, 0, 7.2))
    lights = 1.0 if not (2.5 < t < 2.65 or 4.4 < t < 4.5) else 0.25
    img = sinking_scene(t, ang, wl=1010, cx=540, s=1.0 + 0.08 * t / 7.2, lights=lights)
    d = ImageDraw.Draw(img, 'RGBA')
    label_box(d, 250, 540, 150)
    f = fit_font(d, 'UNSINKABLE?', 940, 165)
    shadow_text(d, (W / 2, 355), 'UNSINKABLE?', f, WHITE)
    if t < 5.3:
        shadow_text(d, (W / 2, 475), 'SANK IN 2 H 40 MIN', font('InterDisplay-Black.otf', 70), AMBER)
    else:
        shadow_text(d, (W / 2, 475), 'WHY SO FAST?', pop_font(t, 5.3, 70, 0.4), CYAN)
    top_label(img, 'UNEXPLAINED FILES #21')
    return img

CAPS1 = [(0, 5.2, 'The "unsinkable" Titanic sank in just 2 hours 40 minutes.', ['"unsinkable"', 'Titanic', '2', 'hours', '40', 'minutes.']),
         (5.2, 7.2, 'Why so fast?', ['Why', 'fast?'])]


# ---------- S2: the route and the time ----------
SOUTHAMPTON = (-1.40, 50.90)
CHERBOURG = (-1.62, 49.65)
QUEENSTOWN = (-8.30, 51.85)
WRECK = (-49.95, 41.73)
NEWYORK = (-74.0, 40.7)
ROUTE = [SOUTHAMPTON, CHERBOURG, (-5.5, 50.3), QUEENSTOWN, (-20.0, 49.5), (-35.0, 45.5), WRECK]


def P(cam, ll):
    x, y = cam.xy(*ll)
    return float(x), float(y)


def path_upto(pts, q):
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    tot = sum(lens); dd = q * tot
    out = [pts[0]]
    for (a, b), L in zip(segs, lens):
        if dd <= L:
            k = dd / L if L else 0
            out.append((lerp(a[0], b[0], k), lerp(a[1], b[1], k)))
            return out
        out.append(b); dd -= L
    return out


def s2(t):
    k = ease(ramp(t, 0, 5.0))
    cam = Cam(lerp(-33, -36, k), 46.5, lerp(16.5, 18, k), cy=820)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    full = [P(cam, p) for p in ROUTE]
    d.line([P(cam, WRECK), P(cam, NEWYORK)], fill=(150, 160, 175, 110), width=3)
    q = ease(ramp(t, 0.1, 2.3))
    pts = path_upto(full, q)
    d.line(pts, fill=CYAN + (230,), width=6)
    x, y = pts[-1]
    if q < 1:
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=WHITE)
    for ll, name, dx, dy, anc in ((SOUTHAMPTON, 'SOUTHAMPTON', -14, -36, 'rm'), (NEWYORK, 'NEW YORK', 6, 42, 'lm')):
        px, py = P(cam, ll)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=WHITE)
        d.text((px + dx, py + dy), name, font=F_SMALL, fill=WHITE, anchor=anc)
    wx, wy = P(cam, WRECK)
    if q >= 1:
        arr = to_arr(img)
        glow(arr, wx, wy, 30, RED, 1.6 * (1 - 0.5 * ramp(t, 2.3, 3.5)))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        for i in range(2):
            qq = ((t - 2.3) * 0.8 + i * 0.5) % 1.0
            r = 20 + 160 * qq
            d.ellipse([wx - r, wy - r, wx + r, wy + r], outline=RED + (int(220 * (1 - qq)),), width=4)
        r = 20
        d.line([(wx - r, wy - r), (wx + r, wy + r)], fill=WHITE, width=6)
        d.line([(wx - r, wy + r), (wx + r, wy - r)], fill=WHITE, width=6)
        d.text((wx, wy + 60), 'ICEBERG', font=F_SMALL, fill=WHITE, anchor='mm')
    if t < 2.3:
        headline(d, t, 'APRIL 1912', 'MAIDEN VOYAGE · SOUTHAMPTON → NEW YORK', 0.0)
    else:
        headline(d, t, '11:40 PM', '14 APRIL 1912 · NORTH ATLANTIC', 2.3, 160)
    top_label(img, 'THE MAIDEN VOYAGE')
    return img

CAPS2 = [(0, 5.0, '11:40 PM, 14 April 1912: an iceberg.', ['11:40', 'PM,', 'iceberg.'])]


# ---------- S3: the iceberg photo, then the glancing blow ----------
T3 = 2.6


def topdown_ship(d, cx, cy, s, a=255):
    """Ship seen from above, bow pointing up."""
    L, Wd = 300 * s, 36 * s
    pts = [(cx, cy - L), (cx + Wd * 0.8, cy - L * 0.7), (cx + Wd, cy - L * 0.3), (cx + Wd, cy + L * 0.75),
           (cx + Wd * 0.6, cy + L), (cx - Wd * 0.6, cy + L), (cx - Wd, cy + L * 0.75), (cx - Wd, cy - L * 0.3), (cx - Wd * 0.8, cy - L * 0.7)]
    d.polygon(pts, fill=(40, 44, 54, a), outline=(200, 205, 215, a))
    d.rectangle([cx - Wd * 0.7, cy - L * 0.45, cx + Wd * 0.7, cy + L * 0.6], fill=(205, 203, 195, a))
    for i in range(4):
        fy = cy - L * 0.32 + i * L * 0.24
        d.ellipse([cx - 14 * s, fy - 20 * s, cx + 14 * s, fy + 20 * s], fill=FUNNEL + (a,))


def s3(t):
    if t < T3 and HAS_ICE:
        img = photo(PHOTO_ICE, t, T3, zoom=(1.05, 1.25), pan=(0.5, 0.5, 0.55, 0.45), dim=0.9)
        d = ImageDraw.Draw(img, 'RGBA')
        label_box(d, 250, 520, 150)
        headline(d, t, 'THE ICEBERG?', 'PHOTOGRAPHED NEAR THE SITE · 15 APRIL 1912', 0.0, 130)
        top_label(img, 'REAL PHOTO')
        return img
    tt = t - T3 if HAS_ICE else t
    img = Image.new('RGB', (W, H), (10, 18, 32))
    d = ImageDraw.Draw(img, 'RGBA')
    for j in range(14):
        y = 260 + j * 70 + (tt * 30) % 70
        d.line([(0, y), (W, y + 10)], fill=(40, 60, 90, 60), width=2)
    k = ease(ramp(tt, 0, 2.4))
    cx, cy = 470, lerp(1200, 760, k)
    # the iceberg, to the ship's right (starboard)
    bx, by = 690, 560
    berg = [(bx - 70, by - 20), (bx - 30, by - 80), (bx + 50, by - 70), (bx + 110, by - 10), (bx + 90, by + 60), (bx + 10, by + 90), (bx - 60, by + 60)]
    d.polygon(berg, fill=ICE + (255,), outline=(150, 180, 210))
    topdown_ship(d, cx, cy, 1.25)
    # scrape marks along the starboard side, starting where the hull passes the berg
    L = 300 * 1.25
    y_top = max(cy - L * 0.6, by - 60)
    y_bot = min(cy + L * 0.2, by + 70)
    if y_bot > y_top and tt > 0.5:
        xs = cx + 36 * 1.25
        for i in range(6):
            yy = lerp(y_top, y_bot, (i + 0.5) / 6)
            if yy < cy - L * 0.2 or True:
                d.line([(xs - 2, yy - 14), (xs + 1, yy + 14)], fill=RED + (255,), width=5)
        arr = to_arr(img)
        glow(arr, xs, (y_top + y_bot) / 2, 30, (255, 200, 150), 0.9 * (0.6 + 0.4 * math.sin(tt * 20)))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    d.text((cx - 90, 1180), 'PORT', font=F_SMALL, fill=GREY, anchor='mm')
    d.text((cx + 150, 1180), 'STARBOARD', font=F_SMALL, fill=AMBER, anchor='mm')
    headline(d, tt, 'NOT HEAD-ON', 'A GLANCING BLOW · STARBOARD SIDE', 0.0, 140)
    top_label(img, 'SEEN FROM ABOVE (SIMPLIFIED)')
    return img

CAPS3 = [(0, 5.0, 'Not head-on. The ice scraped along its right side.', ['head-on.', 'scraped', 'right'])]


# ---------- hull schematic ----------
HX0, HX1 = 100, 940           # compartments span (stern .. bow)
KEEL, EDECK, TOPD = 900, 720, 650
NCOMP = 16


def comp_x(i):
    """Compartment i (1 = bow) -> (left, right) x."""
    w = (HX1 - HX0) / NCOMP
    r = HX1 - (i - 1) * w
    return r - w, r


def hull_mask():
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon([(85, TOPD - 10), (990, TOPD - 25), (975, 760), (945, KEEL), (130, KEEL), (90, 840)], fill=255)
    return np.asarray(m, np.float32) / 255

HMASK = hull_mask()


def schematic(t, levels, tears=0, spill=None, hl=None, sea_y=790, ang=0.0, lights=True):
    """Hull cut-away. levels: list of 16 water fill fractions (0..1 of keel..E deck)."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, 'RGBA')
    # superstructure and funnels
    d.rectangle([220, TOPD - 55, 820, TOPD - 12], fill=SUPER + (255,))
    for fx in (330, 450, 570, 690):
        d.polygon([(fx - 22, TOPD - 55), (fx + 22, TOPD - 55), (fx + 4, TOPD - 175), (fx - 40, TOPD - 175)], fill=FUNNEL + (255,))
        d.polygon([(fx + 1, TOPD - 155), (fx - 37, TOPD - 155), (fx - 40, TOPD - 175), (fx + 4, TOPD - 175)], fill=(18, 18, 20, 255))
    # hull body
    body = Image.new('RGBA', (W, H), (34, 38, 48, 255))
    bd = ImageDraw.Draw(body, 'RGBA')
    for i in range(1, NCOMP + 1):
        xl, xr = comp_x(i)
        lv = levels[i - 1]
        if hl and i in hl:
            bd.rectangle([xl, EDECK, xr, KEEL], fill=(60, 70, 92, 255))
        if lv > 0:
            yt = KEEL - lv * (KEEL - EDECK)
            bd.rectangle([xl + 2, yt, xr - 2, KEEL], fill=WATER_C + (230,))
            bd.line([(xl + 2, yt), (xr - 2, yt)], fill=(170, 220, 255, 255), width=3)
    for i in range(1, NCOMP):
        xl, xr = comp_x(i)
        bd.line([(xl, EDECK), (xl, KEEL)], fill=(235, 235, 235, 255), width=4)
    bd.line([(60, EDECK), (1000, EDECK)], fill=(120, 130, 150, 255), width=2)
    bd.line([(60, TOPD + 5), (1000, TOPD + 5)], fill=(90, 100, 120, 255), width=2)
    if spill:
        for (i, q) in spill:     # water pouring over the top of bulkhead between comp i and i+1
            xl, xr = comp_x(i)
            x = xl
            for j in range(5):
                yy = EDECK - 6 + j * (KEEL - EDECK) * q / 5
                bd.ellipse([x - 16 - 6, yy - 6, x - 16 + 6, yy + 6], fill=(170, 220, 255, 230))
            bd.line([(x + 8, EDECK - 6), (x - 16, EDECK + 6), (x - 18, EDECK + (KEEL - EDECK) * q)], fill=(140, 200, 250, 255), width=10)
    if lights:
        for x in range(120, 960, 22):
            bd.rectangle([x, TOPD + 22, x + 6, TOPD + 28], fill=LIGHT + (200,))
    arr = np.asarray(body, np.float32)
    arr[..., 3] *= HMASK
    body = Image.fromarray(arr.astype(np.uint8))
    lay.alpha_composite(body)
    d = ImageDraw.Draw(lay, 'RGBA')
    d.polygon([(85, TOPD - 10), (990, TOPD - 25), (975, 760), (945, KEEL), (130, KEEL), (90, 840)], outline=(200, 205, 215, 255), width=4)
    if tears:
        for i in range(1, min(tears, 6) + 1):
            xl, xr = comp_x(i)
            xm = (xl + xr) / 2
            d.line([(xm - 16, 845 + (i % 2) * 8), (xm + 16, 838 + (i % 2) * 8)], fill=RED + (255,), width=6)
    if ang:
        lay = lay.rotate(-ang, center=(540, 780), resample=Image.BICUBIC)
    img = Image.new('RGB', (W, H), BG)
    sd = ImageDraw.Draw(img, 'RGBA')
    sd.rectangle([0, sea_y, W, 1300], fill=(14, 30, 52))
    img.paste(lay, (0, 0), lay)
    sd = ImageDraw.Draw(img, 'RGBA')
    sd.rectangle([0, sea_y, W, 1300], fill=(30, 80, 140, 70))
    sd.line([(0, sea_y), (W, sea_y)], fill=(150, 200, 240, 200), width=3)
    return img


def comp_numbers(d, upto, a=1.0, which=None):
    for i in range(1, NCOMP + 1):
        if i > upto:
            break
        xl, xr = comp_x(i)
        col = (AMBER if which and i in which else WHITE)
        d.text(((xl + xr) / 2, KEEL + 36), str(i), font=F_SMALL, fill=col + (int(255 * a),), anchor='mm')


# ---------- S4: 16 compartments, 4 can flood ----------
def s4(t):
    n = int(lerp(0, 16, ease(ramp(t, 0.0, 1.8))) + 0.5)
    q = ease(ramp(t, 2.3, 3.6))
    levels = [q * 0.85 if i < 4 else 0 for i in range(NCOMP)]
    img = schematic(t, levels, hl=set(range(1, n + 1)) if t < 2.2 else {1, 2, 3, 4})
    d = ImageDraw.Draw(img, 'RGBA')
    comp_numbers(d, n, which={1, 2, 3, 4} if t > 2.2 else None)
    d.text((960, 990), 'BOW →', font=F_SMALL, fill=GREY, anchor='rm')
    if t < 2.2:
        headline(d, t, f'{max(n, 1)} COMPARTMENTS', 'WATERTIGHT WALLS ACROSS THE HULL', 0.0, 120)
    else:
        headline(d, t, '4 FLOODED = OK', 'IT COULD STILL FLOAT', 2.2, 130, (120, 230, 140))
    top_label(img, 'THE "UNSINKABLE" DESIGN')
    return img

CAPS4 = [(0, 5.0, '16 watertight compartments. It could float with four flooded.', ['16', 'watertight', 'four'])]


# ---------- S5: at least five opened ----------
def s5(t):
    nt = int(lerp(0, 5, ease(ramp(t, 0.2, 2.0))) + 0.5)
    lv = []
    for i in range(NCOMP):
        if i < 5:
            lv.append(0.85 * ease(ramp(t, 0.4 + i * 0.35, 2.6 + i * 0.35)))
        else:
            lv.append(0)
    ang = 2.5 * ease(ramp(t, 2.6, 5.0))
    img = schematic(t, lv, tears=nt, ang=ang)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.8:
        headline(d, t, f'{max(nt, 1)} OPENED', 'THE ICE CUT INTO THE BOW COMPARTMENTS', 0.0, 150, RED)
    else:
        headline(d, t, 'AT LEAST 5', 'ONE MORE THAN IT COULD SURVIVE', 2.8, 150, RED)
    top_label(img, 'THE DAMAGE')
    return img

CAPS5 = [(0, 4.5, 'The ice opened at least five. One too many.', ['five.', 'too', 'many.'])]


# ---------- S6: no giant gash, six thin tears ----------
def plates(d, y0, y1, a=255):
    d.rectangle([60, y0, W - 60, y1], fill=(36, 40, 50, a))
    for x in range(60, W - 60, 160):
        d.line([(x, y0), (x, y1)], fill=(70, 76, 90, a), width=3)
        for y in range(y0 + 14, y1, 26):
            d.ellipse([x + 6, y - 4, x + 14, y + 4], fill=(95, 100, 112, a))
    for y in range(y0, y1, 110):
        d.line([(60, y), (W - 60, y)], fill=(70, 76, 90, a), width=3)


def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    plates(d, 640, 1130)
    if t < 2.2:
        gash = [(150, 900), (300, 860), (480, 880), (650, 850), (850, 880), (930, 900), (840, 930), (640, 915), (470, 945), (290, 925)]
        d.polygon(gash, fill=(5, 8, 14))
        d.line(gash + [gash[0]], fill=RED + (200,), width=4)
        xa = ramp(t, 1.4, 1.7)
        if xa > 0:
            d.line([(300, 700), (780, 1080)], fill=RED + (int(255 * xa),), width=14)
            d.line([(300, 1080), (780, 700)], fill=RED + (int(255 * xa),), width=14)
        headline(d, t, 'A HUGE GASH?', 'THE OLD STORY', 0.0, 140, GREY)
    else:
        tt = t - 2.2
        for i in range(6):
            a = ramp(tt, i * 0.25, i * 0.25 + 0.2)
            if a <= 0:
                continue
            x = 140 + i * 150
            y = 800 + (i % 3) * 90
            d.line([(x, y), (x + 95, y - 6)], fill=(5, 8, 14, int(255 * a)), width=9)
            d.line([(x, y + 6), (x + 95, y)], fill=RED + (int(220 * a),), width=3)
            d.text((x + 48, y + 40), str(i + 1), font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='mm')
        v = lerp(0, 12, ease(ramp(tt, 1.4, 2.4)))
        if tt < 1.4:
            headline(d, tt, '6 THIN TEARS', 'WHAT SONAR SURVEYS OF THE WRECK SHOWED', 0.0, 140)
        else:
            headline(d, tt, f'≈ {int(round(v))} SQ FT', 'ABOUT 1 M² IN ALL · SPREAD ALONG THE BOW', 1.4, 150)
    d.text((W / 2, 1180), 'STARBOARD HULL PLATES (SIMPLIFIED)', font=F_SMALL, fill=GREY, anchor='mm')
    top_label(img, 'THE SONAR SURPRISE')
    return img

CAPS6 = [(0, 5.5, 'No giant gash. Just six thin tears, about 12 square feet.', ['No', 'gash.', 'six', 'thin', '12'])]


# ---------- S7: the rivets ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    pop_t = 3.4
    sep = 60 * ease(ramp(t, pop_t, pop_t + 0.6))
    # two overlapping hull plates
    d.rectangle([80, 700 - sep * 0.3, 700, 800 - sep * 0.3], fill=(70, 76, 90))
    d.rectangle([380, 800 + sep * 0.7, 1000, 900 + sep * 0.7], fill=(58, 64, 78))
    cx = 540
    # rivet shank + heads
    head_dy = -260 * ease(ramp(t, pop_t, pop_t + 0.8))
    head_dx = 200 * ease(ramp(t, pop_t, pop_t + 0.8))
    d.rectangle([cx - 32, 700 - sep * 0.3, cx + 32, 900 + sep * 0.7 if t < pop_t else 860], fill=(150, 120, 95))
    # slag streaks inside the iron
    sl = ramp(t, 1.9, 2.3)
    for i in range(7):
        x = cx - 24 + i * 8
        d.line([(x, 715), (x + 3, 845)], fill=(60, 40, 30, int(220 * (0.4 + 0.6 * sl))), width=2 + (1 if sl > 0.5 else 0))
    hx, hy = cx + head_dx, 690 + head_dy - sep * 0.3
    d.pieslice([hx - 70, hy - 50, hx + 70, hy + 50], 180, 360, fill=(170, 138, 108))
    d.pieslice([cx - 70, 900 + sep * 0.7 - 50, cx + 70, 900 + sep * 0.7 + 50], 0, 180, fill=(150, 120, 95))
    if t > pop_t:
        # water jet through the gap
        arr = to_arr(img)
        glow(arr, cx, 800, 40, (255, 220, 180), 1.4 * (1 - ramp(t, pop_t, pop_t + 0.5)))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        rng = np.random.default_rng(int(t * 30))
        for _ in range(60):
            q = rng.uniform(0, 1)
            x = 700 + q * 330
            y = 800 + rng.normal(0, 8 + 22 * q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(150, 210, 255, 200))
        d.text((cx, 1060), 'HEAD SNAPS · PLATES PART · WATER IN', font=F_SMALL, fill=CYAN, anchor='mm')
    if t < 1.9:
        v = lerp(0, 3_000_000, ease(ramp(t, 0.0, 1.6)))
        headline(d, t, f'{int(v):,}', 'WROUGHT-IRON RIVETS HELD THE HULL', 0.0, 140)
    elif t < pop_t:
        headline(d, t, '3× THE SLAG', "OF TODAY'S ALLOWED LIMIT · BRITTLE IN THE COLD", 1.9, 150, RED)
        d.text((cx + 60, 780), '← SLAG STREAKS', font=F_SMALL, fill=RED, anchor='lm')
    else:
        headline(d, t, 'POP!', 'A LEADING THEORY · NIST TESTS, 1998', pop_t, 170, AMBER)
    top_label(img, 'THE RIVETS')
    return img

CAPS7 = [(0, 5.5, "Its iron rivets held three times today's allowed slag: brittle in the cold.", ['rivets', 'three', 'slag:', 'brittle'])]


# ---------- S8: bulkheads open at the top ----------
def s8(t):
    ang = lerp(2.5, 7.0, ease(ramp(t, 0, 6.0)))
    lv = [0.98] * 5 + [0.0] * 11
    spills = []
    for j, t0 in enumerate((1.6, 3.2, 4.6)):
        q = ease(ramp(t, t0, t0 + 1.4))
        if q > 0:
            lv[5 + j] = 0.98 * q
            if q < 1:
                spills.append((5 + j, min(1, q * 1.5)))
    img = schematic(t, lv, ang=ang, spill=spills, sea_y=int(lerp(790, 760, ramp(t, 0, 6))))
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 1.6:
        headline(d, t, 'OPEN AT THE TOP', 'THE WALLS STOPPED AT E DECK', 0.0, 130)
        d.text((80, 690), 'E DECK', font=F_SMALL, fill=AMBER, anchor='lm')
    else:
        n = 5 + sum(1 for t0 in (1.6, 3.2, 4.6) if t > t0 + 0.4)
        headline(d, t, f'{n} … {n + 1} …', 'WATER SPILLS OVER, WALL BY WALL', 1.6 if n == 5 else (3.2 if n == 6 else 4.6), 150, CYAN)
    top_label(img, 'THE FATAL DETAIL')
    return img

CAPS8 = [(0, 6.0, "Worse, the walls weren't sealed on top. Water spilled over.", ['sealed', 'top.', 'spilled'])]


# ---------- S9: 2:20 AM, breakup, the deep ----------
T9 = 3.2


def s9(t):
    if t < T9:
        wl = 1040
        img = night_sky(Image.new('RGB', (W, H), BG), t, wl)
        sea(img, t, wl)
        k = ease(ramp(t, 0.6, T9))
        crack = 0.45 < t
        lights = 0.0 if t > 0.5 else 1.0
        if not crack:
            lay = liner_layer(560, wl, 0.92, 12, t, lights)
            img.paste(lay, (0, 0), lay)
        else:
            stern = liner_layer(560 - 40 * k, wl - 30 + 60 * k, 0.92, lerp(12, -28, k), t, 0, clip=('stern', BREAK_X))
            bow = liner_layer(560 + 60 * k, wl + 380 * k, 0.92, lerp(12, 38, k), t, 0, clip=('bow', BREAK_X))
            img.paste(bow, (0, 0), bow)
            img.paste(stern, (0, 0), stern)
            if t < 0.9:
                arr = to_arr(img)
                glow(arr, 560 - 0.92 * 165, wl - 140, 60, (255, 200, 150), 1.6 * (1 - ramp(t, 0.45, 0.9)))
                img = to_img(arr)
        front_water(img, t, wl)
        d = ImageDraw.Draw(img, 'RGBA')
        label_box(d, 250, 540, 140)
        headline(d, t, '2:20 AM', 'IT BROKE IN TWO · MORE THAN 1,500 LIVES LOST', 0.0, 170)
        top_label(img, '15 APRIL 1912')
        return img
    tt = t - T9
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(220, 1300, 8):
        k = (y - 220) / 1080
        d.rectangle([0, y, W, y + 8], fill=(int(lerp(16, 3, k)), int(lerp(42, 6, k)), int(lerp(78, 14, k))))
    v = lerp(0, 3800, ease(ramp(tt, 0.0, 1.8)))
    # depth ruler
    for m in range(0, 4001, 500):
        y = 600 + m / 4000 * 560
        d.line([(110, y), (150, y)], fill=GREY, width=3)
        d.text((165, y), f'{m:,} m', font=F_SMALL, fill=GREY, anchor='lm')
    y = 600 + v / 4000 * 560
    d.polygon([(100, y), (70, y - 16), (70, y + 16)], fill=AMBER)
    # sea floor with the two halves
    fl = 1170
    d.polygon([(0, fl), (300, fl - 12), (700, fl + 6), (W, fl - 10), (W, 1300), (0, 1300)], fill=(46, 44, 40))
    a = ramp(tt, 1.6, 2.2)
    if a > 0:
        bow = liner_layer(500, fl - 8, 0.38, -3, 0, 0, clip=('bow', BREAK_X))
        stern = liner_layer(1010, fl - 4, 0.38, 8, 0, 0, clip=('stern', BREAK_X))
        for lay in (bow, stern):
            al = np.asarray(lay.split()[3], np.float32) * a
            lay.putalpha(Image.fromarray(al.astype(np.uint8)))
            img.paste(lay, (0, 0), lay)
        d = ImageDraw.Draw(img, 'RGBA')
        d.text((620, fl + 60), 'BOW', font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='mm')
        d.text((900, fl + 60), 'STERN', font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='mm')
    headline(d, tt, f'{int(round(v / 10) * 10):,} M', 'THE WRECK, FOUND IN 1985', 0.0, 160)
    top_label(img, 'THE DEEP NORTH ATLANTIC')
    return img

CAPS9 = [(0, 6.2, 'At 2:20 AM it broke in two and sank.', ['2:20', 'broke', 'two'])]


# ---------- S10: the answer, loop, end ----------
T_LOOP, T_END = 4.0, 9.6


def s10(t):
    if t < T_LOOP:
        lv = [0.98] * 7 + [0.5 * ease(ramp(t, 0, 4))] + [0] * 8
        img = schematic(t, lv, tears=5, ang=6.0, sea_y=770)
        d = ImageDraw.Draw(img, 'RGBA')
        d.rectangle([0, 0, W, 1300], fill=(7, 11, 20, 120))
        items = [('THIN TEARS', RED, 0.0), ('BRITTLE RIVETS', AMBER, 0.9), ('OPEN-TOP WALLS', CYAN, 1.8)]
        for i, (s, col, t0) in enumerate(items):
            a = ramp(t, t0, t0 + 0.25)
            if a <= 0:
                continue
            y = 300 + i * 150
            sc = 1 + 0.25 * (1 - ease(ramp(t, t0, t0 + 0.3)))
            f = font('InterDisplay-Black.otf', int(100 * sc))
            shadow_text(d, (W / 2, y), s, f, col, a)
        a = ramp(t, 2.7, 3.0)
        shadow_text(d, (W / 2, 790), '= UNDER 3 HOURS', font('InterDisplay-Black.otf', 90), WHITE, a)
        top_label(img, 'WHAT SANK IT')
        return img
    tt = t - T_LOOP
    img = sinking_scene(tt, 7.0, wl=1010, cx=540, s=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    end_a = 1 - ramp(t, T_END, T_END + 0.3)
    label_box(d, 250, 540, int(150 * end_a))
    f = fit_font(d, 'UNSINKABLE?', 940, 165)
    shadow_text(d, (W / 2, 355), 'UNSINKABLE?', f, WHITE, end_a)
    shadow_text(d, (W / 2, 475), 'RIVETS OR DESIGN?', font('InterDisplay-Black.otf', 70), AMBER, end_a * ramp(tt, 0.5, 0.8))
    top_label(img, 'RMS TITANIC · 1912', end_a)
    a2 = ramp(t, T_END + 0.3, T_END + 0.7)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, T_LOOP, 'Thin tears, brittle rivets, open-top walls.', ['tears,', 'rivets,', 'walls.']),
          (T_LOOP, 14.0, 'So what really sank the "unsinkable" Titanic so fast?', ['really', 'sank', '"unsinkable"', 'fast?'])]


SCENES = [
    ('s01', s1, 7.2, CAPS1),
    ('s02', s2, 6.2, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 4.5, CAPS5),
    ('s06', s6, 5.5, CAPS6),
    ('s07', s7, 5.5, CAPS7),
    ('s08', s8, 6.0, CAPS8),
    ('s09', s9, 6.2, CAPS9),
    ('s10', s10, 14.0, CAPS10),
]

OUTRO = 'Rivets, or design? Comment below, and follow for a new mystery every day.'

SPOKEN = {
    'The "unsinkable" Titanic sank in just 2 hours 40 minutes.': 'The unsinkable Titanic sank in just two hours and forty minutes.',
    '11:40 PM, 14 April 1912: an iceberg.': 'Eleven forty P M, April the fourteenth, nineteen twelve. An iceberg.',
    '16 watertight compartments. It could float with four flooded.': 'Sixteen watertight compartments. It could float with four flooded.',
    'No giant gash. Just six thin tears, about 12 square feet.': 'No giant gash. Just six thin tears, about twelve square feet.',
    'At 2:20 AM it broke in two and sank.': 'At two twenty A M, it broke in two, and sank.',
    'So what really sank the "unsinkable" Titanic so fast?': 'So what really sank the unsinkable Titanic so fast?',
}


def SFX(tr, G):
    tr.wind([(0, 0.35), (G('s02', 0), 0.2), (G('s03', 0), 0.35), (G('s04', 0), 0.15), (G('s08', 0), 0.2),
             (G('s09', 0), 0.4), (G('s09', 3.2), 0.15), (G('s10', 4.0), 0.35), (G('s10', 13.4), 0.15), (G('s10', 14.0), 0.0)])
    tr.waves(G('s01', 0.0), G('s01', 7.2), 0.35)
    tr.boom(G('s01', 0.0), 0.6, 3.0)
    tr.gurgle(G('s01', 0.5), G('s01', 7.2), 0.15)
    tr.boom(G('s01', 2.5), 0.35, 3.0)
    tr.boom(G('s01', 4.4), 0.3, 3.0)
    tr.boom(G('s02', 2.3), 0.5, 3.0)
    tr.waves(G('s03', 0.0), G('s03', 5.0), 0.25)
    tr.rumble(G('s03', 2.9), G('s03', 4.8), 0.3)
    tr.snaps(G('s03', 3.1), G('s03', 4.6), 25, 0.15)
    tr.gurgle(G('s04', 2.3), G('s04', 4.0), 0.2)
    tr.boom(G('s05', 0.2), 0.35, 2.0)
    tr.gurgle(G('s05', 0.4), G('s05', 4.5), 0.25)
    tr.boom(G('s06', 1.4), 0.35, 2.0)
    tr.snaps(G('s06', 2.2), G('s06', 3.8), 12, 0.2)
    tr.snaps(G('s07', 3.4), G('s07', 3.7), 4, 0.35)
    tr.whoosh(G('s07', 3.4), G('s07', 5.5), 0.3, 300, 2500)
    tr.gurgle(G('s08', 1.4), G('s08', 6.0), 0.3)
    tr.boom(G('s09', 0.45), 0.85, 4.0)
    tr.rumble(G('s09', 0.45), G('s09', 3.2), 0.4)
    tr.snaps(G('s09', 0.45), G('s09', 1.4), 30, 0.25)
    tr.gurgle(G('s09', 1.0), G('s09', 3.2), 0.3)
    tr.rumble(G('s09', 3.2), G('s09', 6.2), 0.2)
    tr.boom(G('s10', 2.7), 0.35, 2.0)
    tr.waves(G('s10', 4.0), G('s10', 14.0), 0.3)
    tr.boom(G('s10', 4.0), 0.55, 3.0)
