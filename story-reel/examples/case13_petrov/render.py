"""Case #13 — Stanislav Petrov, Sept 26, 1983. Uses story-reel/reel_base.py."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import reel_base as B
from reel_base import W, H, F, ease, eob, paste_rot, typed, RED, AMBER, PAPER, INK, GREY, GREEN, R, wt, sent, TL, ST, DUR
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
B.setup(13, r"\d|nuclear|missile|minutes|world|siren|launch|five|wrong|radar|nothing|false|alarm|waits|sunlight|clouds|medal|reprimanded|gut|computer",
        r"nuclear|missile|launch|war|ends|reprimanded")
BUNKER = B.sky((10, 12, 10), (26, 24, 20))
def console(d, y0=1180):
    d.rectangle([0, y0, W, H], fill=(34, 32, 28)); d.rectangle([0, y0, W, y0 + 14], fill=(70, 64, 56))
    for k in range(14):
        x = 70 + k*70; c = [(200, 40, 40), (230, 180, 60), (60, 170, 90)][k % 3]
        d.ellipse([x - 14, y0 + 50, x + 14, y0 + 78], fill=c); d.rectangle([x - 20, y0 + 110, x + 20, y0 + 140], fill=(60, 58, 52))
def screen_launch(blink, n=0):
    def inner(w, h):
        im = Image.new("RGBA", (w, h), (90, 0, 0, 255) if blink else (40, 0, 0, 255)); d = ImageDraw.Draw(im)
        d.text((w/2, h*0.42), "LAUNCH", font=F(int(h*0.32), "p"), fill=(255, 220, 220) if blink else (200, 60, 60), anchor="mm")
        if n: d.text((w/2, h*0.78), f"MISSILES: {n}", font=F(int(h*0.11), "t"), fill=(255, 200, 200), anchor="mm")
        return im
    return inner
def screen_text(lines, bg=(8, 22, 12), col=(120, 255, 160)):
    def inner(w, h):
        im = Image.new("RGBA", (w, h), bg + (255,)); d = ImageDraw.Draw(im)
        for k, s in enumerate(lines): d.text((40, 40 + k*int(h*0.16)), s, font=F(int(h*0.11), "t"), fill=col)
        return im
    return inner
def radar(img, cx, cy, r, t, blips=0, empty=False, label_txt="SATELLITE WARNING"):
    d = ImageDraw.Draw(img, "RGBA"); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(6, 22, 12), outline=(60, 160, 90), width=5)
    for k in (0.33, 0.66): d.ellipse([cx - r*k, cy - r*k, cx + r*k, cy + r*k], outline=(30, 90, 50), width=2)
    d.line([(cx - r, cy), (cx + r, cy)], fill=(30, 90, 50), width=2); d.line([(cx, cy - r), (cx, cy + r)], fill=(30, 90, 50), width=2)
    a = t*2.2; d.line([(cx, cy), (cx + r*math.cos(a), cy + r*math.sin(a))], fill=(120, 255, 160), width=4)
    for k in range(blips):
        bx = cx - r*0.6 + k*r*0.3; by = cy - r*0.62 + (k % 2)*30
        d.ellipse([bx - 14, by - 14, bx + 14, by + 14], fill=RED); d.line([(bx, by), (bx + 20, by + 60)], fill=RED + (150,), width=3)
    d.text((cx, cy + r + 40), label_txt, font=F(28, "t"), fill=(120, 255, 160), anchor="mm")
    if empty: d.text((cx, cy), "NO CONTACT", font=F(52, "p"), fill=(120, 255, 160), anchor="mm")
def phone(d, cx, cy, lift=0.0):
    d.rounded_rectangle([cx - 160, cy, cx + 160, cy + 150], radius=30, fill=(150, 30, 30), outline=(220, 200, 180), width=5)
    d.ellipse([cx - 60, cy + 30, cx + 60, cy + 130], outline=(240, 220, 200), width=6)
    y = cy - 40 - 120*lift
    d.rounded_rectangle([cx - 190, y, cx + 190, y + 50], radius=25, fill=(170, 36, 36)); d.ellipse([cx - 210, y - 20, cx - 130, y + 60], fill=(170, 36, 36)); d.ellipse([cx + 130, y - 20, cx + 210, y + 60], fill=(170, 36, 36))
CARD_P = R.make_card("LT. COL. STANISLAV PETROV", [("AGE", "44"), ("POST", "SERPUKHOV-15 BUNKER"), ("WATCHING", "OKO SATELLITE SYSTEM")], w=820, h=460)
CARD_K = R.make_card("SEPT 1, 1983", [("SHOT DOWN", "KOREAN AIR FLIGHT 007"), ("BY", "SOVIET MILITARY"), ("KILLED", "269 PEOPLE")], w=780, h=440)
CARD_A = R.make_card("AFTERWARD", [("MEDAL", "NONE"), ("REPRIMANDED FOR", "PAPERWORK"), ("STORY MADE PUBLIC", "1998")], w=780, h=440)
CLIP_NYT = R.make_clipping("THE NEW YORK TIMES", "SEPT 18, 2017", "Stanislav Petrov, Soviet Officer Who Helped Avert Nuclear War, Is Dead at 77")
ST_FALSE = R.make_stamp("FALSE ALARM", 104); ST_WAR = R.make_stamp("NUCLEAR WAR?", 96); ST_REP = R.make_stamp("REPRIMANDED", 96)
def missiles_now(i, t):
    if i < 3: return 0
    if i == 3:
        a = wt(3, "one") or 0.3; b = wt(3, "five") or sent(3, 1)[2]
        if t < a: return 0
        if t < sent(3, 1)[1]: return 1
        return min(5, 1 + int(4*ease((t - sent(3, 1)[1])/max(0.4, b - sent(3, 1)[1]))))
    if i < 8: return 5
    return 0
def counter(img, i, t):
    n = missiles_now(i, t)
    B.counter_chip(img, "INCOMING", f"{n} MISSILES" if i < 8 else "0 · FALSE", n > 0)
def scene(i, t, f):
    S = TL[i]["sents"]; dur = DUR[i]; amp = 0; w = lambda word, n=0: wt(i, word, n)
    img = R.BG.copy().convert("RGBA"); d = ImageDraw.Draw(img, "RGBA")
    if i == 0:
        img = BUNKER.copy(); d = ImageDraw.Draw(img, "RGBA"); console(d)
        B.crt(img, (150, 470, 930, 1010), screen_launch(int(t*3) % 2 == 0, 5)); d = ImageDraw.Draw(img, "RGBA")
        B.text_c(d, (W/2, 320), "1983 · A COMPUTER SAID:", F(44, "t"), PAPER, 4); B.text_c(d, (W/2, 390), "NUCLEAR ATTACK", F(70, "p"), RED, 7)
        tm = w("minutes")
        if tm is not None and t > tm: B.label(d, (W/2, 1120), "MINUTES TO DECIDE", int(255*ease((t - tm)/0.3)), AMBER, 40)
        if int(t*3) % 2 == 0: img.alpha_composite(Image.new("RGBA", img.size, (255, 0, 0, 26)))
    elif i == 1:
        img = BUNKER.copy(); d = ImageDraw.Draw(img, "RGBA"); console(d)
        typed(d, (W/2, 330), "SEPT 26, 1983 · 00:15 · NEAR MOSCOW", t - 0.1, 26, F(40, "t"), AMBER, "mm")
        B.crt(img, (200, 470, 880, 900), screen_text(["OKO EARLY WARNING", "STATUS: NORMAL", "LAUNCHES: 0"])); d = ImageDraw.Draw(img, "RGBA")
        B.slide_in(img, CARD_P, t, S[1][1] - 0.2, W/2, 1000, -2, 0.95)
    elif i == 2:
        img = BUNKER.copy(); blink = int(t*4) % 2 == 0
        if blink: img.alpha_composite(Image.new("RGBA", img.size, (200, 0, 0, 70)))
        d = ImageDraw.Draw(img, "RGBA"); console(d)
        B.crt(img, (110, 430, 970, 1050), screen_launch(blink)); d = ImageDraw.Draw(img, "RGBA")
        ts = w("siren") or 0.2; amp = 10*max(0, 1 - (t - ts)/0.6) if t > ts else 0
        B.label(d, (W/2, 340), "SIREN", 255 if blink else 120, RED, 40)
    elif i == 3:
        img = BUNKER.copy(); radar(img, W/2, 780, 380, t, missiles_now(3, t)); d = ImageDraw.Draw(img, "RGBA")
        B.text_c(d, (W/2, 320), "FROM THE UNITED STATES", F(46, "p"), RED, 5)
        n = missiles_now(3, t)
        if n: B.digits(d, (W/2, 1340), f"{n}", 150, RED)
    elif i == 4:
        tf = w("reports") or S[1][1]
        if t < tf - 0.2:
            B.slide_in(img, CARD_K, t, 0.1, W/2, 700, -2, 1.0); d = ImageDraw.Draw(img, "RGBA")
            if t > (w("edge") or 99) - 0.3: B.label(d, (W/2, 1080), "BOTH SIDES ON EDGE", 255, AMBER, 36)
        else:
            q = ease((t - tf + 0.2)/0.4); B.glow(img, W/2, 760, 260, (255, 30, 30), 90*q); d = ImageDraw.Draw(img, "RGBA")
            d.ellipse([W/2 - 170, 590, W/2 + 170, 930], fill=(150, 10, 10), outline=(60, 0, 0), width=14); d.ellipse([W/2 - 130, 620, W/2 + 130, 880], fill=(220, 30, 30))
            d.text((W/2, 1000), "RETALIATE", font=F(48, "t"), fill=PAPER, anchor="mm")
            tn = w("nuclear")
            if tn is not None and t > tn: R.stamp_slam(img, ST_WAR, W/2, 1240, t - tn, -7, 0.95); amp = 14*max(0, 1 - (t - tn)/0.5)
    elif i == 5:
        tr = w("radar") or S[1][1]
        if t < tr - 0.3:
            B.digits(d, (W/2, 560), "5?", 220, RED, img); d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([140, 820, 940, 900], radius=16, fill=(30, 30, 34)); d.rounded_rectangle([140, 820, 140 + 800*0.04, 900], radius=16, fill=RED)
            d.text((150, 790), "WHAT HE SAW: 5", font=F(30, "t"), fill=PAPER, anchor="lm")
            q = ease((t - (w("war") or 1.5))/0.8)
            d.rounded_rectangle([140, 1000, 940, 1080], radius=16, fill=(30, 30, 34)); d.rounded_rectangle([140, 1000, 140 + 800*q, 1080], radius=16, fill=AMBER)
            d.text((150, 970), "A REAL FIRST STRIKE: HUNDREDS", font=F(30, "t"), fill=PAPER, anchor="lm")
        else:
            img = BUNKER.copy(); radar(img, W/2, 780, 380, t, 0, True, "GROUND RADAR"); d = ImageDraw.Draw(img, "RGBA")
    elif i == 6:
        img = BUNKER.copy(); d = ImageDraw.Draw(img, "RGBA"); console(d)
        q = ease((t - 0.2)/0.6); phone(d, W/2, 760, q)
        tfa = w("false") or S[0][2] - 0.6
        if t > tfa: R.stamp_slam(img, ST_FALSE, W/2, 480, t - tfa, -7, 0.95); amp = 12*max(0, 1 - (t - tfa)/0.5)
        typed(d, (W/2, 1080), "REPORT: SYSTEM MALFUNCTION", t - 0.6, 24, F(38, "t"), GREEN, "mm")
    elif i == 7:
        img = BUNKER.copy(); d = ImageDraw.Draw(img, "RGBA")
        cx, cy, r = W/2, 720, 280; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PAPER, outline=(60, 50, 40), width=14)
        for k in range(12): a = k/12*2*math.pi; d.line([(cx + (r - 40)*math.sin(a), cy - (r - 40)*math.cos(a)), (cx + (r - 15)*math.sin(a), cy - (r - 15)*math.cos(a))], fill=INK, width=8)
        sec = t*6/60*2*math.pi*10; d.line([(cx, cy), (cx + (r - 50)*math.sin(sec), cy - (r - 50)*math.cos(sec))], fill=RED, width=6)
        d.line([(cx, cy), (cx + 150*math.sin(0.4), cy - 150*math.cos(0.4))], fill=INK, width=12); d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=INK)
        if t > S[1][1] - 0.2: B.label(d, (W/2, 1120), "IF HE'S WRONG...", int(255*ease((t - S[1][1] + 0.2)/0.3)), RED, 40)
    elif i == 8:
        tsn = w("sunlight") or S[1][1]
        if t < tsn - 0.3:
            img = BUNKER.copy(); d = ImageDraw.Draw(img, "RGBA"); console(d)
            B.crt(img, (150, 470, 930, 1010), screen_text(["STATUS: NORMAL", "IMPACTS: NONE"])); d = ImageDraw.Draw(img, "RGBA")
        else:
            img = B.sky((10, 14, 40), (30, 40, 80)); d = ImageDraw.Draw(img, "RGBA")
            d.ellipse([-600, 980, W + 600, 2600], fill=(30, 60, 110)); B.glow(img, 880, 420, 160, (255, 230, 160), 200); d = ImageDraw.Draw(img, "RGBA")
            d.ellipse([840, 380, 920, 460], fill=(255, 240, 200))
            for k in range(6): x = 200 + k*120; d.ellipse([x - 90, 960 - (k % 2)*30, x + 90, 1020 - (k % 2)*30], fill=(240, 240, 250, 220))
            for k in range(3): d.line([(880, 420), (300 + k*200, 990)], fill=(255, 240, 200, 120), width=5)
            d.rectangle([180, 360, 260, 400], fill=(160, 160, 170)); d.rectangle([120, 372, 180, 388], fill=(60, 90, 160)); d.rectangle([260, 372, 320, 388], fill=(60, 90, 160))
            B.label(d, (W/2, 1180), "SUNLIGHT ON HIGH CLOUDS", int(255*ease((t - tsn)/0.4)), AMBER, 36)
    elif i == 9:
        B.slide_in(img, CARD_A, t, S[1][1] - 0.2, W/2, 640, -2, 1.0); d = ImageDraw.Draw(img, "RGBA")
        if t < S[1][1] - 0.2: B.text_c(d, (W/2, 700), "AND HERE'S THE PART", F(56, "p"), AMBER, 6); B.text_c(d, (W/2, 780), "THAT GETS ME", F(56, "p"), AMBER, 6)
        tr = w("reprimanded")
        if tr is not None and t > tr: R.stamp_slam(img, ST_REP, W/2 + 120, 900, t - tr, -9, 0.8)
        B.clip_anim(img, CLIP_NYT, t, S[2][1] - 0.2, dur - S[2][1] + 0.1, 1220, 0.78)
    elif i == 10:
        img = BUNKER.copy(); d = ImageDraw.Draw(img, "RGBA"); console(d)
        cur = "_" if int(t*3) % 2 == 0 else " "
        B.crt(img, (150, 500, 930, 1000), screen_text(["\"I HAD A FUNNY", " FEELING IN MY GUT.\"", "", "TRUST THE COMPUTER?", "Y / N " + cur])); d = ImageDraw.Draw(img, "RGBA")
        B.cta(d, t, w("computer"), "WOULD YOU TRUST IT? COMMENT")
        B.sources(d, "Sources: NPR, The New York Times, TIME, Arms Control Association, Britannica, Smithsonian · Illustrations")
    return img, amp
B.main(scene, counter)
