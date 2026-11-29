"""Case #7 — Lufthansa heist. Scene renderer built on the Case #1 toolkit (helpers/assets from ty2/render.py)."""
import json, math, os, re, subprocess, sys
import numpy as np
_argv = sys.argv[:]; sys.argv = ["x", "none"]
sys.path.insert(0, "/home/claude/ty2"); sys.path.insert(0, "/home/claude/pfp")
import render as R
sys.argv = _argv
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE = "/home/claude/luf"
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

# ---------- Case #7 (Lufthansa) props ----------
from PIL import ImageFont
CLIP_DN = R.make_clipping("NEW YORK DAILY NEWS", "DEC 12, 1978", "INSIDE JOB SEEN IN $5M JFK HEIST")
CLIP_NPR = R.make_clipping("NPR", "NOV 12, 2015", "80-Year-Old Reputed Mobster Acquitted In 1978 Heist Portrayed In 'Goodfellas'")
ST_NOSHOT = R.make_stamp("0 SHOTS FIRED", 70, (60, 150, 80))
ST_UNTRACE = R.make_stamp("UNTRACEABLE", 80)
ST_NEVER = R.make_stamp("NEVER RECOVERED", 76)
ST_NG = R.make_stamp("NOT GUILTY", 110)
ST_ONE = R.make_stamp("1 CONVICTION", 80)
ST_X = R.make_stamp("X", 70)
CARD_IN = R.make_card("THE INSIDE MAN", [("JOB", "LUFTHANSA CARGO"), ("PROBLEM", "GAMBLING DEBTS"), ("HIS CUT", "10% OF THE TAKE")], w=800, h=470)
def cashbrick(d, x, y, s=1.0, a=255):
    d.rectangle([x - 60*s, y - 30*s, x + 60*s, y + 30*s], fill=(112, 146, 104, a), outline=(60, 86, 56, a), width=3)
    d.rectangle([x - 14*s, y - 30*s, x + 14*s, y + 30*s], fill=(236, 226, 196, a))
def cashpile(d, cx, cy, n=24, s=1.0, a=255):
    k = 0
    for row in range(6):
        for j in range(6 - row):
            if k >= n: return
            cashbrick(d, cx - (5 - row)*62*s + j*124*s, cy - row*58*s, s, a); k += 1
def masked(d, x, y, s=1.0, a=255, col=(8, 8, 10)):
    c = col + (a,)
    d.ellipse([x - 40*s, y - 160*s, x + 40*s, y - 70*s], fill=c)
    d.ellipse([x - 24*s, y - 132*s, x - 6*s, y - 120*s], fill=(200, 200, 200, a)); d.ellipse([x + 6*s, y - 132*s, x + 24*s, y - 120*s], fill=(200, 200, 200, a))
    d.polygon([(x - 90*s, y + 240*s), (x - 76*s, y - 50*s), (x + 76*s, y - 50*s), (x + 90*s, y + 240*s)], fill=c)
def van(d, x, y, s=1.0):
    d.rounded_rectangle([x - 220*s, y - 160*s, x + 200*s, y], radius=int(20*s), fill=(10, 10, 12)); d.polygon([(x + 200*s, y - 110*s), (x + 270*s, y - 60*s), (x + 270*s, y), (x + 200*s, y)], fill=(10, 10, 12))
    d.polygon([(x + 206*s, y - 104*s), (x + 256*s, y - 66*s), (x + 206*s, y - 66*s)], fill=(60, 70, 90))
    for wx in (x - 140*s, x + 170*s): d.ellipse([wx - 40*s, y - 40*s, wx + 40*s, y + 40*s], fill=(30, 30, 34), outline=(70, 70, 76), width=int(6*s))
    d.ellipse([x + 250*s, y - 50*s, x + 272*s, y - 30*s], fill=(255, 230, 160))
