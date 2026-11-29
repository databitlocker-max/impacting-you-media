"""Case #9 — Frank Abagnale. Scene renderer built on the Case #1 toolkit (helpers/assets from ty2/render.py)."""
import json, math, os, re, subprocess, sys
import numpy as np
_argv = sys.argv[:]; sys.argv = ["x", "none"]
sys.path.insert(0, "/home/claude/ty2"); sys.path.insert(0, "/home/claude/pfp")
import render as R
sys.argv = _argv
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE = "/home/claude/fab"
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

# ---------- Case #9 props ----------
from PIL import ImageFont
CLIP_WHYY = R.make_clipping("WHYY", "2021", "Could this famous conman be lying about his story? A new book suggests he is")
ST_Q = R.make_stamp("?", 140)
ST_CAUGHT = R.make_stamp("CAUGHT", 90)
ST_VER = R.make_stamp("VERIFIED", 80, (60, 150, 80))
ST_NOEV = R.make_stamp("NO EVIDENCE", 90)
ST_CLAIM = R.make_stamp("HIS CLAIM", 60, (200, 150, 40))
CARD_CON = R.make_card("THE CON MAN", [("CLAIMED AGE", "16 TO 21"), ("CLAIMED JOBS", "PILOT · DOCTOR · LAWYER"), ("FAME", "BOOK + MOVIE")], w=800, h=470)
def idbadge(title, col):
    w, h = 360, 230; im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 14, w + 10, h + 14], radius=18, fill=(0, 0, 0, 120))
    d.rounded_rectangle([0, 0, w, h], radius=18, fill=(240, 236, 226), outline=col, width=6); d.rectangle([0, 0, w, 56], fill=col)
    d.text((w/2, 30), title, font=F(32, "p"), fill=(255, 250, 240), anchor="mm")
    sil = R.silhouette(110, 140); im.paste(sil, (24, 72), sil)
    for k in range(3): d.line([(160, 90 + k*36), (w - 24 - k*30, 90 + k*36)], fill=(150, 146, 136), width=10)
    d.text((w - 12, h - 8), "FAKE", font=F(20, "t"), fill=RED, anchor="rb")
    return im
BADGES = [idbadge("AIRLINE PILOT", (40, 70, 130)), idbadge("DOCTOR", (40, 120, 100)), idbadge("LAWYER", (110, 60, 40))]
def bigcheck():
    w, h = 760, 300; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=(226, 236, 228), outline=(100, 130, 110), width=6)
    d.text((30, 40), "PAY TO THE ORDER OF", font=F(22, "t"), fill=(90, 110, 90), anchor="lm"); d.line([(310, 54), (w - 30, 54)], fill=(90, 110, 90), width=2)
    d.text((w/2, 160), "$2,500,000", font=F(96, "p"), fill=INK, anchor="mm"); d.text((w - 30, h - 30), "TOTAL HE CLAIMED", font=F(24, "t"), fill=(90, 110, 90), anchor="rm")
    return im
