import json, math, os, re, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os
BASE = os.environ.get("REEL_DIR", os.getcwd())  # working folder: timeline.json, words.json, voice_clean.wav, docs/, scenes/
W, H, FPS = 1080, 1920, 30
_J = json.load(open(BASE + "/timeline.json"))
TL = {int(k): v for k, v in _J["scenes"].items()}
ORDER = _J["order"]
DUR = {k: v["dur"] for k, v in TL.items()}
NF = {k: v["nf"] for k, v in TL.items()}

PAPER, INK, RED, AMBER, WHITE, GREY = (232, 222, 198), (34, 30, 26), (205, 22, 44), (255, 190, 60), (255, 255, 255), (150, 150, 150)
FT = "/usr/share/texmf/fonts/opentype/public/lm/lmmonolt10-bold.otf"
FP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FPM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
_fc = {}
def F(size, kind="p"):
    size = max(2, int(size)); k = (size, kind)
    if k not in _fc: _fc[k] = ImageFont.truetype({"p": FP, "t": FT, "m": FPM}[kind], size)
    return _fc[k]
def ease(t): t = max(0., min(1., t)); return t*t*(3-2*t)
def eob(t):
    t = max(0., min(1., t)); c = 1.70158; return 1 + (c+1)*(t-1)**3 + c*(t-1)**2
def sent(i, k): return TL[i]["sents"][k]  # (cap, start, end)

