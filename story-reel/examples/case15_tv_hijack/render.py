"""Case #15 — Chicago TV signal hijacking, Nov 22, 1987. Uses story-reel/reel_base.py.
The intruder is drawn as a generic masked silhouette (not the TV character he imitated)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import reel_base as B
from reel_base import W, H, F, ease, eob, paste_rot, typed, RED, AMBER, PAPER, INK, GREY, GREEN, BLUE, R, wt, sent, TL, ST, DUR
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
B.setup(15, r"\d|hijacked|nobody|mask|grin|buzz|gone|done|voice|rants|stop|vanishes|FBI|FCC|jail|never|caught|who|towers",
        r"hijacked|mask|never|caught|jail")
ROOM = B.sky((14, 12, 18), (34, 28, 30)); NIGHT = B.sky((8, 10, 22), (30, 26, 44))
def intruder(w, h, t, sound=False):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    n = 14; ph = t*3.0
    for k in range(n):
        x0 = w*k/n; sh = 0.5 + 0.5*math.sin(ph + k*0.9)
        d.rectangle([x0, 0, x0 + w/n, h], fill=(int(60 + 120*sh), int(60 + 110*sh), int(70 + 120*sh)))
    cx, cy = w/2 + 8*math.sin(t*5), h*0.56
    d.ellipse([cx - w*0.17, cy - h*0.36, cx + w*0.17, cy + h*0.14], fill=(18, 18, 20)); d.rectangle([cx - w*0.2, cy + h*0.1, cx + w*0.2, h], fill=(18, 18, 20))
    d.rounded_rectangle([cx - w*0.15, cy - h*0.16, cx + w*0.15, cy - h*0.06], radius=10, fill=(4, 4, 6), outline=(90, 90, 100), width=3)
    if sound:
        for j in range(3): r = 30 + j*26 + (t*60 % 26); d.arc([w*0.86 - r, h*0.2 - r, w*0.86 + r, h*0.2 + r], -50, 50, fill=(255, 255, 255), width=4)
    return im
def newscast(w, h, t, chan="9", show="NEWS · SPORTS"):
    im = Image.new("RGBA", (w, h), (20, 40, 80, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, h*0.72, w, h], fill=(10, 20, 50)); d.text((30, h*0.8), show, font=F(int(h*0.08), "p"), fill=PAPER)
    d.ellipse([w*0.38, h*0.18, w*0.62, h*0.5], fill=(40, 46, 60)); d.rectangle([w*0.32, h*0.46, w*0.68, h*0.72], fill=(40, 46, 60))
    d.text((w - 30, 30), f"CH {chan}", font=F(int(h*0.08), "t"), fill=PAPER, anchor="ra")
    return im
def glitch(img_s, f, k):
    if k <= 0: return img_s
    n = B.static_noise(img_s.width, img_s.height, f, 1.0); return Image.blend(img_s.convert("RGBA"), n, min(1, k))
def tv(img, inner, a=255): B.crt(img, (130, 470, 950, 1080), inner, a)
def skyline(d, base):
    rs = np.random.RandomState(5); x = 0
    while x < W:
        w_ = int(rs.uniform(50, 120)); h_ = int(rs.uniform(150, 450)); d.rectangle([x, base - h_, x + w_, base], fill=(22, 22, 30))
        for yy in range(base - h_ + 20, base - 10, 36):
            for xx in range(x + 8, x + w_ - 10, 24):
                if rs.rand() < 0.5: d.rectangle([xx, yy, xx + 8, yy + 12], fill=(230, 200, 120))
        x += w_ + 4
    d.rectangle([700, base - 760, 780, base], fill=(16, 16, 22)); d.rectangle([724, base - 880, 732, base - 760], fill=(16, 16, 22)); d.rectangle([748, base - 880, 756, base - 760], fill=(16, 16, 22))
CARD_F = R.make_card("CASE FILE · NOV 22, 1987", [("CRIME", "BROADCAST SIGNAL INTRUSION"), ("PENALTY", "UP TO $100,000 + 1 YEAR"), ("INVESTIGATED BY", "FBI · FCC")], w=840, h=460)
CLIP_TRIB = R.make_clipping("CHICAGO TRIBUNE", "NOV 24, 1987", "A powerful video prankster could become Max Jailroom")
ST_NEVER = R.make_stamp("NEVER CAUGHT", 100); ST_UNS = R.make_stamp("UNSOLVED", 120)
def chan_now(i, t):
    if i <= 1: return ("CH 9", False)
    if i == 2: return ("HIJACKED", True)
    if i == 3: return ("CH 9", False)
    if i == 5: return ("HIJACKED", True) if t > (wt(5, "mask") or 99) - 0.3 else ("CH 11", False)
    if i == 6: return ("HIJACKED", True)
    return ("OFF AIR", False) if i == 7 else ("UNSOLVED", True)
def counter(img, i, t):
    v, hot = chan_now(i, t); B.counter_chip(img, "SIGNAL", v, hot)
def scene(i, t, f):
    S = TL[i]["sents"]; dur = DUR[i]; amp = 0; w = lambda word, n=0: wt(i, word, n)
    img = ROOM.copy(); d = ImageDraw.Draw(img, "RGBA")
    if i == 0:
        tv(img, lambda W_, H_: glitch(intruder(W_, H_, t), f, 0.12 + 0.18*abs(math.sin(t*7)))); d = ImageDraw.Draw(img, "RGBA")
        B.text_c(d, (W/2, 320), "TWO TV STATIONS", F(66, "p"), PAPER, 6); B.text_c(d, (W/2, 400), "HIJACKED IN ONE NIGHT", F(66, "p"), RED, 6)
        tn = w("nobody")
        if tn is not None and t > tn: R.stamp_slam(img, ST_UNS, W/2, 1250, t - tn, -8, 0.9); amp = 12*max(0, 1 - (t - tn)/0.5)
    elif i == 1:
        img = NIGHT.copy(); d = ImageDraw.Draw(img, "RGBA"); skyline(d, 1300)
        for j in range(3): r = 60 + j*60 + (t*80 % 60); d.arc([740 - r, 420 - r, 740 + r, 420 + r], 200, 340, fill=(200, 220, 255, 150), width=4)
        typed(d, (W/2, 330), "SUN · NOV 22, 1987 · 9:14 P.M.", t - 0.1, 24, F(42, "t"), AMBER, "mm")
        q = ease((t - 1.4)/0.5); B.crt(img, (300, 1040, 780, 1330), lambda W_, H_: newscast(W_, H_, t), int(255*q)) if q > 0 else None
    elif i == 2:
        tc = w("cuts") or 0.6; tm = w("mask") or S[1][1]
        if t < tc: tv(img, lambda W_, H_: newscast(W_, H_, t))
        elif t < tm: tv(img, lambda W_, H_: B.static_noise(W_, H_, f))
        else: tv(img, lambda W_, H_: glitch(intruder(W_, H_, t), f, 0.15 if int(t*5) % 4 else 0.5))
        d = ImageDraw.Draw(img, "RGBA")
        if t >= tc: amp = 8*max(0, 1 - (t - tc)/0.4)
        tb = w("buzz")
        if tb is not None and t > tb: B.label(d, (W/2, 360), "NO VOICE · JUST A BUZZ", int(255*ease((t - tb)/0.3)), PAPER, 34)
        elif t > tm: B.label(d, (W/2, 360), "A MAN IN A MASK", 255, RED, 38)
    elif i == 3:
        tg = w("gone") or S[0][2] - 0.4
        if t < tg: tv(img, lambda W_, H_: glitch(intruder(W_, H_, t), f, 0.25 + 0.55*min(1, t/max(0.5, tg))))
        else: tv(img, lambda W_, H_: newscast(W_, H_, t))
        d = ImageDraw.Draw(img, "RGBA")
        if t < S[1][1]: B.label(d, (W/2, 360), "ENGINEERS SWITCH FREQUENCY", 255, PAPER, 32)
        else:
            typed(d, (W/2, 1230), "\"WELL, IF YOU'RE WONDERING", t - S[1][1] - 0.4, 28, F(40, "t"), PAPER, "mm", False)
            typed(d, (W/2, 1290), "WHAT'S HAPPENED... SO AM I.\"", t - S[1][1] - 1.5, 28, F(40, "t"), AMBER, "mm", False)
            d.text((W/2, 1350), "— WGN SPORTSCASTER, ON AIR", font=F(24, "t"), fill=GREY, anchor="mm")
    elif i == 4:
        tv(img, lambda W_, H_: B.static_noise(W_, H_, f, 0.6)); d = ImageDraw.Draw(img, "RGBA")
        B.text_c(d, (W/2, 360), "BUT HE WASN'T DONE", F(76, "p"), RED, 7); amp = 6 if t < 0.4 else 0
    elif i == 5:
        tm = w("mask") or S[1][1]
        if t < tm - 0.2: tv(img, lambda W_, H_: newscast(W_, H_, t, "11", "SCI-FI RERUN"))
        else: tv(img, lambda W_, H_: glitch(intruder(W_, H_, t, t > (w("voice") or 99)), f, 0.15))
        d = ImageDraw.Draw(img, "RGBA"); typed(d, (W/2, 330), "2 HOURS LATER · CHANNEL 11", t - 0.1, 24, F(42, "t"), AMBER, "mm")
        tv_ = w("voice")
        if tv_ is not None and t > tv_: B.label(d, (W/2, 420), "THIS TIME: WITH SOUND", int(255*ease((t - tv_)/0.3)), RED, 34); amp = 10*max(0, 1 - (t - tv_)/0.4)
    elif i == 6:
        tv(img, lambda W_, H_: glitch(intruder(W_, H_, t, True), f, 0.1 + 0.2*abs(math.sin(t*3)))); d = ImageDraw.Draw(img, "RGBA")
        tstop = S[1][1]; secs = min(90, int(90*t/max(1, dur - 0.3)))
        B.digits(d, (W/2, 340), f"0:{secs:02d}" if secs < 60 else f"1:{secs - 60:02d}", 100, RED)
        if t > tstop - 0.2: B.label(d, (W/2, 1230), "THE STATION CAN'T STOP HIM", int(255*ease((t - tstop + 0.2)/0.3)), RED, 34)
        else: B.label(d, (W/2, 1230), "RANTS · HUMS · MOCKS A SODA SLOGAN", 255, PAPER, 30)
    elif i == 7:
        q = ease((t - 0.3)/0.6)
        def off(W_, H_):
            im = Image.new("RGBA", (W_, H_), (0, 0, 0, 255)); dd = ImageDraw.Draw(im)
            if q < 1: hh = max(4, H_*(1 - q)); dd.rectangle([0, H_/2 - hh/2, W_, H_/2 + hh/2], fill=(240, 240, 255))
            elif t < 1.4: dd.ellipse([W_/2 - 10, H_/2 - 10, W_/2 + 10, H_/2 + 10], fill=(240, 240, 255))
            return im
        tv(img, off); d = ImageDraw.Draw(img, "RGBA"); B.label(d, (W/2, 360), "GONE", int(255*ease((t - 0.8)/0.3)), PAPER, 44)
    elif i == 8:
        B.slide_in(img, CARD_F, t, 0.1, W/2, 700, -2, 1.0); d = ImageDraw.Draw(img, "RGBA")
        tc = w("caught")
        if tc is not None and t > tc - 0.3: R.stamp_slam(img, ST_NEVER, W/2, 1100, t - tc + 0.3, -8, 0.95); amp = 14*max(0, 1 - (t - tc + 0.3)/0.5)
    elif i == 9:
        if t < S[1][1] - 0.1:
            B.text_c(d, (W/2, 760), "AND HERE'S THE PART", F(56, "p"), AMBER, 6); B.text_c(d, (W/2, 840), "THAT GETS ME", F(56, "p"), AMBER, 6)
        else:
            img = NIGHT.copy(); d = ImageDraw.Draw(img, "RGBA")
            d.rectangle([90, 900, 330, 1180], fill=(40, 40, 52)); d.text((210, 1220), "TV STUDIO", font=F(28, "t"), fill=PAPER, anchor="mm")
            d.rectangle([800, 560, 880, 1180], fill=(40, 40, 52)); d.text((840, 1220), "TRANSMITTER", font=F(28, "t"), fill=PAPER, anchor="mm")
            d.line([(330, 920), (800, 620)], fill=(120, 200, 255, 200), width=6)
            q = ease((t - S[1][1] - 0.6)/0.8); d.ellipse([440 - 50, 380 - 30, 440 + 50, 380 + 30], outline=RED + (int(255*q),), width=6)
            d.line([(440, 380), (440 + (800 - 440)*q, 380 + (620 - 380)*q)], fill=RED + (int(255*q),), width=12)
            B.label(d, (W/2, 330), "A STRONGER SIGNAL TAKES OVER THE LINK", int(255*q), RED, 28)
            ta = w("almost") or S[2][1]
            B.clip_anim(img, CLIP_TRIB, t, ta - 0.2, dur - ta + 0.1, 1340, 0.75)
    elif i == 10:
        tv(img, lambda W_, H_: glitch(intruder(W_, H_, t), f, 0.25)); d = ImageDraw.Draw(img, "RGBA")
        B.text_c(d, (W/2, 770), "?", F(260, "p"), AMBER, 8)
        B.cta(d, t, w("mask"), "WHO WAS IT? COMMENT")
        B.sources(d, "Sources: Chicago Tribune, Chicago Sun-Times, AP, Vice/Motherboard, WTTW · Illustrations")
    return img, amp
B.main(scene, counter)
