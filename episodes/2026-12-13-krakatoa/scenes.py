"""Episode: Krakatoa, 1883. The loudest sound in recorded history, heard about 4,800 km away.
Visuals: the 1888 Royal Society lithograph of the eruption (public domain), maps of the Sunda Strait and the Indian Ocean,
a globe showing the area where the bang was heard, a drawn ship at sea, a decibel gauge, a pressure-wave diagram,
a globe with the pressure wave circling Earth, a simplified island-collapse diagram, and a Landsat 8 photo of
Anak Krakatau erupting on 5 Sept 2026 (NASA/USGS, public domain). See photos/2026-12-13-krakatoa/credits.json.
No people, animals or birds."""
import math, os, numpy as np
from PIL import Image, ImageDraw
from lib import *

RED = (255, 90, 70)
LAVA = (255, 110, 50)
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'photos', '2026-12-13-krakatoa')
PHOTO_LITHO = os.path.join(PH, 'krakatoa-lithograph-1888.jpg')
PHOTO_SAT = os.path.join(PH, 'anak-krakatau-landsat-2026.jpg')

KRAK = (105.42, -6.10)
BATAVIA = (106.82, -6.13)
RODRIGUES = (63.42, -19.72)
SRI_LANKA = (80.7, 7.8)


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


def photo_xy(path, t, dur, zoom, pan, u, v, top=0, bottom=1300):
    """Screen position of photo point (u, v) (0..1) for the same arguments as photo()."""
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
    return (u * sw - x0) * s, (v * sh - y0) * s + top


def rings(d, x, y, t, n=3, period=1.2, rmax=700, col=AMBER, width=5, a=1.0):
    """Expanding shock rings from (x, y). Phases offset so the first frame already shows rings."""
    for i in range(n):
        q = ((t / period) + i / n) % 1.0
        r = 30 + q * rmax
        al = int(220 * a * (1 - q) ** 1.2)
        if al > 2:
            d.ellipse([x - r, y - r, x + r, y + r], outline=col + (al,), width=width)


def label_box(d, y0, y1, a=150):
    d.rounded_rectangle([70, y0, W - 70, y1], radius=30, fill=(0, 0, 0, a))


# ---------- globe (orthographic) ----------
_MASK = {}


def land_mask():
    if 'm' not in _MASK:
        mw, mh = 4096, 2048
        m = Image.new('L', (mw, mh), 0)
        d = ImageDraw.Draw(m)
        for key, v in (('land', 255), ('lakes', 0)):
            for p in GEO['l'][key]:
                xs = (p[:, 0] + 180) / 360 * mw
                ys = (90 - p[:, 1]) / 180 * mh
                pts = list(zip(xs.tolist(), ys.tolist()))
                if len(pts) > 2:
                    d.polygon(pts, fill=v)
        _MASK['m'] = np.asarray(m) > 127
    return _MASK['m']


def ang_dist(lon, lat, lon1, lat1):
    """Angular distance in degrees (arrays in radians for lon/lat, point in degrees)."""
    la1, lo1 = math.radians(lat1), math.radians(lon1)
    c = np.sin(lat) * math.sin(la1) + np.cos(lat) * math.cos(la1) * np.cos(lon - lo1)
    return np.degrees(np.arccos(np.clip(c, -1, 1)))


