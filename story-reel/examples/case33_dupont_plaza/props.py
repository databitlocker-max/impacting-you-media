"""Drawn dossier props for Case #33 (Dupont Plaza). All are recreations; no photos of anyone."""
import os, importlib.util
from PIL import ImageDraw, ImageFont
from beats import R, RED, AMBER, PAPER
_s = importlib.util.spec_from_file_location("p29", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "case29_idaho", "props.py"))
P29 = importlib.util.module_from_spec(_s); _s.loader.exec_module(P29)
_paper, _clip, doc, quote, FSERIF = P29._paper, P29._clip, P29.doc, P29.quote, P29.FSERIF
F = R.F; INK = R.INK; GREY = (120, 108, 92)

def ballot():
    w, h = 820, 430; im, d, p = _paper(w, h, 71, (238, 232, 214))
    d.rectangle([p, p, p + w, p + 72], fill=(214, 202, 172)); _clip(d, p + w - 80)
    d.text((p + 26, p + 36), "UNION VOTE · DEC 31, 1986", font=F(36, "t"), fill=INK, anchor="lm")
    for k, (s, on) in enumerate([("STRIKE AT MIDNIGHT", True), ("NO STRIKE", False)]):
        y = p + 160 + k*130
        d.rectangle([p + 50, y - 36, p + 122, y + 36], outline=INK, width=6)
        if on: d.line([(p + 62, y), (p + 84, y + 24), (p + 126, y - 40)], fill=RED, width=14, joint="curve")
        d.text((p + 160, y), s, font=F(50, "p"), fill=INK if on else (150, 140, 124), anchor="lm")
    d.text((p + w - 24, p + h - 20), "RECREATION", font=F(20, "t"), fill=GREY, anchor="rm")
    return im

def path_map():
    """Smoke path: ballroom -> lobby -> casino (from the ATF / NIST accounts)."""
    w, h = 880, 640; im, d, p = _paper(w, h, 73, (24, 34, 48))
    line = (150, 190, 220)
    d.text((p + 30, p + 40), "HOW IT SPREAD · DIAGRAM, NOT TO SCALE", font=F(28, "t"), fill=line, anchor="lm")
    for (x0, y0, x1, y1, s, c) in [(40, 90, 380, 260, "BALLROOM", RED), (300, 300, 600, 430, "LOBBY", (200, 110, 30)), (470, 470, 840, 610, "CASINO", (200, 110, 30))]:
        d.rectangle([p + x0, p + y0, p + x1, p + y1], fill=tuple(v//3 for v in c), outline=line, width=5)
        d.text((p + (x0 + x1)/2, p + (y0 + y1)/2), s, font=F(48, "p"), fill=(245, 240, 230), anchor="mm")
    for a, b in [((250, 262), (380, 298)), ((520, 432), (610, 468))]:
        (xa, ya), (xb, yb) = a, b; d.line([(p + xa, p + ya), (p + xb, p + yb)], fill=AMBER, width=14)
        d.polygon([(p + xb + 10, p + yb + 10), (p + xb - 34, p + yb + 2), (p + xb - 4, p + yb - 32)], fill=AMBER)
    d.text((p + 620, p + 175), "SMOKE + FLAMES", font=F(44, "p"), fill=AMBER, anchor="mm")
    return im
