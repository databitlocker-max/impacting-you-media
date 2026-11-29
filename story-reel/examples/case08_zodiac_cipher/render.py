"""Case #8 — Zodiac ciphers. Scene renderer built on the Case #1 toolkit (helpers/assets from ty2/render.py)."""
import json, math, os, re, subprocess, sys
import numpy as np
_argv = sys.argv[:]; sys.argv = ["x", "none"]
sys.path.insert(0, "/home/claude/ty2"); sys.path.insert(0, "/home/claude/pfp")
import render as R
sys.argv = _argv
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE = "/home/claude/zod"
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

# ---------- Case #8 props ----------
from PIL import ImageFont
CLIP_RS = R.make_clipping("ROLLING STONE", "DEC 2020", "Codebreakers Crack Zodiac Killer's Unsolved 340-Character Cipher")
CLIP_CBS = R.make_clipping("CBS NEWS", "DEC 2020", "Zodiac Killer's Cipher Solved By Amateur Codebreakers")
ST_51 = R.make_stamp("51 YEARS", 110)
ST_NONAME = R.make_stamp("NO NAME", 110)
ST_STILL = R.make_stamp("STILL NO NAME", 84)
ST_SOLVED = R.make_stamp("SOLVED", 110, (60, 150, 80))
ST_FAIL = R.make_stamp("UNSOLVED", 80)
INKB = (30, 30, 60)
rz = np.random.RandomState(7)
GLYPHS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ+#%&<>/") + ["tri", "sq", "circ", "cross", "dot", "half"]
def glyph(d, x, y, g, s=22, col=INKB, w=3):
    if len(g) == 1:
        d.text((x, y), g, font=F(int(s*1.5), "t"), fill=col, anchor="mm"); return
    if g == "tri": d.polygon([(x, y - s*0.6), (x - s*0.6, y + s*0.5), (x + s*0.6, y + s*0.5)], outline=col, width=w)
    elif g == "sq": d.rectangle([x - s*0.5, y - s*0.5, x + s*0.5, y + s*0.5], outline=col, width=w)
    elif g == "circ": d.ellipse([x - s*0.55, y - s*0.55, x + s*0.55, y + s*0.55], outline=col, width=w)
    elif g == "cross": d.ellipse([x - s*0.55, y - s*0.55, x + s*0.55, y + s*0.55], outline=col, width=w); d.line([(x - s*0.55, y), (x + s*0.55, y)], fill=col, width=w); d.line([(x, y - s*0.55), (x, y + s*0.55)], fill=col, width=w)
    elif g == "dot": d.ellipse([x - s*0.55, y - s*0.55, x + s*0.55, y + s*0.55], fill=col)
    else: d.pieslice([x - s*0.55, y - s*0.55, x + s*0.55, y + s*0.55], 90, 270, fill=col)
