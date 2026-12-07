"""Case #11 — Texas power grid, Feb 2021 (4 minutes 37 seconds). Built on the Case #1 toolkit (story-reel/render.py as R)."""
import json, math, os, re, subprocess, sys, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
_argv = sys.argv[:]; sys.argv = ["x", "none"]
_s = importlib.util.spec_from_file_location("R", os.environ.get("TOOLKIT", "/home/claude/ty2/render.py")); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R)
sys.argv = _argv
BASE = os.environ.get("CASE_DIR", "/home/claude/tx")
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
# ---------- night sky, snow ----------
y_ = np.linspace(0, 1, H)[:, None]
SKY = Image.fromarray((((np.array([8, 12, 24])*(1-y_)[..., None] + np.array([20, 24, 36])*y_[..., None]))*np.ones((1, W, 1))).astype(np.uint8)).convert("RGBA")
rs = np.random.RandomState(11)
FLAKES = [(rs.uniform(0, W), rs.uniform(0, H), rs.uniform(2, 6), rs.uniform(0.5, 1.4), rs.uniform(0, 6.28)) for _ in range(220)]
def snow(img, t, k=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    for (x, y, r, sp, ph) in FLAKES[:int(220*k)]:
        yy = (y + t*160*sp) % (H + 40) - 20; xx = (x + 30*math.sin(t*0.8 + ph) - t*40*sp) % W
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(235, 240, 255, int(120 + 60*sp)))
def glow(img, x, y, r, col, a):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - r, y - r, x + r, y + r], fill=col + (int(a),)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r*0.45)))
# ---------- Texas map ----------
TX = [(-106.6, 32.0), (-103.06, 32.0), (-103.06, 36.5), (-100.0, 36.5), (-100.0, 34.56), (-99.2, 34.4), (-98.0, 34.1), (-96.4, 33.8), (-95.0, 33.9),
      (-94.04, 33.55), (-94.04, 31.9), (-93.6, 31.2), (-93.8, 29.7), (-94.7, 29.4), (-95.6, 28.7), (-96.8, 28.2), (-97.4, 27.3), (-97.2, 25.9),
      (-97.7, 26.0), (-98.6, 26.3), (-99.5, 27.5), (-100.3, 28.3), (-101.4, 29.8), (-102.4, 29.8), (-103.1, 29.0), (-104.5, 29.6), (-104.9, 30.6), (-106.6, 31.8)]
def mp(lon, lat, cy=900, s=80): return (540 + (lon + 100.05)*s*0.857, cy - (lat - 31.15)*s)
CITIES = [("HOUSTON", -95.37, 29.76, 60), ("DALLAS", -96.8, 32.78, 55), ("AUSTIN", -97.74, 30.27, 30), ("SAN ANTONIO", -98.49, 29.42, 38),
          ("EL PASO", -106.44, 31.76, 18), ("LUBBOCK", -101.85, 33.58, 12), ("CORPUS CHRISTI", -97.4, 27.8, 14), ("FORT WORTH", -97.33, 32.75, 30)]
LIGHTS = []
for (nm, lo, la, n) in CITIES:
    for _ in range(n): LIGHTS.append((lo + rs.normal(0, 0.25), la + rs.normal(0, 0.2), rs.uniform(0, 1)))
