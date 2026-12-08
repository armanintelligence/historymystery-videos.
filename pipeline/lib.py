import numpy as np, pickle, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont

LONG = os.environ.get('HM_FORMAT') == 'long'  # horizontal long-form video
W, H, FPS = (1920, 1080, 30) if LONG else (1080, 1920, 30)
VIS_CY = 470 if LONG else 690  # centre of the visual area
TOP_Y = 70 if LONG else 178     # top label line
CAP_Y = 940 if LONG else 1360   # caption box centre
SKY_Y = H if LONG else 1100     # stars drawn above this

FD = os.path.join(HERE, 'fonts') + '/'
def font(name, size):
    return ImageFont.truetype(FD + name, size)

F_CAP = font('Inter-Bold.otf', 58)
F_LABEL = font('Inter-SemiBold.otf', 34)
F_SMALL = font('Inter-SemiBold.otf', 30)
F_MED = font('InterDisplay-Bold.otf', 64)
F_BIG = font('InterDisplay-Black.otf', 250)
F_HUGE = font('InterDisplay-Black.otf', 120)

BG = (7, 11, 20)
LAND = (30, 39, 54)
COAST = (70, 88, 116)
WATER = (10, 18, 32)
AMBER = (255, 150, 60)
CYAN = (110, 210, 255)
WHITE = (245, 245, 245)
GREY = (150, 160, 175)

_orig_text = ImageDraw.ImageDraw.text
def _text(self, xy, text, fill=None, *a, **k):
    if isinstance(fill, tuple) and len(fill) == 4 and fill[3] <= 2:
        return
    return _orig_text(self, xy, text, fill, *a, **k)
ImageDraw.ImageDraw.text = _text

GEO = pickle.load(open(os.path.join(HERE, 'geo.pkl'), 'rb'))

SITE = (101.9, 60.9)
VANAVARA = (102.28, 60.34)
KANSK = (95.7, 56.2)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ramp(t, a, b):
    if b == a:
        return 1.0 if t >= a else 0.0
    return min(max((t - a) / (b - a), 0.0), 1.0)


def lerp(a, b, k):
    return a + (b - a) * k


class Cam:
    def __init__(self, lon0, lat0, s, cy=VIS_CY):
        self.lon0, self.lat0, self.s, self.cy = lon0, lat0, s, cy
        self.c = math.cos(math.radians(lat0))

    def xy(self, lon, lat):
        return (W / 2 + (np.asarray(lon) - self.lon0) * self.s * self.c,
                self.cy - (np.asarray(lat) - self.lat0) * self.s)


def draw_map(img, cam, rivers=False, land=LAND, coast=COAST, water=WATER):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=water)
    res = 'i' if cam.s >= 35 else 'l'
    lonspan = W / (cam.s * cam.c) / 2 + 2
    latspan = H / cam.s / 2 + 2
    for key, fill in (('land', land), ('lakes', water)):
        for p in GEO[res][key]:
            lo, la = p[:, 0], p[:, 1]
            if lo.max() < cam.lon0 - lonspan or lo.min() > cam.lon0 + lonspan:
                continue
            if la.max() < cam.lat0 - latspan or la.min() > cam.lat0 + latspan:
                continue
            x, y = cam.xy(lo, la)
            pts = list(zip(x.tolist(), y.tolist()))
            if len(pts) > 2:
                d.polygon(pts, fill=fill, outline=coast if key == 'land' else None)
    if rivers and cam.s >= 30:
        wdt = 2 if cam.s < 80 else 3
        for seg in GEO['rivers']:
            x, y = cam.xy(seg[:, 0], seg[:, 1])
            d.line(list(zip(x.tolist(), y.tolist())), fill=(40, 95, 140), width=wdt)
    return img


def glow(arr, x, y, r, color, k=1.0):
    """Additive gaussian glow on a float32 HxWx3 array (0..255)."""
    R = int(r * 3) + 2
    x0, x1 = max(int(x) - R, 0), min(int(x) + R, W)
    y0, y1 = max(int(y) - R, 0), min(int(y) + R, H)
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    g = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (r * r))).astype(np.float32) * k
    arr[y0:y1, x0:x1] += g[..., None] * np.array(color, np.float32)[None, None, :]


def to_arr(img):
    return np.asarray(img, dtype=np.float32).copy()


