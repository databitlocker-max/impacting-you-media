"""Case #12 — Tacoma Narrows Bridge, 1940 ("Galloping Gertie"). Built on the Case #1 toolkit (story-reel/render.py as R)."""
import json, math, os, re, subprocess, sys, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
_argv = sys.argv[:]; sys.argv = ["x", "none"]
_s = importlib.util.spec_from_file_location("R", os.environ.get("TOOLKIT", "/home/claude/ty2/render.py")); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R)
sys.argv = _argv
BASE = os.environ.get("CASE_DIR", "/home/claude/tn")
W, H, FPS = 1080, 1920, 30
F, ease, eob, paste_rot, typed = R.F, R.ease, R.eob, R.paste_rot, R.typed
RED, AMBER, PAPER, INK, WHITE, GREY = R.RED, R.AMBER, R.PAPER, R.INK, R.WHITE, R.GREY
GREEN = (80, 230, 130); ICE = (170, 210, 240)
J = json.load(open(BASE + "/timeline.json")); TL = {int(k): v for k, v in J["scenes"].items()}; ORDER = J["order"]
DUR = {k: v["dur"] for k, v in TL.items()}; NF = {k: v["nf"] for k, v in TL.items()}; ST = {k: v["start"] for k, v in TL.items()}
def wt(i, word, nth=0):
    n = 0
    for w in TL[i]["words"]:
        if w and re.sub(r"\W", "", w[0]).lower() == word:
            if n == nth: return w[1]
            n += 1
    return None
def text_c(d, xy, s, f, fill, stroke=6): d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))
def label(d, xy, s, a=255, col=PAPER, size=30):
    if a <= 0: return
    b = d.textbbox((0, 0), s, font=F(size, "t")); w = b[2] - b[0]
    d.rounded_rectangle([xy[0] - w/2 - 22, xy[1] - 28, xy[0] + w/2 + 22, xy[1] + 28], radius=28, fill=(0, 0, 0, int(200*a/255)))
    d.text(xy, s, font=F(size, "t"), fill=col + (int(a),), anchor="mm")
def glow(img, x, y, r, col, a):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - r, y - r, x + r, y + r], fill=col + (int(a),)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r*0.45)))
def digits(d, xy, s, size, col, glow_img=None):
    if glow_img is not None: glow(glow_img, xy[0], xy[1], size*1.4, col, 70)
    d.text(xy, s, font=F(size, "p"), fill=col, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))

KEY = re.compile(r"\d|wave|thrill|apart|died|person|Gertie|Galloping|safe|twist|Tubby|tilts|slams|crawls|bites|breaks|water|wind|degrees", re.I)
REDW = re.compile(r"apart|died|person|slams|bites|breaks", re.I)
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
    f = F(88); sp = d.textlength(" ", font=f)*1.9
    tw = sum(d.textlength(w, font=f) for w, _, _ in g) + sp*(len(g) - 1)
    if tw > 1000: f = F(88*1000/tw); sp = d.textlength(" ", font=f)*1.9; tw = sum(d.textlength(w, font=f) for w, _, _ in g) + sp*(len(g) - 1)
    x = W/2 - tw/2
    for w, a, b in g:
        on = t >= a - 0.03; col = (RED if REDW.search(w) else AMBER) if KEY.search(w) else WHITE
        if not on: col = (255, 255, 255, 90)
        wl = d.textlength(w, font=f); sc = 1 + 0.1*max(0, 1 - (t - a)/0.14) if on and t - a < 0.14 else 1
        d.text((x + wl/2, y), w, font=F(f.size*sc), fill=col, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0)); x += wl + sp
def chip(img):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([50, 80, 600, 140], radius=30, fill=(0, 0, 0, 170), outline=(90, 84, 74), width=2)
    d.ellipse([72, 99, 94, 121], fill=RED); d.text((110, 110), "IMPACTING YOU", font=F(30, "p"), fill=AMBER, anchor="lm")
    d.text((362, 110), "·  CASE #12", font=F(30, "t"), fill=PAPER, anchor="lm")
