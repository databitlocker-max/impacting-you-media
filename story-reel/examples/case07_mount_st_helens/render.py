"""Case #7 — Mount St. Helens. Scene renderer built on the Case #1 toolkit (helpers/assets from ty2/render.py)."""
import json, math, os, re, subprocess, sys
import numpy as np
_argv = sys.argv[:]; sys.argv = ["x", "none"]
sys.path.insert(0, "/home/claude/ty2"); sys.path.insert(0, "/home/claude/pfp")
import render as R
sys.argv = _argv
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE = "/home/claude/msh"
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

# ---------- Case #7 props ----------
from PIL import ImageFont
CLIP_NPR = R.make_clipping("NPR", "MAY 18, 2020", "'It Seemed Apocalyptic' 40 Years Ago When Mount St. Helens Erupted")
CLIP_CBS = R.make_clipping("CBS NEWS", "MAY 18", "May 18, 1980: Mount St. Helens volcano erupts")
ST_STAYED = R.make_stamp("HE STAYED", 100)
ST_57 = R.make_stamp("57 DIED", 100)
ST_LAST = R.make_stamp("LAST WORDS", 76)
CARD_HARRY = R.make_card("HARRY R. TRUMAN", [("AGE", "83"), ("HOME", "SPIRIT LAKE LODGE"), ("THERE FOR", "54 YEARS")], w=800, h=470)
ASH = (70, 66, 64)
def volcano(d, cx, base, s=1.0, bulge=0.0, collapse=0.0, a=255, col=(30, 30, 34)):
    """Side view; north (left) flank can bulge and slide away."""
    pk = (cx, base - 820*s)
    left = [(cx - 640*s, base), (cx - 260*s - 90*s*bulge, base - 470*s), (pk[0] - 60*s, pk[1] + 40*s), pk]
    right = [pk, (cx + 70*s, pk[1] + 40*s), (cx + 300*s, base - 430*s), (cx + 640*s, base)]
    if collapse <= 0:
        d.polygon(left + right[1:], fill=col + (a,))
        d.polygon([(cx - 60*s, pk[1] + 40*s), pk, (cx + 70*s, pk[1] + 40*s), (cx + 40*s, pk[1] + 90*s), (cx - 40*s, pk[1] + 90*s)], fill=(220, 224, 232, a))
    else:
        c = min(1, collapse); cut = [(cx - 640*s, base), (cx - 240*s, base - 300*s), (cx - 120*s, base - 520*s), (cx - 60*s, base - 600*s), (cx + 40*s, base - 560*s)]
        d.polygon(cut + [(cx + 120*s, base - 680*s), (cx + 300*s, base - 430*s), (cx + 640*s, base)], fill=col + (a,))
        sx, sy = -380*s*c, 380*s*c
        slab = [(cx - 260*s - 90*s*bulge, base - 470*s), (pk[0] - 60*s, pk[1] + 40*s), pk, (cx + 40*s, base - 560*s), (cx - 120*s, base - 520*s), (cx - 240*s, base - 300*s)]
        d.polygon([(x + sx, y + sy) for x, y in slab], fill=(80, 70, 60, int(a*(1 - c*0.7))))
def steam(img, cx, top, t, a=90, h=300):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(7):
        r = 60 + k*24; y = top - k*h/7 - (t*30 % 40); x = cx + 30*math.sin(t*0.6 + k)
        d.ellipse([x - r, y - r*0.7, x + r, y + r*0.7], fill=(200, 200, 205, a))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(22)))
def lodge(d, x, y, s=1.0, lit=True, a=255):
    d.rectangle([x - 70*s, y - 60*s, x + 70*s, y], fill=(20, 18, 16, a)); d.polygon([(x - 86*s, y - 60*s), (x, y - 120*s), (x + 86*s, y - 60*s)], fill=(20, 18, 16, a))
    if lit: d.rectangle([x - 40*s, y - 44*s, x - 10*s, y - 16*s], fill=(255, 206, 120, a)); d.rectangle([x + 10*s, y - 44*s, x + 40*s, y - 16*s], fill=(255, 206, 120, a))
def lake(d, y0, a=255):
    d.ellipse([60, y0, 760, y0 + 140], fill=(40, 70, 100, a))