# ---------------- background ----------------
rng = np.random.RandomState(3)
yy, xx = np.mgrid[0:H, 0:W]
base = np.zeros((H, W, 3), np.float32) + np.array([14, 13, 15], np.float32)
blot = Image.fromarray((rng.rand(H//16, W//16)*255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))
base += (np.asarray(blot, np.float32)[..., None]/255 - 0.5)*np.array([14, 10, 6])
r = np.sqrt(((xx-W/2)/(W*0.6))**2 + ((yy-H*0.45)/(H*0.55))**2)
VIG = np.clip(1.0 - 0.8*np.clip(r-0.35, 0, 1)**1.3, 0.15, 1)[..., None].astype(np.float32)
BG = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
GRAIN = [rng.normal(0, 7, (H, W, 1)).astype(np.float32) for _ in range(6)]
def finish(img, f, flicker=True):
    a = np.asarray(img, np.float32)*VIG
    if flicker: a *= 0.97 + 0.03*math.sin(f*0.9)*math.sin(f*0.37)
    a += GRAIN[f % 6]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def paste_rot(img, src, cx, cy, angle=0, scale=1.0, alpha=1.0):
    s = src
    if scale != 1.0: s = s.resize((max(1, int(s.width*scale)), max(1, int(s.height*scale))), Image.BICUBIC)
    if angle: s = s.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        s = s.copy(); a = s.getchannel("A").point(lambda v: int(v*alpha)); s.putalpha(a)
    img.paste(s, (int(cx - s.width/2), int(cy - s.height/2)), s)

# ---------------- assets ----------------
def make_capsule(L=520, D=200):
    im = Image.new("RGBA", (L+20, D+20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 10+L, 10+D], radius=D//2, fill=(245, 245, 240))
    d.rounded_rectangle([10, 10, 10+L//2+D//4, 10+D], radius=D//2, fill=(196, 28, 40))
    d.rectangle([10+L//2-6, 10, 10+L//2+D//4, 10+D], fill=(196, 28, 40))
    d.line([(10+L//2+D//4, 14), (10+L//2+D//4, 6+D)], fill=(150, 20, 30), width=5)
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
    hd.rounded_rectangle([40, 30, L-30, 30+D//5], radius=D//10, fill=(255, 255, 255, 140))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(6)))
    return im
CAPSULE = make_capsule()

def make_bottle(w=420, h=640, open_cap=False):
    im = Image.new("RGBA", (w+40, h+200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0 = 20, 170
    d.rounded_rectangle([x0, y0, x0+w, y0+h], radius=50, fill=(238, 238, 234), outline=(190, 190, 185), width=4)
    d.rectangle([x0+70, y0-40, x0+w-70, y0+10], fill=(225, 225, 220))
    d.rectangle([x0+28, y0+150, x0+w-28, y0+h-110], fill=(196, 28, 40))
    d.rectangle([x0+40, y0+175, x0+w-40, y0+h-135], fill=(248, 244, 232))
    cx = x0+w/2
    d.text((cx, y0+225), "EXTRA-STRENGTH", font=F(42, "t"), fill=(196, 28, 40), anchor="mm")
    d.text((cx, y0+285), "PAIN RELIEVER", font=F(34, "t"), fill=INK, anchor="mm")
    d.line([(x0+70, y0+325), (x0+w-70, y0+325)], fill=INK, width=2)
    d.text((cx, y0+365), "50 CAPSULES", font=F(32, "t"), fill=INK, anchor="mm")
    d.text((cx, y0+h-160), "LOT MC2880", font=F(26, "t"), fill=(110, 100, 90), anchor="mm")
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).rounded_rectangle([x0+30, y0+20, x0+70, y0+h-30], radius=20, fill=(255, 255, 255, 90))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(8)))
    return im
BOTTLE = make_bottle()
def make_cap():
    im = Image.new("RGBA", (360, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 350, 130], radius=18, fill=(250, 250, 248), outline=(190, 190, 185), width=4)
    for x in range(30, 340, 18): d.line([(x, 20), (x, 120)], fill=(215, 215, 210), width=4)
    return im
CAP = make_cap()

def silhouette(w, h, col=(70, 66, 62)):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([w*0.3, h*0.12, w*0.7, h*0.56], fill=col)
    d.rounded_rectangle([w*0.1, h*0.58, w*0.9, h*1.25], radius=int(w*0.3), fill=col)
    return im

def make_card(title, fields, w=760, h=470, photo="?"):
    im = Image.new("RGBA", (w+30, h+30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([18, 22, w+14, h+18], fill=(0, 0, 0, 160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, w+8, h+8], fill=PAPER)
    d.rectangle([8, 8, w+8, 78], fill=(214, 202, 172))
    d.text((32, 43), title, font=F(40, "t"), fill=INK, anchor="lm")
    px, py, pw, ph = 30, 100, 220, 280
    d.rectangle([px, py, px+pw, py+ph], fill=(205, 196, 176), outline=(150, 140, 120), width=3)
    im.paste(silhouette(pw-20, ph-20), (px+10, py+10), silhouette(pw-20, ph-20))
    if photo == "?":
        d.text((px+pw/2, py+ph*0.36), "?", font=F(110, "p"), fill=(232, 222, 198), anchor="mm")
    y = 112
    for k, v in fields:
        d.text((280, y), k, font=F(26, "t"), fill=(120, 108, 92), anchor="lm")
        d.text((280, y+36), v, font=F(36, "t"), fill=INK, anchor="lm"); y += 92
    # paper clip
    d.rounded_rectangle([w-90, -2, w-60, 70], radius=14, outline=(160, 160, 165), width=6)
    noise = Image.fromarray((np.random.RandomState(len(title)).rand(h+30, w+30)*40).astype(np.uint8))
    tex = Image.merge("RGBA", [noise, noise, noise, noise.point(lambda v: v//3)])
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rectangle([8, 8, w+8, h+8], fill=255)
    texm = Image.new("RGBA", im.size, (0, 0, 0, 0)); texm.paste(tex, (0, 0), mask)
    im.alpha_composite(texm)
    return im

def make_stamp(text, size=110, col=RED):
    f = F(size, "p"); tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    b = tmp.textbbox((0, 0), text, font=f); tw, th = b[2]-b[0], b[3]-b[1]
    im = Image.new("RGBA", (tw+90, th+90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 12, tw+78, th+78], radius=18, outline=col+(235,), width=12)
    d.text(((tw+90)/2, (th+90)/2), text, font=f, fill=col+(235,), anchor="mm")
    rs = np.random.RandomState(len(text)); a = np.asarray(im).copy()
    holes = rs.rand(*a.shape[:2]) < 0.10; a[..., 3][holes] = (a[..., 3][holes]*0.3).astype(np.uint8)
    return Image.fromarray(a)
ST_DEAD = make_stamp("DECEASED")
ST_UNSOLVED = make_stamp("UNSOLVED", 130)

CARD1 = make_card("VICTIM #1", [("AGE", "12"), ("HOME", "ELK GROVE VILLAGE"), ("DATE", "SEPT 29, 1982")])
CARD2 = make_card("VICTIM #2", [("AGE", "27"), ("HOME", "ARLINGTON HEIGHTS"), ("JOB", "POSTAL WORKER")])
CARD3 = make_card("VICTIM #3", [("AGE", "25"), ("RELATION", "BROTHER")], w=520, h=380)
CARD4 = make_card("VICTIM #4", [("AGE", "20"), ("RELATION", "SISTER-IN-LAW")], w=520, h=380)
CARDS = make_card("PRIME SUSPECT", [("CONVICTED", "EXTORTION"), ("PRISON", "12+ YEARS"), ("MURDER CHARGES", "NONE")], w=800, h=480)

# ---------------- map ----------------
MC = (-87.86, 41.94); MS = 1500; KX = math.cos(math.radians(42))
def mp(lon, lat): return (W/2 + (lon-MC[0])*MS*KX, 820 - (lat-MC[1])*MS)
SHORE = [(-87.68, 42.25), (-87.67, 42.06), (-87.655, 42.0), (-87.625, 41.94), (-87.61, 41.89), (-87.58, 41.80), (-87.53, 41.72), (-87.52, 41.6)]
LAKE = SHORE + [(-87.0, 41.6), (-87.0, 42.25)]
PINS = [("ELK GROVE VILLAGE", -87.97, 42.00, 1), ("ARLINGTON HEIGHTS", -87.98, 42.088, 3), ("ELMHURST", -87.94, 41.90, 1),
        ("WINFIELD", -88.16, 41.86, 1), ("CHICAGO", -87.64, 41.91, 1)]
def draw_map(img, t_pins, t_string, hub_q):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    d.rectangle([60, 420, W-60, 1230], fill=(30, 28, 26, 255))
    for x in range(60, W-60, 60): d.line([(x, 420), (x, 1230)], fill=(40, 38, 35), width=1)
    for y in range(420, 1230, 60): d.line([(60, y), (W-60, y)], fill=(40, 38, 35), width=1)
    lake = [mp(*p) for p in LAKE]; d.polygon(lake, fill=(22, 38, 58, 255))
    d.line([mp(*p) for p in SHORE], fill=(70, 100, 130), width=4)
    d.text(mp(-87.50, 41.99), "LAKE\nMICHIGAN", font=F(30, "t"), fill=(90, 120, 150), anchor="mm", align="center")
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rectangle([60, 420, W-60, 1230], fill=255)
    img.paste(lay, (0, 0), m)
    d = ImageDraw.Draw(img, "RGBA"); d.rectangle([60, 420, W-60, 1230], outline=(90, 84, 74), width=3)
    hub = (W/2+40, 1060)
    pts = []
    for k, (name, lon, lat, n) in enumerate(PINS):
        q = eob((t_pins - k*0.45)/0.35)
        if t_pins - k*0.45 < 0: continue
        x, y = mp(lon, lat); pts.append((x, y))
        yy_ = y - 40*(1-min(1, q))
        if t_string > 0:
            p = ease((t_string - k*0.12)/0.5)
            if p > 0: d.line([(x, y), (x+(hub[0]-x)*p, y+(hub[1]-y)*p)], fill=RED+(230,), width=5)
        d.ellipse([x-16, yy_-16, x+16, yy_+16], fill=RED, outline=(255, 230, 230), width=4)
        tx = x + 28 if x < W*0.7 else x - 28
        d.text((tx, yy_), f"{name}" + (f"  ×{n}" if n > 1 else ""), font=F(30, "t"), fill=PAPER, anchor="lm" if x < W*0.7 else "rm", stroke_width=4, stroke_fill=(0, 0, 0))
    if hub_q > 0.02:
        paste_rot(img, BOTTLE, hub[0], hub[1]-20, 0, 0.32*hub_q)

# ---------------- ECG ----------------
def ecg(img, box, t, flat_at, col=(80, 255, 140)):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(img, "RGBA")
    d.rectangle(box, fill=(8, 18, 12, 255), outline=(40, 70, 50), width=3)
    for x in range(int(x0), int(x1), 40): d.line([(x, y0), (x, y1)], fill=(16, 40, 24), width=1)
    for y in range(int(y0), int(y1), 40): d.line([(x0, y), (x1, y)], fill=(16, 40, 24), width=1)
    mid = (y0+y1)/2; amp = (y1-y0)*0.38; pts = []
    span = 2.6; n = 260
    for k in range(n):
        tt = t - span + span*k/n
        if tt > flat_at: v = 0
        else:
            ph = (tt*1.25) % 1.0
            v = 0
            if 0.10 < ph < 0.14: v = -0.15
            elif 0.14 < ph < 0.17: v = 1.0*((ph-0.14)/0.03)
            elif 0.17 < ph < 0.20: v = 1.0 - 1.6*((ph-0.17)/0.03)
            elif 0.20 < ph < 0.23: v = -0.6 + 0.6*((ph-0.20)/0.03)
            elif 0.35 < ph < 0.45: v = 0.25*math.sin((ph-0.35)/0.1*math.pi)
        pts.append((x0 + (x1-x0)*k/n, mid - v*amp))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    c = RED if t > flat_at else col
    ld.line(pts, fill=c+(255,), width=10); lay = lay.filter(ImageFilter.GaussianBlur(8))
    img.paste(lay, (0, 0), lay); d = ImageDraw.Draw(img, "RGBA"); d.line(pts, fill=c+(255,), width=4)
    bpm = "--" if t > flat_at else str(72 + int(6*math.sin(t*3)))
    d.text((x1-20, y0+30), f"HR {bpm}", font=F(36, "t"), fill=c, anchor="rm")

# ---------------- text helpers ----------------
def typed(d, xy, s, t, cps=22, font=None, fill=PAPER, anchor="la", cursor=True):
    n = max(0, min(len(s), int(t*cps)))
    if t < 0: return
    txt = s[:n] + ("_" if cursor and n < len(s) and int(t*4) % 2 == 0 else "")
    d.text(xy, txt, font=font or F(40, "t"), fill=fill, anchor=anchor, stroke_width=3, stroke_fill=(0, 0, 0))

KEY = re.compile(r"\d|seven|killed|gone|cyanide|dying|heart|Tylenol|Neither|million|murders|never|Never|killer|prison|seal|same|strangers|single", re.I)
def groups(i):
    gs, cur = [], []
    for w in TL[i]["words"]:
        if w is None:
            if cur: gs.append(cur); cur = []
            continue
        cur.append(tuple(w))
        if len(cur) >= 3 or re.search(r"[.,?!]$", w[0]): gs.append(cur); cur = []
    if cur: gs.append(cur)
    return gs
GROUPS = {i: groups(i) for i in TL}
def caption(img, i, t, y=1560):
    d = ImageDraw.Draw(img, "RGBA"); g = None
    for gg in GROUPS[i]:
        if gg[0][1] - 0.05 <= t <= gg[-1][2] + 0.3: g = gg
    if g is None: return
    f = F(88); sp = d.textlength(" ", font=f)*1.9
    tw = sum(d.textlength(w, font=f) for w, _, _ in g) + sp*(len(g)-1)
    if tw > 1000:
        f = F(88*1000/tw); sp = d.textlength(" ", font=f)*1.9; tw = sum(d.textlength(w, font=f) for w, _, _ in g) + sp*(len(g)-1)
    x = W/2 - tw/2
    for w, a, b in g:
        on = t >= a - 0.03
        col = (AMBER if not re.search(r"gone|killed|cyanide|Neither|murders|killer|dying|Never|never", w, re.I) else RED) if KEY.search(w) else WHITE
        if not on: col = (255, 255, 255, 90)
        wl = d.textlength(w, font=f)
        sc = 1 + 0.1*max(0, 1-(t-a)/0.14) if on and t-a < 0.14 else 1
        d.text((x+wl/2, y), w, font=F(f.size*sc), fill=col, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
        x += wl + sp

def dead_count(i, t):
    S = TL[i]["sents"]
    if i == 0: return 0
    if i == 1: return 1 if t > S[3][1] else 0
    if i == 2: return 2 if t > S[1][1] + 0.6 else 1
    if i == 3: return 2
    if i == 4: return 2 + (t > 0.25) + (t > 0.85)
    if i == 5:
        a0, b0 = S[0][1], S[0][2]; rate = (b0-a0)/(5*0.45+0.4)
        n = 4
        for k in (2, 3, 4):
            if t > a0 + k*0.45*rate + 0.1: n += 1
        return n
    return 7
def bump_time(i, t):
    # seconds since the counter last changed (for a pulse)
    c = dead_count(i, t); k = t
    while k > 0 and dead_count(i, k) == c: k -= 1/30
    return t - k if k > 0 else 9
def counter(img, i, t):
    n = dead_count(i, t)
    if i == 0 and t < 0.01: n = 0
    d = ImageDraw.Draw(img, "RGBA")
    pt = bump_time(i, t); sc = 1 + 0.35*max(0, 1 - pt/0.3)
    d.rounded_rectangle([700, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=RED if n else (90, 84, 74), width=2)
    d.text((760, 110), "VICTIMS", font=F(28, "t"), fill=PAPER, anchor="lm")
    d.text((985, 110), f"{n}/7", font=F(40*sc, "t"), fill=RED if n else GREY, anchor="rm")

def cam_push(img, i, t):
    z = 1.0 + 0.05*ease(t/DUR[i])
    cw, ch = W/z, H/z; x0 = (W-cw)/2 + 6*math.sin(t*0.4); y0 = (H-ch)/2 + 6*math.cos(t*0.33)
    return img.transform((W, H), Image.EXTENT, (x0, y0, x0+cw, y0+ch), Image.BICUBIC)

def chip(img):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([50, 80, 590, 140], radius=30, fill=(0, 0, 0, 170), outline=(90, 84, 74), width=2)
    d.ellipse([72, 99, 94, 121], fill=RED)
    d.text((110, 110), "IMPACTING YOU", font=F(30, "p"), fill=AMBER, anchor="lm")
    d.text((362, 110), "\u00b7  CASE #1", font=F(30, "t"), fill=PAPER, anchor="lm")

def stamp_slam(img, st, cx, cy, t, angle=-12, scale=1.0):
    if t < 0: return
    q = min(1, t/0.12); sc = scale*(1.8 - 0.8*q); a = min(1, t/0.08)
    paste_rot(img, st, cx, cy, angle, sc, a)


FSERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
def make_clipping(outlet, date, headline, w=860):
    fh = ImageFont.truetype(FSERIF, 54)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    words = headline.split(); lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if tmp.textlength(t, font=fh) > w - 110 and cur: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur)
    h = 150 + 70*len(lines)
    im = Image.new("RGBA", (w+40, h+40), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([26, 30, w+16, h+20], fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    rs = np.random.RandomState(len(headline))
    top = [(20 + x, 20 + rs.randint(0, 9)) for x in range(0, w+1, 22)]
    bot = [(20 + x, 20 + h - rs.randint(0, 9)) for x in range(w, -1, -22)]
    d = ImageDraw.Draw(im); d.polygon(top + bot, fill=(241, 236, 222))
    d.text((60, 62), "AS REPORTED BY", font=F(24, "t"), fill=(130, 120, 105), anchor="lm")
    d.text((60, 100), f"{outlet}  \u00b7  {date}", font=F(32, "p"), fill=(40, 36, 32), anchor="lm")
    d.line([(60, 130), (w - 20, 130)], fill=(60, 55, 50), width=3)
    y = 175
    for k, ln in enumerate(lines):
        q = ("\u201c" if k == 0 else "") + ln + ("\u201d" if k == len(lines)-1 else "")
        d.text((60, y), q, font=fh, fill=(20, 18, 16), anchor="lm"); y += 70
    return im
CLIP_UPI = make_clipping("UPI", "OCT 9, 1982", "Somewhere out there we have a madman")
CLIP_TRIB = make_clipping("CHICAGO TRIBUNE", "OCT 4, 1982", "Drive begins for drug bottle seals")
def clip_anim(img, clip, t, t0, dur, cy=1290, ang=-2, sc=1.0):
    if t < t0 or t > t0 + dur: return
    a = ease((t - t0)/0.35); b = ease((t0 + dur - t)/0.3)
    x = W/2 + (1 - a)*900 - (1 - b)*900
    paste_rot(img, clip, x, cy, ang + 1.5*(1 - a), sc)
_L = Image.open(BASE + "/docs/jj_letter.jpg").convert("RGB")
_L = _L.resize((860, int(_L.height*860/_L.width)), Image.LANCZOS)
LETTER = Image.new("RGBA", (_L.width + 40, _L.height + 40), (0, 0, 0, 0))
_sh = Image.new("RGBA", LETTER.size, (0, 0, 0, 0)); ImageDraw.Draw(_sh).rectangle([24, 28, _L.width + 16, _L.height + 18], fill=(0, 0, 0, 170))
LETTER.alpha_composite(_sh.filter(ImageFilter.GaussianBlur(12))); LETTER.paste(_L, (16, 16))
HL_Y = (int(1600*860/1800) + 16, int(1690*860/1800) + 16)   # the "stop the killing ... $1,000,000" lines

# ---------------- scenes ----------------
def shake(t, amp): return (amp*math.sin(t*71)*math.cos(t*13), amp*math.cos(t*61)*math.sin(t*7+1))

LOOP0 = None
def frame(i, t, f):
    img = BG.copy().convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    S = TL[i]["sents"]
    if i == 0:
        # spotlight + falling capsule + 7 figures
        spot = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(spot).ellipse([W/2-420, 420, W/2+420, 1180], fill=(255, 235, 200, 40))
        spot = spot.filter(ImageFilter.GaussianBlur(80)); img.alpha_composite(spot)
        y = 330 + (760-330)*ease(t/2.2); ang = 35 - 50*ease(t/2.2) + 4*math.sin(t*1.3)
        paste_rot(img, CAPSULE, W/2, y, ang, 1.0 + 0.04*math.sin(t))
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 300), "CHICAGO · 1982", t-0.3, 14, F(64, "t"), PAPER, "mm")
        a, b = S[0][1], S[0][2]
        for k in range(7):
            q = eob((t - (a + (b-a)*0.55) - k*0.09)/0.25)
            if q <= 0.02: continue
            x = W/2 + (k-3)*120; yy_ = 1150
            sil = silhouette(90, 120, RED if t > S[1][1] else (200, 190, 170))
            paste_rot(img, sil, x, yy_, 0, q)
        d = ImageDraw.Draw(img, "RGBA")
        if t < S[0][1] + (S[0][2]-S[0][1])*0.55:
            d.text((W/2, 1180), "7 DEAD.", font=F(150, "p"), fill=RED, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
            d.text((W/2, 1300), "NO ONE EVER CHARGED.", font=F(54, "t"), fill=PAPER, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
        if t > S[1][1]:
            d = ImageDraw.Draw(img, "RGBA")
            q = ease((t-S[1][1])/0.4)
            d.text((W/2, 1290), "NEVER MET ANY OF THEM", font=F(40, "t"), fill=(255, 255, 255, int(255*q)), anchor="mm")
    elif i == 1:
        q = ease(t/0.5); ang = -4 + 2*math.sin(t*0.5)
        paste_rot(img, CARD1, W/2 - 600*(1-q), 760, ang)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 390), "WEDNESDAY, 6:30 A.M.", t-0.2, 18, F(48, "t"), AMBER, "mm")
        # capsule small falls into frame when "takes one ... Tylenol"
        a = S[1][1]
        if t > a:
            p = ease((t-a)/1.2); paste_rot(img, CAPSULE, 820, 1080 + 40*math.sin(t), 20, 0.35*p)
        gone = S[3][1]
        ecg(img, (170, 1120, 910, 1330), t, gone + 0.1)
        if t > gone: stamp_slam(img, ST_DEAD, W/2+90, 780, t-gone)
        if gone < t < gone+0.15: img.alpha_composite(Image.new("RGBA", img.size, (255, 255, 255, int(150*(1-(t-gone)/0.15)))))
    elif i == 2:
        q = ease(t/0.5)
        paste_rot(img, CARD2, W/2 + 600*(1-q), 640, 3)
        flat = S[1][1] + 0.6
        ecg(img, (120, 1000, 960, 1300), t, flat)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 1380), "CAUSE OF DEATH: HEART ATTACK?", t - S[1][1], 26, F(42, "t"), AMBER, "mm")
    elif i == 3:
        a1 = S[0][1]
        q3 = ease((t-a1-0.3)/0.5); q4 = ease((t-a1-0.7)/0.5)
        if q3 > 0: paste_rot(img, CARD3, 300 - 500*(1-q3), 500, -5, 0.78)
        if q4 > 0: paste_rot(img, CARD4, 780 + 500*(1-q4), 520, 5, 0.78)
        reach = S[2][1]
        push = 0.85 + 0.15*ease(t/DUR[i])
        lift = ease((t-reach-0.3)/0.8)
        paste_rot(img, BOTTLE, W/2, 1100, 0, 0.95*push)
        paste_rot(img, CAP, W/2 + 160*lift, 1100 - 395*0.95*push - 120*lift, -25*lift, 0.95*push)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 800), "SAME BOTTLE.", t-reach, 16, F(56, "t"), RED, "mm")
    elif i == 4:
        paste_rot(img, CARD3, 300, 760, -5, 0.8); paste_rot(img, CARD4, 780, 780, 5, 0.8)
        stamp_slam(img, ST_DEAD, 300, 780, t-0.25, -14, 0.62)
        stamp_slam(img, ST_DEAD, 780, 800, t-0.85, -8, 0.62)
        ecg(img, (170, 1110, 910, 1300), t+10, 0)
    elif i == 5:
        a0, b0 = S[0][1], S[0][2]
        tp = (t - a0)*(5*0.45+0.4)/max(0.5, (b0-a0)) if t > a0 else -1
        draw_map(img, tp, t - S[2][1], ease((t - S[2][1])/0.5))
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 340), "7 DEAD IN 3 DAYS", t-0.2, 16, F(60, "t"), RED, "mm")
        if t > S[2][1]:
            typed(d, (W/2, 1320), "EVERY VICTIM: EXTRA-STRENGTH TYLENOL", t-S[2][1], 30, F(36, "t"), AMBER, "mm")
    elif i == 6:
        a0, b0 = S[0][1], S[0][2]
        steps = [("1. TAKEN OFF THE SHELF", a0), ("2. LACED WITH CYANIDE", a0+(b0-a0)*0.5), ("3. PUT BACK ON THE SHELF", S[1][1])]
        for k, (lab, st) in enumerate(steps):
            y = 470 + k*330
            q = eob((t-st)/0.4)
            if q <= 0.02: continue
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([110, y-120, 970, y+120], radius=24, fill=(28, 26, 24, 235), outline=(RED if k == 1 else (90, 84, 74)), width=4)
            if k == 1:
                paste_rot(img, CAPSULE, 250, y, -15, 0.42*q)
                d = ImageDraw.Draw(img, "RGBA")
                for s_ in range(14):
                    px = 345 + (s_*37 % 40); py = y - 30 + ((s_*53) % 70)
                    d.ellipse([px, py, px+8, py+8], fill=(245, 245, 245, 220))
            else:
                paste_rot(img, BOTTLE, 230, y, 0, 0.3*q)
            d = ImageDraw.Draw(img, "RGBA")
            typed(d, (420, y), lab, t-st, 30, F(36, "t"), RED if k == 1 else PAPER, "lm", cursor=False)
            if k < 2 and t > steps[k+1][1]:
                d.polygon([(W/2-22, y+132), (W/2+22, y+132), (W/2, y+168)], fill=(120, 112, 100))
        clip_anim(img, CLIP_UPI, t, S[0][1] + (S[0][2]-S[0][1])*0.62, DUR[i] - S[0][1] - (S[0][2]-S[0][1])*0.62 + 0.1, cy=1368, sc=0.68)
    elif i == 7:
        a0 = S[0][1]; L = S[1][1]
        p = ease((t-a0)/1.6); n = int(31_000_000*p)
        if t < L + 0.6:
            d = ImageDraw.Draw(img, "RGBA")
            cols, rows = 9, 6; tot = cols*rows
            for k in range(int(tot*p)):
                cx = 170 + (k % cols)*92; cy = 560 + (k//cols)*120
                paste_rot(img, BOTTLE, cx, cy, 0, 0.14)
            d = ImageDraw.Draw(img, "RGBA")
            d.text((W/2, 380), f"{n:,}", font=F(110, "p"), fill=AMBER, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
            d.text((W/2, 470), "BOTTLES RECALLED", font=F(42, "t"), fill=PAPER, anchor="mm")
        if t > L:
            q = ease((t-L)/0.5)
            z = 0.92 + 0.10*ease((t-L)/(DUR[i]-L))
            let = LETTER.copy()
            if t > S[2][1]:
                hq = ease((t - S[2][1])/0.4)
                ov = Image.new("RGBA", let.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
                od.rectangle([30, HL_Y[0] - 40, let.width - 30, HL_Y[1] + 30], fill=(255, 214, 10, int(70*hq)), outline=RED + (int(255*hq),), width=8)
                let.alpha_composite(ov)
            paste_rot(img, let, W/2, 900 + 900*(1-q), -2, z*0.98)
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([250, 330, 830, 400], radius=34, fill=(0, 0, 0, int(200*q)), outline=RED + (int(255*q),), width=3)
            d.text((W/2, 365), "REAL LETTER \u00b7 NATIONAL ARCHIVES", font=F(30, "t"), fill=PAPER + (int(255*q),), anchor="mm")
    elif i == 8:
        q = ease(t/0.5)
        paste_rot(img, CARDS, W/2, 760 + 300*(1-q), -2, 1.0, q)
        if t > S[1][1] + 0.3:
            d = ImageDraw.Draw(img, "RGBA")
            q2 = ease((t-S[1][1]-0.3)/0.3)
            d.rounded_rectangle([200, 1120, 880, 1230], radius=20, fill=(0, 0, 0, int(200*q2)), outline=RED+(int(255*q2),), width=4)
            d.text((W/2, 1175), "DIED 2023 · NEVER CHARGED", font=F(40, "t"), fill=RED+(int(255*q2),), anchor="mm")
    elif i == 10:
        hz = 760
        d.rectangle([0, hz, W, H], fill=(18, 17, 18))
        for k in range(14):
            yy_ = hz + (k**1.7)*9
            d.line([(0, yy_), (W, yy_)], fill=(26, 25, 26), width=2)
        d.polygon([(W/2-30, hz), (W/2+30, hz), (W/2+460, H), (W/2-460, H)], fill=(24, 23, 24))
        lamp = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lamp)
        ld.polygon([(250, 470), (90, 1500), (560, 1500)], fill=(255, 210, 140, 55)); lamp = lamp.filter(ImageFilter.GaussianBlur(40))
        img.alpha_composite(lamp); d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([236, 470, 248, 1500], fill=(40, 38, 36)); d.ellipse([222, 450, 262, 490], fill=(255, 225, 170))
        S0 = S[1][1] - 0.3
        p = ease((t - S0)/(DUR[i] - S0 - 0.3)) if t > S0 else 0
        sc = 1.0 - 0.82*p; fx = W/2 + 60 - 40*p; fy = 1420 - (1420-hz-10)*p
        a = int(255*(1 - max(0, (p-0.7)/0.3)))
        fig = Image.new("RGBA", (300, 700), (0, 0, 0, 0)); fd = ImageDraw.Draw(fig)
        sw = math.sin(t*7)*28
        fd.ellipse([110, 10, 190, 100], fill=(8, 8, 9, 255)); fd.rectangle([130, 80, 170, 120], fill=(8, 8, 9, 255))
        fd.polygon([(70, 120), (230, 120), (250, 470), (50, 470)], fill=(8, 8, 9, 255))
        fd.line([(120, 460), (120 + sw, 690)], fill=(8, 8, 9, 255), width=34); fd.line([(180, 460), (180 - sw, 690)], fill=(8, 8, 9, 255), width=34)
        fd.ellipse([95, 0, 205, 40], fill=(8, 8, 9, 255))
        if a < 255:
            al = fig.getchannel("A").point(lambda v: v*a//255); fig.putalpha(al)
        paste_rot(img, fig, fx, fy - 350*sc, 0, sc)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 330), "SUSPECT: UNKNOWN", t - 0.3, 16, F(60, "t"), RED, "mm")
        typed(d, (W/2, 410), "NEVER IDENTIFIED. NEVER CHARGED.", t - 1.6, 26, F(36, "t"), PAPER, "mm")
    elif i == 9:
        # top-down bottle neck with foil seal peeling
        cx, cy = W/2, 760; R = 300
        d.ellipse([cx-R-30, cy-R-30, cx+R+30, cy+R+30], fill=(236, 236, 232), outline=(190, 190, 185), width=6)
        peel = ease((t - S[0][1] - 0.2)/1.6)
        foil = Image.new("RGBA", (2*R, 2*R), (0, 0, 0, 0)); fd = ImageDraw.Draw(foil)
        fd.ellipse([0, 0, 2*R-1, 2*R-1], fill=(196, 198, 204))
        for k in range(0, 2*R, 14): fd.line([(k, 0), (k-200, 2*R)], fill=(215, 217, 222), width=3)
        fd.text((R, R-40), "SEALED FOR", font=F(52, "t"), fill=(90, 92, 100), anchor="mm")
        fd.text((R, R+30), "YOUR PROTECTION", font=F(52, "t"), fill=(90, 92, 100), anchor="mm")
        hole = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(hole).ellipse([cx-R+10, cy-R+10, cx+R-10, cy+R-10], fill=(12, 12, 12, 255))
        img.alpha_composite(hole)
        paste_rot(img, foil, cx + 300*peel, cy - 170*peel, -35*peel, 1 - 0.3*peel)
        clip_anim(img, CLIP_TRIB, t, S[0][1] + 0.6, S[1][1] - S[0][1] - 0.3, cy=1290)
        d = ImageDraw.Draw(img, "RGBA")
        if t > S[1][1]:
            stamp_slam(img, ST_UNSOLVED, W/2, 1210, t - S[2][1], -8, 0.95)
        if t > S[3][1]:
            q = eob((t-S[3][1])/0.4); bob = 8*math.sin(t*6)
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([170, 330 + bob, 910, 450 + bob], radius=60, fill=AMBER+(int(255*min(1, q)),))
            d.text((W/2 - 20, 390 + bob), "WHO DID IT? COMMENT", font=F(int(50*max(0.1, q)), "p"), fill=(0, 0, 0), anchor="mm")
            if q > 0.5: d.polygon([(842, 375 + bob), (878, 375 + bob), (860, 405 + bob)], fill=(0, 0, 0))
        d.text((W/2, 1850), "Sources: CBS Chicago, PBS, NPR, WTTW · Illustrations", font=F(24, "m"), fill=(150, 150, 150), anchor="mm")
    img = img.convert("RGB")
    # global camera shake on impacts
    amp = 0
    if i == 1 and t > S[3][1]: amp = 22*max(0, 1-(t-S[3][1])/0.5)
    if i == 4: amp = 18*max(0, 1-(t-0.25)/0.5)*(t > 0.25) + 18*max(0, 1-(t-0.85)/0.5)*(t > 0.85)
    if i == 9 and t > S[2][1]: amp = 16*max(0, 1-(t-S[2][1])/0.5)
    if amp > 0.5:
        sx, sy = shake(t, amp); img = img.transform(img.size, Image.AFFINE, (1, 0, sx, 0, 1, sy), Image.BICUBIC)
    img = cam_push(img, i, t)
    img = finish(img, f)
    img = img.convert("RGBA"); chip(img); counter(img, i, t); caption(img, i, t)
    img = img.convert("RGB")
    if t < 0.1 and i > 0: img = Image.blend(Image.new("RGB", img.size), img, t/0.1)
    if i == 9 and t > DUR[i]-0.6:
        global LOOP0
        if LOOP0 is None: LOOP0 = frame(0, 0.0, 0)
        img = Image.blend(img, LOOP0, ease((t-(DUR[i]-0.6))/0.6))
    return img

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