def globe(img, cx, cy, R, lon0, lat0, cap=None, ring=None):
    """Draw an orthographic globe. cap = (lon, lat, radius_deg, alpha); ring = (lon, lat, radius_deg, width_deg, alpha)."""
    mask = land_mask()
    mh, mw = mask.shape
    arr = to_arr(img)
    y0, y1 = int(cy - R), int(cy + R)
    x0, x1 = int(cx - R), int(cx + R)
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    X, Y = (xs - cx) / R, (cy - ys) / R
    rho = np.hypot(X, Y)
    inside = rho <= 1.0
    c = np.arcsin(np.clip(rho, 0, 1))
    sc, cc = np.sin(c), np.cos(c)
    p0, l0 = math.radians(lat0), math.radians(lon0)
    rs = np.where(rho > 1e-6, rho, 1e-6)
    lat = np.arcsin(np.clip(cc * math.sin(p0) + Y * sc * math.cos(p0) / rs, -1, 1))
    lon = l0 + np.arctan2(X * sc, rs * cc * math.cos(p0) - Y * sc * math.sin(p0))
    mx = (((np.degrees(lon) + 180) % 360) / 360 * mw).astype(int).clip(0, mw - 1)
    my = ((90 - np.degrees(lat)) / 180 * mh).astype(int).clip(0, mh - 1)
    land = mask[my, mx]
    col = np.where(land[..., None], np.array((58, 74, 98), np.float32), np.array((16, 32, 58), np.float32))
    if cap is not None:
        dd = ang_dist(lon, lat, cap[0], cap[1])
        a = (dd < cap[2]).astype(np.float32)[..., None] * cap[3]
        col = col * (1 - a) + np.array(AMBER, np.float32) * a
    if ring is not None:
        dd = ang_dist(lon, lat, ring[0], ring[1])
        a = np.clip(1 - np.abs(dd - ring[2]) / ring[3], 0, 1)[..., None] * ring[4]
        col = col + np.array((255, 190, 110), np.float32) * a
    col = col * (0.45 + 0.55 * cc)[..., None]
    reg = arr[y0:y1, x0:x1]
    reg[inside] = col[inside]
    arr[y0:y1, x0:x1] = reg
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([cx - R - 3, cy - R - 3, cx + R + 3, cy + R + 3], outline=CYAN + (90,), width=4)
    return img


def globe_xy(cx, cy, R, lon0, lat0, lon, lat):
    p0, l0 = math.radians(lat0), math.radians(lon0)
    p, l = math.radians(lat), math.radians(lon)
    cosc = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0)
    x = R * math.cos(p) * math.sin(l - l0)
    y = R * (math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0))
    return cx + x, cy - y, cosc > 0


# ---------- the sea and a ship ----------
def sea(d, y0, t, col=(14, 26, 44)):
    d.rectangle([0, y0, W, 1300], fill=col)
    for i in range(14):
        y = y0 + 12 + i * i * 2.6
        if y > 1180:
            break
        for k in range(0, W, 90):
            x = k + 40 * math.sin(t * 1.3 + i * 1.7 + k * 0.05)
            d.line([(x, y), (x + 50, y)], fill=(40, 62, 92), width=2)