def wind_now(i, t):
    if i < 4: return None
    if i == 4:
        a = (wt(4, "forty") or wt(4, "42") or TL[4]["sents"][0][1]) - 1.2
        return int(42*ease((t - a)/1.4)) if t > a else 0
    return 42
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA"); v = wind_now(i, t); hot = v is not None and v >= 40
    d.rounded_rectangle([610, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=RED if hot else (90, 84, 74), width=2)
    d.text((636, 110), "WIND", font=F(26, "t"), fill=PAPER, anchor="lm")
    d.text((1005, 110), "-- MPH" if v is None else f"{v} MPH", font=F(34, "t"), fill=RED if hot else PAPER, anchor="rm")
def clip_anim(img, clip, t, t0, dur, cy, sc=1.0, ang=-2):
    if t < t0 or t > t0 + dur: return
    a = ease((t - t0)/0.35); b = ease((t0 + dur - t)/0.3)
    paste_rot(img, clip, W/2 + (1 - a)*900 - (1 - b)*900, cy, ang + 1.5*(1 - a), sc)
def shake(t, amp): return (amp*math.sin(t*71)*math.cos(t*13), amp*math.cos(t*61)*math.sin(t*7 + 1))

# ---------- skies, water, bridge ----------
def sky(top, bot):
    y = np.linspace(0, 1, H)[:, None]
    return Image.fromarray(((np.array(top)*(1 - y)[..., None] + np.array(bot)*y[..., None])*np.ones((1, W, 1))).astype(np.uint8)).convert("RGBA")
DUSK = sky((14, 18, 32), (60, 46, 56)); DAY = sky((70, 96, 128), (170, 160, 150)); STORM = sky((20, 24, 30), (54, 60, 66))
rs = np.random.RandomState(12)
STREAKS = [(rs.uniform(0, W), rs.uniform(300, 1400), rs.uniform(60, 160), rs.uniform(0.7, 1.5)) for _ in range(70)]
def windlines(img, t, k=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    for (x, y, L, sp) in STREAKS[:int(70*k)]:
        xx = (x + t*900*sp) % (W + 300) - 150; d.line([(xx, y), (xx + L, y + 6)], fill=(210, 220, 230, 70), width=3)
def water(img, y0, t, col=(18, 34, 48)):
    d = ImageDraw.Draw(img, "RGBA"); d.rectangle([0, y0, W, H], fill=col + (255,))
    for k in range(14):
        yy = y0 + 18 + k*30; ph = t*1.5 + k
        d.line([(x, yy + 4*math.sin(x/60 + ph)) for x in range(0, W + 20, 20)], fill=(60, 90, 110, 90), width=2)
TX0, TX1 = 190, 890
def deck_y(x, base, t, roll, twist, edge):
    """vertical position of one deck edge (edge=+1 near, -1 far)"""
    r = roll*math.sin(2*math.pi*(x - TX0)/(TX1 - TX0))*math.sin(t*2.4 + 0.8) if TX0 <= x <= TX1 else roll*0.25*math.sin(t*2.4 + 0.8)*math.sin(math.pi*min(1, abs(x - (TX0 if x < TX0 else TX1))/190))
    tw = twist*math.sin(2*math.pi*(x - TX0)/(TX1 - TX0))*math.sin(t*1.26 + 1.1) if TX0 <= x <= TX1 else 0
    return base + r + edge*tw
def bridge(img, t, base=1040, roll=0.0, twist=0.0, gap=0.0, top=560, col=(52, 58, 66), car=None, figs=()):
    d = ImageDraw.Draw(img, "RGBA")
    # towers
    for x in (TX0, TX1):
        d.rectangle([x - 22, top, x + 22, base + 230], fill=(40, 44, 50)); d.rectangle([x - 30, top + 40, x + 30, top + 56], fill=(40, 44, 50))
        d.rectangle([x - 30, base - 40, x + 30, base - 24], fill=(40, 44, 50))
    # main cable
    pts = []
    for x in range(-40, W + 41, 10):
        if x < TX0: y = top + (TX0 - x)/(TX0 + 40)*(base - 60 - top)
        elif x > TX1: y = top + (x - TX1)/(W + 40 - TX1)*(base - 60 - top)
        else: u = (x - TX0)/(TX1 - TX0); y = top + 4*(base - 70 - top)*u*(1 - u)*0.92
        pts.append((x, y))
    d.line(pts, fill=(170, 176, 186), width=6)
    cut = (530 - 140*gap, 530 + 140*gap) if gap > 0 else None
    # suspenders + deck ribbon
    xs = list(range(-20, W + 21, 12))
    for x in xs[::3]:
        if cut and cut[0] < x < cut[1]: continue
        cy = dict(pts).get(x - x % 10, None) or np.interp(x, [p[0] for p in pts], [p[1] for p in pts])
        d.line([(x, cy), (x, deck_y(x, base, t, roll, twist, 0))], fill=(150, 156, 166, 200), width=2)
    def seg(a, b):
        near = [(x, deck_y(x, base, t, roll, twist, 1)) for x in xs if a <= x <= b]
        far = [(x, deck_y(x, base, t, roll, twist, -1) - 26) for x in xs if a <= x <= b]
        if len(near) < 2: return
        d.polygon(far + near[::-1], fill=(84, 90, 100)); d.line(near, fill=(200, 196, 180), width=8); d.line(far, fill=(120, 124, 132), width=4)
        d.line([(x, y + 14) for x, y in near], fill=col, width=18)
    if cut: seg(-20, cut[0]); seg(cut[1], W + 20)
    else: seg(-20, W + 20)
    if car is not None:
        cx = car; cy = deck_y(cx, base, t, roll, twist, 1) - 6; ang = math.degrees(math.atan2(deck_y(cx + 20, base, t, roll, twist, 1) - deck_y(cx - 20, base, t, roll, twist, 1), 40))
        c = Image.new("RGBA", (150, 80), (0, 0, 0, 0)); dc = ImageDraw.Draw(c)
        dc.rounded_rectangle([10, 30, 140, 62], radius=10, fill=(30, 30, 34)); dc.rounded_rectangle([38, 10, 112, 36], radius=10, fill=(36, 36, 40))
        dc.rectangle([48, 15, 72, 32], fill=(255, 206, 120)); dc.ellipse([28, 52, 52, 76], fill=(10, 10, 10)); dc.ellipse([100, 52, 124, 76], fill=(10, 10, 10))
        paste_rot(img, c, cx, cy - 34, -ang, 1.0)
    for (fx, fa) in figs:
        fy = deck_y(fx, base, t, roll, twist, 1) - 8; s = R.silhouette(64, 110, (230, 226, 214)); paste_rot(img, s, fx, fy - 52, 0, 1.0, fa)
def lemon(d, x, y, s=1.0):
    d.ellipse([x - 60*s, y - 40*s, x + 60*s, y + 40*s], fill=(250, 214, 60)); d.ellipse([x - 70*s, y - 8*s, x - 50*s, y + 8*s], fill=(240, 200, 50)); d.ellipse([x + 50*s, y - 8*s, x + 70*s, y + 8*s], fill=(240, 200, 50))
    d.ellipse([x - 30*s, y - 22*s, x - 4*s, y - 10*s], fill=(255, 240, 160))
def billboard(img, cx, cy, s=1.0, fall=0.0, alpha=255):
    b = Image.new("RGBA", (760, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rectangle([150, 300, 180, 520], fill=(60, 50, 40)); d.rectangle([580, 300, 610, 520], fill=(60, 50, 40))
    d.rectangle([20, 20, 740, 320], fill=PAPER, outline=(60, 50, 40), width=12)
    d.text((380, 110), "JUST AS SAFE", font=F(74, "p"), fill=(30, 60, 110), anchor="mm"); d.text((380, 200), "AS THE BRIDGE", font=F(74, "p"), fill=RED, anchor="mm")
    d.text((380, 280), "— A TACOMA BANK, 1940", font=F(30, "t"), fill=INK, anchor="mm")
    paste_rot(img, b, cx + 300*fall, cy + 600*fall**2, -40*fall, s, alpha/255*(1 - fall*0.8))
def dog_card():
    return R.make_card("PASSENGER", [("NAME", "TUBBY"), ("BREED", "COCKER SPANIEL"), ("OWNER", "COATSWORTH'S DAUGHTER")], w=760, h=440)
CARD_LC = R.make_card("LEONARD COATSWORTH", [("JOB", "NEWS EDITOR"), ("PAPER", "TACOMA NEWS TRIBUNE"), ("ON THE BRIDGE", "NOV 7, 1940")], w=800, h=440)
CARD_DOG = dog_card()
CLIP_KOMO = R.make_clipping("KOMO NEWS", "NOV 7", "Nov. 7, 1940: Tacoma's 'Galloping Gertie' bridge spectacularly collapsed")
ST_GERTIE = R.make_stamp("GALLOPING GERTIE", 80); ST_BIT = R.make_stamp("BITTEN", 110); ST_DEATH = R.make_stamp("THE ONLY DEATH", 84); ST_DOWN = R.make_stamp("TAKEN DOWN", 96)
def flash(img, t, at, L=0.3, a=200):
    if at <= t < at + L: img.alpha_composite(Image.new("RGBA", img.size, (255, 250, 240, int(a*(1 - (t - at)/L)))))
def tunnel(d, t, a):
    d.rounded_rectangle([110, 520, 970, 1000], radius=30, fill=(16, 20, 26, a), outline=(120, 130, 140, a), width=6)
    for k in range(9):
        y = 570 + k*48
        d.line([(x, y + 10*math.sin(x/50 - t*6 + k)*(1 if 400 < x < 700 else 0.3)) for x in range(130, 960, 10)], fill=(120, 200, 255, int(a*0.6)), width=3)
    d.rectangle([380, 770, 700, 800], fill=(220, 220, 220, a)); d.rectangle([420, 690, 432, 800], fill=(200, 200, 200, a)); d.rectangle([650, 690, 662, 800], fill=(200, 200, 200, a))
    d.text((540, 960), "WIND TUNNEL TEST", font=F(32, "t"), fill=PAPER + (a,), anchor="mm")
def shake(t, amp): return (amp*math.sin(t*71)*math.cos(t*13), amp*math.cos(t*61)*math.sin(t*7 + 1))
# ---------- scenes ----------
def frame(i, t, f):
    S = TL[i]["sents"]; dur = DUR[i]; T = ST[i] + t; amp = 0
    img = R.BG.copy().convert("RGBA"); d = ImageDraw.Draw(img, "RGBA")
    w = lambda word, n=0: wt(i, word, n)
    if i == 0:
        img = DUSK.copy(); water(img, 1200, t); bridge(img, t, 1040, 6, 46); d = ImageDraw.Draw(img, "RGBA")
        text_c(d, (W/2, 330), "IT TORE ITSELF APART", F(70, "p"), RED, 7)
        ta = w("apart")
        if ta is not None and t > ta: text_c(d, (W/2, 420), "4 MONTHS AFTER IT OPENED", F(40, "t"), PAPER, 4)
        tp = w("person")
        if tp is not None and t > tp - 0.2:
            q = eob((t - tp + 0.2)/0.4); text_c(d, (W/2, 1380), "ONLY ONE DEATH...", F(int(64*max(0.2, q)), "p"), AMBER, 6)
            text_c(d, (W/2, 1460), "WHO?", F(int(56*max(0.2, q)), "p"), RED, 6)
    elif i == 1:
        img = DAY.copy(); water(img, 1200, t, (40, 70, 92)); bridge(img, t, 1040, 0, 0); d = ImageDraw.Draw(img, "RGBA")
        for x in (TX0, TX1):
            for k in range(6): d.polygon([(x - 120 + k*40, 600), (x - 100 + k*40, 600), (x - 110 + k*40, 630)], fill=[RED, PAPER, (40, 70, 140)][k % 3])
            d.line([(x - 120, 600), (x + 120, 600)], fill=(30, 30, 30), width=3)
        for k in range(160): d.ellipse([20 + (k*53) % 1040, 1130 + (k*29) % 60, 30 + (k*53) % 1040, 1140 + (k*29) % 60], fill=(30, 28, 30))
        typed(d, (W/2, 330), "JULY 1, 1940 · TACOMA, WASHINGTON", t - 0.1, 26, F(42, "t"), AMBER, "mm")
        tk = w("ten") or w("10000") or S[0][1] + 2.0; n = int(10000*ease((t - tk)/1.2)) if t > tk else 0
        label(d, (W/2, 440), f"{n:,} PEOPLE", 255 if t > tk else 0, PAPER, 40)
    elif i == 2:
        img = DUSK.copy(); water(img, 1200, t); r = 30*ease(t/1.2); bridge(img, t, 1040, r, 0, car=380); d = ImageDraw.Draw(img, "RGBA")
        label(d, (W/2, 340), "THE ROAD ROLLED LIKE THE SEA", 255, PAPER, 32)
        tl = w("lemons")
        if tl is not None and t > tl - 0.2:
            for k, (x, y) in enumerate([(250, 520), (540, 470), (830, 520)]):
                q = eob((t - tl + 0.2 - k*0.12)/0.4)
                if q > 0: lemon(d, x, y, max(0.1, q))
        tg = w("gertie")
        if tg is not None and t > tg - 0.15: R.stamp_slam(img, ST_GERTIE, W/2, 1330, t - tg + 0.15, -7, 0.95); amp = 10*max(0, 1 - (t - tg + 0.15)/0.5)
    elif i == 3:
        img = DUSK.copy(); water(img, 1300, t); bridge(img, t, 1180, 18, 0, top=980); d = ImageDraw.Draw(img, "RGBA")
        q = ease((t - 0.1)/0.5); billboard(img, W/2 + (1 - q)*900, 640, 1.15)
        typed(d, (W/2, 330), "A REAL BILLBOARD IN TACOMA", t - 0.2, 24, F(40, "t"), AMBER, "mm")
    elif i == 4:
        img = STORM.copy(); water(img, 1200, t, (16, 26, 34)); windlines(img, t, ease(t/1.0))
        ttw = w("twist"); tw = 0 if ttw is None or t < ttw - 0.3 else 40*ease((t - ttw + 0.3)/1.2)
        bridge(img, t, 1040, 22, tw); d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 330), "NOVEMBER 7, 1940 · MORNING", t - 0.1, 24, F(42, "t"), AMBER, "mm")
        if ttw is not None and t > ttw: label(d, (W/2, 430), "IT STARTS TO TWIST", int(255*ease((t - ttw)/0.3)), RED, 34)
    elif i == 5:
        tt = w("tilts") or S[1][1]
        if t < tt - 0.2:
            q = ease((t - 0.05)/0.45); paste_rot(img, CARD_LC, W/2 + 900*(1 - q), 560, -2, 1.0)
            tb = w("tubby")
            if tb is not None and t > tb - 0.3: q2 = ease((t - tb + 0.3)/0.4); paste_rot(img, CARD_DOG, W/2 - 900*(1 - q2), 1060, 2, 0.95)
        else:
            img = STORM.copy(); water(img, 1200, t, (16, 26, 34)); windlines(img, t)
            bridge(img, t, 1040, 20, 52, car=380); d = ImageDraw.Draw(img, "RGBA")
            ts = w("slams")
            if ts is not None and t > ts: amp = 22*max(0, 1 - (t - ts)/0.6); label(d, (W/2, 360), "THROWN AGAINST THE CURB", 255, RED, 32)
    elif i == 6:
        img = STORM.copy(); water(img, 1200, t, (16, 26, 34)); windlines(img, t)
        tc = 0.2; fx = 380 - (380 - TX0 - 30)*ease((t - tc)/max(1.0, S[1][1] - tc)) 
        bridge(img, t, 1040, 20, 50, car=380, figs=[(fx, 1.0)]); d = ImageDraw.Draw(img, "RGBA")
        label(d, (W/2, 360), "500 YARDS · ON HANDS AND KNEES", int(255*ease(t/0.4)), PAPER, 30)
        tb = w("tubby")
        if tb is not None and t > tb:
            q = ease((t - tb)/0.4); cy = deck_y(380, 1040, t, 20, 50, 1) - 40
            d.ellipse([380 - 110, cy - 90, 380 + 110, cy + 70], outline=AMBER + (int(255*q),), width=6); label(d, (380, cy - 130), "TUBBY", int(255*q), AMBER, 32)
    elif i == 7:
        img = STORM.copy(); water(img, 1200, t, (16, 26, 34)); windlines(img, t)
        tb = w("bites") or S[0][2]; go = min(1, t/max(0.8, tb - 0.3)); back = ease((t - tb - 0.4)/1.2) if t > tb + 0.4 else 0
        fx = TX0 + 40 + (380 - 50 - TX0 - 40)*go - (380 - 50 - TX0 - 40)*back
        bridge(img, t, 1040, 20, 48, car=380, figs=[(fx, 1.0)]); d = ImageDraw.Draw(img, "RGBA")
        label(d, (W/2, 360), "A PROFESSOR GOES BACK FOR THE DOG", int(255*ease(t/0.4)), PAPER, 28)
        if t > tb: flash(img, t, tb, 0.25, 160); R.stamp_slam(img, ST_BIT, W/2, 620, t - tb, -9, 0.95); amp = 14*max(0, 1 - (t - tb)/0.4)
    elif i == 8:
        img = STORM.copy(); water(img, 1200, t, (16, 26, 34)); windlines(img, t)
        tbk = w("breaks") or S[1][1] + 0.4; gap = 0 if t < tbk else ease((t - tbk)/0.5)
        bridge(img, t, 1040, 24, 64, gap=gap); d = ImageDraw.Draw(img, "RGBA")
        if t < tbk:
            digits(d, (W/2, 340), "11:00 A.M.", 100, AMBER, img); d = ImageDraw.Draw(img, "RGBA")
            tf = w("forty") or w("45")
            if tf is not None and t > tf - 0.2: label(d, (W/2, 470), "TILTING UP TO 45°", int(255*ease((t - tf + 0.2)/0.3)), RED, 40)
        else:
            flash(img, t, tbk, 0.35, 230); amp = 26*max(0, 1 - (t - tbk)/0.8)
            text_c(d, (W/2, 360), "IT BREAKS", F(110, "p"), RED, 8)
    elif i == 9:
        img = STORM.copy(); water(img, 1200, t, (16, 26, 34)); bridge(img, t, 1040, 10, 20, gap=1.0); d = ImageDraw.Draw(img, "RGBA")
        for k in range(7):
            q = ease((t - k*0.12)/1.4); x = 420 + k*36; y = 1050 + 260*q**1.6
            if q < 1: d.polygon([(x, y), (x + 34, y + 8*math.sin(k)), (x + 30, y + 22), (x - 4, y + 16)], fill=(84, 90, 100))
        if t > 1.2: d.ellipse([400, 1180, 680, 1240], outline=(220, 230, 240, int(200*max(0, 1 - (t - 1.2)))), width=5)
        tt = w("tubby")
        if tt is not None and t > tt - 0.2: R.stamp_slam(img, ST_DEATH, W/2, 560, t - tt + 0.2, -7, 0.95)
        clip_anim(img, CLIP_KOMO, t, 0.4, dur - 0.5, 1300, 0.78)
    elif i == 10:
        tw = w("wind")
        if tw is None or t < tw - 0.4:
            img = DUSK.copy(); d = ImageDraw.Draw(img, "RGBA")
            tbd = w("billboard"); fall = 0 if tbd is None or t < tbd else ease((t - tbd)/0.9)
            billboard(img, W/2, 760, 1.15, fall)
            if tbd is not None and t > tbd + 0.3: R.stamp_slam(img, ST_DOWN, W/2, 1260, t - tbd - 0.3, -8, 0.9)
            if t < (w("bank") or 99): text_c(d, (W/2, 400), "AND HERE'S THE PART THAT GETS ME", F(36, "t"), AMBER, 4)
        else:
            q = ease((t - tw + 0.4)/0.5); tunnel(d, t, int(255*q)); label(d, (W/2, 420), "EVERY BIG BRIDGE NOW", int(255*q), AMBER, 34)
            text_c(d, (W/2, 1200), "BECAUSE OF GERTIE", F(60, "p"), PAPER, 6)
    elif i == 11:
        img = DUSK.copy(); water(img, 1200, t); bridge(img, t, 1040, 22, 0, car=600); d = ImageDraw.Draw(img, "RGBA")
        tq = w("gertie")
        if tq is not None and t > tq - 0.3:
            q2 = eob((t - tq + 0.3)/0.4); bob = 8*math.sin(t*6)
            d.rounded_rectangle([150, 300 + bob, 930, 400 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
            d.text((W/2 - 20, 350 + bob), "WOULD YOU DRIVE IT? COMMENT", font=F(int(42*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
        d.text((W/2, 1850), "Sources: WSDOT Tacoma Narrows Bridge history, HistoryLink, KOMO News · Illustrations", font=F(22, "m"), fill=(150, 150, 150), anchor="mm")
    img = img.convert("RGB")
    if amp > 0.5:
        sx, sy = shake(t, amp); img = img.transform(img.size, Image.AFFINE, (1, 0, sx, 0, 1, sy), Image.BICUBIC)
    z = 1.0 + 0.05*ease(t/dur)
    if i != ORDER[0]: z += 0.06*(1 - ease(t/0.25))
    cw, ch = W/z, H/z
    img = img.transform((W, H), Image.EXTENT, ((W - cw)/2, (H - ch)/2, (W + cw)/2, (H + ch)/2), Image.BICUBIC)
    img = R.finish(img, f).convert("RGBA"); chip(img); counter(img, i, t); caption(img, i, t)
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
