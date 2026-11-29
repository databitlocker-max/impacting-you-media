"""Case #2 — D.B. Cooper. Scene renderer built on the Case #1 toolkit (helpers/assets from ty2/render.py)."""
import json, math, os, re, subprocess, sys
import numpy as np
_argv = sys.argv[:]; sys.argv = ["x", "none"]
sys.path.insert(0, "/home/claude/ty2")
import render as R
sys.argv = _argv
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE = "/home/claude/dbc"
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

# ---------- assets ----------
def doc(path, w):
    im = Image.open(path).convert("RGB"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    out = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([24, 28, im.width + 16, im.height + 18], fill=(0, 0, 0, 170))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); out.paste(im, (16, 16)); return out
BULLETIN = doc(BASE + "/docs/wanted.jpg", 760)
SKETCH = doc(BASE + "/docs/sketch.jpg", 560)
CLIP_NPR = R.make_clipping("NPR", "JUL 13, 2016", "FBI Is Giving Up On Solving The Mystery Of D.B. Cooper")
ST_UNSOLVED = R.ST_UNSOLVED
ST_BOMB = R.make_stamp("BOMB", 120)
ST_DB = R.make_stamp("D.B.", 90)
ST_SER = None

def ticket():
    w, h = 820, 380
    im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([18, 22, w + 14, h + 18], fill=(0, 0, 0, 160)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, w + 8, h + 8], fill=(236, 228, 206)); d.rectangle([8, 8, w + 8, 80], fill=(176, 40, 44))
    d.text((32, 44), "PASSENGER TICKET  ·  ONE WAY", font=F(34, "t"), fill=(255, 245, 230), anchor="lm")
    rows = [("FLIGHT", "305"), ("FROM", "PORTLAND, OR"), ("TO", "SEATTLE, WA"), ("NAME", "DAN COOPER"), ("PAID", "CASH")]
    for k, (a, b) in enumerate(rows):
        y = 118 + k * 52
        d.text((40, y), a, font=F(26, "t"), fill=(120, 108, 92), anchor="lm"); d.text((220, y), b, font=F(38, "t"), fill=INK, anchor="lm")
    for x in range(600, w, 6): d.line([(x, 100), (x, 100 + (x % 17) * 6 + 120)], fill=(30, 26, 22), width=2 if x % 4 else 3)
    d.text((w - 20, h - 10), "RECREATION", font=F(22, "t"), fill=(150, 140, 120), anchor="rb")
    return im
TICKET = ticket()

def note():
    w, h = 700, 420
    im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([8, 8, w + 8, h + 8], fill=(240, 236, 224))
    for y in range(90, h, 52): d.line([(30, y), (w - 10, y)], fill=(190, 200, 220), width=2)
    f = F(44, "t")
    for k, ln in enumerate(["I HAVE A BOMB IN", "MY BRIEFCASE. I WANT", "YOU TO SIT NEXT", "TO ME."]):
        d.text((48, 78 + k * 66), ln, font=f, fill=(30, 30, 60), anchor="lm")
    d.text((w - 12, h - 6), "RECREATION", font=F(22, "t"), fill=(150, 140, 120), anchor="rb")
    return im.rotate(-4, resample=Image.BICUBIC, expand=True)
NOTE = note()

def plane_img(scale=1.0, stairs=0.0):
    w, h = int(900 * scale), int(300 * scale)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = scale; c = (8, 8, 10, 255)
    d.rounded_rectangle([60*s, 120*s, 860*s, 185*s], radius=int(32*s), fill=c)
    d.polygon([(860*s, 125*s), (895*s, 150*s), (860*s, 182*s)], fill=c)
    d.polygon([(60*s, 125*s), (20*s, 40*s), (95*s, 40*s), (150*s, 125*s)], fill=c)          # tail fin
    d.polygon([(0*s, 40*s), (130*s, 30*s), (130*s, 48*s), (0*s, 52*s)], fill=c)             # T-tail
    for y0 in (100, 132): d.rounded_rectangle([120*s, y0*s, 260*s, (y0+28)*s], radius=int(14*s), fill=c)   # rear engines
    d.polygon([(380*s, 160*s), (640*s, 160*s), (520*s, 250*s), (420*s, 250*s)], fill=c)     # wing
    for x in range(330, 820, 28): d.rectangle([x*s, 140*s, (x+12)*s, 150*s], fill=(255, 214, 150, 160))
    if stairs > 0:
        ang = 45 * stairs
        L = 120 * s
        x0, y0 = 90 * s, 180 * s
        d.line([(x0, y0), (x0 - L*math.cos(math.radians(ang))*0.3, y0 + L*math.sin(math.radians(ang)))], fill=c, width=int(16*s))
    return im