def ship(d, x, y, s=1.0, tilt=0.0):
    """Simple steamship silhouette (hull, funnel, two masts). No people."""
    c, sn = math.cos(tilt), math.sin(tilt)
    def P(px, py):
        return (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    hull = [P(-260, -40), P(270, -40), P(220, 20), P(-230, 20)]
    d.polygon(hull, fill=(20, 24, 32))
    d.polygon([P(-150, -40), P(120, -40), P(110, -75), P(-140, -75)], fill=(34, 40, 52))
    d.polygon([P(-20, -75), P(25, -75), P(22, -150), P(-17, -150)], fill=(28, 32, 42))
    d.rectangle([P(-17, -150)[0], P(-17, -150)[1], P(22, -140)[0], P(22, -140)[1]], fill=(170, 60, 40))
    for mx in (-170, 170):
        d.line([P(mx, -40), P(mx, -260)], fill=(28, 32, 42), width=int(6 * s))
        d.line([P(mx - 70, -200), P(mx + 70, -200)], fill=(28, 32, 42), width=int(4 * s))
        d.line([P(mx, -260), P(mx - 120 if mx < 0 else mx + 110, -40)], fill=(40, 46, 58), width=2)


# ---------- S1: hook ----------
L_ZOOM, L_PAN = (1.0, 1.12), (0.5, 0.55, 0.45, 0.6)


def s1(t):
    img = photo(PHOTO_LITHO, t, 5.0, zoom=L_ZOOM, pan=L_PAN, dim=0.8)
    vx, vy = photo_xy(PHOTO_LITHO, t, 5.0, L_ZOOM, L_PAN, 0.40, 0.775)
    arr = to_arr(img)
    glow(arr, vx, vy, 90, LAVA, 0.6 + 0.4 * math.sin(t * 6))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    rings(d, vx, vy, t, n=3, period=1.3, rmax=900, width=6)
    label_box(d, 380, 790, 165)
    shadow_text(d, (W / 2, 470), 'HEARD', font('InterDisplay-Black.otf', 120), AMBER)
    f = fit_font(d, '4,800 KM AWAY', 900, 170)
    shadow_text(d, (W / 2, 615), '4,800 KM AWAY', f, WHITE)
    shadow_text(d, (W / 2, 735), 'KRAKATOA · 1883', F_MED, AMBER)
    top_label(img, 'UNEXPLAINED FILES #19')
    return img

CAPS1 = [(0, 5.0, 'This volcano was heard 4,800 kilometres away.', ['volcano', '4,800', 'kilometres'])]


# ---------- S2: Sunda Strait map, the explosion ----------
def s2(t):
    k = ease(ramp(t, 0.0, 4.5))
    cam = Cam(lerp(106.0, 105.55, k), lerp(-6.0, -6.15, k), lerp(230, 420, k), cy=840)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    jx, jy = cam.xy(106.3, -6.55)
    sx, sy = cam.xy(105.3, -5.5)
    d.text((float(jx), float(jy)), 'JAVA', font=F_LABEL, fill=GREY, anchor='mm')
    d.text((float(sx), float(sy)), 'SUMATRA', font=F_LABEL, fill=GREY, anchor='mm')
    kx, ky = (float(v) for v in cam.xy(*KRAK))
    boom = ramp(t, 2.2, 2.4)
    arr = to_arr(img)
    glow(arr, kx, ky, 26 + 90 * boom, LAVA, 1.0 + 1.0 * boom * (1 - ramp(t, 2.4, 4.5)))
    glow(arr, kx, ky, 10, (255, 240, 210), 1.6)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    if t > 2.2:
        rings(d, kx, ky, t - 2.2, n=3, period=1.0, rmax=800, width=6)
    shadow_text(d, (kx, ky + 150 * boom + 60 * (1 - boom)), 'KRAKATOA', F_LABEL, WHITE)
    if t < 2.2:
        shadow_text(d, (W / 2, 330), '27 AUG 1883', pop_font(t, 0.0, 130), WHITE)
        shadow_text(d, (W / 2, 440), 'SUNDA STRAIT · DUTCH EAST INDIES', F_LABEL, AMBER)
    else:
        shadow_text(d, (W / 2, 330), '10:02 AM', pop_font(t, 2.2, 150), WHITE)
        shadow_text(d, (W / 2, 440), 'THE ISLAND BLOWS APART', F_LABEL, AMBER)
    top_label(img, 'TODAY: INDONESIA')
    return img

CAPS2 = [(0, 4.5, 'August 1883: Krakatoa blew itself apart.', ['August', 'Krakatoa', 'apart.'])]


# ---------- S3: Indian Ocean, heard on Rodrigues ----------
def km_px(cam, km):
    return km / 111.2 * cam.s


def s3(t):
    cam = Cam(86.0, -12.0, 15.0, cy=780)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1180, W, H], fill=BG)
    kx, ky = (float(v) for v in cam.xy(*KRAK))
    rx, ry = (float(v) for v in cam.xy(*RODRIGUES))
    reach = ease(ramp(t, 0.0, 2.6))
    km = 4800 * reach
    r = km_px(cam, km)
    d.ellipse([kx - r, ky - r, kx + r, ky + r], outline=AMBER + (230,), width=6)
    d.ellipse([kx - r, ky - r, kx + r, ky + r], fill=AMBER + (28,))
    arr = to_arr(img)
    glow(arr, kx, ky, 18, LAVA, 1.6)
    hit = ramp(t, 2.6, 2.8)
    if hit > 0:
        pulse = 0.6 + 0.4 * math.sin((t - 2.6) * 12)
        glow(arr, rx, ry, 30, (255, 240, 210), 1.6 * hit * pulse)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((kx + 20, ky - 40), 'KRAKATOA', font=F_SMALL, fill=WHITE, anchor='lm')
    d.ellipse([rx - 8, ry - 8, rx + 8, ry + 8], fill=WHITE)
    d.text((rx + 4, ry + 46), 'RODRIGUES ISLAND', font=F_SMALL, fill=WHITE, anchor='mm')
    ax, ay = (float(v) for v in cam.xy(118.0, -26.0))
    d.text((1050, ay), 'AUSTRALIA', font=F_LABEL, fill=GREY, anchor='rm')
    lx, ly = (float(v) for v in cam.xy(*SRI_LANKA))
    d.ellipse([lx - 7, ly - 7, lx + 7, ly + 7], fill=WHITE + (int(255 * ramp(t, 1.0, 1.3)),))
    d.text((lx, ly + 40), 'SRI LANKA', font=F_SMALL, fill=WHITE + (int(255 * ramp(t, 1.0, 1.3)),), anchor='mm')
    d.text((W / 2, 1110), 'INDIAN OCEAN', font=F_SMALL, fill=GREY, anchor='mm')
    if t < 2.6:
        shadow_text(d, (W / 2, 330), f'{int(round(km / 10) * 10):,} KM', pop_font(t, 0.0, 140, 0.2), WHITE)
        shadow_text(d, (W / 2, 440), 'THE SOUND TRAVELS', F_LABEL, AMBER)
    else:
        shadow_text(d, (W / 2, 330), '"HEAVY GUNS"', pop_font(t, 2.6, 130), WHITE)
        shadow_text(d, (W / 2, 440), 'WHAT LISTENERS ON RODRIGUES REPORTED', F_LABEL, AMBER)
    top_label(img, '4,800 KM AWAY')
    return img

