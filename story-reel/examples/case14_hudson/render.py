"""Case #14 — US Airways Flight 1549, Jan 15, 2009. Uses story-reel/reel_base.py."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import reel_base as B
from reel_base import W, H, F, ease, eob, paste_rot, typed, RED, AMBER, PAPER, INK, GREY, GREEN, ICE, R, wt, sent, TL, ST, DUR
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
B.setup(14, r"\d|engines|died|minutes|birds|geese|quiet|aircraft|Hudson|brace|impact|freezing|glides|survive|lived|river|calm",
        r"died|birds|geese|brace|impact|freezing")
DAYSKY = B.sky((96, 118, 140), (176, 176, 170)); GREYSKY = B.sky((70, 80, 92), (130, 134, 136))
rs = np.random.RandomState(14)
SKYLINE = []
x = 0
while x < W:
    w_ = int(rs.uniform(40, 110)); h_ = int(rs.uniform(120, 520)); SKYLINE.append((x, w_, h_)); x += w_ + int(rs.uniform(0, 8))
def skyline(d, base, col=(54, 60, 70), a=255):
    for (x, w_, h_) in SKYLINE:
        d.rectangle([x, base - h_, x + w_, base], fill=col + (a,))
        for yy in range(base - h_ + 20, base - 10, 34):
            for xx in range(x + 8, x + w_ - 10, 22): d.rectangle([xx, yy, xx + 8, yy + 12], fill=(200, 200, 170, int(a*0.35)))
def river(img, y0, t, col=(48, 66, 80)):
    d = ImageDraw.Draw(img, "RGBA"); d.rectangle([0, y0, W, H], fill=col + (255,))
    for k in range(12):
        yy = y0 + 20 + k*34; d.line([(x, yy + 5*math.sin(x/55 + t*1.3 + k)) for x in range(0, W + 20, 20)], fill=(110, 140, 160, 90), width=2)
def plane(img, cx, cy, ang=0, s=1.0, smoke=0.0, t=0.0, on_water=False):
    p = Image.new("RGBA", (620, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle([40, 100, 560, 150], radius=26, fill=(226, 228, 232)); d.polygon([(560, 100), (600, 118), (560, 150)], fill=(200, 204, 210))
    d.polygon([(70, 102), (30, 30), (80, 30), (140, 102)], fill=(40, 60, 110)); d.polygon([(220, 128), (330, 128), (250, 230), (200, 230)], fill=(196, 200, 206))
    d.rounded_rectangle([250, 170, 320, 200], radius=12, fill=(120, 124, 130))
    for k in range(10): d.ellipse([170 + k*34, 112, 182 + k*34, 124], fill=(40, 50, 70))
    d.rectangle([40, 128, 560, 134], fill=(40, 60, 110))
    paste_rot(img, p, cx, cy, ang, s)
    if smoke > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        for k in range(10):
            r = (20 + k*12)*s; xx = cx - 30*s - k*28*s - 10*math.sin(t*3 + k); yy = cy + 50*s + k*6*s
            dl.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(70, 70, 74, int(160*smoke*(1 - k/10))))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8)))
def geese(d, t, x0, y0, n=14, s=1.0):
    for k in range(n):
        gx = x0 - t*260 + (k % 5)*60 + (k // 5)*40; gy = y0 + (k % 5)*26 + 12*math.sin(t*6 + k)
        wing = 14*s*math.sin(t*12 + k)
        d.line([(gx - 26*s, gy - wing), (gx, gy), (gx + 26*s, gy - wing)], fill=(20, 20, 24), width=int(5*s))
def gauge(d, cx, cy, r, v, lab):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(16, 16, 18), outline=(120, 120, 120), width=6)
    for k in range(11): a = math.radians(-220 + k*26); d.line([(cx + (r - 26)*math.cos(a), cy + (r - 26)*math.sin(a)), (cx + (r - 8)*math.cos(a), cy + (r - 8)*math.sin(a))], fill=PAPER, width=4)
    a = math.radians(-220 + 260*v); d.line([(cx, cy), (cx + (r - 30)*math.cos(a), cy + (r - 30)*math.sin(a))], fill=RED if v < 0.2 else GREEN, width=8)
    d.text((cx, cy + r*0.55), lab, font=F(28, "t"), fill=PAPER, anchor="mm"); d.text((cx, cy + r + 36), f"{int(v*100)}%", font=F(40, "p"), fill=RED if v < 0.2 else GREEN, anchor="mm")
def nymap(d, t, pos, xa=0.0, xb=0.0):
    d.rectangle([60, 440, 1020, 1300], fill=(36, 40, 34)); d.polygon([(470, 440), (560, 440), (560, 1300), (430, 1300)], fill=(40, 70, 100))
    d.polygon([(560, 1000), (1020, 860), (1020, 1300), (560, 1300)], fill=(46, 48, 42)); d.polygon([(560, 860), (1020, 700), (1020, 760), (600, 920)], fill=(40, 70, 100))
    pts = {"LAGUARDIA": (860, 700), "TETERBORO": (300, 560)}
    for nm, (x, y) in pts.items():
        d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=AMBER); d.text((x, y - 44), nm, font=F(30, "t"), fill=PAPER, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((500, 1240), "HUDSON RIVER", font=F(28, "t"), fill=(180, 210, 230), anchor="mm")
    px, py = pos; d.polygon([(px, py - 26), (px - 18, py + 18), (px + 18, py + 18)], fill=PAPER)
    for q, (nm, (x, y)) in zip((xa, xb), pts.items()):
        if q > 0:
            d.line([(px, py), (px + (x - px)*q, py + (y - py)*q)], fill=AMBER, width=5)
            if q >= 1: d.line([(x - 40, y - 40), (x + 40, y + 40)], fill=RED, width=10); d.line([(x - 40, y + 40), (x + 40, y - 40)], fill=RED, width=10)
def boat(d, x, y, s=1.0):
    d.polygon([(x - 90*s, y), (x + 90*s, y), (x + 70*s, y + 36*s), (x - 70*s, y + 36*s)], fill=(230, 230, 230)); d.rectangle([x - 50*s, y - 40*s, x + 40*s, y], fill=(200, 60, 50))
CARD_C = R.make_card("FLIGHT 1549 · COCKPIT", [("CAPTAIN", "CHESLEY \"SULLY\" SULLENBERGER"), ("FIRST OFFICER", "JEFFREY SKILES"), ("ON BOARD", "155 PEOPLE")], w=840, h=460)
CLIP_UPI = R.make_clipping("UPI", "JAN 15, 2009", "All rescued from Hudson River plane crash")
ST_BIRD = R.make_stamp("BIRD STRIKE", 104); ST_ALL = R.make_stamp("ALL 155 SURVIVED", 84); ST_BRACE = R.make_stamp("BRACE FOR IMPACT", 84)
def alt_now(i, t):
    T = ST[i] + t; t1 = ST[1]; tb = ST[2] + (wt(2, "birds") or sent(2, 1)[1]); tw = ST[8] + (wt(8, "glides") or sent(8, 0)[2] - 1.0)
    if i == 0: return None
    if T < tb: return int(2800*ease((T - t1)/max(1, tb - t1)))
    if T < tw + 1.5: return int(2800*(1 - (T - tb)/max(1, tw + 1.5 - tb)))
    return 0
def counter(img, i, t):
    a = alt_now(i, t); hot = a is not None and ST[i] + t > ST[2] + (wt(2, "birds") or 99)
    B.counter_chip(img, "ALTITUDE", "-- FT" if a is None else f"{a:,} FT", hot)
def scene(i, t, f):
    S = TL[i]["sents"]; dur = DUR[i]; amp = 0; w = lambda word, n=0: wt(i, word, n)
    img = R.BG.copy().convert("RGBA"); d = ImageDraw.Draw(img, "RGBA")
    if i == 0:
        img = GREYSKY.copy(); d = ImageDraw.Draw(img, "RGBA"); skyline(d, 1200); river(img, 1200, t)
        plane(img, 600 - 40*t, 740 + 10*t, 6, 0.95, 1.0, t); d = ImageDraw.Draw(img, "RGBA")
        B.text_c(d, (W/2, 330), "BOTH ENGINES: OUT", F(74, "p"), RED, 7)
        tp = w("people") or S[1][2] - 0.5
        if t > tp - 0.8: B.label(d, (W/2, 430), "~3½ MINUTES · 155 PEOPLE", int(255*ease((t - tp + 0.8)/0.3)), AMBER, 36)
    elif i == 1:
        img = DAYSKY.copy(); d = ImageDraw.Draw(img, "RGBA"); skyline(d, 1300, (90, 96, 104)); d.rectangle([0, 1300, W, H], fill=(60, 62, 60))
        q = ease((t - 0.3)/max(1, dur - 0.6)); plane(img, 200 + 600*q, 1240 - 600*q, -14*min(1, q*4), 0.8); d = ImageDraw.Draw(img, "RGBA")
        typed(d, (W/2, 330), "JAN 15, 2009 · LAGUARDIA · 3:25 P.M.", t - 0.1, 26, F(40, "t"), AMBER, "mm")
        B.slide_in(img, CARD_C, t, 1.4, W/2, 640, -2, 0.7)
    elif i == 2:
        img = DAYSKY.copy(); d = ImageDraw.Draw(img, "RGBA")
        tb = w("birds") or S[1][1]; plane(img, 380, 820, -8, 1.0, ease((t - tb - 0.5)/0.5) if t > tb + 0.5 else 0, t); d = ImageDraw.Draw(img, "RGBA")
        geese(d, max(0, t - 0.4), 1250, 700, 15, 1.1)
        if t > tb: B.flash(img, t, tb + 0.5, 0.3, 200); R.stamp_slam(img, ST_BIRD, W/2, 1220, t - tb, -7, 0.95); amp = 16*max(0, 1 - (t - tb - 0.5)/0.6) if t > tb + 0.5 else 0
        B.label(d, (W/2, 340), "~2,800 FEET", 255, PAPER, 36)
    elif i == 3:
        v = max(0.0, 0.9 - ease(t/0.8)*0.9); gauge(d, 300, 760, 200, v, "ENGINE 1"); gauge(d, 780, 760, 200, v, "ENGINE 2")
        ta = w("aircraft") or S[1][1]
        if t > S[1][1] - 0.1: B.text_c(d, (W/2, 1200), "\"MY AIRCRAFT.\"", F(84, "p"), AMBER, 7); d.text((W/2, 1290), "— CAPT. SULLENBERGER", font=F(28, "t"), fill=GREY, anchor="mm")
        if t < S[1][1] - 0.1: B.text_c(d, (W/2, 340), "SILENCE", F(70, "p"), PAPER, 6)
    elif i == 4:
        tl = w("laguardia") or 1.4; tt = w("teterboro") or 2.2; tk = w("make") or S[1][2] - 0.4
        nymap(d, t, (620, 900), ease((t - tl)/0.6) if t > tl else 0, ease((t - tt)/0.6) if t > tt else 0)
        if t > tk: B.label(d, (W/2, 360), "TOO FAR", int(255*ease((t - tk)/0.3)), RED, 44)
        else: B.label(d, (W/2, 360), "ATC: RUNWAYS AVAILABLE", 255, PAPER, 34)
    elif i == 5:
        nymap(d, t, (520 - 20*t, 900 + 30*t)); B.text_c(d, (W/2, 330), "\"WE'RE GOING TO BE", F(76, "p"), PAPER, 7); B.text_c(d, (W/2, 420), "IN THE HUDSON.\"", F(76, "p"), AMBER, 7)
    elif i == 6:
        img = B.sky((20, 22, 26), (40, 42, 46)); d = ImageDraw.Draw(img, "RGBA")
        for r_ in range(5):
            y = 700 + r_*130; s = 1 - r_*0.08
            for c in range(4):
                x = 180 + c*240 + (60 if c > 1 else 0)
                d.rounded_rectangle([x - 90*s, y - 120*s, x + 90*s, y + 40*s], radius=20, fill=(60, 70, 110)); d.ellipse([x - 34*s, y - 160*s + 40*ease((t - 0.8)/0.4)*s, x + 34*s, y - 92*s + 40*ease((t - 0.8)/0.4)*s], fill=(20, 20, 22))
        tb = w("brace") or S[0][2] - 1.0
        if t > tb: R.stamp_slam(img, ST_BRACE, W/2, 420, t - tb, -6, 0.95); amp = 10*max(0, 1 - (t - tb)/0.5)
        if int(t*4) % 2 == 0 and t > tb: img.alpha_composite(Image.new("RGBA", img.size, (255, 0, 0, 30)))
    elif i == 7:
        img = GREYSKY.copy(); d = ImageDraw.Draw(img, "RGBA"); skyline(d, 1000, (70, 76, 84)); river(img, 1000, t, (60, 84, 100))
        for k, (x, v, lab, col) in enumerate([(300, 41, "WATER 41°F", ICE), (780, 21, "AIR BELOW FREEZING", RED)]):
            q = ease((t - 0.2 - k*1.2)/0.5)
            d.rounded_rectangle([x - 40, 420, x + 40, 900], radius=40, fill=(240, 240, 240, int(255*q))); d.ellipse([x - 70, 860, x + 70, 1000], fill=col + (int(255*q),))
            d.rectangle([x - 18, 900 - 400*v/100*q, x + 18, 920], fill=col + (int(255*q),)); B.label(d, (x, 1080), lab, int(255*q), col, 30)
    elif i == 8:
        img = GREYSKY.copy(); d = ImageDraw.Draw(img, "RGBA"); skyline(d, 1100, (70, 76, 84)); river(img, 1100, t)
        tg = w("glides") or S[0][2] - 1.2; q = ease((t - tg + 0.8)/2.0) if t > tg - 0.8 else 0
        plane(img, 260 + 520*q, 640 + 450*q, 6 - 6*q, 0.9, 0.6*(1 - q), t); d = ImageDraw.Draw(img, "RGBA")
        if q > 0.95:
            for k in range(3): r = 60 + k*60 + (t - tg - 1.2)*80; d.ellipse([780 - r, 1110 - r*0.2, 780 + r, 1110 + r*0.2], outline=(230, 240, 250, int(max(0, 200 - k*60))), width=4)
        B.label(d, (W/2, 360), "~3½ MINUTES AFTER THE BIRDS", 255, AMBER, 32)
    elif i == 9:
        img = GREYSKY.copy(); d = ImageDraw.Draw(img, "RGBA"); skyline(d, 900, (70, 76, 84)); river(img, 900, t)
        plane(img, W/2, 1010, 0, 1.0, 0, t); d = ImageDraw.Draw(img, "RGBA")
        for k in range(18): d.ellipse([400 + k*14, 1045 + (k % 2)*6, 410 + k*14, 1058 + (k % 2)*6], fill=(250, 200, 80))
        for k, (x0, x1) in enumerate([(-200, 200), (1300, 870), (-300, 140)]):
            q = ease((t - 0.3 - k*0.5)/1.6); boat(d, x0 + (x1 - x0)*q, 1140 + k*60, 0.9)
        ts = w("survive") or S[1][1]
        if t > ts: R.stamp_slam(img, ST_ALL, W/2, 560, t - ts, -6, 0.95)
        B.clip_anim(img, CLIP_UPI, t, 0.2, max(0.5, (ts if t > 0 else 1) - 0.4), 560, 0.75)
    elif i == 10:
        tr = w("river") or S[2][1]
        if t < S[1][1] - 0.1:
            B.text_c(d, (W/2, 760), "AND HERE'S THE PART", F(56, "p"), AMBER, 6); B.text_c(d, (W/2, 840), "THAT GETS ME", F(56, "p"), AMBER, 6)
        elif t < tr - 0.4:
            d.text((W/2, 400), "NTSB SIMULATIONS: RETURN TO LAGUARDIA", font=F(30, "t"), fill=PAPER, anchor="mm")
            for k, (lab, ok, y) in enumerate([("IMMEDIATE TURN", "SOMETIMES MADE IT", 560), ("TURN AFTER 35 SEC", "DID NOT MAKE IT", 820)]):
                q = ease((t - S[1][1] - 0.3 - k*0.9)/0.5)
                d.rounded_rectangle([120, y, 960, y + 180], radius=20, fill=(20, 20, 24, int(255*q)), outline=(GREEN if k == 0 else RED) + (int(255*q),), width=5)
                d.text((160, y + 55), lab, font=F(40, "p"), fill=PAPER + (int(255*q),), anchor="lm"); d.text((160, y + 125), ok, font=F(34, "t"), fill=(GREEN if k == 0 else RED) + (int(255*q),), anchor="lm")
        else:
            img = GREYSKY.copy(); d = ImageDraw.Draw(img, "RGBA"); skyline(d, 900, (70, 76, 84)); river(img, 900, t); plane(img, W/2, 1010, 0, 1.0, 0, t); d = ImageDraw.Draw(img, "RGBA")
            B.text_c(d, (W/2, 420), "HE CHOSE THE RIVER", F(70, "p"), AMBER, 7)
            tl = w("lived")
            if tl is not None and t > tl: B.text_c(d, (W/2, 520), "EVERYONE LIVED", F(60, "p"), GREEN, 6)
    elif i == 11:
        img = B.sky((30, 34, 50), (90, 70, 70)); d = ImageDraw.Draw(img, "RGBA"); skyline(d, 950, (40, 44, 54)); river(img, 950, t, (30, 44, 60))
        plane(img, W/2, 1060, 0, 0.9, 0, t); d = ImageDraw.Draw(img, "RGBA")
        B.cta(d, t, w("seat"), "WOULD YOU STAY CALM? COMMENT")
        B.sources(d, "Sources: NTSB report AAR-10-03, FAA, CBS News, NPR, Smithsonian, UPI · Illustrations")
    return img, amp
B.main(scene, counter)
