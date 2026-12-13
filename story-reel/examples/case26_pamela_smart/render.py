"""Case #26 — Pamela Smart, Derry NH, 1990. beats.py engine."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
CARD = R.make_card("CASE FILE · DERRY, N.H.", [("VICTIM", "GREGG SMART, 24"), ("DATE", "MAY 1, 1990"), ("ACCUSED", "PAMELA SMART, 22")], w=800, h=440)
TAPE = R.make_card("POLICE RECORDINGS", [("WITNESS", "CECELIA PIERCE"), ("PHONE CALLS", "TAPED"), ("MEETINGS", "WORE A WIRE")], w=800, h=440)
CLIP91 = R.make_clipping("AP / ROANOKE TIMES", "MARCH 23, 1991", "N.H. TEACHER GUILTY OF MURDER, CONSPIRACY")
CLIP26 = R.make_clipping("ASSOCIATED PRESS", "SEPT 17, 2026", "A judge rejects Pamela Smart's latest bid for a new trial")
ST_LIFE = R.make_stamp("LIFE · NO PAROLE", 92); ST_STAGED = R.make_stamp("STAGED", 120); ST_DEN = R.make_stamp("DENIED", 120)
ST_FREE = R.make_stamp("RELEASED 2015", 96, (60, 200, 110))
SPEC = {
 0: dict(bg="tv", items=[("kick", "DECEMBER 16, 2026", "s0", 330), ("big", "A NEW DOCUMENTARY", "documentary", 560, WHITE, 84), ("big", "PAMELA SMART", "pamela", 670, AMBER, 110),
        ("kick", "BACK TO 1990...", "s1", 860, RED)]),
 1: dict(bg="hallway", items=[("kick", "WINNACUNNET HIGH SCHOOL · N.H.", "s0", 330), ("num", "22", "22", 540, AMBER, 220), ("label", "MEDIA COORDINATOR", "media", 720, PAPER, 36),
        ("label", "MARRIED TO GREGG", "s1", 820, AMBER, 36)]),
 2: dict(bg="hallway", items=[("big", "A STUDENT", "student", 560, WHITE, 100), ("big", "BILLY FLYNN", "billy", 680, AMBER, 96), ("num", "15", "15", 900, RED, 240)]),
 3: dict(bg="condo", items=[("kick", "WHAT PROSECUTORS SAID", "s0", 330), ("big", "\"GREGG GONE FOR GOOD\"", "gone", 600, RED, 76),
        ("bg", "money", "s2"), ("num", "$140,000", "140000", 800, AMBER, 150), ("label", "LIFE INSURANCE POLICY", "insurance", 960, PAPER, 34)]),
 4: dict(bg="condo", items=[("big", "NOT BY HER OWN HAND", "s0", 520, WHITE, 76), ("num", "1 + 3", "billy", 700, RED, 180), ("label", "BILLY + THREE OF HIS FRIENDS", "three", 880, AMBER, 32)]),
 5: dict(bg="condo", items=[("card", CARD, "s0", 760), ("stamp", ST_STAGED, "staged", 540, 1090, -8, 1.0)]),
 6: dict(bg="tape", items=[("kick", "ANOTHER STUDENT · CECELIA PIERCE", "s0", 330), ("card", TAPE, "s1", 760), ("big", "CAUGHT ON TAPE", "tape", 1110, RED, 90)]),
 7: dict(bg="court", items=[("kick", "THE TRIAL · 1991", "s0", 330), ("label", "BROADCAST LIVE ON TV", "live", 440, AMBER, 34), ("clip", CLIP91, "s1", 760, "s2"),
        ("stamp", ST_LIFE, "life", 540, 760, -7, 1.0)]),
 8: dict(bg="prison", items=[("stamp", ST_FREE, "s0", 540, 560, -6, 0.95), ("label", "BILLY FLYNN · AFTER 25 YEARS", "flynn", 760, PAPER, 34), ("big", "SHE'S STILL INSIDE", "s1", 940, RED, 96)]),
 9: dict(bg="prison", items=[("big", "AND HERE'S THE PART", 0.05, 480, AMBER, 70), ("big", "THAT GETS ME", 0.4, 570, AMBER, 70), ("num", "36 YEARS", "36", 760, AMBER, 140),
        ("stamp", ST_DEN, "no", 540, 960, -8, 1.0), ("bg", "statehouse", "s3"), ("label", "2025 · GOVERNOR: NO HEARING", "s3", 1150, RED, 34)]),
 10: dict(bg="letter", items=[("kick", "2024 · LETTER TO THE GOVERNOR", "s0", 330), ("big", "\"I AM THE ONE", "i", 620, WHITE, 90), ("big", "TO BLAME\"", "blame", 730, RED, 100)]),
 11: dict(bg="tape", items=[("kick", "2026 · BACK IN COURT", "s0", 330), ("big", "WORDS YOU CAN'T HEAR?", "words", 560, AMBER, 76), ("clip", CLIP26, "s1", 900)]),
 12: dict(bg="prison", items=[("big", "SHOULD SHE", "s0", 600, WHITE, 100), ("big", "EVER GO FREE?", "free", 710, AMBER, 100), ("cta", "YES OR NO? COMMENT", "tell", 800),
        ("src", "Sources: AP, NH Supreme Court (State v. Smart, 1993), Boston Globe, PBS NewsHour, What's on Netflix · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "SENTENCE", "LIFE" if i >= 7 else "?", i >= 7)
Bt.run(26, r"\d|netflix|documentary|pamela|student|billy|flynn|gone|insurance|three|shot|dead|staged|burglary|wire|tape|convicted|life|parole|free|inside|no|blame|hearing|dismissed",
       r"shot|dead|staged|convicted|life|parole|no|blame|dismissed", SPEC, counter)
