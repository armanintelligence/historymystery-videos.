"""Episode: Stonehenge and the winter solstice. Stonehenge was set up to frame the sunset on the shortest
day of the year (and the midsummer sunrise the other way). Why that day?
Visuals: a real winter-afternoon sunset photo at Stonehenge (cropped so no visitor or bird is in frame),
a real-coastline map of Britain, a simplified plan with the solstice axis, an illustration of the midwinter
sunset between the uprights of the tallest trilithon, a diagram of the natural periglacial ridges under the
Avenue, a real close-up photo of the sarsens, a map of where the stones came from, a simplified local map
with Durrington Walls, and a diagram of the 2026 Bulford posts.
No people, animals or birds. No music.
Facts: English Heritage (Celestial Stonehenge; What is the winter solstice; Understanding Stonehenge;
origin of the sarsens, 2020), UCL (Altar Stone from Scotland, Aug 2024; unification study, Dec 2024),
NPR (2020 sarsen study), National Geographic and Archaeology magazine (Bulford posts, June 2026)."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *

RED = (255, 80, 70)
STONE = (150, 146, 134)
STONE_D = (92, 90, 84)
SUN = (255, 196, 92)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-21-stonehenge')
PHOTO_SUNSET = os.path.join(PH, 'stonehenge-sunset-crop.jpg')
PHOTO_CLOSE = os.path.join(PH, 'stonehenge-closeup.jpg')

STONEHENGE = (-1.826, 51.179)
PRESELI = (-4.75, 51.96)
ORCADIAN = (-3.3, 58.2)
WEST_WOODS = (-1.77, 51.40)

AX = (math.sin(math.radians(50)), -math.cos(math.radians(50)))  # solstice axis, towards the NE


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
        fs = F_LABEL if d.textlength(sub, font=F_LABEL) < 900 else F_SMALL
        shadow_text(d, (W / 2, y + 115), sub, fs, sub_col, a)


def ring(d, x, y, t, col=CYAN, r0=18, a=1.0):
    r = r0 + 4 * math.sin(t * 6)
    d.ellipse([x - r, y - r, x + r, y + r], outline=col + (int(255 * a),), width=6)
    rr = r0 + 40 * ((t * 1.2) % 1)
    d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col + (int(200 * a * (1 - (t * 1.2) % 1)),), width=3)


def sun_icon(d, x, y, r, col=SUN, a=1.0, half=False):
    A = int(255 * a)
    for k in range(12):
        ang = k * math.pi / 6
        if half and math.sin(ang) > 0.05:
            continue
        d.line([(x + math.cos(ang) * (r + 8), y + math.sin(ang) * (r + 8)), (x + math.cos(ang) * (r + 22), y + math.sin(ang) * (r + 22))], fill=col + (A,), width=4)
    if half:
        d.pieslice([x - r, y - r, x + r, y + r], 180, 360, fill=col + (A,))
        d.line([(x - r - 26, y), (x + r + 26, y)], fill=col + (A,), width=3)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (A,))


# ---------- S1: hook (real photo) ----------
def sunset_photo(t, dur, zoom, pan, dim=0.95):
    return photo(PHOTO_SUNSET, t, dur, zoom=zoom, pan=pan, top=560, bottom=1300, dim=dim, fade=160)


def s1(t):
    img = sunset_photo(t, 5.0, (1.0, 1.12), (0.48, 0.45, 0.48, 0.42))
    d = ImageDraw.Draw(img, 'RGBA')
    label_box(d, 220, 500, 170)
    if t < 2.6:
        headline(d, t, 'ONE SUNSET A YEAR', 'STONEHENGE WAS BUILT TO FRAME IT', -1.0, 150, y=320)  # no pop: readable on frame 1
    else:
        headline(d, t, 'THE SHORTEST DAY', 'THE WINTER SOLSTICE SUNSET', 2.6, 140, AMBER, y=320, big_col=SUN)
    d.text((W / 2, 1185), 'REAL PHOTO · STONEHENGE AT SUNSET', font=F_SMALL, fill=(255, 255, 255, 170), anchor='mm')
    top_label(img, 'UNEXPLAINED FILES #27')
    return img

CAPS1 = [(0, 5.0, 'Stonehenge was built to frame one sunset, on the shortest day.', ['frame', 'one', 'sunset,', 'shortest'])]


# ---------- S2: where and when (real coastline map) ----------
def s2(t):
    img = Image.new('RGB', (W, H), BG)
    k = ease(ramp(t, 0, 4.2))
    cam = Cam(lerp(-2.6, -1.9, k), lerp(52.6, 51.3, k), lerp(75, 330, k), cy=860)
    draw_map(img, cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*STONEHENGE)
    a = ramp(t, 0.4, 0.8)
    ring(d, x, y, t, AMBER, 24, a)
    d.text((x + 50, y - 6), 'STONEHENGE', font=F_MED, fill=WHITE + (int(255 * a),), anchor='lm' if x < 600 else 'rm')
    d.text((x + 50, y + 56), 'WILTSHIRE, ENGLAND', font=F_LABEL, fill=CYAN + (int(255 * a),), anchor='lm' if x < 600 else 'rm')
    label_box(d, 220, 500, 160)
    yr = int(lerp(1, 2500, ease(ramp(t, 0.3, 3.2))))
    f = font('InterDisplay-Black.otf', 170)
    shadow_text(d, (W / 2, 320), f'{yr} BC', f, AMBER)
    shadow_text(d, (W / 2, 445), 'THE GIANT STONES GO UP · ABOUT 4,500 YEARS AGO', F_SMALL, WHITE)
    top_label(img, 'THE MONUMENT')
    return img

CAPS2 = [(0, 5.5, 'Its giant stones went up around 2500 BC.', ['giant', '2500', 'BC.'])]


# ---------- S3: the solstice axis (plan) ----------
def plan(d, cx, cy, R, a=1.0, axis=1.0, t=0.0, avenue=True, horseshoe=True):
    A = int(255 * a)
    def P(u, v):  # u along the axis (towards NE), v across it
        return (cx + u * AX[0] - v * AX[1], cy + u * AX[1] + v * AX[0])
    if avenue:
        for v in (-0.16, 0.16):
            d.line([P(R * 1.05, v * R), P(R * 2.4, v * R)], fill=(120, 150, 110, int(A * 0.8)), width=5)
    # sarsen circle: 30 uprights
    for i in range(30):
        ang = 2 * math.pi * i / 30
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=STONE + (A,))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=STONE + (int(A * 0.6),), width=4)
    if horseshoe:
        # five trilithons in a horseshoe open to the NE; the tallest at the SW end of the axis
        for j, s in enumerate((-2, -1, 0, 1, 2)):
            ang = math.radians(s * 38)
            u, v = -0.62 * R * math.cos(ang), 0.5 * R * math.sin(ang)
            big = s == 0
            hw, hh = (40, 16) if big else (32, 13)
            x, y = P(u, v)
            ca, sa = math.cos(ang), math.sin(ang)
            pts = []
            for du, dv in ((-hh, -hw), (hh, -hw), (hh, hw), (-hh, hw)):
                ru, rv = du * ca - dv * sa * 0.5, dv * ca + du * sa * 0.5
                pts.append(P(u + ru, v + rv))
            d.polygon(pts, fill=(AMBER if big else (190, 182, 160)) + (A,))
        # the Altar Stone, lying across the axis in front of the tallest trilithon
        pts = [P(-0.44 * R + du, dv) for du, dv in ((-8, -34), (8, -34), (8, 34), (-8, 34))]
        d.polygon(pts, fill=(170, 110, 90, A))
    hx, hy = P(R * 1.75, 0.06 * R)
    d.ellipse([hx - 16, hy - 16, hx + 16, hy + 16], fill=STONE + (A,))
    if axis > 0:
        e1 = P(R * 2.0 * axis, 0)
        e2 = P(-R * 1.4 * axis, 0)
        d.line([P(0, 0), e1], fill=SUN + (A,), width=6)
        d.line([P(0, 0), e2], fill=(255, 120, 60, A), width=6)
    return P


def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    rot = lerp(-8, 0, ease(ramp(t, 0, 1.2)))
    R = lerp(165, 175, ease(t / 6.5))
    cx, cy = 470, 990
    ax = ease(ramp(t, 0.5, 1.8))
    P = plan(d, cx, cy, R, 1.0, ax, t)
    a1 = ramp(t, 1.4, 1.8)
    x1, y1 = P(R * 2.0, 0)
    sun_icon(d, x1, y1, 30, SUN, a1, half=True)
    d.text((x1 + 70, y1 - 20), 'MIDSUMMER', font=F_LABEL, fill=SUN + (int(255 * a1),), anchor='lm')
    d.text((x1 + 70, y1 + 24), 'SUNRISE', font=F_LABEL, fill=SUN + (int(255 * a1),), anchor='lm')
    a2 = ramp(t, 3.3, 3.7)
    x2, y2 = P(-R * 1.4, 0)
    sun_icon(d, x2, y2, 30, (255, 120, 60), a2, half=True)
    d.text((60, 1040), 'MIDWINTER', font=F_LABEL, fill=(255, 140, 80, int(255 * a2)), anchor='lm')
    d.text((60, 1084), 'SUNSET', font=F_LABEL, fill=(255, 140, 80, int(255 * a2)), anchor='lm')
    # north arrow
    d.line([(990, 1080), (990, 1000)], fill=WHITE, width=5)
    d.polygon([(990, 980), (976, 1008), (1004, 1008)], fill=WHITE)
    d.text((990, 1110), 'N', font=F_LABEL, fill=WHITE, anchor='mm')
    label_box(d, 220, 500, 155)
    if t < 3.3:
        headline(d, t, 'ONE AXIS', 'NORTH-EAST: MIDSUMMER SUNRISE', 0.0, 160, SUN, y=320, big_col=WHITE)
    else:
        headline(d, t, 'TWO SOLSTICES', 'SOUTH-WEST: MIDWINTER SUNSET', 3.3, 150, (255, 140, 80), y=320, big_col=AMBER)
    d.text((W - 90, 560), 'PLAN · SIMPLIFIED', font=F_SMALL, fill=GREY, anchor='rm')
    top_label(img, 'THE DESIGN')
    return img

CAPS3 = [(0, 6.5, 'One axis: midsummer sunrise one way, midwinter sunset the other.', ['axis:', 'midsummer', 'midwinter'])]


# ---------- S4: midwinter sunset between the tallest trilithon (illustration) ----------
def upright(d, x0, top, base, w, col, a=255, outline_only=False):
    pts = [(x0, base), (x0 + 6, top + 14), (x0 + 18, top), (x0 + w - 16, top + 4), (x0 + w - 4, top + 18), (x0 + w, base)]
    if outline_only:
        for i in range(len(pts) - 1):
            if i % 1 == 0:
                d.line([pts[i], pts[i + 1]], fill=col + (a,), width=4)
        d.line([pts[-1], pts[0]], fill=col + (a,), width=4)
    else:
        d.polygon(pts, fill=col + (a,))


def midwinter_view(t, fallen=0.0):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    for y in range(160, 1060, 6):
        k = (y - 160) / 900
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(20, 235, k ** 1.6)), int(lerp(22, 120, k ** 1.6)), int(lerp(48, 70, k ** 1.6))))
    arr = to_arr(img)
    sy = lerp(880, 975, ease(t / 6.0))
    glow(arr, 540, sy, 220, (255, 140, 60), 0.55)
    glow(arr, 540, sy, 70, (255, 220, 150), 1.0)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([540 - 48, sy - 48, 540 + 48, sy + 48], fill=(255, 236, 190))
    # horizon and ground
    d.polygon([(0, 1010), (300, 1000), (700, 1008), (W, 996), (W, 1300), (0, 1300)], fill=(22, 26, 24))
    # side stones of the circle, in silhouette
    for x0, top, w in ((-40, 720, 150), (130, 780, 120), (840, 770, 130), (990, 700, 150)):
        upright(d, x0, top, 1080, w, (30, 30, 34))
    d.rectangle([-40, 690, 250, 740], fill=(30, 30, 34))
    d.rectangle([830, 680, W + 40, 730], fill=(30, 30, 34))
    # the tallest trilithon: two uprights and a lintel, a narrow gap in the middle
    upright(d, 330, 520, 1100, 175, (40, 38, 40))
    if fallen < 1:
        upright(d, 575, 520, 1100, 175, (40, 38, 40), int(255 * (1 - fallen)))
        d.rectangle([318, 470, 762, 528], fill=(40, 38, 40, int(255 * (1 - fallen))))
    if fallen > 0:
        upright(d, 575, 520, 1100, 175, RED, int(230 * fallen), outline_only=True)
        d.rectangle([318, 470, 762, 528], outline=RED + (int(230 * fallen),), width=4)
        d.text((662, 820), 'FALLEN', font=F_LABEL, fill=RED + (int(255 * fallen),), anchor='mm')
    # the Altar Stone, lying in front
    d.polygon([(380, 1120), (700, 1120), (730, 1155), (350, 1155)], fill=(64, 52, 48))
    d.text((540, 1190), 'ALTAR STONE', font=F_SMALL, fill=(255, 200, 150), anchor='mm')
    return img, d


def s4(t):
    fallen = ease(ramp(t, 3.4, 4.2))
    img, d = midwinter_view(t, fallen)
    label_box(d, 220, 470, 165)
    if t < 3.4:
        headline(d, t, 'THE TALLEST STONES', 'THE SUN SET BETWEEN THEM · MIDWINTER', 0.0, 130, y=310)
    else:
        headline(d, t, 'ONE HAS FALLEN', 'SO THE FRAME IS BROKEN TODAY', 3.4, 140, WHITE, y=310, big_col=RED)
    d.text((W / 2, 505), 'ILLUSTRATION · LOOKING SOUTH-WEST', font=F_SMALL, fill=(255, 255, 255, 170), anchor='mm')
    top_label(img, 'THE MIDWINTER SUNSET')
    return img

CAPS4 = [(0, 6.0, 'On the shortest day, the sun set between its two tallest stones.', ['shortest', 'between', 'tallest'])]


# ---------- S5: natural ridges under the Avenue (diagram) ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # grassland block
    d.rectangle([40, 560, W - 40, 1270], fill=(38, 58, 40))
    cx, cy, R = 300, 1100, 90
    # natural ridges (periglacial stripes) parallel to the solstice axis
    k = ease(ramp(t, 0.2, 1.6))
    for i in range(-7, 8):
        off = i * 46
        x0, y0 = cx - off * AX[1], cy + off * AX[0]
        L = 1400 * k
        p0 = (x0 - AX[0] * 300, y0 - AX[1] * 300)
        p1 = (x0 + AX[0] * (L - 300), y0 + AX[1] * (L - 300))
        d.line([p0, p1], fill=(190, 196, 160, 120), width=12)
    # mask edges
    d.rectangle([0, 500, 40, 1300], fill=BG); d.rectangle([W - 40, 500, W, 1300], fill=BG)
    d.rectangle([0, 1270, W, 1300], fill=BG); d.rectangle([0, 500, W, 560], fill=BG)
    # the Avenue banks along the ridges
    a = ramp(t, 1.6, 2.2)
    for v in (-55, 55):
        p0 = (cx + AX[0] * 100 - v * AX[1], cy + AX[1] * 100 + v * AX[0])
        p1 = (cx + AX[0] * 560 - v * AX[1], cy + AX[1] * 560 + v * AX[0])
        d.line([p0, p1], fill=AMBER + (int(255 * a),), width=7)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=STONE, width=10)
    d.rounded_rectangle([cx - 125, cy - 146, cx + 125, cy - 98], radius=12, fill=(0, 0, 0, 150))
    d.text((cx, cy - 122), 'STONEHENGE', font=F_LABEL, fill=WHITE, anchor='mm')
    ex, ey = cx + AX[0] * 560, cy + AX[1] * 560
    if a > 0:
        d.rounded_rectangle([ex - 330, ey - 24, ex - 90, ey + 24], radius=12, fill=(0, 0, 0, int(150 * a)))
        d.text((ex - 210, ey), 'THE AVENUE', font=F_LABEL, fill=AMBER + (int(255 * a),), anchor='mm')
    a2 = ramp(t, 2.6, 3.0)
    sun_icon(d, ex + 110, ey - 90, 32, SUN, a2, half=True)
    d.rounded_rectangle([80, 586, 520, 634], radius=12, fill=(0, 0, 0, 150))
    d.text((100, 610), 'NATURAL RIDGES (ICE AGE)', font=F_SMALL, fill=(220, 224, 190), anchor='lm')
    label_box(d, 220, 500, 160)
    if t < 3.0:
        headline(d, t, 'NATURE DREW IT?', 'NATURAL RIDGES RUN ON THE SOLSTICE LINE', 0.0, 140, y=320, big_col=CYAN)
    else:
        headline(d, t, 'WHY BUILD HERE', 'MAYBE THE LAND ALREADY POINTED AT THE SUN', 3.0, 140, AMBER, y=320)
    d.text((W - 90, 1200), 'DIAGRAM · NOT TO SCALE', font=F_SMALL, fill=(255, 255, 255, 170), anchor='rm')
    top_label(img, 'A STRANGE COINCIDENCE')
    return img

CAPS5 = [(0, 6.0, 'Strangely, natural ridges in the ground already ran along that same line.', ['natural', 'ridges', 'same', 'line.'])]


# ---------- S6: the sarsens (real photo) ----------
S6_ARGS = dict(zoom=(1.0, 1.2), pan=(0.62, 0.5, 0.82, 0.4), top=200, bottom=1300)


def s6(t):
    img = photo(PHOTO_CLOSE, t, 6.0, dim=0.82, **S6_ARGS)
    d = ImageDraw.Draw(img, 'RGBA')
    label_box(d, 240, 520, 165)
    if t < 3.0:
        n = int(20 * ease(ramp(t, 0.2, 1.8)))
        f = font('InterDisplay-Black.otf', 160)
        shadow_text(d, (W / 2, 340), f'{n} TONNES', f, AMBER)
        shadow_text(d, (W / 2, 460), 'A TYPICAL SARSEN · UP TO 7 METRES TALL', F_LABEL, WHITE)
    else:
        headline(d, t, '15 MILES', 'HAULED FROM WEST WOODS, TO THE NORTH', 3.0, 170, CYAN, y=335, big_col=WHITE)
    top_label(img, 'REAL PHOTO · THE SARSENS')
    return img

CAPS6 = [(0, 6.0, 'Its giant sarsens, about 20 tonnes each, were hauled 15 miles.', ['20', 'tonnes', '15', 'miles.'])]


# ---------- S7: where the stones came from (map of Britain) ----------
def arc_pts(a, b, q, bulge=60):
    pts = []
    for i in range(41):
        k = i / 40 * q
        x = lerp(a[0], b[0], k); y = lerp(a[1], b[1], k)
        nx, ny = -(b[1] - a[1]), (b[0] - a[0])
        L = math.hypot(nx, ny) or 1
        s = bulge * math.sin(math.pi * k)
        pts.append((x + nx / L * s, y + ny / L * s))
    return pts


def s7(t):
    img = Image.new('RGB', (W, H), BG)
    cam = Cam(-3.0, 54.7, lerp(88, 92, ease(t / 6.5)), cy=880)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    sx, sy = cam.xy(*STONEHENGE)
    px, py = cam.xy(*PRESELI)
    ox, oy = cam.xy(*ORCADIAN)
    q1 = ease(ramp(t, 0.2, 1.6))
    pts = arc_pts((px, py), (sx, sy), q1, 30)
    for i in range(0, len(pts) - 1, 2):
        d.line([pts[i], pts[i + 1]], fill=CYAN, width=6)
    ring(d, px, py, t, CYAN, 14, ramp(t, 0.1, 0.4))
    d.text((px - 30, py - 50), 'PRESELI HILLS, WALES', font=F_SMALL, fill=CYAN, anchor='mm')
    q2 = ease(ramp(t, 2.8, 4.6))
    if q2 > 0:
        pts = arc_pts((ox, oy), (sx, sy), q2, -60)
        for i in range(0, len(pts) - 1, 2):
            d.line([pts[i], pts[i + 1]], fill=AMBER, width=7)
        ring(d, ox, oy, t, AMBER, 16, ramp(t, 2.7, 3.0))
        d.text((ox + 40, oy + 10), 'NE SCOTLAND', font=F_LABEL, fill=AMBER, anchor='lm')
    r = 14 + 3 * math.sin(t * 6)
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=WHITE)
    d.text((sx + 34, sy), 'STONEHENGE', font=F_LABEL, fill=WHITE, anchor='lm')
    label_box(d, 220, 500, 160)
    if t < 2.8:
        headline(d, t, '~140 MILES', 'THE SMALLER BLUESTONES CAME FROM WALES', 0.0, 170, CYAN, y=320, big_col=CYAN)
    else:
        n = int(700 * ease(ramp(t, 2.8, 4.6)))
        f = font('InterDisplay-Black.otf', 170)
        shadow_text(d, (W / 2, 320), f'{n}+ KM', f, AMBER)
        shadow_text(d, (W / 2, 445), 'THE 6-TONNE ALTAR STONE, FROM SCOTLAND', F_LABEL, WHITE)
    top_label(img, 'THE JOURNEY')
    return img

CAPS7 = [(0, 6.5, 'The Altar Stone on that line came from Scotland, over 700 kilometres away.', ['Altar', 'Stone', 'Scotland,', '700'])]


# ---------- S8: midwinter feasts at Durrington Walls (simplified map) ----------
PXKM = 70


def local_xy(lon, lat, ox=300, oy=1000):
    return (ox + (lon - STONEHENGE[0]) * 111.32 * math.cos(math.radians(51.18)) * PXKM,
            oy - (lat - STONEHENGE[1]) * 111.0 * PXKM)


def local_map(d, t, a=1.0):
    d.rectangle([40, 560, W - 40, 1280], fill=(30, 44, 36))
    river = [(560, 560), (548, 700), (552, 840), (540, 960), (512, 1060), (526, 1160), (540, 1280)]
    d.line(river, fill=(50, 110, 160), width=12, joint='curve')
    d.text((585, 640), 'RIVER AVON', font=F_SMALL, fill=(120, 180, 225), anchor='lm')
    sx, sy = local_xy(*STONEHENGE)
    # the Avenue, curving down to the river
    av = [(sx + 20, sy - 18), (sx + 70, sy - 70), (sx + 130, sy - 90), (sx + 180, sy - 40), (sx + 210, sy + 40), (518, 1060)]
    d.line(av, fill=(160, 170, 120), width=6, joint='curve')
    d.ellipse([sx - 26, sy - 26, sx + 26, sy + 26], outline=STONE, width=8)
    d.text((sx, sy + 60), 'STONEHENGE', font=F_LABEL, fill=WHITE, anchor='mm')
    return sx, sy


def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sx, sy = local_map(d, t)
    dx, dy = local_xy(-1.7863, 51.1925)
    a = ramp(t, 0.6, 1.0)
    rr = 70
    d.ellipse([dx - rr, dy - rr, dx + rr, dy + rr], outline=CYAN + (int(255 * a),), width=7)
    d.text((dx - 20, dy - 110), 'DURRINGTON WALLS', font=F_LABEL, fill=CYAN + (int(255 * a),), anchor='mm')
    q = ease(ramp(t, 1.0, 2.0))
    if q > 0:
        d.line([(sx + 34, sy - 10), (lerp(sx + 34, dx - 70, q), lerp(sy - 10, dy + 20, q))], fill=WHITE + (180,), width=4)
        if q > 0.9:
            d.text((sx + 40, sy - 80), '2 MILES', font=F_LABEL, fill=WHITE, anchor='mm')
    a2 = ramp(t, 2.4, 2.8)
    sun_icon(d, 900, 760, 40, (255, 120, 60), a2, half=True)
    d.text((900, 830), 'MIDWINTER', font=F_LABEL, fill=(255, 150, 90, int(255 * a2)), anchor='mm')
    label_box(d, 220, 500, 160)
    if t < 3.0:
        headline(d, t, 'MIDWINTER FEASTS', 'THE REMAINS POINT TO DECEMBER GATHERINGS', 0.0, 130, y=320, big_col=AMBER)
    else:
        headline(d, t, 'THE BIGGER DAY?', 'MIDWINTER MAY HAVE MATTERED MORE', 3.0, 140, CYAN, y=320)
    d.text((W - 90, 1200), 'SIMPLIFIED MAP', font=F_SMALL, fill=(255, 255, 255, 170), anchor='rm')
    top_label(img, 'THE GATHERING')
    return img

CAPS8 = [(0, 6.0, 'Feast remains two miles away suggest midwinter may have mattered most.', ['Feast', 'midwinter', 'mattered', 'most.'])]


# ---------- S9: the 2026 Bulford posts (diagram) ----------
def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # pre-dawn sky and a hillside
    for y in range(560, 1000, 6):
        k = (y - 560) / 440
        d.rectangle([0, y, W, y + 6], fill=(int(lerp(14, 120, k ** 2)), int(lerp(20, 80, k ** 2)), int(lerp(42, 70, k ** 2))))
    arr = to_arr(img)
    sa = ramp(t, 1.2, 2.4)
    glow(arr, 960, 990, 120, (255, 160, 70), 0.6 * sa)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.polygon([(0, 1000), (W, 1000), (W, 1290), (0, 1290)], fill=(40, 50, 40))
    d.polygon([(0, 1180), (500, 1080), (W, 1000), (W, 1290), (0, 1290)], fill=(54, 70, 48))
    # two timber posts on the slope, about 120 m apart (not to scale)
    rise = ease(ramp(t, 0.2, 1.2))
    for x, base in ((220, 1150), (620, 1078)):
        h = 260 * rise
        d.rectangle([x - 18, base - h, x + 18, base], fill=(120, 92, 62))
        d.line([(x - 10, base - h), (x - 10, base)], fill=(86, 64, 44), width=4)
        d.ellipse([x - 34, base - 10, x + 34, base + 14], fill=(30, 24, 20))
    if sa > 0:
        sun_icon(d, 960, 1000, 40, SUN, sa, half=True)
        q = ease(ramp(t, 1.4, 2.4))
        d.line([(220, 1060), (lerp(220, 930, q), lerp(1060, 1002, q))], fill=SUN + (230,), width=5)
        d.text((790, 930), 'SOLSTICE SIGHTLINE', font=F_SMALL, fill=SUN + (int(255 * sa),), anchor='mm')
    d.text((420, 1195), 'TWO POSTS · ABOUT 120 M APART', font=F_SMALL, fill=WHITE, anchor='mm')
    label_box(d, 220, 500, 160)
    if t < 3.4:
        headline(d, t, 'A WOODEN PROTOTYPE?', 'FOUND 2026 · 3 MILES AWAY · ABOUT 2950 BC', 0.0, 120, y=320, big_col=WHITE)
    else:
        headline(d, t, 'STILL DEBATED', 'SKEPTICS: "JUST TWO POINTS"', 3.4, 150, AMBER, y=320, big_col=RED)
    d.text((W - 90, 590), 'DIAGRAM · NOT TO SCALE', font=F_SMALL, fill=(255, 255, 255, 170), anchor='rm')
    top_label(img, 'THE NEW CLUE')
    return img

CAPS9 = [(0, 6.5, 'In 2026, two solstice-aligned post holes turned up three miles away.', ['2026,', 'solstice-aligned', 'post', 'holes'])]


# ---------- S10: loop and end ----------
T_FOLLOW = 7.6


def s10(t):
    img = sunset_photo(t, 10.0, (1.12, 1.0), (0.48, 0.42, 0.48, 0.45))
    d = ImageDraw.Draw(img, 'RGBA')
    end_a = 1 - ramp(t, T_FOLLOW, T_FOLLOW + 0.3)
    label_box(d, 220, 500, int(170 * end_a))
    if t < 3.8:
        headline(d, t, 'WHY THIS SUNSET?', 'THE SHORTEST DAY OF THE YEAR', 0.0, 140, AMBER, y=320, a=end_a, big_col=SUN)
    else:
        headline(d, t, 'SUNSET OR SUNRISE?', 'WHICH MATTERED MORE?', 3.8, 130, CYAN, y=320, a=end_a)
    d.text((W / 2, 1185), 'REAL PHOTO · STONEHENGE AT SUNSET', font=F_SMALL, fill=(255, 255, 255, int(170 * end_a)), anchor='mm')
    top_label(img, 'STONEHENGE', end_a)
    a2 = ramp(t, T_FOLLOW + 0.3, T_FOLLOW + 0.7)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, 4.5, 'So why build it all around the shortest day of the year?', ['why', 'shortest', 'day'])]


SCENES = [
    ('s01', s1, 5.0, CAPS1),
    ('s02', s2, 5.5, CAPS2),
    ('s03', s3, 6.5, CAPS3),
    ('s04', s4, 6.0, CAPS4),
    ('s05', s5, 6.0, CAPS5),
    ('s06', s6, 6.0, CAPS6),
    ('s07', s7, 6.5, CAPS7),
    ('s08', s8, 6.0, CAPS8),
    ('s09', s9, 6.5, CAPS9),
    ('s10', s10, 10.0, CAPS10),
]

OUTRO = "Sunset or sunrise? Comment below, and follow for a new mystery every day."

SPOKEN = {
    'Its giant stones went up around 2500 BC.': 'Its giant stones went up around twenty-five hundred B.C.',
    'Its giant sarsens, about 20 tonnes each, were hauled 15 miles.': 'Its giant sarsens, about twenty tonnes each, were hauled fifteen miles.',
    'The Altar Stone on that line came from Scotland, over 700 kilometres away.': 'The Altar Stone on that line came from Scotland, over seven hundred kilometres away.',
    'In 2026, two solstice-aligned post holes turned up three miles away.': 'In twenty twenty-six, two solstice-aligned post holes turned up three miles away.',
    'Feast remains two miles away suggest midwinter may have mattered most.': 'Feast remains two miles away suggest midwinter may have mattered most.',
}


def SFX(tr, G):
    tr.wind([(0, 0.55), (G('s02', 0), 0.25), (G('s03', 0), 0.2), (G('s04', 0), 0.5), (G('s05', 0), 0.3), (G('s06', 0), 0.35),
             (G('s07', 0), 0.2), (G('s08', 0), 0.25), (G('s09', 0), 0.35), (G('s10', 0), 0.55), (G('s10', 9.5), 0.15), (G('s10', 10.0), 0.0)])
    tr.boom(G('s01', 0.0), 0.95, 3.5)
    tr.rumble(G('s01', 0.0), G('s01', 5.0), 0.3)
    tr.boom(G('s01', 2.6), 0.4, 2.0)
    tr.whoosh(G('s02', 0.0), G('s02', 1.2), 0.18, 300, 1800)
    tr.rumble(G('s02', 0.3), G('s02', 3.2), 0.18)
    tr.whoosh(G('s03', 0.4), G('s03', 1.6), 0.15, 400, 2400)
    tr.boom(G('s03', 3.3), 0.35, 2.0)
    tr.boom(G('s04', 0.1), 0.4, 2.5)
    tr.rumble(G('s04', 3.3), G('s04', 4.4), 0.35)
    tr.boom(G('s04', 3.6), 0.55, 2.5)
    tr.whoosh(G('s05', 0.2), G('s05', 1.6), 0.15, 300, 1500)
    tr.boom(G('s05', 3.0), 0.3, 1.8)
    tr.rumble(G('s06', 0.0), G('s06', 2.0), 0.3)
    tr.boom(G('s06', 3.0), 0.4, 2.0)
    tr.whoosh(G('s07', 0.2), G('s07', 1.6), 0.15, 300, 1800)
    tr.whoosh(G('s07', 2.8), G('s07', 4.6), 0.18, 250, 1500)
    tr.boom(G('s07', 4.6), 0.3, 1.8)
    tr.whoosh(G('s08', 1.0), G('s08', 2.0), 0.12, 400, 2000)
    tr.crackle(G('s08', 2.2), G('s08', 6.0), 0.12)
    tr.snaps(G('s09', 0.2), G('s09', 1.2), 14, 0.15)
    tr.boom(G('s09', 3.4), 0.35, 1.8)
    tr.boom(G('s10', 0.1), 0.7, 3.0)
    tr.rumble(G('s10', 0.0), G('s10', 7.5), 0.25)
    tr.boom(G('s10', 3.8), 0.35, 1.8)
