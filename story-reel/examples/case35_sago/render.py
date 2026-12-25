"""Case #35 — The Sago mine disaster and the false "12 alive" (Jan 2-4 2006). beats.py engine. Non-graphic; nobody pictured."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
import props as P

RELAY = P.relay(); LOG = P.log()
Q1 = P.quote("SURVIVOR'S LETTER · APRIL 2006", ["\u201cWe found a sledgehammer,", "and for a long time, we took", "turns pounding away.\u201d"], "RANDAL McCLOY, VIA NPR / AP", size=52)
Q2 = P.quote("SURVIVOR'S LETTER", ["\u201cAt least four of the", "rescuers [air packs]", "did not function.\u201d"], "RANDAL McCLOY, VIA NPR / AP", size=54, seed=33)
TEST = P.doc("INVESTIGATORS' TESTS", [("AIR PACKS", "DID PRODUCE OXYGEN", None)], seed=35)
CAUSE = P.doc("FEDERAL REPORT · MAY 2007", [("MOST LIKELY SPARK", "LIGHTNING", RED), ("MINERS' UNION", "DISAGREED", None)], seed=37)
LAW = P.doc("THE MINER ACT · JUNE 15, 2006", [("PROMISED", "MORE EMERGENCY AIR", None), ("PROMISED", "BETTER COMMUNICATION", None)], seed=39)
CLIP_NPR = R.make_clipping("NPR", "JAN 4, 2006", "Twelve Men Found Dead in West Virginia Coal Mine")
CLIP_CBS = R.make_clipping("CBS NEWS", "JAN 4, 2006", "Hope Turns To Heartbreak At Mine")
ST_NOT = R.make_stamp("NOT TRUE", 120)

SPEC = {
 0: dict(bg="church", items=[("kick", "SAGO, WEST VIRGINIA · JAN 2006", -1.0, 300), ("big", "\u201cTHEY'RE ALIVE!\u201d", -0.6, 430, AMBER, 110), ("num", "12 MINERS", -0.6, 590, WHITE, 130),
        ("stamp", ST_NOT, "isnt", 540, 840, -7, 1.1), ("big", "HOW DID EVERYONE", "how", 1230, WHITE, 78), ("big", "GET IT SO WRONG?", "how", 1335, AMBER, 78)]),
 1: dict(bg="lightning", items=[("kick", "41 HOURS EARLIER", "s0", 300), ("num", "6:26 AM", "626", 440, AMBER, 150), ("label", "JANUARY 2, 2006", "january", 570, PAPER, 44), ("bg", "mine", "explosion"), ("flash", "explosion"),
        ("num", "13 MEN", "13", 860, RED, 150), ("big", "DON'T MAKE IT OUT", "dont", 1000, WHITE, 82)]),
 2: dict(bg="mine", items=[("num", "12 STILL ALIVE", "s0", 400, AMBER, 110), ("big", "TOO MUCH SMOKE", "smoke", 580, WHITE, 88), ("bg", "curtain", "turn"), ("big", "A CURTAIN AGAINST", "curtain", 900, WHITE, 84), ("big", "THE POISON GAS", "poison", 1010, RED, 92)]),
 3: dict(bg="hammer", items=[("big", "TRYING TO BE HEARD", "s0", 340, WHITE, 82), ("img", Q1, "sledgehammer", 540, 760, 0.95), ("big", "NO ANSWER.", "never", 1160, RED, 124)]),
 4: dict(bg="helmet", items=[("img", Q2, "four", 540, 500, 0.95), ("card", TEST, "tested", 1000)]),
 5: dict(bg="mine", items=[("num", "11 HOURS", "11", 440, AMBER, 160), ("label", "BEFORE THE FIRST TEAM GOES IN", "rescue", 570, PAPER, 42), ("bg", "curtain", "late"), ("big", "THEN: THE CURTAIN.", "curtain", 900, WHITE, 90)]),
 6: dict(bg="radio", items=[("img", RELAY, "passed", 540, 620, 0.95), ("img", LOG, "command", 540, 1170, 0.95)]),
 7: dict(bg="bell", items=[("kick", "MINUTES LATER", "s0", 300), ("big", "THE BELLS RING.", "bells", 1350, AMBER, 110)]),
 8: dict(bg="radio", items=[("big", "RESCUERS KNOW.", "rescuers", 380, WHITE, 90), ("big", "THE COMPANY KNOWS IT'S WRONG.", "company", 510, WHITE, 64), ("bg", "church", "yet"), ("num", "ALMOST 3 HOURS", "three", 760, RED, 116), ("label", "BEFORE THE FAMILIES ARE TOLD", "families", 880, PAPER, 44)]),
 9: dict(bg="church", items=[("clip", CLIP_CBS, "s0", 560), ("big", "\u201cWE FRANKLY DIDN'T KNOW", "didnt", 900, WHITE, 70), ("big", "WHAT MESSAGE TO DELIVER\u201d", "message", 1000, AMBER, 70), ("label", "COMPANY CHIEF, VIA NBC NEWS", "message", 1100, PAPER, 36)]),
 10: dict(bg="helmet", items=[("num", "12 DIED", "12", 380, RED, 130), ("big", "1 SURVIVED", "one", 520, WHITE, 100), ("bg", "lightning", "federal"), ("card", CAUSE, "lightning", 820), ("clip", CLIP_NPR, "union", 1230)]),
 11: dict(bg="mine", items=[("card", LAW, "law", 640)]),
 12: dict(bg="bell", items=[("dim", 0.0, 70), ("big", "WARN THEM NOW?", "warned", 560, WHITE, 96), ("big", "OR WAIT TO BE SURE?", "waited", 700, AMBER, 84), ("cta", "WHAT WOULD YOU HAVE DONE?", "warned", 900),
        ("src", "Sources: MSHA, NPR, AP, CBS News, NBC News · Recreations")]),
}
def counter(img, i, t):
    if i == 0: B.counter_chip(img, "REPORTED ALIVE", "12", True)
    elif i <= 5: B.counter_chip(img, "MISSING", "13", i == 1)
    elif i <= 7: B.counter_chip(img, "REPORTED ALIVE", "12", True)
    elif i <= 9: B.counter_chip(img, "ACTUALLY ALIVE", "1", True)
    else: B.counter_chip(img, "SURVIVOR", "1 OF 13", False)
Bt.run(35, r"\d|bells|ring|alive|true|wrong|explosion|smoke|curtain|poison|gas|heard|sledgehammer|never|four|air|packs|oxygen|rescue|radios|passed|command|church|truth|company|"
           r"nobody|families|message|died|survived|lightning|union|law|warned|waited|sure|twelve|thirteen",
       r"wrong|poison|never|explosion|nobody|died|true", SPEC, counter)
