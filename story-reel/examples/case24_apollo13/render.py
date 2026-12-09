"""Case #24 — Apollo 13, April 1970. beats.py engine."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE, ICE, GREEN
import reel_base as B
CARD = R.make_card("APOLLO 13 CREW", [("COMMANDER", "JIM LOVELL"), ("CM PILOT", "JACK SWIGERT"), ("LM PILOT", "FRED HAISE")], w=800, h=440)
CLIP = R.make_clipping("UPI", "APRIL 17, 1970", "Astronauts land safely in crippled Apollo 13")
ST_ABORT = R.make_stamp("MOON LANDING: ABORTED", 76); ST_HOME = R.make_stamp("ALL 3 HOME", 110, (60, 200, 110))
SPEC = {
 0: dict(bg="space", items=[("num", "200,000 MILES", "s0", 540, AMBER, 120), ("flash", "explodes"), ("red", "explodes"), ("big", "RUNNING OUT OF AIR", "air", 760, RED, 84)]),
 1: dict(bg="rocket", items=[("kick", "APRIL 1970 · TO THE MOON", "s0", 340), ("card", CARD, "lovell", 860)]),
 2: dict(bg="space", items=[("num", "56 HOURS", "s0", 500, AMBER, 140), ("flash", "bang"), ("red", "alarms"), ("big", "\"HOUSTON, WE'VE HAD", "houston", 740, WHITE, 76),
        ("big", "A PROBLEM\"", "problem", 840, RED, 100)]),
 3: dict(bg="space", items=[("big", "AN OXYGEN TANK BLEW", "s0", 560, RED, 80), ("stamp", ST_ABORT, "landing", 540, 780, -6, 0.9), ("label", "NOW: GET HOME ALIVE", "home", 1000, AMBER, 40)]),
 4: dict(bg="cabin", items=[("big", "AQUARIUS", "aquarius", 600, WHITE, 110), ("label", "THE LUNAR MODULE BECOMES A LIFEBOAT", "lifeboat", 760, AMBER, 30)]),
 5: dict(bg="cabin", items=[("num", "38 °F", "s0", 500, ICE, 170), ("label", "CO2 BUILDING UP", "carbon", 680, RED, 40), ("big", "SQUARE FILTERS", "square", 820, WHITE, 80),
        ("big", "ROUND SLOTS", "round", 920, RED, 80)]),
 6: dict(bg="fix", items=[("kick", "BAGS · CARDBOARD · TAPE", "s0", 340), ("big", "\"THE MAILBOX\"", "mailbox", 640, AMBER, 104), ("big", "IT WORKS", "works", 780, GREEN, 104)]),
 7: dict(bg="splash", items=[("kick", "APRIL 17 · SPLASHDOWN", "s0", 340), ("stamp", ST_HOME, "three", 540, 640, -5, 1.0), ("clip", CLIP, "home", 1000)]),
 8: dict(bg="space", items=[("big", "AND HERE'S THE PART", 0.05, 480, AMBER, 70), ("big", "THAT GETS ME", 0.4, 570, AMBER, 70),
        ("big", "\"A SUCCESSFUL FAILURE\"", "successful", 760, WHITE, 74), ("big", "A TINY SWITCH", "switch", 900, RED, 90)]),
 9: dict(bg="space", items=[("big", "COULD YOU STAY CALM?", "s0", 620, AMBER, 86), ("cta", "STAY CALM? COMMENT", "tell", 700),
        ("src", "Sources: NASA, UPI, Smithsonian Air & Space, Apollo 13 Review Board · Illustrations")]),
}
def counter(img, i, t): B.counter_chip(img, "CREW", "3 SAFE" if i >= 7 else "3 ABOARD", 0 < i < 7 and i >= 2)
Bt.run(24, r"\d|explodes|air|bang|alarms|problem|oxygen|tank|moon|alive|aquarius|lifeboat|degrees|carbon|square|round|mailbox|works|splashdown|home|switch",
       r"explodes|bang|alarms|problem|blown|carbon|round", SPEC, counter)
