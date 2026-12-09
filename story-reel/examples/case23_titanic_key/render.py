"""Case #23 — Titanic's missing binoculars key, 1912. beats.py engine."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE, ICE
import reel_base as B
CARD = R.make_card("WHITE STAR LINE", [("OFFICER", "DAVID BLAIR"), ("REMOVED", "DAYS BEFORE SAILING"), ("IN HIS POCKET", "A KEY")], w=800, h=440)
CLIP = R.make_clipping("THE TELEGRAPH", "AUG 29, 2007", "Key that could have saved the Titanic")
ST_NO = R.make_stamp("NO BINOCULARS", 96); ST_SOLD = R.make_stamp("SOLD: £90,000", 92)
SPEC = {
 0: dict(bg="nest", items=[("stamp", ST_NO, "binoculars", 540, 560, -7, 1.0), ("bg", "key", "s1"), ("big", "ONE FORGOTTEN KEY", "key", 800, AMBER, 90)]),
 1: dict(bg="dock", items=[("kick", "APRIL 1912 · SOUTHAMPTON", "s0", 340), ("card", CARD, "s1", 860)]),
 2: dict(bg="binoculars", items=[("big", "THE BINOCULARS", "binoculars", 600, WHITE, 96), ("label", "LOCKED AWAY?", "locker", 760, RED, 44)]),
 3: dict(bg="nest", items=[("num", "11:40 PM", "s0", 500, AMBER, 150), ("label", "NO MOON", "moon", 660, ICE, 40), ("bg", "iceberg", "s1"),
        ("big", "\"ICEBERG,", "iceberg", 760, WHITE, 110), ("big", "RIGHT AHEAD!\"", "right", 890, RED, 110)]),
 4: dict(bg="iceberg", items=[("flash", "hits"), ("big", "TOO LATE", "s0", 620, RED, 120)]),
 5: dict(bg="iceberg", items=[("dim", 0.0, 100), ("num", "2:20 AM", "s0", 520, AMBER, 140), ("num", "1,500+", "1500", 760, RED, 170), ("label", "LIVES LOST", "die", 920, PAPER, 38)]),
 6: dict(bg="nest", items=[("kick", "FLEET, AT THE INQUIRY:", "s0", 340), ("big", "\"ENOUGH TO GET", "enough", 620, WHITE, 90), ("big", "OUT OF THE WAY\"", "way", 730, RED, 90)]),
 7: dict(bg="key", items=[("big", "AND HERE'S THE PART", 0.05, 480, AMBER, 70), ("big", "THAT GETS ME", 0.4, 570, AMBER, 70), ("clip", CLIP, "s1", 820),
        ("stamp", ST_SOLD, "sold", 540, 1150, -6, 0.85)]),
 8: dict(bg="iceberg", items=[("big", "ONE KEY?", "s0", 620, AMBER, 130), ("cta", "COULD IT? COMMENT", "tell", 700),
        ("src", "Sources: The Telegraph, BBC, U.S. Senate & British inquiries, Encyclopedia Titanica · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "LOOKOUTS", "NO BINOCULARS", i in (0, 3, 4))
Bt.run(23, r"\d|binoculars|key|lookouts|blair|locker|moon|iceberg|ahead|late|hits|die|enough|way|sold",
       r"iceberg|ahead|late|die|hits", SPEC, counter)
