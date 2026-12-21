"""Case #29 — The University of Idaho murders (Moscow, Idaho, Nov 13 2022). beats.py engine.
Non-graphic: no scene detail, no method; victims named only in text; suspect shown only as a blank silhouette."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
import props as P

ROSTER = P.roster()
CHIEF = P.quote("MOSCOW POLICE CHIEF · NOV 16, 2022", ["\u201cWe do not have", "a suspect at this time.\u201d"], "CBS NEWS")
CAR = P.doc("FBI VEHICLE ID", [("SEEN ON CAMERA", "WHITE SEDAN · 4 PASSES", None), ("IDENTIFIED AS", "HYUNDAI ELANTRA", (176, 104, 0))], seed=9)
SUSPECT = R.make_card("REGISTERED OWNER", [("CAR", "2015 WHITE ELANTRA"), ("NAME", "BRYAN KOHBERGER"), ("AGE", "28"), ("PLATES", "PENNSYLVANIA")], w=820, h=440)
PHONE = P.phone_log(); TAG = P.evidence_tag()
LAB = P.doc("IDAHO STATE LAB · TRASH SAMPLE", [("FROM", "FAMILY HOME, PENNSYLVANIA", None), ("RESULT", "LIKELY THE FATHER", RED),
                                               ("OF", "THE SHEATH DNA'S SOURCE", None)], seed=17)
SENT = P.doc("SENTENCE · JULY 23, 2025", [("PLEA", "GUILTY · ALL 4 MURDERS", None), ("DEATH PENALTY", "OFF THE TABLE", None),
                                          ("SENTENCE", "4 LIFE TERMS · NO PAROLE", RED)], seed=23)
DECL = P.quote("AT SENTENCING · ASKED TO SPEAK", ["\u201cI respectfully", "decline.\u201d"], "YAHOO NEWS / AP", size=64)
SERIES = P.series_card()
CLIP_CBS = R.make_clipping("CBS NEWS", "JUL 25, 2025", "Idaho student murders: A timeline of the killings and investigation")
CLIP_NPR = R.make_clipping("NPR", "JAN 5, 2023", "Idaho murders suspect charged")
ST_NONE = R.make_stamp("NO SUSPECT", 110); ST_NAME = R.make_stamp("A NAME", 120); ST_DARK = R.make_stamp("PHONE DARK", 96)
ST_ARR = R.make_stamp("ARRESTED", 120); ST_WHY = R.make_stamp("NO MOTIVE GIVEN", 80)

SPEC = {
 0: dict(bg="house", items=[("kick", "MOSCOW, IDAHO", -1.0, 300), ("big", "NOV 13, 2022", -0.5, 420, AMBER, 96),
        ("num", "4 STUDENTS", "four", 620, RED, 140), ("big", "NO NAME. NO SUSPECT.", "no", 800, WHITE, 76),
        ("label", "HOW DO YOU CATCH SOMEONE", "catch", 960, PAPER, 40), ("big", "WHO LEAVES ALMOST NOTHING?", "catch", 1040, AMBER, 64)]),
 1: dict(bg="house", items=[("kick", "OFF-CAMPUS RENTAL HOUSE", "s0", 300), ("img", ROSTER, "madison", 540, 800, 1.0)]),
 2: dict(bg="desk", items=[("kick", "THREE DAYS LATER", "s0", 300), ("img", CHIEF, "chief", 540, 700, 0.95),
        ("stamp", ST_NONE, "suspect", 560, 960, -7, 1.0), ("big", "FOR WEEKS.", "weeks", 1160, AMBER, 90)]),
 3: dict(bg="cctv", items=[("kick", "NEIGHBORHOOD CAMERAS", "s0", 300), ("num", "3:30 AM", "330", 520, AMBER, 140),
        ("big", "PASS 2", "then", 700, WHITE, 80), ("big", "PASS 3", "and", 800, WHITE, 80),
        ("num", "4:20 AM", "420", 980, RED, 140), ("label", "IT SPEEDS AWAY", "speeds", 1110, PAPER, 40)]),
 4: dict(bg="cctv", items=[("card", CAR, "fbi", 700), ("big", "A CAR ISN'T A NAME", "name", 1010, WHITE, 76),
        ("bg", "lot", "investigators"), ("num", "~20,000", "20000", 1170, AMBER, 140), ("label", "POSSIBLE CARS", "possible", 1300, PAPER, 40)]),
 5: dict(bg="lot", items=[("kick", "WASHINGTON STATE UNIVERSITY", "s0", 300), ("label", "JUST ACROSS THE STATE LINE", "across", 400, AMBER, 38),
        ("card", SUSPECT, "belongs", 820), ("stamp", ST_NAME, "kohberger", 780, 1190, -8, 0.9)]),
 6: dict(bg="phone", items=[("img", PHONE, "phone", 540, 760, 0.95), ("stamp", ST_DARK, "dark", 560, 1190, -6, 1.0),
        ("num", "12+ PINGS", "12", 1340, AMBER, 100), ("label", "NEAR THE HOUSE · BEFORE THAT NIGHT", "12", 1440, PAPER, 34)]),
 7: dict(bg="lab", items=[("big", "WHO WAS INSIDE?", "s0", 460, WHITE, 96), ("img", TAG, "sheath", 540, 860, 0.95)]),
 8: dict(bg="trash", items=[("kick", "PENNSYLVANIA · DEC 27, 2022", "s0", 300), ("big", "THE TRASH", "trash", 440, AMBER, 110),
        ("card", LAB, "lab", 820)]),
 9: dict(bg="arrest", items=[("num", "DEC 30, 2022", "three", 560, AMBER, 130), ("stamp", ST_ARR, "arrested", 540, 800, -8, 1.1),
        ("clip", CLIP_NPR, "pennsylvania", 1250)]),
 10: dict(bg="court", items=[("kick", "BOISE, IDAHO", "s0", 300), ("card", SENT, "pleads", 760)]),
 11: dict(bg="court", items=[("big", "HOW: ANSWERED", "how", 330, WHITE, 80), ("big", "WHY?", "why", 600, RED, 170),
        ("img", DECL, "sentencing", 540, 960, 0.95)]),
 12: dict(bg="desk", items=[("kick", "AFTER THE GAG ORDER", "s0", 300), ("img", SERIES, "series", 540, 820, 1.0),
        ("clip", CLIP_CBS, "prime", 1330)]),
 13: dict(bg="house", items=[("dim", 0.0, 90), ("big", "A CONVICTION.", "conviction", 520, WHITE, 100), ("big", "NO REASON.", "reason", 660, RED, 110),
        ("cta", "WHY DO YOU THINK HE DID IT?", "why", 820),
        ("src", "Sources: CBS News, AP, NPR, Yahoo News · Illustrations are recreations")]),
}
def counter(img, i, t):
    if i <= 4: B.counter_chip(img, "SUSPECT", "NONE", i in (0, 2))
    elif i <= 8: B.counter_chip(img, "SUSPECT", "NAMED", i == 5)
    else: B.counter_chip(img, "CASE", "CLOSED" if i >= 10 else "ARREST", i == 9)
Bt.run(29, r"\d|four|students|killed|suspect|catch|nothing|white|elantra|hyundai|cameras|name|kohberger|phone|dark|pinged|dna|sheath|trash|"
           r"father|arrested|guilty|life|parole|why|declines|prime|reason|conviction",
       r"killed|suspect|dark|dna|arrested|guilty|why|declines|reason|nothing", SPEC, counter)