CAPS3 = [(0, 4.5, 'On Rodrigues Island, it sounded like distant heavy guns.', ['Rodrigues', 'distant', 'heavy', 'guns.'])]


# ---------- S4: a thirteenth of the planet ----------
CAP_DEG = math.degrees(math.acos(11 / 13))  # a spherical cap covering 1/13 of Earth's surface


def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.5, ymax=1180)
    lon0 = 96 + 6 * t
    k = ease(ramp(t, 0.2, 2.0))
    img = globe(img, 540, 790, 350, lon0, -4, cap=(KRAK[0], KRAK[1], CAP_DEG * k, 0.5))
    d = ImageDraw.Draw(img, 'RGBA')
    x, y, vis = globe_xy(540, 790, 350, lon0, -4, *KRAK)
    if vis:
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=WHITE)
    shadow_text(d, (W / 2, 290), '1/13 OF EARTH', pop_font(t, 0.0, 120, 0.25), WHITE)
    shadow_text(d, (W / 2, 385), 'THE AREA THAT HEARD IT (ILLUSTRATIVE)', F_SMALL, AMBER, ramp(t, 1.2, 1.5))
    top_label(img, 'HOW FAR IT REACHED')
    return img

CAPS4 = [(0, 3.5, 'It was heard across a thirteenth of the planet.', ['thirteenth', 'planet.'])]


# ---------- S5: the ship 64 km away ----------
def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    hz = 900
    # ashy dusk sky, brighter near the horizon so the ship reads as a silhouette
    for i in range(0, hz - 220, 6):
        k = (i / (hz - 220)) ** 1.6
        d.rectangle([0, 220 + i, W, 226 + i], fill=(int(lerp(18, 120, k)), int(lerp(16, 66, k)), int(lerp(22, 44, k))))
    arr = to_arr(img)
    glow(arr, 170, hz - 10, 70, LAVA, 1.2 + 0.3 * math.sin(t * 7))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    # dark ash column rising from the distant volcano
    for j in range(9):
        r = 40 + j * 22
        x = 170 + j * 14 + 6 * math.sin(t + j)
        y = hz - 50 - j * 62
        g = 34 + (j % 3) * 8
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=(g, g - 4, g - 2, 170))
    d.polygon([(70, hz), (170, hz - 34), (270, hz)], fill=(14, 12, 16))
    sea(d, hz, t, col=(22, 30, 46))
    hit = ramp(t, 2.3, 2.5)
    shake = 10 * hit * (1 - ramp(t, 2.5, 4.0)) * math.sin(t * 50)
    if t > 1.0:
        q = ease(ramp(t, 1.0, 2.4))
        r = lerp(20, 900, q)
        d.ellipse([170 - r, hz - r, 170 + r, hz + r], outline=(255, 220, 180, int(220 * (1 - ramp(t, 2.4, 2.9)))), width=8)
    ship(d, 660 + shake, 930, 1.05, tilt=0.02 * math.sin(t * 1.5) + 0.03 * hit * math.sin(t * 20) * (1 - ramp(t, 2.5, 4.0)))
    if t < 2.3:
        shadow_text(d, (W / 2, 330), '64 KM AWAY', pop_font(t, 0.0, 130), WHITE)
        shadow_text(d, (W / 2, 440), "THE SHIP NORHAM CASTLE", F_LABEL, AMBER)
    else:
        f = fit_font(d, 'EARDRUMS SHATTERED', 960, 130)
        shadow_text(d, (W / 2, 330), 'EARDRUMS SHATTERED', f, WHITE)
        shadow_text(d, (W / 2, 440), "OVER HALF THE CREW · CAPTAIN'S LOG", F_LABEL, AMBER)
    top_label(img, 'AT SEA')
    return img

