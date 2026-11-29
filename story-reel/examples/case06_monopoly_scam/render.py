"""Case #6 — McDonald's Monopoly scam. Scene renderer built on the Case #1 toolkit (helpers/assets from ty2/render.py)."""
import json, math, os, re, subprocess, sys
import numpy as np
_argv = sys.argv[:]; sys.argv = ["x", "none"]
sys.path.insert(0, "/home/claude/ty2"); sys.path.insert(0, "/home/claude/pfp")
import render as R
sys.argv = _argv
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE = "/home/claude/mcd"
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

# ---------- Case #6 props ----------
CLIP_DB = R.make_clipping("THE DAILY BEAST", "JUL 28, 2018", "How an Ex-Cop Rigged McDonald's Monopoly Game and Stole Millions")
ST_RIGGED = R.make_stamp("RIGGED", 120)
ST_SEALED = R.make_stamp("RESEALED", 64, (60, 150, 80))
ST_FAKE = R.make_stamp("FAKE CREW = FBI", 70)
ST_CONV = R.make_stamp("50+ CONVICTED", 80)
GREEN2 = (60, 150, 80)
CARD_JERRY = R.make_card("\"UNCLE JERRY\"", [("JOB", "HEAD OF SECURITY"), ("BEFORE", "POLICE OFFICER"), ("ACCESS", "WINNING PIECES")], w=800, h=470)
def sticker(w=360, h=220, prize="$1,000,000", gold=True, peel=0.0):
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 14, w + 10, h + 14], radius=18, fill=(0, 0, 0, 120))
    d.rounded_rectangle([0, 0, w, h], radius=18, fill=(236, 222, 160) if gold else (240, 236, 226), outline=(180, 150, 60) if gold else (170, 166, 156), width=5)
    d.rectangle([0, 0, w, 56], fill=(200, 40, 40)); d.text((w/2, 30), "GAME PIECE", font=F(30, "p"), fill=(255, 246, 230), anchor="mm")
    d.text((w/2, h/2 + 30), prize, font=F(54 if len(prize) > 8 else 64, "p"), fill=INK, anchor="mm")
    if peel > 0:
        d.polygon([(w, h), (w - 160*peel, h), (w, h - 120*peel)], fill=(250, 250, 250)); d.line([(w - 160*peel, h), (w, h - 120*peel)], fill=(150, 150, 150), width=3)
    return im
GOLD_PIECE = sticker(); PLAIN_PIECE = sticker(prize="TRY AGAIN", gold=False)
def fries(d, cx, cy, s=1.0):
    for k in range(9): d.rounded_rectangle([cx - 120*s + k*28*s, cy - 260*s - (k % 3)*24*s, cx - 98*s + k*28*s, cy - 40*s], radius=8, fill=(240, 196, 80))
    d.polygon([(cx - 160*s, cy - 100*s), (cx + 160*s, cy - 100*s), (cx + 120*s, cy + 200*s), (cx - 120*s, cy + 200*s)], fill=(200, 36, 40))
    d.arc([cx - 160*s, cy - 160*s, cx + 160*s, cy - 40*s], 0, 180, fill=(230, 70, 70), width=int(8*s))
def envelope(d, cx, cy, w=520, h=320, open_=0.0):
    d.rectangle([cx - w/2, cy - h/2, cx + w/2, cy + h/2], fill=(214, 190, 140), outline=(150, 126, 80), width=4)
    tip = cy - h/2 - 160*open_ if open_ > 0 else cy + 10
    d.polygon([(cx - w/2, cy - h/2), (cx, tip), (cx + w/2, cy - h/2)], fill=(196, 172, 122), outline=(150, 126, 80))
def check(w=640, h=260, amt="$1,000,000"):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=(232, 240, 226), outline=(110, 140, 100), width=6)
    d.text((30, 40), "PAY TO THE ORDER OF", font=F(22, "t"), fill=(90, 110, 80), anchor="lm"); d.line([(300, 54), (w - 30, 54)], fill=(90, 110, 80), width=2)
    d.text((w/2, 140), amt, font=F(84, "p"), fill=INK, anchor="mm"); d.text((w - 30, h - 30), "PRIZE WINNER", font=F(24, "t"), fill=(90, 110, 80), anchor="rm")
    return im
CHECK = check()
def winner_card(name, state):
    return R.make_card("PRIZE WINNER", [("NAME", name), ("STATE", state)], w=440, h=330)
