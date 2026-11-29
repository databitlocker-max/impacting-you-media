"""Case #5 — Golden State Killer. Scene renderer built on the Case #1 toolkit (helpers/assets from ty2/render.py)."""
import json, math, os, re, subprocess, sys
import numpy as np
_argv = sys.argv[:]; sys.argv = ["x", "none"]
sys.path.insert(0, "/home/claude/ty2"); sys.path.insert(0, "/home/claude/pfp")
import render as R
sys.argv = _argv
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE = "/home/claude/gsk"
W, H, FPS = 1080, 1920, 30
F, ease, eob, paste_rot, typed = R.F, R.ease, R.eob, R.paste_rot, R.typed
class _RR:
    @staticmethod
    def text_c(d, xy, s, f, fill, anchor="mm", stroke=0, sfill=(0, 0, 0)):
        d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)
    @staticmethod
    def pill(d, cx, cy, s, f, bg, fg, pad=(26, 14)):
        b = d.textbbox((0, 0), s, font=f); w, h = b[2]-b[0], b[3]-b[1]
        d.rounded_rectangle([cx-w/2-pad[0], cy-h/2-pad[1]-4, cx+w/2+pad[0], cy+h/2+pad[1]+4], radius=18, fill=bg)
        d.text((cx, cy), s, font=f, fill=fg, anchor="mm")
RR = _RR
RED, AMBER, PAPER, INK, WHITE, GREY = R.RED, R.AMBER, R.PAPER, R.INK, R.WHITE, R.GREY
GREEN = (88, 140, 90)

def load_tl():
    J = json.load(open(BASE + "/timeline.json"))
    return {int(k): v for k, v in J["scenes"].items()}, J["order"]
TL, ORDER = load_tl() if os.path.exists(BASE + "/timeline.json") else ({}, [])
DUR = {k: v["dur"] for k, v in TL.items()}; NF = {k: v["nf"] for k, v in TL.items()}

# ---------- background & helpers ----------
rs = np.random.RandomState(9)
RAIN = [(rs.uniform(0, W), rs.uniform(0, H), rs.uniform(30, 70), rs.uniform(0.6, 1.4)) for _ in range(160)]
def rain(img, t, k=1.0, col=(170, 185, 210, 70)):
    d = ImageDraw.Draw(img, "RGBA")
    for (x, y, L, sp) in RAIN[:int(160*k)]:
        yy = (y + t * 1400 * sp) % (H + 100) - 50; xx = (x - t * 220 * sp) % W
        d.line([(xx, yy), (xx - L*0.16, yy + L)], fill=col, width=2)
def night_sky(seed=1):
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([10, 14, 24]), np.array([22, 24, 34])
    a = (top*(1-y)[..., None] + bot*y[..., None]) * np.ones((1, W, 1))
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")
SKY = night_sky()
def clouds(img, t, a=60):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(7):
        x = (k * 260 + t * 25) % (W + 600) - 300; y = 200 + (k * 137) % 700
        d.ellipse([x, y, x + 520, y + 170], fill=(60, 66, 84, a))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(40)))
def lightning(img, t, at):
    if at <= t < at + 0.35:
        k = 1 - (t - at) / 0.35
        img.alpha_composite(Image.new("RGBA", img.size, (220, 230, 255, int(170 * k * (0.6 + 0.4*math.sin(t*90))))))

def map_base(img, view):
    """Simple Pacific Northwest map: coastline, Columbia River, cities."""
    def mp(lon, lat):
        cx, cy, s = view; return (W/2 + (lon - cx) * s * 0.69, 900 - (lat - cy) * s)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([60, 420, W-60, 1330], fill=(30, 28, 26, 255))
    coast = [(-124.7, 48.4), (-124.1, 46.9), (-123.95, 46.2), (-124.0, 45.0), (-124.1, 44.0), (-124.2, 43.0)]
    sea = [mp(*p) for p in coast] + [mp(-126.5, 43.0), mp(-126.5, 48.4)]
    d.polygon(sea, fill=(22, 38, 58, 255))
    sound = [(-122.4, 48.2), (-122.25, 47.6), (-122.4, 47.25), (-122.9, 47.1), (-122.6, 47.6), (-122.7, 48.1)]
    d.polygon([mp(*p) for p in sound], fill=(22, 38, 58, 255))
    river = [(-123.95, 46.25), (-123.4, 46.2), (-123.0, 46.1), (-122.8, 45.9), (-122.75, 45.65), (-122.6, 45.6), (-121.9, 45.62), (-121.2, 45.68)]
    d.line([mp(*p) for p in river], fill=(70, 110, 150, 255), width=8)
    for x in range(60, W-60, 60): d.line([(x, 420), (x, 1330)], fill=(40, 38, 35, 255), width=1)
    for y in range(420, 1330, 60): d.line([(60, y), (W-60, y)], fill=(40, 38, 35, 255), width=1)
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rectangle([60, 420, W-60, 1330], fill=255)
    img.paste(lay, (0, 0), m)
    ImageDraw.Draw(img, "RGBA").rectangle([60, 420, W-60, 1330], outline=(90, 84, 74), width=3)
    return mp
