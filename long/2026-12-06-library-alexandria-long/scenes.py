"""Long video: The Library of Alexandria, full story (1920x1080). Build with HM_FORMAT=long.
Visuals: maps, buildings, scrolls, ships, harbour, sea, diagrams, timelines, text. No living beings."""
import math, numpy as np
from PIL import Image, ImageDraw
from lib import *

assert W == 1920, 'build with HM_FORMAT=long'
VB = 830  # bottom of the visual area (captions sit below)
ALEX = (29.92, 31.20)
ATHENS = (23.73, 37.98)
ROME = (12.50, 41.90)
RHODES = (28.22, 36.43)
CYPRUS = (33.20, 35.00)
CRETE_W = (23.6, 35.3)
STONE = (58, 68, 90)
STONE_LIT = (92, 104, 130)
PAPER = (214, 196, 150)
ROD = (120, 88, 58)
HULL = (96, 66, 42)
SAIL = (220, 208, 180)
RED = (255, 90, 70)
GOLD = (230, 190, 80)
F_TITLE = font('InterDisplay-Black.otf', 150)
F_SUB = font('InterDisplay-Bold.otf', 50)
F_NUM = font('InterDisplay-Black.otf', 170)


# ---------- shared helpers ----------
def new(bg=BG):
    img = Image.new('RGB', (W, H), bg)
    return img, ImageDraw.Draw(img, 'RGBA')


def A(c, a):
    return tuple(c[:3]) + (int(255 * max(0, min(1, a))),)


def sky(d, top=(4, 6, 13), bot=(14, 24, 51), ymax=VB):
    for i in range(0, int(ymax), 6):
        k = i / ymax
        d.rectangle([0, i, W, i + 6], fill=tuple(int(lerp(a, b, k)) for a, b in zip(top, bot)))


def card(d, x0, y0, x1, y1, a=1.0):
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(0, 0, 0, int(170 * a)))


def temple(d, cx, base, w, h, col=STONE, lit=STONE_LIT, cols=8, a=1.0):
    """Greek-style building facade: steps, columns, beam, pediment."""
    C, L = A(col, a), A(lit, a)
    d.rectangle([cx - w / 2 - 30, base - 18, cx + w / 2 + 30, base], fill=L)
    d.rectangle([cx - w / 2 - 15, base - 36, cx + w / 2 + 15, base - 18], fill=C)
    top = base - 36 - h
    d.rectangle([cx - w / 2, top, cx + w / 2, base - 36], fill=A((16, 21, 32), a))
    cw = w / (cols * 1.9)
    for i in range(cols):
        x = cx - w / 2 + cw / 2 + i * (w - cw) / (cols - 1)
        d.rectangle([x - cw / 2, top, x + cw / 2, base - 36], fill=L)
        d.rectangle([x - cw / 2 - 6, top, x + cw / 2 + 6, top + 14], fill=C)
    d.rectangle([cx - w / 2 - 20, top - 40, cx + w / 2 + 20, top], fill=C)
    d.polygon([(cx - w / 2 - 30, top - 40), (cx + w / 2 + 30, top - 40), (cx, top - 40 - h * 0.38)], fill=L)
    d.polygon([(cx - w / 2 + 20, top - 50), (cx + w / 2 - 20, top - 50), (cx, top - 40 - h * 0.38 + 18)], fill=C)
    return top


def scroll_icon(d, x, y, s, a=1.0, paper=PAPER):
    d.rounded_rectangle([x - 22 * s, y - 9 * s, x + 22 * s, y + 9 * s], radius=4 * s, fill=A(paper, a))
    for ex in (-1, 1):
        d.ellipse([x + ex * 24 * s - 5 * s, y - 12 * s, x + ex * 24 * s + 5 * s, y + 12 * s], fill=A(ROD, a))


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


def pin(d, x, y, t0, t, label=None, side='r', col=AMBER):
    a = ramp(t, t0, t0 + 0.3)
    if a <= 0:
        return
    q = ((t - t0) % 1.2) / 1.2
    pr = 30 + 40 * q
    d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=A(col, 0.8 * a * (1 - q)), width=4)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=A(col, a))
    if label:
        if side == 'r':
            d.text((x + 34, y), label, font=F_LABEL, fill=A(WHITE, a), anchor='lm')
        else:
            d.text((x - 34, y), label, font=F_LABEL, fill=A(WHITE, a), anchor='rm')


def arc_path(x0, y0, x1, y1, e, lift=160):
    return lerp(x0, x1, e), lerp(y0, y1, e) - lift * math.sin(math.pi * e)


