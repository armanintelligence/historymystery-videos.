"""Episode: How the Library of Alexandria was really lost.
Visuals: buildings, scrolls, ships, harbour, maps, sea, timeline. No people, animals or birds."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

ALEX = (29.92, 31.20)
STONE = (58, 68, 90)
STONE_LIT = (92, 104, 130)
PAPER = (214, 196, 150)
ROD = (120, 88, 58)
HULL = (96, 66, 42)
SAIL = (220, 208, 180)
RED = (255, 90, 70)


# ---------- shared drawing helpers ----------
def sky(d, top=(4, 6, 13), bot=(14, 24, 51), y1=1100):
    for i in range(0, y1, 6):
        k = i / y1
        d.rectangle([0, i, W, i + 6], fill=tuple(int(lerp(a, b, k)) for a, b in zip(top, bot)))


def temple(d, cx, base, w, h, col=STONE, lit=STONE_LIT, cols=8, fallen=(), tilt=None):
    """Greek-style library facade: steps, columns, beam, pediment."""
    d.rectangle([cx - w / 2 - 30, base - 18, cx + w / 2 + 30, base], fill=lit)
    d.rectangle([cx - w / 2 - 15, base - 36, cx + w / 2 + 15, base - 18], fill=col)
    top = base - 36 - h
    d.rectangle([cx - w / 2, base - 36 - 30, cx + w / 2, base - 36], fill=(20, 26, 38))  # dark interior
    d.rectangle([cx - w / 2, top, cx + w / 2, base - 36], fill=(16, 21, 32))
    cw = w / (cols * 1.9)
    for i in range(cols):
        x = cx - w / 2 + cw / 2 + i * (w - cw) / (cols - 1)
        if i in fallen:
            continue
        if tilt is not None and i == tilt[0]:
            a = tilt[1]
            c_, s_ = math.cos(a), math.sin(a)
            pts = [(-cw / 2, 0), (cw / 2, 0), (cw / 2, -h), (-cw / 2, -h)]
            d.polygon([(x + px * c_ - py * s_, base - 36 + px * s_ + py * c_) for px, py in pts], fill=lit)
            continue
        d.rectangle([x - cw / 2, top, x + cw / 2, base - 36], fill=lit)
        d.rectangle([x - cw / 2 - 6, top, x + cw / 2 + 6, top + 14], fill=col)
    d.rectangle([cx - w / 2 - 20, top - 40, cx + w / 2 + 20, top], fill=col)
    d.polygon([(cx - w / 2 - 30, top - 40), (cx + w / 2 + 30, top - 40), (cx, top - 40 - h * 0.38)], fill=lit)
    d.polygon([(cx - w / 2 + 20, top - 50), (cx + w / 2 - 20, top - 50), (cx, top - 40 - h * 0.38 + 18)], fill=col)
    return top


def scroll_icon(d, x, y, s, a=255, paper=PAPER):
    d.rounded_rectangle([x - 22 * s, y - 9 * s, x + 22 * s, y + 9 * s], radius=4 * s, fill=paper + (a,))
    for ex in (-1, 1):
        d.ellipse([x + ex * 24 * s - 5 * s, y - 12 * s, x + ex * 24 * s + 5 * s, y + 12 * s], fill=ROD + (a,))


def ship(d, x, y, s, tilt=0.0, sail=True, hull=HULL):
    c_, s_ = math.cos(tilt), math.sin(tilt)
    def P(px, py):
        return (x + (px * c_ - py * s_) * s, y + (px * s_ + py * c_) * s)
    d.polygon([P(-90, -10), P(90, -10), P(70, 22), P(-70, 22)], fill=hull)
    d.polygon([P(-90, -10), P(-110, -30), P(-80, -10)], fill=hull)
    d.line([P(0, -10), P(0, -140)], fill=(70, 50, 34), width=max(int(5 * s), 2))
    if sail:
        d.polygon([P(-55, -128), P(55, -128), P(50, -40), P(-50, -40)], fill=SAIL)


def flame(d, x, base, h, t, seed=0):
    f = 0.75 + 0.25 * math.sin(t * 9 + seed * 1.7) * math.sin(t * 5.3 + seed)
    hh = h * f
    w = h * 0.32
    sway = 10 * math.sin(t * 6 + seed)
    d.polygon([(x - w, base), (x + w, base), (x + sway, base - hh)], fill=(255, 110, 40, 210))
    d.polygon([(x - w * 0.55, base), (x + w * 0.55, base), (x + sway * 0.6, base - hh * 0.6)], fill=(255, 200, 90, 230))


def pin(d, x, y, t0, t, label=None, side='r'):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    q = ((t - t0) % 1.2) / 1.2
    pr = 30 + 40 * q
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=AMBER + (int(200 * a * (1 - q)),), width=4)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=AMBER + (int(255 * a),))
    if label:
        if side == 'r':
            d.text((x + 34, y), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='lm')
        else:
            d.text((x - 34, y), label, font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='rm')


# ---------- S1: hook ----------
def s1(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    sky(d)
    draw_stars(d, t, 0.8, ymax=700)
    d.rectangle([0, 1080, W, H], fill=(5, 7, 12))
    temple(d, 540, 1080, 700, 300)
    arr = to_arr(img)
    fk = ramp(t, 0.2, 1.2) * (1 - ramp(t, 3.6, 5.0))
    if fk > 0:
        glow(arr, 540, 1060, 420, (255, 110, 40), 0.9 * fk)
        glow(arr, 540, 1000, 200, (255, 170, 80), 0.5 * fk)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    if fk > 0:
        for i, x in enumerate(range(150, 950, 46)):
            flame(d, x, 1082, (90 + 70 * abs(math.sin(i * 1.3))) * fk, t, i)
    a = ramp(t, 1.0, 1.4)
    if a > 0:
        text_c(d, (W / 2, 400), 'ONE GREAT FIRE?', F_MED, WHITE + (int(255 * a),))
    a2 = ramp(t, 3.6, 3.9)
    if a2 > 0:
        tw = d.textlength('ONE GREAT FIRE?', font=F_MED)
        d.line([W / 2 - tw / 2 - 20, 404, W / 2 - tw / 2 - 20 + (tw + 40) * a2, 404], fill=RED + (255,), width=10)
    a3 = ramp(t, 5.4, 5.8)
    if a3 > 0:
        text_c(d, (W / 2, 520), 'WHAT REALLY HAPPENED?', F_LABEL, AMBER + (int(255 * a3),))
    top_label(img, "ALEXANDRIA'S GREAT LIBRARY", ramp(t, 0.1, 0.5))
    return img

CAPS1 = [(0, 5, "The greatest library of the ancient world wasn't lost in one great fire.", ['greatest', 'library', 'one', 'great', 'fire.']),
         (5, 8.5, 'So what really happened?', ['really', 'happened?'])]


# ---------- S2: map zoom ----------
def cam2(t):
    k = ease(ramp(t, 0.2, 3.0))
    s = math.exp(lerp(math.log(24), math.log(140), k))
    return Cam(lerp(20, ALEX[0], k), lerp(35.5, ALEX[1] - 1.2 * k, k), s)

def s2(t):
    cam = cam2(t)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    x, y = cam.xy(*ALEX)
    pin(d, x, y, 2.8, t, 'ALEXANDRIA', 'l')
    a = ramp(t, 3.6, 4.1)
    if a > 0:
        # small library icon south of the pin
        d.rounded_rectangle([x - 150, y + 90, x + 150, y + 290], radius=20, fill=(7, 11, 20, int(200 * a)))
        for i in range(5):
            cx = x - 100 + i * 50
            d.rectangle([cx - 10, y + 170, cx + 10, y + 255], fill=STONE_LIT + (int(255 * a),))
        d.polygon([(x - 130, y + 170), (x + 130, y + 170), (x, y + 115)], fill=STONE_LIT + (int(255 * a),))
        d.rectangle([x - 130, y + 255, x + 130, y + 268], fill=STONE_LIT + (int(255 * a),))
    top_label(img, 'EGYPT · ABOUT 2,300 YEARS AGO')
    return img

CAPS2 = [(0, 6, "About 2,300 years ago, Egypt's Greek kings built a great library in Alexandria.", ['2,300', 'library', 'Alexandria.'])]


# ---------- S3: scrolls ----------
COLS3, ROWS3 = 11, 14
def s3(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.3, 3.6))
    total = COLS3 * ROWS3
    shown = k * total
    for r in range(ROWS3):
        for c in range(COLS3):
            i = r * COLS3 + c
            if i < shown:
                a = int(255 * min(shown - i, 1))
                x = 540 + (c - (COLS3 - 1) / 2) * 88 + (22 if r % 2 else 0)
                y = 430 + r * 50
                scroll_icon(d, x, y, 1.45, a)
    n = int(round(400_000 * k, -3))
    text_c(d, (W / 2, 305), f'{n:,}', F_HUGE, WHITE)
    text_c(d, (W / 2, 1140), 'SCROLLS · ESTIMATES VARY', F_LABEL, AMBER)
    top_label(img, 'THE COLLECTION', 1)
    return img

CAPS3 = [(0, 5, 'It may have held as many as 400,000 scrolls.', ['400,000', 'scrolls.'])]


# ---------- S4: ships' books ----------
SEA4 = 820
def harbour_bg(d, night=False):
    if night:
        sky(d, (4, 6, 13), (16, 22, 44), SEA4)
    else:
        sky(d, (10, 18, 40), (34, 60, 98), SEA4)
    d.rectangle([0, SEA4, W, 1160], fill=(14, 34, 58))
    for i in range(10):
        y = SEA4 + 20 + i * 34
        d.line([0, y, W, y], fill=(24, 50, 80), width=2)
    # quay and library on the left
    d.rectangle([0, SEA4 - 30, 330, 1160], fill=(44, 50, 64))
    d.rectangle([0, SEA4 - 30, 330, SEA4 - 18], fill=(70, 78, 96))
    d.rectangle([0, 1160, W, H], fill=BG)

def s4(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    harbour_bg(d)
    temple(d, 165, SEA4 - 30, 230, 170, cols=5)
    k = ease(ramp(t, 0.0, 2.2))
    sx = lerp(1250, 640, k)
    bob = 6 * math.sin(t * 2.2)
    ship(d, sx, SEA4 + 10 + bob, 1.3)
    # original scroll: ship -> library
    a1 = ramp(t, 2.3, 4.3)
    if 0 < a1 < 1 or (a1 >= 1 and t < 6.5):
        e = ease(a1)
        x = lerp(sx, 165, e); y = lerp(SEA4 - 60, 520, e) - 160 * math.sin(math.pi * e)
        scroll_icon(d, x, y, 1.6)
        if a1 < 1:
            d.text((x, y - 44), 'ORIGINAL', font=F_SMALL, fill=AMBER, anchor='ms')
    # copy scroll: library -> ship
    a2 = ramp(t, 4.6, 6.4)
    if a2 > 0:
        e = ease(a2)
        x = lerp(165, sx, e); y = lerp(520, SEA4 - 60, e) - 160 * math.sin(math.pi * e)
        scroll_icon(d, x, y, 1.6, 255, (170, 220, 240))
        d.text((x, y - 44), 'COPY', font=F_SMALL, fill=CYAN, anchor='ms')
    if a1 >= 1:
        text_c(d, (W / 2 + 120, 330), 'ORIGINAL KEPT', F_LABEL, AMBER + (int(255 * ramp(t, 4.3, 4.6)),))
    top_label(img, 'THE HARBOUR')
    return img

CAPS4 = [(0, 6.5, 'Books on arriving ships were seized and copied, an ancient writer claims.', ['ships', 'seized', 'copied,'])]


# ---------- S5: scholars expelled ----------
DESTS = [(23.73, 37.98), (28.2, 36.4), (33.0, 35.0), (25.2, 35.2)]
def s5(t):
    cam = Cam(27.5, 34.2, 46)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    ax, ay = cam.xy(*ALEX)
    for j, (lo, la) in enumerate(DESTS):
        bx, by = cam.xy(lo, la)
        k = ease(ramp(t, 0.9 + j * 0.25, 3.6 + j * 0.25))
        L = math.dist((ax, ay), (bx, by))
        n = int(L * k // 24)
        for q in range(n):
            q0, q1 = q * 24 / L, (q * 24 + 13) / L
            d.line([lerp(ax, bx, q0), lerp(ay, by, q0), lerp(ax, bx, q1), lerp(ay, by, q1)], fill=AMBER, width=6)
        if k > 0:
            hx, hy = lerp(ax, bx, k), lerp(ay, by, k)
            d.ellipse([hx - 11, hy - 11, hx + 11, hy + 11], fill=(255, 220, 150))
    lit = 1 - ramp(t, 1.0, 4.0)
    col = tuple(int(lerp(60, 255, lit * f)) for f in (1, 0.85, 0.5))
    d.ellipse([ax - 20, ay - 20, ax + 20, ay + 20], fill=col, outline=WHITE, width=3)
    a = ramp(t, 0.2, 0.6)
    text_c(d, (W / 2, 330), 'SCHOLARS EXPELLED', F_MED, WHITE + (int(255 * a),))
    text_c(d, (W / 2, 1120), 'ALEXANDRIA', F_LABEL, WHITE)
    top_label(img, 'AROUND 145 BC')
    return img

CAPS5 = [(0, 5.5, "Around 145 BC, a king drove out the library's foreign scholars.", ['145', 'BC,', 'drove', 'out', 'scholars.'])]


# ---------- S6: Caesar's fire ----------
SHIPS6 = [(560, 0.95), (760, 1.05), (960, 0.9)]
def s6(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    harbour_bg(d, night=True)
    # warehouses on the quay
    for x in (30, 130, 230):
        d.rectangle([x, SEA4 - 110, x + 85, SEA4 - 30], fill=(70, 62, 52))
        d.polygon([(x - 6, SEA4 - 110), (x + 91, SEA4 - 110), (x + 42, SEA4 - 145)], fill=(88, 70, 52))
    for x, s in SHIPS6:
        ship(d, x, SEA4 + 10 + 5 * math.sin(t * 2 + x), s, sail=False, hull=(60, 42, 30))
    arr = to_arr(img)
    for j, (x, s) in enumerate(SHIPS6):
        k = ramp(t, 0.6 + j * 0.4, 1.4 + j * 0.4)
        if k > 0:
            glow(arr, x, SEA4 - 40, 130, (255, 110, 40), 0.9 * k)
    kq = ramp(t, 3.0, 4.6)
    if kq > 0:
        glow(arr, 160, SEA4 - 90, 230, (255, 110, 40), 1.0 * kq)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for j, (x, s) in enumerate(SHIPS6):
        k = ramp(t, 0.6 + j * 0.4, 1.4 + j * 0.4)
        if k > 0:
            for m in range(4):
                flame(d, x - 60 + m * 40, SEA4 + 2, (60 + 30 * (m % 2)) * k * s, t, j * 4 + m)
    if kq > 0:
        for m in range(7):
            flame(d, 30 + m * 44, SEA4 - 28, (90 + 40 * (m % 3)) * kq, t, 30 + m)
    a = ramp(t, 5.6, 6.0)
    if a > 0:
        d.rounded_rectangle([170, 270, 910, 470], radius=22, fill=(0, 0, 0, int(170 * a)))
        text_c(d, (W / 2, 335), '40,000 SCROLLS?', F_MED, AMBER + (int(255 * a),))
        text_c(d, (W / 2, 420), 'ancient writers disagree', F_LABEL, WHITE + (int(255 * a),))
    top_label(img, "48 BC · CAESAR'S FIRE")
    return img

CAPS6 = [(0, 5, "In 48 BC, Caesar's forces set fire to ships in the harbour.", ['48', 'BC,', 'Caesar\'s', 'fire']),
         (5, 10, 'One Roman writer said 40,000 scrolls burned. Others disagree.', ['40,000', 'disagree.'])]


# ---------- S7: decline under Rome, sieges ----------
def s7(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    dim = 1 - 0.45 * ramp(t, 0.5, 4.0)
    sky(d, (4, 6, 13), (int(14 * dim), int(24 * dim), int(51 * dim)))
    d.rectangle([0, 1080, W, H], fill=(5, 7, 12))
    tilt = None; fallen = ()
    if t > 4.6:
        e = ease(ramp(t, 4.6, 5.6))
        tilt = (5, e * 1.45)
    if t > 5.6:
        fallen = (5,)
        tilt = None
    col = tuple(int(c * dim) for c in STONE); lit = tuple(int(c * dim) for c in STONE_LIT)
    temple(d, 540, 1080, 700, 300, col, lit, fallen=fallen, tilt=tilt)
    if t > 5.6:
        x = 540 - 350 + (700 / 15.2) / 2 + 5 * (700 - 700 / 15.2) / 7
        d.rectangle([x, 1030, x + 290, 1044], fill=lit)
    # funding bar
    k = 1 - 0.85 * ease(ramp(t, 0.5, 4.0))
    a = 1 - ramp(t, 4.0, 4.4)
    if a > 0:
        d.text((150, 330), 'FUNDING', font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='lm')
        d.rounded_rectangle([150, 370, 930, 420], radius=12, outline=GREY + (int(255 * a),), width=3)
        d.rounded_rectangle([156, 376, 156 + 768 * k, 414], radius=9, fill=AMBER + (int(255 * a),))
        d.text((150, 470), 'PRESTIGE', font=F_LABEL, fill=WHITE + (int(255 * a),), anchor='lm')
        d.rounded_rectangle([150, 510, 930, 560], radius=12, outline=GREY + (int(255 * a),), width=3)
        d.rounded_rectangle([156, 516, 156 + 768 * max(k - 0.05, 0.06), 554], radius=9, fill=CYAN + (int(255 * a),))
    if t > 4.2:
        arr = to_arr(img)
        for j, tb in enumerate((4.3, 5.0, 5.8)):
            if t > tb:
                f = math.exp(-(t - tb) * 1.8)
                glow(arr, 200 + j * 330, 1000, 260, (255, 100, 40), 1.1 * f)
        glow(arr, 540, 1080, 600, (150, 40, 20), 0.5 * ramp(t, 4.2, 5.0))
        img = to_img(arr)
        d = ImageDraw.Draw(img, 'RGBA')
        a2 = ramp(t, 4.4, 4.8)
        text_c(d, (W / 2, 400), 'BESIEGED & SACKED', F_MED, RED + (int(255 * a2),))
        top_label(img, 'LATE 200s AD', a2)
    else:
        top_label(img, 'UNDER ROMAN RULE', 1 - ramp(t, 4.0, 4.2))
    return img

CAPS7 = [(0, 4.2, 'Under Rome, money and prestige drained away.', ['money', 'prestige', 'drained']),
         (4.2, 8.5, 'In the late 200s AD, Alexandria was besieged and sacked.', ['besieged', 'sacked.'])]


# ---------- S8: tsunami 365 ----------
CITY8 = [(40, 150, 160), (170, 120, 210), (300, 160, 140), (480, 130, 190), (620, 150, 150)]
def s8(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    sky(d, (6, 10, 20), (22, 34, 60), 1150)
    ground = 1000
    d.rectangle([0, ground, 780, 1160], fill=(44, 40, 34))
    # buildings
    for x, w, h in CITY8:
        d.rectangle([x, ground - h, x + w, ground], fill=(64, 72, 92))
        d.rectangle([x - 6, ground - h - 12, x + w + 6, ground - h], fill=(84, 94, 118))
        for c in range(3):
            cx = x + 20 + c * (w - 40) / 2
            d.rectangle([cx - 7, ground - h + 30, cx + 7, ground - 10], fill=(48, 54, 70))
    # sea level
    base = 1040
    recede = 70 * ease(ramp(t, 0.2, 1.4)) * (1 - ramp(t, 1.5, 1.8))
    sea = base + recede
    sink = 160 * ease(ramp(t, 4.6, 7.6))
    sea_after = base - sink
    wave_k = ramp(t, 1.6, 3.6)
    shipx, shipy, stilt = 930, sea - 6, 0.0
    if wave_k > 0:
        wx = lerp(1180, -200, ease(wave_k))
        wh = 300 * math.sin(math.pi * min(wave_k * 1.05, 1))
        poly = [(W, H)]
        for i in range(0, 61):
            x = W - i * (W - wx + 260) / 60
            dx = x - wx
            yy = base - (wh * math.exp(-(dx / 220) ** 2) if dx > -40 else wh * math.exp(-(dx / 60) ** 2))
            poly.append((x, yy))
        poly.append((min(wx - 260, W), H))
        e = ease(ramp(t, 1.6, 3.2))
        shipx = lerp(930, 300 + 75, e); shipy = lerp(sea - 6, ground - 160 - 12 - 26, e) - 120 * math.sin(math.pi * e)
        stilt = -0.4 * math.sin(math.pi * e)
        d.polygon(poly, fill=(30, 80, 120, 235))
    if t >= 3.4:
        shipx, shipy, stilt = 375, ground - 160 - 12 - 26, 0.08
    else:
        d.rectangle([780, sea, W, 1160], fill=(20, 52, 84))
    ship(d, shipx, shipy, 1.0, stilt, sail=t < 1.6)
    if t >= 3.4:
        lvl = sea_after
        d.rectangle([0, lvl, W, 1160], fill=(20, 52, 84, 215))
        for i in range(5):
            y = lvl + 14 + i * 26
            if y < 1160:
                d.line([0, y, W, y], fill=(40, 80, 120, 160), width=2)
    elif t >= 1.8:
        d.rectangle([780, base, W, 1160], fill=(20, 52, 84))
    d.rectangle([0, 1160, W, H], fill=BG)
    a = ramp(t, 3.2, 3.6) * (1 - ramp(t, 4.4, 4.7))
    if a > 0:
        text_c(d, (W / 2, 360), 'SHIPS ON ROOFTOPS', F_MED, WHITE + (int(255 * a),))
    a2 = ramp(t, 4.9, 5.3)
    if a2 > 0:
        text_c(d, (W / 2, 360), 'ROYAL QUARTER', F_MED, CYAN + (int(255 * a2),))
        text_c(d, (W / 2, 440), 'now under the sea', F_LABEL, WHITE + (int(255 * a2),))
    top_label(img, '21 JULY 365 AD · TSUNAMI', 1 - ramp(t, 4.4, 4.7))
    top_label(img, 'OVER THE CENTURIES', ramp(t, 4.7, 5.0))
    return img

CAPS8 = [(0, 4.5, "In 365 AD, a tsunami threw ships onto the city's rooftops.", ['365', 'AD,', 'tsunami', 'rooftops.']),
         (4.5, 9, 'Over time, the old royal quarter sank beneath the sea.', ['royal', 'quarter', 'sea.'])]


# ---------- S9: timeline + end ----------
EVENTS = [(-280, '3rd CENTURY BC · FOUNDED', CYAN),
          (-145, 'c. 145 BC · SCHOLARS EXPELLED', AMBER),
          (-48, "48 BC · CAESAR'S FIRE", AMBER),
          (270, 'LATE 200s AD · SIEGES', AMBER),
          (365, '365 AD · TSUNAMI', AMBER),
          (620, '600s AD · ONLY A MEMORY', WHITE)]
def yr(y):
    return 330 + (y + 300) / 950 * 760

def s9(t):
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img, 'RGBA')
    k = ease(ramp(t, 0.2, 5.6))
    cur = lerp(-300, 650, k)
    d.line([300, yr(-300), 300, yr(650)], fill=(40, 50, 68), width=6)
    d.line([300, yr(-300), 300, yr(cur)], fill=AMBER, width=6)
    for y, label, col in EVENTS:
        if cur >= y:
            a = min((cur - y) / 40, 1)
            yy = yr(y)
            d.ellipse([288, yy - 12, 312, yy + 12], fill=col + (int(255 * a),))
            d.text((340, yy), label, font=F_SMALL, fill=col + (int(255 * a),), anchor='lm')
    # scroll stack fading away on the left
    left = 1 - k
    for i in range(14):
        sa = max(min(left * 14 - i, 1), 0)
        if sa > 0:
            scroll_icon(d, 150, 1060 - i * 52, 1.5, int(255 * sa))
    text_c(d, (W / 2, 250), 'NO SINGLE FIRE', F_LABEL, WHITE + (int(255 * ramp(t, 0.3, 0.7)),))
    top_label(img, 'HOW IT WAS REALLY LOST', 1 - ramp(t, 8.6, 9.0))
    a2 = ramp(t, 9.0, 9.4)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(200 * a2)))
        text_c(d, (W / 2, 600), 'FOLLOW', F_HUGE, WHITE + (int(255 * a2),))
        text_c(d, (W / 2, 720), 'for more unexplained history', F_MED, AMBER + (int(255 * a2),))
    return img

CAPS9 = [(0, 5, 'No single fire. Just centuries of war, neglect and lost money.', ['no', 'single', 'fire.', 'centuries']),
         (5, 9, 'By the 600s AD, the great library was only a memory.', ['only', 'memory.'])]


SCENES = [
    ('s01', s1, 8.5, CAPS1),
    ('s02', s2, 6.5, CAPS2),
    ('s03', s3, 5.0, CAPS3),
    ('s04', s4, 7.0, CAPS4),
    ('s05', s5, 5.5, CAPS5),
    ('s06', s6, 10.5, CAPS6),
    ('s07', s7, 8.5, CAPS7),
    ('s08', s8, 9.0, CAPS8),
    ('s09', s9, 12.0, CAPS9),
]

SPOKEN = {
    "About 2,300 years ago, Egypt's Greek kings built a great library in Alexandria.": "About two thousand three hundred years ago, Egypt's Greek kings built a great library in Alexandria.",
    'It may have held as many as 400,000 scrolls.': 'It may have held as many as four hundred thousand scrolls.',
    "Around 145 BC, a king drove out the library's foreign scholars.": "Around a hundred and forty-five B.C., a king drove out the library's foreign scholars.",
    "In 48 BC, Caesar's forces set fire to ships in the harbour.": "In forty-eight B.C., Caesar's forces set fire to ships in the harbour.",
    'One Roman writer said 40,000 scrolls burned. Others disagree.': 'One Roman writer said forty thousand scrolls burned. Others disagree.',
    'In the late 200s AD, Alexandria was besieged and sacked.': 'In the late two-hundreds A.D., Alexandria was besieged and sacked.',
    "In 365 AD, a tsunami threw ships onto the city's rooftops.": "In three sixty-five A.D., a tsunami threw ships onto the city's rooftops.",
    'By the 600s AD, the great library was only a memory.': 'By the six-hundreds A.D., the great library was only a memory.',
}


def SFX(tr, G):
    tr.wind([(0, 0.7), (G('s02', 0), 0.8), (G('s04', 0), 0.5), (G('s06', 0), 0.4),
             (G('s08', 0), 0.6), (G('s09', 0), 0.8), (G('s09', 11.5), 0.8), (G('s09', 12.0), 0.0)])
    tr.crackle(G('s01', 0.2), G('s01', 4.6), 0.18)
    tr.rumble(G('s01', 0.3), G('s01', 4.0), 0.15)
    tr.whoosh(G('s02', 0.2), G('s02', 3.0), 0.1, 300, 1200)
    tr.waves(G('s04', 0), G('s04', 7.0), 0.18)
    tr.whoosh(G('s05', 0.9), G('s05', 3.6), 0.08, 400, 1600)
    tr.waves(G('s06', 0), G('s06', 10.5), 0.12)
    tr.crackle(G('s06', 0.6), G('s06', 10.0), 0.24)
    tr.rumble(G('s06', 3.0), G('s06', 7.0), 0.15)
    tr.rumble(G('s07', 0.5), G('s07', 4.0), 0.08)
    tr.boom(G('s07', 4.3), 0.6)
    tr.boom(G('s07', 5.0), 0.5)
    tr.snaps(G('s07', 4.6), G('s07', 5.7), 25, 0.2)
    tr.boom(G('s07', 5.8), 0.55)
    tr.rumble(G('s08', 0.0), G('s08', 3.6), 0.3)
    tr.whoosh(G('s08', 1.6), G('s08', 3.2), 0.3, 150, 900)
    tr.waves(G('s08', 1.6), G('s08', 9.0), 0.3)
    tr.snaps(G('s08', 3.3), G('s08', 3.6), 12, 0.25)
