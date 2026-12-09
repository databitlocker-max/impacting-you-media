"""Case #19 — The Black Dahlia, Los Angeles, 1947. beats.py engine."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
CARD = R.make_card("LAPD · HOMICIDE", [("NAME", "ELIZABETH SHORT"), ("AGE", "22"), ("FOUND", "JAN 15, 1947")], w=800, h=440)
CLIP = R.make_clipping("LAIST", "JAN 13, 2017", "After 70 Years, The Black Dahlia Murder Still Haunts Los Angeles")
ST_UNS = R.make_stamp("UNSOLVED", 110); ST_CONF = R.make_stamp("FALSE CONFESSION", 84)
SPEC = {
 0: dict(bg="la1947", items=[("kick", "LOS ANGELES · 1947", "s0", 340), ("big", "MAILED TO THE PAPERS", "mailed", 600, AMBER, 84), ("big", "NEVER CAUGHT", "never", 740, RED, 110)]),
 1: dict(bg="lot", items=[("kick", "JANUARY 15, 1947", "s0", 340), ("label", "AN EMPTY LOT · LEIMERT PARK", "lot", 760, AMBER, 34)]),
 2: dict(bg="la1947", items=[("card", CARD, "name", 760), ("big", "\"THE BLACK DAHLIA\"", "black", 1080, RED, 90)]),
 3: dict(bg="envelope", items=[("num", "9 DAYS", "s0", 480, AMBER, 140), ("label", "HER BIRTH CERTIFICATE · ADDRESS BOOK", "birth", 640, PAPER, 30),
        ("big", "CUT-OUT LETTERS", "cutout", 820, RED, 96)]),
 4: dict(bg="office", items=[("num", "DOZENS", "s0", 560, AMBER, 140), ("num", "HUNDREDS", "hundreds", 760, RED, 140), ("stamp", ST_CONF, "confess", 540, 1000, -8, 0.8)]),
 5: dict(bg="office", items=[("kick", "DECADES OF SUSPECTS", "s0", 360), ("big", "NO ONE CHARGED", "no", 660, RED, 100)]),
 6: dict(bg="office", items=[("big", "\"MY OWN FATHER\"", "father", 640, RED, 96), ("label", "A RETIRED DETECTIVE'S CLAIM", "s0", 360, AMBER, 34)]),
 7: dict(bg="lot", items=[("big", "AND HERE'S THE PART", 0.05, 520, AMBER, 70), ("big", "THAT GETS ME", 0.4, 610, AMBER, 70),
        ("num", "~80 YEARS", "80", 840, RED, 140), ("label", "KILLER NEVER IDENTIFIED", "never", 1000, PAPER, 36)]),
 8: dict(bg="la1947", items=[("clip", CLIP, 0.0, 760), ("stamp", ST_UNS, "dahlia", 540, 1120, -9, 0.9), ("cta", "WHO DID IT? COMMENT", "tell", 760),
        ("src", "Sources: LAist, FBI Vault, LAPD, Los Angeles Times, History.com · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "UNSOLVED", "SINCE 1947", i in (7, 8))
Bt.run(19, r"\d|murdered|mailed|never|caught|lot|dahlia|envelope|birth|address|cut|confess|hundreds|grand|no|father|identified",
       r"murdered|never|caught|dahlia|father", SPEC, counter)