CAPS5 = [(0, 5.0, "64 kilometres away, over half a ship's crew had shattered eardrums.", ['64', 'shattered', 'eardrums.'])]


# ---------- S6: 172 decibels at Batavia ----------
def s6(t):
    cam = Cam(106.2, -6.35, 270, cy=760)
    img = Image.new('RGB', (W, H), BG)
    draw_map(img, cam)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 1180, W, H], fill=BG)
    kx, ky = (float(v) for v in cam.xy(*KRAK))
    bx, by = (float(v) for v in cam.xy(*BATAVIA))
    k = ease(ramp(t, 0.0, 1.4))
    d.line([(kx, ky), (lerp(kx, bx, k), lerp(ky, by, k))], fill=CYAN + (220,), width=5)
    if k >= 1:
        d.text(((kx + bx) / 2, (ky + by) / 2 - 40), '160 KM', font=F_LABEL, fill=CYAN, anchor='mm')
    arr = to_arr(img)
    glow(arr, kx, ky, 22, LAVA, 1.5)
    glow(arr, bx, by, 16, (200, 230, 255), 1.2 * ramp(t, 1.2, 1.5))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    d.text((kx, ky + 50), 'KRAKATOA', font=F_SMALL, fill=WHITE, anchor='mm')
    d.text((bx, by + 50), 'BATAVIA GASWORKS', font=F_SMALL, fill=WHITE, anchor='mm')
    # gauge bar
    v = lerp(0, 172, ease(ramp(t, 1.4, 3.2)))
    x0, x1, y = 120, 960, 1080
    d.rounded_rectangle([x0, y - 22, x1, y + 22], radius=22, fill=(20, 28, 44), outline=(70, 86, 116), width=3)
    d.rounded_rectangle([x0, y - 22, x0 + (x1 - x0) * v / 200, y + 22], radius=22, fill=AMBER)
    d.text((x0, y - 44), '0 dB', font=F_SMALL, fill=GREY, anchor='ls')
    d.text((x1, y - 44), '200 dB', font=F_SMALL, fill=GREY, anchor='rs')
    shadow_text(d, (W / 2, 330), f'{int(v)} dB' if t < 3.2 else '172+ dB', pop_font(t, 3.2, 150, 0.25), WHITE)
    shadow_text(d, (W / 2, 440), 'ESTIMATED FROM A PRESSURE GAUGE', F_LABEL, AMBER)
    top_label(img, 'HOW LOUD?')
    return img

CAPS6 = [(0, 4.5, '160 kilometres away: still over 172 decibels.', ['160', '172', 'decibels.'])]


# ---------- S7: the limit of sound ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    top, bot = 560, 1100
    mid = (top + bot) / 2
    d.line([(90, mid), (990, mid)], fill=(70, 86, 116), width=2)
    d.line([(90, bot), (990, bot)], fill=RED + (200,), width=3)
    d.text((95, mid - 14), 'NORMAL AIR PRESSURE', font=F_SMALL, fill=GREY, anchor='ls')
    d.text((95, bot - 14), 'ZERO PRESSURE (VACUUM)', font=F_SMALL, fill=RED, anchor='ls')
    amp = lerp(60, (bot - mid), ease(ramp(t, 0.0, 2.4)))
    shock = t > 2.4
    pts = []
    for i in range(0, 901, 6):
        x = 90 + i
        ph = i / 900 * 2 * math.pi * 3 - t * 5
        s = math.sin(ph)
        if shock:
            fr = (ph / (2 * math.pi)) % 1.0
            s = 1 - 2 * fr  # sawtooth: a sudden jump, then a slow fall
        pts.append((x, mid - amp * s))
    d.line(pts, fill=AMBER if not shock else (255, 230, 200), width=6)
    if not shock:
        db = int(lerp(120, 194, ease(ramp(t, 0.0, 2.4))))
        shadow_text(d, (W / 2, 330), f'{db} dB', pop_font(t, 0.0, 150, 0.2), WHITE)
        shadow_text(d, (W / 2, 440), 'THE DIPS CANNOT GO BELOW ZERO', F_LABEL, AMBER)
    else:
        shadow_text(d, (W / 2, 330), 'SHOCK WAVE', pop_font(t, 2.4, 140), WHITE)
        shadow_text(d, (W / 2, 440), 'PAST ~194 dB, SOUND BECOMES A PUSH OF AIR', F_SMALL, AMBER)
    top_label(img, 'THE LIMIT OF SOUND (SIMPLIFIED)')
    return img