def ashcloud(img, cx, base, q, t):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(18):
        r = (80 + k*30)*q; ang = -2.4 + k*0.06; x = cx + math.cos(ang)*k*55*q + 20*math.sin(t + k); y = base - 300 - k*30*q
        d.ellipse([x - r, y - r*0.8, x + r, y + r*0.8], fill=ASH + (int(220*min(1, q*1.4)),))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(26)))
def radio(d, cx, cy, a=255):
    d.rounded_rectangle([cx - 90, cy - 200, cx + 90, cy + 200], radius=30, fill=(40, 42, 46, a), outline=(110, 112, 118, a), width=5)
    d.rectangle([cx + 40, cy - 340, cx + 56, cy - 200], fill=(70, 72, 78, a))
    for k in range(6): d.line([(cx - 60, cy - 140 + k*22), (cx + 60, cy - 140 + k*22)], fill=(90, 92, 98, a), width=6)
    d.rounded_rectangle([cx - 60, cy + 20, cx + 60, cy + 150], radius=12, fill=(20, 22, 24, a))
# ---------- captions ----------
KEY = re.compile(r"\d|volcano|wait|Harry|Truman|mule|earthquake|landslide|Vancouver|last|gone|died|deadliest|again|leave|bulging", re.I)
REDW = re.compile(r"wait|died|deadliest|gone|last", re.I)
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
def elev_now(i, t):
    if i < 5: return 9677
    if i == 5:
        a = TL[5]["sents"][0][1]; return int(9677 - 1314 * ease((t - a)/2.5)) if t > a else 9677
    return 8363
