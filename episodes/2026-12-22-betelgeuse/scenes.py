"""Episode: Betelgeuse's Great Dimming, 2019-2020. Was the star about to explode?
Visuals: three real photos (ALMA image of Betelgeuse, CC BY 4.0; ESO VLT images of the dimming, CC BY 4.0;
Orion wide field by Rogelio Bernal Andreo, CC BY-SA 3.0, cropped to the top part only), plus drawn
brightness meter, solar-system size diagram, supernova flash, ejection/dust diagram, light curve and
companion orbit. See photos/2026-12-22-betelgeuse/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 95, 55)
STAR_CORE = (255, 210, 150)
BLUE = (170, 215, 255)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-22-betelgeuse')
P_ALMA = os.path.join(PH, 'alma.jpg')
P_DIM = os.path.join(PH, 'dimming.jpg')
P_ORION = os.path.join(PH, 'orion-top.jpg')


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


def photo_xy(path, t, dur, zoom, pan, px, py, top=0, bottom=1300):
    """Screen position of photo point (px, py) in 0..1 coordinates, using the same maths as lib.photo()."""
    src = load_photo(path)
    sw, sh = src.size
    bw, bh = W, bottom - top
    k = ease(t / dur) if dur > 0 else 0
    z = lerp(zoom[0], zoom[1], k)
    s = max(bw / sw, bh / sh) * z
    cw, ch = bw / s, bh / s
    fx, fy = lerp(pan[0], pan[2], k), lerp(pan[1], pan[3], k)
    x0 = min(max(fx * sw - cw / 2, 0), sw - cw)
    y0 = min(max(fy * sh - ch / 2, 0), sh - ch)
    return (px * sw - x0) * s, (py * sh - y0) * s + top


def red_star(img, cx, cy, r, bright=1.0, halo=1.0):
    arr = to_arr(img)
    glow(arr, cx, cy, r * 2.2, (255, 90, 30), 0.35 * bright * halo)
    glow(arr, cx, cy, r * 1.2, (255, 120, 50), 0.55 * bright)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(14, 0, -1):
        k = i / 14
        c = tuple(int(lerp(STAR_CORE[j], RED[j], k) * (0.35 + 0.65 * bright)) for j in range(3))
        rr = r * k
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c)
    return img


def ring(d, cx, cy, t, base=60, col=AMBER, period=0.9):
    q = (t % period) / period
    r = base + 50 * q
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (int(230 * (1 - q)),), width=5)


# ---------- S1: hook (real ALMA image, fading) ----------
def s1(t):
    b = lerp(1.0, 0.38, ease(min(t / 3.2, 1))) * (1 + 0.05 * math.sin(t * 19))
    img = photo(P_ALMA, t, 4.5, zoom=(1.35, 1.6), pan=(0.5, 0.5, 0.5, 0.5), dim=b)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.3:
        f = fit_font(d, 'A STAR IS FADING', 980, 150)
        d.rounded_rectangle([40, 540, W - 40, 850], radius=30, fill=(0, 0, 0, 120))
        shadow_text(d, (W / 2, 640), 'A STAR IS FADING', f, WHITE)
        shadow_text(d, (W / 2, 780), 'ONE OF THE BRIGHTEST IN THE SKY', F_LABEL, WHITE)
    else:
        a = ramp(t, 2.3, 2.45)
        d.rounded_rectangle([200, 500, W - 200, 870], radius=30, fill=(0, 0, 0, int(120 * a)))
        shadow_text(d, (W / 2, 650), '2019', F_BIG, WHITE, a)
        shadow_text(d, (W / 2, 820), 'REAL IMAGE · ALMA', F_LABEL, WHITE, a)
    top_label(img, 'UNEXPLAINED FILES #28')
    return img

CAPS1 = [(0, 5.0, 'In 2019, one of the brightest stars in the sky began to fade.', ['2019,', 'brightest', 'fade'])]


# ---------- S2: Betelgeuse in Orion (real photo, top part only) ----------
Z2, PAN2 = (1.0, 1.7), (0.30, 0.5, 0.16, 0.5)
def s2(t):
    dur = 4.0
    img = photo(P_ORION, t, dur, zoom=Z2, pan=PAN2, dim=0.95)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = photo_xy(P_ORION, t, dur, Z2, PAN2, 0.138, 0.504)
    ring(d, x, y, t, 55)
    a = ramp(t, 0.2, 0.5)
    shadow_text(d, (W / 2, 320), 'BETELGEUSE', fit_font(d, 'BETELGEUSE', 960, 140), WHITE, a)
    a2 = ramp(t, 1.5, 1.8)
    shadow_text(d, (W / 2, 440), '~650 LIGHT-YEARS AWAY', F_MED, AMBER, a2)
    d.line([x + 40, y - 40, x + 150, y - 150], fill=AMBER + (int(230 * a),), width=4)
    top_label(img, 'REAL PHOTO · ORION')
    return img

CAPS2 = [(0, 4.0, "It's Betelgeuse, the red giant in Orion.", ['Betelgeuse,', 'Orion.'])]


# ---------- S3: the brightness drop ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.7, ymax=1180)
    k = ease(ramp(t, 0.4, 3.4))
    img = red_star(img, 540, 560, 150, bright=lerp(1.0, 0.33, k), halo=lerp(1.2, 0.3, k))
    d = ImageDraw.Draw(img, 'RGBA')
    mag = lerp(0.5, 1.7, k)
    shadow_text(d, (W / 2, 830), f'+{mag:.1f}', F_HUGE, WHITE)
    shadow_text(d, (W / 2, 925), 'MAGNITUDE (HIGHER = DIMMER)', F_SMALL, GREY)
    # brightness bar
    x0, x1, y = 190, 890, 1030
    d.rounded_rectangle([x0, y - 22, x1, y + 22], radius=22, outline=GREY + (200,), width=3)
    fill = lerp(1.0, 0.33, k)
    d.rounded_rectangle([x0 + 6, y - 16, x0 + 6 + (x1 - x0 - 12) * fill, y + 16], radius=16, fill=AMBER + (235,))
    if t >= 3.4:
        shadow_text(d, (W / 2, 300), 'OVER 2/3 OF ITS LIGHT GONE', fit_font(d, 'OVER 2/3 OF ITS LIGHT GONE', 980, 90), AMBER, ramp(t, 3.4, 3.6))
    else:
        shadow_text(d, (W / 2, 300), 'OCT 2019 → FEB 2020', F_MED, WHITE)
    top_label(img, 'THE GREAT DIMMING')
    return img

CAPS3 = [(0, 4.8, 'In just a few months, it lost over two-thirds of its light.', ['months,', 'two-thirds'])]


# ---------- S4: how big it is ----------
ORB = [('MERCURY', 0.39), ('VENUS', 0.72), ('EARTH', 1.0), ('MARS', 1.52), ('JUPITER', 5.2)]
def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.5, ymax=1180)
    cx, cy, sc = 540, 700, 84
    # the red giant grows out from the Sun's position (1 billion miles across -> radius ~5.4 AU)
    k = ease(ramp(t, 0.3, 3.0))
    R = lerp(6, 5.4 * sc, k)
    if R > 8:
        img = red_star(img, cx, cy, R, bright=0.75, halo=0.25)
        d = ImageDraw.Draw(img, 'RGBA')
    for name, au in ORB:
        r = au * sc
        inside = R > r
        col = (WHITE if not inside else (255, 235, 200))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (200 if not inside else 120,), width=3 if name != 'JUPITER' else 4)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 235, 140))
    a = ramp(t, 3.0, 3.3)
    shadow_text(d, (cx, cy - 5.2 * sc - 30), "JUPITER'S ORBIT", F_LABEL, CYAN, 1 - a)
    shadow_text(d, (cx + 1.52 * sc + 70, cy + 22), 'MARS', F_SMALL, WHITE, 1 - k)
    shadow_text(d, (cx, cy + 1.0 * sc + 30), 'EARTH', F_SMALL, WHITE, 1 - k)
    # count up: Suns that fit inside
    n = int(lerp(0, 400, ease(ramp(t, 3.0, 4.6))))
    shadow_text(d, (W / 2, 260), f'{n},000,000 SUNS' if n else '', F_MED, AMBER, a)
    shadow_text(d, (W / 2, 330), 'WOULD FIT INSIDE', F_LABEL, WHITE, a)
    top_label(img, 'IN PLACE OF OUR SUN')
    return img

CAPS4 = [(0, 5.0, 'In place of our Sun, it would reach past Jupiter.', ['Sun,', 'Jupiter.'])]


# ---------- S5: supernova? ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.6, ymax=1180)
    cx, cy = 540, 640
    tf = 1.2
    if t < tf:
        img = red_star(img, cx, cy, 170 + 12 * math.sin(t * 14), bright=0.9)
    else:
        q = t - tf
        arr = to_arr(img)
        glow(arr, cx, cy, 120 + 900 * min(q / 1.2, 1), (255, 240, 220), 1.6 * math.exp(-q * 1.1))
        glow(arr, cx, cy, 60 + 200 * min(q, 1), (180, 220, 255), 1.2 * math.exp(-q * 0.8))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        for i in range(28):
            ang = i * 2 * math.pi / 28 + 0.1 * math.sin(i)
            r0, r1 = 80 + 400 * min(q, 1), 160 + 700 * min(q, 1)
            al = int(220 * math.exp(-q * 1.2))
            d.line([cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)],
                   fill=(255, 230, 190, al), width=6)
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 1020), 'SUPERNOVA?', fit_font(d, 'SUPERNOVA?', 980, 160), WHITE if t > tf else AMBER)
    top_label(img, 'THE BIG FEAR')
    return img

CAPS5 = [(0, 3.5, 'Was it about to go supernova?', ['supernova?'])]


# ---------- S6: the real dimming images (ESO VLT) ----------
PANELS = [(0.125, 'JAN 2019'), (0.375, 'DEC 2019'), (0.625, 'JAN 2020')]
def s6(t):
    dur = 4.8
    seg = dur / 2.0
    i = min(int(t / seg), 1)
    q = ease(ramp(t - i * seg, seg * 0.45, seg))
    fx = lerp(PANELS[i][0], PANELS[i + 1][0], q)
    img = photo(P_DIM, 0, 1, zoom=(1.45, 1.45), pan=(fx, 0.47, fx, 0.47), dim=1.0, top=180, bottom=1290)
    d = ImageDraw.Draw(img, 'RGBA')
    label = PANELS[i][1] if q < 0.5 else PANELS[i + 1][1]
    shadow_text(d, (W / 2, 330), label, F_HUGE, WHITE)
    a = ramp(t, 1.4, 1.7)
    shadow_text(d, (W / 2, 1080), 'SOUTHERN PART GOES DARK', F_MED, AMBER, a)
    top_label(img, 'REAL IMAGES · ESO VLT, CHILE')
    return img

CAPS6 = [(0, 4.8, 'Telescopes in Chile saw its southern side go dark.', ['Chile', 'southern', 'dark.'])]


# ---------- S7: the cause: a surface ejection that turned into dust ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.5, ymax=1180)
    cx, cy, R = 380, 560, 210
    img = red_star(img, cx, cy, R, bright=0.85, halo=0.6)
    d = ImageDraw.Draw(img, 'RGBA')
    # ejected blob moves out from the lower right of the star
    k = ease(ramp(t, 0.3, 3.0))
    bx, by = lerp(cx + R * 0.7, 760, k), lerp(cy + R * 0.7, 900, k)
    cool = ramp(t, 3.0, 4.5)
    col = tuple(int(lerp(c1, c2, cool)) for c1, c2 in zip((255, 170, 80), (120, 95, 80)))
    rr = lerp(40, 150, k)
    rng = np.random.default_rng(4)
    for j in range(16):
        ox, oy, s = rng.uniform(-1, 1) * rr * 0.8, rng.uniform(-1, 1) * rr * 0.6, rng.uniform(0.4, 0.9)
        d.ellipse([bx + ox - rr * s, by + oy - rr * s, bx + ox + rr * s, by + oy + rr * s], fill=col + (int(lerp(150, 120, cool)),))
    # line of sight to Earth
    ex, ey = 960, 1120
    d.line([cx, cy, ex, ey], fill=CYAN + (170,), width=4)
    d.ellipse([ex - 14, ey - 14, ex + 14, ey + 14], fill=(80, 150, 255))
    shadow_text(d, (ex - 30, ey + 50), 'EARTH', F_SMALL, CYAN)
    a1 = ramp(t, 0.3, 0.6) * (1 - ramp(t, 3.2, 3.5))
    a2 = ramp(t, 3.5, 3.8)
    shadow_text(d, (W / 2, 280), 'SURFACE MASS EJECTION', fit_font(d, 'SURFACE MASS EJECTION', 980, 90), AMBER, a1)
    shadow_text(d, (W / 2, 370), 'SEVERAL MOONS OF MASS', F_MED, WHITE, a1)
    shadow_text(d, (W / 2, 280), 'A CLOUD OF DUST', fit_font(d, 'A CLOUD OF DUST', 980, 110), AMBER, a2)
    shadow_text(d, (W / 2, 370), 'BLOCKING OUR VIEW', F_MED, WHITE, a2)
    top_label(img, 'WHAT HUBBLE FOUND')
    return img

CAPS7 = [(0, 6.5, 'Hubble found it had blasted off part of its surface, which cooled into a dust cloud that hid its light.', ['Hubble', 'blasted', 'dust', 'cloud'])]


# ---------- S8: the 400-day pulse stops ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    x0, x1, yc, amp = 120, 960, 720, 150
    d.line([x0, yc + amp + 60, x1, yc + amp + 60], fill=GREY + (160,), width=3)
    shadow_text(d, (x0 + 120, yc + amp + 100), '~200 YEARS AGO', F_SMALL, GREY)
    shadow_text(d, (x1 - 50, yc + amp + 100), 'NOW', F_SMALL, GREY)
    cut = 0.78
    prog = ease(ramp(t, 0.2, 3.4))
    pts = []
    for i in range(400):
        u = i / 399
        if u > prog:
            break
        y = yc - amp * math.sin(u * 2 * math.pi * 9.5) * (1 if u < cut else math.exp(-(u - cut) * 40))
        pts.append((lerp(x0, x1, u), y))
    if len(pts) > 1:
        before = [p for p in pts if p[0] <= lerp(x0, x1, cut)]
        after = [p for p in pts if p[0] >= lerp(x0, x1, cut) - 3]
        if len(before) > 1:
            d.line(before, fill=CYAN + (255,), width=6, joint='curve')
        if len(after) > 1:
            d.line(after, fill=AMBER + (255,), width=6, joint='curve')
        hx, hy = pts[-1]
        d.ellipse([hx - 12, hy - 12, hx + 12, hy + 12], fill=WHITE)
    shadow_text(d, (W / 2, 340), '400-DAY PULSE', F_HUGE, WHITE)
    a = ramp(t, 3.0, 3.3)
    shadow_text(d, (W / 2, 470), 'GONE QUIET', F_MED, AMBER, a)
    shadow_text(d, (W / 2, 470), 'TRACKED ~200 YEARS', F_MED, CYAN, 1 - a)
    top_label(img, 'ITS HEARTBEAT')
    return img

CAPS8 = [(0, 4.5, 'Even its 400-day pulse stopped, at least for now.', ['400-day', 'stopped,'])]


# ---------- S9: the hidden companion ----------
def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.6, ymax=1180)
    cx, cy = 540, 700
    img = red_star(img, cx, cy, 200, bright=0.9, halo=0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    a_, b_ = 400, 150
    d.ellipse([cx - a_, cy - b_, cx + a_, cy + b_], outline=CYAN + (110,), width=3)
    ph = -1.2 + t * 0.85
    for j in range(30, 0, -1):  # wake trail
        p = ph - j * 0.03
        x, y = cx + a_ * math.cos(p), cy + b_ * math.sin(p)
        if math.sin(p) < 0 and abs(x - cx) < 190:
            continue
        r = 18 * (1 - j / 34)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(170, 215, 255, int(120 * (1 - j / 30))))
    x, y = cx + a_ * math.cos(ph), cy + b_ * math.sin(ph)
    hidden = math.sin(ph) < 0 and abs(x - cx) < 190
    if not hidden:
        arr = to_arr(img); glow(arr, x, y, 40, BLUE, 0.9); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(235, 245, 255))
    a1 = ramp(t, 0.3, 0.6)
    shadow_text(d, (W / 2, 320), 'SIWARHA', F_HUGE, WHITE, a1)
    a2 = ramp(t, 3.4, 3.7)
    shadow_text(d, (W / 2, 430), 'ORBIT: ABOUT 6 YEARS', F_MED, CYAN, a1 * (1 - a2))
    shadow_text(d, (W / 2, 430), '2-3× THE SUN’S MASS', F_MED, AMBER, a2)
    top_label(img, 'A HIDDEN COMPANION')
    return img

CAPS9 = [(0, 6.5, 'Then in 2026, astronomers spotted a hidden companion star, circling it every six years.', ['2026,', 'hidden', 'companion'])]


# ---------- S10: loop back ----------
def s10(t):
    b = 0.75 + 0.2 * math.sin(t * 1.6)
    img = photo(P_ALMA, t, 13.0, zoom=(1.7, 1.15), pan=(0.5, 0.5, 0.5, 0.5), dim=b)
    d = ImageDraw.Draw(img, 'RGBA')
    a1 = ramp(t, 0.2, 0.5) * (1 - ramp(t, 3.4, 3.7))
    shadow_text(d, (W / 2, 330), '100,000+ YEARS', fit_font(d, '100,000+ YEARS', 980, 130), WHITE, a1)
    shadow_text(d, (W / 2, 440), 'BEFORE IT EXPLODES', F_MED, AMBER, a1)
    a2 = ramp(t, 3.7, 4.0) * (1 - ramp(t, 7.0, 7.3))
    shadow_text(d, (W / 2, 330), 'WHY DID IT FADE?', fit_font(d, 'WHY DID IT FADE?', 980, 130), WHITE, a2)
    shadow_text(d, (W / 2, 440), 'THE 2019 MYSTERY', F_MED, AMBER, a2)
    a3 = ramp(t, 7.3, 7.6)
    shadow_text(d, (W / 2, 330), 'DUST OR COMPANION?', fit_font(d, 'DUST OR COMPANION?', 980, 120), WHITE, a3)
    shadow_text(d, (W / 2, 440), 'TELL ME IN THE COMMENTS', F_MED, AMBER, a3)
    top_label(img, 'REAL IMAGE · ALMA')
    return img

CAPS10 = [(0, 3.6, 'It probably won\'t explode for 100,000 years.', ['100,000']),
          (3.6, 13.0, 'So what really made it fade in 2019?', ['fade', '2019?'])]


SCENES = [
    ('s01', s1, 5.0, CAPS1),
    ('s02', s2, 4.0, CAPS2),
    ('s03', s3, 4.8, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 3.5, CAPS5),
    ('s06', s6, 4.8, CAPS6),
    ('s07', s7, 6.5, CAPS7),
    ('s08', s8, 4.5, CAPS8),
    ('s09', s9, 6.5, CAPS9),
    ('s10', s10, 13.0, CAPS10),
]

OUTRO = 'Dust, or the companion? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'In 2019, one of the brightest stars in the sky began to fade.': 'In twenty nineteen, one of the brightest stars in the sky began to fade.',
    "It's Betelgeuse, the red giant in Orion.": "It's Beetlejuice, the red giant in Orion.",
    'Even its 400-day pulse stopped, at least for now.': 'Even its four-hundred-day pulse stopped, at least for now.',
    'Then in 2026, astronomers spotted a hidden companion star, circling it every six years.': 'Then in twenty twenty-six, astronomers spotted a hidden companion star, circling it every six years.',
    "It probably won't explode for 100,000 years.": "It probably won't explode for a hundred thousand years.",
    'So what really made it fade in 2019?': 'So what really made it fade in twenty nineteen?',
}


def SFX(tr, G):
    tr.wind([(0, 0.45), (G('s02', 0), 0.3), (G('s04', 0), 0.3), (G('s06', 0), 0.35), (G('s08', 0), 0.3),
             (G('s10', 0), 0.4), (G('s10', 12.5), 0.3), (G('s10', 13.0), 0.0)])
    tr.rumble(G('s01', 0.0), G('s01', 5.0), 0.2)
    tr.boom(G('s01', 2.3), 0.4)
    tr.whoosh(G('s02', 0.0), G('s02', 1.8), 0.15, 300, 1500)
    tr.rumble(G('s03', 0.4), G('s03', 3.6), 0.12)
    tr.whoosh(G('s04', 0.3), G('s04', 3.0), 0.2, 200, 1200)
    tr.rumble(G('s05', 0.0), G('s05', 1.2), 0.18)
    tr.boom(G('s05', 1.2), 0.9)
    tr.whoosh(G('s06', 1.3), G('s06', 2.3), 0.12, 300, 2000)
    tr.boom(G('s07', 0.3), 0.4)
    tr.whoosh(G('s07', 0.3), G('s07', 3.0), 0.16, 1500, 300)
    tr.crackle(G('s07', 3.0), G('s07', 5.0), 0.05)
    tr.rumble(G('s08', 2.8), G('s08', 4.5), 0.1)
    tr.whoosh(G('s09', 0.0), G('s09', 6.0), 0.1, 300, 900)
    tr.rumble(G('s10', 0.0), G('s10', 13.0), 0.12)
