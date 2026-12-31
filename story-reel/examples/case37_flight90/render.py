"""Case #37 — Air Florida Flight 90 and the man who gave away the line (Washington, D.C., Jan 13 1982). beats.py engine. Non-graphic; nobody pictured."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
import props as P

CHECK = P.checklist(); GAUGE = P.gauges(); CVR1 = P.cvr1(); CVR2 = P.cvr()
WAIT = P.doc("FLIGHT 90 · JAN 13, 1982", [("ICE CLEARED OFF", "ABOUT 3:10 PM", None), ("TAKEOFF", "JUST BEFORE 4 PM", None), ("SNOW", "STILL FALLING", RED)], seed=67)
LOSS = P.doc("THE COST", [("ON THE PLANE", "74 OF 79 KILLED", RED), ("ON THE BRIDGE", "4 KILLED", RED)], seed=69)
WHO = P.doc("ARLAND D. WILLIAMS JR.", [("AGE", "46", None), ("JOB", "BANK EXAMINER", None), ("FAMILY", "FATHER OF TWO", None), ("REPORTEDLY", "AFRAID OF OPEN WATER", RED)], seed=71)
NTSB = P.doc("NTSB FINDINGS", [("ENGINE ANTI-ICE", "NOT USED", RED), ("TAKEOFF", "SHOULD HAVE BEEN STOPPED", RED)], seed=73)
CLIP = R.make_clipping("THE WASHINGTON POST", "JUN 7, 1983", "Mystery Hero Of Air Crash Is Identified")
ST_GONE = R.make_stamp("GONE", 150)

SPEC = {
 0: dict(bg="ring", items=[("kick", "WASHINGTON, D.C. · JAN 13, 1982", -1.0, 300), ("big", "HE HAD THE LIFELINE.", -0.6, 420, WHITE, 84), ("big", "HE GAVE IT AWAY.", "hands", 1200, AMBER, 104), ("big", "TWICE?", 99.0, 1320, RED, 90), ("big", "WHO WAS HE?", "who", 1340, RED, 110)]),
 1: dict(bg="plane", items=[("kick", "ABOUT AN HOUR EARLIER", "s0", 300), ("big", "AIR FLORIDA FLIGHT 90", "air", 410, WHITE, 84), ("label", "WASHINGTON NATIONAL AIRPORT", "washington", 510, PAPER, 42), ("num", "79", "79", 1160, AMBER, 230), ("label", "PEOPLE ON BOARD", "people", 1330, PAPER, 46)]),
 2: dict(bg="plane", items=[("card", WAIT, "cleared", 560), ("num", "50 MINUTES", "50", 980, RED, 140), ("label", "BETWEEN DE-ICING AND TAKEOFF", "minutes", 1100, PAPER, 42), ("big", "AND IT KEEPS SNOWING.", "snow", 1260, WHITE, 78)]),
 3: dict(bg="switch", items=[("big", "ONE SWITCH", "one", 340, AMBER, 120), ("label", "ENGINE ANTI-ICE", "engine", 460, PAPER, 50), ("card", CHECK, "checklist", 860), ("num", "OFF", "off", 1290, RED, 190)]),
 4: dict(bg="cockpit", items=[("big", "ICE BLOCKS THE SENSOR", "block", 340, WHITE, 80), ("img", GAUGE, "gauge", 540, 780, 0.98), ("big", "THE GAUGE IS WRONG.", "really", 1220, RED, 90)]),
 5: dict(bg="cockpit", items=[("kick", "JUST BEFORE 4 PM · THEY ROLL", "s0", 300), ("img", CVR1, "says", 540, 720, 0.98, "s1"), ("img", CVR2, "s1", 540, 720, 0.98), ("big", "NOBODY STOPS.", "nobody", 1180, RED, 116)]),
 6: dict(bg="cockpit", items=[("big", "IT CAN BARELY CLIMB.", "barely", 340, WHITE, 90), ("bg", "bridge", "less"), ("big", "LESS THAN A MILE AWAY:", "mile", 480, AMBER, 72), ("big", "A BRIDGE", "bridge", 610, WHITE, 130), ("label", "FULL OF TRAFFIC", "full", 730, PAPER, 50)]),
 7: dict(bg="bridge", items=[("flash", "hits"), ("big", "14TH STREET BRIDGE", "14th", 340, WHITE, 92), ("bg", "river", "crashes"), ("num", "78 KILLED", "78", 560, RED, 150), ("card", LOSS, "four", 940)]),
 8: dict(bg="ice", items=[("num", "6", "six", 440, AMBER, 260), ("label", "STILL ALIVE IN THE WATER", "alive", 630, PAPER, 48), ("big", "NOBODY CAN REACH THEM.", "reach", 900, WHITE, 78), ("num", "20 MINUTES", "20", 1130, RED, 130), ("label", "HOLDING ON", "hold", 1250, PAPER, 48)]),
 9: dict(bg="heli", items=[("kick", "U.S. PARK POLICE HELICOPTER", "park", 300), ("bg", "ring", "line"), ("big", "PINNED IN THE WRECKAGE", "pinned", 415, WHITE, 78), ("big", "HE PASSES IT ON.", "attendant", 1200, WHITE, 100), ("big", "THEN AGAIN.", "again", 1330, AMBER, 116)]),
 10: dict(bg="river", items=[("big", "SHE LOSES HER GRIP.", "grip", 360, WHITE, 90), ("label", "JUST SHORT OF THE SHORE", "shore", 470, PAPER, 46), ("bg", "ice", "watching"), ("big", "LENNY SKUTNIK", "lenny", 860, AMBER, 108), ("big", "JUMPS IN.", "jumps", 1000, WHITE, 120)]),
 11: dict(bg="heli", items=[("num", "5 SAFE", "five", 1010, AMBER, 150), ("big", "BACK FOR HIM.", "back", 1180, WHITE, 104), ("bg", "river", "wreckage"), ("stamp", ST_GONE, "gone", 540, 620, -7, 1.3)]),
 12: dict(bg="desk", items=[("big", "WHO WAS HE?", "who", 380, WHITE, 116), ("big", "THE \u201cUNKNOWN HERO\u201d", "unknown", 1160, AMBER, 92), ("label", "FOR MORE THAN A YEAR", "year", 1270, PAPER, 46)]),
 13: dict(bg="desk", items=[("clip", CLIP, "investigation", 430), ("card", WHO, "arland", 960)]),
 14: dict(bg="cockpit", items=[("card", NTSB, "takeoff", 520, "bridge"), ("bg", "dawn", "bridge"), ("big", "THE BRIDGE IT HIT", "hit", 850, WHITE, 90), ("big", "ARLAND D. WILLIAMS JR.", "carries", 1000, AMBER, 82), ("big", "MEMORIAL BRIDGE", "name", 1110, AMBER, 82)]),
 15: dict(bg="ring", items=[("dim", 0.0, 40), ("big", "ALL HE HAD TO DO", "all", 1160, WHITE, 88), ("big", "WAS HOLD ON.", "hold", 1280, AMBER, 112), ("cta", "WOULD YOU LET IT GO?", "would", 860),
        ("src", "Sources: NTSB, FAA, EAA, The Citadel, Reagan Library, Atlanta Fed · Recreations")]),
}
SPEC[0]["items"] = [it for it in SPEC[0]["items"] if it[1] != "TWICE?"]
def counter(img, i, t):
    if i in (0, 15): B.counter_chip(img, "DATE", "JAN 13, 1982", i == 0)
    elif i <= 4: B.counter_chip(img, "ON BOARD", "79", i == 4)
    elif i <= 6: B.counter_chip(img, "TIME", "3:59 PM", True)
    elif i <= 8: B.counter_chip(img, "TIME", "4:01 PM", True)
    elif i <= 10: B.counter_chip(img, "SURVIVORS", "6", True)
    elif i == 11: B.counter_chip(img, "SURVIVORS", "5", True)
    elif i == 12: B.counter_chip(img, "NAME", "UNKNOWN", True)
    else: B.counter_chip(img, "NAME", "A. WILLIAMS", False)
Bt.run(37, r"\d|lifeline|trapped|frozen|hands|else|again|who|snowstorm|snow|ice|antiice|anti-ice|switch|off|dangerous|block|power|less|right|nobody|stops|barely|climb|bridge|killed|alive|freezing|reach|hold|"
           r"passes|line|pinned|attendant|grip|skutnik|jumps|safe|gone|unknown|hero|arland|williams|afraid|water|stopped|name|go",
       r"killed|gone|trapped|off|dangerous|nobody|freezing|afraid", SPEC, counter)
