"""Episode: The sailing stones of Racetrack Playa, Death Valley. Rocks up to 320 kg leave long trails across a dry
lakebed, but for decades nobody saw one move. In 2013-14 a GPS experiment caught them: thin ice and light wind.
Visuals: two real photos (no people, animals or birds in frame): a sailing stone and its trail with the
Grandstand on the horizon (Lgcharlot, CC BY-SA 4.0) and a night panorama of the playa with a stone and tracks
(Dan Duriscoe / NPS, public domain). Plus a drawn map, a drawn rock on cracked mud with a weight counter, a
top-down view of parallel trails, a list of old theories, a GPS rock, an ice cross-section and ice panels
pushing rocks. See photos/2026-12-31-sailing-stones/credits.json. No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 80, 70)
MUD = (196, 170, 128)
MUD_D = (150, 126, 92)
ROCK = (92, 98, 108)
ROCK_L = (130, 138, 150)
ROCK_D = (56, 60, 68)
ICE = (170, 225, 255)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-31-sailing-stones')
P_PLAYA = os.path.join(PH, 'playa.jpg')
P_NIGHT = os.path.join(PH, 'nightsky.jpg')

PLAYA = (-117.56, 36.68)
LA = (-118.24, 34.05)
VEGAS = (-115.14, 36.17)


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


def box(d, y0, y1, a=1.0, x0=50, x1=None):
    if a > 0:
        d.rounded_rectangle([x0, y0, W - 50 if x1 is None else x1, y1], radius=30, fill=(0, 0, 0, int(150 * a)))


# ---------- cracked-mud texture (cached) ----------
_MUD = {}

def mud_tex(w=W, h=1300, cells=520, seed=5):
    key = (w, h, cells, seed)
    if key not in _MUD:
        from scipy.spatial import cKDTree
        rng = np.random.default_rng(seed)
        pts = np.c_[rng.uniform(0, w, cells), rng.uniform(0, h, cells)]
        yy, xx = np.mgrid[0:h, 0:w]
        dd, _ = cKDTree(pts).query(np.c_[xx.ravel(), yy.ravel()], k=2)
        edge = (dd[:, 1] - dd[:, 0]).reshape(h, w)
        crack = np.clip(1 - edge / 3.0, 0, 1)[..., None]
        shade = (0.93 + 0.07 * np.clip(dd[:, 0].reshape(h, w) / 30, 0, 1))[..., None]
        base = np.array(MUD, np.float32) * shade
        arr = base * (1 - crack) + np.array(MUD_D, np.float32) * crack
        _MUD[key] = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return _MUD[key]


ROCK_SHAPE = [(-1.0, 0.1), (-0.8, -0.55), (-0.2, -0.85), (0.5, -0.75), (1.0, -0.2), (0.85, 0.5), (0.2, 0.8), (-0.6, 0.65)]


def rock(d, x, y, r, a=255, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    pts = [(x + r * (px * c - py * s), y + r * 0.8 * (px * s + py * c)) for px, py in ROCK_SHAPE]
    sh = [(px + r * 0.18, py + r * 0.18) for px, py in pts]
    d.polygon(sh, fill=(40, 30, 20, int(a * 0.55)))
    d.polygon(pts, fill=ROCK + (a,))
    d.polygon([pts[1], pts[2], pts[3], (x, y)], fill=ROCK_L + (a,))
    d.polygon([pts[5], pts[6], pts[7], (x, y)], fill=ROCK_D + (a,))


# ---------- S1: hook (real photo) ----------
def s1(t):
    img = photo(P_PLAYA, t, 4.5, zoom=(1.08, 1.2), pan=(0.48, 0.62, 0.46, 0.66), dim=0.82)
    d = ImageDraw.Draw(img, 'RGBA')
    if t < 2.3:
        box(d, 270, 610)
        shadow_text(d, (W / 2, 380), 'THIS ROCK', fit_font(d, 'THIS ROCK', 940, 190), WHITE)
        shadow_text(d, (W / 2, 530), 'MOVED ALONE', fit_font(d, 'MOVED ALONE', 940, 150), AMBER)
    else:
        a = ramp(t, 2.3, 2.45)
        sc = 1 + 0.25 * (1 - ease(ramp(t, 2.3, 2.6)))
        box(d, 300, 600, a)
        shadow_text(d, (W / 2, 450), 'BUT HOW?', fit_font(d, 'BUT HOW?', 900, int(190 * sc)), RED, a)
    # pulsing ring around the rock
    k = ease(t / 4.5)
    z = lerp(1.08, 1.2, k)
    rx, ry = 540 + (0.48 - lerp(0.48, 0.46, k)) * 1920 * 0.615 * z + 15, 940
    r = 150 + 12 * math.sin(t * 5)
    d.ellipse([rx - r, ry - r * 0.62, rx + r, ry + r * 0.62], outline=AMBER + (200,), width=6)
    top_label(img, 'UNEXPLAINED FILES #37')
    return img

CAPS1 = [(0, 4.5, 'These rocks move across the desert, and nobody saw how.',
          ['rocks', 'move', 'nobody', 'how.'])]


# ---------- S2: map ----------
def s2(t):
    k = ease(ramp(t, 0.0, 3.2))
    s = lerp(55, 190, k)
    cam = Cam(lerp(-118.6, PLAYA[0], k), lerp(35.9, PLAYA[1], k), s, cy=780)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    for (lon, lat), lab, dy in ((LA, 'LOS ANGELES', 50), (VEGAS, 'LAS VEGAS', 50)):
        x, y = cam.xy(lon, lat); x, y = float(x), float(y)
        if -50 < x < W + 50 and 250 < y < 1250:
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=WHITE + (220,))
            shadow_text(d, (x, y + dy), lab, F_SMALL, GREY, 1 - k * 0.6)
    x, y = cam.xy(*PLAYA); x, y = float(x), float(y)
    arr = to_arr(img); glow(arr, x, y, 70, AMBER, 0.8 + 0.2 * math.sin(t * 6)); img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=AMBER + (255,))
    shadow_text(d, (x, y - 75), 'RACETRACK PLAYA', F_MED, WHITE, ramp(t, 1.2, 1.6))
    shadow_text(d, (W / 2, 300), 'DEATH VALLEY', fit_font(d, 'DEATH VALLEY', 920, 150), AMBER, ramp(t, 0.05, 0.35))
    shadow_text(d, (W / 2, 420), 'CALIFORNIA, USA', F_LABEL, WHITE, ramp(t, 0.4, 0.7))
    q = ramp(t, 2.6, 2.9)
    if q > 0:
        d.rounded_rectangle([200, 1000, 880, 1110], radius=26, fill=(0, 0, 0, int(170 * q)), outline=CYAN + (int(255 * q),), width=4)
        shadow_text(d, (W / 2, 1055), 'DRY LAKE · ABOUT 4.8 km LONG', F_LABEL, CYAN, q)
    top_label(img, 'WHERE IT HAPPENS')
    return img

CAPS2 = [(0, 4.5, 'This is Racetrack Playa, a dry lake in Death Valley.',
          ['Racetrack', 'Playa,', 'Death', 'Valley.'])]


# ---------- S3: a heavy rock on cracked mud ----------
def playa_scene(t):
    img = Image.new('RGB', (W, H), BG)
    arr = to_arr(img)
    y = np.linspace(0, 1, 620, dtype=np.float32)[:, None, None]
    sky = np.array((40, 70, 120), np.float32) * (1 - y) + np.array((150, 170, 200), np.float32) * y
    arr[0:620] = sky
    img = to_img(arr)
    tex = mud_tex().resize((W, 640))
    img.paste(tex, (0, 620))
    d = ImageDraw.Draw(img, 'RGBA')
    d.polygon([(0, 620), (0, 470), (150, 430), (330, 520), (520, 455), (700, 540), (880, 470), (W, 520), (W, 620)], fill=(120, 104, 110))
    d.polygon([(0, 620), (0, 560), (260, 540), (500, 585), (760, 550), (W, 580), (W, 620)], fill=(150, 128, 120))
    d.rectangle([0, 1260, W, H], fill=BG)
    return img, d


def s3(t):
    img, d = playa_scene(t)
    slide = ease(ramp(t, 1.6, 4.5))
    rx = 470 + 120 * slide
    ry = 1020
    # trail behind the rock, receding toward the horizon
    tw = 70
    d.polygon([(rx - tw, ry + 30), (rx + tw * 0.6, ry + 30), (rx - 120, 640), (rx - 150, 640)], fill=(170, 146, 110, 220))
    rock(d, rx, ry, 120)
    kg = int(round(lerp(0, 320, ease(ramp(t, 0.2, 2.2)))))
    box(d, 230, 470)
    shadow_text(d, (W / 2, 320), f'UP TO {kg} kg', fit_font(d, 'UP TO 320 kg', 920, 150), AMBER)
    shadow_text(d, (W / 2, 425), 'ABOUT 700 POUNDS', F_LABEL, WHITE, ramp(t, 2.0, 2.3))
    q = ramp(t, 3.0, 3.3)
    if q > 0:
        shadow_text(d, (W / 2, 1180), 'AND IT LEFT A TRAIL', F_MED, WHITE, q)
    top_label(img, 'THE SAILING STONES')
    return img

CAPS3 = [(0, 5.0, 'Some weigh up to 320 kilograms, and still leave trails.',
          ['320', 'kilograms,', 'trails.'])]


# ---------- S4: top-down trails, side by side ----------
TRAILS = [(160, 1180, 0.0), (330, 1220, 0.15), (520, 1190, 0.3), (700, 1230, 0.1), (880, 1200, 0.25)]


def s4(t):
    img = Image.new('RGB', (W, H), BG)
    img.paste(mud_tex(), (0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1230, W, H], fill=BG)
    for i, (x0, y0, dl) in enumerate(TRAILS):
        k = ease(ramp(t, 0.2 + dl, 4.2 + dl))
        pts = []
        for j in range(int(60 * k) + 1):
            u = j / 60
            px = x0 + 160 * u + 40 * math.sin(u * 3.2 + i)
            py = y0 - 600 * u
            pts.append((px, py))
        if len(pts) > 1:
            d.line(pts, fill=(140, 116, 84, 255), width=30)
            d.line(pts, fill=(175, 150, 112, 255), width=18)
        hx, hy = pts[-1]
        rock(d, hx, hy - 10, 34, rot=i)
    shadow_text(d, (W / 2, 300), 'HUNDREDS OF METRES', fit_font(d, 'HUNDREDS OF METRES', 940, 110), WHITE, ramp(t, 0.1, 0.4))
    shadow_text(d, (W / 2, 410), 'OFTEN SIDE BY SIDE', F_MED, AMBER, ramp(t, 1.8, 2.1))
    top_label(img, 'SEEN FROM ABOVE · ILLUSTRATION')
    return img

CAPS4 = [(0, 4.5, 'The tracks run for hundreds of metres, often side by side.',
          ['hundreds', 'metres,', 'side', 'by'])]


# ---------- S5: the old suspects ----------
SUSPECTS = [('HURRICANE WINDS', 0.9), ('DUST DEVILS', 1.7), ('SLIPPERY ALGAE', 2.5)]


def s5(t):
    img = Image.new('RGB', (W, H), BG)
    arr = to_arr(img); glow(arr, 540, 760, 420, (60, 90, 150), 0.35); img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 300), 'THE SUSPECTS', fit_font(d, 'THE SUSPECTS', 920, 140), WHITE, ramp(t, 0.05, 0.3))
    shadow_text(d, (W / 2, 410), 'GUESSES SINCE THE 1940s', F_LABEL, AMBER, ramp(t, 0.3, 0.6))
    for i, (s_, t0) in enumerate(SUSPECTS[:3]):
        q = ramp(t, t0, t0 + 0.3)
        if q <= 0:
            continue
        y = 610 + i * 160
        d.rounded_rectangle([150, y - 60, 930, y + 60], radius=26, fill=(0, 0, 0, int(170 * q)), outline=CYAN + (int(255 * q),), width=4)
        shadow_text(d, (W / 2 + (1 - ease(q)) * 220, y), s_, F_MED, WHITE, q)
        x = ramp(t, t0 + 0.9, t0 + 1.2)
        if x > 0:
            d.line([180, y, 180 + 720 * ease(x), y], fill=RED + (255,), width=10)
    q = ramp(t, 4.0, 4.3)
    if q > 0:
        shadow_text(d, (W / 2, 1140), 'NO ONE SAW IT HAPPEN', F_MED, RED, q)
    top_label(img, 'A DECADES-OLD MYSTERY')
    return img

CAPS5 = [(0, 5.0, 'For decades, people blamed hurricane winds, dust devils, even algae.',
          ['decades,', 'hurricane', 'dust', 'devils,', 'algae.'])]


# ---------- S6: the GPS experiment ----------
def s6(t):
    img, d = playa_scene(t)
    rx, ry = 540, 1000
    rock(d, rx, ry, 130)
    # GPS unit on the rock
    d.rounded_rectangle([rx - 40, ry - 80, rx + 40, ry - 30], radius=10, fill=(30, 34, 40, 255), outline=CYAN + (255,), width=3)
    d.line([rx + 25, ry - 80, rx + 25, ry - 140], fill=CYAN + (255,), width=5)
    for i in range(3):
        ph = (t * 0.9 + i / 3) % 1.0
        r = 30 + ph * 220
        d.arc([rx + 25 - r, ry - 140 - r, rx + 25 + r, ry - 140 + r], 220, 320, fill=CYAN + (int(220 * (1 - ph)),), width=5)
    n = int(lerp(0, 15, ease(ramp(t, 0.6, 3.2))))
    box(d, 230, 480)
    shadow_text(d, (W / 2, 315), '2011', fit_font(d, '2011', 900, 150), AMBER)
    shadow_text(d, (W / 2, 430), f'{n} GPS ROCKS', F_MED, WHITE, ramp(t, 0.4, 0.7))
    for i in range(15):
        if i < n:
            x = 190 + (i % 15) * 50
            d.ellipse([x - 12, 1170, x + 12, 1194], fill=CYAN + (255,))
    top_label(img, 'THE EXPERIMENT')
    return img

CAPS6 = [(0, 5.0, 'In 2011, scientists set out fifteen GPS rocks, and waited.',
          ['2011,', 'fifteen', 'GPS', 'waited.'])]


# ---------- S7: winter, a pond (real photo band at night) ----------
def s7(t):
    img = photo(P_NIGHT, t, 5.0, zoom=(1.0, 1.1), pan=(0.70, 0.62, 0.72, 0.7), top=480, bottom=1180, dim=0.9, fade=140)
    d = ImageDraw.Draw(img, 'RGBA')
    shadow_text(d, (W / 2, 290), 'WINTER 2013', fit_font(d, 'WINTER 2013', 920, 150), WHITE, ramp(t, 0.05, 0.35))
    shadow_text(d, (W / 2, 400), 'A SHALLOW POND FORMS', F_MED, CYAN, ramp(t, 0.7, 1.0))
    q = ramp(t, 2.4, 2.6)
    if q > 0:
        sc = 1 + 0.3 * (1 - ease(ramp(t, 2.4, 2.75)))
        d.rounded_rectangle([170, 1040, 910, 1170], radius=26, fill=(0, 0, 0, int(170 * q)), outline=ICE + (int(255 * q),), width=5)
        shadow_text(d, (W / 2, 1105), 'IT FREEZES AT NIGHT', fit_font(d, 'IT FREEZES AT NIGHT', 680, int(64 * sc)), ICE, q)
    top_label(img, 'REAL PHOTO · RACETRACK PLAYA AT NIGHT')
    return img

CAPS7 = [(0, 5.0, 'In winter 2013, a shallow pond formed, and froze at night.',
          ['2013,', 'shallow', 'pond', 'froze'])]


# ---------- S8: ice cross-section, the sun breaks it ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    arr = to_arr(img)
    sun = ease(ramp(t, 0.0, 2.0))
    glow(arr, 880, lerp(700, 470, sun), 160, (255, 200, 110), 0.9 * sun)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    yw, ym = 860, 1010
    d.rectangle([0, ym, W, 1240], fill=MUD_D)
    d.rectangle([0, yw, W, ym], fill=(40, 90, 140, 255))
    rock(d, 300, ym - 30, 85)
    crack = ramp(t, 1.3, 1.8)
    drift = 260 * ease(ramp(t, 2.2, 4.5))
    panels = [(-60, 260), (270, 560), (590, 900), (930, 1200)]
    for i, (a, b) in enumerate(panels):
        gap = 18 * crack
        off = drift if i > 0 else drift * 0.9
        x0, x1 = a + gap + off * (0.6 + 0.15 * i), b - gap + off * (0.6 + 0.15 * i)
        if crack == 0:
            x0, x1 = a, b
        d.rectangle([x0, yw - 14, x1, yw + 4], fill=ICE + (230,))
    if crack == 0:
        d.rectangle([0, yw - 14, W, yw + 4], fill=ICE + (230,))
    # wind arrows
    wa = ramp(t, 2.2, 2.5)
    if wa > 0:
        for i, y in enumerate((690, 760)):
            xo = (t * 220 + i * 140) % 300
            d.line([80 + xo, y, 380 + xo, y], fill=WHITE + (int(220 * wa),), width=7)
            d.polygon([(380 + xo, y - 16), (410 + xo, y), (380 + xo, y + 16)], fill=WHITE + (int(220 * wa),))
        shadow_text(d, (720, 725), 'LIGHT WIND', F_LABEL, WHITE, wa)
    # thickness label
    shadow_text(d, (W / 2, 290), 'ICE: 3–6 mm THIN', fit_font(d, 'ICE: 3–6 mm THIN', 920, 130), ICE, ramp(t, 0.05, 0.35))
    shadow_text(d, (W / 2, 400), 'LIKE A WINDOWPANE', F_MED, WHITE, ramp(t, 0.6, 0.9))
    q = ramp(t, 1.3, 1.6)
    box(d, 1095, 1205, q, x0=150, x1=930)
    shadow_text(d, (W / 2, 1150), 'SUN CRACKS IT INTO PANELS', F_LABEL, AMBER, q)
    d.text((80, yw + 70), 'WATER', font=F_SMALL, fill=CYAN + (255,), anchor='lm')
    d.text((80, ym + 50), 'MUD', font=F_SMALL, fill=(230, 210, 170, 255), anchor='lm')
    top_label(img, 'CROSS-SECTION · NOT TO SCALE')
    return img

CAPS8 = [(0, 4.5, 'Sunny days broke the thin ice into floating panels.',
          ['Sunny', 'thin', 'ice', 'panels.'])]


# ---------- S9: ice panels push the rocks (top-down) ----------
ROCKS9 = [(250, 1000), (520, 1080), (800, 980), (380, 820), (700, 800)]


def s9(t):
    img = Image.new('RGB', (W, H), BG)
    base = mud_tex(seed=8).copy()
    arr = np.asarray(base, np.float32) * 0.75 + np.array((40, 80, 120), np.float32) * 0.25
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1240, W, H], fill=BG)
    k = ease(ramp(t, 0.3, 8.6))
    shift = 330 * k
    # rocks and trails (trails stay behind as rocks move up)
    for i, (x, y) in enumerate(ROCKS9):
        yy = y - shift
        d.line([x, y + 20, x, yy + 20], fill=(150, 126, 92, 255), width=26)
        rock(d, x, yy, 36, rot=i * 0.7)
    # drifting ice sheet (translucent panels) pushing from below
    for j in range(6):
        for i in range(4):
            x0 = -40 + i * 290 + (j % 2) * 120
            y0 = 1150 + j * 120 - shift - 60
            pts = [(x0, y0), (x0 + 260, y0 + 10), (x0 + 250, y0 + 110), (x0 + 10, y0 + 100)]
            d.polygon(pts, fill=ICE + (70,), outline=ICE + (200,))
    d.rectangle([0, 1240, W, H], fill=BG)
    # wind arrows
    for i in range(3):
        y = (1200 - ((t * 160 + i * 230) % 700))
        d.line([150 + i * 300, y + 120, 150 + i * 300, y], fill=WHITE + (170,), width=6)
        d.polygon([(135 + i * 300, y), (150 + i * 300, y - 26), (165 + i * 300, y)], fill=WHITE + (170,))
    if t < 4.5:
        box(d, 220, 470)
        shadow_text(d, (W / 2, 300), 'WIND PUSHES ICE', fit_font(d, 'WIND PUSHES ICE', 920, 120), WHITE, ramp(t, 0.05, 0.3))
        shadow_text(d, (W / 2, 410), 'ICE PUSHES ROCKS', F_MED, ICE, ramp(t, 1.2, 1.5))
    else:
        a = ramp(t, 4.5, 4.7)
        box(d, 220, 520, a)
        shadow_text(d, (W / 2, 300), 'DEC 20, 2013', fit_font(d, 'DEC 20, 2013', 920, 120), AMBER, a)
        n = int(lerp(0, 60, ease(ramp(t, 4.7, 6.0))))
        shadow_text(d, (W / 2, 405), f'{n}+ ROCKS MOVED', F_MED, WHITE, a)
        shadow_text(d, (W / 2, 480), '2–5 METRES A MINUTE', F_LABEL, CYAN, ramp(t, 6.0, 6.3))
    top_label(img, 'CAUGHT IN THE ACT · ILLUSTRATION')
    return img

CAPS9 = [(0, 4.5, 'A light breeze pushed the ice. The ice pushed the rocks.',
          ['breeze', 'ice.', 'pushed', 'rocks.']),
         (4.5, 9.0, 'On December 20, 2013, over sixty rocks moved.',
          ['December', '20,', '2013,', 'sixty'])]


# ---------- S10: loop back to the rock ----------
def s10(t):
    img = photo(P_PLAYA, t, 5.0, zoom=(1.25, 1.08), pan=(0.5, 0.55, 0.48, 0.62), dim=0.78)
    d = ImageDraw.Draw(img, 'RGBA')
    a2 = ramp(t, 0.05, 0.3)
    box(d, 270, 620, a2)
    shadow_text(d, (W / 2, 380), 'MOVED ALONE?', fit_font(d, 'MOVED ALONE?', 920, 150), WHITE, a2)
    a3 = ramp(t, 1.4, 1.55)
    sc = 1 + 0.25 * (1 - ease(ramp(t, 1.4, 1.65)))
    shadow_text(d, (W / 2, 525), 'ICE + WIND', fit_font(d, 'ICE + WIND', 900, int(120 * sc)), ICE, a3)
    q = ramp(t, 2.6, 2.9)
    if q > 0:
        d.rounded_rectangle([150, 1110, 930, 1220], radius=26, fill=(0, 0, 0, int(170 * q)))
        shadow_text(d, (W / 2, 1165), 'STILL FOR YEARS · MOVING FOR MINUTES', F_SMALL, AMBER, q)
    top_label(img, 'REAL PHOTO · RACETRACK PLAYA')
    return img

CAPS10 = [(0, 5.0, 'So, rocks that move by themselves? No: ice and wind.',
           ['themselves?', 'ice', 'wind.'])]


SCENES = [
    ('s01', s1, 4.5, CAPS1),
    ('s02', s2, 4.5, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 4.5, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 5.0, CAPS6),
    ('s07', s7, 5.0, CAPS7),
    ('s08', s8, 4.5, CAPS8),
    ('s09', s9, 9.0, CAPS9),
    ('s10', s10, 5.0, CAPS10),
]

SPOKEN = {
    'This is Racetrack Playa, a dry lake in Death Valley.':
        'This is Racetrack Plah-yah, a dry lake in Death Valley.',
    'Some weigh up to 320 kilograms, and still leave trails.':
        'Some weigh up to three hundred and twenty kilograms, and still leave trails.',
    'In 2011, scientists set out fifteen GPS rocks, and waited.':
        'In twenty eleven, scientists set out fifteen G.P.S. rocks, and waited.',
    'In winter 2013, a shallow pond formed, and froze at night.':
        'In winter twenty thirteen, a shallow pond formed, and froze at night.',
    'On December 20, 2013, over sixty rocks moved.':
        'On December twentieth, twenty thirteen, over sixty rocks moved.',
}
OUTRO = 'Ice, or wind? Tell me below, and follow for a new mystery every day.'


def SFX(tr, G):
    tr.wind([(0, 0.55), (G('s02', 0), 0.35), (G('s03', 0), 0.5), (G('s04', 0), 0.45), (G('s05', 0), 0.3),
             (G('s06', 0), 0.45), (G('s07', 0), 0.6), (G('s08', 0), 0.5), (G('s09', 0), 0.6), (G('s10', 0), 0.5),
             (G('s10', 4.6), 0.35), (G('s10', 5.0), 0.0)])
    tr.boom(G('s01', 0.0), 0.35, 2.5)
    tr.rumble(G('s01', 0.0), G('s01', 4.5), 0.2)
    tr.boom(G('s01', 2.3), 0.3, 2.0)
    tr.whoosh(G('s02', 0.0), G('s02', 3.2), 0.15, 200, 1500)
    tr.rumble(G('s03', 1.6), G('s03', 4.5), 0.25)
    tr.rumble(G('s04', 0.2), G('s04', 4.5), 0.15)
    for t0 in (1.8, 2.6, 3.4):
        tr.snaps(G('s05', t0), G('s05', t0 + 0.1), 2, 0.22)
    tr.whoosh(G('s06', 0.0), G('s06', 1.5), 0.1, 400, 1800)
    tr.gurgle(G('s07', 0.2), G('s07', 4.8), 0.12)
    tr.snaps(G('s07', 2.4), G('s07', 3.4), 12, 0.12)
    tr.snaps(G('s08', 1.3), G('s08', 2.0), 30, 0.2)
    tr.gurgle(G('s08', 2.2), G('s08', 4.5), 0.1)
    tr.snaps(G('s09', 0.5), G('s09', 8.6), 40, 0.08)
    tr.rumble(G('s09', 0.3), G('s09', 8.6), 0.15)
    tr.boom(G('s10', 1.4), 0.25, 2.0)
