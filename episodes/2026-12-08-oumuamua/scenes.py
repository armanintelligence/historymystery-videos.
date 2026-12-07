"""Episode: 'Oumuamua, 2017. The first known object from another star.
Visuals: a drawn tumbling elongated rock, star fields, an orbit diagram, a comet comparison, a trajectory
diagram, an ice cross-section, and two real photos: the Pan-STARRS dome (public domain) and ESO's deep
image of 'Oumuamua (CC BY 4.0). See photos/2026-12-08-oumuamua/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 90, 70)
ROCK = (120, 62, 44)
ROCK_LIT = (196, 112, 78)
ROCK_DARK = (52, 28, 24)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-08-oumuamua')
PHOTO_DOME = os.path.join(PH, 'panstarrs.jpg')
PHOTO_DEEP = os.path.join(PH, 'deep-image.jpg')
NAME = 'ʻOUMUAMUA'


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


# ---------- the object: an elongated, dark-red tumbling rock ----------
_rng = np.random.default_rng(17)
NOISE = _rng.uniform(-1, 1, 48)
ANG = np.linspace(0, 2 * math.pi, 48, endpoint=False)


def _shape(cx, cy, L, ang, spin, wk=0.11):
    """Outline points. spin tumbles the long axis out of the screen plane (apparent length shrinks)."""
    ap = math.sqrt(math.cos(spin) ** 2 + (wk * 1.4) ** 2 * math.sin(spin) ** 2)
    a, b = L / 2 * max(ap, wk * 1.2), L / 2 * wk
    pts = []
    c, s = math.cos(ang), math.sin(ang)
    for th, n in zip(ANG, NOISE):
        r = 1 + 0.10 * n
        x = a * math.cos(th) * r
        y = b * math.sin(th) * (1 + 0.25 * n) * (1 + 0.25 * math.cos(th) ** 2)
        pts.append((cx + x * c - y * s, cy + x * s + y * c))
    return pts


def rock(img, cx, cy, L, ang, spin, glow_k=0.0):
    """Draw the rock lit from the upper left. Returns the image."""
    if glow_k > 0:
        arr = to_arr(img)
        glow(arr, cx, cy, L * 0.45, (255, 150, 90), 0.18 * glow_k)
        img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.polygon(_shape(cx, cy, L, ang, spin), fill=ROCK_DARK)
    ox, oy = -L * 0.006, -L * 0.012
    d.polygon(_shape(cx + ox, cy + oy, L * 0.97, ang, spin, 0.085), fill=ROCK)
    bright = 0.55 + 0.45 * abs(math.cos(spin))  # tumbling makes it flash bright / dim
    lit = tuple(int(lerp(c * 0.6, c, bright)) for c in ROCK_LIT)
    d.polygon(_shape(cx + ox * 2.4, cy + oy * 2.4, L * 0.88, ang, spin, 0.05), fill=lit)
    return img


def streak_stars(d, t, speed=900, n=110, seed=5, ymax=1180, a=1.0):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x0, y, ln, v, br = rng.uniform(0, W), rng.uniform(0, ymax), rng.uniform(20, 140), rng.uniform(0.4, 1.0), rng.uniform(90, 230)
        x = (x0 - t * speed * v) % (W + 300) - 150
        b = int(br * a)
        d.line([x, y, x + ln * v, y - ln * v * 0.18], fill=(b, b, min(b + 25, 255)), width=3 if v > 0.8 else 2)


# ---------- S1: hook ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    streak_stars(d, t, 1100)
    L = 820 * (1 + 0.05 * t)
    img = rock(img, 540 + 20 * math.sin(t * 0.7), 720, L, -0.32 + 0.05 * t, 0.35 + 0.55 * t, 1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.6:
        f = fit_font(d, 'FROM ANOTHER STAR', 980, 140)
        shadow_text(d, (W / 2, 400), 'FROM ANOTHER STAR', f, WHITE)
        shadow_text(d, (W / 2, 1060), 'THE FIRST ONE EVER SEEN', F_MED, AMBER)
    else:
        a = ramp(t, 2.6, 2.8)
        shadow_text(d, (W / 2, 400), '2017', F_BIG, WHITE, a)
        shadow_text(d, (W / 2, 1060), 'IT CROSSED OUR SOLAR SYSTEM', F_LABEL, AMBER, a)
    top_label(img, 'UNEXPLAINED FILES #14')
    return img

CAPS1 = [(0, 5.0, 'In 2017, something from another star flew through our solar system.', ['2017,', 'another', 'star'])]


# ---------- S2: found from Hawaii (real photos) ----------
def s2(t):
    sw = 2.6
    if t < sw:
        img = photo(PHOTO_DOME, t, sw, zoom=(1.0, 1.12), pan=(0.35, 0.45, 0.32, 0.42), dim=0.9)
        d = ImageDraw.Draw(img, 'RGBA')
        shadow_text(d, (W / 2, 330), '19 OCT 2017', F_HUGE, WHITE, ramp(t, 0, 0.15) if t > 0.05 else 1)
        shadow_text(d, (W / 2, 440), 'PAN-STARRS 1 · HAWAII', F_LABEL, AMBER)
        top_label(img, 'THE DISCOVERY')
        return img
    tt = t - sw
    img = photo(PHOTO_DEEP, tt, 5.0 - sw, zoom=(1.6, 2.6), pan=(0.506, 0.503, 0.506, 0.503), dim=1.0)
    d = ImageDraw.Draw(img, 'RGBA')
    q = (tt % 0.9) / 0.9
    r = 70 + 60 * q
    cx, cy = 540, 650
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=AMBER + (int(230 * (1 - q)),), width=5)
    shadow_text(d, (W / 2, 330), 'A FAINT DOT', F_HUGE, WHITE, ramp(tt, 0.0, 0.15))
    d.text((cx + 150, cy - 110), NAME, font=F_LABEL, fill=AMBER, anchor='lm')
    top_label(img, 'REAL IMAGE · ESO VLT')
    return img

CAPS2 = [(0, 5.0, 'A telescope in Hawaii caught it: a faint dot, racing past the stars.', ['Hawaii', 'faint', 'dot,'])]


# ---------- S3: the name ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.8, ymax=1180)
    img = rock(img, lerp(980, 120, t / 4.0), 900, 240, -0.25, 1.4 + 1.6 * t, 0.6)
    d = ImageDraw.Draw(img, 'RGBA')
    n = int(min(len(NAME), 1 + t / 0.12))
    f = fit_font(d, NAME, 980, 150)
    shadow_text(d, (W / 2, 470), NAME[:n], f, WHITE)
    a = ramp(t, 1.4, 1.7)
    shadow_text(d, (W / 2, 620), '“A MESSENGER FROM AFAR,', F_MED, AMBER, a)
    shadow_text(d, (W / 2, 700), 'ARRIVING FIRST”', F_MED, AMBER, a)
    top_label(img, 'HAWAIIAN NAME')
    return img

CAPS3 = [(0, 4.0, 'Its Hawaiian name, ʻOumuamua, means a messenger from afar.', ['Hawaiian', 'ʻOumuamua,', 'messenger'])]


# ---------- S4: the orbit ----------
SUN = (540, 560)
AU = 285
E_, Q_ = 1.20, 0.255
P_ = Q_ * (1 + E_)
TH0 = math.radians(-128)
TH_FOUND = math.acos((P_ / 1.22 - 1) / E_)


def orbit_xy(th):
    r = P_ / (1 + E_ * math.cos(th))
    a = th - math.pi / 2  # arrives from the upper left, swings under the Sun, leaves to the upper right
    return SUN[0] + r * AU * math.cos(a), SUN[1] - r * AU * math.sin(a), r


def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.45, ymax=1180)
    for r_au, nm in ((0.39, ''), (0.72, ''), (1.0, 'EARTH'), (1.52, 'MARS')):
        R = r_au * AU
        d.ellipse([SUN[0] - R, SUN[1] - R, SUN[0] + R, SUN[1] + R], outline=(60, 74, 100), width=2)
        if nm:
            d.text((SUN[0] + R * 0.72 + 8, SUN[1] - R * 0.72), nm, font=F_SMALL, fill=GREY, anchor='lm')
    arr = to_arr(img)
    glow(arr, *SUN, 40, (255, 200, 110), 1.6)
    glow(arr, *SUN, 14, (255, 250, 220), 2.0)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.1, 4.6))
    th_now = lerp(TH0, TH_FOUND, k)
    pts = [orbit_xy(th)[:2] for th in np.linspace(TH0, th_now, 160)]
    if len(pts) > 1:
        d.line(pts, fill=AMBER, width=6)
    x, y, r = orbit_xy(th_now)
    arr = to_arr(img)
    glow(arr, x, y, 22, (255, 170, 110), 1.3)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    v = math.sqrt(26.4 ** 2 + 42.1 ** 2 / r)
    if th_now > 0:
        v = 87.3  # hold the peak speed once it has passed the Sun
    shadow_text(d, (W / 2, 1030), f'{v:.0f} km/s', F_HUGE, WHITE)
    shadow_text(d, (W / 2, 1130), 'CLOSEST TO THE SUN · 9 SEP 2017' if th_now > 0 else 'SPEED', F_LABEL, AMBER)
    d.text((250, 400), '← FROM THE DIRECTION OF VEGA', font=F_SMALL, fill=CYAN, anchor='lm')
    if t > 4.3:
        a = ramp(t, 4.3, 4.6)
        fx, fy, _ = orbit_xy(TH_FOUND)
        d.ellipse([fx - 30, fy - 30, fx + 30, fy + 30], outline=CYAN + (int(255 * a),), width=4)
        d.text((fx - 44, fy + 10), 'SPOTTED HERE,', font=F_SMALL, fill=CYAN + (int(255 * a),), anchor='rm')
        d.text((fx - 44, fy + 48), 'ALREADY LEAVING', font=F_SMALL, fill=CYAN + (int(255 * a),), anchor='rm')
    top_label(img, 'ITS PATH (SIMPLIFIED)')
    return img

CAPS4 = [(0, 5.0, 'It whipped around the Sun at 87 kilometres per second.', ['Sun', '87', 'kilometres'])]


# ---------- S5: the shape ----------
def lightcurve(d, t, x0, x1, y0, y1):
    d.rectangle([x0, y0, x1, y1], outline=(60, 74, 100), width=2)
    pts = []
    for i in range(200):
        k = i / 199
        ph = k * 2 * 2 * math.pi
        b = abs(math.cos(ph / 2 + 0.3)) ** 2
        pts.append((lerp(x0 + 10, x1 - 10, k), lerp(y1 - 14, y0 + 14, b)))
    n = int(min(1, t / 5.5) * 199) + 1
    if n > 1:
        d.line(pts[:n], fill=CYAN, width=5)
    d.ellipse([pts[n - 1][0] - 9, pts[n - 1][1] - 9, pts[n - 1][0] + 9, pts[n - 1][1] + 9], fill=WHITE)
    d.text((x0, y0 - 18), 'BRIGHTNESS: ×10 EVERY 7.3 HOURS', font=F_SMALL, fill=CYAN, anchor='ls')


def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.5, ymax=1180)
    img = rock(img, 540, 660, 900, -0.08, 0.35 * math.sin(t * 1.1), 0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    m = ease(ramp(t, 0.2, 2.2))
    mv = int(round(lerp(0, 400, m)))
    xa, xb = 90, 990
    d.line([xa, 820, lerp(xa, xb, m), 820], fill=AMBER, width=5)
    d.line([xa, 804, xa, 836], fill=AMBER, width=5)
    if m > 0.98:
        d.line([xb, 804, xb, 836], fill=AMBER, width=5)
    d.text((W / 2, 870), f'UP TO {mv} m LONG', font=F_LABEL, fill=AMBER, anchor='mm')
    a = ramp(t, 2.3, 2.6)
    shadow_text(d, (W / 2, 330), '10 : 1', F_HUGE, WHITE, a)
    shadow_text(d, (W / 2, 430), 'LIKE NO ASTEROID OR COMET WE KNOW', F_LABEL, WHITE, a)
    lightcurve(d, t, 120, 960, 980, 1150)
    top_label(img, 'THE SHAPE')
    return img

CAPS5 = [(0, 6.0, 'It was up to 400 metres long, maybe ten times longer than wide.', ['400', 'metres', 'ten', 'times'])]


# ---------- S6: no tail ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.5, ymax=1180)
    arr = to_arr(img)
    glow(arr, -60, 260, 160, (255, 200, 110), 1.6)
    # a normal comet, upper half: coma + tail pointing away from the Sun
    cx, cy = 360, 470
    sway = 6 * math.sin(t * 2)
    for i in range(36):
        k = i / 35
        glow(arr, cx + 620 * k, cy + 230 * k + sway * k, 30 + 70 * k, (120, 200, 255), 0.33 * (1 - k) ** 1.3)
    glow(arr, cx, cy, 34, (160, 220, 255), 1.4)
    glow(arr, cx, cy, 10, (255, 255, 255), 2.0)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((cx - 50, cy - 70), 'A COMET', font=F_LABEL, fill=CYAN, anchor='mm')
    # 'Oumuamua, lower half: bare rock
    img = rock(img, 520, 880, 380, -0.3, 0.6 + 1.1 * t, 0.4)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((520, 980), NAME, font=F_LABEL, fill=AMBER, anchor='mm')
    for i, (w, t0) in enumerate((('NO TAIL', 1.4), ('NO DUST', 2.3), ('NO GAS SEEN', 3.2))):
        a = ramp(t, t0, t0 + 0.15)
        if a > 0:
            sc = 1 + 0.4 * (1 - ramp(t, t0, t0 + 0.25))
            f = font('InterDisplay-Black.otf', int(64 * sc))
            shadow_text(d, (790, 640 + i * 90), w, f, RED, a)
    top_label(img, 'THE FIRST STRANGE THING')
    return img

CAPS6 = [(0, 5.0, 'Near the Sun, comets grow tails. This one showed none.', ['comets', 'tails.', 'none.'])]


# ---------- S7: the push ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.45, ymax=1180)
    arr = to_arr(img)
    glow(arr, 130, 1000, 50, (255, 200, 110), 1.6)
    glow(arr, 130, 1000, 16, (255, 250, 220), 2.0)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.2, 4.2))

    def path(q, bend):
        x = lerp(200, 960, q)
        y = lerp(930, 330, q) - bend * q ** 2
        return x, y
    # predicted path (gravity only), dashed
    for j in range(0, 40):
        q0, q1 = j / 40, (j + 0.55) / 40
        if q0 > k:
            break
        d.line([path(q0, 0), path(min(q1, k), 0)], fill=(170, 180, 200), width=4)
    real = [path(q, 170) for q in np.linspace(0, k, 80)]
    if len(real) > 1:
        d.line(real, fill=AMBER, width=7)
    xr, yr = path(k, 170)
    xg, yg = path(k, 0)
    arr = to_arr(img)
    glow(arr, xr, yr, 18, (255, 170, 110), 1.4)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([xg - 10, yg - 10, xg + 10, yg + 10], outline=(200, 205, 220), width=3)
    if k > 0.35:
        d.line([xg, yg, xr, yr], fill=CYAN, width=3)
    d.text((path(0.55, 0)[0] + 20, path(0.55, 0)[1] + 20), 'GRAVITY ALONE', font=F_SMALL, fill=(200, 205, 220), anchor='lm')
    d.text((path(0.42, 170)[0] - 20, path(0.42, 170)[1] - 20), 'REAL PATH', font=F_SMALL, fill=AMBER, anchor='rm')
    km = int(round(lerp(0, 40000, ease(ramp(t, 1.0, 4.2))), -2))
    shadow_text(d, (W / 2, 300), f'+{km:,} km', F_HUGE, WHITE)
    shadow_text(d, (W / 2, 400), 'OFF COURSE BY JANUARY 2018', F_LABEL, AMBER)
    top_label(img, 'THE SECOND STRANGE THING')
    return img

CAPS7 = [(0, 5.0, 'Yet it sped away faster than gravity alone could explain.', ['faster', 'gravity', 'alone'])]


# ---------- S8: the ideas ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.6, ymax=1180)
    sw = 2.4
    if t < sw:
        # a thin, flat sail catching sunlight: a hypothetical idea, drawn as a plain sheet
        k = t / sw
        cx, cy = 540, 760
        ang = 0.4 + 0.5 * k
        c, s = math.cos(ang), math.sin(ang) * 0.35
        pts = [(cx + px * 300 * c - py * 300 * s, cy + px * 300 * s + py * 300 * c * 0.9) for px, py in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        d.polygon(pts, fill=(170, 180, 200, 70), outline=(210, 220, 235))
        shadow_text(d, (W / 2, 380), 'ALIEN SAIL?', F_HUGE, WHITE, ramp(t, 0, 0.12) if t > 0.03 else 1)
        shadow_text(d, (W / 2, 480), 'ONE IDEA. NO PROOF.', F_LABEL, AMBER)
        top_label(img, 'THE WILD IDEAS')
        return img
    tt = t - sw
    a = ramp(tt, 0, 0.2)
    sc = 1 + 0.3 * (1 - ease(ramp(tt, 0, 0.4)))
    f = font('InterDisplay-Black.otf', int(150 * sc))
    shadow_text(d, (W / 2, 560), 'H₂', f, CYAN, a)
    shadow_text(d, (W / 2, 720), 'HYDROGEN', F_HUGE, WHITE, a)
    shadow_text(d, (W / 2, 830), '2023 · NATURE', F_LABEL, AMBER, ramp(tt, 0.4, 0.6))
    top_label(img, 'A SIMPLER ANSWER')
    return img

CAPS8 = [(0, 5.0, 'An alien light sail? In 2023, scientists proposed something simpler.', ['alien', 'sail?', '2023,', 'simpler.'])]


# ---------- S9: hydrogen in the ice ----------
rng9 = np.random.default_rng(4)
BUB = [(rng9.uniform(-1, 1), rng9.uniform(-1, 1), rng9.uniform(0, 1)) for _ in range(160)]
RAYS = [(rng9.uniform(0, W), rng9.uniform(0, 1)) for _ in range(14)]


def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.4, ymax=1180)
    cx, cy, A, B = 600, 700, 380, 150
    d.ellipse([cx - A, cy - B, cx + A, cy + B], fill=(70, 46, 40), outline=(130, 90, 70), width=4)
    d.ellipse([cx - A + 40, cy - B + 30, cx + A - 40, cy + B - 30], fill=(96, 120, 150))
    d.text((cx, cy + B + 50), 'ICE INSIDE (CROSS-SECTION)', font=F_SMALL, fill=GREY, anchor='mm')
    # 1) cosmic rays
    for x, ph in RAYS:
        q = (t * 1.3 + ph) % 1.0
        if t < 2.4:
            y = lerp(200, cy, q)
            xx = x + (cx - x) * 0.3 * q
            d.line([xx, y - 60, xx, y], fill=CYAN + (180,), width=3)
    # 2) hydrogen dots appear in the ice
    k = ease(ramp(t, 0.4, 2.4))
    warm = ramp(t, 2.6, 3.0)
    arr = to_arr(img)
    if warm > 0:
        glow(arr, 60, cy, 140, (255, 200, 110), 1.5 * warm)
        glow(arr, 60, cy, 40, (255, 250, 220), 2.0 * warm)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for bx, by, p in BUB:
        if p > k:
            continue
        x = cx + bx * (A - 70)
        y = cy + by * (B - 50) * math.sqrt(max(0, 1 - bx * bx))
        if warm > 0 and bx < -0.1:
            esc = ramp(t, 2.8 + p * 1.2, 4.0 + p * 1.2)
            x -= esc * 520
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(235, 245, 255, 220))
    if t < 2.6:
        shadow_text(d, (W / 2, 330), 'COSMIC RAYS', F_MED, CYAN)
        shadow_text(d, (W / 2, 410), '→ HYDROGEN TRAPPED IN ICE', F_LABEL, WHITE)
    else:
        shadow_text(d, (W / 2, 330), 'SUN WARMS IT', F_MED, AMBER, warm)
        shadow_text(d, (W / 2, 410), 'GAS ESCAPES → A TINY PUSH', F_LABEL, WHITE, warm)
        pa = ramp(t, 3.4, 3.7)
        if pa > 0:
            x0 = cx + A + 20
            d.line([x0, cy, x0 + 110 * pa, cy], fill=AMBER, width=12)
            d.polygon([(x0 + 110 * pa + 30, cy), (x0 + 110 * pa - 6, cy - 26), (x0 + 110 * pa - 6, cy + 26)], fill=AMBER)
    top_label(img, 'HOW IT MAY WORK')
    return img

CAPS9 = [(0, 6.0, 'Hydrogen trapped in its ice, warmed by the Sun, may have pushed it.', ['Hydrogen', 'ice,', 'Sun,', 'pushed'])]


# ---------- S10: gone, loop + end ----------
def s10(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    streak_stars(d, t, lerp(600, 60, ease(ramp(t, 0, 4.0))), a=0.9)
    L = lerp(700, 26, ease(ramp(t, 0.0, 4.6)))
    x = lerp(540, 760, ease(ramp(t, 0, 4.6)))
    y = lerp(720, 560, ease(ramp(t, 0, 4.6)))
    if t < 4.8:
        img = rock(img, x, y, L, -0.3 + 0.1 * t, 0.4 + 1.0 * t, 0.6)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((800, 500), 'PEGASUS →', font=F_LABEL, fill=CYAN + (int(255 * ramp(t, 2.6, 3.0)),), anchor='lm')
    a = ramp(t, 0.2, 0.5) * (1 - ramp(t, 4.8, 5.1))
    if t < 2.4:
        shadow_text(d, (W / 2, 380), 'GONE FOREVER', F_HUGE, WHITE, a)
    else:
        f = fit_font(d, 'WHAT WAS IT?', 960, 140)
        shadow_text(d, (W / 2, 380), 'WHAT WAS IT?', f, WHITE, ramp(t, 2.4, 2.6) * (1 - ramp(t, 4.8, 5.1)))
    top_label(img, 'STILL DEBATED', 1 - ramp(t, 4.8, 5.1))
    a2 = ramp(t, 5.2, 5.6)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, 5.0, "Now it's gone forever. So what flew past us in 2017?", ['gone', 'forever.', '2017?'])]


SCENES = [
    ('s01', s1, 5.0, CAPS1),
    ('s02', s2, 5.0, CAPS2),
    ('s03', s3, 4.0, CAPS3),
    ('s04', s4, 5.0, CAPS4),
    ('s05', s5, 6.0, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 5.0, CAPS7),
    ('s08', s8, 5.0, CAPS8),
    ('s09', s9, 6.0, CAPS9),
    ('s10', s10, 11.0, CAPS10),
]

OUTRO = 'Icy comet, or something stranger? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'In 2017, something from another star flew through our solar system.': 'In twenty seventeen, something from another star flew through our solar system.',
    'Its Hawaiian name, ʻOumuamua, means a messenger from afar.': 'Its Hawaiian name, oh-moo-ah-moo-ah, means a messenger from afar.',
    'It whipped around the Sun at 87 kilometres per second.': 'It whipped around the Sun at eighty-seven kilometres per second.',
    'It was up to 400 metres long, maybe ten times longer than wide.': 'It was up to four hundred metres long, maybe ten times longer than wide.',
    'An alien light sail? In 2023, scientists proposed something simpler.': 'An alien light sail? In twenty twenty-three, scientists proposed something simpler.',
    "Now it's gone forever. So what flew past us in 2017?": "Now it's gone forever. So what flew past us in twenty seventeen?",
}


def SFX(tr, G):
    tr.wind([(0, 0.5), (G('s02', 0), 0.35), (G('s04', 0), 0.3), (G('s06', 0), 0.35), (G('s08', 0), 0.3),
             (G('s10', 0), 0.45), (G('s10', 10.5), 0.3), (G('s10', 11.0), 0.0)])
    tr.whoosh(G('s01', 0.0), G('s01', 2.0), 0.3, 200, 1800)
    tr.rumble(G('s01', 0.0), G('s01', 5.0), 0.18)
    tr.boom(G('s01', 2.6), 0.45)
    tr.whoosh(G('s02', 2.5), G('s02', 3.3), 0.15, 300, 2000)
    tr.whoosh(G('s03', 0.0), G('s03', 3.8), 0.12, 400, 1400)
    tr.whoosh(G('s04', 1.6), G('s04', 3.2), 0.22, 200, 2500)
    tr.rumble(G('s05', 0.0), G('s05', 6.0), 0.12)
    tr.boom(G('s06', 1.4), 0.35)
    tr.boom(G('s06', 2.3), 0.35)
    tr.boom(G('s06', 3.2), 0.4)
    tr.whoosh(G('s07', 0.4), G('s07', 4.2), 0.12, 250, 1200)
    tr.boom(G('s08', 2.4), 0.5)
    tr.crackle(G('s09', 0.2), G('s09', 2.4), 0.05)
    tr.whoosh(G('s09', 2.8), G('s09', 5.0), 0.14, 600, 3000)
    tr.whoosh(G('s10', 0.0), G('s10', 4.5), 0.2, 1500, 200)
