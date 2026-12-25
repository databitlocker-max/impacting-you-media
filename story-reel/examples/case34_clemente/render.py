"""Case #34 — Roberto Clemente's last flight (San Juan, Dec 31 1972). beats.py engine. Non-graphic; nobody pictured, no team marks."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
import props as P

SHIP = P.doc("RELIEF TO NICARAGUA", [("SENT", "3 SHIPMENTS", None), ("REPORTED", "SOME TAKEN BY OFFICIALS", RED)], seed=9)
PLANE = P.doc("CARGO PLANE · DC-7", [("LAST FLOWN", "SEPTEMBER 1972", None), ("DEC 2, 1972", "ROLLED INTO A DITCH", RED)], seed=11)
CREW = P.doc("THE CREW THAT NIGHT", [("PILOT", "CERTIFIED", None), ("COPILOT (THE OWNER)", "NOT CERTIFIED FOR IT", RED), ("FLIGHT ENGINEER", "NONE FOUND", RED)], seed=13)
WEIGHT = P.weight(); RADIO = P.radio()
COURT = P.doc("CLEMENTE v. UNITED STATES", [("1976 · TRIAL COURT", "OFFICIALS NEGLIGENT", RED), ("ON APPEAL", "REVERSED", RED)], seed=23)
HALL = P.doc("HALL OF FAME · MARCH 20, 1973", [("NORMAL WAIT", "5 YEARS", None), ("CLEMENTE", "11 WEEKS", RED), ("FIRST", "LATIN AMERICAN PLAYER ELECTED", None)], seed=29)
CLIP_MLB = R.make_clipping("MLB.COM", "APR 17, 2020", "He braved ocean, sharks to search for Clemente")
CLIP_HOF = R.make_clipping("BASEBALL HALL OF FAME", "BASEBALLHALL.ORG", "Clemente elected to Hall of Fame only months after crash")
ST_REV = R.make_stamp("REVERSED", 120); ST_OVER = R.make_stamp("TOO HEAVY", 110)

SPEC = {
 0: dict(bg="prop", items=[("kick", "SAN JUAN, PUERTO RICO", -1.0, 300), ("big", "NEW YEAR'S EVE, 1972", -0.6, 400, AMBER, 84), ("big", "ROBERTO CLEMENTE'S", -0.6, 530, WHITE, 86),
        ("big", "LAST FLIGHT", -0.6, 650, RED, 130), ("big", "WHY WAS HE ON THAT PLANE?", "why", 1340, AMBER, 70)]),
 1: dict(bg="field", items=[("kick", "SEPTEMBER 30, 1972", "s0", 300), ("num", "3,000", "3000", 520, AMBER, 230), ("label", "HITS · PITTSBURGH PIRATES", "3000", 690, PAPER, 44),
        ("big", "HIS LAST REGULAR-SEASON HIT", "last", 1000, RED, 66)]),
 2: dict(bg="ruins", items=[("num", "DEC 23, 1972", "s0", 380, AMBER, 120), ("big", "MANAGUA, NICARAGUA", "managua", 520, WHITE, 84), ("big", "THOUSANDS KILLED", "thousands", 760, RED, 92), ("bg", "crates", "clemente"), ("big", "HE STARTS SENDING HELP", "starts", 980, WHITE, 76)]),
 3: dict(bg="crates", items=[("card", SHIP, "s0", 560), ("big", "SO HE DECIDES:", "decision", 900, WHITE, 84), ("big", "HE'LL GO HIMSELF", "deliver", 1030, AMBER, 104)]),
 4: dict(bg="engine", items=[("big", "THE PLANE", "s0", 340, WHITE, 100), ("card", PLANE, "flown", 660), ("num", "4 WEEKS", "four", 1010, RED, 140), ("label", "BEFORE THE FLIGHT", "four", 1130, PAPER, 44)]),
 5: dict(bg="prop", items=[("big", "WHO WAS FLYING IT?", "s0", 360, WHITE, 84), ("card", CREW, "owner", 740)]),
 6: dict(bg="crates", items=[("kick", "THEN THEY LOAD IT", "s0", 300), ("img", WEIGHT, "runway", 540, 700, 0.98), ("stamp", ST_OVER, "over", 560, 1140, -7, 1.0)]),
 7: dict(bg="sea2", items=[("num", "9:20 PM", "920", 380, AMBER, 150), ("img", RADIO, "tower", 540, 720, 0.98), ("big", "IT NEVER DOES.", "never", 1080, RED, 110)]),
 8: dict(bg="sea", items=[("kick", "THE ATLANTIC", "s0", 300), ("num", "1.5 MILES", "mile", 460, AMBER, 140), ("label", "FROM SHORE", "shore", 580, PAPER, 44), ("big", "ALL 5 ON BOARD KILLED", "five", 820, WHITE, 78), ("big", "HE WAS NEVER FOUND", "found", 960, RED, 86)]),
 9: dict(bg="sea2", items=[("big", "MANNY SANGUILLÉN", "manny", 360, WHITE, 90), ("label", "TEAMMATE · FRIEND", "teammate", 460, AMBER, 44), ("clip", CLIP_MLB, "diving", 740), ("big", "NOT AT THE MEMORIAL.", "memorial", 1050, WHITE, 78), ("big", "IN THE WATER.", "ocean", 1170, AMBER, 104)]),
 10: dict(bg="court", items=[("card", COURT, "judge", 560), ("stamp", ST_REV, "reverses", 540, 960, -7, 1.1)]),
 11: dict(bg="field2", items=[("card", HALL, "players", 620), ("clip", CLIP_HOF, "elected", 1060, "today"), ("big", "THE ROBERTO CLEMENTE", "today", 1010, WHITE, 76), ("big", "AWARD", "today", 1120, AMBER, 120)]),
 12: dict(bg="ball", items=[("dim", 0.0, 50), ("big", "ANOTHER SHIPMENT?", "another", 560, WHITE, 86), ("big", "HE GOT ON THE PLANE.", "got", 700, RED, 82), ("cta", "WOULD YOU HAVE GONE?", "would", 860),
        ("src", "Sources: U.S. courts, MLB.com, Hall of Fame, SABR, WSB-TV · Recreations")]),
}
def counter(img, i, t):
    if i in (0, 12): B.counter_chip(img, "DATE", "DEC 31, 1972", i == 0)
    elif i == 1: B.counter_chip(img, "HITS", "3,000", True)
    elif i <= 3: B.counter_chip(img, "QUAKE", "DEC 23", False)
    elif i <= 7: B.counter_chip(img, "FLIGHT", "N500AE", i == 7)
    elif i <= 9: B.counter_chip(img, "SEARCH", "UNDERWAY", i == 9)
    else: B.counter_chip(img, "CASE", "CLOSED", i == 10)
Bt.run(34, r"\d|clemente|clementes|baseball|plane|hit|last|earthquake|thousands|help|shipments|corrupt|himself|september|ditch|owner|certified|engineer|pounds|over|limit|takeoff|"
           r"coming|back|around|never|killed|found|sanguillén|diving|ocean|friend|negligent|reverses|lose|elected|award|name|gone",
       r"never|killed|corrupt|ditch|over|negligent|lose|reverses", SPEC, counter)