# ---------- v2 props (Case #1 dossier style) ----------
CARD_PAX = R.make_card("PASSENGER · ROW 18", [("NAME", "DAN COOPER"), ("LOOK", "DARK SUIT, BLACK TIE"), ("ORDER", "BOURBON & SODA")], w=800, h=470)
CARD_EVID = None
def bez(p0, p1, p2, p3, n=40):
    out = []
    for k in range(n + 1):
        u = k / n; a = (1-u)**3; b = 3*u*(1-u)**2; c = 3*u*u*(1-u); e = u**3
        out.append((a*p0[0]+b*p1[0]+c*p2[0]+e*p3[0], a*p0[1]+b*p1[1]+c*p2[1]+e*p3[1]))
    return out
def glass_img():
    w, h = 190, 230; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([20, 200, 170, 228], fill=(0, 0, 0, 120))
    d.polygon([(22, 20), (168, 20), (156, 214), (34, 214)], fill=(200, 210, 220, 50), outline=(220, 228, 236, 170))
    d.polygon([(28, 95), (162, 95), (156, 210), (34, 210)], fill=(150, 88, 34, 215))
    for (x, y, s) in [(50, 70, 46), (98, 82, 42), (70, 118, 40)]:
        d.rounded_rectangle([x, y, x+s, y+s], radius=8, fill=(230, 236, 242, 120), outline=(255, 255, 255, 170), width=2)
    d.rectangle([28, 92, 162, 98], fill=(220, 170, 110, 200))
    d.line([(40, 30), (52, 200)], fill=(255, 255, 255, 120), width=6)
    return im
GLASS = glass_img()
def briefcase(prog):
    """prog: dict wires/sticks/battery in 0..1"""
    w, h = 900, 760; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lid = [(110, 40), (790, 40), (860, 300), (40, 300)]
    d.polygon(lid, fill=(58, 34, 26)); d.polygon([(140, 70), (760, 70), (815, 280), (85, 280)], fill=(92, 30, 30))
    for y in range(90, 280, 22): d.line([(130 - (y-70)*0.2, y), (770 + (y-70)*0.2, y)], fill=(80, 24, 26), width=2)
    d.rounded_rectangle([20, 300, 880, 720], radius=26, fill=(52, 32, 22), outline=(108, 76, 48), width=6)
    d.rounded_rectangle([50, 320, 850, 690], radius=18, fill=(24, 16, 14))
    for x in (230, 670): d.rounded_rectangle([x-34, 292, x+34, 330], radius=8, fill=(178, 150, 90), outline=(120, 96, 50), width=3)
    sa = prog.get("sticks", 0)
    if sa > 0:
        a = int(255*sa)
        for j in range(8):
            x = 90 + j*58
            d.rounded_rectangle([x, 380, x+50, 660], radius=22, fill=(176, 30, 34, a), outline=(110, 14, 18, a), width=3)
            d.line([(x+14, 400), (x+14, 640)], fill=(230, 90, 90, int(a*0.6)), width=5)
        for yb in (450, 590): d.rectangle([82, yb, 556, yb+26], fill=(40, 40, 44, a))
    ba = prog.get("battery", 0)
    if ba > 0:
        a = int(255*ba)
        d.rounded_rectangle([600, 450, 820, 650], radius=12, fill=(34, 34, 38, a), outline=(150, 150, 156, a), width=4)
        d.rectangle([636, 428, 676, 452], fill=(170, 60, 50, a)); d.rectangle([746, 428, 786, 452], fill=(150, 150, 156, a))
        d.text((710, 550), "6V", font=F(54, "p"), fill=(220, 200, 120, a), anchor="mm")
    wa = prog.get("wires", 0)
    if wa > 0:
        cols = [(214, 44, 44), (50, 110, 220), (230, 200, 60), (214, 44, 44), (50, 110, 220)]
        for j, c in enumerate(cols):
            p = bez((120 + j*90, 380), (150 + j*80, 250 - j*20), (560 + j*30, 260 + j*25), (656 if j % 2 == 0 else 766, 430))
            n = max(2, int(len(p)*min(1, wa)))
            d.line(p[:n], fill=c + (255,), width=7, joint="curve")
    d.text((w-60, h-10), "RECREATION", font=F(22, "t"), fill=(150, 140, 120), anchor="rb")
    return im