CAPS7 = [(0, 4.5, 'Beyond 194 decibels, sound becomes a shock wave.', ['194', 'decibels,', 'shock', 'wave.'])]


# ---------- S8: the pressure wave circles Earth ----------
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    draw_stars(d, t, 0.4, ymax=1180)
    k = ramp(t, 0.0, 5.0)
    lon0 = 105 - 150 * ease(k)
    r = (t / 2.2) % 2.0
    r = 180 * (r if r <= 1 else 2 - r)
    img = globe(img, 540, 700, 300, lon0, 5, ring=(KRAK[0], KRAK[1], max(r, 2.0), 7.0, 2.2))
    d = ImageDraw.Draw(img, 'RGBA')
    # barograph trace: a spike each time the wave passes
    x0, x1, y = 110, 970, 1100
    d.rounded_rectangle([x0 - 20, y - 80, x1 + 20, y + 40], radius=16, fill=(12, 18, 30), outline=(60, 74, 100), width=2)
    n = int(lerp(0, 7, ramp(t, 0.3, 4.8)) + 0.999)
    pts = []
    for i in range(0, 861, 4):
        q = i / 860
        yy = y + 3 * math.sin(i * 0.3)
        for j in range(n):
            c = 0.07 + j * 0.135
            yy -= 55 * (0.85 ** j) * math.exp(-((q - c) / 0.012) ** 2)
        pts.append((x0 + i, yy))
    d.line(pts, fill=CYAN, width=3)
    d.text((x0, y - 95), 'BAROMETER RECORD (ILLUSTRATIVE)', font=F_SMALL, fill=GREY, anchor='ls')
    if t < 2.5:
        shadow_text(d, (W / 2, 290), 'AROUND THE WORLD', fit_font(d, 'AROUND THE WORLD', 960, 110), WHITE)
        shadow_text(d, (W / 2, 380), 'THE PRESSURE WAVE', F_LABEL, AMBER)
    else:
        shadow_text(d, (W / 2, 290), '3–4 TIMES', pop_font(t, 2.5, 130), WHITE)
        shadow_text(d, (W / 2, 380), 'EACH WAY · RECORDED FOR UP TO 5 DAYS', F_LABEL, AMBER)
    top_label(img, 'BAROMETERS WORLDWIDE')
    return img

CAPS8 = [(0, 5.0, 'Its pressure wave circled Earth three to four times each way.', ['circled', 'Earth', 'three', 'four'])]


# ---------- S9: the island collapses, the tsunamis ----------
_rng = np.random.default_rng(5)
ISL = [(math.cos(a) * (1 + 0.08 * n), math.sin(a) * (1 + 0.08 * n)) for a, n in zip(np.linspace(0, 2 * math.pi, 40, endpoint=False), _rng.uniform(-1, 1, 40))]


