"""Case #4 — Escape from Alcatraz. Scene renderer built on the Case #1 toolkit (helpers/assets from ty2/render.py)."""
import json, math, os, re, subprocess, sys
import numpy as np
_argv = sys.argv[:]; sys.argv = ["x", "none"]
sys.path.insert(0, "/home/claude/ty2"); sys.path.insert(0, "/home/claude/pfp")
import render as R
sys.argv = _argv
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE = "/home/claude/alc"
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

# ---------- Case #4 props ----------
CLIP_CBS = R.make_clipping("CBS NEWS", "JAN 2018", "Alcatraz inmates survived infamous 1962 escape, letter suggests")
ST_UNSOLVED = R.ST_UNSOLVED
ST_EMPTY = R.make_stamp("EMPTY", 100)
ST_LEFT = R.make_stamp("LEFT BEHIND", 64)
ST_ESC = R.make_stamp("ESCAPED", 56)
ST_INC = R.make_stamp("INCONCLUSIVE", 56)
ST_OPEN = R.make_stamp("CASE OPEN", 96, (60, 150, 80))
WATER = (10, 18, 28)

def island(d, cx, base, s=1.0, a=255):
    c = (6, 8, 10, a)
    d.polygon([(cx - 420*s, base), (cx - 330*s, base - 90*s), (cx - 120*s, base - 140*s), (cx + 200*s, base - 130*s), (cx + 380*s, base - 70*s), (cx + 440*s, base)], fill=c)
    d.rectangle([cx - 230*s, base - 260*s, cx + 170*s, base - 130*s], fill=c)
    for k in range(9): d.rectangle([cx - 210*s + k*42*s, base - 230*s, cx - 196*s + k*42*s, base - 200*s], fill=(255, 210, 140, int(a*0.55)))
    d.rectangle([cx + 230*s, base - 330*s, cx + 262*s, base - 120*s], fill=c); d.polygon([(cx + 220*s, base - 330*s), (cx + 272*s, base - 330*s), (cx + 246*s, base - 370*s)], fill=c)
    d.rectangle([cx - 330*s, base - 220*s, cx - 300*s, base - 120*s], fill=c); d.ellipse([cx - 350*s, base - 270*s, cx - 280*s, base - 210*s], fill=c)
def searchlight(img, ox, oy, ang, a=60, L=1400):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    r = math.radians(ang); sp = math.radians(7)
    p1 = (ox + L*math.cos(r - sp), oy - L*math.sin(r - sp)); p2 = (ox + L*math.cos(r + sp), oy - L*math.sin(r + sp))
    gd.polygon([(ox, oy), p1, p2], fill=(230, 235, 255, a)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
def sea(img, y0, t):
    d = ImageDraw.Draw(img, "RGBA"); d.rectangle([0, y0, W, H], fill=WATER + (255,))
    for k in range(40):
        y = y0 + 12 + k*14 + 3*math.sin(t*1.3 + k); x = (k*137 + t*30) % (W + 200) - 100
        d.line([(x, y), (x + 90 + (k % 4)*30, y)], fill=(60, 80, 100, 90), width=2)
def fog(img, t, a=50):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(6):
        x = (k*310 + t*20) % (W + 600) - 300; y = 900 + (k*97) % 500
        d.ellipse([x, y, x + 600, y + 160], fill=(120, 130, 150, a))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(50)))
def bars(d, x0, y0, x1, y1, a=255):
    for x in range(int(x0), int(x1) + 1, 46): d.rectangle([x, y0, x + 10, y1], fill=(70, 72, 76, a))
    for y in (y0 + 40, y1 - 40): d.rectangle([x0, y, x1 + 10, y + 12], fill=(70, 72, 76, a))
