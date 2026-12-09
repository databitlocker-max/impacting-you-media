"""Case #17 — Amy Bradley, Rhapsody of the Seas, March 1998. beats.py engine."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
CARD = R.make_card("MISSING PERSON · FBI", [("NAME", "AMY LYNN BRADLEY"), ("AGE THEN", "23"), ("LAST SEEN", "MARCH 24, 1998")], w=800, h=440)
CLIP = R.make_clipping("WRIC", "MARCH 24, 2026", "28 years later, family of Amy Bradley still searching for answers")
ST_MISS = R.make_stamp("STILL MISSING", 100); ST_REW = R.make_stamp("$100,000 REWARD", 84)
SPEC = {
 0: dict(bg="balcony", items=[("num", "5:30 AM", "s0", 520, AMBER, 160), ("big", "SHE'S GONE", "gone", 700, RED, 110), ("label", "NEVER FOUND", "never", 830, RED, 40)]),
 1: dict(bg="ship", items=[("kick", "MARCH 24, 1998 · CARIBBEAN", "s0", 340), ("card", CARD, "amy", 820)]),
 2: dict(bg="balcony", items=[("big", "THE CHAIR IS EMPTY", "empty", 600, WHITE, 90), ("label", "KEEP EVERYONE ON BOARD", "s1", 780, AMBER, 36)]),
 3: dict(bg="port", items=[("kick", "CURAÇAO · THE SHIP DOCKS", "s0", 360), ("big", "PASSENGERS WALK OFF", "walk", 640, RED, 86)]),
 4: dict(bg="beach", items=[("big", "REPORTED SIGHTINGS", "s0", 520, AMBER, 86), ("label", "A WOMAN WITH AMY'S TATTOOS", "tattoos", 700, PAPER, 34),
        ("label", "\"MY NAME IS AMY\"", "amy", 800, RED, 40)]),
 5: dict(bg="photos", items=[("big", "A PHOTO", "photo", 600, WHITE, 120), ("label", "THE FAMILY BELIEVES IT MAY BE HER", "believe", 760, AMBER, 32)]),
 6: dict(bg="photos", items=[("kick", "THE FBI IS STILL SEARCHING", "s0", 360), ("stamp", ST_REW, "reward", 540, 700, -7, 0.95)]),
 7: dict(bg="beach", items=[("big", "AND HERE'S THE PART", 0.05, 520, AMBER, 70), ("big", "THAT GETS ME", 0.4, 610, AMBER, 70),
        ("num", "52", "52", 860, RED, 240), ("label", "HER AGE TODAY, IF ALIVE", "52", 1040, PAPER, 34)]),
 8: dict(bg="ship", items=[("clip", CLIP, 0.0, 760), ("stamp", ST_MISS, "happened", 540, 1080, -8, 0.9), ("cta", "WHAT HAPPENED? COMMENT", "tell", 820),
        ("src", "Sources: FBI, WRIC, ABC News, CNN, People · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "MISSING", "28 YEARS", i in (7, 8))
Bt.run(17, r"\d|gone|never|found|balcony|empty|crew|docks|walk|sightings|tattoos|amy|photo|fbi|reward|alive",
       r"gone|never|empty|walk|alive", SPEC, counter)
