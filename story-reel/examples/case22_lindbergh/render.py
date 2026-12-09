"""Case #22 — The Lindbergh kidnapping, 1932. beats.py engine."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE, GREEN
import reel_base as B
CARD = R.make_card("RANSOM NOTE", [("FOUND", "ON THE WINDOWSILL"), ("DEMAND", "$50,000"), ("PAID IN", "GOLD CERTIFICATES")], w=800, h=440)
CLIP = R.make_clipping("THE NEW YORK TIMES", "MARCH 2, 1932", "LINDBERGH BABY KIDNAPPED FROM HOME OF PARENTS ON FARM NEAR PRINCETON")
ST_SER = R.make_stamp("SERIAL Nos. RECORDED", 80); ST_MATCH = R.make_stamp("MATCH", 120); ST_FED = R.make_stamp("FEDERAL CRIME", 96)
SPEC = {
 0: dict(bg="crib", items=[("big", "AN EMPTY CRIB", "empty", 560, WHITE, 104), ("bg", "ladder", "ladder"), ("big", "A LADDER", "ladder", 720, RED, 110)]),
 1: dict(bg="farm", items=[("kick", "MARCH 1, 1932 · NEW JERSEY", "s0", 340), ("clip", CLIP, "s1", 900)]),
 2: dict(bg="ladder", items=[("card", CARD, "s0", 760), ("label", "OUTSIDE: A BROKEN LADDER", "s1", 1110, RED, 36)]),
 3: dict(bg="cemetery", items=[("kick", "A BRONX CEMETERY · NIGHT", "s0", 340), ("big", "\"JOHN\"", "john", 600, AMBER, 120), ("stamp", ST_SER, "serial", 540, 860, -7, 0.9)]),
 4: dict(bg="crib", items=[("dim", 0.0, 90), ("big", "NEVER CAME HOME", "s0", 700, RED, 96)]),
 5: dict(bg="gas", items=[("kick", "2½ YEARS LATER · MANHATTAN", "s0", 340), ("big", "A GOLD CERTIFICATE", "gold", 600, AMBER, 84), ("label", "PLATE NUMBER WRITTEN ON THE BILL", "license", 780, WHITE, 32)]),
 6: dict(bg="gas", items=[("num", "$13,000+", "s0", 520, GREEN, 150), ("label", "RANSOM MONEY IN HIS GARAGE", "garage", 680, AMBER, 34),
        ("bg", "ladder", "s1"), ("stamp", ST_MATCH, "attic", 540, 900, -8, 1.0)]),
 7: dict(bg="farm", items=[("big", "CONVICTED", "convicted", 560, RED, 104), ("big", "\"INNOCENT\"", "innocent", 720, WHITE, 100)]),
 8: dict(bg="farm", items=[("big", "AND HERE'S THE PART", 0.05, 520, AMBER, 70), ("big", "THAT GETS ME", 0.4, 610, AMBER, 70), ("stamp", ST_FED, "federal", 540, 860, -6, 1.0)]),
 9: dict(bg="cemetery", items=[("big", "THE RIGHT MAN?", "s0", 620, AMBER, 100), ("cta", "RIGHT MAN? COMMENT", "tell", 720),
        ("src", "Sources: FBI History, The New York Times, NJ State Police Museum, Britannica · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "RANSOM", "$50,000", i in (2, 3))
Bt.run(22, r"\d|crib|ladder|lindbergh|nursery|ransom|john|gold|serial|never|home|license|garage|attic|executed|innocent|federal",
       r"crib|ladder|taken|never|attic|executed", SPEC, counter)
