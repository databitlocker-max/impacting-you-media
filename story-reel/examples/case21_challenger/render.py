"""Case #21 — Challenger: the engineers' warning, Jan 1986. beats.py engine. No disaster imagery beyond a distant plume."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE, ICE
import reel_base as B
CARD = R.make_card("STS-51-L · CHALLENGER", [("CREW", "7"), ("INCLUDING", "TEACHER C. MCAULIFFE"), ("LAUNCH", "JAN 28, 1986")], w=820, h=440)
CLIP = R.make_clipping("NPR", "JAN 28, 2016", "30 Years After Explosion, Challenger Engineer Still Blames Himself")
ST_NO = R.make_stamp("DON'T LAUNCH", 100); ST_GO = R.make_stamp("LAUNCH APPROVED", 88)
SPEC = {
 0: dict(bg="meeting", items=[("big", "\"STOP THE LAUNCH\"", "begged", 600, RED, 96), ("label", "THE NIGHT BEFORE", "s0", 360, AMBER, 38)]),
 1: dict(bg="pad", items=[("kick", "JANUARY 27, 1986 · FLORIDA", "s0", 340), ("num", "20s °F", "20s", 560, ICE, 150), ("card", CARD, "s1", 900)]),
 2: dict(bg="oring", items=[("label", "MORTON THIOKOL ENGINEERS", "s0", 360, AMBER, 36), ("big", "THE O-RINGS", "orings", 600, WHITE, 110), ("big", "COULD FAIL", "fail", 740, RED, 110)]),
 3: dict(bg="meeting", items=[("kick", "LATE-NIGHT CALL", "s0", 340), ("num", "53 °F", "53", 600, AMBER, 170), ("stamp", ST_NO, "launch", 540, 860, -6, 0.95)]),
 4: dict(bg="meeting", items=[("label", "BOSSES GO OFF THE LINE", "s0", 360, AMBER, 36), ("big", "\"TAKE OFF YOUR", "take", 640, WHITE, 78),
        ("big", "ENGINEERING HAT\"", "engineering", 740, RED, 78)]),
 5: dict(bg="meeting", items=[("dim", 0.0, 80), ("stamp", ST_GO, "approved", 540, 660, -7, 1.0)]),
 6: dict(bg="pad", items=[("num", "36 °F", "s0", 520, ICE, 170), ("label", "11:38 AM", "1138", 700, AMBER, 44), ("bg", "sky", "s1"),
        ("num", "73 SECONDS", "73", 880, RED, 130)]),
 7: dict(bg="meeting", items=[("big", "AND HERE'S THE PART", 0.05, 500, AMBER, 70), ("big", "THAT GETS ME", 0.4, 590, AMBER, 70),
        ("big", "\"IT'S GOING TO BLOW UP\"", "blow", 800, RED, 76), ("clip", CLIP, "s2", 1120)]),
 8: dict(bg="sky", items=[("big", "WOULD YOU SPEAK UP?", "s0", 620, AMBER, 90), ("cta", "WOULD YOU? COMMENT", "tell", 700),
        ("src", "Sources: Rogers Commission report, NASA, NPR, NYT, Smithsonian · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "TEMP", "36°F" if i >= 6 else ("53°F MIN" if i >= 3 else "FREEZING"), i >= 5)
Bt.run(21, r"\d|launch|freezing|twenties|o-rings|cold|fail|53|privately|hat|reverses|approved|seconds|blow|blamed|spoken",
       r"fail|reverses|approved|blow|breaks", SPEC, counter)