def dashed(d, ax, ay, bx, by, k, col=AMBER, w=6):
    L = math.dist((ax, ay), (bx, by))
    n = int(L * k // 24)
    for q in range(n):
        q0, q1 = q * 24 / L, (q * 24 + 13) / L
        d.line([lerp(ax, bx, q0), lerp(ay, by, q0), lerp(ax, bx, q1), lerp(ay, by, q1)], fill=col, width=w)


SEA = 640
def harbour_bg(d, night=False):
    if night:
        sky(d, (4, 6, 13), (16, 22, 44), SEA)
    else:
        sky(d, (10, 18, 40), (34, 60, 98), SEA)
    d.rectangle([0, SEA, W, H], fill=(14, 34, 58))
    for i in range(14):
        y = SEA + 20 + i * 32
        d.line([0, y, W, y], fill=(24, 50, 80), width=2)
    d.rectangle([0, SEA - 30, 560, H], fill=(44, 50, 64))
    d.rectangle([0, SEA - 30, 560, SEA - 18], fill=(70, 78, 96))


# ---------- 1. cold open ----------
def c01(t):
    img, d = new()
    sky(d)
    draw_stars(d, t, 0.8, ymax=600)
    d.rectangle([0, 760, W, H], fill=(5, 7, 12))
    temple(d, 960, 760, 900, 270, cols=10)
    arr = to_arr(img)
    fk = ramp(t, 0.3, 1.5) * (1 - ramp(t, 6.0, 7.5))
    if fk > 0:
        glow(arr, 960, 740, 520, (255, 110, 40), 0.9 * fk)
        glow(arr, 960, 680, 260, (255, 170, 80), 0.5 * fk)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    if fk > 0:
        for i, x in enumerate(range(420, 1520, 50)):
            flame(d, x, 762, (110 + 80 * abs(math.sin(i * 1.3))) * fk, t, i)
    a = ramp(t, 1.0, 1.5)
    text_c(d, (W / 2, 175), 'ONE GREAT FIRE?', F_HUGE, A(WHITE, a))
    a2 = ramp(t, 6.0, 6.5)
    if a2 > 0:
        tw = d.textlength('ONE GREAT FIRE?', font=F_HUGE)
        d.line([W / 2 - tw / 2 - 20, 180, W / 2 - tw / 2 - 20 + (tw + 40) * a2, 180], fill=A(RED, 1), width=14)
    a3 = ramp(t, 8.0, 8.5)
    if a3 > 0:
        card(d, 640, 252, 1280, 318, a3)
        text_c(d, (W / 2, 285), 'WHAT REALLY HAPPENED?', F_LABEL, A(AMBER, a3))
    top_label(img, 'ALEXANDRIA · EGYPT', ramp(t, 0.1, 0.5))
    return img

CAP01 = [(0, 2.5, 'Almost everyone knows the story.', ['everyone']),
         (2.5, 6, 'The greatest library of the ancient world burned in one terrible fire.', ['greatest', 'library', 'one', 'fire.']),
         (6, 11.5, "It's a powerful story. But the evidence says it almost certainly didn't happen that way.", ['evidence', "didn't"])]


# ---------- 2. title ----------
def c02(t):
    img, d = new()
    draw_stars(d, t, 0.7)
    a = ramp(t, 0.2, 0.9)
    text_c(d, (W / 2, 300), 'THE LIBRARY', F_TITLE, A(WHITE, a))
    text_c(d, (W / 2, 460), 'OF ALEXANDRIA', F_TITLE, A(WHITE, a))
    text_c(d, (W / 2, 600), "How the ancient world's greatest library was really lost", F_SUB, A(AMBER, ramp(t, 0.8, 1.4)))
    for i in range(9):
        scroll_icon(d, W / 2 + (i - 4) * 120, 720, 1.4, ramp(t, 1.0 + i * 0.1, 1.4 + i * 0.1))
    return img

CAP02 = [(0, 6, 'This is the full story of the Library of Alexandria, and what the evidence says really happened.', ['Library', 'Alexandria,', 'really'])]


# ---------- 3. map: Alexander, Ptolemy ----------
def c03(t):
    k = ease(ramp(t, 0.2, 4.0))
    s = math.exp(lerp(math.log(22), math.log(130), k))
    cam = Cam(lerp(22, ALEX[0], k), lerp(36.5, ALEX[1] + 0.4 * k, k), s)
    img = draw_map(Image.new('RGB', (W, H)), cam, rivers=True)
    d = ImageDraw.Draw(img, 'RGBA')
    a0 = 1 - ramp(t, 2.0, 3.0)
    if a0 > 0:
        x, y = cam.xy(19.0, 35.0)
        d.text((x, y), 'MEDITERRANEAN SEA', font=F_LABEL, fill=A(GREY, a0), anchor='mm')
    x, y = cam.xy(*ALEX)
    pin(d, x, y, 3.8, t, 'ALEXANDRIA', 'r')
    a = ramp(t, 4.2, 4.7)
    if a > 0:
        ex, ey = cam.xy(30.6, 29.2)
        d.text((ex, ey), 'EGYPT', font=F_MED, fill=A(WHITE, 0.6 * a), anchor='mm')
        card(d, 160, 150, 760, 300, a)
        text_c(d, (460, 205), 'FOUNDED c. 331 BC', F_LABEL, A(AMBER, a))
        text_c(d, (460, 255), 'by Alexander the Great', F_SMALL, A(WHITE, a))
    a2 = ramp(t, 6.5, 7.0)
    if a2 > 0:
        card(d, 160, 320, 760, 470, a2)
        text_c(d, (460, 375), 'THEN: THE PTOLEMIES', F_LABEL, A(CYAN, a2))
        text_c(d, (460, 425), "Egypt's Greek-speaking kings", F_SMALL, A(WHITE, a2))
    top_label(img, 'CHAPTER 1 · A CITY BUILT FOR KNOWLEDGE')
    return img

CAP03 = [(0, 6, "Alexander the Great founded Alexandria on Egypt's Mediterranean coast in about 331 BC.", ['Alexandria', '331', 'BC.']),
         (6, 11.5, 'After his death, one of his generals, Ptolemy, took Egypt, and began a line of Greek-speaking kings.', ['Ptolemy,', 'kings.'])]


# ---------- 4. Mouseion and library ----------
def c04(t):
    img, d = new()
    sky(d, (8, 14, 30), (30, 50, 84), 720)
    d.rectangle([0, 720, W, H], fill=(40, 38, 34))
    a1 = ramp(t, 0.3, 1.2)
    temple(d, 620, 720, 640, 240, cols=8, a=a1)
    d.text((620, 760), 'THE MOUSEION', font=F_LABEL, fill=A(WHITE, a1), anchor='mt')
    a2 = ramp(t, 6.0, 7.0)
    temple(d, 1380, 720, 460, 190, cols=6, a=a2)
    d.text((1380, 760), 'THE LIBRARY', font=F_LABEL, fill=A(AMBER, a2), anchor='mt')
    a0 = ramp(t, 0.6, 1.1) * (1 - ramp(t, 9.8, 10.2))
    if a0 > 0:
        card(d, 660, 130, 1260, 210, a0)
        text_c(d, (W / 2, 170), 'c. 295 BC', F_MED, A(AMBER, a0))
    a3 = ramp(t, 10.2, 10.7) * (1 - ramp(t, 13.8, 14.1))
    if a3 > 0:
        card(d, 460, 130, 1460, 210, a3)
        text_c(d, (W / 2, 170), 'PTOLEMY I  →  PTOLEMY II', F_MED, A(WHITE, a3))
    a4 = ramp(t, 14.1, 14.5)
    if a4 > 0:
        card(d, 360, 130, 1560, 210, a4)
        text_c(d, (W / 2, 170), 'MORE A UNIVERSITY THAN A MUSEUM', F_MED, A(CYAN, a4))
    top_label(img, 'ALEXANDRIA · THE ROYAL QUARTER')
    return img

CAP04 = [(0, 6, 'Around 295 BC, Ptolemy the First gave a scholar from Athens, Demetrius of Phalerum, a task…', ['295', 'BC,', 'Demetrius']),
         (6, 10, '…to create a library, and a research institute called the Mouseion.', ['library,', 'Mouseion.']),
         (10, 14, 'The library probably opened under his son, Ptolemy the Second.', ['opened', 'Second.']),
         (14, 18.5, 'Its scholars shared a dining hall, and it worked more like a university than a museum.', ['university'])]


# ---------- 5. all the books in the world ----------
rng5 = np.random.default_rng(5)
FLY5 = [(rng5.uniform(0, 2 * math.pi), rng5.uniform(0, 4.0), rng5.uniform(0.9, 1.4)) for _ in range(46)]

def c05(t):
    img, d = new()
    cx, cy = 960, 520
    d.ellipse([cx - 300, cy - 300, cx + 300, cy + 300], outline=(50, 70, 100), width=3)
    for k in (-0.6, -0.3, 0, 0.3, 0.6):
        ry = 300 * math.sqrt(1 - k * k)
        d.line([cx - ry, cy + 300 * k, cx + ry, cy + 300 * k], fill=(36, 52, 76), width=2)
    for k in (0.35, 0.7):
        d.ellipse([cx - 300 * k, cy - 300, cx + 300 * k, cy + 300], outline=(36, 52, 76), width=2)
    temple(d, cx, cy + 90, 170, 80, cols=5)
    for ang, t0, s in FLY5:
        e = ramp(t, t0, t0 + 2.4)
        if 0 < e < 1:
            R = lerp(900, 40, ease(e))
            scroll_icon(d, cx + R * math.cos(ang), cy + 0.55 * R * math.sin(ang), s, min(1, e * 4))
    a = ramp(t, 0.5, 1.0)
    d.rounded_rectangle([420, 112, 1500, 198], radius=22, fill=A(BG, a))
    text_c(d, (W / 2, 155), 'ALL THE BOOKS IN THE WORLD', F_MED, A(AMBER, a))
    top_label(img, 'THE GOAL')
    return img

CAP05 = [(0, 6.5, 'The goal, an ancient letter claims, was to collect, if possible, all the books in the world.', ['all', 'books', 'world.'])]


# ---------- 6. books from the ships ----------
def c06(t):
    img, d = new()
    harbour_bg(d)
    temple(d, 280, SEA - 30, 380, 210, cols=6)
    k = ease(ramp(t, 0.0, 3.5))
    sx = lerp(1900, 1150, k)
    bob = 6 * math.sin(t * 2.2)
    ship(d, sx, SEA + 30 + bob, 1.6)
    a1 = ramp(t, 7.5, 10.0)
    if 0 < a1 < 1 or (a1 >= 1 and t < 15.5):
        e = ease(a1)
        x, y = arc_path(sx, SEA - 70, 280, 300, e, 180)
        scroll_icon(d, x, y, 2.0)
        if a1 < 1:
            d.text((x, y - 48), 'ORIGINAL', font=F_SMALL, fill=AMBER, anchor='ms')
    a2 = ramp(t, 11.2, 13.5)
    if a2 > 0:
        e = ease(a2)
        x, y = arc_path(280, 300, sx, SEA - 70, e, 180)
        scroll_icon(d, x, y, 2.0, 1, (170, 220, 240))
        d.text((x, y - 48), 'COPY', font=F_SMALL, fill=CYAN, anchor='ms')
    a3 = ramp(t, 10.0, 10.4)
    if a3 > 0:
        card(d, 1040, 130, 1600, 220, a3)
        text_c(d, (1320, 175), 'ORIGINAL KEPT', F_MED, A(AMBER, a3))
    top_label(img, 'CHAPTER 2 · HOW TO COLLECT EVERY BOOK')
    return img

CAP06 = [(0, 3.5, 'The kings were not shy about how they did it.', ['not', 'shy']),
         (3.5, 7.5, 'According to the Greek doctor Galen, Ptolemy the Third gave an order…', ['Galen,', 'Third']),
         (7.5, 11.2, '…books found on ships arriving in Alexandria were to be taken and copied.', ['ships', 'copied.']),
         (11.2, 15.5, 'The library kept the originals. The owners got the copies.', ['originals.', 'copies.'])]


# ---------- 7. the Athens deal ----------
CAM7 = Cam(26.8, 34.6, 92)

def c07(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM7)
    d = ImageDraw.Draw(img, 'RGBA')
    ax, ay = CAM7.xy(*ATHENS)
    lx, ly = CAM7.xy(*ALEX)
    pin(d, ax, ay, 0.3, t, 'ATHENS', 'l', CYAN)
    pin(d, lx, ly, 0.3, t, 'ALEXANDRIA', 'r')
    labels = ['AESCHYLUS', 'SOPHOCLES', 'EURIPIDES']
    e1 = ease(ramp(t, 4.6, 8.0))
    for i in range(3):
        x0, y0 = ax - 240 + i * 240, ay + 90
        x, y = arc_path(x0, y0, lx - 240 + i * 240, ly - 110, e1, 140)
        if t > 3.8:
            a = ramp(t, 3.8, 4.4)
            scroll_icon(d, x, y, 1.6, a)
            if e1 < 0.05 or e1 > 0.98:
                d.text((x, y + 36), labels[i], font=F_SMALL, fill=A(WHITE, a), anchor='mt')
    e2 = ease(ramp(t, 9.9, 12.6))
    if t > 9.6:
        x, y = arc_path(lx + 160, ly - 60, ax + 340, ay + 10, e2, -120)
        a = ramp(t, 9.6, 10.0)
        d.ellipse([x - 46, y - 46, x + 46, y + 46], fill=A(GOLD, a), outline=A((150, 110, 40), a), width=5)
        d.text((x, y + 2), '15', font=F_LABEL, fill=A((60, 40, 10), a), anchor='mm')
        d.text((x, y + 60), '15 TALENTS DEPOSIT', font=F_SMALL, fill=A(GOLD, a), anchor='mt')
    e3 = ease(ramp(t, 13.9, 16.2))
    if t > 13.6:
        for i in range(3):
            x, y = arc_path(lx - 240 + i * 240, ly - 170, ax - 240 + i * 240, ay + 160, e3, 120)
            scroll_icon(d, x, y, 1.4, ramp(t, 13.6, 13.9), (170, 220, 240))
        if e3 > 0.98:
            d.text((ax, ay + 200), 'COPIES', font=F_SMALL, fill=CYAN, anchor='mt')
    a4 = ramp(t, 16.2, 16.6)
    if a4 > 0:
        card(d, 1240, 330, 1840, 430, a4)
        text_c(d, (1540, 380), 'ORIGINALS KEPT', F_MED, A(AMBER, a4))
    top_label(img, 'THE ATHENS DEAL · PTOLEMY III')
    return img

CAP07 = [(0, 4.6, 'Galen tells another story. Ptolemy the Third borrowed a treasure from Athens…', ['Galen', 'Athens…']),
         (4.6, 9, '…the official copies of the plays of Aeschylus, Sophocles and Euripides.', ['Aeschylus,', 'Sophocles', 'Euripides.']),
         (9, 13, 'As security, he left a huge deposit: fifteen talents.', ['fifteen', 'talents.']),
         (13, 17.5, 'Then he kept the originals, and sent copies back to Athens.', ['kept', 'originals,', 'copies'])]


# ---------- 8. how many scrolls ----------
COLS8, ROWS8 = 22, 9

def c08(t):
    img, d = new()
    if t < 2.4:
        k = ease(ramp(t, 0.1, 2.2))
        shown = k * COLS8 * ROWS8
        for r in range(ROWS8):
            for c in range(COLS8):
                i = r * COLS8 + c
                if i < shown:
                    scroll_icon(d, 200 + c * 72 + (18 if r % 2 else 0), 250 + r * 58, 1.2, min(shown - i, 1))
        text_c(d, (W / 2, 160), 'HOW MANY SCROLLS?', F_MED, WHITE)
    elif t < 14.5:
        x0, x1, y = 200, 1720, 520
        def X(v): return x0 + (x1 - x0) * v / 700000
        d.line([x0, y, x1, y], fill=GREY, width=4)
        for v in range(0, 700001, 100000):
            d.line([X(v), y - 12, X(v), y + 12], fill=GREY, width=3)
            d.text((X(v), y + 30), f'{v // 1000}k' if v else '0', font=F_SMALL, fill=GREY, anchor='mt')
        k = ease(ramp(t, 2.6, 6.5))
        d.line([X(54800), y, X(lerp(54800, 700000, k)), y], fill=AMBER, width=14)
        a = ramp(t, 2.6, 3.0)
        d.ellipse([X(54800) - 14, y - 14, X(54800) + 14, y + 14], fill=A(AMBER, a))
        d.text((X(54800), y - 40), '54,800', font=F_LABEL, fill=A(WHITE, a), anchor='ms')
        d.text((X(54800), y - 90), 'Epiphanius', font=F_SMALL, fill=A(GREY, a), anchor='ms')
        a2 = ramp(t, 6.3, 6.7)
        d.ellipse([X(700000) - 14, y - 14, X(700000) + 14, y + 14], fill=A(AMBER, a2))
        d.text((X(700000), y - 40), '700,000', font=F_LABEL, fill=A(WHITE, a2), anchor='rs')
        d.text((X(700000), y - 90), 'Gellius, Ammianus', font=F_SMALL, fill=A(GREY, a2), anchor='rs')
        text_c(d, (W / 2, 220), 'ANCIENT TOTALS', F_MED, A(WHITE, ramp(t, 2.5, 2.9)))
        a3 = ramp(t, 9.0, 9.4)
        if a3 > 0:
            d.line([X(400000), y - 170, X(400000), y + 14], fill=A(CYAN, a3), width=6)
            d.text((X(400000), y - 190), 'UP TO ~400,000?', font=F_MED, fill=A(CYAN, a3), anchor='ms')
            d.text((X(400000), y + 120), 'modern estimate · nobody really knows', font=F_SMALL, fill=A(GREY, a3), anchor='mt')
    else:
        text_c(d, (W / 2, 200), 'ONE LONG WORK =', F_MED, WHITE)
        n = int(36 * ease(ramp(t, 14.7, 17.0)))
        for i in range(n):
            scroll_icon(d, 300 + (i % 12) * 112, 360 + (i // 12) * 110, 1.6)
        a = ramp(t, 17.0, 17.4)
        text_c(d, (W / 2, 730), 'SEVERAL DOZEN SCROLLS', F_LABEL, A(AMBER, a))
    top_label(img, 'THE COLLECTION')
    return img

CAP08 = [(0, 4.3, 'How big did the collection get?', ['big']),
         (4.3, 10, 'Ancient writers give totals from about 55,000 to 700,000 scrolls.', ['55,000', '700,000']),
         (10, 14.5, 'Modern estimates go as high as 400,000. Nobody really knows.', ['400,000.', 'Nobody']),
         (14.5, 18.5, 'And one long work could fill several dozen scrolls.', ['several', 'dozen'])]


# ---------- 9. Zenodotus and Homer ----------
def c09(t):
    img, d = new()
    for j, (cx, name) in enumerate(((560, 'ILIAD'), (1360, 'ODYSSEY'))):
        k = ease(ramp(t, 4.6, 8.5))
        if k < 0.02:
            scroll_icon(d, cx, 470, 6.0)
            d.text((cx, 600), name, font=F_MED, fill=WHITE, anchor='mt')
        else:
            for i in range(24):
                r, c = divmod(i, 6)
                tx, ty = cx - 250 + c * 100, 330 + r * 95
                x, y = lerp(cx, tx, k), lerp(470, ty, k)
                scroll_icon(d, x, y, lerp(6.0, 1.5, k))
            d.text((cx, 760), f'{name} · 24 BOOKS', font=F_LABEL, fill=A(AMBER, ramp(t, 8.0, 8.4)), anchor='mt')
    a = ramp(t, 0.3, 0.8)
    card(d, 360, 120, 1560, 210, a)
    text_c(d, (W / 2, 165), 'ZENODOTUS · FIRST HEAD LIBRARIAN', F_MED, A(WHITE, a))
    top_label(img, 'CHAPTER 3 · THE MINDS OF ALEXANDRIA')
    return img

CAP09 = [(0, 5, 'Its first head librarian, Zenodotus, produced the first critical edition of Homer…', ['Zenodotus,', 'Homer…']),
         (5, 10, '…and divided the Iliad and the Odyssey into twenty-four books each.', ['Iliad', 'Odyssey', 'twenty-four'])]


# ---------- 10. the Pinakes ----------
ENTRIES = ['AESCHYLUS', 'ARISTOTLE', 'DEMOSTHENES', 'EURIPIDES', 'HERODOTUS', 'HESIOD', 'HOMER', 'PINDAR',
           'PLATO', 'SAPPHO', 'SOPHOCLES', 'THUCYDIDES']

def c10(t):
    img, d = new()
    k = ease(ramp(t, 0.2, 1.2))
    x0 = lerp(-800, 220, k)
    d.rounded_rectangle([x0, 130, x0 + 760, 800], radius=16, fill=(226, 212, 172))
    d.text((x0 + 380, 185), 'PINAKES', font=F_MED, fill=(40, 30, 20), anchor='mm')
    d.text((x0 + 380, 240), '“Tables” of authors and their works', font=F_SMALL, fill=(90, 70, 50), anchor='mm')
    d.line([x0 + 60, 275, x0 + 700, 275], fill=(90, 70, 50), width=3)
    n = int(len(ENTRIES) * ramp(t, 1.0, 5.0))
    for i in range(n):
        y = 310 + i * 40
        d.text((x0 + 70, y), ENTRIES[i], font=F_SMALL, fill=(40, 30, 20), anchor='lm')
        d.line([x0 + 330, y + 2, x0 + 700 - (i * 37 % 140), y + 2], fill=(150, 130, 100), width=6)
    k2 = ramp(t, 5.0, 8.0)
    nn = int(120 * k2)
    text_c(d, (1440, 330), f'{nn}', F_NUM, A(WHITE, ramp(t, 5.0, 5.3)))
    text_c(d, (1440, 450), 'BOOKS LONG', F_MED, A(AMBER, ramp(t, 5.0, 5.3)))
    a = ramp(t, 8.0, 8.4)
    if a > 0:
        card(d, 1100, 540, 1780, 680, a)
        text_c(d, (1440, 585), 'often called the first', F_LABEL, A(WHITE, a))
        text_c(d, (1440, 635), 'library catalogue in the West', F_LABEL, A(WHITE, a))
    top_label(img, 'CALLIMACHUS · THE CATALOGUE')
    return img

CAP10 = [(0, 5, 'The poet Callimachus compiled the Pinakes, a huge catalogue of authors and their works…', ['Callimachus', 'Pinakes,']),
         (5, 10, '…120 books long, often called the first library catalogue in the West.', ['120', 'first', 'catalogue'])]


# ---------- 11. Eratosthenes measures the Earth ----------
EC = (960, 800)
ER = 560
TH = math.radians(18)  # drawn larger than the real ~7 degrees so it can be seen

def c11(t):
    img, d = new()
    cx, cy = EC
    d.pieslice([cx - ER, cy - ER, cx + ER, cy + ER], 180, 360, fill=(26, 40, 58), outline=(70, 88, 116), width=4)
    sy = (cx, cy - ER)
    al = (cx + ER * math.sin(TH), cy - ER * math.cos(TH))
    ar = ramp(t, 4.5, 6.0)
    if ar > 0:
        for x in range(200, 1760, 110):
            d.line([x, 110, x, 110 + 140 * ar], fill=A(AMBER, 0.6), width=3)
        d.text((240, 140), 'SUNLIGHT', font=F_SMALL, fill=A(AMBER, ar), anchor='lm')
        d.line([sy[0], 110, sy[0], sy[1]], fill=A((255, 210, 120), ar), width=5)
        d.line([al[0], 110, al[0], al[1]], fill=A((255, 210, 120), ar), width=5)
    a0 = ramp(t, 0.3, 0.8)
    d.rounded_rectangle([1260, 120, 1860, 210], radius=22, fill=A(BG, a0))
    text_c(d, (1560, 165), 'c. 240 BC', F_MED, A(AMBER, a0))
    pin(d, sy[0], sy[1], 4.5, t, 'SYENE', 'l')
    pin(d, al[0], al[1], 7.8, t, 'ALEXANDRIA', 'r')
    a2 = ramp(t, 4.8, 5.2)
    if a2 > 0:
        d.text((sy[0] - 30, sy[1] + 40), 'noon shadow, midsummer', font=F_SMALL, fill=A(GREY, a2), anchor='rt')
    a3 = ramp(t, 8.2, 8.8)
    if a3 > 0:
        ux, uy = math.sin(TH), -math.cos(TH)
        top = (al[0] + ux * 120, al[1] + uy * 120)
        d.line([al, top], fill=A(WHITE, a3), width=6)
        d.line([top, (top[0], al[1] + 10)], fill=A(AMBER, 0.5 * a3), width=2)
        d.polygon([al, top, (top[0], al[1] - 4)], fill=A((0, 0, 0), 0.0))
        d.line([al, (top[0] - 6, al[1] + 2)], fill=A((20, 20, 30), a3), width=8)
        d.text((al[0] + 30, al[1] + 40), 'shadow', font=F_SMALL, fill=A(GREY, a3), anchor='lt')
    a4 = ramp(t, 11.0, 11.6)
    if a4 > 0:
        d.line([EC, sy], fill=A(CYAN, a4), width=4)
        d.line([EC, al], fill=A(CYAN, a4), width=4)
        r = 150
        d.arc([cx - r, cy - r, cx + r, cy + r], 270, 270 + math.degrees(TH), fill=A(CYAN, a4), width=6)
        d.text((cx + 70, cy - 190), '≈7°', font=F_MED, fill=A(CYAN, a4), anchor='mm')
        d.text((cx + 40, cy - 110), 'about 1/50 of a circle', font=F_SMALL, fill=A(WHITE, a4), anchor='lm')
    a5 = ramp(t, 16.0, 16.5)
    if a5 > 0:
        card(d, 140, 270, 900, 430, a5)
        text_c(d, (520, 325), '250,000 STADIA', F_MED, A(AMBER, a5))
        text_c(d, (520, 390), 'surprisingly accurate', F_LABEL, A(WHITE, a5))
    top_label(img, 'ERATOSTHENES MEASURES THE EARTH')
    return img

CAP11 = [(0, 4.5, 'Around 240 BC, the library got a new head: Eratosthenes.', ['240', 'BC,', 'Eratosthenes.']),
         (4.5, 8.2, 'He compared the noon shadow at midsummer in Syene, far up the Nile…', ['noon', 'shadow', 'Syene,']),
         (8.2, 11, '…with the noon shadow in Alexandria.', ['Alexandria.']),
         (11, 16, 'From the angle, about seven degrees, and the distance, he worked out the size of the Earth.', ['seven', 'degrees,', 'Earth.']),
         (16, 20.5, 'His answer, 250,000 stadia, was surprisingly accurate.', ['250,000', 'stadia,', 'accurate.'])]


# ---------- 12. 145 BC ----------
CAM12 = Cam(22.5, 36.6, 38)
DESTS = [ATHENS, RHODES, CYPRUS, (25.2, 35.25), ROME]

def c12(t):
    img = draw_map(Image.new('RGB', (W, H)), CAM12)
    d = ImageDraw.Draw(img, 'RGBA')
    ax, ay = CAM12.xy(*ALEX)
    for j, p in enumerate(DESTS[:4]):
        bx, by = CAM12.xy(*p)
        k = ease(ramp(t, 3.8 + j * 0.3, 7.5 + j * 0.3))
        dashed(d, ax, ay, bx, by, k)
        if k > 0:
            hx, hy = lerp(ax, bx, k), lerp(ay, by, k)
            d.ellipse([hx - 11, hy - 11, hx + 11, hy + 11], fill=(255, 220, 150))
    lit = 1 - 0.7 * ramp(t, 4.0, 8.0)
    col = tuple(int(lerp(60, 255, lit * f)) for f in (1, 0.85, 0.5))
    d.ellipse([ax - 20, ay - 20, ax + 20, ay + 20], fill=col, outline=WHITE, width=3)
    d.text((ax + 34, ay), 'ALEXANDRIA', font=F_LABEL, fill=WHITE, anchor='lm')
    a = ramp(t, 0.3, 0.8)
    card(d, 560, 120, 1360, 210, a)
    text_c(d, (W / 2, 165), 'c. 145 BC · SCHOLARS EXPELLED', F_MED, A(WHITE, a))
    a2 = ramp(t, 8.6, 9.0) * (1 - ramp(t, 12.0, 12.3))
    if a2 > 0:
        card(d, 1260, 600, 1860, 760, a2)
        text_c(d, (1560, 650), 'INCLUDING THE', F_SMALL, A(GREY, a2))
        text_c(d, (1560, 705), 'HEAD LIBRARIAN', F_MED, A(AMBER, a2))
    a3 = ramp(t, 12.2, 12.8)
    if a3 > 0:
        for p, nm in ((ROME, 'ROME'), (ATHENS, 'ATHENS')):
            x, y = CAM12.xy(*p)
            arr_r = 20 + 8 * math.sin(t * 3)
            d.ellipse([x - arr_r, y - arr_r, x + arr_r, y + arr_r], fill=A(AMBER, a3), outline=A(WHITE, a3), width=3)
            d.text((x - 34, y), nm, font=F_LABEL, fill=A(AMBER, a3), anchor='rm')
    top_label(img, 'CHAPTER 4 · THE FIRST CRACKS')
    return img

CAP12 = [(0, 3.8, 'The first real blow came around 145 BC.', ['145', 'BC.']),
         (3.8, 8.6, 'In a fight over the throne, Ptolemy the Eighth drove foreign scholars out of Alexandria…', ['Eighth', 'drove', 'out']),
         (8.6, 12.2, '…including the head librarian, Aristarchus of Samothrace.', ['head', 'librarian,']),
         (12.2, 16.5, 'Over time, Rome and Athens grew as rival centres of learning.', ['Rome', 'Athens', 'rival'])]


# ---------- 13-14. Caesar's fire ----------
SHIPS13 = [(820, 0.95), (1080, 1.1), (1340, 0.9), (1600, 1.0)]
WARE = (60, 190, 320, 440)

def harbour_fire(t, ship_t0, quay_t0):
    img, d = new()
    harbour_bg(d, night=True)
    for x in WARE:
        d.rectangle([x, SEA - 130, x + 100, SEA - 30], fill=(70, 62, 52))
        d.polygon([(x - 6, SEA - 130), (x + 106, SEA - 130), (x + 50, SEA - 170)], fill=(88, 70, 52))
    for x, s in SHIPS13:
        ship(d, x, SEA + 40 + 5 * math.sin(t * 2 + x), s, sail=False, hull=(60, 42, 30))
    arr = to_arr(img)
    for j, (x, s) in enumerate(SHIPS13):
        k = ramp(t, ship_t0 + j * 0.4, ship_t0 + 0.8 + j * 0.4)
        if k > 0:
            glow(arr, x, SEA - 10, 150, (255, 110, 40), 0.9 * k)
    kq = ramp(t, quay_t0, quay_t0 + 2.0)
    if kq > 0:
        glow(arr, 260, SEA - 100, 300, (255, 110, 40), 1.0 * kq)
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    for j, (x, s) in enumerate(SHIPS13):
        k = ramp(t, ship_t0 + j * 0.4, ship_t0 + 0.8 + j * 0.4)
        if k > 0:
            for m in range(4):
                flame(d, x - 60 + m * 40, SEA + 32, (70 + 30 * (m % 2)) * k * s, t, j * 4 + m)
    if kq > 0:
        for m in range(10):
            flame(d, 40 + m * 52, SEA - 28, (100 + 40 * (m % 3)) * kq, t, 30 + m)
    return img, d

def c13(t):
    img, d = harbour_fire(t, 9.0, 99)
    a = ramp(t, 0.3, 0.8)
    card(d, 660, 130, 1260, 220, a)
    text_c(d, (W / 2, 175), '48 BC', F_MED, A(AMBER, a))
    top_label(img, "CHAPTER 5 · CAESAR'S FIRE")
    return img

CAP13 = [(0, 4.2, 'In 48 BC, Julius Caesar was trapped in Alexandria…', ['48', 'BC,', 'Caesar']),
         (4.2, 8.8, '…caught up in a war between Cleopatra and her brother, Ptolemy the Thirteenth.', ['Cleopatra', 'brother,']),
         (8.8, 13, 'To stop the enemy fleet, his forces set fire to ships in the harbour.', ['fire', 'ships'])]

ACCOUNTS = [(4.2, 'PLUTARCH', '“destroyed the Great Library”', WHITE),
            (8.6, 'CASSIUS DIO', 'book warehouses near the docks', CYAN),
            (12.6, 'SENECA', '40,000 scrolls', AMBER)]

def c14(t):
    img, d = harbour_fire(t + 13, 0, 0.3)
    dim = ramp(t, 3.8, 4.4)
    if dim > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(120 * dim)))
    for j, (t0, who, what, col) in enumerate(ACCOUNTS):
        a = ramp(t, t0, t0 + 0.4)
        if a > 0:
            y = 170 + j * 200
            card(d, 980, y, 1840, y + 160, a)
            d.text((1020, y + 50), who, font=F_LABEL, fill=A(col, a), anchor='lm')
            d.text((1020, y + 110), what, font=F_LABEL, fill=A(WHITE, a), anchor='lm')
    top_label(img, 'THE ACCOUNTS SPLIT' if t > 3.8 else 'THE FIRE SPREADS')
    return img

CAP14 = [(0, 4.2, 'The fire spread to the docks. And here, the ancient accounts split.', ['docks.', 'split.']),
         (4.2, 8.6, 'Plutarch, writing over a century later, said it destroyed the Great Library.', ['Plutarch,', 'Great', 'Library.']),
         (8.6, 12.6, 'Cassius Dio said warehouses of books near the docks burned.', ['Dio', 'warehouses']),
         (12.6, 17, 'Seneca, quoting a lost work, gave a number: 40,000 scrolls.', ['Seneca,', '40,000'])]


# ---------- 15. Strabo ----------
def c15(t):
    img, d = new()
    sky(d, (10, 18, 40), (40, 66, 104), 720)
    d.rectangle([0, 720, W, H], fill=(44, 42, 36))
    top = temple(d, 760, 720, 760, 250, cols=9)
    # covered walkway to the right
    d.rectangle([1180, 520, 1780, 540], fill=STONE)
    for x in range(1200, 1780, 70):
        d.rectangle([x, 540, x + 18, 684], fill=STONE_LIT)
    d.rectangle([1170, 684, 1790, 720], fill=STONE_LIT)
    a = ramp(t, 0.3, 0.8)
    card(d, 610, 120, 1310, 200, a)
    text_c(d, (W / 2, 160), 'c. 25–20 BC', F_MED, A(AMBER, a))
    a2 = ramp(t, 7.0, 7.5)
    if a2 > 0:
        d.text((760, 760), 'MOUSEION: STILL WORKING', font=F_LABEL, fill=A(CYAN, a2), anchor='mt')
        d.text((1480, 760), 'covered walkway', font=F_SMALL, fill=A(GREY, a2), anchor='mt')
    a3 = ramp(t, 12.5, 13.0)
    if a3 > 0:
        card(d, 1240, 250, 1800, 400, a3)
        text_c(d, (1520, 300), 'THE LIBRARY?', F_MED, A(WHITE, a3))
        text_c(d, (1520, 360), 'not mentioned', F_LABEL, A(RED, a3))
    top_label(img, 'STRABO IN ALEXANDRIA')
    return img

CAP15 = [(0, 3.5, 'Yet the institution survived.', ['survived.']),
         (3.5, 8, 'About twenty years later, the geographer Strabo lived in Alexandria.', ['twenty', 'Strabo']),
         (8, 12.5, 'He described the Mouseion at work, with a covered walkway and a dining hall for scholars.', ['Mouseion', 'scholars.']),
         (12.5, 16, 'But his description never mentions the library at all.', ['never', 'mentions'])]


# ---------- 16. Roman neglect ----------
def c16(t):
    img, d = new()
    dim = 1 - 0.5 * ramp(t, 3.0, 9.0)
    sky(d, (4, 6, 13), (int(14 * dim), int(24 * dim), int(51 * dim)), 720)
    d.rectangle([0, 720, W, H], fill=(5, 7, 12))
    col = tuple(int(c * dim) for c in STONE); lit = tuple(int(c * dim) for c in STONE_LIT)
    temple(d, 1340, 720, 760, 260, col, lit, cols=9)
    k = 1 - 0.85 * ease(ramp(t, 4.0, 9.0))
    d.text((150, 300), 'FUNDING', font=F_LABEL, fill=WHITE, anchor='lm')
    d.rounded_rectangle([150, 340, 830, 390], radius=12, outline=GREY, width=3)
    d.rounded_rectangle([156, 346, 156 + 668 * k, 384], radius=9, fill=AMBER)
    d.text((150, 450), 'PRESTIGE', font=F_LABEL, fill=WHITE, anchor='lm')
    d.rounded_rectangle([150, 490, 830, 540], radius=12, outline=GREY, width=3)
    d.rounded_rectangle([156, 496, 156 + 668 * max(k - 0.05, 0.06), 534], radius=9, fill=CYAN)
    a = ramp(t, 9.0, 9.5)
    if a > 0:
        card(d, 120, 600, 900, 760, a)
        text_c(d, (510, 650), '“we are told very little”', F_LABEL, A(WHITE, a))
        text_c(d, (510, 710), 'historian Roy MacLeod', F_SMALL, A(GREY, a))
    top_label(img, 'CHAPTER 6 · THE SLOW FADE')
    return img

CAP16 = [(0, 4.5, 'Under Roman rule, the library lived on, but it was no longer the pride of a king.', ['Roman', 'pride']),
         (4.5, 9, 'Roman leaders seem to have largely ignored it, and it lost prestige.', ['ignored', 'prestige.']),
         (9, 13.5, 'As one historian notes, we are told very little about the library in Roman times.', ['very', 'little'])]


# ---------- 17. papyrus decay ----------
rng17 = np.random.default_rng(17)
HOLES = [(rng17.uniform(380, 1540), rng17.uniform(250, 690), rng17.uniform(14, 46), rng17.uniform(0.0, 1.0)) for _ in range(46)]
LINES17 = [(int(rng17.uniform(500, 860)), int(rng17.uniform(1060, 1420))) for _ in range(9)]

def c17(t):
    img, d = new()
    fade = 1 - 0.55 * ramp(t, 3.0, 11.0)
    pap = tuple(int(c * fade) for c in PAPER)
    d.rectangle([380, 230, 1540, 710], fill=pap)
    for ex in (360, 1560):
        d.rounded_rectangle([ex - 26, 200, ex + 26, 740], radius=20, fill=ROD)
    for i, (xa, xb) in enumerate(LINES17):
        y = 290 + i * 48
        d.line([440, y, xa, y], fill=(90, 70, 50), width=8)
        d.line([1000, y, xb, y], fill=(90, 70, 50), width=8)
    k = ramp(t, 3.0, 11.0)
    for x, y, r, th in HOLES:
        if th < k:
            rr = r * min((k - th) * 4, 1)
            d.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=BG)
    a = ramp(t, 0.3, 0.8)
    text_c(d, (W / 2, 160), 'PAPYRUS DOES NOT LAST FOREVER', F_MED, A(WHITE, a))
    a2 = ramp(t, 3.2, 3.7)
    if a2 > 0:
        d.text((W / 2, 760), 'damp sea air · insects · mice', font=F_LABEL, fill=A(GREY, a2), anchor='mt')
    a5 = ramp(t, 12.5, 13.0) * (1 - ramp(t, 18.2, 18.5))
    if a5 > 0:
        card(d, 460, 380, 1460, 540, a5)
        text_c(d, (W / 2, 430), 'COPIED FOR ROME', F_MED, A(CYAN, a5))
        text_c(d, (W / 2, 495), 'Emperor Domitian, late 1st century AD', F_LABEL, A(WHITE, a5))
    a3 = ramp(t, 18.5, 19.0)
    if a3 > 0:
        card(d, 560, 380, 1360, 540, a3)
        text_c(d, (W / 2, 430), 'NO COPY?', F_MED, A(RED, a3))
        text_c(d, (W / 2, 495), 'then the book was gone', F_LABEL, A(WHITE, a3))
    top_label(img, 'THE QUIET ENEMY')
    return img