def pin(d, p, label, right=True, col=RED):
    x, y = p
    d.ellipse([x-15, y-15, x+15, y+15], fill=col, outline=(255, 230, 230), width=4)
    d.text((x + (26 if right else -26), y), label, font=F(32, "t"), fill=PAPER, anchor="lm" if right else "rm", stroke_width=4, stroke_fill=(0, 0, 0))

# ---------- Case #5 props ----------
CLIP_NPR18 = R.make_clipping("NPR", "APR 27, 2018", "In Hunt For Golden State Killer, Investigators Uploaded His DNA To Genealogy Site")
CLIP_NPR20 = R.make_clipping("NPR", "AUG 21, 2020", "Golden State Killer Sentenced To Life In Prison Without Possibility Of Parole")
ST_UNSOLVED = R.ST_UNSOLVED
ST_COLD = R.make_stamp("COLD CASE", 100, (90, 150, 220))
ST_MATCH = R.make_stamp("MATCH", 120)
ST_NOMATCH = R.make_stamp("NO MATCH", 90)
ST_ARREST = R.make_stamp("ARRESTED", 100)
ST_LIFE = R.make_stamp("LIFE IN PRISON", 76)
BLUE = (110, 170, 255)
CARD_SUS = R.make_card("SUSPECT", [("AGE", "72"), ("1970s JOB", "POLICE OFFICER"), ("HOME", "CITRUS HEIGHTS, CA")], w=800, h=470)
def houses(d, lights, a=255):
    for k in range(5):
        x = 70 + k*196; y = 1180; w = 170
        d.rectangle([x, y - 170, x + w, y + 120], fill=(14, 14, 18, a)); d.polygon([(x - 12, y - 170), (x + w/2, y - 270), (x + w + 12, y - 170)], fill=(14, 14, 18, a))
        for j, (wx, wy) in enumerate([(x + 24, y - 120), (x + 100, y - 120), (x + 24, y - 30), (x + 100, y - 30)]):
            on = lights[(k*4 + j) % len(lights)]
            d.rectangle([wx, wy, wx + 46, wy + 56], fill=(255, 206, 120, int(a*0.9)) if on else (24, 26, 32, a))
def vial(d, cx, cy, s=1.0, a=255):
    d.rounded_rectangle([cx - 44*s, cy - 170*s, cx + 44*s, cy + 170*s], radius=int(44*s), fill=(200, 220, 240, int(a*0.25)), outline=(210, 220, 235, a), width=5)
    d.rounded_rectangle([cx - 38*s, cy - 10*s, cx + 38*s, cy + 164*s], radius=int(38*s), fill=(180, 40, 50, int(a*0.8)))
    d.rectangle([cx - 54*s, cy - 196*s, cx + 54*s, cy - 160*s], fill=(60, 60, 66, a))
def helix(d, cx, cy, h, t, a=255, w=70):
    n = int(h/14)
    for j in range(n):
        y = cy - h/2 + j*14; ph = j*0.42 + t*3; ox = w*math.sin(ph)
        c1, c2 = (BLUE[0], BLUE[1], BLUE[2], a), (255, 140, 110, a)
        if j % 3 == 0: d.line([(cx - ox, y), (cx + ox, y)], fill=(160, 160, 170, int(a*0.6)), width=3)
        d.ellipse([cx + ox - 7, y - 7, cx + ox + 7, y + 7], fill=c1); d.ellipse([cx - ox - 7, y - 7, cx - ox + 7, y + 7], fill=c2)
