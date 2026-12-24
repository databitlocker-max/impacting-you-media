"""Case #32 — The Delphi murders: how the conviction came undone. beats.py engine.
Non-graphic: no method, no scene detail; victims named only in text; Allen shown only as a blank silhouette, never called the killer."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
import props as P

NAMES = P.doc("FEBRUARY 13, 2017 · DELPHI", [("AGE 13", "ABBY WILLIAMS", None), ("AGE 14", "LIBBY GERMAN", None)], seed=9)
PHONE = P.phone_video(); TIP = P.tip_sheet(); VOTE = P.tally()
ALLEN = R.make_card("WHO LEFT THAT TIP", [("NAME", "RICHARD ALLEN"), ("HOME", "DELPHI, INDIANA"), ("WORKED AT", "LOCAL CVS"), ("SAID", "WAS ON THE TRAIL")], w=820, h=480)
LAB = P.doc("STATE LAB · UNSPENT ROUND", [("FOUND", "NEAR THE GIRLS", None), ("STATE'S CLAIM", "CYCLED THROUGH ALLEN'S GUN", RED)], seed=14)
HOLE = P.doc("THE DEFENSE SAYS", [("FINGERPRINTS", "NONE LINK HIM", None), ("DNA", "NONE LINKS HIM", None)], seed=15)
CONF = P.doc("PRISON · BEFORE TRIAL", [("CONFESSED TO", "HIS WIFE", None), ("CONFESSED TO", "GUARDS", None), ("CONFESSED TO", "A PSYCHOLOGIST", None)], seed=19)
VERD = P.doc("STATE OF INDIANA v. ALLEN", [("VERDICT · NOV 11, 2024", "GUILTY", RED), ("SENTENCE · DEC 20, 2024", "130 YEARS", RED)], seed=23)
QCOURT = P.quote("COURT OF APPEALS · DEC 18, 2026", ["\u201cHe confessed while", "starving, sleepless,", "and psychotic.\u201d"], "QUOTED BY CBS NEWS", size=60)
MISS = P.doc("WHAT THE JURY DIDN'T HEAR", [("1", "OTHER POSSIBLE SUSPECTS", None), ("2", "EXPERT ON THE BULLET MATCH", None)], seed=29)
QDIS = P.quote("JUDGE ALTICE · DISSENT", ["\u201c...a fair trial,", "not a perfect trial...\u201d"], "QUOTED BY FOX 32 CHICAGO", size=62)
QNO = P.quote("THE MAJORITY OPINION", ["\u201cWe express no opinion", "on Allen's guilt", "or innocence.\u201d"], "QUOTED BY CBS NEWS", size=56, seed=27)
CLIP_CBS = R.make_clipping("CBS NEWS CHICAGO", "DEC 18, 2026", "Indiana appeals court overturns Richard Allen's convictions in Delphi murders of Libby German, Abby Williams")
CLIP_AP = R.make_clipping("AP / PBS NEWS", "DEC 20, 2024", "Indiana man sentenced to 130 years in prison for 2017 killings of 2 teenage girls")
ST_OVER = R.make_stamp("OVERTURNED", 116); ST_CLEAR = R.make_stamp("CLEARED", 116); ST_ARR = R.make_stamp("ARRESTED", 120)
ST_GUILTY = R.make_stamp("GUILTY", 130)

SPEC = {
 0: dict(bg="court", items=[("kick", "DELPHI, INDIANA", -1.0, 300), ("num", "130 YEARS", -0.6, 470, RED, 170),
        ("stamp", ST_OVER, "start", 540, 720, -7, 1.05), ("clip", CLIP_CBS, "court", 1120, "e0"),
        ("big", "WHAT DID THE JURY HEAR", "s1", 980, WHITE, 74), ("big", "THAT IT SHOULDN'T HAVE?", "never", 1090, AMBER, 74)]),
 1: dict(bg="bridge", items=[("kick", "MONON HIGH BRIDGE", "s0", 300), ("num", "FEB 13, 2017", "feb", 440, AMBER, 120), ("card", NAMES, "abby", 800)]),
 2: dict(bg="bridge", items=[("kick", "LIBBY'S PHONE", "s0", 300), ("img", PHONE, "recording", 540, 770, 0.92),
        ("label", "A MAN WALKS TOWARD THEM", "man", 1250, PAPER, 42), ("big", "\u201cDOWN THE HILL.\u201d", "down", 1360, RED, 100)]),
 3: dict(bg="creek", items=[("kick", "THE NEXT DAY", "s0", 300), ("big", "A VIDEO.", "video", 560, WHITE, 100), ("big", "A VOICE.", "voice", 690, WHITE, 100),
        ("num", "5+ YEARS", "five", 900, AMBER, 150), ("big", "NO NAME.", "name", 1090, RED, 120)]),
 4: dict(bg="tips", items=[("kick", "SEPTEMBER 2022", "s0", 300), ("label", "A VOLUNTEER OPENS A BOX", "volunteer", 400, AMBER, 42),
        ("card", TIP, "three", 800), ("stamp", ST_CLEAR, "cleared", 680, 1190, -8, 1.0)]),
 5: dict(bg="tips", items=[("card", ALLEN, "richard", 620), ("bg", "lab", "states"), ("card", LAB, "unspent", 1130)]),
 6: dict(bg="arrest", items=[("num", "OCTOBER 2022", "s0", 420, AMBER, 110), ("stamp", ST_ARR, "arrested", 540, 640, -7, 1.0), ("card", HOLE, "lawyers", 1040)]),
 7: dict(bg="corridor", items=[("kick", "IN PRISON · AWAITING TRIAL", "s0", 300), ("card", CONF, "wife", 720), ("big", "AGAIN.", "again", 1090, WHITE, 90), ("big", "AND AGAIN.", "again#2", 1210, RED, 110)]),
 8: dict(bg="court", items=[("num", "30+", "30", 420, AMBER, 190), ("label", "CONFESSIONS SHOWN TO THE JURY", "confessions", 560, PAPER, 42),
        ("card", VERD, "november", 830), ("clip", CLIP_AP, "november", 1220), ("stamp", ST_GUILTY, "guilty", 790, 860, -10, 0.68)]),
 9: dict(bg="cell", items=[("big", "BUT LOOK AT THIS.", "s0", 320, WHITE, 70), ("num", "5 MONTHS", "five", 500, AMBER, 160), ("label", "SOLITARY CONFINEMENT", "solitary", 640, PAPER, 46),
        ("num", "10 DAYS", "ten", 850, WHITE, 120), ("label", "AFTER THE CONFESSIONS BEGAN", "confessions", 960, PAPER, 42), ("label", "PRISON PSYCHIATRIST FINDS HIM", "psychiatrist", 1070, AMBER, 40), ("big", "PSYCHOTIC", "psychotic", 1190, RED, 130)]),
 10: dict(bg="court", items=[("num", "DEC 18, 2026", "s0", 330, AMBER, 110), ("card", VOTE, "indianas", 640),
        ("img", QCOURT, "confessed", 540, 1140, 0.95)]),
 11: dict(bg="lab", items=[("big", "AND WHAT WAS MISSING?", "s0", 400, WHITE, 76), ("card", MISS, "evidence", 740), ("big", "HOW GOOD WAS THE MATCH?", "matched", 1100, AMBER, 66)]),
 12: dict(bg="court", items=[("kick", "THE THIRD JUDGE", "s0", 300), ("img", QDIS, "entitled", 540, 560, 0.95), ("img", QNO, "clear", 540, 1040, 0.95)]),
 13: dict(bg="court", items=[("kick", "WHAT HAPPENS NEXT", "s0", 300), ("label", "THE STATE CAN STILL ASK", "state", 440, AMBER, 44), ("big", "INDIANA SUPREME COURT", "supreme", 540, WHITE, 80),
        ("big", "IF THE RULING STANDS:", "if", 780, PAPER, 60), ("num", "NEW TRIAL", "new", 920, RED, 150), ("big", "NO CONFESSIONS", "those", 1090, WHITE, 100)]),
 14: dict(bg="bridge", items=[("dim", 0.0, 60), ("big", "NEARLY 10 YEARS.", "ten", 460, WHITE, 104), ("big", "STILL NO END.", "ten", 590, RED, 100),
        ("cta", "SHOULD THOSE CONFESSIONS COUNT?", "should", 940), ("src", "Sources: CBS, AP, Fox 32, ABC7, Oxygen, IndyStar · Illustrations are recreations")]),
}
def counter(img, i, t):
    if i == 0: B.counter_chip(img, "VERDICT", "VOID?", True)
    elif i <= 4: B.counter_chip(img, "SUSPECT", "NONE", i == 3)
    elif i <= 7: B.counter_chip(img, "SUSPECT", "NAMED", i == 5)
    elif i <= 9: B.counter_chip(img, "VERDICT", "GUILTY", i == 8)
    else: B.counter_chip(img, "VERDICT", "REVERSED", i == 10)
Bt.run(32, r"\d|guilty|girls|years|court|jury|never|down|hill|video|voice|name|cleared|wrong|richard|allen|bullet|gun|arrested|dna|fingerprints|confess|"
           r"confesses|confessions|confessed|solitary|psychotic|overturned|throws|suspects|expert|fair|perfect|innocent|supreme|new|trial|count",
       r"guilty|never|dead|wrong|cleared|confess|psychotic|throws|starving|sleepless|innocent", SPEC, counter)