def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 220, W, 1180], fill=(12, 24, 42))
    if t < 2.8:
        cx, cy = 540, 840
        gone = ease(ramp(t, 0.6, 2.2))
        pts = [(cx + 130 * x, cy + 300 * y) for x, y in ISL]
        d.polygon(pts, fill=(52, 66, 88), outline=COAST)
        # northern two-thirds sink into the sea
        cut = cy + 300 - 600 * (2 / 3)
        d.rectangle([0, 220, W, cut], fill=(12, 24, 42, int(255 * gone)))
        d.line([(200, cut), (880, cut)], fill=RED + (int(220 * gone),), width=3)
        r = 200
        ccx, ccy = cx, cut - 110
        if gone > 0.5:
            a = ramp(gone, 0.5, 1.0)
            for k in range(0, 360, 12):
                a0 = math.radians(k)
                a1 = math.radians(k + 6)
                d.line([(ccx + r * math.cos(a0), ccy + r * 0.8 * math.sin(a0)), (ccx + r * math.cos(a1), ccy + r * 0.8 * math.sin(a1))],
                       fill=CYAN + (int(220 * a),), width=4)
            d.text((ccx, ccy), 'CALDERA ~6 KM WIDE', font=F_LABEL, fill=CYAN + (int(255 * a),), anchor='mm')
        d.text((cx, cy + 340), 'KRAKATOA (SIMPLIFIED)', font=F_SMALL, fill=GREY, anchor='mm')
        shadow_text(d, (W / 2, 330), '2/3 GONE', pop_font(t, 0.0, 150), WHITE)
        shadow_text(d, (W / 2, 440), 'COLLAPSED BENEATH THE SEA', F_LABEL, AMBER)
    else:
        tt = t - 2.8
        h = ease(ramp(tt, 0.0, 1.6))
        base = 1150
        top = base - 520 * h
        pts = [(0, base)]
        for i in range(0, W + 1, 20):
            pts.append((i, top + 26 * math.sin(i / 70 + tt * 4)))
        pts.append((W, base))
        d.polygon(pts, fill=(40, 90, 140, 230))
        # ruler
        for m in range(0, 31, 5):
            y = base - m / 30 * 520
            d.line([(960, y), (1010, y)], fill=WHITE, width=3)
            d.text((950, y), f'{m} m', font=F_SMALL, fill=WHITE, anchor='rm')
        d.line([(1010, base), (1010, base - 520)], fill=WHITE, width=3)
        shadow_text(d, (W / 2, 330), 'WAVES 30+ M', pop_font(tt, 0.0, 130), WHITE)
        shadow_text(d, (W / 2, 440), 'ABOUT 36,000 LIVES LOST', F_LABEL, AMBER, ramp(tt, 0.4, 0.8))
    top_label(img, 'THE COST')
    return img

CAPS9 = [(0, 5.5, 'Two-thirds of the island collapsed. Tsunamis killed about 36,000 people.', ['Two-thirds', 'collapsed.', 'Tsunamis', '36,000'])]


# ---------- S10: Anak Krakatau today, loop, end ----------
S_ZOOM, S_PAN = (1.0, 1.7), (0.55, 0.5, 0.57, 0.48)
T_LOOP, T_END = 5.4, 9.9


def s10(t):
    if t < T_LOOP:
        img = photo(PHOTO_SAT, t, T_LOOP, zoom=S_ZOOM, pan=S_PAN, dim=0.95)
        d = ImageDraw.Draw(img, 'RGBA')
        px, py = photo_xy(PHOTO_SAT, t, T_LOOP, S_ZOOM, S_PAN, 0.565, 0.475)
        rr = 70 + 6 * math.sin(t * 5)
        d.ellipse([px - rr, py - rr, px + rr, py + rr], outline=AMBER, width=6)
        d.text((px, py + rr + 34), 'PLUME FROM ANAK KRAKATAU', font=F_SMALL, fill=WHITE, anchor='mm')
        label_box(d, 250, 490, 140)
        if t < 2.4:
            shadow_text(d, (W / 2, 330), 'ANAK KRAKATAU', fit_font(d, 'ANAK KRAKATAU', 900, 130), WHITE)
            shadow_text(d, (W / 2, 440), '"CHILD OF KRAKATOA" · ROSE FROM THE SEA IN 1927', F_SMALL, AMBER)
        else:
            shadow_text(d, (W / 2, 330), 'SEPT 2026', pop_font(t, 2.4, 140), WHITE)
            shadow_text(d, (W / 2, 440), 'ERUPTING AGAIN', F_LABEL, AMBER)
        top_label(img, 'REAL SATELLITE PHOTO · LANDSAT 8 · 5 SEPT 2026')
        return img
    tt = t - T_LOOP
    img = photo(PHOTO_LITHO, tt, 8.0, zoom=(1.12, 1.0), pan=(0.45, 0.6, 0.5, 0.55), dim=0.75)
    vx, vy = photo_xy(PHOTO_LITHO, tt, 8.0, (1.12, 1.0), (0.45, 0.6, 0.5, 0.55), 0.40, 0.775)
    d = ImageDraw.Draw(img, 'RGBA')
    end_a = 1 - ramp(t, T_END, T_END + 0.3)
    rings(d, vx, vy, tt, n=3, period=1.3, rmax=900, width=6, a=end_a)
    label_box(d, 400, 760, int(160 * end_a))
    f = fit_font(d, '4,800 KM', 900, 200)
    shadow_text(d, (W / 2, 520), '4,800 KM', f, WHITE, end_a)
    shadow_text(d, (W / 2, 670), 'AGAIN?', font('InterDisplay-Black.otf', 120), AMBER, end_a * ramp(tt, 0.5, 0.8))
    top_label(img, 'KRAKATOA · 1888 LITHOGRAPH', end_a)
    a2 = ramp(t, T_END + 0.3, T_END + 0.7)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0, 5.4, 'Its child, Anak Krakatau, erupted again in 2026.', ['child,', 'Anak', 'Krakatau,', '2026.']),
          (5.4, 14.4, 'Could a volcano be heard that far away again?', ['that', 'far', 'again?'])]


