"""Case #33 — The Dupont Plaza Hotel fire (San Juan, Dec 31 1986). beats.py engine. Non-graphic; nobody pictured."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
import props as P

WARN = P.doc("BEFORE THE FIRE", [("RECEIVED", "MENACING LETTERS", None), ("RECEIVED", "BOMB THREATS", None), ("REPORTED", "3 SMALL FIRES", RED)], seed=9)
VOTE = P.ballot(); MAP = P.path_map()
CITE = P.doc("FEDERAL SAFETY CITATIONS · 1987", [("OSHA CITED", "5 LOCKED EXITS", RED), ("OSHA CITED", "10 BLOCKED PASSAGEWAYS", RED), ("PENALTY", "$527,400", None)], seed=14)
TOWER = P.doc("THE GUEST TOWER", [("SPRINKLERS", "NONE", RED), ("FIRE ALARM", "NOT WORKING", RED)], seed=15)
SENT = P.doc("THREE HOTEL WORKERS", [("PLEA · APRIL 1987", "GUILTY", RED), ("SENTENCES", "UP TO 99 YEARS", RED), ("PAROLED", "ONE IN 2001 · ONE IN 2002", None)], seed=23)
LAW = P.doc("PUBLIC LAW 101-391", [("PASSED", "1990", None), ("NAME", "HOTEL AND MOTEL FIRE SAFETY ACT", None)], seed=29)
QATF = P.quote("ATF · OFFICIAL HISTORY", ["\u201cWithin 45 seconds, a front", "of black smoke followed", "by flames swept through", "the lobby...\u201d"], "ATF.GOV", size=52)
CLIP_CSM = R.make_clipping("CHRISTIAN SCIENCE MONITOR", "JAN 21, 1987", "San Juan hotel fire extends trend of violence in labor negotiations")
ST_ARR = R.make_stamp("ARRESTED", 120); ST_CH = R.make_stamp("CHAINED SHUT", 110)

SPEC = {
 0: dict(bg="can", items=[("kick", "SAN JUAN, PUERTO RICO", -1.0, 300), ("big", "NEW YEAR'S EVE, 1986", -0.6, 410, AMBER, 84),
        ("num", "97 DEAD", -0.6, 560, RED, 160), ("big", "ONE SMALL CAN.", "one", 720, WHITE, 104),
        ("big", "HOW DID IT GO SO WRONG?", "how", 1330, AMBER, 70)]),
 1: dict(bg="hotel", items=[("kick", "THE DUPONT PLAZA HOTEL", "s0", 300), ("big", "FULL FOR THE HOLIDAY", "full", 420, WHITE, 80),
        ("bg", "lobby", "behind"), ("big", "WORKERS vs. MANAGEMENT", "workers", 700, AMBER, 72), ("clip", CLIP_CSM, "bitter", 1080)]),
 2: dict(bg="lobby", items=[("big", "THE WARNING SIGNS", "s0", 340, WHITE, 84), ("card", WARN, "menacing", 680),
        ("label", "WHAT GUESTS WERE TOLD", "guests", 1010, PAPER, 40), ("big", "\u201cNOT SPECIFICALLY", "told", 1110, AMBER, 74), ("big", "THREATENED\u201d", "told", 1210, AMBER, 74)]),
 3: dict(bg="meeting", items=[("kick", "THAT AFTERNOON", "s0", 300), ("img", VOTE, "votes", 540, 630, 0.98), ("num", "3:30 PM", "330", 1010, RED, 150), ("label", "MINUTES AFTER THE VOTE", "minutes", 1140, PAPER, 42)]),
 4: dict(bg="ballroom", items=[("kick", "THE SOUTH BALLROOM", "s0", 300), ("big", "NEW FURNITURE,", "new", 440, WHITE, 84), ("big", "STILL IN BOXES", "boxes", 550, WHITE, 84),
        ("bg", "can", "lights"), ("big", "ALL OF IT IS FUEL.", "fuel", 760, RED, 100)]),
 5: dict(bg="ballroom", items=[("num", "10 MINUTES", "ten", 420, AMBER, 130), ("flash", "erupts"), ("red", "erupts", 99.0), ("img", MAP, "45", 540, 830, 0.95), ("big", "45 SECONDS", "45", 1290, RED, 120)]),
 6: dict(bg="casino", items=[("kick", "INSIDE THE CASINO", "s0", 300), ("big", "THEY RUN.", "run", 460, WHITE, 120), ("big", "MAIN ENTRANCE: ON FIRE", "main", 640, RED, 74),
        ("bg", "door", "other"), ("big", "THE OTHER DOORS?", "other", 820, AMBER, 84), ("stamp", ST_CH, "chained", 540, 1040, -7, 1.0)]),
 7: dict(bg="door", items=[("big", "MOST VICTIMS WERE HERE", "most", 380, WHITE, 74), ("card", CITE, "federal", 800)]),
 8: dict(bg="hotel", items=[("card", TOWER, "s0", 520), ("bg", "roof", "climb"), ("big", "SO THEY CLIMB.", "climb", 780, WHITE, 100), ("big", "LIFTED OFF THE ROOF", "helicopters", 1330, AMBER, 82)]),
 9: dict(bg="court", items=[("num", "JAN 13, 1987", "s0", 380, AMBER, 120), ("stamp", ST_ARR, "arrested", 540, 580, -7, 0.95), ("card", SENT, "plead", 960)]),
 10: dict(bg="sprinkler", items=[("big", "IT CHANGED HOTELS", "changed", 340, WHITE, 88), ("card", LAW, "congress", 620), ("big", "LOOK UP.", "look", 940, AMBER, 140),
        ("label", "SPRINKLER  +  SMOKE DETECTOR", "sprinkler", 1080, PAPER, 44)]),
 11: dict(bg="can", items=[("dim", 0.0, 60), ("big", "ONE SMALL CAN.", "one", 540, WHITE, 96), ("bg", "door", "doors"), ("big", "DOORS THAT", "doors", 670, RED, 96), ("big", "WOULDN'T OPEN.", "wouldnt", 780, RED, 96),
        ("big", "THE MEN WHO LIT IT?", "men", 980, WHITE, 78), ("big", "THE HOTEL THAT LOCKED IT?", "hotel", 1100, AMBER, 70),
        ("cta", "WHO DO YOU BLAME MORE?", "who", 900), ("src", "Sources: ATF, NIST, UPI, NFPA, EBSCO, Primera Hora, Firehouse · Illustrations are recreations")]),
}
def counter(img, i, t):
    if i <= 2: B.counter_chip(img, "DATE", "DEC 31, 1986", False)
    elif i == 8: B.counter_chip(img, "SPRINKLERS", "NONE", True)
    elif i <= 5: B.counter_chip(img, "TIME", "3:30 PM", i >= 4)
    elif i <= 8: B.counter_chip(img, "EXITS", "LOCKED", True)
    else: B.counter_chip(img, "CASE", "CLOSED", i == 9)
Bt.run(33, r"\d|fire|can|hotel|threats|letters|fires|strike|midnight|minutes|furniture|fuel|erupts|smoke|flames|casino|exits|entrance|chained|shut|locked|sprinklers|"
           r"alarm|roof|helicopters|guilty|parole|congress|law|look|sprinkler|detector|blame|arrested|kill",
       r"kill|wrong|erupts|flames|chained|shut|locked|victims|guilty|blame|fuel", SPEC, counter)