WINNERS = [winner_card(n, s) for n, s in [("REDACTED", "FLORIDA"), ("REDACTED", "GEORGIA"), ("REDACTED", "TEXAS"), ("REDACTED", "INDIANA")]]
def release():
    w, h = 820, 560; im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([18, 22, w + 14, h + 18], fill=(0, 0, 0, 160)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rectangle([8, 8, w + 8, h + 8], fill=(246, 244, 238))
    d.text((40, 50), "U.S. DEPARTMENT OF JUSTICE · FBI", font=F(28, "t"), fill=(60, 60, 70), anchor="lm"); d.text((40, 90), "PRESS RELEASE · AUGUST 21, 2001", font=F(24, "t"), fill=(110, 110, 120), anchor="lm")
    d.line([(40, 120), (w - 30, 120)], fill=(150, 150, 160), width=2)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 40)
    for k, ln in enumerate(["Eight Arrested for Defrauding", "McDonald's Corp. and its", "Customers in Promotional", "Prize Contests"]):
        d.text((40, 180 + k*56), ln, font=fs, fill=INK, anchor="lm")
    for k in range(5): d.line([(40, 440 + k*22), (w - 60 - (k*37 % 120), 440 + k*22)], fill=(200, 200, 206), width=8)
    d.text((w + 2, h + 4), "HEADLINE AS PUBLISHED · LAYOUT RECREATED", font=F(18, "t"), fill=(150, 140, 120), anchor="rb")
    return im
from PIL import ImageFont
RELEASE = release()
# ---------- captions ----------
KEY = re.compile(r"\d|million|fairly|security|cop|swap|winners|cash|Jerry|FBI|rigging|fake|convicted|stolen|win", re.I)
REDW = re.compile(r"fairly|rigging|fake|stolen", re.I)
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
    d.text((362, 110), "·  CASE #6", font=F(30, "t"), fill=PAPER, anchor="lm")
