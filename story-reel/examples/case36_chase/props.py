"""Drawn dossier props for Case #36 (Amtrak Colonial). All are recreations; nobody pictured, no railroad logos."""
import os, importlib.util
from PIL import ImageDraw
from beats import R, RED, AMBER, PAPER
_s = importlib.util.spec_from_file_location("p29", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "case29_idaho", "props.py"))
P29 = importlib.util.module_from_spec(_s); _s.loader.exec_module(P29)
_paper, _clip, doc, quote = P29._paper, P29._clip, P29.doc, P29.quote
F = R.F; INK = R.INK; GREY = (120, 108, 92)

def tracks(stopped=False):
    """Track diagram: the freight engines' track merges into Amtrak's."""
    w, h = 900, 560; im, d, p = _paper(w, h, 95, (22, 30, 38)); line = (150, 190, 220)
    d.text((p + 30, p + 42), "THE MERGE · DIAGRAM, NOT TO SCALE", font=F(30, "t"), fill=line, anchor="lm")
    d.line([(p + 30, p + 390), (p + w - 30, p + 390)], fill=line, width=10)
    d.line([(p + 30, p + 220), (p + 480, p + 220), (p + 700, p + 390)], fill=line, width=10, joint="curve")
    d.rounded_rectangle([p + 40, p + 350, p + 330, p + 430], radius=14, fill=(40, 90, 150)); d.text((p + 185, p + 391), "AMTRAK 120+", font=F(36, "p"), fill=(245, 245, 245), anchor="mm")
    if stopped:
        d.rounded_rectangle([p + 640, p + 350, p + 860, p + 430], radius=14, fill=RED); d.text((p + 750, p + 391), "3 ENGINES", font=F(34, "p"), fill=(245, 245, 245), anchor="mm")
        d.text((p + w/2, p + 500), "STOPPED ON AMTRAK'S TRACK", font=F(42, "p"), fill=AMBER, anchor="mm")
    else:
        d.rounded_rectangle([p + 190, p + 180, p + 460, p + 260], radius=14, fill=(150, 90, 30)); d.text((p + 325, p + 221), "3 ENGINES 60+", font=F(34, "p"), fill=(245, 245, 245), anchor="mm")
        d.ellipse([p + 500, p + 130, p + 556, p + 186], fill=RED); d.text((p + 575, p + 158), "STOP", font=F(40, "p"), fill=RED, anchor="lm")
        d.text((p + w/2, p + 500), "TWO TRACKS BECOME ONE", font=F(42, "p"), fill=AMBER, anchor="mm")
    return im
