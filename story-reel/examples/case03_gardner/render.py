"""Case #3 — Gardner Museum heist. Scene renderer built on the Case #1 toolkit (helpers/assets from ty2/render.py)."""
import json, math, os, re, subprocess, sys
import numpy as np
_argv = sys.argv[:]; sys.argv = ["x", "none"]
sys.path.insert(0, "/home/claude/ty2"); sys.path.insert(0, "/home/claude/pfp")
import render as R
sys.argv = _argv
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE = "/home/claude/gsm"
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

# ---------- Case #3 props ----------
GOLD, GOLD_D, GOLD_L = (176, 136, 60), (110, 80, 30), (230, 196, 120)
CLIP_NPR = R.make_clipping("NPR", "MAY 24, 2017", "Hot Tip On Old Heist Could Be Worth $10 Million, Gardner Museum Says")
CLIP_NBC = R.make_clipping("NBC NEWS", "AUG 2015", "With Suspects in 1990 Boston Museum Heist Dead, FBI Focuses on Finding Art")
ST_UNSOLVED = R.ST_UNSOLVED
ST_DEAD = R.make_stamp("DECEASED", 80)
ST_CUT = R.make_stamp("CUT FROM FRAME", 62)
ST_RULE = R.make_stamp("RULE BROKEN", 70)

