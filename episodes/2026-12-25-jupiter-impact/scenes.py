"""Episode: The 2011 Jupiter Incident is fake. The real Jupiter impact: comet Shoemaker-Levy 9, July 1994.
Visuals: three real Hubble photos (string of fragments, May 1994, public domain; fragment G impact site,
NASA Hubble via Flickr, CC BY 2.0; multiple impact sites, public domain), plus drawn Jupiter, comet
fragments, fireballs, the Juno probe, a tidal break-up diagram, a far-side rotation diagram and counters.
See photos/2026-12-25-jupiter-impact/credits.json.
No people, animals or birds. The viral 2011 story is named only as a made-up story; none of its
characters or the streamers it uses are shown or named."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 70, 60)
FIRE = (255, 200, 120)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-25-jupiter-impact')
P_STRING = os.path.join(PH, 'string.jpg')
P_SITE = os.path.join(PH, 'site.jpg')
P_MULTI = os.path.join(PH, 'multi.jpg')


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


# ---------- drawn Jupiter (cached numpy render) ----------
_JUP = {}
SCARS = ((-0.35, 0.62, 0.07), (-0.05, 0.66, 0.05), (0.22, 0.64, 0.09), (0.48, 0.6, 0.06))

def jup(R, scars=False):
    key = (R, scars)
    if key in _JUP:
        return _JUP[key]
    n = 2 * R + 4
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx - R - 2) / R, (yy - R - 2) / R
    r = np.sqrt(x * x + y * y)
    z = np.sqrt(np.clip(1 - r * r, 0, 1))
    w = y + 0.018 * np.sin(x * 9 + y * 40) + 0.010 * np.sin(x * 23 - y * 17)
    b = 0.5 + 0.5 * np.sin(w * math.pi * 7.5)
    b2 = 0.5 + 0.5 * np.sin(w * math.pi * 17 + 1.0)
    cream, tan, brown = np.array((238, 222, 196.)), np.array((205, 158, 112.)), np.array((150, 102, 72.))
    col = cream[None, None] * (1 - b[..., None]) + tan[None, None] * b[..., None]
    dk = np.clip((b2 - 0.82) * 5, 0, 1)[..., None]
    col = col * (1 - 0.6 * dk) + brown[None, None] * 0.6 * dk
    eq = np.clip(1 - np.abs(w) / 0.12, 0, 1)[..., None]
    col = col * (1 - 0.6 * eq) + np.array((246, 240, 228.))[None, None] * 0.6 * eq
    grs = np.clip(1 - (((x - 0.3) / 0.17) ** 2 + ((y - 0.36) / 0.09) ** 2), 0, 1)[..., None]
    col = col * (1 - 0.8 * grs) + np.array((210, 118, 82.))[None, None] * 0.8 * grs
    if scars:
        for sx, sy, s in SCARS:
            g = np.exp(-(((x - sx) / (s * 1.5)) ** 2 + ((y - sy) / s) ** 2))[..., None]
            col = col * (1 - 0.85 * g) + np.array((58, 40, 36.))[None, None] * 0.85 * g
    shade = (0.22 + 0.78 * z ** 0.55)[..., None]
    col = col * shade
    alpha = np.clip((1 - r) * R, 0, 1) * 255
    rgba = np.dstack([np.clip(col, 0, 255), alpha]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA')
    _JUP[key] = im
    return im


def paste_jup(img, cx, cy, R, scars=False):
    j = jup(R, scars)
    img.paste(j, (int(cx - R - 2), int(cy - R - 2)), j)


def fireball(img, x, y, k, size=1.0):
    """k: 0..1 brightness. Additive glow (a fireball/plume on the limb)."""
    arr = to_arr(img)
    glow(arr, x, y, 260 * size, (255, 150, 60), 0.9 * k)
    glow(arr, x, y, 110 * size, (255, 220, 160), 1.6 * k)
    glow(arr, x, y, 40 * size, (255, 255, 240), 2.0 * k)
    return to_img(arr)


def fragment(img, x, y, ang, L=90, k=1.0):
    """A comet fragment: bright head and a tail pointing back along -ang."""
    arr = to_arr(img)
    for i in range(10):
        q = i / 10
        glow(arr, x - math.cos(ang) * L * q, y - math.sin(ang) * L * q, 14 * (1 - q * 0.5), (190, 225, 255), 0.5 * k * (1 - q))
    glow(arr, x, y, 10, (255, 255, 255), 1.5 * k)
    return to_img(arr)


def top_shade(img, h=520):
    """Darken the top of a bright photo so the label and big text stay readable."""
    arr = to_arr(img)
    k = np.clip(1 - np.arange(h, dtype=np.float32) / h, 0, 1)[:, None, None]
    arr[:h] = arr[:h] * (1 - 0.75 * k)
    return to_img(arr)


def ring(d, cx, cy, t, base=60, col=AMBER, period=0.9):
    q = (t % period) / period
    r = base + 50 * q
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (int(230 * (1 - q)),), width=5)


def photo_xy(path, t, dur, zoom, pan, px, py, top=0, bottom=1300):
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
    return (px * sw - x0) * s, (py * sh - y0) * s + top, s


# ---------- S1: hook, a fireball on Jupiter ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.8, ymax=1180)
    cx, cy, R = 600, 820, 470
    paste_jup(img, cx, cy, R)
    # plume on the lower-left limb, bright from frame 0, flickering
    lx, ly = cx - R * 0.80, cy + R * 0.56
    k = 0.95 + 0.15 * math.sin(t * 23) - 0.25 * ramp(t, 1.4, 2.4)
    if t > 2.5:
        k = 1.25 * math.exp(-(t - 2.5) * 1.3) + 0.6
    img = fireball(img, lx, ly, k, 1.1)
    # incoming fragments from the upper left
    for i in range(3):
        p = (t * 0.35 + i * 0.33) % 1
        img = fragment(img, lerp(60, lx - 20, p), lerp(260, ly - 60, p) - 40 * i, math.atan2(ly - 260, lx - 60), 110, 0.9 * (1 - p * 0.3))
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.5:
        f = fit_font(d, 'JUPITER WAS HIT', 980, 160)
        d.rounded_rectangle([40, 300, W - 40, 560], radius=30, fill=(0, 0, 0, 130))
        shadow_text(d, (W / 2, 395), 'JUPITER WAS HIT', f, WHITE)
        shadow_text(d, (W / 2, 505), 'FOR REAL', F_MED, AMBER)
    else:
        a = ramp(t, 2.5, 2.65)
        d.rounded_rectangle([140, 300, W - 140, 560], radius=30, fill=(0, 0, 0, int(130 * a)))
        shadow_text(d, (W / 2, 400), 'NOT 2011', fit_font(d, 'NOT 2011', 900, 150), WHITE, a)
        shadow_text(d, (W / 2, 505), 'JULY 1994', F_MED, AMBER, a)
    top_label(img, 'UNEXPLAINED FILES #31')
    return img

CAPS1 = [(0, 4.8, 'The 2011 Jupiter Incident is fake. But Jupiter really was hit.', ['fake.', 'really', 'hit.'])]


# ---------- S2: the viral story is made up; only a robot probe went in 2011 ----------
def probe(d, x, y, s=1.0, a=255):
    for ang in (math.radians(-90), math.radians(30), math.radians(150)):
        ex, ey = x + math.cos(ang) * 150 * s, y + math.sin(ang) * 150 * s
        nx, ny = -math.sin(ang) * 22 * s, math.cos(ang) * 22 * s
        sx, sy = x + math.cos(ang) * 30 * s, y + math.sin(ang) * 30 * s
        d.polygon([(sx + nx, sy + ny), (ex + nx, ey + ny), (ex - nx, ey - ny), (sx - nx, sy - ny)], fill=(60, 90, 150, a), outline=(150, 190, 240, a))
        for j in range(1, 5):
            q = j / 5
            px, py = lerp(sx, ex, q), lerp(sy, ey, q)
            d.line([px + nx, py + ny, px - nx, py - ny], fill=(150, 190, 240, a), width=2)
    pts = [(x + 34 * s * math.cos(math.radians(60 * i + 30)), y + 34 * s * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    d.polygon(pts, fill=(200, 200, 210, a), outline=(250, 250, 250, a))


def s2(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 3.0:
        # glitchy title card + stamp
        rng = np.random.default_rng(int(t * 12))
        for i in range(10):
            yy = rng.uniform(300, 1100)
            d.rectangle([0, yy, W, yy + rng.uniform(2, 10)], fill=(40, 60, 90, 90))
        f = fit_font(d, '"2011 JUPITER INCIDENT"', 980, 110)
        jx = rng.uniform(-6, 6) if (t * 10) % 3 < 1 else 0
        shadow_text(d, (W / 2 + jx, 560), '"2011 JUPITER INCIDENT"', f, WHITE)
        shadow_text(d, (W / 2, 660), 'VIRAL HORROR STORY', F_MED, GREY)
        if t > 0.9:
            k = ramp(t, 0.9, 1.05)
            sc = lerp(1.6, 1.0, k)
            st = Image.new('RGBA', (700, 260), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            sd.rounded_rectangle([10, 10, 690, 250], radius=24, outline=RED + (255,), width=14)
            sd.text((350, 132), 'FAKE', font=font('InterDisplay-Black.otf', 190), fill=RED + (255,), anchor='mm')
            st = st.rotate(-12, expand=True, resample=Image.BICUBIC)
            st = st.resize((int(st.width * sc), int(st.height * sc)))
            img.paste(st, (int(W / 2 - st.width / 2), int(900 - st.height / 2)), st)
        top_label(img, 'MADE-UP STORY')
    else:
        q = t - 3.0
        draw_stars(d, t, 0.7, ymax=1180)
        paste_jup(img, 860, 420, 120)
        d = ImageDraw.Draw(img, 'RGBA')
        k = ease(min(q / 3.0, 1))
        probe(d, lerp(250, 520, k), lerp(980, 700, k), 0.9)
        a = ramp(q, 0.2, 0.5)
        shadow_text(d, (W / 2, 260), 'JUNO · AUG 2011', F_MED, WHITE, a)
        shadow_text(d, (330, 1080), 'ROBOT PROBE', F_LABEL, CYAN, ramp(q, 0.8, 1.1))
        shadow_text(d, (W / 2, 1180), 'NO ONE HAS EVER FLOWN TO JUPITER', F_LABEL, AMBER, ramp(q, 1.4, 1.7))
        top_label(img, 'WHAT REALLY WENT IN 2011')
    return img

CAPS2 = [(0, 3.0, 'Nobody has ever flown to Jupiter.', ['Nobody', 'flown']),
         (3.0, 6.2, 'In 2011, only a robot went: Juno.', ['robot', 'Juno.'])]


# ---------- S3: the string of fragments (real Hubble photo) ----------
Z3, PAN3 = (1.05, 1.35), (0.25, 0.45, 0.72, 0.6)
def s3(t):
    dur = 5.0
    img = photo(P_STRING, t, dur, zoom=Z3, pan=PAN3, top=430, bottom=1130, dim=1.25, fade=120)
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 290), 'SHOEMAKER-LEVY 9', fit_font(d, 'SHOEMAKER-LEVY 9', 960, 120), WHITE, ramp(t, 0.1, 0.4))
    n = int(lerp(1, 21, ease(ramp(t, 0.6, 3.4))))
    shadow_text(d, (W / 2, 400), f'{n} PIECES', F_MED, AMBER, ramp(t, 0.6, 0.9))
    top_label(img, 'REAL PHOTO · HUBBLE, 1994')
    return img

CAPS3 = [(0, 5.0, 'In 1993, astronomers found a comet broken into 21 pieces.', ['1993,', 'comet', '21'])]


# ---------- S4: torn apart by Jupiter's gravity, July 1992 ----------
def path4(u):
    # a curve that sweeps in from the upper right, close past Jupiter's limb, and out to the lower right
    ang = lerp(-1.25, 1.25, u)
    r = 250 / (0.62 + 0.38 * math.cos(ang))
    return 330 + r * math.cos(ang), 700 + r * math.sin(ang)


def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.6, ymax=1180)
    paste_jup(img, 330, 700, 200)
    d = ImageDraw.Draw(img, 'RGBA')
    # danger zone
    for i in range(0, 360, 8):
        a0 = math.radians(i)
        d.arc([330 - 290, 700 - 290, 330 + 290, 700 + 290], i, i + 4, fill=RED + (170,), width=3)
    shadow_text(d, (330, 385), 'TOO CLOSE', F_SMALL, RED, ramp(t, 0.3, 0.6))
    pts = [path4(i / 80) for i in range(81)]
    d.line(pts, fill=CYAN + (80,), width=2)
    u = ease(ramp(t, 0.2, 3.6))
    img2 = img
    if u < 0.5:
        x, y = path4(u)
        img2 = fragment(img2, x, y, math.atan2(y - path4(max(u - 0.02, 0))[1], x - path4(max(u - 0.02, 0))[0]), 90, 1.3)
    else:
        for i in range(21):
            spread = (u - 0.5) * 0.30
            uu = u - spread * i / 20
            uu = max(uu, 0.5)
            x, y = path4(uu)
            img2 = fragment(img2, x, y, 1.0, 18, 0.9) if i % 3 == 0 else img2
            dd = ImageDraw.Draw(img2, 'RGBA')
            dd.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(230, 245, 255, 255))
    img = img2
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 280), 'JULY 1992', F_HUGE, WHITE)
    shadow_text(d, (W / 2, 1060), 'TORN APART BY GRAVITY', fit_font(d, 'TORN APART BY GRAVITY', 960, 84), AMBER, ramp(t, 2.0, 2.3))
    top_label(img, 'A YEAR EARLIER')
    return img

CAPS4 = [(0, 4.2, "A year earlier, Jupiter's gravity had torn it apart.", ['gravity', 'torn'])]


# ---------- S5: the impacts, July 16-22, 1994 ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.7, ymax=700)
    cx, cy, R = 540, 1520, 900
    paste_jup(img, cx, cy, R)
    ang = math.atan2(1.0, -0.55)
    for i in range(4):
        p = ((t - i * 1.1) / 1.3)
        if 0 <= p < 1:
            ex = 380 + i * 150
            img = fragment(img, lerp(ex + 420, ex, p), lerp(420, 700, p), math.atan2(280, -420), 140)
        elif p >= 1:
            ex = 380 + i * 150
            k = math.exp(-(p - 1) * 2.2)
            img = fireball(img, ex, 690, k, 0.6)
    d = ImageDraw.Draw(img, 'RGBA')
    v = int(lerp(0, 60, ease(ramp(t, 0.4, 2.6))))
    shadow_text(d, (W / 2, 300), f'{v} KM/S', F_HUGE, WHITE)
    shadow_text(d, (W / 2, 420), f'{v * 3600:,} KM/H', F_MED, AMBER, ramp(t, 0.4, 0.7))
    top_label(img, 'JULY 16–22, 1994')
    return img

CAPS5 = [(0, 5.0, 'In July 1994, they hit Jupiter at sixty kilometres per second.', ['July', '1994,', 'sixty'])]


# ---------- S6: far side, then into view ----------
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.5, ymax=1180)
    cx, cy, R = 540, 660, 250
    # view from above the pole: concentric bands
    for i in range(14, 0, -1):
        rr = R * i / 14
        c = (205, 160, 115) if i % 2 else (232, 214, 186)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c)
    # night half (away from the Sun, which is to the right)
    d.pieslice([cx - R, cy - R, cx + R, cy + R], 90, 270, fill=(0, 0, 0, 120))
    # Earth direction
    d.line([cx, cy + R + 40, cx, 1080], fill=CYAN + (200,), width=4)
    d.polygon([(cx - 16, 1060), (cx + 16, 1060), (cx, 1090)], fill=CYAN + (220,))
    shadow_text(d, (cx + 120, 1070), 'TO EARTH', F_SMALL, CYAN)
    # spin arrow
    d.arc([cx - R - 40, cy - R - 40, cx + R + 40, cy + R + 40], 200, 330, fill=WHITE + (200,), width=4)
    ax, ay = cx + (R + 40) * math.cos(math.radians(330)), cy + (R + 40) * math.sin(math.radians(330))
    d.polygon([(ax, ay), (ax - 26, ay - 6), (ax - 8, ay + 22)], fill=WHITE + (220,))
    # impact point: starts on the far side (top), turns towards Earth (bottom)
    k = ease(ramp(t, 1.6, 4.2))
    th = math.radians(lerp(-90, 30, k))
    px, py = cx + R * 0.82 * math.cos(th), cy + R * 0.82 * math.sin(th)
    if t < 1.6:
        img = fireball(img, cx, cy - R * 0.9, math.exp(-max(t - 0.4, 0) * 1.5) * (t > 0.4), 0.5)
        d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([px - 18, py - 18, px + 18, py + 18], fill=(50, 34, 30, 255), outline=AMBER + (255,), width=4)
    if t > 4.2:
        ring(d, px, py, t, 30)
    a1 = 1 - ramp(t, 3.0, 3.3)
    shadow_text(d, (W / 2, 280), 'HIT ON THE FAR SIDE', fit_font(d, 'HIT ON THE FAR SIDE', 960, 96), WHITE, a1)
    shadow_text(d, (W / 2, 280), 'IN VIEW MINUTES LATER', fit_font(d, 'IN VIEW MINUTES LATER', 960, 90), AMBER, 1 - a1)
    shadow_text(d, (W / 2, 1180), 'ONE SPIN EVERY ~10 HOURS', F_LABEL, GREY)
    top_label(img, 'SEEN FROM ABOVE THE POLE')
    return img

CAPS6 = [(0, 5.2, "They hit the far side, but Jupiter's spin showed the scars in minutes.", ['far', 'side,', 'minutes.'])]


# ---------- S7: fragment G ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.6, ymax=1180)
    cx, cy, R = 640, 820, 420
    paste_jup(img, cx, cy, R)
    lx, ly = cx - R * 0.78, cy + R * 0.6
    if t < 0.8:
        img = fragment(img, lerp(80, lx, t / 0.8), lerp(420, ly, t / 0.8), math.atan2(ly - 420, lx - 80), 140)
    else:
        q = t - 0.8
        img = fireball(img, lx, ly, 2.2 * math.exp(-q * 0.9) + 0.5, 1.0 + 0.8 * min(q, 1))
    d = ImageDraw.Draw(img, 'RGBA')
    n = int(lerp(0, 6_000_000, ease(ramp(t, 0.8, 3.0))))
    shadow_text(d, (W / 2, 290), f'{n:,}', fit_font(d, '6,000,000', 960, 150), WHITE)
    a2 = ramp(t, 3.2, 3.5)
    shadow_text(d, (W / 2, 410), 'MEGATONS OF TNT', F_MED, AMBER, 1 - a2)
    shadow_text(d, (W / 2, 410), '100,000× THE BIGGEST BOMB', fit_font(d, '100,000× THE BIGGEST BOMB', 960, 64), AMBER, a2)
    top_label(img, 'FRAGMENT G · JULY 18, 1994')
    return img

CAPS7 = [(0, 5.0, 'The biggest, fragment G, released about six million megatons.', ['G,', 'six', 'million'])]


# ---------- S8: the Earth-sized scar (real Hubble photo of the G site) ----------
Z8, PAN8 = (1.0, 1.45), (0.45, 0.55, 0.44, 0.57)
def s8(t):
    dur = 4.5
    img = top_shade(photo(P_SITE, t, dur, zoom=Z8, pan=PAN8, dim=1.0))
    d = ImageDraw.Draw(img, 'RGBA')
    x, y, s = photo_xy(P_SITE, t, dur, Z8, PAN8, 0.435, 0.567)
    rr = 0.12 * 480 * s
    a = ramp(t, 0.8, 1.1)
    d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=AMBER + (int(240 * a),), width=6)
    shadow_text(d, (W / 2, 300), 'AS WIDE AS EARTH', fit_font(d, 'AS WIDE AS EARTH', 960, 120), WHITE, ramp(t, 0.2, 0.5))
    shadow_text(d, (W / 2, 415), '~12,000 KM', F_MED, AMBER, ramp(t, 1.4, 1.7))
    top_label(img, 'REAL PHOTO · HUBBLE · G SITE')
    return img

CAPS8 = [(0, 4.5, 'It left a dark scar about as wide as Earth.', ['dark', 'scar', 'Earth.'])]


# ---------- S9: a first in history (real Hubble photo, multiple impact sites) ----------
Z9, PAN9 = (1.0, 1.25), (0.35, 0.5, 0.65, 0.55)
def s9(t):
    dur = 5.5
    img = top_shade(photo(P_MULTI, t, dur, zoom=Z9, pan=PAN9, dim=0.8), 600)
    d = ImageDraw.Draw(img, 'RGBA')
    a1 = ramp(t, 0.2, 0.5) * (1 - ramp(t, 2.8, 3.1))
    shadow_text(d, (W / 2, 300), 'A FIRST IN HISTORY', fit_font(d, 'A FIRST IN HISTORY', 960, 120), WHITE, a1)
    a2 = ramp(t, 3.1, 3.4)
    shadow_text(d, (W / 2, 300), 'WATCHED AS IT HAPPENED', fit_font(d, 'WATCHED AS IT HAPPENED', 960, 100), WHITE, a2)
    shadow_text(d, (W / 2, 410), 'SCARS FROM SEVERAL PIECES', F_MED, AMBER, ramp(t, 1.2, 1.5))
    top_label(img, 'REAL PHOTO · HUBBLE, JULY 1994')
    return img

CAPS9 = [(0, 5.5, 'It was the first collision in our solar system ever watched.', ['first', 'collision', 'watched'])]


# ---------- S10: loop back ----------
def s10(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.8, ymax=1180)
    R = int(lerp(330, 380, ease(min(t / 10, 1))))
    paste_jup(img, 540, 780, R, scars=True)
    d = ImageDraw.Draw(img, 'RGBA')
    a1 = ramp(t, 0.2, 0.5) * (1 - ramp(t, 3.4, 3.7))
    shadow_text(d, (W / 2, 300), 'NOT 2011', fit_font(d, 'NOT 2011', 960, 140), WHITE, a1)
    shadow_text(d, (W / 2, 420), 'THE REAL ONE: 1994', F_MED, AMBER, ramp(t, 1.4, 1.7) * (1 - ramp(t, 3.4, 3.7)))
    a2 = ramp(t, 3.7, 4.0)
    shadow_text(d, (W / 2, 300), 'COULD IT HIT EARTH?', fit_font(d, 'COULD IT HIT EARTH?', 960, 120), WHITE, a2)
    shadow_text(d, (W / 2, 420), 'TELL ME IN THE COMMENTS', F_MED, AMBER, ramp(t, 4.5, 4.8))
    top_label(img, 'THE REAL JUPITER INCIDENT')
    return img

CAPS10 = [(0, 10.0, 'So forget 2011. The real Jupiter incident was 1994.', ['2011.', 'real', '1994.'])]


SCENES = [
    ('s01', s1, 4.8, CAPS1),
    ('s02', s2, 6.2, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 4.2, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 5.2, CAPS6),
    ('s07', s7, 5.0, CAPS7),
    ('s08', s8, 4.5, CAPS8),
    ('s09', s9, 5.5, CAPS9),
    ('s10', s10, 10.0, CAPS10),
]

OUTRO = 'Could that happen to Earth? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'The 2011 Jupiter Incident is fake. But Jupiter really was hit.': 'The twenty eleven Jupiter Incident is fake. But Jupiter really was hit.',
    'In 2011, only a robot went: Juno.': 'In twenty eleven, only a robot went: Juno.',
    'In 1993, astronomers found a comet broken into 21 pieces.': 'In nineteen ninety-three, astronomers found a comet broken into twenty-one pieces.',
    'In July 1994, they hit Jupiter at sixty kilometres per second.': 'In July nineteen ninety-four, they hit Jupiter at sixty kilometres per second.',
    'The biggest, fragment G, released about six million megatons.': 'The biggest, fragment gee, released about six million megatons.',
    'So forget 2011. The real Jupiter incident was 1994.': 'So forget twenty eleven. The real Jupiter incident was nineteen ninety-four.',
}


def SFX(tr, G):
    tr.wind([(0, 0.4), (G('s03', 0), 0.3), (G('s06', 0), 0.3), (G('s08', 0), 0.35), (G('s10', 0), 0.4),
             (G('s10', 9.5), 0.3), (G('s10', 10.0), 0.0)])
    tr.rumble(G('s01', 0.0), G('s01', 4.8), 0.25)
    tr.boom(G('s01', 0.0), 0.6)
    tr.boom(G('s01', 2.5), 0.5)
    tr.crackle(G('s02', 0.0), G('s02', 0.9), 0.06)
    tr.boom(G('s02', 0.9), 0.35, 1.5)
    tr.whoosh(G('s02', 3.0), G('s02', 6.0), 0.12, 300, 900)
    tr.whoosh(G('s03', 0.0), G('s03', 2.0), 0.12, 300, 1500)
    tr.whoosh(G('s04', 0.2), G('s04', 2.0), 0.18, 400, 2000)
    tr.crackle(G('s04', 1.9), G('s04', 3.4), 0.08)
    for i in range(4):
        tr.whoosh(G('s05', i * 1.1), G('s05', i * 1.1 + 1.3), 0.14, 2000, 300)
        tr.boom(G('s05', i * 1.1 + 1.3), 0.45, 2.0)
    tr.boom(G('s06', 0.4), 0.3)
    tr.rumble(G('s06', 1.6), G('s06', 4.2), 0.1)
    tr.whoosh(G('s07', 0.0), G('s07', 0.8), 0.2, 2500, 300)
    tr.boom(G('s07', 0.8), 1.0, 4.0)
    tr.rumble(G('s07', 0.8), G('s07', 5.0), 0.3)
    tr.rumble(G('s08', 0.0), G('s08', 4.5), 0.12)
    tr.whoosh(G('s09', 0.0), G('s09', 2.0), 0.1, 300, 1200)
    tr.rumble(G('s10', 0.0), G('s10', 10.0), 0.12)
    tr.boom(G('s10', 3.7), 0.35)
