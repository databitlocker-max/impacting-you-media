"""Drawn dossier props for Case #36 (Burt). All are recreations; nobody pictured."""
import os, importlib.util
from beats import R, RED, AMBER, PAPER
_s = importlib.util.spec_from_file_location("p29", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "case29_idaho", "props.py"))
P29 = importlib.util.module_from_spec(_s); _s.loader.exec_module(P29)
_paper, _clip, doc, quote = P29._paper, P29._clip, P29.doc, P29.quote
F = R.F; INK = R.INK; GREY = (120, 108, 92)

def tree():
    """How genetic genealogy works (generic, unnamed relatives)."""
    w, h = 880, 640; im, d, p = _paper(w, h, 97, (22, 30, 38)); line = (150, 190, 220); cx = p + w//2
    d.text((p + 34, p + 44), "GENETIC GENEALOGY", font=F(34, "t"), fill=line, anchor="lm")
    def node(x, y, s, c, bw=230):
        d.rounded_rectangle([x - bw/2, y - 38, x + bw/2, y + 38], radius=16, fill=c); d.text((x, y), s, font=F(34, "p"), fill=(245, 242, 235), anchor="mm")
    B = (60, 80, 96); xs = [cx - 270, cx, cx + 270]
    d.line([(cx, p + 160), (cx, p + 240)], fill=line, width=6); d.line([(xs[0], p + 240), (xs[2], p + 240)], fill=line, width=6)
    for x in xs: d.line([(x, p + 240), (x, p + 300)], fill=line, width=6)
    d.line([(cx, p + 300), (cx, p + 490)], fill=AMBER, width=8)
    node(cx, p + 140, "ANCESTORS", B, 280)
    for x in xs: node(x, p + 320, "RELATIVES", B)
    node(cx, p + 510, "ONE NAME", RED, 320)
    d.text((p + w - 24, p + h - 22), "RECREATION", font=F(20, "t"), fill=line, anchor="rm")
    return im
