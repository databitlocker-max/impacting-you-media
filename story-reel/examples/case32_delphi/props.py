"""Drawn dossier props for Case #32 (Delphi). All are recreations; no photos of anyone."""
import os, importlib.util
from PIL import ImageDraw, ImageFont
from beats import R, RED, AMBER, PAPER
_s = importlib.util.spec_from_file_location("p29", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "case29_idaho", "props.py"))
P29 = importlib.util.module_from_spec(_s); _s.loader.exec_module(P29)
_paper, _clip, doc, quote, FSERIF = P29._paper, P29._clip, P29.doc, P29.quote, P29.FSERIF
F = R.F; INK = R.INK; GREY = (120, 108, 92)

def tip_sheet():
    w, h = 860, 600; im, d, p = _paper(w, h, 31, (236, 229, 206))
    d.rectangle([p, p, p + w, p + 72], fill=(214, 202, 172)); _clip(d, p + w - 80)
    d.text((p + 26, p + 36), "TIP SHEET · FEB 2017", font=F(36, "t"), fill=INK, anchor="lm")
    for k, (a, b, c) in enumerate([("WHO", "LOCAL MAN", INK), ("SAYS", "HE WAS ON THE TRAIL THAT DAY", INK), ("NAME ON FILE", "WRONG NAME", RED), ("STATUS", "CLEARED", RED)]):
        y = p + 118 + k*116
        d.text((p + 34, y), a, font=F(26, "t"), fill=GREY, anchor="lm"); d.text((p + 34, y + 42), b, font=F(42, "p"), fill=c, anchor="lm")
        if k < 3: d.line([(p + 34, y + 78), (p + w - 34, y + 78)], fill=(200, 190, 168), width=2)
    d.text((p + w - 24, p + h - 20), "RECREATION", font=F(20, "t"), fill=GREY, anchor="rm")
    return im

def phone_video():
    """Generic phone screen: recording, with a caption line. No likeness of anyone."""
    w, h = 460, 800; im, d, p = _paper(w, h, 41, (14, 15, 18))
    d.rounded_rectangle([p, p, p + w, p + h], radius=54, fill=(12, 13, 16), outline=(120, 124, 132), width=6)
    d.rounded_rectangle([p + 22, p + 70, p + w - 22, p + h - 70], radius=12, fill=(34, 40, 50))
    cx = p + w/2
    for k in range(14):   # empty bridge in one-point perspective
        q = (k/13)**1.7; y = p + 330 + q*390; hw = 18 + q*170
        d.line([(cx - hw, y), (cx + hw, y)], fill=(92, 86, 78), width=int(3 + q*13))
    d.line([(cx - 16, p + 330), (cx - 180, p + 726)], fill=(130, 122, 110), width=7); d.line([(cx + 16, p + 330), (cx + 180, p + 726)], fill=(130, 122, 110), width=7)
    d.ellipse([p + 48, p + 96, p + 72, p + 120], fill=RED); d.text((p + 86, p + 108), "REC", font=F(32, "p"), fill=(240, 240, 240), anchor="lm")
    d.text((p + w - 46, p + 108), "0:43", font=F(32, "t"), fill=(240, 240, 240), anchor="rm")
    d.text((cx, p + 210), "VIDEO · RECREATION", font=F(24, "t"), fill=(170, 176, 186), anchor="mm")
    return im

def tally():
    """Two-to-one vote."""
    w, h = 880, 420; im, d, p = _paper(w, h, 61)
    d.rectangle([p, p, p + w, p + 72], fill=(214, 202, 172)); _clip(d, p + w - 80)
    d.text((p + 26, p + 36), "INDIANA COURT OF APPEALS", font=F(36, "t"), fill=INK, anchor="lm")
    for k, (a, col) in enumerate([("NEW TRIAL", RED), ("NEW TRIAL", RED), ("UPHOLD", (70, 78, 92))]):
        x = p + 30 + k*278
        d.rounded_rectangle([x, p + 110, x + 262, p + 380], radius=16, fill=col)
        d.text((x + 131, p + 205), str(k + 1), font=F(96, "p"), fill=(250, 245, 235), anchor="mm")
        d.text((x + 131, p + 325), a, font=F(36, "p"), fill=(250, 245, 235), anchor="mm")
    return im
