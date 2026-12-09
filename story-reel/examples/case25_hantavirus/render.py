"""Case #25 — The 1993 Four Corners hantavirus outbreak. beats.py engine."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE, GREEN
import reel_base as B
CARD = R.make_card("CDC · OUTBREAK 1993", [("REGION", "FOUR CORNERS"), ("BY JUNE 7", "24 CASES"), ("DEATHS", "HALF")], w=800, h=440)
CLIP = R.make_clipping("HEALIO", "MAY 4, 2026", "Hantavirus outbreak suspected of killing three on cruise ship")
ST_NEW = R.make_stamp("NEW VIRUS", 110); ST_SN = R.make_stamp("SIN NOMBRE", 110)
SPEC = {
 0: dict(bg="desert", items=[("kick", "1993 · AMERICAN SOUTHWEST", "s0", 340), ("big", "DYING IN DAYS", "dying", 620, RED, 104), ("big", "NO IDEA WHY", "s1", 760, WHITE, 96)]),
 1: dict(bg="hospital", items=[("kick", "MAY 1993 · NEW MEXICO", "s0", 340), ("label", "19 · MARATHON RUNNER", "marathon", 600, AMBER, 40),
        ("big", "HIS FIANCÉE'S FUNERAL", "funeral", 760, WHITE, 76), ("big", "SAME SYMPTOMS", "same", 900, RED, 96)]),
 2: dict(bg="hospital", items=[("num", "5", "five", 600, RED, 260), ("label", "YOUNG · HEALTHY · SAME DEATH", "s0", 820, AMBER, 36)]),
 3: dict(bg="desert", items=[("card", CARD, "s0", 780)]),
 4: dict(bg="lab", items=[("kick", "THE CDC RACES IN", "s0", 340), ("label", "LESS THAN 3 WEEKS", "three", 560, AMBER, 40), ("stamp", ST_NEW, "brandnew", 540, 780, -7, 1.0)]),
 5: dict(bg="mouse", items=[("big", "THE DEER MOUSE", "deer", 560, AMBER, 96), ("num", "10×", "ten", 780, RED, 200), ("label", "MORE MICE AFTER A WET WINTER", "wet", 960, WHITE, 34)]),
 6: dict(bg="desert", items=[("big", "AND HERE'S THE PART", 0.05, 500, AMBER, 70), ("big", "THAT GETS ME", 0.4, 590, AMBER, 70),
        ("label", "NAVAJO HEALERS ALREADY KNEW", "navajo", 800, WHITE, 38)]),
 7: dict(bg="lab", items=[("stamp", ST_SN, "sin", 540, 600, -6, 1.0), ("big", "THE VIRUS WITH NO NAME", "virus", 840, WHITE, 76)]),
 8: dict(bg="shed", items=[("num", "1 IN 3", "one", 480, RED, 170), ("label", "NEVER SWEEP UP DROPPINGS", "sweep", 680, AMBER, 38),
        ("big", "SPRAY WITH BLEACH FIRST", "spray", 820, GREEN, 72), ("clip", CLIP, 0.1, 1110)]),
 9: dict(bg="mouse", items=[("big", "DID YOU KNOW?", "s0", 620, AMBER, 100), ("cta", "DID YOU KNOW? COMMENT", "tell", 700),
        ("src", "Sources: CDC, NIH, New Mexico Dept. of Health, Smithsonian, Healio · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "CASES", "24 · HALF DIED" if i >= 3 else "?", i >= 2)
Bt.run(25, r"\d|dying|days|funeral|died|same|five|cdc|virus|mouse|mice|ten|navajo|sin|nombre|bleach|droppings|die",
       r"dying|died|dead|die|virus", SPEC, counter)