CAP17 = [(0, 4.5, 'And papyrus does not last forever.', ['papyrus', 'forever.']),
         (4.5, 9.5, 'In a damp coastal climate, with insects and mice, scrolls slowly fell apart.', ['damp', 'fell', 'apart.']),
         (9.5, 13.5, 'Books survived only by being copied, again and again.', ['copied,', 'again']),
         (13.5, 18.5, 'In the late first century AD, Emperor Domitian sent scribes here to copy books for Rome.', ['Domitian', 'scribes']),
         (18.5, 22, 'Without steady copying, books were quietly lost.', ['copying,', 'lost.'])]


# ---------- 18. war in the 270s and 290s ----------
CITY18 = [(60, 150, 170), (230, 120, 230), (370, 170, 150), (560, 140, 200), (720, 220, 160), (960, 130, 240),
          (1110, 170, 180), (1300, 150, 210), (1470, 200, 150), (1690, 160, 200)]

def c18(t):
    img, d = new()
    sky(d, (6, 8, 16), (40, 22, 26), 720)
    ground = 720
    d.rectangle([0, ground, W, H], fill=(18, 16, 16))
    fallen = ramp(t, 5.0, 8.0)
    for i, (x, w, h) in enumerate(CITY18):
        hh = h * (1 - 0.6 * fallen) if i % 2 == 0 else h
        d.rectangle([x, ground - hh, x + w, ground], fill=(52, 54, 66))
        d.rectangle([x - 6, ground - hh - 12, x + w + 6, ground - hh], fill=(70, 72, 88))
    arr = to_arr(img)
    for j, tb in enumerate((1.5, 2.6, 3.6, 5.2, 6.4, 10.0, 11.0)):
        if t > tb:
            f = math.exp(-(t - tb) * 1.5)
            glow(arr, 200 + (j * 290) % 1500, 650, 260, (255, 100, 40), 1.1 * f)
    glow(arr, 960, 720, 700, (150, 40, 20), 0.5 * ramp(t, 1.5, 3.0))
    img = to_img(arr)
    d = ImageDraw.Draw(img, 'RGBA')
    if t > 1.5:
        for m in range(18):
            flame(d, 60 + m * 105, ground + 2, (60 + 50 * (m % 3)) * ramp(t, 1.5, 3.0), t, m)
    a = ramp(t, 0.3, 0.8) * (1 - ramp(t, 8.8, 9.1))
    if a > 0:
        card(d, 560, 120, 1360, 210, a)
        text_c(d, (W / 2, 165), 'AD 270s · AURELIAN', F_MED, A(AMBER, a))
    a2 = ramp(t, 9.1, 9.4) * (1 - ramp(t, 13.0, 13.3))
    if a2 > 0:
        card(d, 560, 120, 1360, 210, a2)
        text_c(d, (W / 2, 165), 'AD 290s · DIOCLETIAN', F_MED, A(RED, a2))
    a3 = ramp(t, 13.3, 13.7)
    if a3 > 0:
        card(d, 360, 120, 1560, 280, a3)
        text_c(d, (W / 2, 170), 'THE MOST LIKELY END', F_MED, A(WHITE, a3))
        text_c(d, (W / 2, 240), "of the library's buildings, some historians think", F_LABEL, A(GREY, a3))
    a4 = ramp(t, 5.0, 5.4) * (1 - ramp(t, 9.0, 9.3))
    if a4 > 0:
        d.text((W / 2, 300), 'BRUCHEION · THE ROYAL QUARTER', font=F_LABEL, fill=A(WHITE, a4), anchor='mm')
    top_label(img, 'WAR COMES TO ALEXANDRIA')
    return img

