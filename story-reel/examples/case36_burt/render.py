"""Case #36 — Marilee Burt (Littleton, Colorado, 1970): arrest after 56 years. beats.py engine. Non-graphic; nobody pictured."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
import props as P

Q1 = P.quote("HER BROTHER, TO DENVER7", ["\u201cI went right back", "to that same spot,", "and she was gone.\u201d"], "RAMON BURT, VIA DENVER7", size=58)
CAR = P.doc("WITNESS ACCOUNT · AFFIDAVIT", [("VEHICLE", "GREEN AND WHITE", None), ("SEEN", "DRIVING SLOWLY PAST HER", RED)], seed=41)
COACH = P.doc("EARLY SUSPECT", [("WHO", "HER GYMNASTICS COACH", None)], seed=43)
CLEAR = P.doc("DNA RESULTS · BY 1998", [("GYMNASTICS COACH", "CLEARED", RED), ("A LONG LIST OF OTHERS", "CLEARED", RED)], seed=45)
CODIS = P.doc("NATIONAL DNA DATABASE", [("SUSPECT PROFILE", "ENTERED 1998", None), ("RESULT", "NO MATCH", RED)], seed=47)
TREE = P.tree()
LEWIS = P.doc("WILLIAM LEWIS · IN 1970", [("AGE", "18", None), ("SCHOOL", "A DIFFERENT HIGH SCHOOL", None), ("LIVED", "A FEW MILES AWAY", RED)], seed=49)
ORDER = P.doc("COURT ORDER · DEC 2026", [("REQUIRED", "A DNA SAMPLE", RED)], seed=51)
CHARGE = P.doc("CHARGED · DEC 2026", [("COUNTS", "MURDER AND KIDNAPPING", RED), ("STATUS", "NOT CONVICTED", None)], seed=53)
CLIP = R.make_clipping("AP", "DEC 28, 2026", "DNA evidence leads to murder charges 56 years after Colorado teen's killing")
ST_CL = R.make_stamp("CLEARED", 120); ST_GONE = R.make_stamp("GONE", 150)

SPEC = {
 0: dict(bg="road", items=[("kick", "LITTLETON, COLORADO · FEB 26, 1970", -1.0, 300), ("big", "HE SAW THE VAN.", -0.6, 430, WHITE, 108), ("big", "THAT WAS HIS SISTER.", "sister", 560, AMBER, 84),
        ("stamp", ST_GONE, "gone", 540, 980, -7, 1.1), ("num", "56 YEARS", "56", 1240, RED, 130)]),
 1: dict(bg="gym", items=[("kick", "THAT EVENING", "s0", 300), ("big", "MARILEE BURT", "marilee", 430, WHITE, 112), ("label", "15 · CHEERLEADER", "cheerleader", 540, AMBER, 48), ("bg", "phone", "calls"), ("big", "SHE NEEDS A RIDE.", "ride", 1330, WHITE, 90)]),
 2: dict(bg="phone", items=[("big", "A MIX-UP.", "mixup", 340, AMBER, 120), ("label", "FAMILY: AT THE SCHOOL", "school", 1180, PAPER, 50), ("label", "MARILEE: AT A FRIEND'S HOUSE", "friends", 1270, PAPER, 50), ("bg", "road", "marilee"), ("big", "SO SHE WALKS.", "walk", 480, WHITE, 104)]),
 3: dict(bg="road", items=[("img", Q1, "s0", 540, 520, 0.92), ("card", CAR, "green", 1090)]),
 4: dict(bg="canyon", items=[("kick", "THE NEXT DAY", "s0", 300), ("big", "DEER CREEK CANYON", "deer", 420, WHITE, 90), ("bg", "road", "who"), ("big", "WHO WAS SHE", "who", 900, WHITE, 100), ("big", "TALKING TO?", "talking", 1020, AMBER, 112)]),
 5: dict(bg="gym", items=[("card", COACH, "suspect", 560), ("bg", "evidence", "evidence"), ("big", "THEY KEPT IT ALL.", "evidence", 980, WHITE, 90), ("bg", "lab", "science"), ("num", "DNA", "dna", 1180, AMBER, 200)]),
 6: dict(bg="lab", items=[("big", "IT ISN'T HIM.", "isnt", 360, WHITE, 112), ("card", CLEAR, "1998", 760), ("stamp", ST_CL, "cleared", 540, 1220, -7, 1.0)]),
 7: dict(bg="lab", items=[("big", "DNA. BUT NO NAME.", "name", 360, AMBER, 92), ("card", CODIS, "database", 820)]),
 8: dict(bg="evidence", items=[("big", "SHERIFF TO SHERIFF", "sheriff", 380, WHITE, 88), ("bg", "phone", "2013"), ("num", "2013", "2013", 1210, AMBER, 150), ("big", "STILL NO ANSWER.", "answer", 1360, RED, 92)]),
 9: dict(bg="lab", items=[("kick", "2024 · A LAB IN TEXAS", "s0", 300), ("big", "WHOSE DNA IS THIS?", "whose", 420, WHITE, 82), ("big", "WHO ARE HIS RELATIVES?", "relatives", 1330, AMBER, 74), ("img", TREE, "who", 540, 850, 0.95)]),
 10: dict(bg="evidence", items=[("big", "A NAME HER FRIEND NEVER HEARD", "name", 360, WHITE, 70), ("card", LEWIS, "william", 800)]),
 11: dict(bg="corridor", items=[("kick", "DENVER · DECEMBER 2026", "s0", 300), ("big", "HE SAYS HE NEVER KNEW HER", "never", 440, WHITE, 90), ("label", "HIS ACCOUNT, PER THE AFFIDAVIT", "never", 545, PAPER, 36), ("card", ORDER, "court", 940)]),
 12: dict(bg="lab", items=[("big", "LIKELY HIS", "likely", 360, AMBER, 110), ("label", "STATE LAB, VIA CNN / KUSA", "likely", 460, PAPER, 36), ("bg", "court", "arrested"), ("clip", CLIP, "arrested", 700), ("card", CHARGE, "charged", 1130)]),
 13: dict(bg="court", items=[("big", "THIS ISN'T OVER.", "isnt", 360, WHITE, 100), ("big", "NOT CONVICTED", "convicted", 520, AMBER, 100), ("label", "LAWYER: HE HAS DEMENTIA", "dementia", 660, PAPER, 48), ("num", "JAN 8", "january", 1240, RED, 170), ("label", "NEXT COURT DATE", "january", 1370, PAPER, 44)]),
 14: dict(bg="evidence", items=[("big", "IT WAS THERE", "waiting", 620, WHITE, 100), ("big", "SINCE 1970.", "1970", 745, AMBER, 112), ("big", "56 YEARS LATER:", "56", 940, WHITE, 90), ("cta", "CAN THERE STILL BE JUSTICE?", "justice", 900),
        ("src", "Sources: AP, Denver7, CNN, Cowboy State Daily · Recreations")]),
}
def counter(img, i, t):
    if i <= 3: B.counter_chip(img, "YEAR", "1970", i == 0)
    elif i <= 5: B.counter_chip(img, "ARRESTS", "0", True)
    elif i <= 7: B.counter_chip(img, "YEARS UNSOLVED", "28", True)
    elif i == 8: B.counter_chip(img, "YEARS UNSOLVED", "43", True)
    elif i == 9: B.counter_chip(img, "YEARS UNSOLVED", "54", True)
    elif i <= 11: B.counter_chip(img, "YEARS UNSOLVED", "56", True)
    else: B.counter_chip(img, "ARRESTS", "1", False)
Bt.run(36, r"\d|van|sister|gone|took|marilee|burt|cheerleader|ride|walk|green|white|slowly|arrest|canyon|killed|who|coach|evidence|dna|cleared|name|match|mother|answer|texas|relatives|william|lewis|"
           r"court|order|likely|arrested|charged|murder|kidnapping|convicted|dementia|waiting|justice",
       r"gone|killed|murder|kidnapping|never|no|dies", SPEC, counter)