CHECK = bigcheck()
def inmate_card():
    w, h = 800, 460; im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([18, 22, w + 14, h + 18], fill=(0, 0, 0, 160)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rectangle([8, 8, w + 8, h + 8], fill=(232, 226, 204))
    d.text((40, 50), "STATE OF NEW YORK · INMATE RECORD", font=F(30, "t"), fill=INK, anchor="lm"); d.line([(40, 80), (w - 30, 80)], fill=(120, 110, 90), width=2)
    for k, (a_, b_) in enumerate([("FACILITY", "GREAT MEADOW, COMSTOCK NY"), ("AGE HELD", "17 TO 20"), ("YEARS", "1965 TO 1968")]):
        d.text((40, 140 + k*80), a_, font=F(24, "t"), fill=(110, 100, 84), anchor="lm"); d.text((300, 140 + k*80), b_, font=F(32, "t"), fill=INK, anchor="lm")
    d.text((w + 4, h + 4), "RECREATION · BASED ON RECORDS REPORTED BY LOGAN & LEIVA", font=F(16, "t"), fill=(150, 140, 120), anchor="rb")
    return im
INMATE = inmate_card()
def book():
    w, h = 420, 600; im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([12, 16, w + 12, h + 16], fill=(0, 0, 0, 120)); d.rectangle([0, 0, w, h], fill=(170, 40, 40)); d.rectangle([0, 0, 30, h], fill=(130, 26, 26))
    d.text((w/2 + 12, 180), "MEMOIR", font=F(56, "p"), fill=(255, 240, 220), anchor="mm"); d.text((w/2 + 12, 260), "1980", font=F(44, "t"), fill=(255, 220, 200), anchor="mm")
    d.text((w/2 + 12, 420), "\"A TRUE STORY\"", font=F(34, "t"), fill=(255, 220, 200), anchor="mm"); d.text((w/2 + 12, 560), "ILLUSTRATION", font=F(16, "t"), fill=(255, 200, 190), anchor="mm")
    return im
BOOK = book()
def reel(d, cx, cy, r=170, a=255):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 40, 46, a), outline=(120, 120, 128, a), width=8)
    for k in range(6):
        an = k*math.pi/3; d.ellipse([cx + 0.55*r*math.cos(an) - r*0.2, cy + 0.55*r*math.sin(an) - r*0.2, cx + 0.55*r*math.cos(an) + r*0.2, cy + 0.55*r*math.sin(an) + r*0.2], fill=(14, 14, 16, a))
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(120, 120, 128, a))
def pilotcap(d, cx, cy, s=1.0, a=255):
    d.polygon([(cx - 150*s, cy), (cx + 150*s, cy), (cx + 120*s, cy - 90*s), (cx - 120*s, cy - 90*s)], fill=(20, 26, 44, a))
    d.rectangle([cx - 160*s, cy - 10*s, cx + 160*s, cy + 16*s], fill=(14, 14, 16, a)); d.chord([cx - 170*s, cy - 10*s, cx + 170*s, cy + 60*s], 0, 180, fill=(14, 14, 16, a))
    d.ellipse([cx - 22*s, cy - 70*s, cx + 22*s, cy - 30*s], fill=(210, 176, 80, a))
