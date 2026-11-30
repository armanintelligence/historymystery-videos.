"""Long video: The Iron Pillar of Delhi, full story (1920x1080). Build with HM_FORMAT=long.
Visuals: the pillar as an object, skies, rain, maps, a furnace cross-section, forge diagram, metal lattice,
corrosion-layer cross-sections, graphs, a fence. No people, animals or birds; the capital is plain geometric rings.
The religious context of the inscription and the pillar's setting is deliberately left out (channel rules)."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

assert W == 1920, 'build with HM_FORMAT=long'
QUTB = (77.1855, 28.5245)
UDAYAGIRI = (77.77, 23.53)
RED = (255, 90, 70)
IRON = (84, 78, 74)
RUST = (178, 84, 36)
GREEN = (120, 220, 140)
F_TITLE = font('InterDisplay-Black.otf', 140)
VB = 830  # bottom of the visual area (captions sit below)


def new(bg=BG):
    img = Image.new('RGB', (W, H), bg)
    return img, ImageDraw.Draw(img, 'RGBA')


def A(c, a):
    return c + (int(255 * max(0, min(1, a))),)


def sky(d, top=(6, 9, 18), bot=(28, 40, 66), ymax=H):
    for i in range(0, ymax, 6):
        k = i / ymax
        d.rectangle([0, i, W, i + 6], fill=tuple(int(lerp(a, b, k)) for a, b in zip(top, bot)))


def card(d, x0, y0, x1, y1, a=1.0, outline=None):
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(0, 0, 0, int(170 * a)),
                        outline=A(outline, a) if outline else None, width=4)


def box_text(d, xy, s, f, col, a=1.0, pad=(34, 18), outline=None):
    if a <= 0:
        return
    tw = d.textlength(s, font=f)
    bb = d.textbbox((0, 0), s, font=f)
    th = bb[3] - bb[1]
    x, y = xy
    d.rounded_rectangle([x - tw / 2 - pad[0], y - th / 2 - pad[1], x + tw / 2 + pad[0], y + th / 2 + pad[1]],
                        radius=18, fill=(0, 0, 0, int(170 * a)), outline=A(outline, a) if outline else None, width=5)
    text_c(d, (x, y), s, f, A(col, a))


rngR = np.random.default_rng(5)
DROPS = np.c_[rngR.uniform(-100, W + 300, 420), rngR.uniform(0, VB, 420), rngR.uniform(900, 1400, 420),
              rngR.uniform(24, 48, 420)]


def rain(d, t, a=1.0, ymin=0, ymax=VB, x0=-200, x1=W + 200):
    if a <= 0:
        return
    span = ymax - ymin
    for x, y, v, L in DROPS:
        yy = ymin + (y + t * v) % span
        xx = x - 0.18 * (yy - ymin)
        if xx < x0 or xx > x1:
            continue
        d.line([xx, yy, xx - 0.18 * L, yy + L], fill=(160, 185, 220, int(110 * a)), width=2)


def band(d, cx, y0, y1, w0, w1, tone=IRON, a=255, n=14):
    """Shaded vertical band (a slice of a cylinder) from y0 (bottom, width w0) to y1 (top, width w1)."""
    for i in range(n):
        u0, u1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        um = (u0 + u1) / 2
        light = 0.42 + 0.8 * max(0.0, math.cos((um - 0.3) * 1.45))
        col = tuple(min(255, int(c * light)) for c in tone) + (a,)
        d.polygon([(cx + u0 * w0 / 2, y0), (cx + u1 * w0 / 2 + 0.6, y0),
                   (cx + u1 * w1 / 2 + 0.6, y1), (cx + u0 * w1 / 2, y1)], fill=col)


def hband(d, x0, x1, cy, h0, h1, tone=IRON, n=14):
    """Horizontal version: cylinder lying on its side from x0 (height h0) to x1 (height h1)."""
    for i in range(n):
        u0, u1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        um = (u0 + u1) / 2
        light = 0.42 + 0.8 * max(0.0, math.cos((um + 0.3) * 1.45))
        col = tuple(min(255, int(c * light)) for c in tone)
        d.polygon([(x0, cy + u0 * h0 / 2), (x0, cy + u1 * h0 / 2 + 0.6),
                   (x1, cy + u1 * h1 / 2 + 0.6), (x1, cy + u0 * h1 / 2)], fill=col)


CAP_PARTS = [(0.22, 1.30, 1.30), (0.18, 1.10, 1.10)]
for _k in range(8):
    _s0, _s1 = _k / 8, (_k + 1) / 8
    CAP_PARTS.append((0.11, 1.05 + 0.65 * math.sin(math.pi * _s0 * 0.9), 1.05 + 0.65 * math.sin(math.pi * _s1 * 0.9)))
CAP_PARTS += [(0.2, 1.4, 1.4), (0.35, 1.0, 1.0), (0.18, 1.55, 1.55), (0.55, 1.25, 1.25)]
CAP_H = sum(p[0] for p in CAP_PARTS)  # capital height in units of the top width


def pillar(d, cx, base, h, wb, wt, tone=IRON, a=255):
    """The pillar: tapered shaft plus a geometric ringed capital. Returns the top y."""
    band(d, cx, base, base - h, wb, wt, tone, a)
    y, c = base - h, wt
    for hh, m0, m1 in CAP_PARTS:
        band(d, cx, y, y - hh * c, c * m0, c * m1, tone, a, n=10)
        y -= hh * c
    return y


def pin(d, x, y, t0, t, label=None, col=AMBER, side='r'):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    pr = 30 + 40 * ((t - t0) % 1.2) / 1.2
    pa = int(200 * a * (1 - ((t - t0) % 1.2) / 1.2))
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=col + (pa,), width=4)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=A(col, a))
    if label:
        if side == 'r':
            d.text((x + 34, y), label, font=F_LABEL, fill=A(WHITE, a), anchor='lm')
        else:
            d.text((x - 34, y), label, font=F_LABEL, fill=A(WHITE, a), anchor='rm')


def ground(d, y, col=(14, 15, 18)):
    d.rectangle([0, y, W, H], fill=col)


# ====================== INTRO ======================
def c01(t):
    img, d = new()
    sky(d, ymax=VB)
    ground(d, 790)
    d.rectangle([1170, 772, 1530, 790], fill=(46, 46, 50))
    pillar(d, 1350, 772, 450, 56, 42)
    rain(d, t)
    arr = to_arr(img)
    for tf in (0.6, 7.5):
        if t >= tf:
            arr += 70 * math.exp(-(t - tf) * 5)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.8, 1.2)
    text_c(d, (620, 330), '1,600 YEARS', F_HUGE, A(WHITE, a))
    a1 = ramp(t, 4.0, 4.4) * (1 - ramp(t, 8.6, 9.0))
    text_c(d, (620, 460), 'OF MONSOON RAIN', F_MED, A(CYAN, a1))
    a2 = ramp(t, 9.0, 9.3)
    box_text(d, (620, 470), 'BARELY ANY RUST', F_MED, GREEN, a2, outline=GREEN)
    top_label(img, 'DELHI, INDIA', ramp(t, 0.2, 0.6))
    return img

CAP01 = [(0, 4, 'In the heart of Delhi stands a column of solid iron, more than seven metres tall.', ['Delhi', 'iron,', 'seven', 'metres']),
         (4, 7.5, 'It has stood out in the open for about sixteen centuries…', ['sixteen', 'centuries…']),
         (7.5, 11, '…through monsoon after monsoon. And it has barely rusted.', ['monsoon', 'barely', 'rusted.'])]


def c02(t):
    img, d = new()
    draw_stars(d, t, 0.6)
    rain(d, t, 0.35, 0, H)
    a = ramp(t, 0.2, 0.9)
    text_c(d, (W / 2, 380), 'THE IRON PILLAR', F_TITLE, A(WHITE, a))
    text_c(d, (W / 2, 515), 'OF DELHI', F_TITLE, A(AMBER, a))
    text_c(d, (W / 2, 650), '1,600 years without rust, and the science of why', F_MED, A(CYAN, ramp(t, 0.8, 1.4)))
    return img

CAP02 = [(0, 5.5, 'This is the story of the iron pillar of Delhi, and how scientists finally worked out its secret.', ['iron', 'pillar', 'secret.'])]


# ====================== CHAPTER 1 ======================
def cam3(t):
    k = ease(ramp(t, 0.0, 4.0))
    s = math.exp(lerp(math.log(18), math.log(110), k))
    return Cam(lerp(80, QUTB[0], k), lerp(22, QUTB[1], k), s)


def c03(t):
    cam = cam3(t)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*QUTB)
    pin(d, x, y, 3.2, t, 'MEHRAULI · DELHI')
    a = ramp(t, 5.0, 5.4)
    if a > 0:
        card(d, 400, 640, 1520, 770, a, AMBER)
        text_c(d, (W / 2, 705), 'UNESCO WORLD HERITAGE SITE', F_MED, A(AMBER, a))
    top_label(img, 'CHAPTER 1 · A COLUMN OF IRON')
    return img

CAP03 = [(0, 4.5, 'The pillar stands in the Qutb Minar complex, in Mehrauli, in the south of Delhi.', ['Qutb', 'Minar', 'Mehrauli,']),
         (4.5, 7.5, 'The complex is a UNESCO World Heritage Site.', ['UNESCO', 'World', 'Heritage'])]


G4, BASE4, PX4 = 702, 790, 80  # ground line, buried foot, px per metre


def c04(t):
    img, d = new()
    sky(d, (6, 9, 18), (20, 30, 50), G4)
    d.rectangle([0, G4, W, H], fill=(34, 30, 26))
    for i in range(6):
        d.line([0, G4 + 22 * i, W, G4 + 22 * i], fill=(44, 39, 34), width=2)
    k = ease(ramp(t, 0.2, 3.0))
    wt = 44
    h_total = 7.2 * PX4
    shaft = h_total - CAP_H * wt
    vis = h_total * k
    sub = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    pillar(ImageDraw.Draw(sub), 760, BASE4, shaft, 60, wt)
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).rectangle([0, BASE4 - vis, W, BASE4 + 2], fill=255)
    img.paste(sub, (0, 0), Image.composite(sub, Image.new('RGBA', (W, H), (0, 0, 0, 0)), mask))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([700, G4, 820, BASE4 + 4], fill=(34, 30, 26, 150))
    d.line([0, G4, W, G4], fill=(90, 80, 70), width=3)
    top = BASE4 - vis
    d.line([940, BASE4, 940, top], fill=AMBER, width=5)
    d.line([920, BASE4, 960, BASE4], fill=AMBER, width=5)
    d.line([920, top, 960, top], fill=AMBER, width=5)
    m = 7.2 * k
    d.text((990, (BASE4 + top) / 2 - 40), f'{m:.1f} m', font=F_HUGE, fill=WHITE, anchor='lm')
    d.text((995, (BASE4 + top) / 2 + 45), 'TOP TO BOTTOM', font=F_LABEL, fill=AMBER, anchor='lm')
    a = ramp(t, 4.5, 5.0)
    if a > 0:
        d.line([560, G4 + 4, 560, BASE4], fill=A(CYAN, a), width=5)
        d.text((540, (G4 + BASE4) / 2), '≈ 1 m BELOW GROUND', font=F_LABEL, fill=A(CYAN, a), anchor='rm')
    a2 = ramp(t, 8.0, 8.5)
    if a2 > 0:
        for (yy, ww, lab) in ((G4 - 40, 60, '≈ 41 cm'), (BASE4 - shaft + 30, 46, '≈ 30 cm')):
            d.line([760 - ww / 2, yy, 760 + ww / 2, yy], fill=A(WHITE, a2), width=4)
            d.line([660, yy, 760 - ww / 2 - 8, yy], fill=A(WHITE, a2 * 0.6), width=2)
            d.text((650, yy), lab, font=F_LABEL, fill=A(WHITE, a2), anchor='rm')
    top_label(img, 'HOW BIG?')
    return img

CAP04 = [(0, 4.5, 'From top to bottom it measures about seven point two metres…', ['seven', 'point', 'two']),
         (4.5, 8, '…and around a metre of that is hidden below the ground.', ['metre', 'below']),
         (8, 13, 'It is about forty-one centimetres wide at the base, narrowing to about thirty near the top.', ['forty-one', 'thirty'])]


def c05(t):
    img, d = new()
    k = ease(ramp(t, 0.2, 1.6))
    x0 = lerp(-1500, 210, k)
    hband(d, x0, x0 + 1360, 330, 64, 48)
    d.ellipse([x0 + 1350, 300, x0 + 1400, 360], fill=(70, 66, 64))
    for i in range(6):
        a = ramp(t, 1.4 + i * 0.35, 1.7 + i * 0.35)
        if a <= 0:
            continue
        bx = 470 + i * 170
        d.rounded_rectangle([bx, 470, bx + 140, 610], radius=14, fill=A((60, 66, 80), a), outline=A(AMBER, a), width=4)
        text_c(d, (bx + 70, 540), '1 t', F_MED, A(WHITE, a))
    a = ramp(t, 3.6, 4.0)
    if a > 0:
        d.text((1500, 540), '+', font=F_HUGE, fill=A(AMBER, a), anchor='mm')
    a2 = ramp(t, 4.5, 5.0)
    if a2 > 0:
        card(d, 300, 660, 1620, 790, a2, CYAN)
        text_c(d, (W / 2, 725), 'HAND-MADE WROUGHT IRON · NOT CAST', F_MED, A(CYAN, a2))
    top_label(img, 'MORE THAN SIX TONNES')
    return img

CAP05 = [(0, 3.5, 'Altogether, it weighs more than six tonnes.', ['six', 'tonnes.']),
         (3.5, 8, 'And it was not cast in a mould. It was made by hand, from wrought iron.', ['not', 'cast', 'hand,'])]


# ====================== CHAPTER 2 ======================
rng6 = np.random.default_rng(21)
GLY = [[(rng6.integers(0, 4), rng6.uniform(16, 34)) for _ in range(24)] for _ in range(7)]


def c06(t):
    img, d = new()
    for x in range(0, W, 8):
        v = 70 + int(10 * math.sin(x * 0.07) + 8 * math.sin(x * 0.013))
        d.rectangle([x, 110, x + 8, VB], fill=(v, v - 4, v - 8))
    k = ease(ramp(t, 0.3, 1.2))
    px0, py0, px1, py1 = 460, 230, 1460, 640
    d.rectangle([px0, py0, px1, py1], fill=(52, 48, 46), outline=(110, 104, 98), width=4)
    nshow = int(7 * 24 * ramp(t, 0.6, 4.0))
    c = 0
    for r, row in enumerate(GLY):
        y = py0 + 40 + r * 52
        for j, (kind, wdt) in enumerate(row):
            if c >= nshow:
                break
            c += 1
            x = px0 + 40 + j * 38
            col = (150, 142, 132)
            if kind == 0:
                d.line([x, y, x + 22, y], fill=col, width=4); d.line([x + 11, y, x + 11, y + 26], fill=col, width=4)
            elif kind == 1:
                d.arc([x, y, x + 24, y + 26], 180, 20, fill=col, width=4)
            elif kind == 2:
                d.line([x, y + 26, x + 12, y], fill=col, width=4); d.line([x + 12, y, x + 24, y + 26], fill=col, width=4)
            else:
                d.line([x, y + 4, x + 24, y + 4], fill=col, width=4); d.line([x + 4, y + 4, x + 4, y + 26], fill=col, width=4)
                d.line([x + 20, y + 4, x + 20, y + 26], fill=col, width=4)
    d.text((px1, py1 + 30), 'illustrative lines, not the real text', font=F_SMALL, fill=(170, 170, 170), anchor='ra')
    a1, a2 = ramp(t, 1.5, 1.9), ramp(t, 2.8, 3.2)
    d.rectangle([0, 110, W, 210], fill=(7, 11, 20, 200))
    if a1 > 0:
        box_text(d, (700, 160), 'SANSKRIT VERSE', F_LABEL, WHITE, a1)
    if a2 > 0:
        box_text(d, (1220, 160), 'GUPTA-ERA SCRIPT', F_LABEL, CYAN, a2)
    a3 = ramp(t, 5.5, 5.9)
    if a3 > 0:
        box_text(d, (W / 2, 755), 'A KING CALLED “CHANDRA”', F_MED, AMBER, a3, outline=AMBER)
    top_label(img, 'CHAPTER 2 · WHO MADE IT?')
    return img

CAP06 = [(0, 5.5, 'On its side is an inscription: verses in Sanskrit, carved in a script of the Gupta era.', ['inscription:', 'Sanskrit,', 'Gupta']),
         (5.5, 8.5, 'It praises a king called Chandra.', ['Chandra.'])]


TX0, TX1, TY7 = 200, 1720, 470


def yx(y):
    return lerp(TX0, TX1, (y - 300) / 250)


def c07(t):
    img, d = new()
    d.line([TX0, TY7, TX1, TY7], fill=(70, 80, 100), width=6)
    for y in range(300, 551, 50):
        x = yx(y)
        d.line([x, TY7 - 14, x, TY7 + 14], fill=GREY, width=4)
        d.text((x, TY7 + 50), f'{y} CE', font=F_LABEL, fill=GREY, anchor='mm')
    k = ease(ramp(t, 0.5, 2.0))
    if k > 0:
        xa, xb = yx(375), yx(lerp(375, 415, k))
        d.rounded_rectangle([xa, TY7 - 34, xb, TY7 + 34], radius=12, fill=A(AMBER, 0.85))
    a = ramp(t, 1.5, 2.0)
    if a > 0:
        card(d, yx(395) - 380, 210, yx(395) + 380, 360, a, AMBER)
        text_c(d, (yx(395), 260), 'CHANDRAGUPTA II', F_MED, A(WHITE, a))
        text_c(d, (yx(395), 325), 'ruled c. 375–415 CE · most likely “Chandra”', F_LABEL, A(AMBER, a))
    a2 = ramp(t, 5.5, 5.9)
    if a2 > 0:
        x4 = yx(400)
        d.polygon([(x4, TY7 + 90), (x4 - 22, TY7 + 130), (x4 + 22, TY7 + 130)], fill=A(CYAN, a2))
        card(d, x4 - 330, TY7 + 145, x4 + 330, TY7 + 300, a2, CYAN)
        text_c(d, (x4, TY7 + 195), 'PILLAR: ≈ 400 CE', F_MED, A(CYAN, a2))
        text_c(d, (x4, TY7 + 262), 'exact date still debated', F_LABEL, A(WHITE, a2))
    top_label(img, 'THE GUPTA ERA')
    return img

CAP07 = [(0, 5.5, 'Most historians identify him as Chandragupta the Second, who ruled from about 375 to 415.', ['Chandragupta', 'Second,', '375', '415.']),
         (5.5, 10, 'That puts the pillar at around the year 400, though the exact date is still debated.', ['400,', 'debated.'])]


CAM8 = Cam(79.5, 24.0, 30)


def c08(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM8, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    ux, uy = CAM8.xy(*UDAYAGIRI)
    dx, dy = CAM8.xy(*QUTB)
    pin(d, dx, dy, 0.3, t, 'DELHI · TODAY')
    pin(d, ux, uy, 3.0, t, 'UDAYAGIRI? · central India', CYAN)
    k = ease(ramp(t, 4.5, 6.5))
    if k > 0:
        n = 18
        for i in range(int(n * k)):
            q0, q1 = i / n, (i + 0.55) / n
            bend = lambda q: 70 * math.sin(math.pi * q)
            p0 = (lerp(ux, dx, q0) - bend(q0), lerp(uy, dy, q0))
            p1 = (lerp(ux, dx, q1) - bend(q1), lerp(uy, dy, q1))
            d.line([p0, p1], fill=A(AMBER, 0.9), width=6)
    a = ramp(t, 6.8, 7.2)
    if a > 0:
        mx, my = (ux + dx) / 2 - 70, (uy + dy) / 2
        box_text(d, (mx - 150, my), 'MOVED? WHEN?', F_LABEL, AMBER, a, outline=AMBER)
    a2 = ramp(t, 8.5, 9.0)
    if a2 > 0:
        card(d, 1200, 600, 1820, 760, a2)
        text_c(d, (1510, 650), 'ORIGINAL SITE: DEBATED', F_LABEL, A(WHITE, a2))
        text_c(d, (1510, 705), 'date of the move: uncertain', F_LABEL, A(GREY, a2))
    top_label(img, 'WHERE DID IT COME FROM?')
    return img

CAP08 = [(0, 3, 'And it may not have been made for Delhi at all.', ['not', 'Delhi']),
         (3, 7.5, 'One leading theory says it first stood at Udayagiri, in central India, hundreds of kilometres to the south.', ['Udayagiri,', 'central', 'India,']),
         (7.5, 10.5, 'When, and how, it was moved is still uncertain.', ['still', 'uncertain.'])]


# ====================== CHAPTER 3 ======================
def c09(t):
    img, d = new()
    d.rectangle([0, 760, W, H], fill=(20, 16, 14))
    # furnace cross-section (clay shaft)
    cx = 560
    d.polygon([(cx - 260, 760), (cx + 260, 760), (cx + 150, 200), (cx - 150, 200)], fill=(110, 74, 52))
    d.polygon([(cx - 170, 740), (cx + 170, 740), (cx + 90, 220), (cx - 90, 220)], fill=(30, 18, 14))
    arr = to_arr(img)
    for i in range(14):
        gy = 700 - i * 34
        gx = cx + 40 * math.sin(i * 1.7 + t * 2)
        glow(arr, gx, gy, 70, (255, 110, 30), 0.25 + 0.1 * math.sin(t * 4 + i))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    rng = np.random.default_rng(4)
    for i in range(70):
        y = rng.uniform(240, 700); w = (y - 220) / 520 * 80 + 90
        x = cx + rng.uniform(-w, w) * 0.9
        isore = rng.random() < 0.35
        yy = y + (t * 30 * (1 if isore else 0.4)) % 60
        c = (120, 60, 50) if isore else (24, 22, 22)
        if isore or True:
            d.ellipse([x - 12, yy - 9, x + 12, yy + 9], fill=c, outline=(255, 140, 60, 120))
    k = ease(ramp(t, 7.0, 10.0))
    if k > 0:
        r = 30 + 60 * k
        for j in range(26):
            ang = j / 26 * 6.283
            rr = r * (0.75 + 0.25 * math.sin(j * 2.3))
            d.ellipse([cx + rr * math.cos(ang) - 16, 690 + rr * 0.5 * math.sin(ang) - 12,
                       cx + rr * math.cos(ang) + 16, 690 + rr * 0.5 * math.sin(ang) + 12], fill=(230, 150, 80))
        d.ellipse([cx - r * 0.8, 690 - r * 0.4, cx + r * 0.8, 690 + r * 0.4], fill=(255, 190, 110))
    for (lab, y, t0, col) in (('CHARCOAL', 330, 3.8, WHITE), ('IRON ORE', 440, 4.6, RUST)):
        a = ramp(t, t0, t0 + 0.4)
        if a > 0:
            d.line([cx + 110, y, 960, y], fill=A(GREY, a), width=3)
            d.text((980, y), lab, font=F_MED, fill=A(col, a), anchor='lm')
    a = ramp(t, 8.5, 8.9)
    if a > 0:
        d.line([cx + 100, 690, 960, 640], fill=A(GREY, a), width=3)
        d.text((980, 610), 'A SPONGY LUMP OF IRON', font=F_MED, fill=A(AMBER, a), anchor='lm')
        d.text((980, 680), 'hot, but never melted', font=F_LABEL, fill=A(WHITE, a), anchor='lm')
    d.text((60, 800), 'simplified diagram', font=F_SMALL, fill=(110, 118, 130), anchor='lm')
    top_label(img, 'CHAPTER 3 · HAMMERED BY HAND')
    return img

CAP09 = [(0, 3.5, 'Central India had long traditions of mining and working iron.', ['mining', 'working', 'iron.']),
         (3.5, 3.5, 'The iron was made in small furnaces burning charcoal.', ['furnaces', 'charcoal.']),
         (3.5, 8.5, 'Ore was turned into hot, spongy lumps of iron, without ever being melted.', ['spongy', 'lumps', 'melted.'])]


NL = 14
LX0, LX1, LY, LH = 220, 1700, 470, 90


def c10(t):
    img, d = new()
    d.rectangle([0, 650, W, H], fill=(20, 16, 14))
    arr = to_arr(img)
    for x in range(120, W, 150):
        glow(arr, x + 20 * math.sin(t * 3 + x), 690, 80, (255, 110, 30), 0.35 + 0.1 * math.sin(t * 5 + x))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    lw = (LX1 - LX0) / NL
    sparks = []
    for i in range(NL):
        t0 = 0.4 + i * 0.55
        if t < t0:
            break
        slide = 1 - ease(ramp(t, t0, t0 + 0.3))
        x0 = LX0 + i * lw
        yy = LY - slide * 220
        heat = math.exp(-max(t - t0 - 0.3, 0) * 1.1)
        col = tuple(int(lerp(c1, c2, heat)) for c1, c2 in zip(IRON, (255, 150, 60)))
        d.rounded_rectangle([x0, yy - LH / 2, x0 + lw + 2, yy + LH / 2], radius=12 if slide > 0.05 else 3, fill=col)
        if slide < 0.05 and t - t0 < 0.9:
            sparks.append((x0, LY, 1 - (t - t0 - 0.3) / 0.6))
    arr = to_arr(img)
    for x, y, k in sparks:
        if k > 0:
            glow(arr, x, y, 46, (255, 200, 120), 1.4 * k)
            glow(arr, x, y, 14, (255, 255, 230), 2.0 * k)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.6, 1.0)
    text_c(d, (W / 2, 170), 'FORGE-WELDING', F_MED, A(WHITE, a))
    text_c(d, (W / 2, 235), 'hot lumps hammered on, one at a time', F_LABEL, A(AMBER, a))
    a2 = ramp(t, 5.0, 5.4)
    box_text(d, (W / 2, 600), '← THE PILLAR LAY ON ITS SIDE →', F_LABEL, CYAN, a2)
    a3 = ramp(t, 6.8, 7.2)
    box_text(d, (W / 2, 330), 'EACH LUMP ≈ 20–30 kg (one estimate)', F_LABEL, WHITE, a3, outline=AMBER)
    top_label(img, 'BUILT LUMP BY LUMP')
    return img

CAP10 = [(0, 5, 'Then smiths hammered these lumps on, one by one, with the pillar lying on its side.', ['hammered', 'one', 'side.']),
         (5, 9, 'By one estimate, each lump weighed roughly twenty to thirty kilograms.', ['twenty', 'thirty', 'kilograms.'])]


def c11(t):
    img, d = new()
    k = ramp(t, 0.4, 4.5)
    n = int(280 * ease(k))
    cols, sz = 28, 46
    x0 = W / 2 - cols * sz / 2
    for i in range(n):
        r, c = divmod(i, cols)
        x, y = x0 + c * sz + sz / 2, 190 + r * sz
        fl = 0.8 + 0.2 * math.sin(t * 6 + i)
        d.polygon([(x, y - 16 * fl), (x + 11, y + 10), (x - 11, y + 10)], fill=(255, 140, 50))
        d.polygon([(x, y - 6 * fl), (x + 5, y + 8), (x - 5, y + 8)], fill=(255, 230, 150))
    a = ramp(t, 3.0, 3.4)
    if a > 0:
        card(d, 560, 660, 1360, 790, a, AMBER)
        text_c(d, (W / 2, 725), '≈ 250–300 HEATS', F_MED, A(AMBER, a))
    top_label(img, 'A GIANT JOB')
    return img

CAP11 = [(0, 4.5, 'One study estimated the work would have needed some two hundred and fifty to three hundred heats.', ['two', 'hundred', 'fifty', 'three', 'heats.']),
         (4.5, 8, 'For a single iron object made around the year 400, that is an extraordinary feat.', ['extraordinary', 'feat.'])]


CAPS12 = [  # (height, bottom width, top width, kind) for a 7-part capital, in px
    (40, 150, 150, 'ring'), (150, 150, 250, 'bell'), (34, 260, 260, 'ring'), (24, 200, 200, 'ring'),
    (60, 170, 170, 'ring'), (30, 280, 280, 'ring'), (90, 230, 230, 'block')]


def c12(t):
    img, d = new()
    sky(d, (6, 9, 18), (22, 30, 48), VB)
    cx, y = W / 2 - 200, 800
    band(d, cx, 820, 800, 150, 150)
    for i, (h, w0, w1, kind) in enumerate(CAPS12):
        t0 = 0.6 + i * 0.55
        hi = ramp(t, t0, t0 + 0.3) * (1 - ramp(t, t0 + 0.5, t0 + 1.2))
        tone = tuple(int(lerp(c, a_, hi)) for c, a_ in zip(IRON, (230, 150, 70)))
        if kind == 'bell':
            for j in range(10):
                s0, s1 = j / 10, (j + 1) / 10
                ww0 = lerp(w0, w1, math.sin(s0 * math.pi / 2)); ww1 = lerp(w0, w1, math.sin(s1 * math.pi / 2))
                band(d, cx, y - h * s0, y - h * s1, ww0, ww1, tone)
            for j in range(-5, 6):
                d.line([cx + j * 16, y - 4, cx + j * 23, y - h + 4], fill=(40, 38, 36, 160), width=3)
        elif kind == 'block':
            d.rectangle([cx - w0 / 2, y - h, cx + w0 / 2, y], fill=tuple(int(c * 1.1) for c in tone))
            d.polygon([(cx - w0 / 2, y - h), (cx + w0 / 2, y - h), (cx + w0 / 2 - 30, y - h - 24), (cx - w0 / 2 + 30, y - h - 24)],
                      fill=tuple(min(255, int(c * 1.4)) for c in tone))
        else:
            band(d, cx, y, y - h, w0, w1, tone)
        a = ramp(t, t0, t0 + 0.3)
        if a > 0:
            ly = 790 - i * 92
            d.line([cx + 150, y - h / 2, 1050, ly], fill=A(GREY, a * 0.6), width=2)
            d.text((1070, ly), str(i + 1), font=F_MED, fill=A(AMBER, a), anchor='lm')
        y -= h
    a = ramp(t, 4.6, 5.0)
    if a > 0:
        card(d, 1280, 360, 1820, 560, a)
        text_c(d, (1550, 425), 'SEVEN PARTS', F_MED, A(WHITE, a))
        text_c(d, (1550, 500), 'including a ribbed bell', F_LABEL, A(AMBER, a))
    d.text((60, 800), 'simplified shapes', font=F_SMALL, fill=(110, 118, 130), anchor='lm')
    top_label(img, 'THE DECORATED TOP')
    return img

CAP12 = [(0, 5, 'At the top sits a decorated capital, built from seven separate parts, including a ribbed bell shape.', ['seven', 'separate', 'parts,'])]


# ====================== CHAPTER 4 ======================
rng13 = np.random.default_rng(9)
BLOT = [(rng13.uniform(-60, 60), rng13.uniform(-230, 230), rng13.uniform(8, 26), rng13.uniform(0.4, 3.0)) for _ in range(80)]
FLAKE = [(rng13.uniform(-60, 60), rng13.uniform(-220, 220), rng13.uniform(2.0, 7.5), rng13.uniform(3, 7)) for _ in range(40)]


def c13(t):
    img, d = new()
    sky(d, (6, 9, 18), (20, 30, 50), VB)
    d.rectangle([0, 760, W, H], fill=(18, 18, 22))
    k = ease(ramp(t, 0.4, 3.5))
    bx, by = 560, 500
    col = tuple(int(lerp(a, b, k * 0.7)) for a, b in zip(IRON, RUST))
    band(d, bx, by + 260, by - 260, 130, 130, col)
    for ox, oy, r, t0 in BLOT:
        a = ramp(t, t0, t0 + 0.6)
        if a > 0:
            rc = (150 + int(40 * (r % 3)), 70, 30)
            d.ellipse([bx + ox - r, by + oy - r * 0.7, bx + ox + r, by + oy + r * 0.7], fill=rc + (int(230 * a),))
    for ox, oy, t0, v in FLAKE:
        if t > t0:
            yy = by + oy + (t - t0) ** 2 * 60 * v
            if yy < 760:
                d.rectangle([bx + ox - 5, yy - 3, bx + ox + 5, yy + 3], fill=RUST + (220,))
    band(d, 1360, 760, 240, 70, 60)
    rain(d, t)
    a = ramp(t, 0.1, 0.5)
    text_c(d, (bx, 190), 'ORDINARY IRON', F_LABEL, A(WHITE, a))
    text_c(d, (1360, 190), 'THE PILLAR', F_LABEL, A(WHITE, a))
    a1 = ramp(t, 1.2, 1.6) * (1 - ramp(t, 9.0, 9.4))
    box_text(d, (W / 2 - 0, 300), 'IRON + WATER + OXYGEN → RUST', F_LABEL, AMBER, a1)
    a2 = ramp(t, 4.5, 4.9)
    box_text(d, (bx, 800), 'FLAKES OFF · KEEPS GOING', F_LABEL, RUST, a2)
    a3 = ramp(t, 9.0, 9.4)
    box_text(d, (1360, 800), 'SO WHY NOT THIS?', F_LABEL, GREEN, a3, outline=GREEN)
    top_label(img, 'CHAPTER 4 · THE MYSTERY')
    return img

CAP13 = [(0, 4.5, 'Normally, iron left outside reacts with water and oxygen, and turns to rust.', ['water', 'oxygen,', 'rust.']),
         (4.5, 9, 'Rust is loose and flaky. It falls away, and the fresh metal underneath rusts in turn.', ['loose', 'flaky.', 'fresh']),
         (9, 11.5, 'So why has this pillar survived?', ['why', 'survived?'])]


def c14(t):
    img, d = new()
    k = ease(ramp(t, 0.3, 1.2))
    x0 = lerp(2000, 560, k)
    d.rectangle([x0, 140, x0 + 800, 780], fill=(236, 230, 214))
    d.text((x0 + 400, 220), '1912', font=F_HUGE, fill=(30, 30, 30), anchor='mm')
    d.line([x0 + 60, 300, x0 + 740, 300], fill=(60, 60, 60), width=3)
    d.text((x0 + 400, 350), 'FIRST SCIENTIFIC ANALYSIS', font=F_LABEL, fill=(20, 20, 20), anchor='mm')
    d.text((x0 + 400, 400), 'SIR ROBERT HADFIELD · METALLURGIST', font=F_SMALL, fill=(90, 90, 90), anchor='mm')
    for i in range(8):
        for c in range(2):
            w_ = 330 if (i + c) % 3 else 250
            d.rectangle([x0 + 60 + c * 360, 450 + i * 36, x0 + 60 + c * 360 + w_, 464 + i * 36], fill=(150, 145, 135))
    a = ramp(t, 5.5, 6.0)
    if a > 0:
        for i, yr in enumerate(('1920s', '1940s', '1960s', '1980s', '1990s')):
            aa = ramp(t, 5.5 + i * 0.4, 5.9 + i * 0.4)
            card(d, 1440, 180 + i * 120, 1760, 270 + i * 120, aa)
            text_c(d, (1600, 225 + i * 120), yr + ' ?', F_LABEL, A(CYAN, aa))
    top_label(img, 'THE FIRST STUDY')
    return img

CAP14 = [(0, 5.5, 'The first scientific analysis came in 1912, from the British metallurgist Sir Robert Hadfield.', ['1912,', 'Robert', 'Hadfield.']),
         (5.5, 9, 'Over the following decades, many explanations were put forward.', ['many', 'explanations'])]


THEO = [('DRY AIR?', 'Delhi is too dry to rust it', 0.2), ('PURE IRON?', 'unusually pure metal', 2.4),
        ('A COATING?', 'clarified butter rubbed on', 4.6)]


def c15(t):
    img, d = new()
    for i, (big, small, t0) in enumerate(THEO):
        a = ramp(t, t0, t0 + 0.4)
        if a <= 0:
            continue
        x = 400 + i * 560
        card(d, x - 240, 260, x + 240, 600, a)
        text_c(d, (x, 380), big, F_MED, A(WHITE, a))
        text_c(d, (x, 470), small, F_SMALL, A(GREY, a))
        s = ramp(t, 8.0 + i * 0.3, 8.4 + i * 0.3)
        if s > 0:
            d.line([x - 200, 300, lerp(x - 200, x + 200, s), lerp(300, 560, s)], fill=A(RED, 0.9), width=8)
    a = ramp(t, 8.6, 9.0)
    if a > 0:
        box_text(d, (W / 2, 720), "NONE OF THEM FULLY EXPLAINED IT", F_MED, RED, a)
    top_label(img, 'THEORIES')
    return img

CAP15 = [(0, 2.2, "Perhaps Delhi's air was simply too dry.", ['dry.']),
         (2.2, 4.4, 'Perhaps the iron was unusually pure.', ['pure.']),
         (4.4, 8, 'Some even suggested a coating, like clarified butter, rubbed onto the surface.', ['coating,', 'clarified', 'butter,']),
         (8, 10.5, 'None of these fully explained it.', ['None'])]


# ====================== CHAPTER 5 ======================
MC, MR = (560, 470), 300
rng16 = np.random.default_rng(12)
LATT = []
for gy in range(MC[1] - MR, MC[1] + MR + 1, 46):
    for gx in range(MC[0] - MR, MC[0] + MR + 1, 46):
        ox = 23 if ((gy - MC[1]) // 46) % 2 else 0
        x = gx + ox
        if math.hypot(x - MC[0], gy - MC[1]) < MR - 22:
            LATT.append((x, gy, rng16.random() < 0.09, rng16.uniform(0, 6.28)))


def c16(t):
    img, d = new()
    k = ease(ramp(t, 0.2, 1.0))
    r = MR * k
    if r > 2:
        d.ellipse([MC[0] - r, MC[1] - r, MC[0] + r, MC[1] + r], fill=(16, 20, 30), outline=(220, 220, 230), width=6)
        if k > 0.95:
            ap = ramp(t, 2.0, 2.6)
            for x, y, isP, ph in LATT:
                jx = 2 * math.sin(t * 6 + ph)
                if isP:
                    rr = 15 * ap
                    if rr > 0:
                        d.ellipse([x - rr + jx, y - rr, x + rr + jx, y + rr], fill=AMBER)
                else:
                    d.ellipse([x - 13 + jx, y - 13, x + 13 + jx, y + 13], fill=(120, 116, 112))
    d.text((MC[0], MC[1] + MR + 30), 'atoms not to scale', font=F_SMALL, fill=(110, 118, 130), anchor='mm')
    # bar chart: phosphorus content
    BX0, BY0, BH = 1060, 640, 380  # baseline y, height for 0.25 %
    a = ramp(t, 2.4, 2.8)
    if a > 0:
        d.line([BX0, BY0, 1820, BY0], fill=A(GREY, a), width=4)
        d.text((BX0, 200), 'PHOSPHORUS IN THE IRON', font=F_LABEL, fill=A(WHITE, a), anchor='ls')
        kb = ease(ramp(t, 2.6, 4.0))
        hlo, hhi = BH * 0.10 / 0.25 * kb, BH * kb
        d.rectangle([1130, BY0 - hhi, 1330, BY0 - hlo], fill=A(AMBER, 0.45 * a))
        d.rectangle([1130, BY0 - hlo, 1330, BY0], fill=A(AMBER, a))
        d.text((1230, BY0 - hhi - 20), '≈ 0.1–0.25 %', font=F_LABEL, fill=A(AMBER, a), anchor='ms')
        d.text((1230, BY0 + 40), 'THE PILLAR', font=F_SMALL, fill=A(WHITE, a), anchor='mm')
    a2 = ramp(t, 6.5, 6.9)
    if a2 > 0:
        hm = BH * 0.05 / 0.25 * ease(ramp(t, 6.5, 7.4))
        d.rectangle([1500, BY0 - hm, 1700, BY0], fill=A(CYAN, a2))
        d.text((1600, BY0 - hm - 20), '< 0.05 %', font=F_LABEL, fill=A(CYAN, a2), anchor='ms')
        d.text((1600, BY0 + 40), 'MODERN IRON', font=F_SMALL, fill=A(WHITE, a2), anchor='mm')
    a3 = ramp(t, 10.0, 10.4)
    if a3 > 0:
        box_text(d, (1440, 760), 'SULFUR: ALMOST NONE', F_LABEL, GREEN, a3, outline=GREEN)
    top_label(img, 'CHAPTER 5 · INSIDE THE METAL')
    return img

CAP16 = [(0, 2.5, 'The real clue was hidden inside the metal.', ['inside']),
         (2.5, 6.5, "The pillar's iron is rich in phosphorus: estimates range from about a tenth to a quarter of a percent.", ['phosphorus:', 'tenth', 'quarter']),
         (6.5, 10, 'Modern iron usually has less than a twentieth of a percent.', ['less', 'twentieth']),
         (10, 12.5, 'And the pillar contains almost no sulfur.', ['no', 'sulfur.'])]


def furnace_icon(d, cx, by, w, h, col):
    d.polygon([(cx - w / 2, by), (cx + w / 2, by), (cx + w * 0.3, by - h), (cx - w * 0.3, by - h)], fill=col)


def c17(t):
    img, d = new()
    d.line([W / 2, 150, W / 2, 800], fill=(50, 60, 80), width=3)
    # left: modern
    a = ramp(t, 2.5, 2.9)
    if a > 0:
        furnace_icon(d, 480, 700, 300, 420, A((90, 100, 120), a))
        text_c(d, (480, 180), 'MODERN BLAST FURNACE', F_LABEL, A(WHITE, a))
        k = ease(ramp(t, 3.0, 5.0))
        for i in range(8):
            yy = lerp(220, 520, k) + i * 12
            d.rectangle([380 + i * 26, yy, 396 + i * 26, yy + 14], fill=A((220, 220, 210), a))
        text_c(d, (480, 250), '+ LIMESTONE', F_SMALL, A((220, 220, 210), a))
        k2 = ease(ramp(t, 5.5, 7.5))
        for i in range(10):
            px = lerp(470, 720 + (i % 3) * 30, k2)
            py = lerp(500 + i * 12, 700 + (i // 3) * 20, k2)
            d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=A(AMBER, a))
        a2 = ramp(t, 7.0, 7.4)
        if a2 > 0:
            d.text((760, 770), 'P → SLAG', font=F_LABEL, fill=A(AMBER, a2), anchor='mm')
    # right: ancient
    b = ramp(t, 9.5, 9.9)
    if b > 0:
        furnace_icon(d, 1440, 700, 260, 360, A((110, 74, 52), b))
        text_c(d, (1440, 180), 'ANCIENT CHARCOAL FURNACE', F_LABEL, A(WHITE, b))
        text_c(d, (1440, 250), 'NO LIMESTONE', F_SMALL, A(RED, b))
        k3 = ease(ramp(t, 10.0, 12.0))
        r = 60 + 10 * k3
        d.ellipse([1440 - r, 640 - r * 0.6, 1440 + r, 640 + r * 0.6], fill=A((200, 140, 90), b))
        rng = np.random.default_rng(2)
        for i in range(10):
            ang = rng.uniform(0, 6.28); rr = rng.uniform(0, 1) * r * 0.8
            d.ellipse([1440 + rr * math.cos(ang) - 8, 640 + rr * 0.6 * math.sin(ang) - 8,
                       1440 + rr * math.cos(ang) + 8, 640 + rr * 0.6 * math.sin(ang) + 8], fill=A(AMBER, b))
        b2 = ramp(t, 11.5, 11.9)
        if b2 > 0:
            d.text((1440, 770), 'P STAYS IN THE IRON', font=F_LABEL, fill=A(AMBER, b2), anchor='mm')
    a0 = ramp(t, 0.2, 0.6) * (1 - ramp(t, 2.3, 2.6))
    box_text(d, (W / 2, 470), 'WHY SO MUCH PHOSPHORUS?', F_MED, WHITE, a0)
    top_label(img, 'HOW IT WAS SMELTED')
    return img

CAP17 = [(0, 2.5, 'Why so much phosphorus? Because of how the iron was made.', ['phosphorus?']),
         (2.5, 5.5, 'Modern blast furnaces add limestone…', ['limestone…']),
         (5.5, 9.5, '…which pulls most of the phosphorus out of the iron and into the waste slag.', ['phosphorus', 'slag.']),
         (9.5, 13, 'The ancient smiths used no limestone, so the phosphorus stayed in the metal.', ['no', 'limestone,', 'stayed'])]


# ====================== CHAPTER 6 ======================
def c18(t):
    img, d = new()
    for i in range(3):
        k = ease(ramp(t, 0.2 + i * 0.25, 1.0 + i * 0.25))
        x0 = lerp(2000, 540 + i * 24, k)
        y0 = 150 + i * 20
        d.rectangle([x0, y0, x0 + 800, y0 + 600], fill=(236 - 12 * (2 - i), 230 - 12 * (2 - i), 214 - 12 * (2 - i)))
    x0 = lerp(2000, 588, ease(ramp(t, 0.7, 1.5)))
    d.text((x0 + 400, 250), 'CURRENT SCIENCE · 2002', font=font('InterDisplay-Bold.otf', 52), fill=(30, 30, 30), anchor='mm')
    d.line([x0 + 60, 310, x0 + 740, 310], fill=(60, 60, 60), width=3)
    d.text((x0 + 400, 360), 'Growth kinetics of the protective', font=F_LABEL, fill=(20, 20, 20), anchor='mm')
    d.text((x0 + 400, 405), 'film of the Delhi iron pillar', font=F_LABEL, fill=(20, 20, 20), anchor='mm')
    d.text((x0 + 400, 460), 'R. BALASUBRAMANIAM · IIT KANPUR', font=F_SMALL, fill=(90, 90, 90), anchor='mm')
    for i in range(6):
        for c in range(2):
            w_ = 330 if (i + c) % 3 else 250
            d.rectangle([x0 + 60 + c * 360, 510 + i * 36, x0 + 60 + c * 360 + w_, 524 + i * 36], fill=(150, 145, 135))
    top_label(img, 'CHAPTER 6 · THE SHIELD')
    return img

CAP18 = [(0, 5.5, 'In 2002, metallurgist R. Balasubramaniam, of IIT Kanpur, published a detailed explanation.', ['2002,', 'Balasubramaniam,', 'IIT', 'Kanpur,'])]


MT = 640  # metal top in cross-sections


def c19(t):
    img, d = new()
    ph = (t * 0.5) % 1
    wet = ph < 0.5
    sky(d, (8, 12, 22), (22, 32, 52) if wet else (40, 38, 46), MT)
    if t > 7.0:
        if not wet:
            arr = to_arr(img)
            glow(arr, 1790, 160, 80, (255, 190, 90), 0.9)
            glow(arr, 1790, 160, 30, (255, 240, 200), 1.4)
            img = to_img(arr); d = ImageDraw.Draw(img, 'RGBA')
        else:
            rain(d, t, 1.0, 110, MT - 60)
    d.rectangle([0, MT, W, VB], fill=(70, 66, 64))
    for i in range(7):
        d.line([0, MT + 24 + i * 26, W, MT + 24 + i * 26], fill=(78, 74, 72), width=2)
    text_c(d, (W / 2, 770), 'IRON', F_MED, (200, 200, 205))
    rng = np.random.default_rng(3)
    # stage 1: ordinary rust (porous)
    r1 = ramp(t, 0.3, 2.5)
    rust_th = 70 * r1
    if r1 > 0:
        d.rectangle([0, MT - rust_th, W, MT], fill=(150, 70, 32))
        for x, y in zip(rng.uniform(0, W, 160), rng.uniform(0, 1, 160)):
            yy = MT - rust_th * y
            d.ellipse([x - 6, yy - 4, x + 6, yy + 4], fill=(70, 30, 14))
    # stage 2: phosphorus gathers + misawite
    ap = ramp(t, 3.0, 4.0)
    for x in rng.uniform(10, W - 10, 50):
        d.ellipse([x - 5, MT - 5, x + 5, MT + 5], fill=A(AMBER, ap))
    m = ramp(t, 4.0, 6.0)
    if m > 0:
        d.rectangle([0, MT - 14 * m, W, MT], fill=(70, 180, 225))
    am = ramp(t, 4.5, 4.9) * (1 - ramp(t, 9.0, 9.4))
    if am > 0:
        box_text(d, (520, MT - 190), 'MISAWITE  δ-FeOOH', F_MED, CYAN, am, outline=CYAN)
        d.line([520, MT - 140, 520, MT - 16], fill=A(CYAN, am), width=5)
    # stage 3: crystalline phosphate hexagons
    c3 = ramp(t, 8.0, 12.0)
    if c3 > 0:
        n = int(60 * c3)
        for i in range(n):
            x = 20 + i * 32
            yy = MT - 30
            pts = [(x + 12 * math.cos(a_), yy + 12 * math.sin(a_)) for a_ in np.linspace(0, 6.283, 7)[:-1]]
            d.polygon(pts, fill=(130, 230, 200), outline=(20, 80, 70))
    ac = ramp(t, 11.0, 11.4)
    if ac > 0:
        box_text(d, (W / 2, 260), 'IRON HYDROGEN PHOSPHATE HYDRATE', F_MED, GREEN, ac, outline=GREEN)
        text_c(d, (W / 2, 335), 'FePO₄ · H₃PO₄ · 4H₂O · crystalline, tightly packed', F_LABEL, A(WHITE, ac))
    if t > 7.0:
        box_text(d, (150, 170), 'WET' if wet else 'DRY', F_LABEL, CYAN if wet else AMBER, 1.0)
    d.text((W - 40, VB - 20), 'simplified, not to scale', font=F_SMALL, fill=(150, 150, 150), anchor='rs')
    top_label(img, 'HOW THE SHIELD GROWS')
    return img

CAP19 = [(0, 2.8, 'At first, the pillar rusted just like any iron.', ['rusted']),
         (2.8, 7, 'But phosphorus gathered at the surface, and helped form a thin, tight layer called misawite.', ['phosphorus', 'misawite.']),
         (7, 11, 'Then, with each cycle of rain and drying, phosphates in the rust turned crystalline…', ['rain', 'drying,', 'crystalline…']),
         (11, 15, '…sealing the surface with a compound called iron hydrogen phosphate hydrate.', ['sealing', 'iron', 'hydrogen', 'phosphate', 'hydrate.'])]


GX0, GX1, GY0, GY1 = 300, 1300, 760, 200


def c20(t):
    img, d = new()
    d.line([GX0, GY0, GX1, GY0], fill=GREY, width=4)
    d.line([GX0, GY0, GX0, GY1], fill=GREY, width=4)
    d.text((GX0 - 20, GY1 - 10), 'RUST RATE', font=F_SMALL, fill=GREY, anchor='lb')
    d.text((GX1, GY0 + 40), 'YEARS →', font=F_SMALL, fill=GREY, anchor='rm')
    YRS = 12

    def px(yr): return GX0 + (GX1 - GX0) * yr / YRS

    def rate(yr): return 0.08 + 0.92 * math.exp(-yr / 1.1)
    k = ramp(t, 0.5, 6.0)
    pts = [(px(q), GY0 - (GY0 - GY1 - 40) * rate(q)) for q in np.linspace(0, YRS * k, 120)]
    if len(pts) > 1:
        d.line(pts, fill=AMBER, width=7, joint='curve')
    x3 = px(3)
    a = ramp(t, 2.6, 3.0)
    if a > 0:
        for yy in range(GY1, GY0, 26):
            d.line([x3, yy, x3, yy + 14], fill=A(CYAN, a), width=4)
        d.text((x3 + 18, GY1 + 40), 'SHIELD IN PLACE', font=F_LABEL, fill=A(CYAN, a), anchor='lm')
        d.text((x3 + 18, GY1 + 85), '≈ 3 YEARS', font=F_LABEL, fill=A(WHITE, a), anchor='lm')
        d.text((x3, GY0 + 40), '3', font=F_SMALL, fill=A(WHITE, a), anchor='mm')
    a2 = ramp(t, 6.0, 6.4)
    text_c(d, (px(8.5), GY0 - 120), 'SLOWS TO A CRAWL', F_LABEL, A(GREEN, a2))
    a3 = ramp(t, 9.0, 9.4)
    if a3 > 0:
        card(d, 1360, 280, 1880, 640, a3, AMBER)
        text_c(d, (1620, 360), 'AFTER 1,600 YEARS', F_LABEL, A(WHITE, a3))
        text_c(d, (1620, 460), '≈ 1/20 mm', font('InterDisplay-Black.otf', 92), A(AMBER, a3))
        text_c(d, (1620, 560), 'thick (one estimate)', F_LABEL, A(GREY, a3))
    d.text((1840, 810), 'simplified diagram', font=F_SMALL, fill=(110, 118, 130), anchor='rm')
    top_label(img, 'FAST, THEN ALMOST STOPPED')
    return img

CAP20 = [(0, 4.5, 'According to the study, fast rusting lasted only about three years after the pillar was put up.', ['three', 'years']),
         (4.5, 8, 'After that, the protective layer grew incredibly slowly.', ['incredibly', 'slowly.']),
         (8, 13, 'By one estimate, in sixteen hundred years it has reached only about a twentieth of a millimetre.', ['sixteen', 'hundred', 'twentieth', 'millimetre.']),
         (13, 15, 'That is thinner than a sheet of paper.', ['thinner', 'paper.'])]


# ====================== CHAPTER 7 ======================
G21 = 560


def c21(t):
    img, d = new()
    sky(d, (6, 9, 18), (22, 30, 48), G21)
    d.rectangle([0, G21, W, VB], fill=(40, 34, 28))
    k = ease(ramp(t, 0.5, 3.0))
    lift = 200 * k
    pit = ramp(t, 0.2, 0.8)
    d.rectangle([840, G21, 1080, G21 + 240], fill=A((22, 18, 16), pit))
    # pillar (cropped view: lower part only)
    base = G21 + 220 - lift
    band(d, 960, base, 110, 76, 66)
    # buried part rusted
    rr = ramp(t, 4.0, 5.0)
    if rr > 0:
        rng = np.random.default_rng(8)
        d.rectangle([922, base - 220, 998, base], fill=A(RUST, rr * 0.9))
        for _ in range(60):
            x = rng.uniform(924, 996); y = rng.uniform(base - 218, base - 2); r = rng.uniform(4, 11)
            d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=A((120, 50, 20), rr))
    d.line([0, G21, W, G21], fill=(90, 80, 70), width=3)
    a = ramp(t, 0.6, 1.0)
    if a > 0:
        box_text(d, (400, 200), '1961', F_HUGE, WHITE, a)
        text_c(d, (400, 300), 'dug out for treatment', F_LABEL, A(GREY, a))
    a2 = ramp(t, 4.5, 4.9)
    if a2 > 0:
        d.line([1010, base - 110, 1180, base - 110], fill=A(RUST, a2), width=4)
        d.text((1200, base - 140), 'BURIED PART', font=F_LABEL, fill=A(WHITE, a2), anchor='lm')
        d.text((1200, base - 85), 'RUST UP TO 15 mm THICK', font=F_LABEL, fill=A(RUST, a2), anchor='lm')
        d.line([1010, 200, 1180, 200], fill=A(GREEN, a2), width=4)
        d.text((1200, 200), 'IN THE OPEN AIR: THIN SHIELD', font=F_LABEL, fill=A(GREEN, a2), anchor='lm')
    a3 = ramp(t, 9.5, 9.9)
    if a3 > 0:
        box_text(d, (W / 2, 770), 'NEVER DRIES → RUSTS', F_MED, AMBER, a3, outline=AMBER)
    top_label(img, 'CHAPTER 7 · SCARS')
    return img

CAP21 = [(0, 4, 'There is a striking clue underground. In 1961, the pillar was dug out for treatment.', ['underground.', '1961,']),
         (4, 9.5, 'Its buried base, always in damp soil, carried rust in places up to fifteen millimetres thick.', ['buried', 'fifteen', 'millimetres']),
         (9.5, 13.5, 'Underground, the iron never dried out, and it rusted much like ordinary iron.', ['never', 'dried', 'ordinary']),
         (13.5, 17, 'One chemist who examined it concluded it is vulnerable to rusting, like any other wrought iron.', ['vulnerable', 'wrought'])]


def c22(t):
    img, d = new()
    sky(d, (6, 9, 18), (26, 34, 54), VB)
    d.rectangle([0, 780, W, H], fill=(14, 15, 18))
    band(d, 1100, 780, 110, 150, 130)
    k = ramp(t, 2.0, 3.2)
    hit = t >= 3.2
    if 2.0 <= t < 3.2:
        bx = lerp(-60, 1030, k ** 1.4); by = lerp(420, 450, k)
        d.ellipse([bx - 26, by - 26, bx + 26, by + 26], fill=(30, 30, 34), outline=(90, 90, 100), width=3)
        for j in range(5):
            d.line([bx - 40 - j * 50, by - 2, bx - 30 - j * 50, by], fill=(200, 200, 220, 120 - j * 20), width=3)
    if hit:
        d.ellipse([1042, 422, 1102, 478], fill=(40, 38, 36))
        d.arc([1042, 422, 1102, 478], 200, 340, fill=(130, 124, 118), width=5)
    arr = to_arr(img)
    if hit:
        glow(arr, 1060, 450, 120, (255, 200, 120), 2.5 * math.exp(-(t - 3.2) * 4))
        arr += 50 * math.exp(-(t - 3.2) * 6)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.3, 0.7)
    if a > 0:
        d.line([1270, 780, 1270, 450], fill=A(AMBER, a), width=5)
        d.line([1250, 450, 1290, 450], fill=A(AMBER, a), width=5)
        d.text((1310, 615), '≈ 4 m', font=F_MED, fill=A(WHITE, a), anchor='lm')
    a2 = ramp(t, 4.5, 4.9)
    if a2 > 0:
        card(d, 1340, 180, 1840, 360, a2)
        text_c(d, (1590, 240), 'CANNONBALL', F_MED, A(RED, a2))
        text_c(d, (1590, 310), 'most likely 1739', F_LABEL, A(WHITE, a2))
    a3 = ramp(t, 9.5, 9.9)
    if a3 > 0:
        box_text(d, (480, 300), 'STILL STANDING', F_MED, GREEN, a3, outline=GREEN)
    top_label(img, 'A DENT FROM A CANNONBALL')
    return img

CAP22 = [(0, 2.5, 'About four metres up, there is a deep dent.', ['four', 'metres', 'dent.']),
         (2.5, 7.5, 'It was made by a cannonball fired at close range, most likely during the invasion of Delhi in 1739.', ['cannonball', '1739.']),
         (7.5, 10.5, 'The pillar took the hit, and it is still standing.', ['still', 'standing.'])]


def c23(t):
    img, d = new()
    sky(d, (8, 10, 22), (40, 46, 70), VB)
    d.rectangle([0, 790, W, H], fill=(14, 15, 18))
    d.rectangle([780, 772, 1140, 790], fill=(46, 46, 50))
    pillar(d, 960, 772, 450, 56, 42)
    # polished lower zone, from years of touching
    a0 = ramp(t, 0.5, 1.5)
    if a0 > 0:
        band(d, 960, 772, 640, 56, 54, (150, 140, 128), int(200 * a0))
    k = ease(ramp(t, 8.5, 10.0))
    for i, x in enumerate(range(700, 1221, 40)):
        if k <= 0 or i / 13 > k:
            break
        d.line([x, 790, x, 670], fill=(70, 74, 84), width=7)
    if k > 0:
        d.line([690, 680, lerp(690, 1230, k), 680], fill=(70, 74, 84), width=9)
        d.line([690, 740, lerp(690, 1230, k), 740], fill=(70, 74, 84), width=7)
    a = ramp(t, 9.0, 9.4)
    if a > 0:
        box_text(d, (1500, 500), '1997: A FENCE', F_MED, AMBER, a, outline=AMBER)
    a1 = ramp(t, 6.2, 6.6) * (1 - ramp(t, 8.6, 9.0))
    if a1 > 0:
        d.line([1000, 700, 1250, 640], fill=A(GREY, a1), width=3)
        d.text((1270, 630), 'WORN BY YEARS OF TOUCHING', font=F_LABEL, fill=A(WHITE, a1), anchor='lm')
    top_label(img, 'PROTECTED')
    return img

CAP23 = [(0, 4.5, 'A popular tradition challenged visitors to stand with their back to the pillar…', ['tradition', 'back']),
         (4.5, 6, '…and make their hands meet behind it.', ['hands', 'meet']),
         (6, 6, 'All that contact took its toll on the metal.', ['toll']),
         (8, 11, 'In 1997, a fence was put up to protect it.', ['1997,', 'fence'])]


# ====================== CHAPTER 8 ======================
def c24(t):
    img, d = new()
    # humidity dial
    cx, cy, R = 520, 520, 260
    a = ramp(t, 0.2, 0.6) * (1 - ramp(t, 8.6, 9.0))
    if a > 0:
        d.arc([cx - R, cy - R, cx + R, cy + R], 180, 360, fill=A((60, 70, 90), a), width=40)
        d.arc([cx - R, cy - R, cx + R, cy + R], 180 + 180 * 0.7, 360, fill=A(RED, a), width=40)
        for p in range(0, 101, 10):
            ang = math.radians(180 + 1.8 * p)
            d.line([cx + (R - 40) * math.cos(ang), cy + (R - 40) * math.sin(ang), cx + (R - 64) * math.cos(ang), cy + (R - 64) * math.sin(ang)],
                   fill=A(GREY, a), width=3)
        ang = math.radians(180 + 1.8 * 70)
        d.line([cx + (R - 80) * math.cos(ang), cy + (R - 80) * math.sin(ang), cx + (R + 40) * math.cos(ang), cy + (R + 40) * math.sin(ang)],
               fill=A(WHITE, a), width=5)
        d.text((cx + (R + 70) * math.cos(ang), cy + (R + 70) * math.sin(ang) - 10), '70%', font=F_LABEL, fill=A(WHITE, a), anchor='mm')
        p = 45 + 15 * math.sin(t * 0.8)
        ang2 = math.radians(180 + 1.8 * p)
        d.line([cx, cy, cx + (R - 70) * math.cos(ang2), cy + (R - 70) * math.sin(ang2)], fill=A(CYAN, a), width=10)
        d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=A(CYAN, a))
        text_c(d, (cx, cy + 70), 'HUMIDITY', F_LABEL, A(WHITE, a))
        card(d, 1000, 300, 1800, 520, a)
        text_c(d, (1400, 365), 'ABOVE ≈ 70%: RUST SPEEDS UP', F_LABEL, A(RED, a))
        text_c(d, (1400, 440), "DELHI: OFTEN DRIER", F_MED, A(CYAN, a))
    b = ramp(t, 9.0, 9.4) * (1 - ramp(t, 13.6, 14.0))
    if b > 0:
        card(d, 360, 260, 1560, 600, b, GREEN)
        text_c(d, (W / 2, 360), 'ANCIENT INDIAN IRON IN', F_MED, A(WHITE, b))
        text_c(d, (W / 2, 450), 'HUMID COASTAL REGIONS', F_MED, A(WHITE, b))
        text_c(d, (W / 2, 530), 'has also survived well', F_LABEL, A(GREEN, b))
    c = ramp(t, 14.0, 14.4)
    if c > 0:
        card(d, 260, 260, 1660, 620, c)
        text_c(d, (W / 2, 360), '“There is nothing mysterious', F_MED, A(WHITE, c))
        text_c(d, (W / 2, 450), 'about the iron pillar.”', F_MED, A(WHITE, c))
        text_c(d, (W / 2, 545), 'R. Balasubramaniam', F_LABEL, A(AMBER, c))
    top_label(img, 'CHAPTER 8 · STILL DEBATED')
    return img

CAP24 = [(0, 4, "Not everyone agrees on how much Delhi's fairly dry climate helps.", ['dry', 'climate']),
         (4, 6.5, 'Iron rusts much faster when humidity stays above about seventy percent…', ['seventy', 'percent…']),
         (6.5, 9, "…and Delhi's air is often drier than that.", ['drier']),
         (9, 14, 'But Balasubramaniam pointed out that ancient Indian iron in humid coastal regions has also survived well.', ['humid', 'coastal', 'survived']),
         (14, 18.5, 'For him, the metal itself matters most. In his words: there is nothing mysterious about the iron pillar.', ['metal', 'nothing', 'mysterious'])]


def c25(t):
    img, d = new()
    sky(d, (10, 12, 26), (70, 52, 50), 790)
    draw_stars(d, t, 0.6, ymax=500)
    d.rectangle([0, 790, W, H], fill=(14, 15, 18))
    d.rectangle([1170, 772, 1530, 790], fill=(46, 46, 50))
    for x in range(1090, 1611, 40):
        d.line([x, 790, x, 670], fill=(36, 38, 44), width=6)
    d.line([1080, 680, 1620, 680], fill=(36, 38, 44), width=8)
    d.line([1080, 740, 1620, 740], fill=(36, 38, 44), width=6)
    pillar(d, 1350, 772, 450, 56, 42)
    a = ramp(t, 0.4, 0.8) * (1 - ramp(t, 4.6, 5.0))
    if a > 0:
        card(d, 140, 260, 900, 520, a, CYAN)
        text_c(d, (520, 335), 'PHOSPHORIC IRON', F_MED, A(CYAN, a))
        text_c(d, (520, 410), 'studied today for', F_LABEL, A(WHITE, a))
        text_c(d, (520, 460), 'concrete reinforcement', F_LABEL, A(WHITE, a))
    a1 = ramp(t, 5.0, 5.4) * (1 - ramp(t, 10.6, 11.0))
    if a1 > 0:
        text_c(d, (560, 330), '1,600 YEARS', F_HUGE, A(WHITE, a1))
        text_c(d, (560, 450), 'and still teaching', F_MED, A(AMBER, a1))
    a2 = ramp(t, 11.0, 11.4)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(170 * a2)))
        text_c(d, (W / 2, 380), 'FOLLOW', F_HUGE, A(WHITE, a2))
        text_c(d, (W / 2, 500), 'for more unexplained history', F_MED, A(AMBER, a2))
    top_label(img, 'DELHI TODAY', 1 - a2)
    return img

CAP25 = [(0, 5, 'Today, researchers are studying phosphoric iron for uses like reinforcing concrete.', ['phosphoric', 'iron', 'concrete.']),
         (5, 8, 'It has outlasted rain, heat, a cannonball and sixteen centuries of visitors.', ['rain,', 'heat,', 'cannonball']),
         (8, 11, 'An ancient pillar, still teaching modern metallurgists how to beat rust.', ['ancient', 'rust.'])]


SCENES = [
    ('c01', c01, 11.5, CAP01), ('c02', c02, 5.5, CAP02), ('c03', c03, 8.0, CAP03), ('c04', c04, 13.5, CAP04),
    ('c05', c05, 8.0, CAP05), ('c06', c06, 9.0, CAP06), ('c07', c07, 10.5, CAP07), ('c08', c08, 11.0, CAP08),
    ('c09', c09, 11.5, CAP09), ('c10', c10, 9.5, CAP10), ('c11', c11, 8.5, CAP11), ('c12', c12, 6.0, CAP12),
    ('c13', c13, 12.0, CAP13), ('c14', c14, 9.5, CAP14), ('c15', c15, 11.0, CAP15), ('c16', c16, 13.0, CAP16),
    ('c17', c17, 13.5, CAP17), ('c18', c18, 6.0, CAP18), ('c19', c19, 15.5, CAP19), ('c20', c20, 15.5, CAP20),
    ('c21', c21, 17.5, CAP21), ('c22', c22, 11.0, CAP22), ('c23', c23, 11.5, CAP23), ('c24', c24, 19.0, CAP24),
    ('c25', c25, 13.0, CAP25),
]

SPOKEN = {
    'Most historians identify him as Chandragupta the Second, who ruled from about 375 to 415.':
        'Most historians identify him as Chandragupta the Second, who ruled from about three seventy-five to four fifteen.',
    'That puts the pillar at around the year 400, though the exact date is still debated.':
        'That puts the pillar at around the year four hundred, though the exact date is still debated.',
    'For a single iron object made around the year 400, that is an extraordinary feat.':
        'For a single iron object, made around the year four hundred, that is an extraordinary feat.',
    'The first scientific analysis came in 1912, from the British metallurgist Sir Robert Hadfield.':
        'The first scientific analysis came in nineteen twelve, from the British metallurgist Sir Robert Hadfield.',
    'In 2002, metallurgist R. Balasubramaniam, of IIT Kanpur, published a detailed explanation.':
        'In two thousand and two, metallurgist R. Balasubramaniam, of I.I.T. Kanpur, published a detailed explanation.',
    'But phosphorus gathered at the surface, and helped form a thin, tight layer called misawite.':
        'But phosphorus gathered at the surface, and helped form a thin, tight layer called mee-sah-wite.',
    'There is a striking clue underground. In 1961, the pillar was dug out for treatment.':
        'There is a striking clue underground. In nineteen sixty-one, the pillar was dug out for treatment.',
    'It was made by a cannonball fired at close range, most likely during the invasion of Delhi in 1739.':
        'It was made by a cannonball fired at close range, most likely during the invasion of Delhi in seventeen thirty-nine.',
    'In 1997, a fence was put up to protect it.': 'In nineteen ninety-seven, a fence was put up to protect it.',
    'The pillar stands in the Qutb Minar complex, in Mehrauli, in the south of Delhi.':
        'The pillar stands in the Kutub Minar complex, in Meh-row-lee, in the south of Delhi.',
    'The complex is a UNESCO World Heritage Site.': 'The complex is a UNESCO World Heritage Site.',
}


def _rain(tr, t0, t1, amp=0.14):
    n = tr.i(t1) - tr.i(t0)
    if n <= 0:
        return
    x = tr.norm(tr.bp(tr.rng.standard_normal(n), 1500, 7000))
    m = min(int(0.6 * 48000), n // 2)
    env = np.ones(n); env[:m] = np.linspace(0, 1, m); env[-m:] = np.linspace(1, 0, m)
    tr.add(t0, x * amp * env)
    tr.snaps(t0, t1, int((t1 - t0) * 30), amp * 0.5)


def SFX(tr, G):
    tr.wind([(0, 0.8), (G('c02', 0), 0.6), (G('c03', 0), 0.4), (G('c06', 0), 0.4), (G('c09', 0), 0.3),
             (G('c13', 0), 0.6), (G('c16', 0), 0.4), (G('c19', 0), 0.5), (G('c21', 0), 0.6), (G('c24', 0), 0.5),
             (G('c25', 0), 0.8), (G('c25', 12.0), 0.8), (G('c25', 13.0), 0.0)])
    _rain(tr, 0.0, G('c02', 5.0), 0.16)
    tr.boom(G('c01', 0.6), 0.5, 4.0)          # distant thunder
    tr.rumble(G('c01', 0.7), G('c01', 5.0), 0.22)
    tr.boom(G('c01', 7.5), 0.35, 3.5)
    tr.whoosh(G('c03', 0.2), G('c03', 4.0), 0.08, 300, 1400)
    tr.rumble(G('c04', 0.2), G('c04', 3.0), 0.15)
    tr.whoosh(G('c05', 0.2), G('c05', 1.6), 0.1, 300, 1500)
    tr.whoosh(G('c08', 4.5), G('c08', 6.5), 0.07, 300, 1200)
    tr.crackle(G('c09', 0.0), G('c12', 0.0), 0.22)
    for i in range(NL):
        tr.snaps(G('c10', 0.7 + i * 0.55), G('c10', 0.75 + i * 0.55), 2, 0.3)
    _rain(tr, G('c13', 0.0), G('c14', 0.2), 0.14)
    tr.whoosh(G('c14', 0.3), G('c14', 1.2), 0.1, 400, 2000)
    tr.whoosh(G('c18', 0.2), G('c18', 1.5), 0.1, 400, 2000)
    for c in range(5):
        a = G('c19', 7.0 + c * 2.0)
        _rain(tr, a, a + G('c19', 1.0) - G('c19', 0.0), 0.10)
    tr.rumble(G('c21', 0.5), G('c21', 3.2), 0.2)
    tr.whoosh(G('c22', 2.0), G('c22', 3.2), 0.18, 300, 2500)
    tr.boom(G('c22', 3.2), 0.6, 3.0)
    tr.snaps(G('c23', 8.5), G('c23', 10.0), 14, 0.2)
    _rain(tr, G('c24', 0.0), G('c24', 3.0), 0.06)