for _ in range(160): LIGHTS.append((rs.uniform(-103, -94.5), rs.uniform(28.5, 34.5), rs.uniform(0, 1)))
def tx_map(img, off_q=0.0, a=255, cy=900, names=True):
    d = ImageDraw.Draw(img, "RGBA"); poly = [mp(lo, la, cy) for lo, la in TX]
    d.polygon(poly, fill=(26, 30, 40, a), outline=(110, 120, 140, a)); d.line(poly + [poly[0]], fill=(110, 120, 140, a), width=4)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for (lo, la, k) in LIGHTS:
        x, y = mp(lo, la, cy)
        if off_q > k: dl.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(60, 60, 70, int(a*0.6)))
        else: dl.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 214, 120, a))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3))); img.alpha_composite(lay)
    if names:
        for (nm, lo, la, n) in CITIES[:4]:
            x, y = mp(lo, la, cy); d.text((x + 14, y + 26), nm, font=F(24, "t"), fill=PAPER + (int(a*0.8),), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
# ---------- props ----------
def plant(d, x, base, s, lit, ice):
    d.rectangle([x - 90*s, base - 160*s, x + 90*s, base], fill=(30, 32, 38))
    d.rectangle([x + 30*s, base - 330*s, x + 60*s, base - 160*s], fill=(36, 38, 44))
    d.polygon([(x - 80*s, base - 160*s), (x - 60*s, base - 300*s), (x - 10*s, base - 300*s), (x + 10*s, base - 160*s)], fill=(40, 42, 50))
    for k in range(3):
        wx = x - 70*s + k*50*s; d.rectangle([wx, base - 110*s, wx + 30*s, base - 80*s], fill=(255, 206, 120) if lit else (22, 24, 28))
    if ice > 0:
        a = int(220*ice)
        d.rectangle([x - 92*s, base - 168*s, x + 92*s, base - 150*s], fill=ICE + (a,))
        for k in range(9):
            ix = x - 85*s + k*20*s; L = (20 + (k*37) % 40)*s*ice; d.polygon([(ix, base - 150*s), (ix + 8*s, base - 150*s), (ix + 4*s, base - 150*s + L)], fill=ICE + (a,))
def gauge(d, x0, y0, x1, y1, frac, col):
    d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=(18, 18, 22), outline=(90, 84, 74), width=3)
    d.rounded_rectangle([x0 + 8, y0 + 8, x0 + 8 + (x1 - x0 - 16)*frac, y1 - 8], radius=12, fill=col)
    for k in (1, 2): xx = x0 + (x1 - x0)*k/3; d.line([(xx, y0 + 4), (xx, y1 - 4)], fill=(0, 0, 0), width=4)
def house(d, x, base, s=1.0, lit=0.0):
    d.rectangle([x - 200*s, base - 230*s, x + 200*s, base], fill=(34, 32, 36)); d.polygon([(x - 240*s, base - 230*s), (x, base - 400*s), (x + 240*s, base - 230*s)], fill=(46, 44, 50))
    d.polygon([(x - 250*s, base - 225*s), (x, base - 410*s), (x + 250*s, base - 225*s), (x + 230*s, base - 215*s), (x, base - 380*s), (x - 230*s, base - 215*s)], fill=(235, 240, 250))
    for wx in (-120, 60):
        c = tuple(int(22 + (255 - 22)*lit*k) for k in (1, 0.8, 0.45)); d.rectangle([x + wx*s, base - 170*s, x + (wx + 70)*s, base - 90*s], fill=c, outline=(80, 80, 90), width=4)
    d.rectangle([x - 30*s, base - 120*s, x + 20*s, base], fill=(26, 22, 22))
    for k in range(12):
        ix = x - 230*s + k*40*s; L = (25 + (k*29) % 45)*s; d.polygon([(ix, base - 225*s), (ix + 10*s, base - 225*s), (ix + 5*s, base - 225*s + L)], fill=ICE + (230,))
    d.rectangle([0, base, W, base + 60], fill=(230, 236, 246))
def freq_chart(d, img, t, x0, y0, x1, y1, curve, t_end, below_col=RED):
    """curve: list of (time, hz); draws up to t_end"""
    d.rectangle([x0, y0, x1, y1], fill=(12, 14, 18), outline=(70, 70, 80), width=3)
    hz2y = lambda hz: y0 + (60.2 - hz)/(60.2 - 59.1)*(y1 - y0)
    for hz in (60.0, 59.4):
        yy = hz2y(hz); col = GREEN if hz == 60.0 else RED
        for xx in range(int(x0), int(x1), 30): d.line([(xx, yy), (xx + 16, yy)], fill=col + (200,), width=4)
        d.text((x1 - 12, yy - 24), f"{hz:.1f} HZ", font=F(26, "t"), fill=col, anchor="rm")
    T0, T1 = curve[0][0], curve[-1][0]; pts = []
    for k in range(240):
        tt = T0 + (T1 - T0)*k/239
        if tt > t_end: break
        hz = np.interp(tt, [c[0] for c in curve], [c[1] for c in curve]) + 0.006*math.sin(tt*9)
        pts.append((x0 + (x1 - x0)*k/239, hz2y(hz)))
    if len(pts) > 1:
        d.line(pts, fill=(250, 250, 250), width=6); x, y = pts[-1]; d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=AMBER)
    return hz2y
