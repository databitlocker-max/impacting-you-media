"""Case #16 — JonBenét Ramsey, Boulder, Dec 1996. beats.py engine."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
CARD = R.make_card("CASE FILE · BOULDER, CO", [("DATE", "DEC 26, 1996"), ("VICTIM", "AGE 6"), ("STATUS", "UNSOLVED")], w=800, h=440)
NOTE = R.make_card("RANSOM NOTE", [("LENGTH", "2½ PAGES"), ("FOUND", "ON THE STAIRS"), ("DEMAND", "$118,000")], w=800, h=440)
CLIP = R.make_clipping("NBC NEWS / AP", "JULY 9, 2008", "Family cleared in JonBenet Ramsey's death")
ST_UNS = R.make_stamp("UNSOLVED", 110); ST_UNK = R.make_stamp("UNKNOWN MALE", 96); ST_CLR = R.make_stamp("CLEARED", 110)
SPEC = {
 0: dict(bg="house", items=[("kick", "CHRISTMAS NIGHT · 1996", "s0", 330), ("label", "BOULDER, COLORADO", "boulder", 1180),
        ("big", "THE WHOLE WORLD", "whole", 560, WHITE), ("big", "KNOWS HER NAME", "knows", 670, RED)]),
 1: dict(bg="phone", items=[("num", "5:52 AM", "s0", 560, AMBER, 170), ("label", "911 CALL", "911", 690, RED, 44),
        ("bg", "note", "s1"), ("card", NOTE, "s1", 1010)]),
 2: dict(bg="note", items=[("num", "$118,000", "s0", 600, RED, 170), ("label", "ALMOST HER FATHER'S BONUS THAT YEAR", "almost", 780, AMBER, 34)]),
 3: dict(bg="house", items=[("kick", "THE SCENE IS NEVER SEALED OFF", "never", 360, RED), ("bg", "basement", "s1"),
        ("big", "HE DOESN'T OPEN IT", "doesnt", 600, AMBER, 84)]),
 4: dict(bg="basement", items=[("num", "1:00 PM", "s0", 540, AMBER, 150), ("dim", "s1", 120), ("big", "THE BASEMENT", "basement", 700, RED, 100), ("flash", "finds")]),
 5: dict(bg="dna", items=[("label", "FOR YEARS: SUSPICION ON THE FAMILY", "s0", 360, AMBER, 34), ("stamp", ST_UNK, "unknown", 540, 620, -8, 0.95),
        ("clip", CLIP, "cleared", 1080), ("stamp", ST_CLR, "apologized", 760, 860, 10, 0.7)]),
 6: dict(bg="dna", items=[("dim", 0.0, 90), ("big", "NEVER IDENTIFIED", "never", 700, RED, 104)]),
 7: dict(bg="dna", items=[("big", "AND HERE'S THE PART", 0.05, 560, AMBER, 70), ("big", "THAT GETS ME", 0.4, 650, AMBER, 70),
        ("kick", "2026 · EVIDENCE BEING RETESTED", "s1", 860, PAPER), ("big", "ONE SHOT", "one", 1100, RED, 120)]),
 8: dict(bg="house", items=[("card", CARD, 0.0, 780), ("stamp", ST_UNS, "dna", 560, 1050, -9, 0.9), ("cta", "WILL DNA SOLVE IT? COMMENT", "tell", 900),
        ("src", "Sources: CBS News, NBC/AP, Boulder Police, Denver Post, 9News · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "UNSOLVED", "30 YEARS", i in (6, 8))
Bt.run(16, r"\d|christmas|gone|note|demands|basement|door|finds|dna|unknown|cleared|apologized|never|identified|one|shot|family|minutes",
       r"gone|basement|finds|never|unknown|shot", SPEC, counter)