CAP18 = [(0, 5, 'Then came war. In the early 270s AD, Emperor Aurelian fought rebels for Alexandria…', ['war.', '270s', 'Aurelian']),
         (5, 9.1, '…and the city lost most of the Brucheion, the royal quarter where the library stood.', ['Brucheion,', 'library']),
         (9.1, 13.3, 'In the late 290s, Emperor Diocletian besieged and sacked the city again.', ['290s,', 'Diocletian', 'sacked']),
         (13.3, 18, 'Some historians think the early 270s is when the library buildings were destroyed.', ['270s', 'destroyed.'])]


# ---------- 19. the daughter library ----------
def c19(t):
    img, d = new()
    sky(d, (6, 10, 20), (20, 30, 56), 720)
    d.rectangle([0, 720, W, H], fill=(30, 30, 30))
    fade = 1 - ramp(t, 5.8, 8.0)
    col = tuple(int(c * (0.3 + 0.7 * fade)) for c in STONE)
    lit = tuple(int(c * (0.3 + 0.7 * fade)) for c in STONE_LIT)
    temple(d, 960, 720, 520, 220, col, lit, cols=6)
    a = ramp(t, 0.3, 0.8)
    card(d, 560, 120, 1360, 210, a)
    text_c(d, (W / 2, 165), 'THE DAUGHTER LIBRARY', F_MED, A(WHITE, a))
    a2 = ramp(t, 5.5, 6.0)
    if a2 > 0:
        text_c(d, (W / 2, 300), 'LOST · AD 391', F_MED, A(RED, a2))
    top_label(img, 'A SECOND COLLECTION')
    return img