def counter(img, i, t):
    d = ImageDraw.Draw(img, "RGBA"); m = elev_now(i, t); dropped = m < 9677
    d.rounded_rectangle([600, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=RED if dropped else (90, 84, 74), width=2)
    d.text((626, 110), "SUMMIT", font=F(26, "t"), fill=PAPER, anchor="lm")
    d.text((1005, 110), f"{m:,} FT", font=F(34, "t"), fill=RED if dropped else PAPER, anchor="rm")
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
    if i in (0, 10, 1):
        img = SKY.copy(); steam(img, 540, 560, t, 70)
        d = ImageDraw.Draw(img, "RGBA")
        bul = ease(t/dur) if i == 1 else (1.0 if i == 10 else 0.4)
        volcano(d, 540, 1380, 1.0, bul)
        lake(d, 1330); lodge(d, 330, 1360, 1.0, True)
        d.rectangle([0, 1430, W, H], fill=(8, 8, 10))
        if i == 0:
            RR.text_c(d, (W/2, 330), "83 YEARS OLD", F(90, "p"), AMBER, stroke=7); RR.text_c(d, (W/2, 430), "REFUSED TO LEAVE", F(52, "t"), PAPER, stroke=4)
            tw = wt("wait")
            if tw is not None and t > tw:
                R.stamp_slam(img, ST_STAYED, W/2, 1000, t - tw, -8, 0.95); amp = 16*max(0, 1 - (t - tw)/0.5)
        elif i == 1:
            typed(d, (W/2, 330), "SPRING 1980  ·  WASHINGTON", t - 0.1, 24, F(44, "t"), AMBER, "mm")
            tb = wt("bulging")
            if tb is not None and t > tb:
                q = ease((t - tb)/0.4); d.line([(120, 900), (230, 960)], fill=RED + (int(255*q),), width=6); d.polygon([(230, 960), (200, 930), (196, 968)], fill=RED + (int(255*q),))
                label(d, (260, 860), "+5 FT A DAY", int(255*q), RED, 34)
        else:
            tq = wt("leave")
            if tq is not None and t > tq - 0.1:
                q2 = eob((t - tq + 0.1)/0.4); bob = 8*math.sin(t*6)
                d.rounded_rectangle([170, 280 + bob, 910, 380 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
                d.text((W/2 - 20, 330 + bob), "WOULD YOU LEAVE? COMMENT", font=F(int(44*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
                if q2 > 0.5: d.polygon([(860, 318 + bob), (892, 318 + bob), (876, 344 + bob)], fill=(0, 0, 0))
            d.text((W/2, 1850), "Sources: USGS, NOAA, NPR, CBS News, Longview Daily News via AccuWeather · Illustrations", font=F(22, "m"), fill=(150, 150, 150), anchor="mm")
    elif i == 2:
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([60, 420, W - 60, 1360], fill=(36, 40, 34)); cx, cy = W/2, 860
        q = ease((t - 0.1)/0.6)
        d.ellipse([cx - 360*q, cy - 360*q, cx + 360*q, cy + 360*q], fill=(200, 40, 40, 60), outline=RED, width=6)
        d.polygon([(cx - 40, cy - 30), (cx, cy - 90), (cx + 40, cy - 30)], fill=(220, 220, 228))
        label(d, (cx, cy + 300), "RED ZONE", int(255*q), RED, 36)
        for k in range(6):
            ang = k*1.05 + 0.4; r0 = 220; p = ease((t - 0.4 - k*0.1)/1.6)
            x = cx + math.cos(ang)*(r0 + 340*p); y = cy + math.sin(ang)*(r0 + 340*p)
            if p < 0.98: d.rounded_rectangle([x - 22, y - 12, x + 22, y + 12], radius=6, fill=(230, 230, 230, int(255*(1 - p))))
        te = wt("except")
        hx, hy = cx - 150, cy + 120
        if te is not None and t > te - 0.1:
            q2 = ease((t - te + 0.1)/0.4); lodge(d, hx, hy, 0.6, True); d.ellipse([hx - 70, hy - 110, hx + 70, hy + 30], outline=AMBER + (int(255*q2),), width=5)
            label(d, (hx, hy + 80), "HARRY TRUMAN", int(255*q2), AMBER, 30)
        typed(d, (W/2, 330), "EVACUATION ORDER", t - 0.1, 22, F(48, "t"), PAPER, "mm")
    elif i == 3:
        q = ease((t - 0.05)/0.45); paste_rot(img, CARD_HARRY, W/2 + 900*(1 - q), 620, -2, 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        if t > S[1][1] - 0.1:
            typed(d, (W/2, 1050), "\"YOU COULDN'T PULL ME OUT", t - S[1][1] - 0.5, 26, F(46, "t"), PAPER, "mm", False)
            typed(d, (W/2, 1120), "WITH A MULE TEAM.\"", t - S[1][1] - 1.4, 26, F(46, "t"), AMBER, "mm", False)
            d.text((W/2, 1200), "— HARRY TRUMAN, TO THE LONGVIEW DAILY NEWS", font=F(24, "t"), fill=GREY, anchor="mm")
    elif i == 4:
        d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 330), "SUNDAY · MAY 18 · 8:32 A.M.", t - 0.1, 22, F(46, "t"), AMBER, "mm")
        d.rectangle([60, 600, W - 60, 1200], fill=(232, 228, 216)); 
        for y in range(630, 1200, 60): d.line([(60, y), (W - 60, y)], fill=(200, 196, 186), width=1)
        te = wt("earthquake") or S[1][1]
        pts = []
        for k in range(320):
            x = 60 + k*3; tt = k/320*dur
            amp_ = 6 + (220*math.exp(-(tt - te - 0.2)*1.6) if tt > te else 0)
            pts.append((x, 900 + amp_*math.sin(k*1.7) * (1 if tt <= t else 0)))
        vis = [p for k, p in enumerate(pts) if k/320*dur <= t]
        if len(vis) > 1: d.line(vis, fill=(30, 30, 40), width=3)
        if t > te: R.stamp_slam(img, R.make_stamp("M 5.1", 120), W/2, 1320, t - te, -6, 0.9); amp = 14*max(0, 1 - (t - te)/0.6)
    elif i == 5:
        img = SKY.copy(); d = ImageDraw.Draw(img, "RGBA")
        ts = S[0][1]; c = ease((t - ts)/2.2) if t > ts else 0
        volcano(d, 560, 1380, 1.0, 1.0, c)
        lake(d, 1330); d.rectangle([0, 1430, W, H], fill=(8, 8, 10))
        if c > 0.55: ashcloud(img, 420, 1100, min(0.55, (c - 0.55)*1.2), t); d = ImageDraw.Draw(img, "RGBA")
        if t > S[1][1]: label(d, (W/2, 340), "LARGEST LANDSLIDE IN RECORDED HISTORY", 255, RED, 30)
        amp = 8*min(1, c)*(1 - c)*4
    elif i == 6:
        d = ImageDraw.Draw(img, "RGBA")
        radio(d, W/2, 820)
        typed(d, (W/2, 330), "6 MILES AWAY · COLDWATER II", t - 0.1, 24, F(44, "t"), AMBER, "mm")
        tv = wt("vancouver")
        if tv is not None and t > tv - 0.1:
            k = 1 + int((t - tv)*8) % 3
            for j in range(k): d.arc([W/2 + 60 - 60*(j + 1), 480 - 60*(j + 1), W/2 + 60 + 60*(j + 1), 480 + 60*(j + 1)], -60, 60, fill=AMBER, width=5)
            RR.text_c(d, (W/2, 1180), "\"VANCOUVER! VANCOUVER!", F(56, "p"), PAPER, stroke=6)
            if t > tv + 0.8: RR.text_c(d, (W/2, 1260), "THIS IS IT!\"", F(64, "p"), RED, stroke=6)
        tl = wt("last")
        if tl is not None and t > tl: R.stamp_slam(img, ST_LAST, W/2, 640, t - tl, -8, 0.9)
    elif i == 7:
        img = SKY.copy(); d = ImageDraw.Draw(img, "RGBA")
        q = ease((t - 0.2)/2.4)
        ashcloud(img, 760, 1000, 0.35 + 0.2*q, t); d = ImageDraw.Draw(img, "RGBA")
        d.rectangle([0, 1400, W, H], fill=(46, 42, 38))
        for k in range(38):
            x = 40 + k*27; base = 1400 - (k % 4)*6; fall = min(1, max(0, q*1.6 - (k/38)*0.6))
            ang = math.radians(90 - 82*fall); L = 230 + (k % 5)*30
            d.line([(x, base), (x - L*math.cos(ang), base - L*math.sin(ang))], fill=(120, 96, 66), width=9)
        label(d, (W/2, 520), "230 SQUARE MILES FLATTENED", int(255*ease((t - 0.6)/0.5)), AMBER, 32)
        tg = wt("gone")
        lodge(d, 330, 1390, 1.0, False, int(255*(1 - ease((t - (tg or 99) + 0.6)/0.6))) if tg else 255)
        if tg is not None and t > tg: label(d, (W/2, 420), "LODGE · LAKE · HARRY: GONE", 255, RED, 32)
    elif i == 8:
        img = SKY.copy(); d = ImageDraw.Draw(img, "RGBA")
        volcano(d, 300, 1060, 0.55, 0.0, 0.0, 255, (40, 40, 46)); volcano(d, 800, 1060, 0.55, 1.0, 1.0, 255, (40, 40, 46))
        d.rectangle([0, 1060, W, H], fill=(8, 8, 10))
        d.text((300, 1110), "BEFORE · 9,677 FT", font=F(28, "t"), fill=PAPER, anchor="mm"); d.text((800, 1110), "AFTER · 8,363 FT", font=F(28, "t"), fill=RED, anchor="mm")
        d.line([(100, 1060 - 451), (1000, 1060 - 451)], fill=AMBER + (160,), width=3)
        label(d, (W/2, 500), "−1,300 FT", 255, AMBER, 44)
        td = wt("died")
        if td is not None and t > td: R.stamp_slam(img, ST_57, W/2 + 230, 380, t - td, -8, 0.8)
        clip_anim(img, CLIP_NPR, t, S[1][1] + 0.9, dur - S[1][1] - 1.0, 1330, sc=0.7)
    elif i == 9:
        img = SKY.copy(); steam(img, 520, 700, t, 90)
        d = ImageDraw.Draw(img, "RGBA"); volcano(d, 560, 1380, 1.0, 1.0, 1.0); d.rectangle([0, 1380, W, H], fill=(8, 8, 10))
        ta = wt("again")
        if ta is not None and t > ta - 0.1: label(d, (W/2, 420), "USGS: LIKELY TO ERUPT AGAIN", int(255*ease((t - ta + 0.1)/0.4)), RED, 34)
        clip_anim(img, CLIP_CBS, t, 0.3, dur - 0.4, 1280, sc=0.8)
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