def dummy_head(s=1.0):
    w, h = int(420*s), int(380*s); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([w*0.0, h*0.55, w*1.0, h*1.05], fill=(200, 196, 186))
    d.ellipse([w*0.22, h*0.12, w*0.78, h*0.88], fill=(206, 160, 128))
    d.chord([w*0.18, h*0.02, w*0.82, h*0.62], 180, 360, fill=(58, 40, 28)); d.rectangle([w*0.2, h*0.3, w*0.32, h*0.5], fill=(58, 40, 28))
    for k in range(40):
        x = w*0.2 + k*w*0.015; d.line([(x, h*0.08 + (k % 5)*3), (x + 6, h*0.36)], fill=(40, 28, 20), width=2)
    d.arc([w*0.34, h*0.48, w*0.46, h*0.56], 0, 180, fill=(80, 50, 40), width=4); d.arc([w*0.54, h*0.48, w*0.66, h*0.56], 0, 180, fill=(80, 50, 40), width=4)
    d.line([(w*0.5, h*0.52), (w*0.48, h*0.66)], fill=(150, 104, 80), width=4); d.arc([w*0.42, h*0.68, w*0.58, h*0.76], 10, 170, fill=(120, 70, 60), width=4)
    d.rectangle([w*0.0, h*0.78, w*1.0, h*1.0], fill=(110, 110, 120))
    return im
HEAD = dummy_head()
def note_letter():
    w, h = 780, 520; im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([18, 22, w + 14, h + 18], fill=(0, 0, 0, 160)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rectangle([8, 8, w + 8, h + 8], fill=(242, 238, 226))
    for y in range(80, h, 54): d.line([(24, y), (w - 8, y)], fill=(190, 200, 220), width=2)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 42) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf") else F(40, "t")
    for k, ln in enumerate(["My name is John Anglin.", "I escape from Alcatraz", "in June 1962...", "Yes we all made it", "that night, but barely!"]):
        d.text((40, 66 + k*54), ln, font=f, fill=(30, 34, 80), anchor="ls")
    d.text((w - 6, h + 2), "RECREATION · 2013 LETTER", font=F(20, "t"), fill=(150, 140, 120), anchor="rb")
    return im
from PIL import ImageFont
LETTER = note_letter()
C_MORRIS = R.make_card("FRANK MORRIS", [("ROLE", "PLANNER"), ("STATUS", "MISSING")], w=500, h=380)
C_JOHN = R.make_card("JOHN ANGLIN", [("CRIME", "ROBBERY"), ("STATUS", "MISSING")], w=500, h=380)
C_CLAR = R.make_card("CLARENCE ANGLIN", [("CRIME", "ROBBERY"), ("STATUS", "MISSING")], w=500, h=380)
C_WEST = R.make_card("ALLEN WEST", [("ROLE", "4TH MAN"), ("STATUS", "STAYED")], w=500, h=380)
def poster():
    w, h = 760, 620; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=PAPER); d.rectangle([0, 0, w, 100], fill=INK)
    d.text((w/2, 52), "WANTED", font=F(80, "p"), fill=PAPER, anchor="mm")
    for k, n in enumerate(["MORRIS", "J. ANGLIN", "C. ANGLIN"]):
        x = 40 + k*235; d.rectangle([x, 140, x + 210, 400], fill=(205, 196, 176), outline=(150, 140, 120), width=3)
        sil = R.silhouette(190, 240); im.paste(sil, (x + 10, 150), sil)
        d.text((x + 105, 430), n, font=F(30, "t"), fill=INK, anchor="mm")
    d.text((w/2, 510), "U.S. MARSHALS SERVICE", font=F(38, "t"), fill=INK, anchor="mm")
    d.text((w/2, 565), "ESCAPED JUNE 1962", font=F(30, "t"), fill=RED, anchor="mm")
    d.text((w - 10, h - 6), "ILLUSTRATION", font=F(18, "t"), fill=(150, 140, 120), anchor="rb")
    return im
POSTER = poster()
# ---------- captions ----------
KEY = re.compile(r"\d|escape|never|fake|hair|spoons|raft|raincoats|behind|nothing|Anglin|barely|Inconclusive|open|drown|make|FBI", re.I)
REDW = re.compile(r"never|not\.|nothing|drown|fake", re.I)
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
    d.text((362, 110), "·  CASE #4", font=F(30, "t"), fill=PAPER, anchor="lm")
