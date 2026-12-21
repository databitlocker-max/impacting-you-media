"""Drawn dossier props for Case #29 (University of Idaho murders). All are recreations; no real photos of anyone."""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
from beats import R, RED, AMBER, PAPER
_s = importlib.util.spec_from_file_location("p28", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "case28_sodder", "props.py"))
P28 = importlib.util.module_from_spec(_s); _s.loader.exec_module(P28)
_paper, _clip, doc, FSERIF = P28._paper, P28._clip, P28.doc, P28.FSERIF
F = R.F; INK = R.INK; GREY = (120, 108, 92)

def roster():
    """The four students, names and ages only (CBS News)."""
    w, h = 860, 500; im, d, p = _paper(w, h, 12)
    d.rectangle([p, p, p + w, p + 72], fill=(214, 202, 172))
    d.text((p + 26, p + 36), "UNIVERSITY OF IDAHO · NOV 13, 2022", font=F(32, "t"), fill=INK, anchor="lm"); _clip(d, p + w - 80)
    rows = [("MADISON MOGEN", "21"), ("KAYLEE GONCALVES", "21"), ("XANA KERNODLE", "20"), ("ETHAN CHAPIN", "20")]
    for k, (n, a) in enumerate(rows):
        y = p + 140 + k*86
        d.text((p + 40, y), n, font=F(42, "p"), fill=INK, anchor="lm")
        d.text((p + w - 40, y), "AGE " + a, font=F(30, "t"), fill=GREY, anchor="rm")
        if k < 3: d.line([(p + 40, y + 43), (p + w - 40, y + 43)], fill=(200, 190, 168), width=2)
    return im

def quote(top, lines, foot, size=54, w=880, seed=21):
    h = 150 + len(lines)*int(size*1.4) + 40; im, d, p = _paper(w, h, seed, (236, 229, 210))
    d.text((p + 34, p + 46), top, font=F(28, "t"), fill=GREY, anchor="lm")
    fs = ImageFont.truetype(FSERIF, size)
    for k, s in enumerate(lines): d.text((p + 34, p + 120 + k*int(size*1.4)), s, font=fs, fill=(26, 22, 20), anchor="lm")
    d.text((p + w - 30, p + h - 30), foot, font=F(22, "t"), fill=(130, 120, 105), anchor="rm")
    return im

def phone_log():
    """Phone-records timeline from the arrest affidavit (as reported by NPR)."""
    w, h = 860, 640; im, d, p = _paper(w, h, 33)
    d.rectangle([p, p, p + w, p + 72], fill=(214, 202, 172))
    d.text((p + 26, p + 36), "PHONE RECORDS · NOV 13, 2022", font=F(34, "t"), fill=INK, anchor="lm"); _clip(d, p + w - 80)
    x = p + 120
    d.line([(x, p + 140), (x, p + h - 70)], fill=(150, 140, 120), width=6)
    d.line([(x, p + 250), (x, p + 470)], fill=RED, width=10)
    for y, t, s, col in [(p + 150, "2:47 AM", "LAST PING · PULLMAN, WASH.", INK), (p + 360, "~2 HRS", "NO SIGNAL", RED),
                         (p + 560, "4:48 AM", "BACK ON · SOUTH OF MOSCOW", INK)]:
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=col)
        d.text((x + 40, y - 20), t, font=F(44, "p"), fill=col, anchor="lm")
        d.text((x + 40, y + 26), s, font=F(28, "t"), fill=GREY, anchor="lm")
    return im

def evidence_tag():
    w, h = 820, 520; im, d, p = _paper(w, h, 44, (232, 226, 206))
    d.rectangle([p, p, p + w, p + 80], fill=RED)
    d.text((p + w/2, p + 40), "EVIDENCE", font=F(46, "p"), fill=(250, 240, 230), anchor="mm")
    for k, (a, b, col) in enumerate([("ITEM", "LEATHER KNIFE SHEATH", INK), ("FOUND", "AT THE SCENE", INK), ("ON THE BUTTON SNAP", "SINGLE-SOURCE MALE DNA", RED)]):
        y = p + 130 + k*120
        d.text((p + 40, y), a, font=F(26, "t"), fill=GREY, anchor="lm"); d.text((p + 40, y + 44), b, font=F(44, "p"), fill=col, anchor="lm")
    d.ellipse([p + w - 70, p + 100, p + w - 30, p + 140], outline=(150, 140, 120), width=5)
    return im

def series_card():
    w, h = 880, 520; im, d, p = _paper(w, h, 55, (24, 26, 32))
    d.rectangle([p, p, p + w, p + 10], fill=(0, 168, 225))
    d.text((p + 40, p + 70), "NEW DOCUSERIES · 3 EPISODES", font=F(28, "t"), fill=(160, 170, 185), anchor="lm")
    d.text((p + 40, p + 160), "ONE NIGHT IN IDAHO:", font=F(60, "p"), fill=(245, 245, 245), anchor="lm")
    d.text((p + 40, p + 240), "CATCHING A KILLER", font=F(60, "p"), fill=AMBER, anchor="lm")
    d.text((p + 40, p + 340), "THE DETECTIVES SPEAK", font=F(36, "t"), fill=(220, 220, 225), anchor="lm")
    d.rounded_rectangle([p + 40, p + 400, p + 520, p + 470], radius=35, fill=(0, 168, 225))
    d.text((p + 280, p + 436), "PRIME VIDEO · DEC 28", font=F(34, "p"), fill=(255, 255, 255), anchor="mm")
    return im