def cipher_sheet(cols=17, rows=20, cell=44, seed=3, title=None):
    r = np.random.RandomState(seed); w, h = cols*cell + 60, rows*cell + 60 + (60 if title else 0)
    im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([18, 22, w + 14, h + 18], fill=(0, 0, 0, 160)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rectangle([8, 8, w + 8, h + 8], fill=(240, 236, 224))
    y0 = 38 + (60 if title else 0)
    if title: d.text((w/2 + 8, 52), title, font=F(30, "t"), fill=(120, 110, 96), anchor="mm")
    grid = []
    for rr in range(rows):
        row = []
        for cc in range(cols):
            g = GLYPHS[r.randint(len(GLYPHS))]; row.append(g)
            glyph(d, 38 + cc*cell + cell/2 - 8, y0 + rr*cell + cell/2 - 8, g, cell*0.42)
        grid.append(row)
    d.text((w + 4, h + 4), "ILLUSTRATIVE SYMBOLS · NOT THE REAL CIPHER", font=F(16, "t"), fill=(150, 140, 120), anchor="rb")
    return im
Z408 = cipher_sheet(17, 24, 40, 5, "Z408 · 408 SYMBOLS · 1969")
Z340 = cipher_sheet(17, 20, 46, 9, "Z340 · 340 SYMBOLS · NOV 1969")
def letter():
    w, h = 700, 820; im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([18, 22, w + 14, h + 18], fill=(0, 0, 0, 160)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rectangle([8, 8, w + 8, h + 8], fill=(244, 240, 228))
    d.text((50, 70), "Dear Editor", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 44), fill=INKB, anchor="ls")
    for k in range(9): d.line([(50, 130 + k*56), (w - 40 - (k*53 % 160), 130 + k*56)], fill=(150, 150, 170), width=10)
    glyph(d, w/2 + 8, 720, "cross", 120, INKB, 8)
    d.text((w + 4, h + 4), "RECREATION", font=F(18, "t"), fill=(150, 140, 120), anchor="rb")
    return im
LETTER = letter()
TEAM = [R.make_card("CODEBREAKER #1", [("FROM", "USA"), ("FIELD", "SOFTWARE")], w=500, h=330),
        R.make_card("CODEBREAKER #2", [("FROM", "AUSTRALIA"), ("FIELD", "MATH")], w=500, h=330),
        R.make_card("CODEBREAKER #3", [("FROM", "BELGIUM"), ("JOB", "WAREHOUSE")], w=500, h=330)]
CARD_1969 = R.make_card("CRACKED · AUGUST 1969", [("BY", "A TEACHER + HIS WIFE"), ("TIME", "ABOUT A WEEK"), ("NAME FOUND", "NONE")], w=800, h=470)
def fbi_card():
    w, h = 820, 420; im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([18, 22, w + 14, h + 18], fill=(0, 0, 0, 160)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rectangle([8, 8, w + 8, h + 8], fill=(246, 244, 238)); d.rectangle([8, 8, w + 8, 80], fill=(30, 40, 70))
    d.text((40, 44), "FBI SAN FRANCISCO · STATEMENT · DEC 11, 2020", font=F(24, "t"), fill=(230, 230, 240), anchor="lm")
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 40)
    for k, ln in enumerate(["\"The Zodiac Killer case", "remains an ongoing", "investigation...\""]): d.text((40, 150 + k*62), ln, font=fs, fill=INK, anchor="lm")
    d.text((w + 4, h + 4), "QUOTED FROM THE FBI'S PUBLIC STATEMENT", font=F(16, "t"), fill=(150, 140, 120), anchor="rb")
    return im
FBI = fbi_card()
# ---------- captions ----------
KEY = re.compile(r"\d|code|crack|Zodiac|symbols|name|decades|strangers|mathematician|Belgium|opens|taunting|FBI|open|killer", re.I)
REDW = re.compile(r"killer|taunting|no|Still", re.I)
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
    d.text((362, 110), "·  CASE #8", font=F(30, "t"), fill=PAPER, anchor="lm")
def years_now(i, t):
    if i < 4: return None
    if i == 4: return 0
    if i == 5: return int(50 * ease((t - 0.2)/max(0.5, DUR[5] - 0.4)))
    if i == 6: return 51
    return "SOLVED"
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA"); m = years_now(i, t); ok = m == "SOLVED"
    col = (110, 200, 120) if ok else (RED if m else GREY)
    d.rounded_rectangle([600, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=col if m is not None else (90, 84, 74), width=2)
    d.text((626, 110), "YEARS UNSOLVED", font=F(26, "t"), fill=PAPER, anchor="lm")
    d.text((1005, 110), "--" if m is None else str(m), font=F(34 if ok else 38, "t"), fill=col, anchor="rm")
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
        spot(img, W/2, 900, 560, 60)
        paste_rot(img, Z340, W/2, 920, -2 + 1.5*math.sin(t*0.8), 0.72 + 0.02*t)
        d = ImageDraw.Draw(img, "RGBA")
        RR.text_c(d, (W/2, 330), "CRACK THIS.", F(110, "p"), RED, stroke=8)
        ty = wt("51") or S[1][1]
        if t > ty: R.stamp_slam(img, ST_51, W/2, 1000, t - ty, -8, 1.0); amp = 14*max(0, 1 - (t - ty)/0.4)
    elif i == 1:
        q = ease((t - 0.05)/0.5); paste_rot(img, LETTER, W/2 + 900*(1 - q), 900, -3, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 330), "SAN FRANCISCO · 1969", t - 0.1, 22, F(52, "t"), AMBER, "mm")
        tz = wt("zodiac")
        if tz is not None and t > tz: label(d, (W/2, 1420), "HE SIGNED WITH THIS SYMBOL", int(255*ease((t - tz)/0.4)), AMBER, 30)
    elif i == 2:
        q = ease((t - 0.05)/0.5); paste_rot(img, Z408, W/2, 880 + 900*(1 - q), -1, 0.82)
        d = ImageDraw.Draw(img, "RGBA")
        if t > S[1][1]: label(d, (W/2, 330), "HIS CLAIM: THE CODE REVEALS WHO HE IS", int(255*ease((t - S[1][1])/0.4)), PAPER, 30)
    elif i == 3:
        q = ease((t - 0.05)/0.45); paste_rot(img, CARD_1969, W/2 + 900*(1 - q), 700, -2, 1.0)
        tn = wt("name")
        if tn is not None and t > tn: R.stamp_slam(img, ST_NONAME, W/2 + 150, 1080, t - tn, -8, 0.95); amp = 10*max(0, 1 - (t - tn)/0.4)
    elif i == 4:
        q = ease((t - 0.05)/0.5); paste_rot(img, Z340, W/2, 880 + 900*(1 - q), 2, 0.8)
        d = ImageDraw.Draw(img, "RGBA")
        t340 = wt("340") or 0.5
        if t > t340 - 0.2: label(d, (W/2, 330), "THE 340 CIPHER · NOVEMBER 1969", int(255*ease((t - t340 + 0.2)/0.4)), AMBER, 32)
    elif i == 5:
        d = ImageDraw.Draw(img, "RGBA")
        yr = 1969 + int(50 * ease((t - 0.2)/max(0.5, dur - 0.4)))
        d.rounded_rectangle([340, 420, 740, 760], radius=20, fill=PAPER); d.rectangle([340, 420, 740, 510], fill=RED)
        d.text((540, 465), "YEAR", font=F(36, "t"), fill=(255, 240, 230), anchor="mm"); d.text((540, 640), str(yr), font=F(120, "p"), fill=INK, anchor="mm")
        for k, (lab, word) in enumerate([("CODEBREAKERS", "codebreakers"), ("EXPERTS", "experts"), ("EVERYONE", "everyone")]):
            tw = wt(word)
            if tw is None or t < tw: continue
            y = 900 + k*150
            label(d, (360, y), lab, 255, PAPER, 34); R.stamp_slam(img, ST_FAIL, 760, y, t - tw, [-8, 6, -4][k], 0.6); d = ImageDraw.Draw(img, "RGBA")
    elif i == 6:
        for k, (x, y) in enumerate([(290, 640), (790, 640), (540, 1060)]):
            q = ease((t - 0.05 - k*0.12)/0.35); paste_rot(img, TEAM[k], x + (1 - q)*(900 if x > 540 else -900), y, [-3, 3, -1][k], 0.95)
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 330), "2020 · THREE STRANGERS · ONLINE", t - 0.1, 24, F(40, "t"), AMBER, "mm")
    elif i == 7:
        d = ImageDraw.Draw(img, "RGBA")
        tg = wt("650000") or wt("650") or 0.6
        n = int(650000 * ease((t - tg)/1.6)) if t > tg else 0
        RR.text_c(d, (W/2, 380), f"{n:,}+", F(100, "p"), AMBER, stroke=7); RR.text_c(d, (W/2, 470), "WAYS TO READ IT · TESTED", F(36, "t"), PAPER)
        to = wt("opens") or S[1][2]
        r = np.random.RandomState(11); cols, rows, cell = 12, 12, 64
        prog = ease((t - to + 0.8)/1.2) if t > to - 0.8 else 0
        for rr_ in range(rows):
            for cc in range(cols):
                x = 540 - cols*cell/2 + cc*cell + cell/2; y = 620 + rr_*cell
                g = GLYPHS[r.randint(len(GLYPHS))]
                flip = (rr_*cols + cc)/(rows*cols) < prog
                if flip: d.text((x, y), chr(65 + r.randint(26)), font=F(30, "t"), fill=(120, 210, 130), anchor="mm")
                else: glyph(d, x, y, g, 22, (170, 170, 190), 2)
        if t > to: R.stamp_slam(img, ST_SOLVED, W/2, 1000, t - to, -8, 1.0); amp = 10*max(0, 1 - (t - to)/0.4)
    elif i == 8:
        d = ImageDraw.Draw(img, "RGBA")
        r = np.random.RandomState(21)
        g = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.rectangle([120, 480, 960, 1180], fill=(240, 236, 224))
        for k in range(14): gd.text((150, 520 + k*46), "".join(chr(65 + r.randint(26)) for _ in range(28)), font=F(30, "t"), fill=INKB)
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(img, "RGBA")
        label(d, (W/2, 420), "DECODED: MORE TAUNTS (BLURRED)", 255, PAPER, 30)
        tn = wt("name")
        if tn is not None and t > tn: R.stamp_slam(img, ST_STILL, W/2, 830, t - tn, -8, 1.0); amp = 12*max(0, 1 - (t - tn)/0.4)
    elif i == 9:
        q = ease((t - 0.05)/0.45); paste_rot(img, FBI, W/2 + 900*(1 - q), 680, -2, 1.0)
        clip_anim(img, CLIP_RS, t, 0.8, dur - 0.9, 1230, sc=0.8)
    elif i == 10:
        spot(img, W/2, 900, 520, 70); d = ImageDraw.Draw(img, "RGBA")
        glyph(d, W/2, 900, "cross", 520, (200, 40, 40), 18)
        RR.text_c(d, (W/2, 900), "?", F(200, "p"), PAPER, stroke=8)
        if t > S[0][2] - 0.2:
            q2 = eob((t - S[0][2] + 0.2)/0.4); bob = 8*math.sin(t*6)
            d.rounded_rectangle([170, 280 + bob, 910, 380 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
            d.text((W/2 - 20, 330 + bob), "WHO WAS HE? COMMENT", font=F(int(46*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
            if q2 > 0.5: d.polygon([(860, 318 + bob), (892, 318 + bob), (876, 344 + bob)], fill=(0, 0, 0))
        d.text((W/2, 1850), "Sources: FBI San Francisco, SF Chronicle, Rolling Stone, CBS News, Discover, History.com · Illustrations", font=F(20, "m"), fill=(150, 150, 150), anchor="mm")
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