def bundle():
    w, h = 250, 112; im = Image.new("RGBA", (w+16, h+16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([10, 12, w+10, h+12], fill=(0, 0, 0, 120))
    for k in range(4): d.rectangle([4-k, 4+k*3, w-k, h-12+k*3], fill=(92-k*6, 124-k*6, 90-k*6), outline=(60, 80, 58))
    d.rectangle([4, 4, w, h-12], fill=(118, 150, 112), outline=(70, 96, 66), width=2)
    d.ellipse([w/2-26, 22, w/2+26, h-30], outline=(70, 96, 66), width=3)
    d.text((30, 30), "20", font=F(30, "p"), fill=(60, 84, 58), anchor="mm"); d.text((w-26, h-38), "20", font=F(30, "p"), fill=(60, 84, 58), anchor="mm")
    d.rectangle([w/2-52, 0, w/2+52, h-4], fill=(236, 226, 196), outline=(170, 150, 110), width=2)
    d.text((w/2, (h-4)/2), "$20,000", font=F(24, "t"), fill=INK, anchor="mm")
    return im
BUNDLE = bundle()
def rotten_bills():
    w, h = 820, 430; im = Image.new("RGBA", (w+30, h+30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([18, 22, w+14, h+18], fill=(0, 0, 0, 160)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rectangle([8, 8, w+8, h+8], fill=PAPER); d.rectangle([8, 8, w+8, 70], fill=(214, 202, 172))
    d.text((30, 40), "EVIDENCE · TENA BAR, WA", font=F(34, "t"), fill=INK, anchor="lm")
    rr = np.random.RandomState(4)
    for k, (x, y, a) in enumerate([(60, 120, -6), (300, 100, 4), (540, 126, -3)]):
        b = Image.new("RGBA", (230, 120), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        pts = [(0, 10), (60, 4), (120, 12), (200, 2), (228, 20), (222, 110), (150, 116), (90, 106), (10, 118)]
        bd.polygon(pts, fill=(112, 120, 88), outline=(70, 76, 52))
        bd.ellipse([90, 30, 140, 90], outline=(80, 88, 60), width=3); bd.text((24, 28), "20", font=F(26, "p"), fill=(78, 86, 58), anchor="mm")
        for _ in range(26):
            cx, cy, r = rr.randint(0, 230), rr.randint(0, 120), rr.randint(4, 16)
            bd.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(48, 40, 28, 220))
        for _ in range(8):
            cx, cy, r = rr.randint(0, 230), rr.choice([0, 120]), rr.randint(8, 20)
            bd.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(0, 0, 0, 0))
        b = b.rotate(a, expand=True, resample=Image.BICUBIC); im.alpha_composite(b, (x, y))
    for k, (lab, val) in enumerate([("RECOVERED", "$5,800"), ("BILLS", "290 × $20"), ("FOUND BY", "BOY, AGE 8")]):
        x = 40 + k*265
        d.text((x, 318), lab, font=F(24, "t"), fill=(120, 108, 92), anchor="lm"); d.text((x, 360), val, font=F(36, "t"), fill=INK, anchor="lm")
    d.rounded_rectangle([w-90, -2, w-60, 66], radius=14, outline=(160, 160, 165), width=6)
    d.text((w-4, h+2), "ILLUSTRATION", font=F(20, "t"), fill=(150, 140, 120), anchor="rb")
    return im
EVID = rotten_bills()
ST_SERIAL = R.make_stamp("SERIALS MATCH", 64, (70, 170, 90))
def flame(d, x, y, t, s=1.0):
    for k, (c, sc) in enumerate([((255, 120, 30, 230), 1.0), ((255, 200, 80, 240), 0.6)]):
        hh = (70 + 14*math.sin(t*17 + k)) * s * sc; ww = 34 * s * sc
        d.polygon([(x - ww, y), (x - ww*0.4, y - hh*0.6), (x + 3*math.sin(t*11), y - hh), (x + ww*0.5, y - hh*0.55), (x + ww, y)], fill=c)
    for j in (-1, 1): d.line([(x - 40*s, y + 6 + j*4), (x + 40*s, y + 6 - j*4)], fill=(90, 60, 40), width=int(10*s))
def chute(d, x, y, q):
    r = 70 * q
    if r > 4:
        d.pieslice([x - r, y - r*0.9, x + r, y + r*0.9], 180, 360, fill=(200, 200, 196, 230))
        for s_ in (-1, -0.4, 0.4, 1): d.line([(x + s_*r, y), (x, y + 80*q)], fill=(170, 170, 170, 200), width=2)
    d.ellipse([x - 9, y + 72*q - 2, x + 9, y + 72*q + 16], fill=(4, 4, 6)); d.rectangle([x - 8, y + 72*q + 14, x + 8, y + 72*q + 44], fill=(4, 4, 6))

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

# ---------- captions (real word timings) ----------
KEY = re.compile(r"\d|bomb|jumps|never|Never|Cooper|D\.B\.|FBI|unsolved|parachutes|Mexico|legend|match|away", re.I)
REDW = re.compile(r"bomb|jumps|never|Never|unsolved|away", re.I)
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
    d.text((362, 110), "·  CASE #2", font=F(30, "t"), fill=PAPER, anchor="lm")
def money_now(i, t):
    S = TL[i]["sents"] if i in TL else []
    if i < 3: return None
    if i == 3:
        a = S[0][1] + 0.9; return int(200000 * ease((t - a)/1.6)) if t > a else 0
    return 200000
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA")
    m = money_now(i, t)
    if i >= 7 and (i != 7 or t > TL[7]["sents"][1][1]):
        d.rounded_rectangle([660, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=GREEN, width=2)
        d.text((690, 110), "FOUND", font=F(28, "t"), fill=PAPER, anchor="lm"); d.text((1005, 110), "$5,800", font=F(38, "t"), fill=(140, 210, 140), anchor="rm")
    else:
        d.rounded_rectangle([660, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=RED if m else (90, 84, 74), width=2)
        d.text((690, 110), "RANSOM", font=F(28, "t"), fill=PAPER, anchor="lm")
        d.text((1005, 110), "$---" if m is None else f"${m:,}", font=F(38, "t"), fill=RED if m else GREY, anchor="rm")

def clip_anim(img, clip, t, t0, dur, cy, sc=1.0, ang=-2):
    if t < t0 or t > t0 + dur: return
    a = ease((t - t0)/0.35); b = ease((t0 + dur - t)/0.3)
    paste_rot(img, clip, W/2 + (1-a)*900 - (1-b)*900, cy, ang + 1.5*(1-a), sc)

def shake(t, amp): return (amp*math.sin(t*71)*math.cos(t*13), amp*math.cos(t*61)*math.sin(t*7+1))

# ---------- scenes ----------
def frame(i, t, f):
    S = TL[i]["sents"]; dur = DUR[i]
    img = R.BG.copy().convert("RGBA"); amp = 0
    def wt(word, k=None):   # start time of first word matching
        for w in TL[i]["words"]:
            if w and re.sub(r"\W", "", w[0]).lower() == word: return w[1]
        return 0
    if i == 0:
        img = SKY.copy(); clouds(img, t, 70)
        g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([620, 240, 1020, 640], fill=(220, 225, 240, 110)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
        ImageDraw.Draw(img, "RGBA").ellipse([760, 380, 880, 500], fill=(235, 235, 225, 230))
        px = 420 + 360 * (t / dur); paste_rot(img, plane_img(1.0), px, 600, -2, 1.0)
        rain(img, t, 0.7)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 300), "NOV 24, 1971  ·  PORTLAND, OR", t - 0.2, 22, F(44, "t"), AMBER, "mm")
        if t < S[1][1] + 0.3:
            RR.text_c(d, (W/2, 1120), "HE JUMPED.", F(150, "p"), RED, stroke=8)
            RR.text_c(d, (W/2, 1250), "THEY NEVER FOUND HIM.", F(54, "t"), PAPER, stroke=4)
        if t > S[1][1]:
            q = ease((t - S[1][1])/0.45); paste_rot(img, TICKET, W/2 + 700*(1-q), 1050, -3, 1.0)
    elif i == 1:
        q = ease((t - 0.05)/0.45)
        paste_rot(img, CARD_PAX, W/2 + 900*(1-q), 640, -2, 1.0)
        tb = wt("bourbon")
        if t > tb:
            qg = eob((t - tb)/0.35); paste_rot(img, GLASS, 880, 1040 + 200*(1-qg), 4, 1.0, min(1, qg))
        tn = wt("note")
        if t > tn - 0.2:
            qn = ease((t - tn + 0.2)/0.5)
            look = S[2][1]
            up = ease((t - look)/0.4) if t > look else 0
            unread = t > S[1][1] and t < look
            paste_rot(img, NOTE, W/2 - 60, 1130 + 500*(1-qn) - 230*up, -6 + 4*up + (1.5*math.sin(t*2) if unread else 0), 0.95 + 0.15*up)
            if unread:
                d = ImageDraw.Draw(img, "RGBA"); a = int(255*ease((t - S[1][1])/0.3))
                d.text((W/2, 1430), "UNREAD", font=F(40, "t"), fill=GREY + (a,), anchor="mm")
        hit = S[2][1] + (S[2][2] - S[2][1]) * 0.72
        if t > hit:
            R.stamp_slam(img, ST_BOMB, W/2 + 160, 800, t - hit, -12, 0.95); amp = 20*max(0, 1-(t-hit)/0.5)
            if t < hit + 0.15: img.alpha_composite(Image.new("RGBA", img.size, (255, 255, 255, int(140*(1-(t-hit)/0.15)))))
    elif i == 2:
        tw_, ts_, tb_ = wt("wires"), wt("red"), wt("battery")
        pr = {"wires": ease((t - tw_ + 0.1)/0.6), "sticks": ease((t - ts_ + 0.1)/0.3), "battery": ease((t - tb_ + 0.1)/0.3)}
        op = ease((t - 0.05)/0.5)
        paste_rot(img, briefcase(pr), W/2, 980 + 120*(1-op), 0, 0.98 + 0.04*op, min(1, op*1.5))
        d = ImageDraw.Draw(img, "RGBA")
        for k, (lab, at, col, tgt) in enumerate([("WIRES", tw_, WHITE, (400, 760)), ("RED STICKS", ts_, RED, (330, 1060)), ("BATTERY", tb_, AMBER, (760, 1080))]):
            if t < at: continue
            q = eob((t - at)/0.3); y = 380 + k*95
            RR.pill(d, W/2, y, lab, F(int(50*max(q, .05)), "t"), (0, 0, 0, 220), col)
    elif i == 3:
        d = ImageDraw.Draw(img, "RGBA")
        m = money_now(3, t) or 0
        RR.text_c(d, (W/2, 420), f"${m:,}", F(150, "p"), (140, 210, 140), stroke=8)
        RR.text_c(d, (W/2, 530), "IN $20 BILLS · 10,000 OF THEM", F(40, "t"), PAPER)
        n = int(round(10 * (m / 200000)))
        for k in range(n):
            x = 150 + (k % 5) * 195; y = 720 + (k // 5) * 150
            paste_rot(img, BUNDLE, x + ((k * 37) % 14 - 7), y, ((k * 53) % 9) - 4, 0.74)
        pa = S[0][2] - 1.2
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(4):
            q = eob((t - pa - k*0.18)/0.35)
            if q <= 0.02: continue
            x = 210 + k * 220; y = 1120
            d.pieslice([x - 80*q, y - 80*q, x + 80*q, y + 80*q], 180, 360, fill=(230, 230, 220))
            for j in range(1, 6): d.line([(x - 80*q + j*160*q/6, y - 40*q*math.sin(math.pi*j/6)), (x - 80*q + j*160*q/6, y)], fill=(190, 190, 184), width=2)
            for s_ in (-80, -30, 30, 80): d.line([(x + s_*q, y), (x, y + 110*q)], fill=(200, 200, 200), width=3)
            d.rounded_rectangle([x - 22*q, y + 100*q, x + 22*q, y + 150*q], radius=6, fill=(70, 74, 60))
        if t > pa: RR.text_c(d, (W/2, 1360), "+ 4 PARACHUTES", F(56, "p"), AMBER, stroke=6)
    elif i == 4:
        mp = map_base(img, (-122.6, 46.5, 380))
        d = ImageDraw.Draw(img, "RGBA")
        for lab, lo, la in [("WASHINGTON", -121.6, 47.0), ("OREGON", -121.5, 45.8), ("PACIFIC", -125.15, 46.7)]:
            d.text(mp(lo, la), lab, font=F(34, "t"), fill=(110, 104, 92), anchor="mm")
        pdx, sea = mp(-122.68, 45.52), mp(-122.33, 47.45)
        p = ease((t - 0.1)/1.6)
        cur = (pdx[0] + (sea[0]-pdx[0])*p, pdx[1] + (sea[1]-pdx[1])*p)
        d.line([pdx, cur], fill=AMBER, width=6)
        if p < 0.98:
            d.polygon([(cur[0], cur[1]-24), (cur[0]-14, cur[1]+12), (cur[0]+14, cur[1]+12)], fill=AMBER)
        RR.text_c(d, ((pdx[0]+sea[0])/2 + 120, (pdx[1]+sea[1])/2), "FLIGHT 305", F(30, "t"), AMBER, stroke=4)
        S1 = S[1][1]
        if t > S[0][1] + 1.6:
            q = ease((t - S[0][1] - 1.6)/1.2)
            for k in range(36):
                ang = k * 10 * math.pi/180; r = 40 + 80*q
                d.ellipse([sea[0] + r*math.cos(ang) - 6, sea[1] + r*math.sin(ang) - 6, sea[0] + r*math.cos(ang) + 6, sea[1] + r*math.sin(ang) + 6], fill=(230, 230, 230, int(255*(1-q*0.6))))
            RR.pill(d, W/2, 340, "36 PASSENGERS RELEASED", F(44, "t"), (0, 0, 0, 200), PAPER)
        pin(d, pdx, "PORTLAND"); pin(d, sea, "SEATTLE")
        if t > S1:
            q = ease((t - S1)/1.2)
            end = (sea[0] + 170*q, sea[1] + (1290 - sea[1])*q)
            d.line([sea, end], fill=RED, width=8)
            if q > 0.05: d.polygon([(end[0]-22, end[1]-26), (end[0]+22, end[1]-26), (end[0], end[1]+10)], fill=RED)
            RR.text_c(d, (W/2, 1420), "NEW ORDERS: FLY TO MEXICO", F(56, "p"), RED, stroke=6)
    elif i == 5:
        img = SKY.copy()
        g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([-200, 500, 700, 1400], fill=(200, 210, 235, 120)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
        ImageDraw.Draw(img, "RGBA").ellipse([120, 860, 400, 1140], fill=(232, 232, 222, 235))
        clouds(img, t, 90)
        jump = S[1][1] + (S[1][2] - S[1][1]) * 0.85
        st = ease((t - S[1][1])/1.0)
        sc = 1.0; cx = 700 - 8*t; cy = 700
        pl = plane_img(sc, st)
        paste_rot(img, pl, cx, cy, -3, 1.0)
        sx, sy = cx - 450*sc + 70*sc, cy - 150*sc + 200*sc
        if t > jump:
            q = t - jump; d = ImageDraw.Draw(img, "RGBA")
            fx = sx - 30*q - 20*q*q; fy = sy + 420*q*q if q < 0.9 else sy + 420*0.81 + 120*(q - 0.9)
            oq = ease((q - 0.9)/0.5)
            if oq <= 0:
                d.ellipse([fx-11, fy-28, fx+11, fy-6], fill=(4, 4, 6)); d.rectangle([fx-9, fy-6, fx+9, fy+26], fill=(4, 4, 6))
            else:
                chute(d, fx, fy - 80, oq)
        g2 = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g2).rectangle([0, 1450, W, H], fill=(8, 10, 14, 255))
        img.alpha_composite(g2.filter(ImageFilter.GaussianBlur(60)))
        rain(img, t, 1.0)
        lightning(img, t, jump)
        if t > jump: amp = 14*max(0, 1 - (t - jump)/0.6)
    elif i == 6:
        q = ease((t - 0.02)/0.4)
        paste_rot(img, BULLETIN, W/2 + 1000*(1-q), 900, -2 + 3*(1-q), 0.8)
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([260, 250, 820, 320], radius=34, fill=(0, 0, 0, int(200*q)), outline=RED + (int(255*q),), width=3)
        d.text((W/2, 285), "REAL FBI BULLETIN  ·  1971", font=F(30, "t"), fill=PAPER + (int(255*q),), anchor="mm")
    elif i == 7:
        mp = map_base(img, (-122.75, 45.75, 1700))
        d = ImageDraw.Draw(img, "RGBA")
        tena = mp(-122.77, 45.73)
        d.text(mp(-122.95, 45.93), "COLUMBIA RIVER", font=F(32, "t"), fill=(110, 150, 190), anchor="mm")
        pin(d, mp(-122.67, 45.63), "VANCOUVER, WA", True, GREY)
        fl = 0.5 + 0.5*math.sin(t*14)*math.sin(t*5)
        g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([tena[0]-110, tena[1]-110, tena[0]+110, tena[1]+110], fill=(255, 150, 60, int(90 + 60*fl)))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(34)))
        d = ImageDraw.Draw(img, "RGBA")
        tc = wt("campfire")
        if t > tc - 0.2: flame(d, tena[0], tena[1] + 10, t, min(1, ease((t - tc + 0.2)/0.4)) + 0.001)
        if t > 0.6: pin(d, (tena[0], tena[1] + 40), "TENA BAR", False)
        typed(d, (W/2, 340), "FEB 10, 1980", t - 0.2, 16, F(60, "t"), AMBER, "mm")
        if t > S[1][1]:
            q = ease((t - S[1][1])/0.45)
            paste_rot(img, EVID, W/2, 1080 + 900*(1-q), -2, 1.0)
        if t > S[2][1]:
            q = eob((t - S[2][1])/0.4); d = ImageDraw.Draw(img, "RGBA")
            R.stamp_slam(img, ST_SERIAL, W/2 + 180, 1020, t - S[2][1], -8, 0.9)
    elif i == 8:
        g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([140, 700, 940, 1500], fill=(255, 200, 120, 40)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
        for k, (im_, x, y, a, sc) in enumerate([(BULLETIN, 250, 1080, 8, 0.5), (SKETCH, 800, 930, -6, 0.58), (TICKET, 450, 1120, -4, 0.92)]):
            q = ease((t - 0.05 - k*0.15)/0.45)
            paste_rot(img, im_, x + (900 if k != 1 else -900)*(1-q), y, a, sc)
        tc = wt("called")
        if t > tc:   # circle the name on the ticket
            qc = ease((t - tc)/0.5); d = ImageDraw.Draw(img, "RGBA")
            d.arc([220, 1130, 640, 1215], -90, -90 + 360*qc, fill=RED, width=6)
        tn = wt("called")
        if t > tn - 0.2:
            q = ease((t - tn + 0.2)/0.4); d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([140, 230, 940, 600], radius=20, fill=(10, 10, 12, int(225*q)), outline=(90, 84, 74, int(255*q)), width=3)
            d.text((W/2, 272), "NAME ON THE TICKET", font=F(30, "t"), fill=GREY + (int(255*q),), anchor="mm")
            typed(d, (W/2, 445), "DAN COOPER", t - tn, 14, F(96, "t"), PAPER, "mm")
            tr = wt("reporter")
            if t > tr + 0.4:
                qs = ease((t - tr - 0.4)/0.35)
                fN = F(96, "t"); x0 = W/2 - d.textlength("DAN COOPER", font=fN)/2; dw = d.textlength("DAN", font=fN)
                d.line([(x0 - 10, 449), (x0 - 10 + (dw + 20)*qs, 449)], fill=RED, width=10)
                if t > tr + 0.9:
                    qd = eob((t - tr - 0.9)/0.3); d.text((x0 + dw/2, 362), "D.B.", font=F(max(8, int(72*qd)), "p"), fill=RED, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
                d = ImageDraw.Draw(img, "RGBA")
                if t > tr + 1.3:
                    a = int(255*ease((t - tr - 1.3)/0.3)); d.text((W/2, 550), "A REPORTER'S MISTAKE", font=F(34, "t"), fill=AMBER + (a,), anchor="mm")
    elif i == 9:
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([170, 380, 910, 980], radius=16, fill=(196, 160, 100), outline=(120, 96, 60), width=4)
        d.rectangle([170, 340, 470, 400], fill=(196, 160, 100))
        RR.text_c(d, (W/2, 560), "FBI CASE FILE", F(54, "t"), INK); RR.text_c(d, (W/2, 660), "NORJAK", F(120, "p"), INK)
        if t > S[0][1] + 0.9: R.stamp_slam(img, R.make_stamp("SUSPENDED 2016", 90), W/2, 840, t - S[0][1] - 0.9, -8, 0.85)
        clip_anim(img, CLIP_NPR, t, S[0][1] + 0.3, dur - S[0][1] - 0.2, 1300, sc=0.82)
    elif i == 10:
        img = SKY.copy()
        d = ImageDraw.Draw(img, "RGBA")
        rr = np.random.RandomState(5)
        for k in range(26):
            x = rr.randint(-60, W + 60); h = rr.randint(500, 900); base = 1500 + rr.randint(-40, 80)
            d.polygon([(x, base - h), (x - 110, base), (x + 110, base)], fill=(6, 10, 8))
        d.rectangle([0, 1480, W, H], fill=(5, 8, 6))
        q = ease((t - 0.02)/0.6)
        sk = SKETCH.copy(); al = sk.getchannel("A").point(lambda v: int(v * 0.9 * q)); sk.putalpha(al)
        paste_rot(img, sk, W/2, 900, 0, 0.82)
        rain(img, t, 0.8)
        if t > S[1][1]: R.stamp_slam(img, ST_UNSOLVED, W/2, 1260, t - S[1][1], -8, 0.8)
        if t > S[1][1] + 0.8:
            q2 = eob((t - S[1][1] - 0.8)/0.4); bob = 8*math.sin(t*6); d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([150, 250 + bob, 930, 350 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
            d.text((W/2 - 20, 300 + bob), "DID HE SURVIVE? COMMENT", font=F(int(46*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
            if q2 > 0.5: d.polygon([(880, 288 + bob), (912, 288 + bob), (896, 314 + bob)], fill=(0, 0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        d.text((W/2, 1850), "Sources: FBI, NPR, HistoryLink, History.com · Illustrations", font=F(24, "m"), fill=(150, 150, 150), anchor="mm")
    img = img.convert("RGB")
    if amp > 0.5:
        sx, sy = shake(t, amp); img = img.transform(img.size, Image.AFFINE, (1, 0, sx, 0, 1, sy), Image.BICUBIC)
    z = 1.0 + 0.05*ease(t/dur)
    if i != ORDER[0]: z += 0.06 * (1 - ease(t/0.25))   # punch-in on every cut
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

def _paper(im, sy=0.62):
    w, h = im.size; return im.transform((w, int(h*sy)), Image.AFFINE, (1, -0.18, 0.09*h, 0, 1/sy, 0), Image.BICUBIC)
DBC_PAPERS = [
    (_paper(TICKET.resize((440, 204))), 300, 1760, 10),
    (_paper(BULLETIN.resize((360, int(BULLETIN.height*360/BULLETIN.width)))), 760, 1600, -8),
    (_paper(SKETCH.resize((300, int(SKETCH.height*300/SKETCH.width)))), 560, 1760, 4),
]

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