def browser(img, cx, cy, w, h, title, a=255):
    d = ImageDraw.Draw(img, "RGBA"); x0, y0 = cx - w/2, cy - h/2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=18, fill=(236, 232, 222, a), outline=(120, 116, 106, a), width=3)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 56], radius=18, fill=(70, 74, 82, a)); d.rectangle([x0, y0 + 36, x0 + w, y0 + 56], fill=(70, 74, 82, a))
    for k, c in enumerate([(230, 90, 80), (230, 190, 70), (110, 190, 100)]): d.ellipse([x0 + 20 + k*30, y0 + 18, x0 + 40 + k*30, y0 + 38], fill=c + (a,))
    d.text((cx, y0 + 28), title, font=F(26, "t"), fill=(230, 230, 230, a), anchor="mm")
    return d, x0, y0
def person(d, x, y, s=1.0, col=(90, 86, 80), a=255):
    d.ellipse([x - 16*s, y - 44*s, x + 16*s, y - 12*s], fill=col + (a,)); d.rounded_rectangle([x - 26*s, y - 8*s, x + 26*s, y + 34*s], radius=int(14*s), fill=col + (a,))
TREE = [[(540, 470)], [(330, 640), (750, 640)], [(200, 810), (440, 810), (640, 810), (880, 810)],
        [(130, 980), (270, 980), (390, 980), (510, 980), (590, 980), (700, 980), (820, 980), (950, 980)]]
# ---------- captions ----------
KEY = re.compile(r"\d|ghost|DNA|caught|murders|attacks|match|cold|relative|cousins|tree|fits|police|officer|arrested|life|killer", re.I)
REDW = re.compile(r"murders|attacks|killer|ghost|police", re.I)
def groups(i):
    gs, cur = [], []
    for w in TL[i]["words"]:
        if w is None:
            if cur: gs.append(cur); cur = []
            continue
        cur.append(tuple(w))
        if len(cur) >= 3 or re.search(r"[.,?!:]\"?$", w[0]): gs.append(cur); cur = []
    if cur: gs.append(cur)
    return gs
