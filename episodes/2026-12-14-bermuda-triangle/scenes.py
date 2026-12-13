"""Episode: The Bermuda Triangle. What the shipping statistics really show.
Visuals: maps of the western Atlantic with the Triangle (Miami, Bermuda, San Juan), drawn aircraft and ship icons,
a generic drawn magazine page (not the real 1964 cover), a NOAA quote card, shipping-lane traffic, hurricane tracks,
the Gulf Stream, a world map of WWF's 2013 shipping-accident hotspots, and (if fetched) a NOAA satellite photo of
Hurricane Andrew and a NASA infrared image of the Gulf Stream (public domain). See photos/2026-12-14-bermuda-triangle.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 80, 70)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-14-bermuda-triangle')
PHOTO_HUR = os.path.join(PH, 'hurricane-andrew-1992.jpg')
if not os.path.exists(PHOTO_HUR):
    PHOTO_HUR = os.path.join(PH, 'hurricane-andrew-landfall.jpg')
PHOTO_GS = os.path.join(PH, 'gulf-stream-infrared.jpg')
HAS_HUR = os.path.exists(PHOTO_HUR) and os.environ.get('NO_HUR') is None
HAS_GS = os.path.exists(PHOTO_GS) and os.environ.get('NO_GS') is None

MIAMI = (-80.19, 25.76)
BERMUDA = (-64.78, 32.30)
SANJUAN = (-66.11, 18.47)
FTL = (-80.14, 26.12)
TRI = [MIAMI, BERMUDA, SANJUAN]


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


def P(cam, ll):
    x, y = cam.xy(*ll)
    return float(x), float(y)


def triangle(img, cam, t, fill_a=60, pulse=True, prog=1.0):
    """The Triangle drawn on a map: glow at corners, translucent red fill, outline (drawn up to prog)."""
    pts = [P(cam, c) for c in TRI]
    d = ImageDraw.Draw(img, 'RGBA')
    if prog >= 1:
        k = 0.75 + 0.25 * math.sin(t * 4) if pulse else 1
        d.polygon(pts, fill=RED + (int(fill_a * k),))
    segs = [(pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0])]
    for i, (a, b) in enumerate(segs):
        q = min(max(prog * 3 - i, 0), 1)
        if q > 0:
            e = (lerp(a[0], b[0], q), lerp(a[1], b[1], q))
            d.line([a, e], fill=RED + (235,), width=6)
    arr = to_arr(img)
    for (x, y) in pts:
        glow(arr, x, y, 14, RED, 1.2)
    return to_img(arr), pts


def plane(d, x, y, s=1.0, ang=0.0, col=(220, 225, 235), a=255):
    """Simple single-engine aircraft icon seen from above (an object, no people)."""
    c, sn = math.cos(ang), math.sin(ang)
    def R(px, py):
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    body = [R(30, 0), R(18, -5), R(-26, -4), R(-30, 0), R(-26, 4), R(18, 5)]
    wing = [R(10, -2), R(4, -34), R(-4, -34), R(-6, -2), R(-6, 2), R(-4, 34), R(4, 34), R(10, 2)]
    tail = [R(-22, -1), R(-28, -13), R(-32, -13), R(-30, 0), R(-32, 13), R(-28, 13), R(-22, 1)]
    for poly in (wing, tail, body):
        d.polygon(poly, fill=col + (a,))


def ship_icon(d, x, y, s=1.0, ang=0.0, col=(230, 235, 240), a=255):
    c, sn = math.cos(ang), math.sin(ang)
    pts = [(14, 0), (6, -5), (-12, -5), (-12, 5), (6, 5)]
    d.polygon([(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts], fill=col + (a,))


def stormy_sea_map(cam, t, flash=0.0):
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam, water=(9, 17, 31))
    if flash > 0:
        arr = to_arr(img)
        arr += np.array((140, 150, 175), np.float32) * flash
        img = to_img(arr)
    return img


def lightning(t, times):
    v = 0.0
    for t0 in times:
        if t0 <= t < t0 + 0.25:
            q = (t - t0) / 0.25
            v = max(v, (1 - q) * (0.6 + 0.4 * math.sin(q * 30)))
    return max(v, 0.0)


def corner_labels(d, pts, a=1.0):
    (mx, my), (bx, by), (sx, sy) = pts
    c = WHITE + (int(255 * a),)
    d.text((mx, my + 50), 'MIAMI', font=F_SMALL, fill=c, anchor='mm')
    d.text((bx - 20, by - 40), 'BERMUDA', font=F_SMALL, fill=c, anchor='rm')
    d.text((sx - 30, sy - 35), 'SAN JUAN', font=F_SMALL, fill=c, anchor='rm')


# ---------- S1: hook ----------
CAM1 = Cam(-72.5, 25.6, 44, cy=900)
VANISH = [(-74.5, 27.8, 0.8), (-70.0, 24.5, 1.9), (-68.5, 28.8, 3.0), (-76.0, 24.0, 3.8)]


def s1(t):
    fl = lightning(t, (1.25, 3.1))
    img = stormy_sea_map(CAM1, t, fl * 0.35)
    img, pts = triangle(img, CAM1, t, fill_a=80)
    d = ImageDraw.Draw(img, 'RGBA')
    for lon, lat, tv in VANISH:
        x, y = P(CAM1, (lon, lat))
        a = 1 - ramp(t, tv, tv + 0.5)
        if a > 0:
            ship_icon(d, x, y, 2.2, -0.3, a=int(255 * a))
        else:
            q = ramp(t, tv + 0.5, tv + 1.4)
            r = 10 + 60 * q
            d.ellipse([x - r, y - r, x + r, y + r], outline=WHITE + (int(200 * (1 - q)),), width=3)
    corner_labels(d, pts)
    label_box(d, 255, 510, 150)
    f = fit_font(d, 'CURSED WATERS?', 940, 150)
    shadow_text(d, (W / 2, 350), 'CURSED WATERS?', f, WHITE)
    shadow_text(d, (W / 2, 460), 'THE BERMUDA TRIANGLE', F_MED, AMBER)
    top_label(img, 'UNEXPLAINED FILES #20')
    return img

CAPS1 = [(0, 4.5, 'Do ships really vanish more often in the Bermuda Triangle?', ['vanish', 'Bermuda', 'Triangle?'])]


# ---------- S2: where it is, how big ----------
def s2(t):
    k = ease(ramp(t, 0.0, 5.0))
    cam = Cam(lerp(-74.0, -72.5, k), lerp(27.5, 25.6, k), lerp(34, 50, k), cy=820)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    img, pts = triangle(img, cam, t, fill_a=55, prog=ease(ramp(t, 0.2, 2.2)))
    d = ImageDraw.Draw(img, 'RGBA')
    for i, (name, (x, y), dy) in enumerate(zip(('MIAMI', 'BERMUDA', 'SAN JUAN · PUERTO RICO'), pts, (50, -45, 50))):
        a = ramp(t, 0.2 + i * 0.65, 0.5 + i * 0.65)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=WHITE + (int(255 * a),))
        d.text((x, y + dy), name, font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='mm')
    fx, fy = P(cam, (-78.5, 33.5))
    d.text((fx, fy), 'USA', font=F_LABEL, fill=GREY, anchor='mm')
    v = lerp(0, 500000, ease(ramp(t, 2.0, 4.0)))
    shadow_text(d, (W / 2, 330), f'{int(round(v / 1000) * 1000):,}', pop_font(t, 2.0, 140, 0.15), WHITE)
    shadow_text(d, (W / 2, 445), 'SQUARE MILES · ~1.3 MILLION KM²', F_LABEL, AMBER)
    top_label(img, 'NOT AN OFFICIAL NAME ON ANY MAP')
    return img

CAPS2 = [(0, 5.0, 'Miami, Bermuda, Puerto Rico: about 500,000 square miles of sea.', ['Miami,', 'Bermuda,', 'Puerto', 'Rico:', '500,000'])]


# ---------- S3: Flight 19 ----------
CAM3 = Cam(-77.5, 26.6, 95, cy=800)


def s3(t):
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, CAM3)
    d = ImageDraw.Draw(img, 'RGBA')
    fx, fy = P(CAM3, FTL)
    d.ellipse([fx - 9, fy - 9, fx + 9, fy + 9], fill=AMBER)
    d.text((fx + 10, fy + 150), 'FORT LAUDERDALE', font=F_SMALL, fill=WHITE, anchor='mm')
    d.line([(fx, fy + 12), (fx + 10, fy + 125)], fill=WHITE + (150,), width=2)
    bx, by = P(CAM3, (-77.8, 26.6))
    d.text((bx + 80, by + 230), 'BAHAMAS', font=F_LABEL, fill=GREY, anchor='mm')
    k = ease(ramp(t, 0.0, 4.2))
    fade = 1 - ramp(t, 3.2, 4.4)
    offs = [(0, 0), (-50, -40), (-50, 40), (-100, -80), (-100, 80)]
    hx = fx + 40 + 720 * k
    hy = fy + 60 * math.sin(k * 2.4)
    d.line([(fx, fy), (hx - 60, hy)], fill=CYAN + (int(110 * fade + 40),), width=3)
    for ox, oy in offs:
        plane(d, hx + ox, hy + oy, 1.0, 0.05, a=int(255 * fade))
    if fade < 1:
        r = 60 + 140 * (1 - fade)
        d.ellipse([hx - 50 - r, hy - r, hx - 50 + r, hy + r], outline=WHITE + (int(160 * fade),), width=3)
    shadow_text(d, (W / 2, 330), '5 DEC 1945', pop_font(t, 0.0, 140), WHITE)
    shadow_text(d, (W / 2, 445), 'FLIGHT 19 · 5 NAVY BOMBERS · 14 MEN', F_LABEL, AMBER)
    top_label(img, 'THE LEGEND BEGINS')
    return img

CAPS3 = [(0, 5.0, 'December 1945: five Navy bombers vanished off Florida.', ['five', 'bombers', 'vanished'])]


# ---------- S4: the rescue plane ----------
def s4(t):
    fl = lightning(t, (2.0,))
    img = stormy_sea_map(CAM3, t, fl * 0.5)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 0, W, H], fill=(0, 0, 0, 90))
    fx, fy = P(CAM3, FTL)
    k = ease(ramp(t, 0.0, 2.0))
    x, y = fx + 60 + 360 * k, fy - 160 + 40 * k
    a = 1 - ramp(t, 2.0, 2.2)
    if a > 0:
        plane(d, x, y, 3.0, 0.08, col=(235, 235, 240), a=int(255 * a))
    else:
        arr = to_arr(img)
        glow(arr, x, y, 40, (255, 200, 140), 1.6 * (1 - ramp(t, 2.2, 3.4)))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        q = ramp(t, 2.0, 3.5)
        r = 20 + 200 * q
        d.ellipse([x - r, y - r, x + r, y + r], outline=WHITE + (int(200 * (1 - q)),), width=4)
    if t < 2.0:
        shadow_text(d, (W / 2, 330), 'SAME DAY', pop_font(t, 0.0, 140), WHITE)
        shadow_text(d, (W / 2, 445), 'A RESCUE FLYING BOAT TAKES OFF', F_LABEL, AMBER)
    else:
        shadow_text(d, (W / 2, 330), '13 MORE', pop_font(t, 2.0, 160), WHITE)
        shadow_text(d, (W / 2, 445), 'NICKNAMED A "FLYING GAS TANK"', F_LABEL, AMBER)
    top_label(img, 'PBM MARINER')
    return img

CAPS4 = [(0, 4.0, 'Then a rescue plane was lost too.', ['rescue', 'lost'])]


# ---------- S5: 1964, a name ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.0, 0.8))
    sc = lerp(0.8, 1.0, k) + 0.03 * ramp(t, 0.8, 4.5)
    cx, cy = 540, 790
    pw, ph = 480 * sc, 600 * sc
    ang = lerp(-0.12, -0.04, k)
    def R(px, py):
        c, sn = math.cos(ang), math.sin(ang)
        return (cx + px * c - py * sn, cy + px * sn + py * c)
    d.polygon([R(-pw / 2 + 14, -ph / 2 + 14), R(pw / 2 + 14, -ph / 2 + 14), R(pw / 2 + 14, ph / 2 + 14), R(-pw / 2 + 14, ph / 2 + 14)], fill=(0, 0, 0, 140))
    d.polygon([R(-pw / 2, -ph / 2), R(pw / 2, -ph / 2), R(pw / 2, ph / 2), R(-pw / 2, ph / 2)], fill=(214, 200, 168))
    # headline block and column lines (generic page, not the real magazine)
    hx, hy = R(0, -ph / 2 + 110 * sc)
    d.text((hx, hy), 'BERMUDA', font=font('InterDisplay-Black.otf', int(64 * sc)), fill=(40, 30, 24), anchor='mm')
    hx, hy = R(0, -ph / 2 + 180 * sc)
    d.text((hx, hy), 'TRIANGLE', font=font('InterDisplay-Black.otf', int(64 * sc)), fill=(170, 40, 30), anchor='mm')
    # small triangle diagram on the page
    tri = [R(-110 * sc, 10 * sc), R(110 * sc, -60 * sc), R(70 * sc, 120 * sc)]
    d.polygon(tri, outline=(170, 40, 30), width=5)
    for i in range(7):
        y = 170 + i * 26
        a, b = R(-pw / 2 + 50 * sc, y * sc), R(pw / 2 - 50 * sc, y * sc)
        d.line([a, b], fill=(120, 108, 90), width=6)
    a = ramp(t, 2.2, 2.6)
    shadow_text(d, (W / 2, 330), '1964', pop_font(t, 0.0, 170), WHITE)
    shadow_text(d, (W / 2, 445), 'A MAGAZINE STORY GIVES IT A NAME', F_LABEL, AMBER)
    if a > 0:
        shadow_text(d, (W / 2, 1150), '1974: A BESTSELLER SPREADS THE LEGEND', F_LABEL, CYAN, a)
    top_label(img, 'HOW A LEGEND GROWS')
    return img

CAPS5 = [(0, 4.5, 'A 1964 magazine story named it. The legend grew.', ['1964', 'named', 'legend'])]


# ---------- S6: what NOAA says ----------
def s6(t):
    cam = Cam(-72.5, 25.6, 40, cy=820)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    img, pts = triangle(img, cam, t, fill_a=35, pulse=False)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 0, W, H], fill=(7, 11, 20, 110))
    label_box(d, 560, 1060, 190)
    q = ['"There is no evidence that', 'mysterious disappearances', 'occur with any greater', 'frequency in the Bermuda', 'Triangle than in any other', 'large, well-traveled area', 'of the ocean."']
    for i, line in enumerate(q):
        a = ramp(t, 0.3 + i * 0.18, 0.6 + i * 0.18)
        d.text((W / 2, 610 + i * 56), line, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='mm')
    d.text((W / 2, 1020), '— NOAA, US OCEAN SERVICE', font=F_SMALL, fill=CYAN, anchor='mm')
    st = ramp(t, 2.4, 2.7)
    if st > 0:
        sc = 1 + 0.6 * (1 - ease(st))
        f = font('InterDisplay-Black.otf', int(120 * sc))
        shadow_text(d, (W / 2, 360), 'NO EVIDENCE', f, (120, 230, 140), st)
    else:
        shadow_text(d, (W / 2, 360), 'THE DATA', pop_font(t, 0.0, 130), WHITE)
    top_label(img, 'WHAT THE SCIENTISTS SAY')
    return img

CAPS6 = [(0, 5.0, 'But NOAA finds no evidence ships vanish here more often.', ['NOAA', 'no', 'evidence'])]


# ---------- S7: traffic ----------
LANES = [
    [(-80.0, 24.6), (-79.9, 26.5), (-79.6, 29.0), (-78.0, 32.0), (-75.5, 35.2)],      # Florida Strait / Gulf Stream route
    [(-79.8, 26.0), (-72.0, 29.5), (-64.8, 32.4), (-55.0, 35.0)],                     # to Bermuda and Europe
    [(-74.0, 40.0), (-71.0, 30.0), (-68.0, 21.0), (-67.0, 17.0)],                     # New York to the Caribbean
    [(-75.0, 22.5), (-73.5, 20.4), (-72.0, 18.5)],                                    # Windward Passage
    [(-80.5, 24.0), (-77.0, 22.0), (-74.0, 20.6), (-70.0, 19.6), (-66.0, 18.3)],     # along the Greater Antilles
    [(-65.0, 18.5), (-62.0, 23.0), (-58.0, 30.0)],
    [(-81.0, 31.5), (-72.0, 27.0), (-66.5, 22.0)],
]


def lane_point(lane, q):
    segs = [(lane[i], lane[i + 1]) for i in range(len(lane) - 1)]
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
    tot = sum(lens); d = q * tot
    for (a, b), L in zip(segs, lens):
        if d <= L:
            k = d / L
            return (lerp(a[0], b[0], k), lerp(a[1], b[1], k)), math.atan2(-(b[1] - a[1]), b[0] - a[0])
        d -= L
    a, b = segs[-1]
    return b, math.atan2(-(b[1] - a[1]), b[0] - a[0])


def s7(t):
    cam = Cam(-71.5, 26.5, lerp(34, 40, ease(ramp(t, 0, 5))), cy=800)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    img, pts = triangle(img, cam, t, fill_a=30, pulse=False)
    d = ImageDraw.Draw(img, 'RGBA')
    n_on = int(lerp(3, 14, ease(ramp(t, 0.0, 3.0))))
    for li, lane in enumerate(LANES):
        xy = [P(cam, p) for p in lane]
        d.line(xy, fill=CYAN + (70,), width=3)
        for j in range(n_on):
            q = ((t * 0.06 * (1 + 0.15 * li)) + j / n_on + li * 0.13) % 1.0
            (lo, la), ang = lane_point(lane, q)
            x, y = P(cam, (lo, la))
            ship_icon(d, x, y, 1.3, ang, col=(235, 240, 245))
    shadow_text(d, (W / 2, 330), 'BUSY SEA', pop_font(t, 0.0, 150), WHITE)
    shadow_text(d, (W / 2, 445), 'MORE TRAFFIC → MORE ACCIDENTS', F_LABEL, AMBER, ramp(t, 1.5, 1.8))
    d.text((W / 2, 1150), 'SHIPPING ROUTES (ILLUSTRATIVE)', font=F_SMALL, fill=GREY, anchor='mm')
    top_label(img, 'ONE OF THE BUSIEST SEAS')
    return img

CAPS7 = [(0, 5.0, "It's one of the busiest seas on Earth. More traffic, more accidents.", ['busiest', 'traffic,', 'accidents.'])]


# ---------- S8: hurricanes and the Gulf Stream ----------
HURR = [
    [(-62, 15), (-66, 19), (-70, 23), (-74, 26), (-77, 29), (-77, 33)],
    [(-58, 18), (-63, 22), (-68, 25.5), (-71, 29), (-70, 34)],
    [(-65, 16), (-70, 20), (-75, 23.5), (-79, 25.5), (-82, 27)],
    [(-60, 22), (-64, 26), (-66, 30), (-64, 34)],
    [(-55, 20), (-62, 24), (-69, 27), (-74, 31), (-75, 35)],
]
GULF = [(-81.5, 23.8), (-80.0, 24.6), (-79.7, 26.5), (-79.6, 28.8), (-78.5, 31.0), (-76.0, 33.5), (-72.0, 35.8), (-66.0, 37.5)]


def swirl(d, x, y, r, t, a=1.0):
    for k in range(3):
        pts = []
        for i in range(40):
            th = i / 40 * 4.0 + k * 2.09 - t * 3
            rr = r * (0.15 + 0.85 * i / 40)
            pts.append((x + rr * math.cos(th), y + rr * math.sin(th)))
        d.line(pts, fill=WHITE + (int(200 * a),), width=5)


def s8(t):
    if t < 2.8 and HAS_HUR:
        img = photo(PHOTO_HUR, t, 2.8, zoom=(1.15, 1.45), pan=(0.62, 0.62, 0.68, 0.66), dim=0.9)
        d = ImageDraw.Draw(img, 'RGBA')
        label_box(d, 260, 500, 140)
        shadow_text(d, (W / 2, 340), 'HURRICANES', pop_font(t, 0.0, 140), WHITE)
        shadow_text(d, (W / 2, 450), 'MOST ATLANTIC STORMS PASS THROUGH', F_LABEL, AMBER)
        top_label(img, 'REAL PHOTO · HURRICANE ANDREW 1992')
        return img
    cam = Cam(-70.5, 26.5, 36, cy=800)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    img, pts = triangle(img, cam, t, fill_a=30, pulse=False)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.8:
        k = ease(ramp(t, 0.0, 2.6))
        for i, tr in enumerate(HURR):
            xy = [P(cam, p) for p in tr]
            m = max(2, int(len(xy) * min(1, k * 1.2 - i * 0.05) + 0.999))
            d.line(xy[:m], fill=WHITE + (150,), width=4)
            swirl(d, *xy[min(m, len(xy)) - 1], 26, t)
        shadow_text(d, (W / 2, 340), 'HURRICANES', pop_font(t, 0.0, 140), WHITE)
        shadow_text(d, (W / 2, 450), 'MOST ATLANTIC STORMS PASS THROUGH', F_LABEL, AMBER)
        top_label(img, 'STORM TRACKS (ILLUSTRATIVE)')
        return img
    tt = t - 2.8
    if HAS_GS:
        img = photo(PHOTO_GS, tt, 2.7, zoom=(1.0, 1.08), pan=(0.4, 0.55, 0.45, 0.5), dim=0.9)
        d = ImageDraw.Draw(img, 'RGBA')
        label_box(d, 260, 500, 140)
        shadow_text(d, (W / 2, 340), 'GULF STREAM', pop_font(tt, 0.0, 140), WHITE)
        shadow_text(d, (W / 2, 450), 'A FAST CURRENT THAT SCATTERS WRECKAGE', F_LABEL, AMBER)
        top_label(img, 'REAL IMAGE · WARM WATER IN RED')
        return img
    xy = [P(cam, p) for p in GULF]
    d.line(xy, fill=(255, 120, 60, 200), width=26)
    for j in range(8):
        q = ((tt * 0.35) + j / 8) % 1.0
        i = int(q * (len(xy) - 1)); f = q * (len(xy) - 1) - i
        x = lerp(xy[i][0], xy[i + 1][0], f); y = lerp(xy[i][1], xy[i + 1][1], f)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=WHITE)
    shadow_text(d, (W / 2, 340), 'GULF STREAM', pop_font(tt, 0.0, 140), WHITE)
    shadow_text(d, (W / 2, 450), 'A FAST CURRENT THAT SCATTERS WRECKAGE', F_LABEL, AMBER)
    top_label(img, 'THE GULF STREAM (SIMPLIFIED)')
    return img

CAPS8 = [(0, 5.5, 'Most Atlantic hurricanes cross it. The Gulf Stream can scatter wreckage.', ['hurricanes', 'Gulf', 'Stream', 'wreckage.'])]


# ---------- S9: WWF 2013, the real danger zones ----------
HOT = [((112.0, 10.0), '1', 'SOUTH CHINA SEA · EAST INDIES'), ((28.0, 37.5), '2', 'E. MEDITERRANEAN · BLACK SEA'), ((2.0, 56.5), '3', 'NORTH SEA · BRITISH ISLES')]


def s9(t):
    cam = Cam(10.0, 22.0, 3.25, cy=800)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    arr = to_arr(img)
    for i, ((lo, la), n, name) in enumerate(HOT):
        a = ramp(t, 0.3 + i * 0.5, 0.6 + i * 0.5)
        x, y = P(cam, (lo, la))
        glow(arr, x, y, 22, AMBER, 1.5 * a)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for i, ((lo, la), n, name) in enumerate(HOT):
        a = ramp(t, 0.3 + i * 0.5, 0.6 + i * 0.5)
        x, y = P(cam, (lo, la))
        d.ellipse([x - 22, y - 22, x + 22, y + 22], outline=AMBER + (int(255 * a),), width=4)
        d.text((x, y), n, font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='mm')
        d.text((110, 1000 + i * 46), f'{n}  {name}', font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='lm')
    # the Triangle: not on the list
    bx, by = P(cam, (-71.0, 25.5))
    pts = [P(cam, c) for c in TRI]
    d.polygon(pts, fill=RED + (120,))
    xa = ramp(t, 2.4, 2.7)
    if xa > 0:
        r = 34
        d.line([(bx - r, by - r), (bx + r, by + r)], fill=RED + (int(255 * xa),), width=8)
        d.line([(bx - r, by + r), (bx + r, by - r)], fill=RED + (int(255 * xa),), width=8)
        d.text((bx, by + 60), 'BERMUDA TRIANGLE', font=F_SMALL, fill=RED + (int(255 * xa),), anchor='mm')
        d.text((bx, by + 96), 'NOT ON THE LIST', font=F_SMALL, fill=RED + (int(255 * xa),), anchor='mm')
    if t < 2.4:
        shadow_text(d, (W / 2, 330), 'DANGER ZONES', pop_font(t, 0.0, 130), WHITE)
        shadow_text(d, (W / 2, 445), "WWF STUDY OF SHIPPING ACCIDENTS · 2013", F_LABEL, AMBER)
    else:
        shadow_text(d, (W / 2, 330), 'NOT LISTED', pop_font(t, 2.4, 150), WHITE)
        shadow_text(d, (W / 2, 445), '293 ACCIDENTS IN #1 SINCE 1999', F_LABEL, AMBER)
    top_label(img, 'WHERE SHIPS ARE REALLY LOST')
    return img

CAPS9 = [(0, 5.0, 'A 2013 WWF list of the most dangerous seas left it off.', ['2013', 'WWF', 'dangerous', 'off.'])]


# ---------- S10: Lloyd's, loop, end ----------
T_LOOP, T_END = 4.6, 9.4


def s10(t):
    if t < T_LOOP:
        cam = Cam(-72.5, 25.6, lerp(40, 46, ease(t / T_LOOP)), cy=820)
        img = Image.new('RGB', (W, H), BG)
        draw_map(img, cam)
        img, pts = triangle(img, cam, t, fill_a=40, pulse=False)
        d = ImageDraw.Draw(img, 'RGBA')
        # an insurance-rate gauge that stays at "normal"
        x0, x1, y = 140, 940, 1080
        d.rounded_rectangle([x0, y - 22, x1, y + 22], radius=22, fill=(20, 28, 44), outline=(70, 86, 116), width=3)
        for i, (lab, col) in enumerate((('LOW', (110, 220, 140)), ('NORMAL', CYAN), ('HIGH', RED))):
            d.text((x0 + (x1 - x0) * (i + 0.5) / 3, y + 60), lab, font=F_SMALL, fill=col, anchor='mm')
        v = 0.5 + 0.03 * math.sin(t * 5) if t > 1.2 else lerp(0, 0.5, ease(ramp(t, 0, 1.2)))
        px = x0 + (x1 - x0) * v
        d.polygon([(px, y - 30), (px - 18, y - 62), (px + 18, y - 62)], fill=WHITE)
        shadow_text(d, (W / 2, 330), "LLOYD'S OF LONDON", fit_font(d, "LLOYD'S OF LONDON", 940, 120), WHITE)
        shadow_text(d, (W / 2, 445), 'NOT AN ESPECIALLY HAZARDOUS AREA', F_LABEL, AMBER, ramp(t, 1.0, 1.3))
        top_label(img, 'THE INSURERS')
        return img
    tt = t - T_LOOP
    fl = lightning(tt, (0.6, 2.6))
    img = stormy_sea_map(CAM1, tt, fl * 0.35)
    img, pts = triangle(img, CAM1, tt, fill_a=80)
    d = ImageDraw.Draw(img, 'RGBA')
    end_a = 1 - ramp(t, T_END, T_END + 0.3)
    corner_labels(d, pts, end_a)
    label_box(d, 235, 540, int(150 * end_a))
    f = fit_font(d, 'CURSED WATERS?', 940, 150)
    shadow_text(d, (W / 2, 330), 'CURSED WATERS?', f, WHITE, end_a)
    shadow_text(d, (W / 2, 460), 'OR JUST A BUSY SEA?', font('InterDisplay-Black.otf', 86), AMBER, end_a * ramp(tt, 0.6, 0.9))
    top_label(img, 'THE BERMUDA TRIANGLE', end_a)
    a2 = ramp(t, T_END + 0.3, T_END + 0.7)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, T_LOOP, "Even Lloyd's of London doesn't rate it extra risky.", ["Lloyd's", 'London', 'risky.']),
          (T_LOOP, 13.6, 'So: cursed waters, or just a busy sea?', ['cursed', 'busy', 'sea?'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 5.0, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 4.0, CAPS4),
    ('s05', s5, 4.5, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 5.0, CAPS7),
    ('s08', s8, 5.5, CAPS8),
    ('s09', s9, 5.0, CAPS9),
    ('s10', s10, 13.6, CAPS10),
]

OUTRO = 'Cursed, or just busy? Comment below, and follow for a new mystery every day.'

SPOKEN = {
    'Miami, Bermuda, Puerto Rico: about 500,000 square miles of sea.': 'Miami, Bermuda, Puerto Rico. About five hundred thousand square miles of sea.',
    'December 1945: five Navy bombers vanished off Florida.': 'December, nineteen forty-five. Five Navy bombers vanished off Florida.',
    'A 1964 magazine story named it. The legend grew.': 'A nineteen sixty-four magazine story named it. The legend grew.',
    'But NOAA finds no evidence ships vanish here more often.': 'But Noah finds no evidence ships vanish here more often.',
    'A 2013 WWF list of the most dangerous seas left it off.': 'A twenty thirteen W W F list of the most dangerous seas left it off.',
}


def SFX(tr, G):
    tr.wind([(0, 0.4), (G('s02', 0), 0.3), (G('s04', 0), 0.45), (G('s05', 0), 0.2), (G('s06', 0), 0.25),
             (G('s08', 0), 0.45), (G('s09', 0), 0.25), (G('s10', 4.6), 0.4), (G('s10', 13.1), 0.2), (G('s10', 13.6), 0.0)])
    tr.waves(G('s01', 0.0), G('s02', 5.0), 0.35)
    tr.boom(G('s01', 0.0), 0.7, 3.0)
    tr.boom(G('s01', 1.25), 0.55, 4.0)
    tr.boom(G('s01', 3.1), 0.5, 4.0)
    tr.whoosh(G('s03', 0.0), G('s03', 4.0), 0.18, 200, 900)
    tr.waves(G('s03', 0.0), G('s04', 4.0), 0.2)
    tr.boom(G('s04', 2.0), 0.6, 4.0)
    tr.rumble(G('s04', 2.0), G('s04', 4.0), 0.25)
    tr.whoosh(G('s05', 0.0), G('s05', 0.8), 0.2, 400, 3000)
    tr.boom(G('s06', 2.4), 0.35, 2.0)
    tr.waves(G('s07', 0.0), G('s07', 5.0), 0.3)
    tr.rumble(G('s08', 0.0), G('s08', 2.8), 0.3)
    tr.whoosh(G('s08', 0.0), G('s08', 2.8), 0.25, 150, 1200)
    tr.waves(G('s08', 2.8), G('s08', 5.5), 0.4)
    tr.boom(G('s09', 2.4), 0.4, 2.0)
    tr.waves(G('s10', 0.0), G('s10', 13.6), 0.25)
    tr.boom(G('s10', 4.6), 0.55, 3.0)
    tr.boom(G('s10', 5.2), 0.45, 4.0)
    tr.boom(G('s10', 7.2), 0.4, 4.0)