CAP19 = [(0, 5.5, 'A smaller daughter library, in another part of the city, survived into the 300s…', ['daughter', 'library,', '300s…']),
         (5.5, 9, '…until it, too, was destroyed, in 391.', ['destroyed,', '391.'])]


# ---------- 20. the tsunami of 365 ----------
CAM20 = Cam(26.0, 33.8, 70)
CITY20 = [(40, 180, 170), (240, 150, 220), (410, 200, 150), (640, 160, 190)]

def c20(t):
    if t < 9.0:
        img = draw_map(Image.new('RGB', (W, H)), CAM20)
        d = ImageDraw.Draw(img, 'RGBA')
        ex, ey = CAM20.xy(*CRETE_W)
        for i in range(6):
            tt = t - 0.6 - i * 0.5
            if tt > 0:
                r = 30 + tt * 170
                d.ellipse([ex - r, ey - r, ex + r, ey + r], outline=A(CYAN, 0.8 * max(0, 1 - tt / 4.0)), width=5)
        pin(d, ex, ey, 0.3, t, 'EPICENTRE · WESTERN CRETE', 'l', RED)
        ax, ay = CAM20.xy(*ALEX)
        pin(d, ax, ay, 2.5, t, 'ALEXANDRIA', 'l')
        a = ramp(t, 5.6, 6.1)
        if a > 0:
            card(d, 1220, 160, 1820, 330, a)
            text_c(d, (1520, 220), '↑ UP TO 10 m', F_MED, A(AMBER, a))
            text_c(d, (1520, 290), 'western Crete lifted', F_LABEL, A(WHITE, a))
        top_label(img, 'CHAPTER 7 · 21 JULY AD 365')
        return img
    t2 = t - 9.0
    img, d = new()
    sky(d, (6, 10, 20), (22, 34, 60), 760)
    ground = 600
    d.rectangle([0, ground, 860, H], fill=(44, 40, 34))
    for x, w, h in CITY20:
        d.rectangle([x, ground - h, x + w, ground], fill=(64, 72, 92))
        d.rectangle([x - 6, ground - h - 12, x + w + 6, ground - h], fill=(84, 94, 118))
        for c in range(3):
            cx = x + 20 + c * (w - 40) / 2
            d.rectangle([cx - 7, ground - h + 30, cx + 7, ground - 10], fill=(48, 54, 70))
    base = 640
    recede = 90 * ease(ramp(t2, 0.2, 1.6)) * (1 - ramp(t2, 3.0, 3.4))
    sea = base + recede
    wave_k = ramp(t2, 3.2, 6.0)
    shipx, shipy, stilt = 1300, sea - 6, 0.0
    roof = ground - 220 - 12
    if wave_k > 0:
        wx = lerp(1900, -300, ease(wave_k))
        wh = 360 * math.sin(math.pi * min(wave_k * 1.05, 1))
        poly = [(W + 10, H)]
        for i in range(0, 61):
            x = W + 10 - i * (W + 10 - wx + 300) / 60
            dx = x - wx
            yy = base - (wh * math.exp(-(dx / 280) ** 2) if dx > -40 else wh * math.exp(-(dx / 70) ** 2))
            poly.append((x, yy))
        poly.append((wx - 300, H))
        e = ease(ramp(t2, 3.2, 5.4))
        shipx = lerp(1300, 315, e); shipy = lerp(sea - 6, roof - 26, e) - 160 * math.sin(math.pi * e)
        stilt = -0.4 * math.sin(math.pi * e)
        d.polygon(poly, fill=(30, 80, 120, 235))
    if t2 >= 5.4:
        shipx, shipy, stilt = 315, roof - 26, 0.08
        d.rectangle([0, base - 10, W, H], fill=(20, 52, 84, 200))
    else:
        d.rectangle([860, sea, W, H], fill=(20, 52, 84))
    ship(d, shipx, shipy, 1.2, stilt, sail=t2 < 3.2)
    a = ramp(t2, 0.4, 0.8) * (1 - ramp(t2, 3.0, 3.3))
    if a > 0:
        text_c(d, (1380, 300), 'THE SEA PULLS BACK', F_MED, A(WHITE, a))
    a2 = ramp(t2, 5.4, 5.8)
    if a2 > 0:
        card(d, 980, 200, 1820, 360, a2)
        text_c(d, (1400, 255), 'SHIPS ON ROOFTOPS', F_MED, A(AMBER, a2))
        text_c(d, (1400, 320), 'Ammianus Marcellinus', F_LABEL, A(GREY, a2))
    top_label(img, 'THE TSUNAMI REACHES ALEXANDRIA')
    return img