GROUPS = {i: groups(i) for i in TL}
def caption(img, i, t, y=1600):
    d = ImageDraw.Draw(img, "RGBA"); g = None
    for gg in GROUPS[i]:
        if gg[0][1] - 0.05 <= t <= gg[-1][2] + 0.3: g = gg
    if g is None: return
    f = F(88); sp = d.textlength(" ", font=f) * 1.9
    tw = sum(d.textlength(w, font=f) for w, _, _ in g) + sp * (len(g) - 1)
    if tw > 1000:
        f = F(88 * 1000 / tw); sp = d.textlength(" ", font=f) * 1.9; tw = sum(d.textlength(w, font=f) for w, _, _ in g) + sp * (len(g) - 1)
    x = W/2 - tw/2
    for w, a, b in g:
        on = t >= a - 0.03
        col = (RED if REDW.search(w) else AMBER) if KEY.search(w) else WHITE
        if not on: col = (255, 255, 255, 90)
        wl = d.textlength(w, font=f); sc = 1 + 0.1*max(0, 1-(t-a)/0.14) if on and t-a < 0.14 else 1
        d.text((x + wl/2, y), w, font=F(f.size*sc), fill=col, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
        x += wl + sp
def chip(img):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([50, 80, 590, 140], radius=30, fill=(0, 0, 0, 170), outline=(90, 84, 74), width=2)
    d.ellipse([72, 99, 94, 121], fill=RED)
    d.text((110, 110), "IMPACTING YOU", font=F(30, "p"), fill=AMBER, anchor="lm")
    d.text((362, 110), "·  CASE #5", font=F(30, "t"), fill=PAPER, anchor="lm")
def years_now(i, t):
    if i < 1: return None
    if i in (1, 2): return 0
    if i == 3: return 11 + int(32 * ease((t - 0.2) / max(0.5, DUR[3] - 0.6)))
    if i < 9: return 43
    return "CAUGHT"
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA"); m = years_now(i, t)
    caught = m == "CAUGHT"; col = (110, 200, 120) if caught else (RED if m else GREY)
    d.rounded_rectangle([600, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=col if m else (90, 84, 74), width=2)
    d.text((626, 110), "YEARS UNCAUGHT", font=F(26, "t"), fill=PAPER, anchor="lm")
    d.text((1005, 110), "--" if m is None else str(m), font=F(34 if caught else 38, "t"), fill=col, anchor="rm")
def clip_anim(img, clip, t, t0, dur, cy, sc=1.0, ang=-2):
    if t < t0 or t > t0 + dur: return
    a = ease((t - t0)/0.35); b = ease((t0 + dur - t)/0.3)
    paste_rot(img, clip, W/2 + (1-a)*900 - (1-b)*900, cy, ang + 1.5*(1-a), sc)
def shake(t, amp): return (amp*math.sin(t*71)*math.cos(t*13), amp*math.cos(t*61)*math.sin(t*7+1))
def wall(img):
    d = ImageDraw.Draw(img, "RGBA"); d.rectangle([0, 300, W, 1480], fill=(44, 22, 26, 255))
    for yy in range(330, 1480, 64):
        for xx in range(20 + (yy // 64 % 2) * 32, W, 64): d.ellipse([xx - 9, yy - 13, xx + 9, yy + 13], outline=(60, 32, 36), width=2)
    d.rectangle([0, 1440, W, 1480], fill=(30, 18, 16))
def spot(img, x, y, r=420, a=90):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - r, y - r, x + r, y + r], fill=(255, 230, 180, a)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(110)))
def label(d, xy, s, a=255, col=PAPER, size=30):
    b = d.textbbox((0, 0), s, font=F(size, "t")); w = b[2] - b[0]
    d.rounded_rectangle([xy[0] - w/2 - 20, xy[1] - 26, xy[0] + w/2 + 20, xy[1] + 26], radius=26, fill=(0, 0, 0, int(200*a/255)))
    d.text(xy, s, font=F(size, "t"), fill=col + (a,), anchor="mm")

# ---------- scenes ----------
def frame(i, t, f):
    S = TL[i]["sents"]; dur = DUR[i]
    img = R.BG.copy().convert("RGBA"); amp = 0
    def wt(word, nth=0):
        n = 0
        for w in TL[i]["words"]:
            if w and re.sub(r"\W", "", w[0]).lower() == word:
                if n == nth: return w[1]
                n += 1
        return None
    if i == 0:
        img = SKY.copy(); d = ImageDraw.Draw(img, "RGBA")
        houses(d, [((k*7 + int(t*1.5)) % 5) > 1 for k in range(20)])
        sx = 540 + 30*math.sin(t*0.8)
        d.ellipse([sx - 40, 1100, sx + 40, 1180], fill=(4, 4, 6)); d.polygon([(sx - 70, 1500), (sx - 60, 1180), (sx + 60, 1180), (sx + 70, 1500)], fill=(4, 4, 6))
        d.rectangle([0, 1300, W, H], fill=(8, 8, 10))
        RR.text_c(d, (W/2, 420), "40+ YEARS", F(130, "p"), RED, stroke=8); RR.text_c(d, (W/2, 540), "UNCAUGHT", F(70, "t"), PAPER, stroke=5)
        tc = wt("caught")
        if tc is not None and t > tc - 0.2:
            q = ease((t - tc + 0.2)/0.4); helix(d, 880, 760, 360*q, t, int(255*q), 50)
            R.stamp_slam(img, R.make_stamp("CAUGHT BY DNA", 76), W/2 - 80, 760, t - tc, -8, 0.9); amp = 12*max(0, 1 - (t - tc)/0.4)
    elif i == 1:
        img = SKY.copy(); d = ImageDraw.Draw(img, "RGBA")
        n_off = int(t*3)
        houses(d, [k >= n_off for k in range(20)])
        typed(d, (W/2, 330), "CALIFORNIA  ·  1970s", t - 0.1, 22, F(52, "t"), AMBER, "mm")
        d.rectangle([0, 1300, W, H], fill=(8, 8, 10))
        if t > S[1][1]:
            q = ease((t - S[1][1])/0.6); x = 330; y = 1060
            d.polygon([(x, y), (x + 46, y - 30*q), (x + 46, y + 56 - 30*q), (x, y + 56)], fill=(40, 44, 52))
            label(d, (W/2, 760), "WHILE FAMILIES SLEEP", int(255*q), PAPER, 34)
    elif i == 2:
        d = ImageDraw.Draw(img, "RGBA")
        t13 = 0.12
        if t > t13 - 0.1:
            q = eob((t - t13 + 0.1)/0.3); RR.text_c(d, (W/2, 420), "13 MURDERS", F(int(110*max(q, 0.05)), "p"), RED, stroke=8)
        td = wt("dozens")
        if td is not None and t > td: RR.text_c(d, (W/2, 540), "DOZENS OF ATTACKS", F(60, "t"), PAPER, stroke=5)
        if t > S[1][1] - 0.2:
            q = ease((t - S[1][1] + 0.2)/0.4); vial(d, 300, 930, 1.0, int(255*q)); label(d, (300, 1160), "CRIME-SCENE DNA", int(255*q), PAPER, 28)
            bx = 560; d.rounded_rectangle([bx, 860, bx + 430, 1000], radius=16, fill=(20, 22, 28, int(230*q)), outline=(90, 84, 74, int(255*q)), width=3)
            d.text((bx + 215, 900), "POLICE DATABASE", font=F(28, "t"), fill=PAPER + (int(255*q),), anchor="mm")
            dots = "." * (1 + int(t*4) % 3)
            d.text((bx + 215, 950), "SEARCHING" + dots, font=F(30, "t"), fill=AMBER + (int(255*q),), anchor="mm")
        tm = wt("match")
        if tm is not None and t > tm: R.stamp_slam(img, ST_NOMATCH, 775, 930, t - tm, -6, 0.75)
    elif i == 3:
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([250, 860, 830, 1260], fill=(150, 116, 70)); d.rectangle([230, 820, 850, 880], fill=(170, 134, 84))
        d.text((540, 1010), "EVIDENCE", font=F(70, "t"), fill=INK, anchor="mm"); d.text((540, 1100), "CASE FILE · GOLDEN STATE KILLER", font=F(30, "t"), fill=INK, anchor="mm")
        yr = 1986 + int(31 * ease((t - 0.2)/max(0.5, dur - 0.6)))
        d.rounded_rectangle([360, 420, 720, 720], radius=20, fill=PAPER); d.rectangle([360, 420, 720, 500], fill=RED)
        d.text((540, 462), "YEAR", font=F(34, "t"), fill=(255, 240, 230), anchor="mm"); d.text((540, 610), str(yr), font=F(110, "p"), fill=INK, anchor="mm")
        tc = wt("cold")
        if tc is not None and t > tc: R.stamp_slam(img, ST_COLD, 560, 1040, t - tc, -10, 0.9)
    elif i == 4:
        q = ease((t - 0.05)/0.4)
        d, x0, y0 = browser(img, W/2, 860, 900, 760, "free genealogy site", int(255*q))
        d.text((W/2, y0 + 130), "FIND YOUR RELATIVES", font=F(46, "p"), fill=INK + (int(255*q),), anchor="mm")
        for k in range(6): person(d, 230 + k*124, y0 + 300, 1.3, (120, 116, 108), int(255*q))
        tu = wt("upload")
        if tu is not None and t > tu:
            p = min(1, (t - tu)/1.6); d.rounded_rectangle([x0 + 90, y0 + 450, x0 + 810, y0 + 500], radius=24, fill=(210, 204, 190))
            d.rounded_rectangle([x0 + 90, y0 + 450, x0 + 90 + 720*p, y0 + 500], radius=24, fill=RED)
            d.text((W/2, y0 + 560), f"UPLOADING CRIME-SCENE DNA… {int(p*100)}%", font=F(28, "t"), fill=INK, anchor="mm")
        tcz = wt("cousins")
        if tcz is not None and t > tcz: label(d, (W/2, y0 + 660), "LONG-LOST COUSINS", 255, AMBER, 32)
    elif i == 5:
        d, x0, y0 = browser(img, W/2, 860, 900, 760, "free genealogy site")
        q = eob((t - 0.15)/0.4)
        d.text((W/2, y0 + 150), "1 MATCH FOUND", font=F(int(64*max(q, 0.05)), "p"), fill=(40, 140, 70), anchor="mm")
        person(d, W/2, y0 + 380, 2.6, (40, 140, 70))
        td = wt("distant")
        if td is not None and t > td: label(d, (W/2, y0 + 560), "A DISTANT RELATIVE", 255, AMBER, 40)
        helix(d, 140, 860, 520, t, 120, 40); helix(d, 940, 860, 520, t + 1, 120, 40)
    elif i == 6:
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 330), "BUILDING THE FAMILY TREE", t - 0.1, 24, F(44, "t"), AMBER, "mm")
        tb = S[0][1]; tf = wt("fits")
        span = max(0.8, (S[0][2] - tb))
        for g, row in enumerate(TREE):
            gq = ease((t - tb - g*span/4)/0.4)
            if gq <= 0: continue
            for (x, y) in row:
                if g > 0:
                    pr = min(TREE[g - 1], key=lambda p: abs(p[0] - x))
                    d.line([(pr[0], pr[1] + 36), (pr[0], (pr[1] + y)/2), (x, (pr[1] + y)/2), (x, y - 50)], fill=(150, 140, 120, int(200*gq)), width=3)
                hi = tf is not None and t > tf and g == 3 and x == 510
                person(d, x, y, 1.1, (220, 60, 60) if hi else (130, 126, 116), int(255*gq))
        if tf is not None and t > tf:
            q = ease((t - tf)/0.4); d.ellipse([440, 900, 580, 1060], outline=RED + (int(255*q),), width=6)
            label(d, (510, 1120), "ONE NAME FITS", int(255*q), RED, 34)
        if t > S[0][1] + 0.5: label(d, (W/2, 1260), "THOUSANDS OF NAMES · NARROWED DOWN", int(255*ease((t - S[0][1] - 0.5)/0.4)), PAPER, 28)
    elif i == 7:
        q = ease((t - 0.05)/0.45); paste_rot(img, CARD_SUS, W/2 + 900*(1 - q), 640, -2, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        tp = wt("police")
        if tp is not None and t > tp - 0.1:
            qb = eob((t - tp + 0.1)/0.4); cx, cy = W/2, 1080; s = max(0.05, qb)
            d.polygon([(cx, cy - 150*s), (cx + 120*s, cy - 90*s), (cx + 110*s, cy + 60*s), (cx, cy + 150*s), (cx - 110*s, cy + 60*s), (cx - 120*s, cy - 90*s)], fill=(200, 170, 80), outline=(120, 96, 40), width=5)
            d.ellipse([cx - 50*s, cy - 50*s, cx + 50*s, cy + 50*s], fill=(150, 120, 50))
            amp = 10*max(0, 1 - (t - tp)/0.4)
            label(d, (W/2, 1290), "SWORN TO PROTECT", int(255*min(1, qb)), RED, 36)
    elif i == 8:
        d = ImageDraw.Draw(img, "RGBA")
        tc = 0.15; tt = wt("tissue") or 2.0
        label(d, (W/2, 400), "UNDER SURVEILLANCE · 6 DAYS", int(255*ease((t - 0.05)/0.4)), AMBER, 32)
        if t > tc - 0.2:
            q = ease((t - tc + 0.2)/0.4); x, y = 300, 720
            d.rounded_rectangle([x - 200, y - 150, x + 200, y + 150], radius=30, fill=(60, 64, 72, int(255*q)), outline=(120, 124, 132, int(255*q)), width=4)
            d.rectangle([x - 120, y - 30, x - 40, y - 10], fill=(160, 164, 170, int(255*q))); d.text((x, y + 200), "CAR DOOR", font=F(30, "t"), fill=PAPER + (int(255*q),), anchor="mm")
            d.line([(x + 20, y - 40), (x + 140, y - 160)], fill=(230, 230, 220, int(255*q)), width=8); d.ellipse([x + 4, y - 56, x + 36, y - 24], fill=(240, 240, 236, int(255*q)))
        if t > tt - 0.2:
            q = ease((t - tt + 0.2)/0.4); x, y = 780, 720
            d.polygon([(x - 150, y + 120), (x - 120, y - 110), (x - 20, y - 150), (x + 110, y - 100), (x + 150, y + 120)], fill=(236, 236, 240, int(255*q)), outline=(190, 190, 196, int(255*q)))
            d.text((x, y + 200), "DISCARDED TISSUE", font=F(30, "t"), fill=PAPER + (int(255*q),), anchor="mm")
        tm = wt("match")
        if tm is not None and t > tm - 0.8:
            q = ease((t - tm + 0.8)/0.8)
            for k in range(14):
                hgt = 20 + (k*37 % 60); xa = 120 + k*36; xb = 600 + k*36
                d.rectangle([xa, 1100 - hgt, xa + 22, 1100], fill=BLUE + (200,)); d.rectangle([xb, 1100 - hgt, xb + 22, 1100], fill=(255, 140, 110, 200))
            d.text((300, 1140), "CRIME SCENE", font=F(24, "t"), fill=GREY, anchor="mm"); d.text((830, 1140), "DeANGELO", font=F(24, "t"), fill=GREY, anchor="mm")
        if tm is not None and t > tm: R.stamp_slam(img, ST_MATCH, W/2, 1050, t - tm, -8, 0.95); amp = 14*max(0, 1 - (t - tm)/0.4)
    elif i == 9:
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 330), "APRIL 24, 2018", t - 0.1, 20, F(56, "t"), AMBER, "mm")
        ta = wt("arrested")
        if ta is not None and t > ta: R.stamp_slam(img, ST_ARREST, W/2, 560, t - ta, -8, 0.95); amp = 10*max(0, 1 - (t - ta)/0.4)
        tl = wt("life")
        if tl is None or t < tl - 0.3: clip_anim(img, CLIP_NPR18, t, 0.4, (tl or dur) - 0.6, 1050, sc=0.85)
        else:
            clip_anim(img, CLIP_NPR20, t, tl - 0.3, dur - tl + 0.2, 1050, sc=0.85)
            R.stamp_slam(img, ST_LIFE, W/2, 780, t - tl, 6, 0.85)
    elif i == 10:
        d = ImageDraw.Draw(img, "RGBA")
        helix(d, W/2, 860, 700, t, 230, 120)
        cx, cy = W/2, 1180; d.rounded_rectangle([cx - 210, cy - 90, cx + 210, cy + 90], radius=20, fill=(236, 232, 222), outline=(140, 136, 126), width=4)
        d.text((cx, cy - 30), "HOME DNA TEST KIT", font=F(30, "t"), fill=INK, anchor="mm"); d.text((cx, cy + 25), "find your relatives", font=F(26, "t"), fill=(110, 104, 96), anchor="mm")
        tq = wt("killer")
        if tq is not None and t > tq:
            q2 = eob((t - tq)/0.4); bob = 8*math.sin(t*6)
            d.rounded_rectangle([170, 280 + bob, 910, 380 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
            d.text((W/2 - 20, 330 + bob), "WOULD YOU? COMMENT", font=F(int(46*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
            if q2 > 0.5: d.polygon([(860, 318 + bob), (892, 318 + bob), (876, 344 + bob)], fill=(0, 0, 0))
        d.text((W/2, 1850), "Sources: NPR, AP, NBC News, ABC News, Sacramento County DA · Illustrations", font=F(24, "m"), fill=(150, 150, 150), anchor="mm")
    img = img.convert("RGB")
    if amp > 0.5:
        sx, sy = shake(t, amp); img = img.transform(img.size, Image.AFFINE, (1, 0, sx, 0, 1, sy), Image.BICUBIC)
    z = 1.0 + 0.05*ease(t/dur)
    if i != ORDER[0]: z += 0.06 * (1 - ease(t/0.25))
    cw, ch = W/z, H/z
    img = img.transform((W, H), Image.EXTENT, ((W-cw)/2, (H-ch)/2, (W+cw)/2, (H+ch)/2), Image.BICUBIC)
    img = R.finish(img, f)
    img = img.convert("RGBA"); chip(img); counter(img, i, t); caption(img, i, t)
    img = img.convert("RGB")
    if i == ORDER[-1] and t > dur - 0.6:
        global LOOP0
        if LOOP0 is None: LOOP0 = frame(ORDER[0], 0.0, 0)
        img = Image.blend(img, LOOP0, ease((t - (dur - 0.6))/0.6))
    return img
LOOP0 = None

def render(i):
    out = BASE + f"/scenes/s{i}.mp4"; tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(NF[i]): p.stdin.write(frame(i, k/FPS, k).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, out)

if __name__ == "__main__":
    if sys.argv[1] == "still": frame(int(sys.argv[2]), float(sys.argv[3]), 0).save(sys.argv[4])
    else:
        for i in map(int, sys.argv[2:]): render(i)
