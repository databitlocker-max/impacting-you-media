"""Case #20 — Bernie Madoff, Dec 2008. beats.py engine."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE, GREEN
import reel_base as B
CARD = R.make_card("SEC WARNINGS", [("FIRST", "2000"), ("WARNED", "AT LEAST 6 TIMES"), ("CAUGHT HIM", "NEVER")], w=800, h=440)
CLIP = R.make_clipping("NPR", "JUNE 29, 2009", "Madoff Sentenced To Maximum 150 Years In Prison")
ST_LIE = R.make_stamp("PONZI SCHEME", 100); ST_ARR = R.make_stamp("ARRESTED", 110)
SPEC = {
 0: dict(bg="wallst", items=[("kick", "DECEMBER 10, 2008", "s0", 340), ("big", "A SECRET", "secret", 620, AMBER, 120), ("stamp", ST_ARR, "fbi", 540, 860, -7, 0.9)]),
 1: dict(bg="office", items=[("big", "TRUSTED", "trusted", 520, WHITE, 120), ("big", "\"ONE BIG LIE\"", "lie", 760, RED, 104)]),
 2: dict(bg="cash", items=[("stamp", ST_LIE, "ponzi", 540, 560, -6, 1.0), ("label", "NEW MONEY PAID OLD INVESTORS", "new", 800, AMBER, 34)]),
 3: dict(bg="cash", items=[("label", "ON PAPER", "s0", 400, PAPER, 36), ("num", "$65 BILLION", "65", 540, GREEN, 140), ("label", "REAL MONEY LOST", "s1", 760, PAPER, 36),
        ("num", "$17.5 BILLION", "175", 900, RED, 130)]),
 4: dict(bg="wallst", items=[("num", "40,000+", "s0", 560, RED, 170), ("label", "VICTIMS IN 127 COUNTRIES", "127", 740, AMBER, 38)]),
 5: dict(bg="gov", items=[("big", "AND HERE'S THE PART", 0.05, 480, AMBER, 70), ("big", "THAT GETS ME", 0.4, 570, AMBER, 70),
        ("kick", "HARRY MARKOPOLOS · WARNED IN 2000", "s1", 760), ("big", "5 MINUTES", "five", 960, RED, 110)]),
 6: dict(bg="gov", items=[("card", CARD, "s0", 780), ("big", "NEVER CAUGHT HIM", "never", 1120, RED, 90)]),
 7: dict(bg="office", items=[("num", "150 YEARS", "s0", 520, RED, 150), ("clip", CLIP, "died", 900)]),
 8: dict(bg="wallst", items=[("big", "TOO GOOD TO BE TRUE?", "s0", 620, AMBER, 88), ("cta", "WOULD YOU ASK? COMMENT", "tell", 860),
        ("src", "Sources: NPR, SEC Inspector General report, U.S. DOJ, CBS News, Britannica · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "LOST", "$17.5B", i >= 3)
Bt.run(20, r"\d|secret|fbi|arrests|trusted|lie|ponzi|billion|victims|countries|warned|minutes|fraud|sec|never|years|prison|died",
       r"arrests|lie|ponzi|fraud|never|prison|gone", SPEC, counter)