def cargo_bldg(d):
    d.rectangle([60, 640, 1020, 1400], fill=(40, 40, 46)); d.rectangle([60, 600, 1020, 650], fill=(56, 56, 62))
    d.text((540, 700), "CARGO BUILDING 261", font=F(44, "t"), fill=(200, 200, 206), anchor="mm")
    for k in range(4): d.rectangle([110 + k*235, 820, 300 + k*235, 1400], fill=(26, 26, 30), outline=(70, 70, 76), width=3)
    for k in range(10): d.ellipse([80 + k*100, 1460, 96 + k*100, 1476], fill=(255, 210, 120))
def gavel(d, cx, cy, ang=0, a=255):
    r = math.radians(ang); c = (110, 70, 40, a)
    hx, hy = cx + 140*math.cos(r), cy + 140*math.sin(r)
    d.line([(cx - 160*math.cos(r), cy - 160*math.sin(r)), (hx, hy)], fill=c, width=22)
    px, py = -math.sin(r), math.cos(r)
    d.polygon([(hx + px*70 - 40*math.cos(r), hy + py*70 - 40*math.sin(r)), (hx + px*70 + 40*math.cos(r), hy + py*70 + 40*math.sin(r)), (hx - px*70 + 40*math.cos(r), hy - py*70 + 40*math.sin(r)), (hx - px*70 - 40*math.cos(r), hy - py*70 - 40*math.sin(r))], fill=c)
# ---------- captions ----------
KEY = re.compile(r"\d|robbery|disappearing|masked|shot|vault|untraceable|gone|million|inside|debts|dead|missing|recovered|prison|guilty|trial", re.I)
REDW = re.compile(r"disappearing|dead|missing|Never|guilty", re.I)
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
    d.text((362, 110), "·  CASE #7", font=F(30, "t"), fill=PAPER, anchor="lm")
def stolen_now(i, t):
    if i < 3: return None
    if i == 3: return int(5875000 * ease((t - 0.3)/max(0.5, DUR[3] - 0.8)))
    return 5875000
