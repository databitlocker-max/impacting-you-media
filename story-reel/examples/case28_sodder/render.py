"""Case #28 — The Sodder children, Fayetteville, West Virginia, Christmas 1945. beats.py engine.
Non-graphic: fire only at a distance, no remains shown, family shown only as blank silhouettes."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
import props as P

CARD = R.make_card("THE SODDER FAMILY", [("PARENTS", "GEORGE & JENNIE"), ("CHILDREN", "10"), ("HOME CHRISTMAS EVE", "9")], w=820, h=440)
ROSTER = P.roster()
CAUSE = P.doc("CAUSE OF FIRE", [("OFFICIAL RULING", "FAULTY WIRING", None), ("BUT", "LIGHTS STAYED ON", (176, 104, 0)),
                                 ("PHONE LINE", "CUT, NOT BURNED?", RED)], seed=7)
THREAT = P.threat(); BOARD = P.billboard(); ENV = P.envelope(); BACK = P.photo_back(); BONES = P.bones_report()
CLIP_SM = R.make_clipping("SMITHSONIAN", "DEC 25, 2012", "The Children Who Went Up in Smoke")
CLIP_NPR = R.make_clipping("NPR", "DEC 23, 2005", "Mystery of Missing Children Haunts W.Va. Town")
ST_UNS = R.make_stamp("UNSOLVED", 120); ST_WRONG = R.make_stamp("WRONG NUMBER", 92); ST_GONE = R.make_stamp("GONE", 120)
ST_DEAD = R.make_stamp("WON'T START", 96); ST_ACC = R.make_stamp("\"ACCIDENT\"", 100); ST_NOFIRE = R.make_stamp("NO SIGN OF FIRE", 84)
ST_SILENT = R.make_stamp("NEVER REPORTED BACK", 70)

SPEC = {
 0: dict(bg="fire", items=[("kick", "FAYETTEVILLE, W. VA.", -1.0, 300), ("big", "CHRISTMAS 1945", -0.5, 420, AMBER, 96),
        ("num", "5 CHILDREN", "five", 620, RED, 150), ("big", "NEVER SEEN AGAIN", "never", 790, WHITE, 84),
        ("stamp", ST_UNS, "proved", 540, 1060, -8, 1.0)]),
 1: dict(bg="house", items=[("kick", "FAYETTEVILLE, WEST VIRGINIA", "s0", 300), ("card", CARD, "sodder", 820),
        ("label", "ONE SON WAS AWAY", "nine", 1150, PAPER, 34)]),
 2: dict(bg="phone", items=[("kick", "AROUND MIDNIGHT", "s0", 300), ("big", "RING... RING...", "rings", 470, AMBER, 96),
        ("label", "A NAME SHE DIDN'T KNOW", "name", 620, PAPER, 36), ("label", "LAUGHTER · CLINKING GLASSES", "laughter", 720, AMBER, 36),
        ("stamp", ST_WRONG, "wrong", 540, 980, -7, 1.0)]),
 3: dict(bg="house", items=[("kick", "DOWNSTAIRS", "s0", 300), ("big", "LIGHTS STILL ON", "lights", 500, AMBER, 90),
        ("big", "DOOR UNLOCKED", "unlocked", 640, RED, 90), ("label", "SHE LOCKS UP · BACK TO BED", "locks", 800, PAPER, 36)]),
 4: dict(bg="house", items=[("flash", "bang"), ("big", "BANG.", "bang", 480, RED, 170), ("label", "ON THE ROOF · THEN A ROLLING SOUND", "rolling", 660, PAPER, 34),
        ("bg", "smoke", "half"), ("num", "~30 MIN LATER", "half", 860, AMBER, 110), ("big", "SMOKE", "smoke", 1040, RED, 130)]),
 5: dict(bg="fire", items=[("kick", "ABOUT 1 A.M.", "s0", 300), ("big", "6 GET OUT", "out", 440, WHITE, 96),
        ("img", ROSTER, "five", 540, 900, 1.0)]),
 6: dict(bg="trucks", items=[("big", "THE LADDER?", "ladder", 420, WHITE, 100), ("stamp", ST_GONE, "gone", 540, 590, -8, 1.0),
        ("big", "2 COAL TRUCKS", "trucks", 800, AMBER, 96), ("stamp", ST_DEAD, "neither", 540, 980, 6, 1.0),
        ("label", "BOTH HAD WORKED THE DAY BEFORE", "both", 1160, PAPER, 34)]),
 7: dict(bg="ash", items=[("label", "THE FIRE CHIEF ARRIVES", "s0", 380, PAPER, 36), ("num", "8:00 AM", "8", 560, AMBER, 170),
        ("big", "THE HOUSE IS ASH", "ash", 800, RED, 96)]),
 8: dict(bg="desk", items=[("card", CAUSE, "s0", 720), ("stamp", R.make_stamp("CUT?", 120), "cut", 800, 1050, -10, 0.9)]),
 9: dict(bg="smoke", items=[("kick", "MONTHS EARLIER", "s0", 300), ("img", THREAT, "warned", 540, 700, 0.95, "partner"),
        ("label", "THE CORONER'S JURY", "jury", 760, PAPER, 38), ("big", "INCLUDED HIS PARTNER", "jury", 880, AMBER, 76),
        ("stamp", ST_ACC, "accident", 540, 1080, -7, 1.0)]),
 10: dict(bg="ash", items=[("kick", "1949 · THE DIG", "s0", 300), ("card", BONES, "bones", 700),
        ("stamp", ST_NOFIRE, "sign", 560, 1020, -7, 0.95), ("clip", CLIP_SM, "fire", 1310)]),
 11: dict(bg="smoke", items=[("kick", "ROUTE 16 · FAYETTEVILLE", "s0", 300), ("img", BOARD, "billboard", 540, 800, 0.95),
        ("num", "~40 YEARS", "40", 1300, AMBER, 110)]),
 12: dict(bg="desk", items=[("label", "POSTMARKED: KENTUCKY", "kentucky", 330, AMBER, 38), ("img", ENV, "photo", 540, 720, 0.95, "back"),
        ("img", BACK, "back", 540, 760, 1.15, "detective"), ("big", "THE DETECTIVE", "detective", 600, WHITE, 90),
        ("stamp", ST_SILENT, "never", 540, 820, -6, 1.0)]),
 13: dict(bg="house", items=[("big", "AND HERE'S THE PART", 0.05, 440, AMBER, 70), ("big", "THAT GETS ME", 0.4, 530, AMBER, 70),
        ("num", "SYLVIA · AGE 3", "sylvia", 740, WHITE, 100), ("big", "DIED IN 2021", "2021", 900, RED, 90),
        ("clip", CLIP_NPR, "waiting", 1300)]),
 14: dict(bg="fire", items=[("dim", 0.0, 90), ("big", "WHAT HAPPENED", "s0", 560, AMBER, 100), ("big", "TO THEM?", "s0", 680, AMBER, 100),
        ("cta", "TELL ME IN THE COMMENTS", "tell", 800),
        ("src", "Sources: Smithsonian, NPR (Dec 23, 2005) · Illustrations are recreations")]),
}
def counter(img, i, t):
    if i in (1, 2, 3, 4): B.counter_chip(img, "HOME", "9 OF 10")
    else: B.counter_chip(img, "MISSING", "5", i in (0, 5, 6, 7))
Bt.run(28, r"\d|christmas|burns|never|five|proved|ten|nine|midnight|rings|wrong|lights|unlocked|bang|rolling|smoke|gone|neither|ash|wiring|cut|"
           r"burned|destroyed|jury|accident|bones|billboard|kidnapped|murdered|alive|kentucky|louis|sylvia|waiting|ladder|trucks|start|chief",
       r"burns|never|bang|smoke|gone|ash|cut|destroyed|murdered|kidnapped|accident|neither", SPEC, counter)