def frame_img(w, h, b=46, inner=None, label=None):
    """Gilded frame; inner = painting image or None (empty, shows damask wall)."""
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([26, 30, w + 22, h + 24], fill=(0, 0, 0, 170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im); x0, y0 = 14, 14
    for k in range(b):
        q = k / b; c = tuple(int(GOLD_D[j] + (GOLD_L[j] - GOLD_D[j]) * (0.5 + 0.5 * math.sin(q * 9.0))) for j in range(3))
        d.rectangle([x0 + k, y0 + k, x0 + w - k, y0 + h - k], outline=c, width=1)
    for (cx, cy) in [(x0 + b/2, y0 + b/2), (x0 + w - b/2, y0 + b/2), (x0 + b/2, y0 + h - b/2), (x0 + w - b/2, y0 + h - b/2)]:
        d.ellipse([cx - b*0.38, cy - b*0.38, cx + b*0.38, cy + b*0.38], fill=GOLD_L, outline=GOLD_D, width=3)
    ix0, iy0, ix1, iy1 = x0 + b, y0 + b, x0 + w - b, y0 + h - b
    if inner is None:
        d.rectangle([ix0, iy0, ix1, iy1], fill=(58, 30, 34))
        for yy in range(int(iy0) + 20, int(iy1), 46):
            for xx in range(int(ix0) + 20 + (yy // 46 % 2) * 23, int(ix1), 46):
                d.ellipse([xx - 7, yy - 10, xx + 7, yy + 10], outline=(76, 42, 46), width=2)
    else:
        im.paste(inner.resize((int(ix1 - ix0), int(iy1 - iy0))), (int(ix0), int(iy0)))
    return im

def painting_sea(w=600, h=760):
    im = Image.new("RGB", (w, h), (30, 26, 20)); d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h; d.line([(0, y), (w, y)], fill=(int(40 + 60 * (1 - k)), int(36 + 46 * (1 - k)), int(26 + 20 * (1 - k))))
    d.ellipse([w*0.45, -h*0.1, w*1.2, h*0.35], fill=(170, 150, 100))
    d.polygon([(0, h*0.62), (w*0.3, h*0.5), (w*0.6, h*0.58), (w, h*0.45), (w, h), (0, h)], fill=(28, 34, 30))
    d.polygon([(w*0.1, h*0.62), (w*0.55, h*0.75), (w*0.62, h*0.62), (w*0.22, h*0.5)], fill=(60, 40, 22))
    d.line([(w*0.38, h*0.62), (w*0.30, h*0.12)], fill=(40, 28, 16), width=10)
    d.polygon([(w*0.30, h*0.14), (w*0.62, h*0.30), (w*0.36, h*0.48)], fill=(190, 170, 120))
    for k in range(9): d.ellipse([w*(0.25 + k*0.04), h*0.58, w*(0.25 + k*0.04) + 16, h*0.58 + 16], fill=(20, 16, 12))
    d.arc([-w*0.2, h*0.45, w*0.7, h*1.0], 200, 330, fill=(200, 200, 180), width=8)
    return im.filter(ImageFilter.GaussianBlur(1.2))
def painting_concert(w=560, h=620):
    im = Image.new("RGB", (w, h), (70, 64, 52)); d = ImageDraw.Draw(im)
    d.rectangle([0, h*0.62, w, h], fill=(60, 50, 40))
    for k in range(0, int(w), 40):
        for j in range(int(h*0.62), h, 40): d.rectangle([k, j, k+20, j+20], fill=(40, 34, 28))
    d.rectangle([w*0.05, h*0.1, w*0.4, h*0.45], fill=(110, 100, 80)); d.rectangle([w*0.55, h*0.08, w*0.95, h*0.4], fill=(100, 96, 84))
    d.rectangle([w*0.08, h*0.5, w*0.6, h*0.62], fill=(50, 36, 26))
    d.ellipse([w*0.18, h*0.3, w*0.28, h*0.42], fill=(210, 180, 150)); d.polygon([(w*0.14, h*0.42), (w*0.32, h*0.42), (w*0.36, h*0.66), (w*0.12, h*0.66)], fill=(220, 200, 150))
    d.ellipse([w*0.45, h*0.3, w*0.55, h*0.42], fill=(190, 160, 130)); d.polygon([(w*0.42, h*0.42), (w*0.58, h*0.42), (w*0.6, h*0.7), (w*0.40, h*0.7)], fill=(50, 50, 60))
    d.ellipse([w*0.68, h*0.28, w*0.78, h*0.40], fill=(220, 190, 160)); d.polygon([(w*0.64, h*0.40), (w*0.82, h*0.40), (w*0.86, h*0.68), (w*0.62, h*0.68)], fill=(200, 150, 70))
    return im.filter(ImageFilter.GaussianBlur(1.2))
def painting_manet(w=420, h=330):
    im = Image.new("RGB", (w, h), (150, 140, 110)); d = ImageDraw.Draw(im)
    d.rectangle([0, h*0.7, w, h], fill=(120, 100, 80))
    d.ellipse([w*0.42, h*0.2, w*0.6, h*0.44], fill=(210, 180, 150)); d.rectangle([w*0.40, h*0.05, w*0.62, h*0.22], fill=(20, 20, 22)); d.rectangle([w*0.34, h*0.2, w*0.68, h*0.24], fill=(20, 20, 22))
    d.polygon([(w*0.34, h*0.44), (w*0.7, h*0.44), (w*0.76, h), (w*0.28, h)], fill=(30, 30, 34))
    return im.filter(ImageFilter.GaussianBlur(1.0))
SEA, CONCERT, MANET = painting_sea(), painting_concert(), painting_manet()
FR_SEA = frame_img(560, 700, inner=SEA); FR_SEA_EMPTY = frame_img(560, 700)
FR_CON = frame_img(500, 560, inner=CONCERT); FR_CON_EMPTY = frame_img(500, 560)
FR_MAN = frame_img(380, 300, b=34, inner=MANET); FR_MAN_EMPTY = frame_img(380, 300, b=34)
CARD_GUARD = R.make_card("NIGHT WATCHMAN", [("AGE", "23"), ("POST", "SECURITY DESK"), ("RULE", "NEVER OPEN THE DOOR")], w=800, h=470)
SUS1 = R.make_card("SUSPECT #1", [("NAMED BY FBI", "2015"), ("CHARGED", "NEVER")], w=470, h=380)
SUS2 = R.make_card("SUSPECT #2", [("NAMED BY FBI", "2015"), ("CHARGED", "NEVER")], w=470, h=380)

def cop(d, x, y, s=1.0, a=255):
    c = (6, 6, 8, a)
    d.ellipse([x - 44*s, y - 150*s, x + 44*s, y - 56*s], fill=c)
    d.polygon([(x - 56*s, y - 140*s), (x + 56*s, y - 140*s), (x + 50*s, y - 176*s), (x - 50*s, y - 176*s)], fill=c)
    d.rectangle([x - 70*s, y - 142*s, x + 46*s, y - 128*s], fill=c)
    d.ellipse([x - 9*s, y - 172*s, x + 9*s, y - 154*s], fill=(200, 170, 80, a))
    d.polygon([(x - 110*s, y + 260*s), (x - 90*s, y - 40*s), (x - 40*s, y - 60*s), (x + 40*s, y - 60*s), (x + 90*s, y - 40*s), (x + 110*s, y + 260*s)], fill=c)
    d.polygon([(x + 20*s, y - 20*s), (x + 44*s, y - 20*s), (x + 44*s, y + 10*s), (x + 32*s, y + 20*s), (x + 20*s, y + 10*s)], fill=(200, 170, 80, a))
def museum(img, t, door_open=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([60, 380, 1020, 1480], fill=(46, 40, 38)); d.rectangle([60, 380, 1020, 420], fill=(60, 52, 48))
    for k in range(4):
        x = 140 + k * 220; d.rounded_rectangle([x, 470, x + 120, 640], radius=60, fill=(20, 22, 30)); d.rectangle([x, 560, x + 120, 640], fill=(20, 22, 30))
    for yy in range(420, 1480, 38): d.line([(60, yy), (1020, yy)], fill=(54, 48, 44), width=2)
    dx0, dy0, dx1, dy1 = 400, 900, 680, 1480
    d.rectangle([dx0 - 20, dy0 - 20, dx1 + 20, dy1], fill=(70, 62, 56))
    d.rectangle([dx0, dy0, dx1, dy1], fill=(255, 220, 150, int(220 * door_open)) if door_open > 0 else (30, 24, 20))
    w = (dx1 - dx0) * (1 - 0.85 * door_open); d.rectangle([dx0, dy0, dx0 + w, dy1], fill=(52, 34, 24)); d.ellipse([dx0 + w - 30, 1180, dx0 + w - 16, 1194], fill=(200, 170, 90))
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([450, 700, 630, 880], fill=(255, 210, 140, 110)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(img, "RGBA"); d.polygon([(500, 820), (580, 820), (560, 860), (520, 860)], fill=(255, 220, 160))
    d.rectangle([720, 1080, 770, 1170], fill=(150, 140, 120)); d.ellipse([733, 1100, 757, 1124], fill=(200, 40, 40) if int(t*6) % 2 else (90, 20, 20))
    d.text((745, 1200), "SIDE ENTRANCE", font=F(24, "t"), fill=GREY, anchor="mm")

# ---------- captions ----------
KEY = re.compile(r"\d|police|aren't|robbery|Rembrandt|Vermeer|Degas|Manet|seascape|empty|million|FBI|dead|minutes|panic|opens|never", re.I)
REDW = re.compile(r"aren't|robbery|dead|panic|never", re.I)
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
    d.text((362, 110), "·  CASE #3", font=F(30, "t"), fill=PAPER, anchor="lm")
def minutes_now(i, t):
    if i < 5: return 0
    if i in (5, 6):
        a = TL[5]["start"] + TL[5]["sents"][0][1]; b = TL[6]["start"] + TL[6]["dur"] - 0.6
        return int(81 * ease((TL[i]["start"] + t - a) / (b - a)))
    return 81
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA"); m = minutes_now(i, t)
    on = 0 < m
    d.rounded_rectangle([600, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=RED if on else (90, 84, 74), width=2)
    d.text((626, 110), "MINUTES INSIDE", font=F(26, "t"), fill=PAPER, anchor="lm")
    d.text((1005, 110), f"{m}/81", font=F(38, "t"), fill=RED if on else GREY, anchor="rm")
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
        return 0
    if i == 0:
        img = SKY.copy(); museum(img, t)
        d = ImageDraw.Draw(img, "RGBA")
        cop(d, 470, 1210, 0.92); cop(d, 640, 1225, 0.96)
        rain(img, t, 0.4)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 300), "BOSTON  ·  1:24 A.M.", t - 0.2, 22, F(46, "t"), AMBER, "mm")
        ta = wt("arent") or S[1][1]
        if t >= ta - 0.05:
            R.stamp_slam(img, R.make_stamp("NOT POLICE", 110), W/2, 760, t - ta + 0.05, -10, 0.95); amp = 18*max(0, 1-(t-ta)/0.45)
    elif i == 1:
        img = SKY.copy(); museum(img, t)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 300), "MARCH 18, 1990", t - 0.1, 18, F(60, "t"), AMBER, "mm")
        tb = wt("buzzer")
        if t > tb:
            q = ease((t - tb)/0.4); d.ellipse([745 - 60*q, 1112 - 60*q, 745 + 60*q, 1112 + 60*q], outline=(255, 80, 80, int(200*(1-q*0.7))), width=5)
        cop(d, 470, 1210, 0.92); cop(d, 640, 1225, 0.96)
        if t > S[1][1] - 0.2:
            label(d, (W/2, 410), "ISABELLA STEWART GARDNER MUSEUM", int(255*ease((t - S[1][1] + 0.2)/0.4)), PAPER, 32)
        if t > S[2][1]:
            q = ease((t - S[2][1])/0.4); label(d, (W/2, 790), "\"DISTURBANCE CALL\"", int(255*q), AMBER, 40)
        rain(img, t, 0.35)
    elif i == 2:
        q = ease((t - 0.05)/0.45); paste_rot(img, CARD_GUARD, W/2 + 900*(1-q), 640, -2, 1.0)
        to = wt("opens")
        if to and t > to - 0.1:
            qd = ease((t - to + 0.1)/0.6)
            g = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.rectangle([380, 950, 700, 1470], fill=(255, 214, 140, int(230*qd)))
            img.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
            d = ImageDraw.Draw(img, "RGBA"); w = 320 * (1 - 0.85*qd)
            d.rectangle([380, 950, 380 + w, 1470], fill=(52, 34, 24)); d.rectangle([360, 930, 720, 950], fill=(70, 62, 56))
            if qd > 0.3: cop(d, 540, 1300, 0.7, int(255*min(1, (qd - 0.3)*2)))
            R.stamp_slam(img, ST_RULE, 820, 1000, t - to - 0.3, -8, 0.85)
        else:
            d = ImageDraw.Draw(img, "RGBA"); d.rectangle([360, 930, 720, 1470], fill=(70, 62, 56)); d.rectangle([380, 950, 700, 1470], fill=(52, 34, 24))
            d.ellipse([660, 1200, 676, 1216], fill=(200, 170, 90))
    elif i == 3:
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([120, 980, 960, 1060], fill=(70, 52, 38)); d.rectangle([140, 1060, 940, 1440], fill=(50, 36, 26))
        for k in range(3): d.rectangle([200 + k*170, 860, 340 + k*170, 975], fill=(30, 34, 40), outline=(80, 86, 96), width=3)
        bx, by = 820, 1010; pulse = 0.5 + 0.5*math.sin(t*7)
        d.ellipse([bx - 34, by - 34, bx + 34, by + 34], fill=(200, 30, 36)); d.ellipse([bx - 50 - 10*pulse, by - 50 - 10*pulse, bx + 50 + 10*pulse, by + 50 + 10*pulse], outline=(255, 70, 70, 150), width=4)
        label(d, (bx, by - 100), "PANIC BUTTON", 255, RED, 30)
        ts = S[1][1]
        gx = 640 - 520*ease((t - ts)/1.6) if t > ts else 640
        R_ = (8, 8, 10, 255)
        spot(img, gx, 1000, 260, 80); d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([gx - 44, 696, gx + 44, 794], fill=(150, 110, 60)); d.polygon([(gx - 94, 1440), (gx - 84, 816), (gx + 84, 816), (gx + 94, 1440)], fill=(150, 110, 60))
        d.ellipse([gx - 40, 700, gx + 40, 790], fill=R_); d.polygon([(gx - 90, 1440), (gx - 80, 820), (gx + 80, 820), (gx + 90, 1440)], fill=R_)
        if t > ts + 0.4:
            dist = int(min(1, (t - ts)/1.6) * 520)
            d.line([(gx + 60, 1150), (bx - 60, 1150)], fill=AMBER + (220,), width=4)
            d.text(((gx + bx)/2, 1120), "OUT OF REACH", font=F(30, "t"), fill=AMBER, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
        typed(d, (W/2, 420), "\"COME OUT FROM BEHIND THE DESK.\"", t - 0.15, 26, F(40, "t"), PAPER, "mm")
    elif i == 4:
        d = ImageDraw.Draw(img, "RGBA")
        ty = wt("gentlemen") - 0.1
        if t < S[1][1] - 0.1:
            spot(img, W/2, 1200, 520, 60); d = ImageDraw.Draw(img, "RGBA")
            qa = int(255*ease((t - 0.02)/0.5)); cop(d, 360, 1260, 1.25, qa); cop(d, 720, 1280, 1.3, qa)
            typed(d, (W/2, 760), "\"GENTLEMEN...", t - ty, 18, F(76, "t"), PAPER, "mm", False)
            if t > wt("robbery") - 0.4: typed(d, (W/2, 880), "THIS IS A ROBBERY.\"", t - wt("robbery") + 0.4, 22, F(76, "t"), RED, "mm", False)
            if t > wt("robbery"): amp = 10*max(0, 1-(t - wt("robbery"))/0.4)
        else:
            q = ease((t - S[1][1] + 0.1)/0.4)
            for k, x in enumerate((360, 720)):
                cx, cy = x, 900
                d.ellipse([cx - 90, cy - 150, cx + 10, cy - 50], outline=(190, 190, 196, int(255*q)), width=16)
                d.ellipse([cx - 10, cy - 50, cx + 90, cy + 50], outline=(190, 190, 196, int(255*q)), width=16)
                d.line([(cx - 10, cy - 70), (cx + 10, cy - 30)], fill=(190, 190, 196, int(255*q)), width=8)
                label(d, (cx, cy + 150), f"GUARD #{k+1}", int(255*q), PAPER, 30)
            label(d, (W/2, 1260), "BASEMENT", int(255*q), AMBER, 40)
    elif i == 5:
        wall(img); spot(img, W/2, 860)
        tc = wt("cut")
        if t < tc + 0.1: paste_rot(img, FR_SEA, W/2, 860, 0, 1.0)
        else:
            q = ease((t - tc - 0.1)/0.9)
            paste_rot(img, FR_SEA_EMPTY, W/2, 860, 0, 1.0)
            sea = SEA.resize((468, 608)).convert("RGBA"); paste_rot(img, sea, W/2 + 40*q, 860 + 500*q*q, 6*q, 1.0, max(0, 1 - q*1.1))
        d = ImageDraw.Draw(img, "RGBA")
        if tc and tc - 0.3 < t < tc + 1.0:
            p = ease((t - tc + 0.3)/1.0); per = [(W/2 - 234, 556), (W/2 + 234, 556), (W/2 + 234, 1164), (W/2 - 234, 1164), (W/2 - 234, 556)]
            L = p * 4; pts = [per[0]]
            for k in range(4):
                seg = min(1, max(0, L - k)); a, b = per[k], per[k + 1]
                if seg > 0: pts.append((a[0] + (b[0] - a[0])*seg, a[1] + (b[1] - a[1])*seg))
            d.line(pts, fill=(240, 240, 250), width=5)
        ts = wt("seascape")
        if t > S[1][1]: label(d, (W/2, 420), "REMBRANDT · STORM ON THE SEA OF GALILEE", int(255*ease((t - S[1][1])/0.4)), PAPER, 30)
        if ts and t > ts - 0.1: label(d, (W/2, 1330), "HIS ONLY SEASCAPE", 255, AMBER, 40)
    elif i == 6:
        wall(img); spot(img, 330, 760, 360); spot(img, 780, 1060, 320)
        tv = wt("vermeer"); 
        paste_rot(img, FR_CON if t < tv + 0.5 else FR_CON_EMPTY, 330, 760, -1, 0.82)
        tm = wt("manet")
        paste_rot(img, FR_MAN if t < tm + 0.2 else FR_MAN_EMPTY, 780, 1100, 1, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        if t > tv: label(d, (330, 430), "VERMEER · THE CONCERT", 255, PAPER, 30)
        if t > tm: label(d, (780, 900), "MANET · CHEZ TORTONI", 255, PAPER, 28)
        td = wt("degas")
        if t > td:
            for k in range(5):
                qq = eob((t - td - k*0.08)/0.3)
                if qq > 0.02: d.rectangle([590 + k*80, 600, 650 + k*80, 680], fill=(230, 222, 200, int(255*min(1, qq))), outline=GOLD, width=4)
            label(d, (790, 560), "DEGAS ×5", 255, PAPER, 28)
        if t > S[1][1] + 0.6: label(d, (W/2, 1330), "13 WORKS STOLEN", 255, AMBER, 40)
        if t > S[2][1]:
            q = ease((t - S[2][1])/1.2); g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle([0, 0, W, H], fill=(0, 0, 0, int(170*min(1, (t - S[2][1])/0.4)))); img.alpha_composite(g)
            d = ImageDraw.Draw(img, "RGBA")
            RR.text_c(d, (W/2, 860), f"${int(500*q)}{',000,000' if q > 0.999 else ' MILLION'}" if q < 0.999 else "$500,000,000", F(120, "p"), AMBER, stroke=8)
            RR.text_c(d, (W/2, 980), "ESTIMATED VALUE TODAY", F(40, "t"), PAPER)
    elif i == 7:
        wall(img)
        for k, (x, y, fr, sc) in enumerate([(270, 820, FR_SEA_EMPTY, 0.62), (800, 760, FR_CON_EMPTY, 0.66), (560, 1230, FR_MAN_EMPTY, 0.9)]):
            spot(img, x, y, 300, 70)
            q = ease((t - 0.05 - k*0.25)/0.5); paste_rot(img, fr, x, y + 40*(1 - q), 0, sc, q)
        d = ImageDraw.Draw(img, "RGBA")
        tw = wt("waiting")
        if tw and t > tw - 0.1: label(d, (W/2, 420), "STILL ON THE WALL TODAY", int(255*ease((t - tw + 0.1)/0.4)), AMBER, 36)
    elif i == 8:
        d = ImageDraw.Draw(img, "RGBA")
        q = ease((t - 0.05)/0.45); px = W/2 + 900*(1 - q)
        poster = Image.new("RGBA", (700, 520), (0, 0, 0, 0)); pd = ImageDraw.Draw(poster)
        pd.rectangle([0, 0, 700, 520], fill=PAPER); pd.rectangle([0, 0, 700, 90], fill=RED)
        pd.text((350, 46), "REWARD", font=F(64, "p"), fill=(255, 240, 230), anchor="mm")
        pd.text((350, 220), "$10,000,000", font=F(96, "p"), fill=INK, anchor="mm")
        pd.text((350, 320), "FOR THE SAFE RETURN", font=F(34, "t"), fill=INK, anchor="mm"); pd.text((350, 366), "OF ALL 13 WORKS", font=F(34, "t"), fill=INK, anchor="mm")
        pd.text((350, 470), "UNCLAIMED", font=F(40, "t"), fill=RED, anchor="mm")
        paste_rot(img, poster, px, 660, -2, 1.0)
        clip_anim(img, CLIP_NPR, t, S[0][1] + 1.2, dur - S[0][1] - 1.2, 1220, sc=0.82)
    elif i == 9:
        for k, (x, cd) in enumerate([(300, SUS1), (780, SUS2)]):
            q = ease((t - k*0.12)/0.3); paste_rot(img, cd, x + 900*(1 - q)*(1 if k else -1), 650, [-3, 3][k], 0.95)
        td = wt("dead")
        if td and t > td:
            R.stamp_slam(img, ST_DEAD, 300, 720, t - td, -10, 0.9); R.stamp_slam(img, ST_DEAD, 780, 720, t - td - 0.15, 8, 0.9)
        clip_anim(img, CLIP_NBC, t, 0.6, dur - 0.7, 1230, sc=0.8)
    elif i == 10:
        wall(img); spot(img, W/2, 860)
        paste_rot(img, FR_SEA_EMPTY, W/2, 860, 0, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        RR.text_c(d, (W/2, 860), "?", F(260, "p"), (90, 60, 60), stroke=0)
        if t > S[1][1]: R.stamp_slam(img, ST_UNSOLVED, W/2, 1230, t - S[1][1], -8, 0.8)
        if t > S[2][1] - 0.1:
            q2 = eob((t - S[2][1] + 0.1)/0.4); bob = 8*math.sin(t*6); d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([130, 280 + bob, 950, 380 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
            d.text((W/2 - 20, 330 + bob), "WHERE IS THE ART? COMMENT", font=F(int(44*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
            if q2 > 0.5: d.polygon([(900, 318 + bob), (932, 318 + bob), (916, 344 + bob)], fill=(0, 0, 0))
        d.text((W/2, 1850), "Sources: Gardner Museum, FBI, Boston Globe, NPR, NBC News · Illustrations", font=F(24, "m"), fill=(150, 150, 150), anchor="mm")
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
