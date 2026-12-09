"""Case #18 — Elizabeth Smart, 2002-2003. beats.py engine."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE, GREEN
import reel_base as B
CARD = R.make_card("MISSING · SALT LAKE CITY", [("NAME", "ELIZABETH SMART"), ("AGE", "14"), ("TAKEN", "JUNE 5, 2002")], w=800, h=440)
CLIP = R.make_clipping("DESERET NEWS", "MARCH 13, 2003", "Elizabeth Smart found alive in Sandy")
ST_ALIVE = R.make_stamp("FOUND ALIVE", 104, (60, 200, 110)); ST_LIFE = R.make_stamp("LIFE IN PRISON", 92)
SPEC = {
 0: dict(bg="window", items=[("kick", "THE MIDDLE OF THE NIGHT", "s0", 340), ("big", "ONE WITNESS", "s1", 620, AMBER, 100), ("label", "HER 9-YEAR-OLD SISTER", "sister", 760, RED, 38)]),
 1: dict(bg="window", items=[("kick", "JUNE 5, 2002 · SALT LAKE CITY", "s0", 340), ("card", CARD, "elizabeth", 800)]),
 2: dict(bg="search", items=[("big", "VOLUNTEERS SEARCH", "s0", 560, WHITE, 90), ("big", "NO SIGN OF HER", "no", 700, RED, 96)]),
 3: dict(bg="window", items=[("kick", "4 MONTHS LATER...", "s0", 340), ("big", "\"EMMANUEL\"", "emmanuel", 640, RED, 120), ("label", "A DRIFTER WHO WORKED AT THEIR HOUSE", "s1", 800, AMBER, 32)]),
 4: dict(bg="tv", items=[("label", "THE FAMILY RELEASES A SKETCH", "s0", 360, AMBER, 36), ("big", "ON NATIONAL TV", "tv", 640, WHITE, 96)]),
 5: dict(bg="street", items=[("kick", "MARCH 12, 2003 · SANDY, UTAH", "s0", 340), ("label", "TWO COUPLES CALL POLICE", "call", 760, AMBER, 38)]),
 6: dict(bg="street", items=[("flash", "elizabeth"), ("stamp", ST_ALIVE, "alive", 540, 620, -6, 1.0), ("num", "9 MONTHS", "nine", 880, AMBER, 130)]),
 7: dict(bg="tv", items=[("clip", CLIP, 0.0, 760), ("stamp", ST_LIFE, "life", 540, 1100, -7, 0.85)]),
 8: dict(bg="search", items=[("big", "AND HERE'S THE PART", 0.05, 520, AMBER, 70), ("big", "THAT GETS ME", 0.4, 610, AMBER, 70), ("big", "SHE BECAME A VOICE", "voice", 860, WHITE, 84)]),
 9: dict(bg="street", items=[("card", CARD, 0.0, 760), ("cta", "WOULD YOU HAVE SEEN HER? COMMENT", "tell", 900),
        ("src", "Sources: Deseret News, FBI, NBC News, CNN, Salt Lake Tribune · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "MISSING", "FOUND" if i >= 6 else "DAY ?", i >= 6)
Bt.run(18, r"\d|night|witness|sister|knife|months|emmanuel|sketch|tv|police|alive|elizabeth|life|voice|missing",
       r"knife|emmanuel|alive|life", SPEC, counter)
