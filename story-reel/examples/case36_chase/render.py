"""Case #36 — The Amtrak Colonial crash (Chase, Maryland, Jan 4 1987). beats.py engine. Non-graphic; nobody pictured, no logos."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
import props as P

T1 = P.tracks(); T2 = P.tracks(True)
QW = P.quote("OFFICIAL CRASH REPORT", ["\u201c...because the whistle port", "was taped, the cab signal", "alerter whistle made no", "audible sound.\u201d"], "NTSB/RAR-88/01", size=52)
CHECK = P.doc("INSIDE THE FREIGHT CAB", [("WARNING WHISTLE", "TAPED OVER", RED), ("SIGNAL LIGHT", "BULB MISSING", RED), ("REQUIRED TEST", "NOT DONE", RED)], seed=11)
CREW = P.doc("THE FREIGHT CREW", [("AT FIRST", "DENIED USING DRUGS", None), ("LATER, THEY TESTIFIED", "SMOKED MARIJUANA IN THE CAB", RED)], seed=13)
CAUSE = P.doc("WHO INVESTIGATORS BLAMED", [("THE ENGINEER", "IMPAIRED BY MARIJUANA", RED), ("RAILROADS + REGULATOR", "NO AUTOMATIC BACKUP", RED)], seed=23)
LAW = P.doc("CONGRESS · 1991", [("ORDERED", "DRUG + ALCOHOL TESTING", None), ("COVERS", "ABOUT 8 MILLION WORKERS", RED)], seed=29)
ST_TAPE = R.make_stamp("TAPED OVER", 110)

SPEC = {
 0: dict(bg="train", items=[("kick", "CHASE, MARYLAND · JAN 4, 1987", -1.0, 300), ("num", "120+ MPH", -0.6, 440, AMBER, 150), ("big", "660 PASSENGERS", -0.6, 580, WHITE, 92),
        ("big", "3 ENGINES IN THE WAY", "three", 760, RED, 78), ("big", "WHY DIDN'T ANYONE", "why", 1230, WHITE, 78), ("big", "HEAR THE ALARM?", "why", 1335, AMBER, 84)]),
 1: dict(bg="seats", items=[("kick", "THE SUNDAY AFTER NEW YEAR'S", "s0", 300), ("big", "THE COLONIAL", "colonial", 440, AMBER, 110), ("label", "WASHINGTON TO BOSTON", "washington", 550, PAPER, 46), ("num", "660", "660", 820, WHITE, 200), ("label", "PASSENGERS", "passengers", 960, PAPER, 46)]),
 2: dict(bg="freight", items=[("big", "3 FREIGHT ENGINES", "three", 380, WHITE, 88), ("img", T1, "same", 540, 850, 0.98)]),
 3: dict(bg="signal", items=[("big", "SLOW DOWN.", "slow", 420, AMBER, 110), ("big", "STOP.", "stop", 560, RED, 150), ("num", "60+ MPH", "60", 1050, WHITE, 150), ("label", "THEY DON'T SLOW DOWN", "60", 1170, PAPER, 44)]),
 4: dict(bg="cab", items=[("big", "THE BACKUP ALARM", "backup", 340, WHITE, 88), ("bg", "whistle", "someone"), ("stamp", ST_TAPE, "tape", 540, 490, -7, 0.95), ("img", QW, "sound", 540, 1200, 0.92)]),
 5: dict(bg="cab", items=[("card", CHECK, "s0", 700), ("big", "NOBODY CAUGHT IT.", "never", 1100, WHITE, 90)]),
 6: dict(bg="signal", items=[("big", "TOO LATE.", "late", 380, RED, 140), ("img", T2, "slide", 540, 860, 0.98)]),
 7: dict(bg="train", items=[("big", "SECONDS LATER", "s0", 380, WHITE, 96), ("big", "EMERGENCY BRAKES", "emergency", 560, AMBER, 86), ("big", "NO ROOM LEFT.", "room", 1130, RED, 112)]),
 8: dict(bg="switch", items=[("dim", 0.0, 50), ("num", "16 KILLED", "s0", 560, RED, 140), ("num", "170+ HURT", "170", 780, WHITE, 120)]),
 9: dict(bg="cab", items=[("card", CREW, "denies", 620), ("big", "THE TESTS COME BACK.", "tests", 990, WHITE, 78)]),
 10: dict(bg="court", items=[("big", "THE ENGINEER: PRISON", "prison", 360, WHITE, 78), ("card", CAUSE, "blame", 760)]),
 11: dict(bg="seats", items=[("card", LAW, "congress", 560), ("big", "PILOTS", "pilots", 850, WHITE, 88), ("big", "TRUCKERS", "truckers", 960, WHITE, 88), ("big", "TRAIN CREWS", "train", 1070, WHITE, 88), ("big", "AND YOU, RIDING ALONG.", "protected", 1230, AMBER, 74)]),
 12: dict(bg="whistle", items=[("dim", 0.0, 50), ("big", "THE CREW?", "crew", 560, WHITE, 110), ("big", "OR THE SYSTEM", "system", 720, AMBER, 96), ("big", "A PIECE OF TAPE BEAT?", "tape", 840, RED, 76), ("cta", "WHO DO YOU BLAME MORE?", "s0", 900),
        ("src", "Sources: NTSB, U.S. Senate and House reports, WTOP · Illustrations are recreations")]),
}
def counter(img, i, t):
    if i in (0, 1, 7): B.counter_chip(img, "SPEED", "120+ MPH", i != 1)
    elif i in (2, 3): B.counter_chip(img, "SIGNAL", "STOP" if i == 3 else "SLOW", i == 3)
    elif i <= 6: B.counter_chip(img, "ALARM", "SILENT", True)
    elif i <= 9: B.counter_chip(img, "KILLED", "16", i == 8)
    else: B.counter_chip(img, "CASE", "CLOSED", False)
Bt.run(36, r"\d|amtrak|colonial|conrail|locomotives|track|alarm|hear|signals|signal|stop|slow|whistle|tape|sound|bulb|missing|test|never|late|brakes|killed|hurt|sixteen|marijuana|tests|"
           r"prison|blame|automatic|congress|drug|alcohol|testing|pilots|truckers|protected|system|crew|backup",
       r"stop|tape|missing|never|late|killed|marijuana|prison|blame", SPEC, counter)