def dead_now(i, t):
    if i < 6: return None
    if i == 6:
        a = TL[6]["sents"][1][1]; return min(8, int(8 * ease((t - a)/2.6))) if t > a else 0
    return 8
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA"); dm = dead_now(i, t)
    if dm is not None:
        d.rounded_rectangle([600, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=RED, width=2)
        d.text((626, 110), "DEAD OR MISSING", font=F(26, "t"), fill=PAPER, anchor="lm"); d.text((1005, 110), str(dm), font=F(38, "t"), fill=RED, anchor="rm"); return
    m = stolen_now(i, t)
    d.rounded_rectangle([600, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=RED if m else (90, 84, 74), width=2)
    d.text((626, 110), "$ STOLEN", font=F(26, "t"), fill=PAPER, anchor="lm")
    d.text((1005, 110), "$---" if m is None else f"${m:,}", font=F(34, "t"), fill=RED if m else GREY, anchor="rm")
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
        cashpile(d, W/2, 1180, 21, 1.15)
        RR.text_c(d, (W/2, 380), "THE BIGGEST", F(96, "p"), AMBER, stroke=7); RR.text_c(d, (W/2, 480), "CASH ROBBERY · 1978", F(56, "t"), PAPER, stroke=4)
        td = wt("disappearing") or S[1][1] + 1.0
        for k in range(6):
            x = 150 + k*156; a = 255
            if t > S[1][1]: a = int(255*(1 - ease((t - S[1][1] - k*0.35)/0.4)))
            if a > 0: masked(d, x, 800, 0.6, a)
    elif i == 1:
        img = SKY.copy(); d = ImageDraw.Draw(img, "RGBA")
        cargo_bldg(d)
        typed(d, (W/2, 330), "DEC 11, 1978 · 3:00 A.M. · JFK AIRPORT", t - 0.1, 26, F(38, "t"), AMBER, "mm")
        tv = wt("van") or S[1][1]
        if t > S[1][1] - 0.3:
            q = ease((t - S[1][1] + 0.3)/1.4); van(d, -300 + 760*q, 1380, 1.0)
        d.rectangle([0, 1480, W, H], fill=(8, 8, 10))
    elif i == 2:
        spot(img, W/2, 1000, 560, 90); d = ImageDraw.Draw(img, "RGBA")
        for k in range(6):
            q = ease((t - 0.05 - k*0.12)/0.4)
            if q > 0: masked(d, 150 + k*156, 1050 + 40*(1 - q), 0.85, int(255*q), (52, 52, 58))
        ts_ = wt("shot")
        if ts_ is not None and t > ts_: R.stamp_slam(img, ST_NOSHOT, W/2, 520, t - ts_, -8, 0.9)
        if t > S[1][1]:
            q = ease((t - S[1][1])/0.4); label(d, (W/2, 1400), "NIGHT SHIFT HELD HOSTAGE", int(255*q), PAPER, 30)
    elif i == 3:
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([140, 500, 940, 1200], fill=(56, 58, 64), outline=(110, 112, 118), width=8)
        d.ellipse([440, 760, 640, 960], outline=(140, 142, 150), width=10)
        for k in range(8): a_ = k*45; d.line([(540, 860), (540 + 90*math.cos(math.radians(a_)), 860 + 90*math.sin(math.radians(a_)))], fill=(140, 142, 150), width=6)
        q = ease((t - 0.2)/0.6)
        if q > 0:
            g = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); cashpile(gd, W/2, 1130, 15, 0.9)
            img.alpha_composite(g.point(lambda v: v) if q >= 1 else Image.blend(Image.new("RGBA", img.size, (0, 0, 0, 0)), g, q)); d = ImageDraw.Draw(img, "RGBA")
        tu = wt("untraceable")
        if tu is not None and t > tu: R.stamp_slam(img, ST_UNTRACE, W/2, 620, t - tu, -8, 0.85)
        mins = int(64 * ease((t - S[1][1])/1.2)) if t > S[1][1] else 0
        label(d, (W/2, 1330), f"TIME INSIDE: {mins:02d} MIN", 255, AMBER, 36)
    elif i == 4:
        d = ImageDraw.Draw(img, "RGBA")
        base = 1300; sc_ = 120
        q1 = ease((t - 0.1)/0.6); h1 = 2.0*sc_*q1
        d.rectangle([220, base - h1, 460, base], fill=(120, 120, 128))
        d.text((340, base + 40), "EXPECTED", font=F(30, "t"), fill=PAPER, anchor="mm"); d.text((340, base - h1 - 40), "$2M", font=F(56, "p"), fill=PAPER, anchor="mm")
        if t > S[1][1] - 0.1:
            q2 = ease((t - S[1][1] + 0.1)/1.0); h2 = 5.875*sc_*q2
            d.rectangle([620, base - h2, 860, base], fill=(112, 160, 104))
            d.text((740, base + 40), "ACTUAL", font=F(30, "t"), fill=PAPER, anchor="mm"); d.text((740, base - h2 - 40), f"${5.875*q2:.1f}M", font=F(56, "p"), fill=(150, 215, 150), anchor="mm")
        d.line([(160, base), (920, base)], fill=(150, 150, 150), width=4)
    elif i == 5:
        q = ease((t - 0.05)/0.45); paste_rot(img, CARD_IN, W/2 + 900*(1 - q), 640, -2, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        tdb = wt("debts")
        if tdb is not None and t > tdb - 0.1:
            q2 = ease((t - tdb + 0.1)/0.4)
            for k in range(5):
                x = 260 + k*140; d.rounded_rectangle([x - 50, 1020, x + 50, 1160], radius=10, fill=(236, 232, 222, int(255*q2)), outline=(160, 40, 40, int(255*q2)), width=3)
                d.text((x, 1070), "IOU", font=F(30, "p"), fill=(160, 40, 40, int(255*q2)), anchor="mm")
        if t > 0.6: label(d, (W/2, 1290), "HE KNEW WHEN THE CASH WOULD LAND", int(255*ease((t - 0.6)/0.4)), AMBER, 30)
    elif i == 6:
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(8):
            x = 160 + (k % 4)*253; y = 860 if k < 4 else 1300
            masked(d, x, y, 0.62, 255, (40, 40, 46))
        a = S[1][1]
        for k in range(8):
            tk = a + k*0.32
            if t > tk:
                x = 160 + (k % 4)*253; y = 860 if k < 4 else 1300
                R.stamp_slam(img, ST_X, x, y - 60, t - tk, [-10, 8][k % 2], 0.9)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 340), "1979 · THE CREW", t - 0.1, 20, F(44, "t"), AMBER, "mm")
    elif i == 7:
        spot(img, W/2, 900, 460, 60); d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([180, 620, 900, 1200], outline=(110, 112, 118), width=8)
        RR.text_c(d, (W/2, 900), "?", F(300, "p"), (90, 90, 96))
        tn = wt("never")
        if tn is not None and t > tn: R.stamp_slam(img, ST_NEVER, W/2, 1000, t - tn, -8, 0.9); amp = 10*max(0, 1 - (t - tn)/0.4)
        label(d, (W/2, 460), "$5 MILLION CASH · $875,000 IN JEWELS", 255, PAPER, 30)
    elif i == 8:
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([200, 460, 880, 1060], fill=(30, 30, 34)); masked(d, 540, 900, 0.8, 255, (60, 60, 66))
        for x in range(220, 880, 62): d.rectangle([x, 460, x + 16, 1060], fill=(110, 112, 118))
        d.rectangle([200, 520, 880, 540], fill=(110, 112, 118)); d.rectangle([200, 980, 880, 1000], fill=(110, 112, 118))
        ti = wt("inside")
        if ti is not None and t > ti - 0.2: R.stamp_slam(img, ST_ONE, W/2, 600, t - ti + 0.2, -8, 0.8)
        clip_anim(img, CLIP_DN, t, 0.4, dur - 0.5, 1250, sc=0.85)
    elif i == 9:
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 340), "2015 · BROOKLYN FEDERAL COURT", t - 0.1, 24, F(40, "t"), AMBER, "mm")
        tg = wt("guilty")
        ang = -40 + 40*ease((t - (tg or 99) + 0.3)/0.3) if tg else -40
        gavel(d, 540, 760, ang); d.rounded_rectangle([340, 900, 740, 960], radius=10, fill=(90, 60, 34))
        if tg is not None and t > tg: R.stamp_slam(img, ST_NG, W/2, 640, t - tg, -8, 0.9); amp = 12*max(0, 1 - (t - tg)/0.4)
        clip_anim(img, CLIP_NPR, t, 0.5, dur - 0.6, 1220, sc=0.8)
    elif i == 10:
        spot(img, W/2, 900, 520, 70); d = ImageDraw.Draw(img, "RGBA")
        cashpile(d, W/2, 1180, 21, 1.15)
        RR.text_c(d, (W/2, 760), "?", F(260, "p"), RED, stroke=10)
        if t > S[0][2] - 0.2:
            q2 = eob((t - S[0][2] + 0.2)/0.4); bob = 8*math.sin(t*6)
            d.rounded_rectangle([150, 280 + bob, 930, 380 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
            d.text((W/2 - 20, 330 + bob), "WHERE'S THE MONEY? COMMENT", font=F(int(42*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
            if q2 > 0.5: d.polygon([(890, 318 + bob), (922, 318 + bob), (906, 344 + bob)], fill=(0, 0, 0))
        d.text((W/2, 1850), "Sources: Britannica, History.com, NPR, CBS News, NY Daily News (1978) · Illustrations", font=F(22, "m"), fill=(150, 150, 150), anchor="mm")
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
