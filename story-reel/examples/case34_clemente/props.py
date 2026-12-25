"""Drawn dossier props for Case #34 (Roberto Clemente). All are recreations; no likeness of anyone, no team marks."""
import os, importlib.util
from PIL import ImageDraw, ImageFont
from beats import R, RED, AMBER, PAPER
_s = importlib.util.spec_from_file_location("p29", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "case29_idaho", "props.py"))
P29 = importlib.util.module_from_spec(_s); _s.loader.exec_module(P29)
_paper, _clip, doc, quote, FSERIF = P29._paper, P29._clip, P29.doc, P29.quote, P29.FSERIF
F = R.F; INK = R.INK; GREY = (120, 108, 92)

def weight():
    """Takeoff weight against the limit (figures from the 1976 court opinion)."""
    w, h = 880, 560; im, d, p = _paper(w, h, 81)
    d.rectangle([p, p, p + w, p + 72], fill=(214, 202, 172)); _clip(d, p + w - 80)
    d.text((p + 26, p + 36), "TAKEOFF WEIGHT · DEC 31, 1972", font=F(36, "t"), fill=INK, anchor="lm")
    for y, s, v, n, col in [(150, "LIMIT", 600, "144,750 LB", (70, 78, 92)), (300, "THAT NIGHT", 760, "148,943 LB", RED)]:
        d.text((p + 40, p + y - 30), s, font=F(28, "t"), fill=GREY, anchor="lm")
        d.rectangle([p + 40, p + y, p + 40 + v, p + y + 74], fill=col); d.text((p + 62, p + y + 38), n, font=F(44, "p"), fill=(250, 245, 235), anchor="lm")
    for y in range(p + 140, p + 400, 18): d.line([(p + 640, y), (p + 640, y + 9)], fill=INK, width=4)
    d.text((p + w/2, p + 455), "4,193 LB OVER", font=F(56, "p"), fill=RED, anchor="mm")
    d.text((p + w - 24, p + h - 22), "BARS NOT TO SCALE", font=F(20, "t"), fill=GREY, anchor="rm")
    return im

def radio():
    w, h = 880, 400; im, d, p = _paper(w, h, 83, (22, 30, 28)); g = (120, 220, 160)
    d.text((p + 34, p + 44), "SAN JUAN TOWER · LOG RECREATION", font=F(30, "t"), fill=(90, 160, 120), anchor="lm")
    for k, (t, s) in enumerate([("9:20:30 PM", "CLEARED FOR TAKEOFF"), ("9:23:15 PM", "\u201cN500AE COMING"), ("", "BACK AROUND.\u201d")]):
        y = p + 128 + k*84; d.text((p + 34, y), t, font=F(36, "t"), fill=(90, 160, 120), anchor="lm"); d.text((p + 290, y), s, font=F(44, "p"), fill=g, anchor="lm")
    return im