def to_img(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def text_c(d, xy, s, f, fill, anchor='mm'):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def top_label(img, s, a=1.0):
    if a <= 0:
        return
    d = ImageDraw.Draw(img, 'RGBA')
    tw = d.textlength(s, font=F_LABEL)
    x = W / 2 - (tw + 34) / 2
    d.ellipse([x, TOP_Y - 9, x + 18, TOP_Y + 9], fill=AMBER + (int(255 * a),))
    d.text((x + 34, TOP_Y), s, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='lm')


def caption(img, text, hl=(), a=1.0, cy=None):
    """Burnt-in caption box. Words in hl are amber."""
    if a <= 0 or not text:
        return
    d = ImageDraw.Draw(img, 'RGBA')
    words = text.split()
    cy = CAP_Y if cy is None else cy
    maxw = 1500 if LONG else 860
    lines, cur = [], []
    for w_ in words:
        test = ' '.join(cur + [w_])
        if d.textlength(test, font=F_CAP) > maxw and cur:
            lines.append(cur); cur = [w_]
        else:
            cur.append(w_)
    if cur:
        lines.append(cur)
    lh = 74
    bh = lh * len(lines) + 44
    bw = max(d.textlength(' '.join(l), font=F_CAP) for l in lines) + 70
    cx = W / 2 if LONG else 520
    y0 = cy - bh / 2
    d.rounded_rectangle([cx - bw / 2, y0, cx + bw / 2, y0 + bh], radius=26,
                        fill=(0, 0, 0, int(165 * a)))
    hls = {h.lower().strip('.,…?') for h in hl}
    for i, l in enumerate(lines):
        lw = d.textlength(' '.join(l), font=F_CAP)
        x = cx - lw / 2
        y = y0 + 22 + lh * i + lh / 2
        for w_ in l:
            col = AMBER if w_.lower().strip('.,…?') in hls else WHITE
            d.text((x, y), w_, font=F_CAP, fill=col + (int(255 * a),), anchor='lm')
            x += d.textlength(w_ + ' ', font=F_CAP)


def caps_at(t, caps):
    """caps: list of (start, end, text, hl). Returns (text, hl, alpha)."""
    for (a, b, s, hl) in caps:
        if a <= t < b:
            al = min(ramp(t, a, a + 0.15), 1 - ramp(t, b - 0.12, b))
            return s, hl, max(al, 0.0)
    return None, (), 0


def stars(n=260, seed=3):
    rng = np.random.default_rng(seed)
    return np.c_[rng.uniform(0, W, n), rng.uniform(0, SKY_Y, n), rng.uniform(0.6, 2.4, n), rng.uniform(0, 6.28, n)]

STARS = stars()


def draw_stars(d, t, a=1.0, ymax=SKY_Y):
    for x, y, r, ph in STARS:
        if y > ymax:
            continue
        b = int((150 + 100 * math.sin(t * 2 + ph)) * a)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(b + 20, 255)))


def conifer(d, x, base, h, fill, tilt=0.0):
    """Conifer silhouette (a plant, allowed). tilt in radians rotates around base."""
    w = h * 0.38
    pts = [(-w / 2, 0), (w / 2, 0), (0, -h)]
    c, s = math.cos(tilt), math.sin(tilt)
    pts = [(x + px * c - py * s, base + px * s + py * c) for px, py in pts]
    d.polygon(pts, fill=fill)


# ---------- real photos (free-to-use only; see CHANNEL_RULES.md "Real photos") ----------
_PHOTOS = {}

def load_photo(path):
    if path not in _PHOTOS:
        _PHOTOS[path] = Image.open(path).convert('RGB')
    return _PHOTOS[path]


def photo(path, t, dur, zoom=(1.0, 1.15), pan=(0.5, 0.5, 0.5, 0.5), top=0, bottom=None, dim=0.85, fade=220):
    """Full-width frame showing a real photo with a slow Ken Burns move.

    The photo covers y=top..bottom (default: down to just above the caption box) and fades into the
    navy background over `fade` px at the bottom. zoom = (start, end) magnification, pan = (x0, y0, x1, y1)
    focus point in 0..1 photo coordinates at the start and end. dim < 1 darkens it so text stays readable.
    Never draw invented objects onto the photo: text, arrows, rings and labels only.
    """
    bottom = (H if LONG else 1300) if bottom is None else bottom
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
    crop = src.transform((bw, int(bh)), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
    arr = np.asarray(crop, np.float32) * dim
    if fade and not LONG:
        ramp_ = np.clip((bh - np.arange(bh, dtype=np.float32)) / fade, 0, 1)[:, None, None]
        arr = arr * ramp_ + np.array(BG, np.float32) * (1 - ramp_)
    img = Image.new('RGB', (W, H), BG)
    img.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), (0, top))
    return img


# ---------- channel logo (top-left corner on every frame) ----------
_LOGO = {}
LOGO_SIZE = 112 if LONG else 132
LOGO_POS = (30, 26) if LONG else (34, 40)

def add_logo(img):
    """Paste the round channel logo in the top-left corner. Call last, after captions and fades."""
    if 'img' not in _LOGO:
        lg = Image.open(os.path.join(HERE, 'brand', 'logo_round.png')).convert('RGBA')
        _LOGO['img'] = lg.resize((LOGO_SIZE, LOGO_SIZE), Image.LANCZOS)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    img.paste(_LOGO['img'], LOGO_POS, _LOGO['img'])
    return img