SCENES = [
    ('s01', s1, 5.0, CAPS1),
    ('s02', s2, 4.5, CAPS2),
    ('s03', s3, 4.5, CAPS3),
    ('s04', s4, 3.5, CAPS4),
    ('s05', s5, 5.0, CAPS5),
    ('s06', s6, 4.5, CAPS6),
    ('s07', s7, 4.5, CAPS7),
    ('s08', s8, 5.0, CAPS8),
    ('s09', s9, 5.5, CAPS9),
    ('s10', s10, 14.4, CAPS10),
]

OUTRO = 'Yes or no? Tell me in the comments, and follow for a new mystery every day.'

SPOKEN = {
    'This volcano was heard 4,800 kilometres away.': 'This volcano was heard four thousand eight hundred kilometres away.',
    'August 1883: Krakatoa blew itself apart.': 'August, eighteen eighty-three. Krakatoa blew itself apart.',
    "64 kilometres away, over half a ship's crew had shattered eardrums.": "Sixty-four kilometres away, over half a ship's crew had shattered eardrums.",
    '160 kilometres away: still over 172 decibels.': 'A hundred and sixty kilometres away: still over a hundred and seventy-two decibels.',
    'Beyond 194 decibels, sound becomes a shock wave.': 'Beyond a hundred and ninety-four decibels, sound becomes a shock wave.',
    'Two-thirds of the island collapsed. Tsunamis killed about 36,000 people.': 'Two-thirds of the island collapsed. Tsunamis killed about thirty-six thousand people.',
    'Its child, Anak Krakatau, erupted again in 2026.': 'Its child, Anak Krakatau, erupted again in twenty twenty-six.',
}


def SFX(tr, G):
    tr.wind([(0, 0.35), (G('s03', 0), 0.3), (G('s04', 0), 0.45), (G('s05', 0), 0.35), (G('s07', 0), 0.25),
             (G('s08', 0), 0.45), (G('s10', 0), 0.35), (G('s10', 13.9), 0.2), (G('s10', 14.4), 0.0)])
    tr.boom(G('s01', 0.0), 0.9)
    tr.rumble(G('s01', 0.0), G('s01', 5.0), 0.3)
    tr.boom(G('s01', 2.6), 0.4)
    tr.boom(G('s02', 2.2), 0.85)
    tr.rumble(G('s02', 2.2), G('s02', 4.5), 0.3)
    tr.whoosh(G('s03', 0.0), G('s03', 2.6), 0.2, 150, 1200)
    tr.boom(G('s03', 2.6), 0.25, 2.0)
    tr.boom(G('s03', 3.3), 0.2, 2.0)
    tr.waves(G('s05', 0.0), G('s05', 5.0), 0.25)
    tr.boom(G('s05', 2.3), 0.7)
    tr.rumble(G('s06', 1.4), G('s06', 3.4), 0.2)
    tr.boom(G('s06', 3.2), 0.4)
    tr.rumble(G('s07', 0.0), G('s07', 2.4), 0.15)
    tr.boom(G('s07', 2.4), 0.75)
    tr.whoosh(G('s08', 0.0), G('s08', 2.2), 0.25, 150, 1500)
    tr.whoosh(G('s08', 2.2), G('s08', 4.4), 0.25, 150, 1500)
    tr.rumble(G('s09', 0.4), G('s09', 2.6), 0.3)
    tr.waves(G('s09', 2.8), G('s09', 5.5), 0.45)
    tr.waves(G('s10', 0.0), G('s10', 5.4), 0.15)
    tr.boom(G('s10', 5.4), 0.6)
    tr.rumble(G('s10', 5.4), G('s10', 9.9), 0.25)