CAP20 = [(0, 4.5, 'Then, on the 21st of July, AD 365, a great earthquake struck near Crete.', ['21st', 'July,', '365,', 'earthquake']),
         (4.5, 8.5, 'Parts of western Crete were lifted by up to ten metres.', ['ten', 'metres.']),
         (8.5, 12, 'At Alexandria, the sea pulled back from the shore… then it came back.', ['pulled', 'back']),
         (12, 17, 'The historian Ammianus wrote that great ships landed on the tops of buildings.', ['ships', 'tops', 'buildings.']),
         (17, 20.5, 'Many thousands of people drowned, he wrote.', ['thousands'])]


# ---------- 21. the drowned royal quarter ----------
def c21(t):
    img, d = new()
    sky(d, (10, 18, 40), (30, 50, 84), 260)
    d.rectangle([0, 260, W, H], fill=(12, 32, 56))
    sink = 180 * ease(ramp(t, 0.5, 6.0))
    floor = 520 + sink
    d.polygon([(0, floor), (W, floor - 40), (W, H), (0, H)], fill=(52, 46, 38))
    for i, x in enumerate(range(200, 1700, 160)):
        y = floor - 40 * x / W
        if i % 3 == 0:
            d.rectangle([x - 18, y - 120, x + 18, y], fill=STONE_LIT)
            d.rectangle([x - 28, y - 132, x + 28, y - 118], fill=STONE)
        else:
            d.rectangle([x - 70, y - 30, x + 70, y], fill=STONE_LIT)
            d.ellipse([x + 50, y - 34, x + 86, y + 2], fill=STONE)
    for i in range(16):
        y = 280 + i * 36
        if y < floor - 60:
            d.line([0, y, W, y], fill=(22, 48, 78), width=2)
    d.line([0, 260, W, 260], fill=(110, 170, 220), width=4)
    a = ramp(t, 5.0, 5.5)
    if a > 0:
        d.line([1760, 520, 1760, 520 + sink], fill=A(AMBER, a), width=5)
        d.polygon([(1745, 520 + sink - 16), (1775, 520 + sink - 16), (1760, 520 + sink)], fill=A(AMBER, a))
        d.text((1730, 520 + sink / 2), 'DROPPED 6+ m', font=F_LABEL, fill=A(AMBER, a), anchor='rm')
    a2 = ramp(t, 8.0, 8.5)
    if a2 > 0:
        card(d, 160, 110, 900, 240, a2)
        text_c(d, (530, 150), 'MAPPED SINCE 1992', F_MED, A(CYAN, a2))
        text_c(d, (530, 210), 'columns · streets · Antirhodos island', F_SMALL, A(WHITE, a2))
    top_label(img, "ALEXANDRIA'S EASTERN HARBOUR")
    return img

