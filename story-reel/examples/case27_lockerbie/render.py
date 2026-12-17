"""Case #27 — Pan Am Flight 103, Lockerbie, 1988. beats.py engine."""
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE,"..",".."))
import beats as Bt
from beats import R, RED, AMBER, PAPER, WHITE
import reel_base as B
CARD = R.make_card("PAN AM · FLIGHT 103", [("FROM","LONDON"),("TO","NEW YORK"),("DATE","DEC 21, 1988")], w=800, h=440)
CLIP = R.make_clipping("REUTERS", "OCT 5, 2026", "Judge sets new US trial in Lockerbie bombing case for January 2027")
ST_CONV = R.make_stamp("CONVICTED", 110); ST_EV = R.make_stamp("EVIDENCE", 110)
SPEC = {
 0: dict(bg="evidence", items=[("kick","LOCKERBIE · 1988",0.0,300),("big","A SCRAP OF SHIRT",0.05,420,AMBER,92),("num","270","270",640,RED,220)]),
 1: dict(bg="jet", items=[("kick","DECEMBER 21, 1988","s0",300),("big","4 DAYS BEFORE CHRISTMAS","four",430,AMBER,70),("card",CARD,"pan",1090)]),
 2: dict(bg="jet", items=[("num","35","35",500,AMBER,240),("big","STUDENTS","students",720,WHITE,100),("label","SYRACUSE UNIVERSITY · HEADING HOME","syracuse",860,PAPER,32)]),
 3: dict(bg="jet", items=[("num","38 MIN","s0",420,AMBER,130),("num","31,000 FT","31000",600,AMBER,130),("flash","explodes"),("bg","town","explodes"),
        ("big","LOCKERBIE","lockerbie",820,RED,120),("label","SCOTLAND","scottish",950,PAPER,36)]),
 4: dict(bg="town", items=[("kick","THE SEARCH BEGINS",0.0,320),("num","845","845",620,RED,260),("big","SQUARE MILES","square",840,WHITE,90)]),
 5: dict(bg="evidence", items=[("kick","THE FIND","s0",300),("big","A PIECE OF SHIRT","shirt",430,WHITE,86),("big","+ A CIRCUIT BOARD","circuit",550,RED,80),("stamp",ST_EV,"board",770,720,-10,0.8)]),
 6: dict(bg="evidence", items=[("big","BOMB TIMER","timer",380,RED,110),("big","TO A SHOP IN MALTA","malta",540,AMBER,74),("big","TO LIBYAN AGENTS","libyan",680,AMBER,74)]),
 7: dict(bg="town", items=[("stamp",ST_CONV,"convicted",540,420,-8,1.0),("clip",CLIP,"another",900),("label","THE ACCUSED DENIES IT","denies",1180,PAPER,40)]),
 8: dict(bg="laundry", items=[("kick","AND HERE'S THE PART THAT GETS ME","s0",300),("big","WASHED & IRONED","washed",480,AMBER,96),
        ("num","11,000+","families",700,AMBER,150),("label","BELONGINGS SENT HOME","families",850,PAPER,36)]),
 9: dict(bg="laundry", items=[("big","FOR A STRANGER?","stranger",620,AMBER,100),("cta","TELL ME IN THE COMMENTS","would",860),
        ("src","Sources: FBI, Reuters, Syracuse University, The National · Illustrations")]),
}
def counter(img,i,t): B.counter_chip(img,"VICTIMS","270",i in (3,4))
Bt.run(27, r"\d|shirt|murder|christmas|students|explodes|lockerbie|circuit|bomb|timer|malta|libyan|convicted|denies|washed|ironed|stranger",
       r"murder|explodes|bomb|convicted", SPEC, counter)
