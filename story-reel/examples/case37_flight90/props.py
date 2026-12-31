"""Drawn dossier props for Case #37 (Air Florida Flight 90). All are recreations; no likeness of anyone, no airline marks."""
import os, importlib.util, math
from PIL import ImageDraw, ImageFont
from beats import R, RED, AMBER, PAPER
_s = importlib.util.spec_from_file_location("p29", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "case29_idaho", "props.py"))
P29 = importlib.util.module_from_spec(_s); _s.loader.exec_module(P29)
_paper, _clip, doc, quote, FSERIF = P29._paper, P29._clip, P29.doc, P29.quote, P29.FSERIF
F = R.F; INK = R.INK; GREY = (120, 108, 92); OK = (40, 120, 70)

def checklist():
    w, h = 860, 520; im, d, p = _paper(w, h, 61)
    d.rectangle([p, p, p + w, p + 72], fill=(214, 202, 172)); _clip(d, p + w - 80)
    d.text((p + 26, p + 36), "AFTER START CHECKLIST · RECREATION", font=F(32, "t"), fill=INK, anchor="lm")
    y = p + 170; d.text((p + 40, y), "FIRST OFFICER", font=F(26, "t"), fill=GREY, anchor="lm"); d.text((p + 40, y + 52), "\u201cANTI-ICE?\u201d", font=F(64, "p"), fill=INK, anchor="lm")
    y = p + 345; d.text((p + 40, y), "CAPTAIN", font=F(26, "t"), fill=GREY, anchor="lm"); d.text((p + 40, y + 62), "\u201cOFF.\u201d", font=F(96, "p"), fill=RED, anchor="lm")
    d.rounded_rectangle([p + 560, p + 300, p + 760, p + 460], radius=18, fill=(58, 60, 66), outline=(120, 120, 126), width=5)
    d.ellipse([p + 636, p + 368, p + 684, p + 416], fill=(150, 150, 156)); d.line([(p + 660, p + 392), (p + 660, p + 446)], fill=(225, 225, 230), width=22)
    d.text((p + 660, p + 326), "ON", font=F(24, "t"), fill=(190, 190, 190), anchor="mm"); d.text((p + 730, p + 436), "OFF", font=F(24, "t"), fill=(255, 120, 110), anchor="mm")
    return im

def gauges():
    """Engine pressure ratio: what the gauge showed against what the NTSB tests indicated."""
    w, h = 900, 600; im, d, p = _paper(w, h, 63, (26, 28, 33))
    d.text((p + w/2, p + 46), "ENGINE POWER (EPR)", font=F(36, "t"), fill=(205, 200, 185), anchor="mm")
    for cx, v, lab, s, col in [(p + 235, 2.04, "GAUGE SAYS", "2.04", (80, 230, 130)), (p + 665, 1.70, "REAL POWER", "ABOUT 1.70", (240, 60, 60))]:
        cy, r = p + 270, 160; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(12, 13, 16), outline=(120, 118, 110), width=8)
        for k in range(11):
            a = math.radians(140 + 26*k); L = 26 if k % 5 == 0 else 14
            d.line([(cx + (r - 16)*math.cos(a), cy + (r - 16)*math.sin(a)), (cx + (r - 16 - L)*math.cos(a), cy + (r - 16 - L)*math.sin(a))], fill=(225, 222, 210), width=5)
        a = math.radians(140 + 260*(v - 1.0)/1.4); d.line([(cx, cy), (cx + 112*math.cos(a), cy + 112*math.sin(a))], fill=col, width=12); d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(200, 198, 190))
        d.text((cx, p + 470), lab, font=F(30, "t"), fill=(205, 200, 185), anchor="mm"); d.text((cx, p + 524), s, font=F(54, "p"), fill=col, anchor="mm")
    d.text((p + w - 22, p + h - 18), "NTSB, VIA CODE 7700", font=F(20, "t"), fill=(130, 126, 118), anchor="rm")
    return im

def cvr():
    w, h = 900, 520; im, d, p = _paper(w, h, 65, (22, 30, 28)); g = (120, 220, 160); dim = (90, 160, 120)
    d.text((p + 34, p + 46), "COCKPIT VOICE RECORDER · RECREATION", font=F(30, "t"), fill=dim, anchor="lm")
    for k, (who, s, col) in enumerate([("FIRST OFFICER", "\u201cThat don\u2019t seem right, does it?\u201d", g), ("CAPTAIN", "\u201cYes it is...\u201d", AMBER), ("FIRST OFFICER", "\u201c...I don\u2019t think that\u2019s right.\u201d", g)]):
        y = p + 126 + k*128; d.text((p + 34, y), who, font=F(26, "t"), fill=dim, anchor="lm"); d.text((p + 34, y + 48), s, font=F(46, "p"), fill=col, anchor="lm")
    return im

def cvr1():
    im = cvr(); d = ImageDraw.Draw(im); p = 30; d.rectangle([p + 4, p + 350, p + 896, p + 512], fill=(22, 30, 28)); return im