def stolen_now(i, t):
    if i < 4: return None
    if i in (4, 5):
        a = TL[4]["start"]; b = TL[5]["start"] + TL[5]["dur"] - 0.5
        return int(24000000 * ease((TL[i]["start"] + t - a)/(b - a)))
    return 24000000
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA"); m = stolen_now(i, t)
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
        d = ImageDraw.Draw(img, "RGBA")
        spot(img, W/2, 860, 520, 70)
        paste_rot(img, GOLD_PIECE, W/2, 860, -4 + 2*math.sin(t*1.5), 1.9)
        d = ImageDraw.Draw(img, "RGBA")
        RR.text_c(d, (W/2, 400), "12 YEARS", F(110, "p"), AMBER, stroke=8)
        RR.text_c(d, (W/2, 510), "OF BIG PRIZES", F(56, "t"), PAPER, stroke=4)
        tf = wt("fairly")
        if tf is not None and t > tf: R.stamp_slam(img, ST_RIGGED, W/2, 1200, t - tf, -8, 1.0); amp = 14*max(0, 1 - (t - tf)/0.4)
    elif i == 1:
        d = ImageDraw.Draw(img, "RGBA"); spot(img, W/2, 900, 460, 60); d = ImageDraw.Draw(img, "RGBA")
        fries(d, W/2, 1000, 1.3)
        tp = wt("peel") or 0.5; p = ease((t - tp)/1.2) if t > tp else 0
        if p < 0.98: paste_rot(img, PLAIN_PIECE.resize((300, 190)), W/2 + 260*p, 1050 - 300*p, -4 - 25*p, 1.0)
        tm = wt("million")
        if tm is not None and t > tm - 0.3:
            q = eob((t - tm + 0.3)/0.4); paste_rot(img, GOLD_PIECE, W/2, 560, 3, 1.1*max(q, 0.05))
        typed(d, (W/2, 330), "1987 · 2001", t - 0.1, 14, F(44, "t"), AMBER, "mm")
    elif i == 2:
        q = ease((t - 0.05)/0.45); paste_rot(img, CARD_JERRY, W/2 + 900*(1 - q), 640, -2, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(3): paste_rot(img, GOLD_PIECE, 300 + k*240, 1130 + 10*math.sin(t*2 + k), [-8, 3, 9][k], 0.6)
        d = ImageDraw.Draw(img, "RGBA")
        if t > S[0][2] - 0.4: label(d, (W/2, 1330), "HE GUARDED THE WINNERS", int(255*ease((t - S[0][2] + 0.4)/0.4)), AMBER, 34)
    elif i == 3:
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([140, 420, 940, 1440], fill=(70, 74, 80)); d.rectangle([160, 440, 920, 1420], fill=(96, 100, 108))
        d.ellipse([820, 900, 860, 940], fill=(170, 170, 176)); d.text((540, 500), "RESTROOM", font=F(36, "t"), fill=(200, 200, 206), anchor="mm")
        typed(d, (W/2, 330), "AIRPORT · EN ROUTE TO THE FACTORY", t - 0.1, 26, F(36, "t"), AMBER, "mm")
        to = wt("open") or 2.0; tsw = wt("swap") or 3.0; tseal = wt("seal") or 5.0
        op = ease((t - to)/0.5) if t > to else 0
        if t > tseal: op = max(0, 1 - ease((t - tseal)/0.4))
        envelope(d, W/2, 1000, 560, 340, op)
        if t > tsw - 0.2 and t < tseal + 0.2:
            q = ease((t - tsw + 0.2)/0.8)
            paste_rot(img, GOLD_PIECE, W/2 - 30 - 380*q, 880 - 120*q, -10, 0.6); paste_rot(img, PLAIN_PIECE, W/2 + 420 - 420*q, 760 + 120*q, 8, 0.6)
            d = ImageDraw.Draw(img, "RGBA")
            if q > 0.6: label(d, (220, 650), "WINNER: OUT", 255, AMBER, 28); label(d, (820, 650), "LOSER: IN", 255, PAPER, 28)
        if t > tseal + 0.2: R.stamp_slam(img, ST_SEALED, W/2 + 120, 1060, t - tseal - 0.2, -8, 0.9)
    elif i == 4:
        d = ImageDraw.Draw(img, "RGBA")
        paste_rot(img, GOLD_PIECE, 290, 600, -6, 0.8); d = ImageDraw.Draw(img, "RGBA")
        tc = wt("cash") or 1.0
        if t > tc - 0.2:
            q = ease((t - tc + 0.2)/0.4)
            for k in range(6): d.rounded_rectangle([640, 640 - k*22, 960, 700 - k*22], radius=6, fill=(110, 150, 100, int(255*q)), outline=(60, 90, 56, int(255*q)), width=3)
            d.line([(450, 600), (620, 600)], fill=AMBER, width=6); d.polygon([(620, 584), (650, 600), (620, 616)], fill=AMBER)
            label(d, (800, 760), "CASH UP FRONT", int(255*q), PAPER, 30)
        tw = wt("fake")
        if tw is not None and t > tw - 0.2:
            q = ease((t - tw + 0.2)/0.5); paste_rot(img, CHECK, W/2 + 900*(1 - q), 1060, -3, 1.0)
            d = ImageDraw.Draw(img, "RGBA")
        tcut = wt("cut")
        if tcut is not None and t > tcut - 0.1:
            q = ease((t - tcut + 0.1)/0.4); label(d, (W/2, 1300), "A CUT GOES BACK TO UNCLE JERRY", int(255*q), AMBER, 30)
    elif i == 5:
        for k, (x, y) in enumerate([(300, 560), (780, 560), (300, 960), (780, 960)]):
            q = ease((t - k*0.1)/0.28); paste_rot(img, WINNERS[k], x + (1 - q)*(-900 if x < 540 else 900), y, [-3, 2, 2, -3][k], 0.95)
        d = ImageDraw.Draw(img, "RGBA")
        tn = wt("noticed")
        if tn is not None and t > tn - 0.1: label(d, (W/2, 1270), "NOBODY NOTICED", int(255*ease((t - tn + 0.1)/0.4)), RED, 40)
    elif i == 6:
        d = ImageDraw.Draw(img, "RGBA")
        ring = int(t*8) % 2 == 0 and t < S[1][1]
        cx, cy = W/2 + (6 if ring else 0), 800
        d.rounded_rectangle([cx - 230, cy - 60, cx + 230, cy + 160], radius=40, fill=(20, 20, 24), outline=(80, 80, 88), width=4)
        d.rounded_rectangle([cx - 260, cy - 140, cx + 260, cy - 40], radius=50, fill=(30, 30, 34), outline=(80, 80, 88), width=4)
        for k in range(9): d.ellipse([cx - 120 + (k % 3)*80, cy - 20 + (k // 3)*55, cx - 80 + (k % 3)*80, cy + 15 + (k // 3)*55], fill=(70, 70, 78))
        if ring: d.text((cx + 300, cy - 160), "RING", font=F(40, "t"), fill=RED, anchor="mm")
        typed(d, (W/2, 330), "2000 · FBI JACKSONVILLE · ANONYMOUS TIP", t - 0.1, 28, F(34, "t"), AMBER, "mm")
        if t > S[1][1] - 0.1:
            typed(d, (W/2, 1130), "\"UNCLE JERRY IS", t - S[1][1] + 0.1, 24, F(52, "t"), PAPER, "mm", False)
            typed(d, (W/2, 1210), "RIGGING THE GAME.\"", t - S[1][1] - 0.5, 24, F(52, "t"), RED, "mm", False)
    elif i == 7:
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([170, 420, 910, 980], radius=16, fill=(196, 160, 100), outline=(120, 96, 60), width=4); d.rectangle([170, 380, 470, 440], fill=(196, 160, 100))
        RR.text_c(d, (W/2, 560), "FBI CASE FILE", F(52, "t"), INK); RR.text_c(d, (W/2, 680), "OPERATION", F(70, "p"), INK); RR.text_c(d, (W/2, 780), "FINAL ANSWER", F(80, "p"), INK)
        tk = wt("running")
        if tk is not None and t > tk - 0.3:
            q = ease((t - tk + 0.3)/0.4); label(d, (W/2, 1080), "GAME STAYS ON · WIRETAPS LISTENING", int(255*q), AMBER, 30)
            for k in range(60):
                x = 160 + k*13; hh = 10 + 40*abs(math.sin(k*0.7 + t*6))*q
                d.line([(x, 1220 - hh), (x, 1220 + hh)], fill=(110, 200, 120, int(220*q)), width=6)
    elif i == 8:
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy = 300, 760
        d.rounded_rectangle([cx - 170, cy - 110, cx + 130, cy + 110], radius=20, fill=(40, 40, 46), outline=(100, 100, 110), width=4)
        d.ellipse([cx + 90, cy - 70, cx + 230, cy + 70], fill=(30, 30, 34), outline=(100, 100, 110), width=6); d.ellipse([cx + 130, cy - 30, cx + 190, cy + 30], fill=(70, 90, 120))
        if int(t*2) % 2 == 0: d.ellipse([cx - 140, cy - 90, cx - 110, cy - 60], fill=RED); d.text((cx - 95, cy - 75), "REC", font=F(28, "t"), fill=RED, anchor="lm")
        paste_rot(img, CHECK, 760, 1000, 4, 0.7)
        d = ImageDraw.Draw(img, "RGBA")
        tc = wt("celebrating")
        if tc is not None and t > tc - 0.2: R.stamp_slam(img, ST_FAKE, W/2, 600, t - tc + 0.2, -8, 0.9); amp = 10*max(0, 1 - (t - tc)/0.4)
    elif i == 9:
        q = ease((t - 0.05)/0.45); paste_rot(img, RELEASE, W/2 + 900*(1 - q), 680, -2, 1.0)
        tconv = wt("convicted")
        if tconv is not None and t > tconv: R.stamp_slam(img, ST_CONV, W/2 + 160, 940, t - tconv, -8, 0.85)
        clip_anim(img, CLIP_DB, t, S[1][1] + 0.6, dur - S[1][1] - 0.7, 1280, sc=0.8)
    elif i == 10:
        spot(img, W/2, 860, 460, 70)
        paste_rot(img, GOLD_PIECE, W/2, 860, -3 + 2*math.sin(t*1.5), 1.6)
        d = ImageDraw.Draw(img, "RGBA")
        tq = wt("win")
        if tq is not None and t > tq - 0.1:
            q2 = eob((t - tq + 0.1)/0.4); bob = 8*math.sin(t*6)
            d.rounded_rectangle([150, 280 + bob, 930, 380 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
            d.text((W/2 - 20, 330 + bob), "DID YOU EVER WIN? COMMENT", font=F(int(44*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
            if q2 > 0.5: d.polygon([(880, 318 + bob), (912, 318 + bob), (896, 344 + bob)], fill=(0, 0, 0))
        d.text((W/2, 1850), "Sources: U.S. DOJ/FBI (2001), The Daily Beast, CNBC, AJC, People · Illustrations", font=F(24, "m"), fill=(150, 150, 150), anchor="mm")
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
