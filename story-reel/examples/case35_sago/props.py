"""Drawn dossier props for Case #35 (Sago). All are recreations; nobody pictured."""
import os, importlib.util
from PIL import ImageDraw
from beats import R, RED, AMBER, PAPER
_s = importlib.util.spec_from_file_location("p29", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "case29_idaho", "props.py"))
P29 = importlib.util.module_from_spec(_s); _s.loader.exec_module(P29)
_paper, _clip, doc, quote = P29._paper, P29._clip, P29.doc, P29.quote
F = R.F; INK = R.INK; GREY = (120, 108, 92)

def relay():
    """How the message travelled (relay chain from the MSHA report)."""
    w, h = 880, 620; im, d, p = _paper(w, h, 91, (22, 30, 38)); line = (150, 190, 220)
    d.text((p + 34, p + 44), "HOW THE MESSAGE TRAVELLED", font=F(32, "t"), fill=line, anchor="lm")
    for k, (s, c) in enumerate([("RESCUER AT THE CURTAIN", (60, 80, 96)), ("RELAY BY RADIO", (60, 80, 96)), ("RELAY BY MINE PHONE", (60, 80, 96)), ("COMMAND CENTER", RED)]):
        y = p + 90 + k*130
        d.rounded_rectangle([p + 90, y, p + w - 90, y + 86], radius=16, fill=c); d.text((p + w/2, y + 44), s, font=F(42, "p"), fill=(245, 242, 235), anchor="mm")
        if k < 3: d.polygon([(p + w/2 - 22, y + 94), (p + w/2 + 22, y + 94), (p + w/2, y + 122)], fill=AMBER)
    return im

def log():
    w, h = 860, 330; im, d, p = _paper(w, h, 93)
    d.rectangle([p, p, p + w, p + 72], fill=(214, 202, 172)); _clip(d, p + w - 80)
    d.text((p + 26, p + 36), "COMMAND CENTER LOG · JAN 3, 2006", font=F(34, "t"), fill=INK, anchor="lm")
    d.text((p + 34, p + 130), "11:46 PM", font=F(44, "t"), fill=GREY, anchor="lm")
    d.text((p + 34, p + 215), "\u201c12 PEOPLE ALIVE\u201d", font=F(66, "p"), fill=RED, anchor="lm")
    d.text((p + w - 24, p + h - 22), "RECREATION · SOURCE: MSHA REPORT", font=F(20, "t"), fill=GREY, anchor="rm")
    return im
