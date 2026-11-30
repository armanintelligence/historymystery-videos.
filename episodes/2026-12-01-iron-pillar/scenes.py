"""Episode: The Iron Pillar of Delhi: 1,600 years without rusting.
Visuals: the pillar (as an object), rain and sky, a map, a forge diagram, a metal lattice,
a corrosion-layer cross-section, a graph. No people, animals or birds; the decorative capital
is drawn as plain geometric rings only."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

QUTB = (77.1855, 28.5245)
RED = (255, 90, 70)
IRON = (84, 78, 74)
RUST = (178, 84, 36)
GREEN = (120, 220, 140)

# ---------- shared helpers ----------
rngR = np.random.default_rng(5)
DROPS = np.c_[rngR.uniform(-100, W + 100, 260), rngR.uniform(0, 1150, 260), rngR.uniform(900, 1400, 260),
              rngR.uniform(24, 48, 260)]


def rain(d, t, a=1.0, ymin=0, ymax=1150, x0=-200, x1=W + 200):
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


def pillar(d, cx, base, h, wb, wt, tone=IRON, a=255):
    """The pillar: tapered shaft plus a geometric ringed capital. Returns the top y."""
    band(d, cx, base, base - h, wb, wt, tone, a)
    y, c = base - h, wt
    parts = [(0.22, 1.30, 1.30), (0.18, 1.10, 1.10)]
    # bell: a bulging stack of thin bands
    for k in range(8):
        s0, s1 = k / 8, (k + 1) / 8
        parts.append((0.11, 1.05 + 0.65 * math.sin(math.pi * s0 * 0.9), 1.05 + 0.65 * math.sin(math.pi * s1 * 0.9)))
    parts += [(0.2, 1.4, 1.4), (0.35, 1.0, 1.0), (0.18, 1.55, 1.55), (0.55, 1.25, 1.25)]
    for hh, m0, m1 in parts:
        band(d, cx, y, y - hh * c, c * m0, c * m1, tone, a, n=10)
        y -= hh * c
    return y


def sky(d, top=(6, 9, 18), bot=(28, 40, 66), y1=1100):
    for i in range(0, y1, 6):
        k = i / y1
        d.rectangle([0, i, W, i + 6], fill=tuple(int(lerp(a, b, k)) for a, b in zip(top, bot)))


def pin(d, x, y, t0, t, label=None):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    pr = 30 + 40 * ((t - t0) % 1.2) / 1.2
    pa = int(200 * a * (1 - ((t - t0) % 1.2) / 1.2))
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=AMBER + (pa,), width=4)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=AMBER + (int(255 * a),))
    if label:
        d.text((x + 34, y - 30), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='ls')


def box_text(d, xy, s, f, col, a=1.0, pad=(34, 18), outline=None):
    if a <= 0:
        return
    tw = d.textlength(s, font=f)
    bb = d.textbbox((0, 0), s, font=f)
    th = bb[3] - bb[1]
    x, y = xy
    d.rounded_rectangle([x - tw / 2 - pad[0], y - th / 2 - pad[1], x + tw / 2 + pad[0], y + th / 2 + pad[1]],
                        radius=18, fill=(0, 0, 0, int(170 * a)), outline=(outline + (int(255 * a),)) if outline else None,
                        width=5)
    text_c(d, (x, y), s, f, col + (int(255 * a),))


# ---------- S1: hook ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sky(d)
    d.rectangle([0, 1100, W, H], fill=(14, 15, 18))
    d.rectangle([380, 1080, 700, 1100], fill=(46, 46, 50))  # stone platform
    pillar(d, W / 2, 1080, 470, 54, 40)
    rain(d, t)
    arr = to_arr(img)
    f = math.exp(-max(t - 0.6, 0) * 5) if t >= 0.6 else 0
    arr += 70 * f
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 0.6, 1.0)
    text_c(d, (W / 2, 300), '1,600 YEARS', F_HUGE, WHITE + (int(255 * a),))
    a1 = ramp(t, 1.4, 1.8) * (1 - ramp(t, 4.4, 4.7))
    text_c(d, (W / 2, 410), 'OF RAIN', F_MED, CYAN + (int(255 * a1),))
    a2 = ramp(t, 4.7, 5.0)
    box_text(d, (W / 2, 410), 'NO RUST', F_MED, GREEN, a2, outline=GREEN)
    top_label(img, 'DELHI, INDIA', ramp(t, 0.2, 0.6))
    return img

CAPS1 = [(0.0, 4.6, 'In Delhi, an iron pillar has stood in the rain for 1,600 years…', ['iron', 'pillar', '1,600', 'years…']),
         (4.6, 8.0, "…and it still hasn't rusted.", ["hasn't", 'rusted.'])]


# ---------- S2: map ----------
def cam2(t):
    k = ease(ramp(t, 0.0, 3.4))
    s = math.exp(lerp(math.log(10), math.log(70), k))
    return Cam(lerp(80, QUTB[0], k), lerp(22, QUTB[1], k), s)


def s2(t):
    cam = cam2(t)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*QUTB)
    pin(d, x, y, 2.4, t, 'DELHI')
    a = ramp(t, 3.4, 3.8)
    box_text(d, (W / 2, 1000), 'MADE ABOUT 400 CE', F_MED, AMBER, a)
    top_label(img, 'QUTB MINAR COMPLEX · DELHI')
    return img

CAPS2 = [(0.0, 3.2, 'It stands in the Qutb Minar complex in Delhi,', ['Qutb', 'Minar', 'Delhi,']),
         (3.2, 6.0, 'and it was made around the year 400.', ['400.'])]


# ---------- S3: size ----------
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    G0, BASE, PX = 980, 1120, 100  # ground line, pillar foot, px per metre (7.2 m total)
    d.rectangle([0, G0, W, 1150], fill=(34, 30, 26))
    for i in range(6):
        d.line([0, G0 + 25 * i, W, G0 + 25 * i], fill=(44, 39, 34), width=2)
    k = ease(ramp(t, 0.2, 2.6))
    h_total = 7.2 * PX
    # draw shaft only as tall as revealed
    shaft = h_total * 0.88
    cap_h = h_total - shaft
    vis = h_total * k
    sub = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sub)
    pillar(sd, 440, BASE, shaft, 60, 44)
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).rectangle([0, BASE - vis, W, BASE + 2], fill=255)
    img.paste(sub, (0, 0), Image.composite(sub, Image.new('RGBA', (W, H), (0, 0, 0, 0)), mask))
    d = ImageDraw.Draw(img, 'RGBA')
    # buried part: soil tint over it
    d.rectangle([380, G0, 500, BASE + 4], fill=(34, 30, 26, 150))
    d.line([0, G0, W, G0], fill=(90, 80, 70), width=3)
    d.text((660, G0 + 70), 'BELOW GROUND', font=F_SMALL, fill=GREY, anchor='lm')
    # height bracket
    top = BASE - vis
    d.line([620, BASE, 620, top], fill=AMBER, width=5)
    d.line([600, BASE, 640, BASE], fill=AMBER, width=5)
    d.line([600, top, 640, top], fill=AMBER, width=5)
    m = 7.2 * k
    d.text((670, (BASE + top) / 2 - 40), f'{m:.1f} m', font=F_HUGE, fill=WHITE, anchor='lm')
    d.text((675, (BASE + top) / 2 + 45), 'TALL IN TOTAL', font=F_LABEL, fill=AMBER, anchor='lm')
    a = ramp(t, 3.4, 3.8)
    if a > 0:
        d.rounded_rectangle([600, 250, 1050, 420], radius=20, fill=(0, 0, 0, int(170 * a)), outline=CYAN + (int(255 * a),), width=4)
        tn = 6 * ease(ramp(t, 3.4, 4.6))
        text_c(d, (825, 315), f'≈ {tn:.0f} TONNES', F_MED, WHITE + (int(255 * a),))
        text_c(d, (825, 385), 'SOLID IRON', F_LABEL, CYAN + (int(255 * a),))
    top_label(img, 'HOW BIG?')
    return img

CAPS3 = [(0.0, 3.4, "It's over seven metres tall,", ['seven', 'metres']),
         (3.4, 6.5, 'and weighs about six tonnes.', ['six', 'tonnes.'])]


# ---------- S4: ordinary iron vs the pillar ----------
rng4 = np.random.default_rng(9)
BLOT = [(rng4.uniform(-55, 55), rng4.uniform(-250, 250), rng4.uniform(8, 26), rng4.uniform(0.4, 3.0)) for _ in range(70)]
FLAKE = [(rng4.uniform(-60, 60), rng4.uniform(-240, 240), rng4.uniform(2.0, 5.5), rng4.uniform(3, 7)) for _ in range(30)]


def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sky(d, (6, 9, 18), (20, 30, 50), 1150)
    d.rectangle([0, 1000, W, 1150], fill=(18, 18, 22))
    k = ease(ramp(t, 0.4, 3.0))
    bx, by = 300, 720
    col = tuple(int(lerp(a, b, k * 0.7)) for a, b in zip(IRON, RUST))
    band(d, bx, by + 260, by - 260, 120, 120, col)
    for ox, oy, r, t0 in BLOT:
        a = ramp(t, t0, t0 + 0.6)
        if a > 0:
            rc = (150 + int(40 * (r % 3)), 70, 30)
            d.ellipse([bx + ox - r, by + oy - r * 0.7, bx + ox + r, by + oy + r * 0.7], fill=rc + (int(230 * a),))
    for ox, oy, t0, v in FLAKE:
        if t > t0:
            yy = by + oy + (t - t0) ** 2 * 60 * v
            if yy < 1000:
                d.rectangle([bx + ox - 4, yy - 3, bx + ox + 4, yy + 3], fill=RUST + (220,))
    band(d, 780, 1000, 380, 64, 56)
    rain(d, t)
    a = ramp(t, 0.1, 0.5)
    text_c(d, (bx, 300), 'ORDINARY IRON', F_LABEL, WHITE + (int(255 * a),))
    text_c(d, (780, 300), 'THE PILLAR', F_LABEL, WHITE + (int(255 * a),))
    a2 = ramp(t, 2.0, 2.4)
    text_c(d, (bx, 1060), 'RUSTS', F_MED, RUST + (int(255 * a2),))
    a3 = ramp(t, 3.6, 4.0)
    text_c(d, (780, 1060), 'ALMOST NONE', F_MED, GREEN + (int(255 * a3),))
    top_label(img, 'LEFT IN THE RAIN')
    return img

CAPS4 = [(0.0, 3.4, 'Ordinary iron left in the rain turns to rust.', ['rust.']),
         (3.4, 6.0, 'This one has stayed almost rust-free.', ['almost', 'rust-free.'])]


# ---------- S5: forge welding ----------
NL = 12
LX0, LX1, LY, LH = 110, 970, 700, 74


def s5(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    # forge bed
    d.rectangle([0, 860, W, 1150], fill=(20, 16, 14))
    arr = to_arr(img)
    for x in range(80, W, 120):
        glow(arr, x + 20 * math.sin(t * 3 + x), 900, 70, (255, 110, 30), 0.35 + 0.1 * math.sin(t * 5 + x))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    lw = (LX1 - LX0) / NL
    sparks = []
    for i in range(NL):
        t0 = 0.4 + i * 0.5
        if t < t0:
            break
        slide = 1 - ease(ramp(t, t0, t0 + 0.3))
        x0 = LX0 + i * lw + slide * 160
        heat = math.exp(-max(t - t0 - 0.3, 0) * 1.1)
        col = tuple(int(lerp(c1, c2, heat)) for c1, c2 in zip(IRON, (255, 150, 60)))
        d.rounded_rectangle([x0, LY - LH / 2, x0 + lw + 2, LY + LH / 2], radius=10 if slide > 0.05 else 3, fill=col)
        if slide < 0.05 and t - t0 < 0.9:
            sparks.append((x0, LY, 1 - (t - t0 - 0.3) / 0.6))
    arr = to_arr(img)
    for x, y, k in sparks:
        if k > 0:
            glow(arr, x, y, 40, (255, 200, 120), 1.4 * k)
            glow(arr, x, y, 12, (255, 255, 230), 2.0 * k)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    a = ramp(t, 1.0, 1.4)
    text_c(d, (W / 2, 330), 'FORGE-WELDING', F_MED, WHITE + (int(255 * a),))
    text_c(d, (W / 2, 400), 'hot lumps hammered together', F_LABEL, AMBER + (int(255 * a),))
    a2 = ramp(t, 3.9, 4.3)
    box_text(d, (W / 2, 560), 'EACH LUMP ≈ 18–23 kg', F_LABEL, WHITE, a2, outline=AMBER)
    a3 = ramp(t, 5.0, 5.4)
    text_c(d, (W / 2, 820), '← BUILT LYING ON ITS SIDE →', F_LABEL, CYAN + (int(255 * a3),))
    top_label(img, 'HOW IT WAS MADE')
    return img

CAPS5 = [(0.0, 3.9, 'Smiths hammered it together from hot lumps of iron,', ['hammered', 'hot', 'lumps']),
         (3.9, 7.0, 'each about twenty kilograms.', ['twenty', 'kilograms.'])]


# ---------- S6: the long puzzle ----------
TX0, TX1, TY = 150, 930, 720


def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.6, 4.6))
    d.line([TX0, TY, TX1, TY], fill=(60, 70, 90), width=6)
    d.line([TX0, TY, lerp(TX0, TX1, k), TY], fill=CYAN, width=6)
    d.ellipse([TX0 - 16, TY - 16, TX0 + 16, TY + 16], fill=CYAN)
    text_c(d, (TX0 + 10, TY + 70), '1912', F_MED, WHITE)
    text_c(d, (TX0 + 10, TY + 125), 'FIRST STUDY', F_SMALL, GREY)
    ys = int(1912 + 90 * k)
    hx = lerp(TX0, TX1, k)
    d.ellipse([hx - 12, TY - 12, hx + 12, TY + 12], fill=WHITE)
    text_c(d, (W / 2, 330), str(ys), F_HUGE, WHITE)
    for (fx, fy, s, t0) in ((0.25, 560, 'DRY AIR?', 1.4), (0.52, 880, 'PURE IRON?', 2.3), (0.78, 560, 'A COATING?', 3.2)):
        a = ramp(t, t0, t0 + 0.3)
        if a > 0:
            x = lerp(TX0, TX1, fx)
            d.line([x, TY, x, fy + (30 if fy < TY else -30)], fill=(150, 160, 175, int(160 * a)), width=3)
            box_text(d, (x, fy), s, F_LABEL, WHITE, a)
    a = ramp(t, 4.6, 5.0)
    if a > 0:
        d.ellipse([TX1 - 18, TY - 18, TX1 + 18, TY + 18], fill=AMBER + (int(255 * a),))
        text_c(d, (TX1 - 20, TY + 70), '2002', F_MED, AMBER + (int(255 * a),))
    top_label(img, 'A 90-YEAR PUZZLE')
    return img

CAPS6 = [(0.0, 3.0, 'Scientists began studying it in 1912.', ['1912.']),
         (3.0, 6.0, 'For decades, nobody could agree why.', ['nobody', 'agree'])]


# ---------- S7: inside the metal ----------
MC, MR = (650, 760), 320
rng7 = np.random.default_rng(12)
LATT = []
for gy in range(MC[1] - MR, MC[1] + MR + 1, 48):
    for gx in range(MC[0] - MR, MC[0] + MR + 1, 48):
        ox = 24 if ((gy - MC[1]) // 48) % 2 else 0
        x = gx + ox
        if math.hypot(x - MC[0], gy - MC[1]) < MR - 22:
            LATT.append((x, gy, rng7.random() < 0.09, rng7.uniform(0, 6.28)))


def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    band(d, 150, 1150, 220, 170, 160)
    k = ease(ramp(t, 0.2, 1.0))
    r = MR * k
    if r > 2:
        d.line([235, 700, MC[0] - r * 0.98, MC[1] - r * 0.2], fill=(200, 200, 210, 150), width=3)
        d.line([235, 820, MC[0] - r * 0.98, MC[1] + r * 0.2], fill=(200, 200, 210, 150), width=3)
        d.rectangle([150, 700, 235, 820], outline=(220, 220, 230), width=3)
        d.ellipse([MC[0] - r, MC[1] - r, MC[0] + r, MC[1] + r], fill=(16, 20, 30), outline=(220, 220, 230), width=6)
        if k > 0.95:
            ap = ramp(t, 1.4, 2.0)
            for x, y, isP, ph in LATT:
                jx = 2 * math.sin(t * 6 + ph)
                if isP:
                    rr = 15 * ap
                    if rr > 0:
                        d.ellipse([x - rr + jx, y - rr, x + rr + jx, y + rr], fill=AMBER)
                else:
                    d.ellipse([x - 13 + jx, y - 13, x + 13 + jx, y + 13], fill=(120, 116, 112))
    # legend
    def legend(y, colr, label, sub, a, strike=False):
        if a <= 0:
            return
        d.ellipse([360, y - 16, 392, y + 16], fill=colr + (int(255 * a),))
        d.text((415, y), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='lm')
        d.text((1030, y), sub, font=F_LABEL, fill=(GREEN if not strike else RED) + (int(255 * a),), anchor='rm')
    a0 = ramp(t, 0.8, 1.2)
    if a0 > 0:
        d.rounded_rectangle([330, 230, 1050, 400], radius=20, fill=(0, 0, 0, int(160 * a0)))
    legend(270, (120, 116, 112), 'Fe  iron', 'most of it', a0)
    legend(318, AMBER, 'P  phosphorus', 'UNUSUALLY HIGH', ramp(t, 1.8, 2.2))
    legend(366, (220, 220, 60), 'S  sulfur', 'ALMOST NONE', ramp(t, 3.4, 3.8), strike=True)
    top_label(img, 'INSIDE THE METAL')
    return img

CAPS7 = [(0.0, 3.4, 'The clue: its iron is unusually rich in phosphorus,', ['phosphorus,']),
         (3.4, 6.5, 'and has almost no sulfur.', ['no', 'sulfur.'])]


# ---------- S8: the shield ----------
MT = 860  # metal top


def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    ph = (t * 0.55) % 1
    wet = ph < 0.5
    sky(d, (8, 12, 22), (22, 32, 52) if wet else (40, 38, 46), MT)
    if not wet:
        arr = to_arr(img)
        glow(arr, 880, 330, 110, (255, 190, 90), 0.9)
        glow(arr, 880, 330, 40, (255, 240, 200), 1.4)
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
    else:
        rain(d, t, 1.0, 220, MT)
    # metal
    d.rectangle([0, MT, W, 1150], fill=(70, 66, 64))
    for i in range(10):
        d.line([0, MT + 30 + i * 28, W, MT + 30 + i * 28], fill=(78, 74, 72), width=2)
    th = 4 + 30 * ease(ramp(t, 0.5, 6.0))
    d.rectangle([0, MT - th, W, MT], fill=(70, 180, 225))
    rngp = np.random.default_rng(3)
    ap = ramp(t, 0.5, 1.5)
    for x in rngp.uniform(10, W - 10, 40):
        d.ellipse([x - 5, MT - 5, x + 5, MT + 5], fill=AMBER + (int(255 * ap),))
    text_c(d, (W / 2, 1050), 'IRON', F_MED, (200, 200, 205))
    a = ramp(t, 3.8, 4.2)
    if a > 0:
        box_text(d, (W / 2, MT - th - 110), 'MISAWITE  δ-FeOOH', F_MED, CYAN, a, outline=CYAN)
        d.line([W / 2, MT - th - 60, W / 2, MT - th - 4], fill=CYAN + (int(255 * a),), width=5)
    lab = 'WET' if wet else 'DRY'
    box_text(d, (150, 290), lab, F_LABEL, CYAN if wet else AMBER, 1.0)
    top_label(img, 'THE SHIELD')
    return img

CAPS8 = [(0.0, 3.8, 'Rain and drying help the phosphorus grow a thin shield:', ['rain', 'drying', 'shield:']),
         (3.8, 7.5, 'a protective layer called misawite.', ['protective', 'misawite.'])]


# ---------- S9: the study ----------
GX0, GX1, GY0, GY1 = 190, 960, 1060, 520  # graph box (y0 bottom)


def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    a0 = ramp(t, 0.0, 0.4)
    d.rounded_rectangle([170, 240, 910, 400], radius=20, fill=(236, 230, 214, int(255 * a0)))
    text_c(d, (540, 295), 'CURRENT SCIENCE · 2002', F_LABEL, (30, 30, 30, int(255 * a0)))
    text_c(d, (540, 350), 'R. Balasubramaniam · IIT Kanpur', F_SMALL, (90, 80, 70, int(255 * a0)))
    d.line([GX0, GY0, GX1, GY0], fill=GREY, width=4)
    d.line([GX0, GY0, GX0, GY1], fill=GREY, width=4)
    d.text((GX0 - 20, GY1 + 10), 'RUST RATE', font=F_SMALL, fill=GREY, anchor='lb')
    d.text((GX1, GY0 + 40), 'YEARS →', font=F_SMALL, fill=GREY, anchor='rm')
    YRS = 12
    def px(yr): return GX0 + (GX1 - GX0) * yr / YRS
    def rate(yr): return 0.08 + 0.92 * math.exp(-yr / 1.1)
    k = ramp(t, 0.6, 6.0)
    pts = [(px(q), GY0 - (GY0 - GY1 - 40) * rate(q)) for q in np.linspace(0, YRS * k, 120)]
    if len(pts) > 1:
        d.line(pts, fill=AMBER, width=7, joint='curve')
    x3 = px(3)
    a = ramp(t, 3.0, 3.4)
    if a > 0:
        for yy in range(GY1, GY0, 26):
            d.line([x3, yy, x3, yy + 14], fill=CYAN + (int(255 * a),), width=4)
        d.text((x3 + 18, GY1 + 60), 'SHIELD FORMS', font=F_LABEL, fill=CYAN + (int(255 * a),), anchor='lm')
        d.text((x3 + 18, GY1 + 105), '≈ 3 YEARS', font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='lm')
        d.text((x3, GY0 + 40), '3', font=F_SMALL, fill=WHITE + (int(255 * a),), anchor='mm')
    a2 = ramp(t, 5.6, 6.0)
    text_c(d, (px(8.5), GY0 - 120), 'SLOWS TO A CRAWL', F_LABEL, GREEN + (int(255 * a2),))
    d.text((GX0, 1135), 'simplified diagram', font=F_SMALL, fill=(110, 118, 130), anchor='lm')
    top_label(img, 'SOLVED IN 2002')
    return img

CAPS9 = [(0.0, 4.4, 'A 2002 study at IIT Kanpur found it rusts fast for about three years,', ['2002', 'IIT', 'Kanpur', 'three', 'years,']),
         (4.4, 8.0, 'until the shield forms. Then rusting slows to a crawl.', ['shield', 'crawl.'])]


# ---------- S10: still debated + end ----------
def s10(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sky(d, (10, 12, 26), (70, 52, 50))
    draw_stars(d, t, 0.6, ymax=600)
    d.rectangle([0, 1100, W, H], fill=(14, 15, 18))
    d.rectangle([380, 1080, 700, 1100], fill=(46, 46, 50))
    # protective fence (railings)
    for x in range(300, 781, 40):
        d.line([x, 1100, x, 990], fill=(36, 38, 44), width=6)
    d.line([290, 1000, 790, 1000], fill=(36, 38, 44), width=8)
    d.line([290, 1050, 790, 1050], fill=(36, 38, 44), width=6)
    pillar(d, W / 2, 1080, 470, 54, 40)
    a = ramp(t, 0.4, 0.8) * (1 - ramp(t, 3.7, 4.0))
    box_text(d, (W / 2, 330), 'DRY AIR HELPS TOO?', F_MED, WHITE, a)
    a1 = ramp(t, 1.8, 2.2) * (1 - ramp(t, 3.7, 4.0))
    text_c(d, (W / 2, 440), 'STILL DEBATED', F_MED, AMBER + (int(255 * a1),))
    top_label(img, 'DELHI TODAY', 1 - ramp(t, 3.7, 4.0))
    a2 = ramp(t, 4.0, 4.4)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(160 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS10 = [(0.0, 4.0, "Delhi's fairly dry air may help too. How much is still debated.", ['dry', 'air', 'debated.'])]


SCENES = [
    ('s01', s1, 8.0, CAPS1),
    ('s02', s2, 6.0, CAPS2),
    ('s03', s3, 6.5, CAPS3),
    ('s04', s4, 6.0, CAPS4),
    ('s05', s5, 7.0, CAPS5),
    ('s06', s6, 6.0, CAPS6),
    ('s07', s7, 6.5, CAPS7),
    ('s08', s8, 7.5, CAPS8),
    ('s09', s9, 8.0, CAPS9),
    ('s10', s10, 7.0, CAPS10),
]

SPOKEN = {
    'In Delhi, an iron pillar has stood in the rain for 1,600 years…':
        'In Delhi, an iron pillar has stood in the rain for sixteen hundred years...',
    'and it was made around the year 400.': 'and it was made around the year four hundred.',
    'Scientists began studying it in 1912.': 'Scientists began studying it in nineteen twelve.',
    'A 2002 study at IIT Kanpur found it rusts fast for about three years,':
        'A two thousand and two study at I.I.T. Kanpur found it rusts fast for about three years,',
    'a protective layer called misawite.': 'a protective layer called mee-sah-wite.',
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
    tr.wind([(0, 0.8), (G('s02', 0), 0.6), (G('s03', 0), 0.4), (G('s05', 0), 0.3), (G('s06', 0), 0.6),
             (G('s07', 0), 0.4), (G('s08', 0), 0.5), (G('s09', 0), 0.5), (G('s10', 0), 0.8),
             (G('s10', 6.5), 0.8), (G('s10', 7.0), 0.0)])
    _rain(tr, 0.0, G('s02', 0.4), 0.16)
    tr.boom(G('s01', 0.6), 0.55, 4.0)          # distant thunder
    tr.rumble(G('s01', 0.7), G('s01', 5.0), 0.25)
    tr.whoosh(G('s02', 0.2), G('s02', 3.4), 0.08, 300, 1400)
    tr.rumble(G('s03', 0.2), G('s03', 2.8), 0.15)
    _rain(tr, G('s04', 0.0), G('s05', 0.2), 0.14)
    tr.crackle(G('s05', 0.0), G('s06', 0.1), 0.22)
    for i in range(NL):
        tr.snaps(G('s05', 0.7 + i * 0.5), G('s05', 0.75 + i * 0.5), 2, 0.3)
    tr.whoosh(G('s07', 0.2), G('s07', 1.0), 0.06, 400, 1600)
    for c in range(5):
        a, b = G('s08', c / 0.55), G('s08', c / 0.55 + 0.5 / 0.55)
        _rain(tr, a, b, 0.10)