# ---------- captions ----------
KEY = re.compile(r"\d|con|pilot|doctor|lawyer|million|FBI|Spielberg|records|prison|months|evidence|fooled|movie|story", re.I)
REDW = re.compile(r"prison|evidence|fooled|locked", re.I)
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
    d.text((362, 110), "·  CASE #9", font=F(30, "t"), fill=PAPER, anchor="lm")
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA"); doubt = i >= 5
    col = RED if doubt else AMBER
    d.rounded_rectangle([600, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=col, width=2)
    d.text((626, 110), "STORY", font=F(26, "t"), fill=PAPER, anchor="lm")
    d.text((1005, 110), "IN DOUBT" if doubt else "LEGEND", font=F(34, "t"), fill=col, anchor="rm")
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
        spot(img, W/2, 900, 520, 70); d = ImageDraw.Draw(img, "RGBA")
        RR.text_c(d, (W/2, 360), "AMERICA'S MOST", F(80, "p"), AMBER, stroke=7); RR.text_c(d, (W/2, 450), "FAMOUS CON MAN", F(60, "t"), PAPER, stroke=5); RR.text_c(d, (W/2, 1540), "FRANK ABAGNALE JR.", F(56, "p"), PAPER, stroke=6) if False else label(d, (W/2, 1460), "FRANK ABAGNALE JR.", 255, PAPER, 40)
        d.ellipse([440, 760, 640, 960], fill=(14, 14, 16)); d.polygon([(370, 1400), (390, 980), (690, 980), (710, 1400)], fill=(14, 14, 16))
        pilotcap(d, 540, 790, 0.7)
        ts_ = wt("story")
        if ts_ is not None and t > ts_: R.stamp_slam(img, ST_Q, 760, 860, t - ts_, -10, 1.0); amp = 12*max(0, 1 - (t - ts_)/0.4)
    elif i == 1:
        d = ImageDraw.Draw(img, "RGBA")
        for k, word in enumerate(["pilot", "doctor", "lawyer"]):
            tw = wt(word)
            if k == 0: tw = min(tw or 9, (wt("teenager") or 0.4) + 0.2)
            if tw is None or t < tw - 0.15: continue
            q = eob((t - tw + 0.15)/0.35); paste_rot(img, BADGES[k], [300, 780, 540][k], [560, 560, 860][k], [-6, 5, -2][k], max(0.05, q))
        tc = S[1][1] + 0.3
        if tc is not None and t > tc - 0.6:
            q = ease((t - tc + 0.6)/0.4); paste_rot(img, CHECK, W/2 + 900*(1 - q), 1200, -3, 0.95)
        if t > 0.3: R.stamp_slam(img, ST_CLAIM, 860, 340, t - 0.3, 6, 0.8)
        d = ImageDraw.Draw(img, "RGBA"); typed(d, (W/2, 1420), "THE LEGEND · AS HE TOLD IT", t - 0.05, 26, F(40, "t"), AMBER, "mm")
    elif i == 2:
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([60, 420, W - 60, 1100], fill=(22, 30, 44))
        r = np.random.RandomState(4)
        pts = [(160 + r.randint(760), 480 + r.randint(560)) for _ in range(7)]
        p = ease((t - 0.1)/max(0.6, S[0][2]*0.6))
        n = int(p*(len(pts) - 1))
        for k in range(n): d.line([pts[k], pts[k + 1]], fill=AMBER, width=4)
        for k in range(n + 1): d.ellipse([pts[k][0] - 10, pts[k][1] - 10, pts[k][0] + 10, pts[k][1] + 10], fill=RED)
        label(d, (W/2, 380), "THE CHASE · AS HE TOLD IT", 255, PAPER, 30)
        tc = wt("caught")
        if tc is not None and t > tc: R.stamp_slam(img, ST_CAUGHT, W/2, 760, t - tc, -8, 0.9)
        tf = wt("fbi", 1)
        if tf is not None and t > tf - 0.2: label(d, (W/2, 1230), "THEN: \"WORKING FOR THE FBI\"", int(255*ease((t - tf + 0.2)/0.4)), AMBER, 32)
    elif i == 3:
        q = ease((t - 0.05)/0.45); paste_rot(img, BOOK, 330 - 700*(1 - q), 800, -4, 0.9)
        d = ImageDraw.Draw(img, "RGBA")
        tm = wt("movie")
        if tm is not None and t > tm - 0.4:
            q2 = ease((t - tm + 0.4)/0.4); reel(d, 790, 760, 150, int(255*q2)); reel(d, 790, 1040, 110, int(255*q2))
            label(d, (790, 1240), "2002 · HOLLYWOOD FILM", int(255*q2), AMBER, 30)
        label(d, (330, 1240), "1980 · BESTSELLER", int(255*q), PAPER, 30)
    elif i == 4:
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(7): d.rectangle([240 + k*8, 1080 - k*70, 840 + k*8, 1140 - k*70], fill=(214 - k*6, 206 - k*6, 186 - k*6), outline=(150, 140, 120))
        mx = 400 + 260*math.sin(t*0.9); my = 800 + 90*math.cos(t*1.2)
        d.ellipse([mx - 120, my - 120, mx + 120, my + 120], outline=(200, 200, 206), width=16); d.ellipse([mx - 104, my - 104, mx + 104, my + 104], fill=(200, 220, 240, 50))
        d.line([(mx + 84, my + 84), (mx + 200, my + 200)], fill=(110, 80, 50), width=28)
        typed(d, (W/2, 360), "2020 · CHECKING THE RECORDS", t - 0.1, 24, F(44, "t"), AMBER, "mm")
        clip_anim(img, CLIP_WHYY, t, 0.5, 60, 1300, sc=0.75)
    elif i == 5:
        d = ImageDraw.Draw(img, "RGBA")
        x0, x1 = 160, 920; yrs = list(range(1964, 1971))
        for k, y in enumerate(yrs):
            x = x0 + k*(x1 - x0)/(len(yrs) - 1); d.line([(x, 760), (x, 1280)], fill=(60, 60, 66), width=2); d.text((x, 1310), str(y), font=F(26, "t"), fill=GREY, anchor="mm")
        q1 = ease((t - S[1][1])/0.8) if t > S[1][1] else 0
        if q1 > 0:
            d.rounded_rectangle([x0 + 80, 820, x0 + 80 + 560*q1, 940], radius=18, fill=(200, 150, 40, 220)); d.text((x0 + 100, 880), "HIS CLAIM: PILOT · DOCTOR", font=F(28, "p"), fill=INK, anchor="lm")
        tp = wt("prison")
        if tp is not None and t > tp - 0.2:
            q2 = ease((t - tp + 0.2)/0.8); xs = x0 + (1965 - 1964)*(x1 - x0)/6; xe = x0 + (1968.5 - 1964)*(x1 - x0)/6
            d.rounded_rectangle([xs, 1020, xs + (xe - xs)*q2, 1140], radius=18, fill=(180, 40, 44, 230)); d.text((xs + 20, 1080), "RECORDS: NY PRISON", font=F(28, "p"), fill=(255, 240, 230), anchor="lm")
        typed(d, (W/2, 420), "WHAT HE CLAIMED vs WHAT RECORDS SHOW", t - 0.1, 26, F(34, "t"), PAPER, "mm")
    elif i == 6:
        q = ease((t - 0.05)/0.45); paste_rot(img, INMATE, W/2 + 900*(1 - q), 760, -2, 1.0)
        tt = wt("thing")
        if tt is not None and t > tt - 0.3: R.stamp_slam(img, ST_VER, W/2 + 180, 1080, t - tt + 0.3, -8, 0.9)
        d = ImageDraw.Draw(img, "RGBA"); label(d, (W/2, 400), "A SECOND JOURNALIST · SAME RECORDS", int(255*q), AMBER, 30)
    elif i == 7:
        d = ImageDraw.Draw(img, "RGBA"); spot(img, W/2, 800, 400, 60); d = ImageDraw.Draw(img, "RGBA")
        pilotcap(d, W/2, 760, 1.4)
        tm = wt("months")
        if tm is not None and t > tm - 0.2: label(d, (W/2, 1000), "THE CLAIM: YEARS", 255, PAPER, 48)
        tn = wt("years")
        if tn is not None and t > tn - 0.2:
            q = ease((t - tn + 0.2)/0.4); label(d, (W/2, 1120), "RESEARCHERS: A FEW MONTHS", int(255*q), RED, 48)
            d.line([(300, 1000), (780, 1000)], fill=RED + (int(255*q),), width=10)
    elif i == 8:
        q = ease((t - 0.05)/0.45); paste_rot(img, CHECK, W/2 + 900*(1 - q), 860, -3, 1.05)
        te = wt("evidence")
        if te is not None and t > te: R.stamp_slam(img, ST_NOEV, W/2, 900, t - te, -10, 1.0); amp = 12*max(0, 1 - (t - te)/0.4)
    elif i == 9:
        d = ImageDraw.Draw(img, "RGBA")
        for row in range(3):
            for k in range(7):
                x = 120 + k*140 + (row % 2)*40; y = 820 + row*170
                d.ellipse([x - 34, y - 34, x + 34, y + 34], fill=(46, 46, 52)); d.rounded_rectangle([x - 54, y + 34, x + 54, y + 120], radius=24, fill=(46, 46, 52))
        tf = wt("fooled")
        if tf is not None and t > tf - 0.1: RR.text_c(d, (W/2, 520), "FOOLED US TOO?", F(92, "p"), RED, stroke=8)
    elif i == 10:
        spot(img, W/2, 900, 520, 70); d = ImageDraw.Draw(img, "RGBA")
        paste_rot(img, BOOK, W/2, 900, -3, 0.85); d = ImageDraw.Draw(img, "RGBA")
        R.stamp_slam(img, R.make_stamp("TRUE STORY?", 80), W/2, 1180, t - 0.2, -8, 0.9)
        if t > S[0][2] - 0.2:
            d = ImageDraw.Draw(img, "RGBA"); q2 = eob((t - S[0][2] + 0.2)/0.4); bob = 8*math.sin(t*6)
            d.rounded_rectangle([150, 280 + bob, 930, 380 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
            d.text((W/2 - 20, 330 + bob), "DID YOU BELIEVE IT? COMMENT", font=F(int(42*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
            if q2 > 0.5: d.polygon([(890, 318 + bob), (922, 318 + bob), (906, 344 + bob)], fill=(0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        d.text((W/2, 1850), "Sources: Alan C. Logan, The Greatest Hoax on Earth (2020) · Javier Leiva · WHYY (2021) · Illustrations", font=F(20, "m"), fill=(150, 150, 150), anchor="mm")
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