CAP21 = [(0, 5, 'Over the centuries, earthquakes and waves dragged the old royal quarter into the sea.', ['royal', 'quarter', 'sea.']),
         (5, 9, 'The harbour floor there dropped by more than six metres.', ['six', 'metres.']),
         (9, 14, 'Since 1992, divers have mapped its ruins: fallen columns, streets and a sunken island.', ['1992,', 'sunken', 'island.'])]


# ---------- 22. the later legend ----------
def c22(t):
    img, d = new()
    x0, x1, y = 200, 1720, 520
    def X(yr): return x0 + (x1 - x0) * (yr - 600) / 700
    d.line([x0, y, x1, y], fill=GREY, width=4)
    for yr in range(600, 1301, 100):
        d.line([X(yr), y - 12, X(yr), y + 12], fill=GREY, width=3)
        d.text((X(yr), y + 30), f'AD {yr}', font=F_SMALL, fill=GREY, anchor='mt')
    a = ramp(t, 0.4, 0.8)
    d.ellipse([X(642) - 16, y - 16, X(642) + 16, y + 16], fill=A(AMBER, a))
    d.text((X(642), y - 40), 'ARAB CONQUEST · 642', font=F_LABEL, fill=A(WHITE, a), anchor='ls')
    k = ease(ramp(t, 5.8, 8.4))
    if k > 0:
        d.line([X(642), y, X(lerp(642, 1210, k)), y], fill=A(CYAN, 1), width=10)
        text_c(d, (X(lerp(642, 1210, k / 2)), y + 110), '~ SIX CENTURIES OF SILENCE', F_LABEL, A(CYAN, ramp(t, 6.0, 6.4)))
    a2 = ramp(t, 8.4, 8.8)
    if a2 > 0:
        d.ellipse([X(1210) - 16, y - 16, X(1210) + 16, y + 16], fill=A(CYAN, a2))
        d.text((X(1210), y - 40), 'STORY FIRST APPEARS', font=F_LABEL, fill=A(WHITE, a2), anchor='rs')
    a3 = ramp(t, 9.4, 9.8)
    if a3 > 0:
        s = lerp(1.6, 1.0, ease(ramp(t, 9.4, 9.8)))
        f = font('InterDisplay-Black.otf', int(110 * s))
        d.rounded_rectangle([W / 2 - 330, 170, W / 2 + 330, 330], radius=18, outline=A(RED, a3), width=10)
        text_c(d, (W / 2, 250), 'FICTION', f, A(RED, a3))
    top_label(img, 'CHAPTER 8 · HOW IT WAS REALLY LOST')
    return img

CAP22 = [(0, 4.6, 'A famous later story blames the Arab conquest of Egypt, in 642 AD.', ['later', 'story', '642']),
         (4.6, 8.8, 'But that story first appears about six centuries later.', ['six', 'centuries']),
         (8.8, 12, 'Scholars widely agree it is fiction.', ['fiction.'])]


# ---------- 23. what was lost ----------
def c23(t):
    img, d = new()
    a = ramp(t, 0.3, 0.8)
    text_c(d, (W / 2, 160), 'WHAT WAS LOST?', F_MED, A(WHITE, a))
    n = int(110 * ease(ramp(t, 4.0, 7.0)))
    keep = {7, 19, 33, 48, 61, 77, 94}
    gone = ramp(t, 8.0, 10.0)
    for i in range(n):
        r, c = divmod(i, 22)
        x, y = 204 + c * 72, 290 + r * 90
        if i in keep:
            scroll_icon(d, x, y, 1.0, 1, PAPER if gone < 1 else (255, 190, 110))
        else:
            scroll_icon(d, x, y, 1.0, 1 - 0.85 * gone)
    a2 = ramp(t, 4.0, 4.4)
    out = 1 - ramp(t, 8.0, 8.4)
    if a2 * out > 0:
        d.text((W / 2, 740), 'SOPHOCLES · OVER 100 PLAYS', font=F_MED, fill=A(GREY, a2 * out), anchor='mt')
    a5 = ramp(t, 8.4, 8.8)
    if a5 > 0:
        d.text((W / 2, 740), 'ONLY 7 SURVIVE COMPLETE', font=F_MED, fill=A(AMBER, a5), anchor='mt')
    top_label(img, 'THE COST')
    return img

CAP23 = [(0, 4, 'We will never know exactly what was lost.', ['never', 'know']),
         (4, 8, 'Sophocles alone is thought to have written over a hundred plays.', ['Sophocles', 'hundred']),
         (8, 11.5, 'Only seven survive complete.', ['seven'])]


# ---------- 24. timeline + end ----------
EVENTS = [(-295, 'c. 295 BC', 'FOUNDED', CYAN),
          (-145, 'c. 145 BC', 'SCHOLARS EXPELLED', AMBER),
          (-48, '48 BC', "CAESAR'S FIRE", AMBER),
          (100, 'ROMAN ERA', 'NEGLECT', AMBER),
          (272, 'AD 270s', 'WAR', AMBER),
          (365, 'AD 365', 'TSUNAMI', AMBER),
          (391, 'AD 391', 'LAST LIBRARY LOST', WHITE)]

def tx(y):
    return 160 + (y + 330) / 760 * 1600

def c24(t):
    img, d = new()
    k = ease(ramp(t, 0.3, 9.0))
    cur = lerp(-330, 430, k)
    yy = 470
    d.line([tx(-330), yy, tx(430), yy], fill=(40, 50, 68), width=6)
    d.line([tx(-330), yy, tx(cur), yy], fill=AMBER, width=6)
    for i, (y, l1, l2, col) in enumerate(EVENTS):
        if cur >= y:
            a = min((cur - y) / 25, 1)
            x = tx(y)
            d.ellipse([x - 12, yy - 12, x + 12, yy + 12], fill=A(col, a))
            up = i % 2 == 0
            ty = yy - 50 if up else yy + 50
            d.text((x, ty - (36 if up else 0)), l1, font=F_SMALL, fill=A(col, a), anchor='mt' if not up else 'ms')
            d.text((x, ty + (0 if up else 40)), l2, font=F_SMALL, fill=A(WHITE, a), anchor='ms' if up else 'mt')
    a = ramp(t, 9.5, 10.0)
    if a > 0:
        card(d, 460, 140, 1460, 250, a)
        text_c(d, (W / 2, 195), 'NOT ONE GREAT FIRE', F_MED, A(WHITE, a))
    a2 = ramp(t, 19.0, 19.5)
    if a2 > 0:
        d.rectangle([0, 0, W, H], fill=(7, 11, 20, int(215 * a2)))
        text_c(d, (W / 2, 380), 'FOLLOW', F_HUGE, A(WHITE, a2))
        text_c(d, (W / 2, 500), 'for more unexplained history', F_MED, A(AMBER, a2))
    top_label(img, 'HOW IT WAS REALLY LOST', 1 - a2)
    return img

CAP24 = [(0, 5, "The Library of Alexandria wasn't destroyed in one night.", ["wasn't", 'one', 'night.']),
         (5, 10, 'It faded over hundreds of years: purges, fire, neglect, war, and the sea.', ['hundreds', 'years:']),
         (10, 14.5, 'Not one great fire. A slow forgetting.', ['slow', 'forgetting.']),
         (14.5, 19, 'Knowledge survives only as long as someone keeps copying it, and caring for it.', ['copying', 'caring'])]


