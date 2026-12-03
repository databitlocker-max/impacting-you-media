#!/usr/bin/env python3
"""Impacting You - suspense thumbnail for a true-story reel (1080x1920).

Usage: python3 make_thumb.py spec.json background.(webp|jpg|png) out.jpg
spec.json: {"case": 3, "t1": "$500 MILLION", "t2": "VANISHED", "stamp": "UNSOLVED",
            "hook": ["81 MINUTES. 13 WORKS.", "NEVER FOUND."], "rot": -8, "c2": [240,180,50]}
  t1 = white line, t2 = red line (c2 overrides its colour, e.g. gold on a red background),
  stamp = red stamp on a dark plate, hook = 1-2 typewriter lines, rot = stamp angle (optional).
Examples for cases #3-#9: examples/thumbnails.json. Then bake it into the reel with bake_thumb.sh.

Safe zones (owner feedback 3 Dec 2026): the Facebook feed shows only the centre 4:5 of a reel cover
(y 285-1635), and in the Reels player the top ~200 px sit under the status bar/icons and the bottom
from ~1680 under the page name and caption. All text here stays inside x 70-1010, y 350-1520.
"""
import sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H=1080,1920
POP="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
MONO="/usr/share/texmf/fonts/opentype/public/lm/lmmonolt10-bold.otf"
GOLD=(240,180,50); RED=(214,24,40); WHITE=(245,245,245)
def fit(text,maxw,start):
    s=start
    while True:
        f=ImageFont.truetype(POP,s)
        if f.getbbox(text)[2]<=maxw or s<60: return f
        s-=4
def make(spec,bg,out):
    im=Image.open(bg).convert("RGB")
    sc=max(W/im.width,H/im.height); im=im.resize((int(im.width*sc+1),int(im.height*sc+1)),Image.LANCZOS)
    x=(im.width-W)//2; y=(im.height-H)//2; im=im.crop((x,y,x+W,y+H))
    im=ImageEnhance.Contrast(im).enhance(1.12)
    # dark gradients top and bottom + vignette
    ov=Image.new("L",(W,H),0); d=ImageDraw.Draw(ov)
    for yy in range(H):
        a=0
        if yy<950: a=max(a,int(235*(1-yy/950)**1.3))
        if yy>1100: a=max(a,int(225*((yy-1100)/820)**1.2))
        d.line([(0,yy),(W,yy)],fill=a)
    black=Image.new("RGB",(W,H),(8,8,10)); im=Image.composite(black,im,ov)
    vig=Image.new("L",(W,H),0); ImageDraw.Draw(vig).ellipse([-300,-200,W+300,H+200],fill=255)
    vig=vig.filter(ImageFilter.GaussianBlur(220)); im=Image.composite(im,black,vig)
    d=ImageDraw.Draw(im)
    # kicker
    kf=ImageFont.truetype(POP,42); k=f"IMPACTING YOU · CASE #{spec['case']}"
    d.text((W/2,400),k,font=kf,fill=GOLD,anchor="mm")
    # title
    f1=fit(spec['t1'],880,130); f2=fit(spec['t2'],900,165)
    y1=455; d.text((W/2,y1),spec['t1'],font=f1,fill=WHITE,anchor="mt",stroke_width=6,stroke_fill=(0,0,0))
    y2=y1+f1.getbbox(spec['t1'])[3]+20
    d.text((W/2,y2),spec['t2'],font=f2,fill=tuple(spec.get('c2',RED)),anchor="mt",stroke_width=7,stroke_fill=(0,0,0))
    # stamp
    sf=fit(spec['stamp'],680,104)
    tw=sf.getbbox(spec['stamp']); tw,th=tw[2]-tw[0],tw[3]-tw[1]
    pad=34; st=Image.new("RGBA",(tw+pad*2+20,th+pad*2+20),(0,0,0,0)); sd=ImageDraw.Draw(st)
    sd.rounded_rectangle([10,10,st.width-10,st.height-10],radius=14,fill=(10,8,8,190),outline=RED+(245,),width=12)
    sd.text((st.width/2,st.height/2),spec['stamp'],font=sf,fill=(236,40,52,255),anchor="mm")
    st=st.rotate(spec.get('rot',-8),expand=True,resample=Image.BICUBIC)
    im.paste(st,(int(W/2-st.width/2),int(1215-st.height/2)),st)
    # hook
    hf=ImageFont.truetype(MONO,44)
    lines=spec['hook'] if isinstance(spec['hook'],list) else [spec['hook']]
    for i,l in enumerate(lines):
        d.text((W/2,1420+i*58),l,font=hf,fill=(225,215,195),anchor="mm",stroke_width=3,stroke_fill=(0,0,0))
    im.save(out,quality=92)
if __name__=="__main__":
    make(json.load(open(sys.argv[1])),sys.argv[2],sys.argv[3])