def years_now(i, t):
    if i < 6: return 0
    if i == 6:
        a = TL[6]["sents"][1][1]; return int(64 * ease((t - a)/1.4)) if t > a else 0
    return 64
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA"); m = years_now(i, t)
    d.rounded_rectangle([600, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=RED if m else (90, 84, 74), width=2)
    d.text((626, 110), "YEARS MISSING", font=F(26, "t"), fill=PAPER, anchor="lm")
    d.text((1005, 110), f"{m}", font=F(38, "t"), fill=RED if m else GREY, anchor="rm")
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
    if i in (0, 10):
        img = SKY.copy(); clouds(img, t, 50)
        searchlight(img, 790, 1010, 140 + 30*math.sin(t*0.7), 55)
        d = ImageDraw.Draw(img, "RGBA"); island(d, 540, 1150, 1.0)
        sea(img, 1150, t); fog(img, t, 40)
        d = ImageDraw.Draw(img, "RGBA")
        if i == 0:
            typed(d, (W/2, 300), "ALCATRAZ  ·  SAN FRANCISCO BAY", t - 0.2, 24, F(42, "t"), AMBER, "mm")
            RR.text_c(d, (W/2, 520), "ESCAPE-PROOF?", F(96, "p"), RED, stroke=8)
            tn = wt("never")
            if tn is not None and t > tn: R.stamp_slam(img, R.make_stamp("NEVER FOUND", 96), W/2, 700, t - tn, -8, 0.9); amp = 14*max(0, 1 - (t - tn)/0.4)
        else:
            if t > S[1][1]: R.stamp_slam(img, ST_UNSOLVED, W/2, 640, t - S[1][1], -8, 0.85)
            if t > S[2][1] - 0.1:
                q2 = eob((t - S[2][1] + 0.1)/0.4); bob = 8*math.sin(t*6); d = ImageDraw.Draw(img, "RGBA")
                d.rounded_rectangle([150, 280 + bob, 930, 380 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
                d.text((W/2 - 20, 330 + bob), "DID THEY MAKE IT? COMMENT", font=F(int(44*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
                if q2 > 0.5: d.polygon([(880, 318 + bob), (912, 318 + bob), (896, 344 + bob)], fill=(0, 0, 0))
            d.text((W/2, 1850), "Sources: FBI, U.S. Marshals, NPS, CBS News, PBS, History.com · Illustrations", font=F(24, "m"), fill=(150, 150, 150), anchor="mm")
    elif i == 1:
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 300), "JUNE 12, 1962  ·  MORNING COUNT", t - 0.1, 22, F(44, "t"), AMBER, "mm")
        for k in range(3):
            x0 = 70 + k*320; d.rectangle([x0, 480, x0 + 290, 1300], fill=(30, 30, 34)); d.rectangle([x0 + 20, 980, x0 + 270, 1120], fill=(80, 80, 88))
            d.rectangle([x0 + 20, 950, x0 + 120, 1000], fill=(200, 196, 186)); d.ellipse([x0 + 40, 900, x0 + 110, 980], fill=(150, 116, 92)); d.chord([x0 + 36, 890, x0 + 114, 960], 180, 360, fill=(50, 36, 26))
            bars(d, x0, 480, x0 + 280, 1300)
        fx = 160 + 760*((t*0.35) % 1) if t < S[2][1] else 540
        g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).polygon([(W/2, 1700), (fx - 120, 880), (fx + 120, 880)], fill=(255, 240, 200, 70)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(20)))
        te = wt("except")
        if te is not None and t > S[2][1] + 0.3:
            R.stamp_slam(img, ST_EMPTY, 220, 760, t - S[2][1] - 0.3, -10, 0.7); R.stamp_slam(img, ST_EMPTY, 540, 760, t - S[2][1] - 0.4, 6, 0.7); R.stamp_slam(img, ST_EMPTY, 860, 760, t - S[2][1] - 0.5, -6, 0.7)
            amp = 10*max(0, 1 - (t - S[2][1] - 0.3)/0.4)
    elif i == 2:
        q = ease((t - 0.05)/0.5); paste_rot(img, HEAD, W/2, 820, -4, 1.4 - 0.2*q)
        d = ImageDraw.Draw(img, "RGBA")
        tf = wt("fake")
        if tf is not None and t > tf: R.stamp_slam(img, R.make_stamp("FAKE", 100), 820, 520, t - tf, 12, 0.8)
        for k, (lab, word, tgt, lp_) in enumerate([("PLASTER", "plaster", (470, 860), (240, 1140)), ("FLESH-TONE PAINT", "fleshcolored", (620, 900), (780, 1180)), ("REAL HUMAN HAIR", "hair", (560, 640), (W/2, 1290))]):
            tw = wt(word)
            if tw is None or t < tw - 0.05: continue
            qa = ease((t - tw + 0.05)/0.3)
            d.line([tgt, (lp_[0], lp_[1] - 30)], fill=AMBER + (int(230*qa),), width=4); d.ellipse([tgt[0] - 8, tgt[1] - 8, tgt[0] + 8, tgt[1] + 8], fill=AMBER)
            label(d, lp_, lab, int(255*qa), AMBER, 32)
        d.text((W - 60, 1380), "ILLUSTRATION", font=F(20, "t"), fill=GREY, anchor="rm")
    elif i == 3:
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([120, 420, 960, 1420], fill=(78, 76, 72)); d.rectangle([120, 1300, 960, 1420], fill=(60, 58, 54))
        for yy in range(450, 1300, 70): d.line([(120, yy), (960, yy)], fill=(70, 68, 64), width=2)
        d.rectangle([380, 1000, 700, 1080], fill=(220, 220, 214)); d.rectangle([520, 1080, 560, 1300], fill=(160, 160, 156))
        vx0, vy0, vx1, vy1 = 410, 1120, 670, 1280
        prog = min(1, max(0, (t - 0.3)/(S[0][2] - 0.3)))
        d.rectangle([vx0, vy0, vx1, vy1], fill=(20, 20, 22))
        for k in range(int(8*(1 - prog)) + 1): d.rectangle([vx0 + 8 + k*30, vy0 + 8, vx0 + 20 + k*30, vy1 - 8], fill=(110, 110, 106))
        for k in range(6): d.rectangle([vx0, vy0 + 10 + k*26, vx1, vy0 + 18 + k*26], fill=(110, 110, 106, int(255*(1 - prog))))
        if t < S[0][2]:
            sx = vx0 + 40 + (vx1 - vx0 - 80)*(0.5 + 0.5*math.sin(t*9)); sy = vy0 + 40 + 60*(0.5 + 0.5*math.cos(t*7))
            d.line([(sx, sy), (sx + 140, sy - 180)], fill=(200, 200, 206), width=10); d.ellipse([sx - 18, sy - 12, sx + 18, sy + 12], fill=(210, 210, 216))
            for k in range(6): d.ellipse([vx0 + (k*53 + int(t*40)) % (vx1 - vx0), vy1 + 6 + (k % 3)*8, vx0 + (k*53 + int(t*40)) % (vx1 - vx0) + 8, vy1 + 14 + (k % 3)*8], fill=(150, 146, 140))
        ts_ = wt("spoons")
        if ts_ is not None and t > ts_: label(d, (W/2, 1350), "SHARPENED SPOONS", 255, AMBER, 36)
        if t > S[1][1]:
            q = ease((t - S[1][1])/0.5)
            gx = vx0 - 500*(1 - q)
            d.rectangle([gx, vy0, gx + (vx1 - vx0), vy1], fill=(120, 110, 90))
            for k in range(8): d.rectangle([gx + 8 + k*30, vy0 + 8, gx + 20 + k*30, vy1 - 8], fill=(60, 56, 50))
            label(d, (W/2, 930), "FAKE GRILL · CARDBOARD + PAINT", int(255*q), PAPER, 30)
        typed(d, (W/2, 330), "THE VENT BEHIND THE SINK", t - 0.1, 24, F(40, "t"), AMBER, "mm")
    elif i == 4:
        img = SKY.copy(); d = ImageDraw.Draw(img, "RGBA")
        island(d, 540, 1150, 1.0); sea(img, 1150, t); d = ImageDraw.Draw(img, "RGBA")
        pts = [(400, 900), (400, 870), (560, 870), (560, 880), (700, 1000), (800, 1060), (900, 1140)]
        p = min(1, max(0, (t - 0.2)/(S[0][2] - 0.2)))
        L = p*(len(pts) - 1); cur = [pts[0]]
        for k in range(len(pts) - 1):
            sg = min(1, max(0, L - k)); a, b = pts[k], pts[k + 1]
            if sg > 0: cur.append((a[0] + (b[0] - a[0])*sg, a[1] + (b[1] - a[1])*sg))
        for k in range(len(cur) - 1):
            a, b = cur[k], cur[k + 1]; n = int(math.hypot(b[0] - a[0], b[1] - a[1])/16)
            for j in range(n): x = a[0] + (b[0] - a[0])*j/max(1, n); y = a[1] + (b[1] - a[1])*j/max(1, n); d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=AMBER)
        for k, (lab, word, xy) in enumerate([("ROOF", "roof", (400, 800)), ("FENCES", "fences", (700, 940)), ("THE WATER", "water", (900, 1080))]):
            tw = wt(word)
            if tw is not None and t > tw: label(d, xy, lab, 255, PAPER, 28)
        tr = wt("raft")
        if tr is not None and t > tr - 0.3:
            q = ease((t - tr + 0.3)/0.8); rx, ry = 820, 1300
            d.rounded_rectangle([rx - 170*q, ry - 50*q, rx + 170*q, ry + 50*q], radius=int(48*q) + 1, fill=(196, 160, 60), outline=(120, 96, 30), width=4)
            for k in range(5): d.line([(rx - 150*q + k*75*q, ry - 44*q), (rx - 150*q + k*75*q, ry + 44*q)], fill=(150, 120, 40), width=3)
            label(d, (rx, 1420), "RAINCOAT RAFT", int(255*q), AMBER, 32)
        typed(d, (W/2, 300), "JUNE 11, 1962  ·  NIGHT", t - 0.1, 24, F(44, "t"), AMBER, "mm")
    elif i == 5:
        for k, (cd, x, y) in enumerate([(C_MORRIS, 290, 560), (C_JOHN, 790, 560), (C_CLAR, 290, 980), (C_WEST, 790, 980)]):
            q = ease((t - 0.03 - k*0.1)/0.35); paste_rot(img, cd, x + (1 - q)*(-900 if x < 540 else 900), y, [-2, 2, 2, -2][k], 0.95)
        for k, (x, y) in enumerate([(290, 640), (790, 640), (290, 1060)]):
            if t > 0.9 + k*0.15: R.stamp_slam(img, ST_ESC, x + 40, y, t - 0.9 - k*0.15, -8, 0.8)
        tl = wt("behind")
        if tl is not None and t > tl: R.stamp_slam(img, ST_LEFT, 800, 1060, t - tl, -8, 0.85); amp = 10*max(0, 1 - (t - tl)/0.4)
    elif i == 6:
        d = ImageDraw.Draw(img, "RGBA"); d.rectangle([60, 400, W - 60, 1360], fill=(22, 36, 54))
        land = [[(60, 400), (420, 400), (380, 560), (250, 640), (60, 700)], [(60, 1000), (300, 1020), (420, 1100), (520, 1360), (60, 1360)], [(620, 1080), (W - 60, 980), (W - 60, 1360), (700, 1360)], [(600, 400), (W - 60, 400), (W - 60, 560), (780, 520)]]
        for poly in land: d.polygon(poly, fill=(36, 34, 30))
        d.polygon([(560, 560), (690, 540), (720, 640), (600, 680)], fill=(46, 44, 40))
        d.ellipse([500, 860, 560, 900], fill=(60, 58, 52))
        for lab, xy in [("ANGEL ISLAND", (640, 520)), ("SAN FRANCISCO", (300, 1180)), ("GOLDEN GATE", (200, 820)), ("ALCATRAZ", (530, 940))]:
            d.text(xy, lab, font=F(28, "t"), fill=PAPER, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
        d.ellipse([519, 869, 541, 891], fill=RED, outline=(255, 230, 230), width=3)
        p = ease((t - 0.2)/(S[0][2] - 0.4)) if t > 0.2 else 0
        a0, a1 = (530, 870), (630, 640); n = 24
        for j in range(int(n*p)): x = a0[0] + (a1[0] - a0[0])*j/n + 20*math.sin(j*0.6); y = a0[1] + (a1[1] - a0[1])*j/n; d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=AMBER)
        if p > 0.95:
            d.ellipse([619, 629, 641, 651], fill=AMBER, outline=(255, 240, 200), width=3)
            label(d, (W/2, 340), "RAFT PIECES + PADDLE FOUND", 255, AMBER, 34)
        if t > S[1][1]:
            q = ease((t - S[1][1])/0.4); RR.text_c(d, (800, 820), "?", F(200, "p"), RED + (int(255*q),), stroke=8)
    elif i == 7:
        q = ease((t - 0.05)/0.5)
        paste_rot(img, LETTER, W/2 + 900*(1 - q), 760, -3, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 340), "2013  ·  SAN FRANCISCO POLICE", t - 0.1, 22, F(40, "t"), AMBER, "mm")
        clip_anim(img, CLIP_CBS, t, S[1][1] + 0.6, dur - S[1][1] - 0.7, 1270, sc=0.8)
    elif i == 8:
        d = ImageDraw.Draw(img, "RGBA")
        for k, (lab, word, x) in enumerate([("FINGERPRINTS", "fingerprints", 200), ("DNA", "dna", 540), ("HANDWRITING", "handwriting", 880)]):
            tw = wt(word); cy = 760
            q0 = ease((t - 0.05 - k*0.12)/0.3)
            d.rounded_rectangle([x - 150, cy - 170, x + 150, cy + 170], radius=20, fill=(30, 30, 34, int(255*q0)), outline=(90, 84, 74, int(255*q0)), width=3)
            d.text((x, cy), "TESTING", font=F(26, "t"), fill=GREY + (int(160*q0*(0.6 + 0.4*math.sin(t*6))) if (tw is None or t < tw - 0.1) else 0,), anchor="mm")
            if tw is None or t < tw - 0.1: continue
            qa = ease((t - tw + 0.1)/0.3)
            if k == 0:
                for r in range(10, 110, 14): d.arc([x - r, cy - 20 - r*1.2, x + r, cy - 20 + r*1.2], 200, 520, fill=(200, 200, 200, int(255*qa)), width=4)
            elif k == 1:
                for j in range(30):
                    yy = cy - 120 + j*8; ox = 60*math.sin(j*0.45)
                    d.ellipse([x + ox - 6, yy - 6, x + ox + 6, yy + 6], fill=(120, 180, 255, int(255*qa))); d.ellipse([x - ox - 6, yy - 6, x - ox + 6, yy + 6], fill=(255, 150, 120, int(255*qa)))
            else:
                pts = [(x - 110 + j*7, cy - 20 + 30*math.sin(j*0.7) + 10*math.sin(j*2.1)) for j in range(32)]; d.line(pts, fill=(60, 80, 200, int(255*qa)), width=5)
            d.text((x, cy + 210), lab, font=F(28, "t"), fill=PAPER + (int(255*qa),), anchor="mm")
        ti = wt("inconclusive")
        if ti is not None:
            for k, x in enumerate((200, 540, 880)):
                if t > ti + k*0.12: R.stamp_slam(img, ST_INC, x, [690, 830, 690][k], t - ti - k*0.12, [-12, 8, -6][k], 0.55)
        typed(d, (W/2, 340), "FBI LAB", t - 0.1, 22, F(52, "t"), AMBER, "mm")
    elif i == 9:
        q = ease((t - 0.03)/0.4); paste_rot(img, POSTER, W/2 + 900*(1 - q), 760, -2, 1.0)
        to = wt("open")
        if to is not None and t > to: R.stamp_slam(img, ST_OPEN, W/2, 1180, t - to, -6, 0.9); amp = 10*max(0, 1 - (t - to)/0.4)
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