SCENES = [
    ('c01', c01, 11.5, CAP01), ('c02', c02, 6.0, CAP02), ('c03', c03, 11.5, CAP03), ('c04', c04, 18.5, CAP04),
    ('c05', c05, 6.5, CAP05), ('c06', c06, 15.5, CAP06), ('c07', c07, 17.5, CAP07), ('c08', c08, 18.5, CAP08),
    ('c09', c09, 10.0, CAP09), ('c10', c10, 10.0, CAP10), ('c11', c11, 20.5, CAP11), ('c12', c12, 16.5, CAP12),
    ('c13', c13, 13.0, CAP13), ('c14', c14, 17.0, CAP14), ('c15', c15, 16.0, CAP15), ('c16', c16, 13.5, CAP16),
    ('c17', c17, 22.0, CAP17), ('c18', c18, 18.0, CAP18), ('c19', c19, 9.0, CAP19), ('c20', c20, 20.5, CAP20),
    ('c21', c21, 14.0, CAP21), ('c22', c22, 12.0, CAP22), ('c23', c23, 11.5, CAP23), ('c24', c24, 23.0, CAP24),
]

SPOKEN = {
    "Alexander the Great founded Alexandria on Egypt's Mediterranean coast in about 331 BC.":
        "Alexander the Great founded Alexandria, on Egypt's Mediterranean coast, in about three thirty-one B.C.",
    'Around 295 BC, Ptolemy the First gave a scholar from Athens, Demetrius of Phalerum, a task…':
        'Around two ninety-five B.C., Ptolemy the First gave a scholar from Athens, Demetrius of Phaleron, a task:',
    '…to create a library, and a research institute called the Mouseion.':
        'to create a library, and a research institute called the Mouseyon.',
    'According to the Greek doctor Galen, Ptolemy the Third gave an order…':
        'According to the Greek doctor Galen, Ptolemy the Third gave an order:',
    '…books found on ships arriving in Alexandria were to be taken and copied.':
        'books found on ships arriving in Alexandria were to be taken, and copied.',
    'Galen tells another story. Ptolemy the Third borrowed a treasure from Athens…':
        'Galen tells another story. Ptolemy the Third borrowed a treasure from Athens:',
    '…the official copies of the plays of Aeschylus, Sophocles and Euripides.':
        'the official copies of the plays of Eeskilus, Soffocleez, and Yoo-ripideez.',
    'Ancient writers give totals from about 55,000 to 700,000 scrolls.':
        'Ancient writers give totals from about fifty-five thousand, to seven hundred thousand scrolls.',
    'Modern estimates go as high as 400,000. Nobody really knows.':
        'Modern estimates go as high as four hundred thousand. Nobody really knows.',
    'Its first head librarian, Zenodotus, produced the first critical edition of Homer…':
        'Its first head librarian, Zenoddotus, produced the first critical edition of Homer,',
    '…and divided the Iliad and the Odyssey into twenty-four books each.':
        'and divided the Iliad and the Odyssey into twenty-four books each.',
    'The poet Callimachus compiled the Pinakes, a huge catalogue of authors and their works…':
        'The poet Kalimmakus compiled the Pinnakeez, a huge catalogue of authors and their works,',
    '…120 books long, often called the first library catalogue in the West.':
        'a hundred and twenty books long. It is often called the first library catalogue in the West.',
    'Around 240 BC, the library got a new head: Eratosthenes.':
        'Around two forty B.C., the library got a new head: Erra-tosthuneez.',
    'He compared the noon shadow at midsummer in Syene, far up the Nile…':
        'He compared the noon shadow at midsummer in Sy-eenee, far up the Nile,',
    'His answer, 250,000 stadia, was surprisingly accurate.':
        'His answer, two hundred and fifty thousand stadia, was surprisingly accurate.',
    'The first real blow came around 145 BC.': 'The first real blow came around a hundred and forty-five B.C.',
    'In a fight over the throne, Ptolemy the Eighth drove foreign scholars out of Alexandria…':
        'In a fight over the throne, Ptolemy the Eighth drove foreign scholars out of Alexandria,',
    '…including the head librarian, Aristarchus of Samothrace.':
        'including the head librarian, Arristarkus of Samothrace.',
    'In 48 BC, Julius Caesar was trapped in Alexandria…': 'In forty-eight B.C., Julius Caesar was trapped in Alexandria,',
    '…caught up in a war between Cleopatra and her brother, Ptolemy the Thirteenth.':
        'caught up in a war between Cleopatra, and her brother, Ptolemy the Thirteenth.',
    'Seneca, quoting a lost work, gave a number: 40,000 scrolls.':
        'Senneca, quoting a lost work, gave a number: forty thousand scrolls.',
    'Then came war. In the early 270s AD, Emperor Aurelian fought rebels for Alexandria…':
        'Then came war. In the early two-seventies A.D., Emperor Aurelian fought rebels for Alexandria,',
    '…and the city lost most of the Brucheion, the royal quarter where the library stood.':
        'and the city lost most of the Broo-kayon, the royal quarter where the library stood.',
    'In the late 290s, Emperor Diocletian besieged and sacked the city again.':
        'In the late two-nineties, Emperor Dye-oh-cleeshun besieged and sacked the city again.',
    'Some historians think the early 270s is when the library buildings were destroyed.':
        "Some historians think the early two-seventies is when the library's buildings were destroyed.",
    'A smaller daughter library, in another part of the city, survived into the 300s…':
        'A smaller daughter library, in another part of the city, survived into the three-hundreds,',
    '…until it, too, was destroyed, in 391.': 'until it, too, was destroyed, in three ninety-one.',
    'Then, on the 21st of July, AD 365, a great earthquake struck near Crete.':
        'Then, on the twenty-first of July, A.D. three sixty-five, a great earthquake struck near Crete.',
    'At Alexandria, the sea pulled back from the shore… then it came back.':
        'At Alexandria, the sea pulled back from the shore... then, it came back.',
    'The historian Ammianus wrote that great ships landed on the tops of buildings.':
        'The historian Ammy-ah-nus wrote that great ships landed on the tops of buildings.',
    'Since 1992, divers have mapped its ruins: fallen columns, streets and a sunken island.':
        'Since nineteen ninety-two, divers have mapped its ruins: fallen columns, streets, and a sunken island.',
    'A famous later story blames the Arab conquest of Egypt, in 642 AD.':
        'A famous later story blames the Arab conquest of Egypt, in six forty-two A.D.',
    'Sophocles alone is thought to have written over a hundred plays.':
        'Soffocleez alone is thought to have written over a hundred plays.',
    'Not one great fire. A slow forgetting.': 'Not one great fire. A slow forgetting.',
}


def SFX(tr, G):
    tr.wind([(0, 0.7), (G('c02', 0), 0.6), (G('c03', 0), 0.8), (G('c06', 0), 0.4), (G('c09', 0), 0.6),
             (G('c13', 0), 0.4), (G('c16', 0), 0.8), (G('c18', 0), 0.5), (G('c20', 0), 0.6), (G('c22', 0), 0.7),
             (G('c24', 22.0), 0.7), (G('c24', 23.0), 0.0)])
    tr.crackle(G('c01', 0.3), G('c01', 7.0), 0.2)
    tr.rumble(G('c01', 0.3), G('c01', 5.0), 0.15)
    tr.whoosh(G('c03', 0.2), G('c03', 4.0), 0.1, 300, 1200)
    tr.whoosh(G('c05', 0.5), G('c05', 4.0), 0.06, 500, 2000)
    tr.waves(G('c06', 0), G('c06', 15.5), 0.18)
    tr.whoosh(G('c07', 4.6), G('c07', 8.0), 0.08, 400, 1600)
    tr.whoosh(G('c11', 4.5), G('c11', 6.0), 0.06, 600, 2400)
    tr.whoosh(G('c12', 3.8), G('c12', 7.5), 0.08, 400, 1600)
    tr.waves(G('c13', 0), G('c14', 17.0), 0.12)
    tr.crackle(G('c13', 9.0), G('c14', 17.0), 0.24)
    tr.rumble(G('c14', 0.3), G('c14', 4.0), 0.15)
    tr.wind([(0, 0), (G('c17', 4.5), 0), (G('c17', 6.0), 0.3), (G('c17', 21.0), 0.3), (G('c17', 22.0), 0)])
    tr.boom(G('c18', 1.5), 0.55)
    tr.boom(G('c18', 2.6), 0.45)
    tr.boom(G('c18', 3.6), 0.5)
    tr.crackle(G('c18', 1.5), G('c18', 17.5), 0.18)
    tr.snaps(G('c18', 5.0), G('c18', 8.0), 40, 0.2)
    tr.boom(G('c18', 10.0), 0.5)
    tr.boom(G('c18', 11.0), 0.45)
    tr.rumble(G('c20', 0.3), G('c20', 5.0), 0.35)
    tr.waves(G('c20', 9.0), G('c20', 20.5), 0.25)
    tr.whoosh(G('c20', 12.2), G('c20', 14.4), 0.3, 150, 900)
    tr.snaps(G('c20', 14.3), G('c20', 14.7), 12, 0.25)
    tr.rumble(G('c21', 0.5), G('c21', 6.0), 0.12)
    tr.waves(G('c21', 0), G('c21', 14.0), 0.12)