def digits(d, xy, s, size, col, glow_img=None):
    if glow_img is not None: glow(glow_img, xy[0], xy[1], size*1.4, col, 70)
    d.text(xy, s, font=F(size, "p"), fill=col, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
CLIP_TT = R.make_clipping("THE TEXAS TRIBUNE", "FEB 18, 2021", "Texas was \"seconds and minutes\" away from catastrophic monthslong blackouts, officials say")
CLIP_NPR = R.make_clipping("NPR", "JAN 3, 2022", "Texas officials put the final death toll from last year's winter storm at 246")
CLIP_TPR = R.make_clipping("TEXAS PUBLIC RADIO", "FEB 24, 2021", "Texas' Power Grid Was 4 Minutes And 37 Seconds Away From Collapsing")
ST_ROLL = R.make_stamp("ROLLING BLACKOUTS", 84); ST_COLL = R.make_stamp("COLLAPSE", 110); ST_246 = R.make_stamp("246 DIED", 104)
ST_FEB = R.make_stamp("FEB 15, 2021", 90); ST_DARK = R.make_stamp("MILLIONS IN THE DARK", 70)
CARD = R.make_card("TEXAS GRID OPERATOR", [("WHO", "ERCOT CEO"), ("SAID", "\"SECONDS AND MINUTES\""), ("RISK", "MONTHS WITHOUT POWER")], w=820, h=470)
# ---------- clock below 59.4 Hz ----------
TC0 = ST[5] + (wt(5, "clock") or TL[5]["sents"][2][1]); TCL = ST[7] + (wt(7, "climb") or TL[7]["sents"][0][2])
def timer_secs(T): return 0 if T < TC0 else min(263, (T - TC0)*263/max(0.5, TCL - TC0))
def hz_now(i, T):
    if i < 5: return 60.0 - (0.03*ease((T - ST[2])/2) if i >= 2 else 0)
    tb = ST[5] + (wt(5, "below") or TL[5]["sents"][1][1])
    if i == 5: return 59.95 - 0.65*ease((T - (tb - 1.2))/1.4) if T > tb - 1.2 else 59.95
    if i == 6: return 59.30 + 0.02*math.sin(T*3)
    if i == 7: return 59.30 + 0.70*ease((T - TCL)/2.5) if T > TCL else 59.30
    return 60.0
# ---------- captions / chrome ----------
KEY = re.compile(r"\d|seconds|minutes|months|freez|blackout|collapse|heartbeat|hertz|clock|fast|edge|died|price|dark|last\?", re.I)
REDW = re.compile(r"collapse|died|blackout|edge|freez", re.I)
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
    d.text((362, 110), "·  CASE #11", font=F(30, "t"), fill=PAPER, anchor="lm")
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA"); hz = hz_now(i, ST[i] + t); bad = hz < 59.4
    pulse = 1 if not bad else 0.6 + 0.4*abs(math.sin(t*6))
    d.rounded_rectangle([610, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=RED if bad else (90, 84, 74), width=2)
    d.text((636, 110), "GRID", font=F(26, "t"), fill=PAPER, anchor="lm")
    d.text((1005, 110), f"{hz:.2f} HZ", font=F(34, "t"), fill=tuple(int(c*pulse) for c in RED) if bad else GREEN, anchor="rm")
def timer_box(img, d, T, cy=330, big=True):
    s = timer_secs(T); m, sec = int(s // 60), int(s % 60); done = s >= 263
    col = GREEN if done else RED
    d.rounded_rectangle([250, cy - 90, 830, cy + 90], radius=26, fill=(0, 0, 0, 210), outline=col, width=4)
    d.text((W/2, cy - 52), "TIME BELOW 59.4 HZ  ·  LIMIT 9:00", font=F(26, "t"), fill=PAPER, anchor="mm")
    digits(d, (W/2, cy + 22), f"{m}:{sec:02d}", 110, col)
def clip_anim(img, clip, t, t0, dur, cy, sc=1.0, ang=-2):
    if t < t0 or t > t0 + dur: return
    a = ease((t - t0)/0.35); b = ease((t0 + dur - t)/0.3)
    paste_rot(img, clip, W/2 + (1 - a)*900 - (1 - b)*900, cy, ang + 1.5*(1 - a), sc)
def shake(t, amp): return (amp*math.sin(t*71)*math.cos(t*13), amp*math.cos(t*61)*math.sin(t*7 + 1))
# ---------- scenes ----------
def frame(i, t, f):
    S = TL[i]["sents"]; dur = DUR[i]; T = ST[i] + t; amp = 0
    img = R.BG.copy().convert("RGBA"); d = ImageDraw.Draw(img, "RGBA")
    w = lambda word, n=0: wt(i, word, n)
    if i == 0:
        img = SKY.copy(); tx_map(img, 0.0, 120, 1190, False); d = ImageDraw.Draw(img, "RGBA")
        digits(d, (W/2, 470), "4:37", 260, RED, img); d = ImageDraw.Draw(img, "RGBA")
        text_c(d, (W/2, 650), "MINUTES FROM A", F(52, "t"), PAPER, 4); text_c(d, (W/2, 720), "MONTHS-LONG BLACKOUT", F(60, "p"), AMBER, 6)
        tk = w("nobody")
        if tk is not None and t > tk: R.stamp_slam(img, ST_FEB, W/2, 1180, t - tk, -8, 0.9); amp = 14*max(0, 1 - (t - tk)/0.5)
        snow(img, t, 0.5)
    elif i == 1:
        img = SKY.copy(); snow(img, t, 1.0); d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 330), "MON · FEB 15, 2021 · 12:00 A.M.", t - 0.1, 24, F(44, "t"), AMBER, "mm")
        d.rectangle([0, 1380, W, 1450], fill=(150, 160, 182)); d.rectangle([0, 1450, W, H], fill=(10, 10, 14))
        tf = S[1][1]; xs = [150, 380, 610, 840]
        for k, x in enumerate(xs):
            q = ease((t - tf - 0.8 - k*0.9)/0.5) if t > tf else 0
            plant(d, x, 1380, 0.9, q < 0.5, q)
            if q > 0.5: label(d, (x, 1150), "OFFLINE", int(255*min(1, (q - 0.5)*2)), RED, 26)
        label(d, (W/2, 450), "DEEP FREEZE", 255, ICE, 34)
    elif i == 2:
        d = ImageDraw.Draw(img, "RGBA"); digits(d, (W/2, 380), "1:23 A.M.", 120, AMBER, img); d = ImageDraw.Draw(img, "RGBA")
        d.text((W/2, 560), "TEXAS POWER GENERATION", font=F(34, "t"), fill=PAPER, anchor="mm")
        th = w("third"); q = ease((t - th)/0.8) if th is not None and t > th else 0
        gauge(d, 120, 610, 960, 730, 1 - q/3, GREEN if q < 0.5 else AMBER)
        if q > 0: label(d, (W/2, 800), "1/3 DOWN", int(255*q), RED, 40)
        tb = w("blackouts")
        if tb is not None and t > tb: R.stamp_slam(img, ST_ROLL, W/2, 1100, t - tb, -7, 0.95); amp = 12*max(0, 1 - (t - tb)/0.5)
    elif i == 3:
        d = ImageDraw.Draw(img, "RGBA")
        if t < S[1][1] + 0.2: text_c(d, (W/2, 700), "BUT IT ISN'T ENOUGH", F(70, "p"), RED, 6)
        th = w("heartbeat")
        if th is not None and t > th - 0.2:
            q = ease((t - th + 0.2)/0.4); R.ecg(img, (90, 520, 990, 960), t, 999); d = ImageDraw.Draw(img, "RGBA"); d.rectangle([800, 524, 986, 600], fill=(8, 18, 12)); d.text((970, 560), "60 HZ", font=F(30, "t"), fill=GREEN, anchor="rm")
            d.text((W/2, 470), "THE GRID'S HEARTBEAT", font=F(34, "t"), fill=PAPER, anchor="mm")
            ts = w("sixty") or w("60")
            if ts is not None and t > ts - 0.1: digits(d, (W/2, 1120), "60.00 HZ", 120, GREEN, img)
    elif i == 4:
        d = ImageDraw.Draw(img, "RGBA")
        freq_chart(d, img, t, 90, 480, 990, 1060, [(0, 60.0), (1, 59.98), (2, 60.0)], 2)
        q = ease((t - 0.3)/0.5); label(d, (W/2, 400), "BELOW 59.4 HZ FOR 9 MINUTES =", int(255*q), PAPER, 32)
        tc = w("collapse")
        if tc is not None and t > tc: R.stamp_slam(img, ST_COLL, W/2, 1230, t - tc, -8, 1.0); amp = 18*max(0, 1 - (t - tc)/0.6)
        tn = w("nine") or w("9")
        if tn is not None and t > tn: label(d, (W/2, 1140), "9:00 LIMIT", int(255*ease((t - tn)/0.3)), RED, 36)
    elif i == 5:
        d = ImageDraw.Draw(img, "RGBA"); tb = w("below") or S[1][1]; tcl = w("clock") or S[2][1]
        if t < tcl: digits(d, (W/2, 330), "1:51 A.M.", 110, AMBER, img); d = ImageDraw.Draw(img, "RGBA")
        else: timer_box(img, d, T)
        curve = [(0, 59.95), (tb - 1.2, 59.92), (tb, 59.4), (tb + 0.6, 59.3), (dur, 59.3)]
        freq_chart(d, img, t, 90, 520, 990, 1100, curve, t)
        if t > tb: label(d, (W/2, 1180), "BELOW THE LINE", int(255*ease((t - tb)/0.3)), RED, 36); amp = 8*max(0, 1 - (t - tb)/0.6)
    elif i == 6:
        img = SKY.copy(); tc = w("cut") or S[0][1]
        off = 0.0 if t < tc else 0.8*ease((t - tc)/max(0.8, dur - tc - 0.8))
        tx_map(img, off, 255, 960); d = ImageDraw.Draw(img, "RGBA"); timer_box(img, d, T)
        tm = w("millions")
        if tm is not None and t > tm: R.stamp_slam(img, ST_DARK, W/2, 1360, t - tm, -6, 0.9)
    elif i == 7:
        d = ImageDraw.Draw(img, "RGBA"); timer_box(img, d, T)
        tclr = TCL - ST[7]; curve = [(0, 59.3), (tclr, 59.32), (tclr + 2.5, 60.0), (dur, 60.0)]
        freq_chart(d, img, t, 90, 520, 990, 980, curve, t)
        te = S[1][1]
        if t > te - 0.1:
            q = ease((t - te + 0.1)/0.4)
            d.rounded_rectangle([90, 1040, 990, 1150], radius=20, fill=(18, 18, 22), outline=(90, 84, 74), width=3)
            d.rounded_rectangle([98, 1048, 98 + 884*263/540, 1142], radius=14, fill=RED + (int(255*q),))
            d.rounded_rectangle([98 + 884*263/540, 1048, 982, 1142], radius=14, fill=(50, 52, 58, int(255*q)), outline=AMBER + (int(255*q),), width=4)
            d.text((98 + 884*263/1080, 1095), "4:23", font=F(44, "p"), fill=(255, 255, 255, int(255*q)), anchor="mm")
            d.text((98 + 884*263/540 + 884*277/1080, 1095), "4:37 LEFT", font=F(44, "p"), fill=AMBER + (int(255*q),), anchor="mm")
            label(d, (W/2, 1220), "THIS CLOSE TO THE EDGE", int(255*q), AMBER, 32)
    elif i == 8:
        q = ease((t - 0.05)/0.45); paste_rot(img, CARD, W/2 + 900*(1 - q), 650, -2, 1.0)
        clip_anim(img, CLIP_TT, t, 1.0, dur - 1.1, 1180, 0.85)
    elif i == 9:
        img = SKY.copy(); snow(img, t, 0.8); d = ImageDraw.Draw(img, "RGBA"); house(d, W/2, 1000, 1.1, 0.0)
        tp = w("price")
        if tp is not None and t > tp: label(d, (W/2, 420), "DAYS WITHOUT HEAT", int(255*ease((t - tp)/0.4)), ICE, 34)
        td = w("died")
        if td is not None and t > td - 0.6: R.stamp_slam(img, ST_246, W/2, 560, t - td + 0.6, -8, 0.95); amp = 12*max(0, 1 - (t - td + 0.6)/0.5)
        clip_anim(img, CLIP_NPR, t, (td or dur - 1.6) + 0.2, dur - (td or dur - 1.6) - 0.3, 1250, 0.8)
    elif i == 10:
        img = SKY.copy(); snow(img, t, 0.8); d = ImageDraw.Draw(img, "RGBA")
        to = w("out"); lit = 1.0 if to is None or t < to else (0.0 if t > to + 0.25 else 0.5 + 0.5*math.sin((t - to)*80))
        house(d, W/2, 1240, 1.1, lit)
        tq = w("last")
        if tq is not None and t > tq - 0.1:
            q2 = eob((t - tq + 0.1)/0.4); bob = 8*math.sin(t*6)
            d.rounded_rectangle([140, 300 + bob, 940, 400 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
            d.text((W/2 - 20, 350 + bob), "HOW LONG COULD YOU LAST?", font=F(int(44*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
        d.text((W/2, 1850), "Sources: ERCOT via Texas Public Radio/KUT, Texas Tribune, CBS News, NPR · Illustrations", font=F(22, "m"), fill=(150, 150, 150), anchor="mm")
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
