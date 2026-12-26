"""End card: page photo + follow (Facebook/Instagram) or subscribe (YouTube) button. Usage: endcard.py follow|subscribe dur out.mp4"""
import os, sys, math, subprocess, importlib.util
from PIL import Image, ImageDraw, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,"..","..","..")
sys.argv, ARGS = ["x","none"], sys.argv[1:]
sp=importlib.util.spec_from_file_location("R", os.path.join(HERE,"..","..","render.py")); R=importlib.util.module_from_spec(sp); sp.loader.exec_module(R)
MODE, DUR, OUT = ARGS[0], float(ARGS[1]), ARGS[2]
W,H,FPS=1080,1920,30; F=R.F; ease=R.ease; eob=R.eob
AMBER,PAPER,RED,WHITE=R.AMBER,R.PAPER,R.RED,R.WHITE
bg=Image.open(os.environ.get("EC_BG", os.path.join(HERE,"art","house.webp"))).convert("RGB").resize((W,H)).filter(ImageFilter.GaussianBlur(18))
bg=Image.blend(bg,Image.new("RGB",(W,H),(6,5,6)),0.78)
logo=Image.open(os.path.join(ROOT,"story-reel","brand","page_icon.jpg")).convert("RGB").resize((330,330),Image.LANCZOS)
m=Image.new("L",(330,330),0); ImageDraw.Draw(m).ellipse([6,6,323,323],fill=255); logo.putalpha(m)
ring=Image.new("RGBA",(430,430),(0,0,0,0)); dr=ImageDraw.Draw(ring); dr.ellipse([30,30,400,400],outline=AMBER+(255,),width=10)
glow=ring.filter(ImageFilter.GaussianBlur(16))
_BTN=dict(follow=((24,119,242),"FOLLOW","FOLLOWING"), subscribe=((226,24,36),"SUBSCRIBE","SUBSCRIBED"))
TAP=2.4
def tick(d,x,y,s,col,w=9): d.line([(x,y),(x+s*0.38,y+s*0.38),(x+s,y-s*0.5)],fill=col,width=w,joint="curve")
def frame(t,f):
    img=bg.copy().convert("RGBA"); d=ImageDraw.Draw(img,"RGBA")
    # logo pop
    k=eob(t/0.45); cx,cy=540,560
    if k>0.01:
        g=glow.resize((int(430*k),)*2); img.alpha_composite(g,(cx-g.width//2,cy-g.height//2))
        l=logo.resize((max(1,int(330*k)),)*2,Image.LANCZOS); img.alpha_composite(l,(cx-l.width//2,cy-l.height//2))
        r=ring.resize((int(430*k),)*2); img.alpha_composite(r,(cx-r.width//2,cy-r.height//2))
    def fade(t0,L=0.3): return max(0.,min(1.,(t-t0)/L))
    a=fade(0.2); y=840+30*(1-ease(a))
    if a>0:
        f1=F(104); w1=d.textlength("IMPACTING ",font=f1); w2=d.textlength("YOU",font=f1); x0=540-(w1+w2)/2
        d.text((x0,y),"IMPACTING ",font=f1,fill=WHITE+(int(255*a),),anchor="lm",stroke_width=6,stroke_fill=(0,0,0,int(255*a)))
        d.text((x0+w1,y),"YOU",font=f1,fill=AMBER+(int(255*a),),anchor="lm",stroke_width=6,stroke_fill=(0,0,0,int(255*a)))
    a=fade(0.4)
    if a>0: d.text((540,935),"TRUE STORIES THAT STILL IMPACT YOUR LIFE",font=F(32,"t"),fill=PAPER+(int(255*a),),anchor="mm")
    a=fade(0.55)
    if a>0: d.text((540,1095),"FOR MORE CASES LIKE THIS",font=F(62),fill=WHITE+(int(255*a),),anchor="mm",stroke_width=6,stroke_fill=(0,0,0,int(255*a)))
    # two buttons: FOLLOW then SUBSCRIBE, each tapped
    for n,(col0,txt0,txt1,by0,t0,tap,kind) in enumerate([((24,119,242),"FOLLOW","FOLLOWING",1235,0.75,TAP-0.45,"plus"),((226,24,36),"SUBSCRIBE","SUBSCRIBED",1385,0.95,TAP+0.25,"bell")]):
        a=eob(fade(t0,0.4)); by=by0+120*(1-a)
        if fade(t0)<=0: continue
        done=t>=tap+0.12; press=0.94 if tap<=t<tap+0.12 else 1.0
        col=(58,58,62) if done else col0; txt=txt1 if done else txt0
        fb=F(54); tw=d.textlength("SUBSCRIBED",font=fb); bw=(tw+190)*press; bh=118*press
        pulse=0 if t>=tap else 5*max(0,math.sin((t-t0)*7))
        d.rounded_rectangle([540-bw/2-pulse,by-bh/2-pulse,540+bw/2+pulse,by+bh/2+pulse],radius=bh/2,fill=col+(int(255*min(1,fade(t0)*2)),))
        tw2=d.textlength(txt,font=fb); ix=540-tw2/2-30
        if done: tick(d,ix-26,by+2,44,WHITE)
        elif kind=="plus": d.line([(ix-22,by),(ix+22,by)],fill=WHITE,width=10); d.line([(ix,by-22),(ix,by+22)],fill=WHITE,width=10)
        else:
            d.pieslice([ix-24,by-30,ix+24,by+18],180,360,fill=WHITE); d.rectangle([ix-24,by-6,ix+24,by+14],fill=WHITE)
            d.rectangle([ix-30,by+12,ix+30,by+18],fill=WHITE); d.ellipse([ix-7,by+18,ix+7,by+30],fill=WHITE)
        d.text((540+30,by+2),txt,font=fb,fill=WHITE,anchor="mm")
        if tap-0.25<t<tap+0.5:
            p=(t-(tap-0.25))/0.75; rr=30+90*p; tx,ty=540+bw*0.28,by+18
            d.ellipse([tx-rr,ty-rr,tx+rr,ty+rr],outline=(255,255,255,int(220*(1-p))),width=6)
            d.ellipse([tx-26,ty-26,tx+26,ty+26],fill=(255,255,255,int(170*(1-p))))
    a=fade(TAP+0.8)
    if a>0:
        fc=F(40); tw=d.textlength("A NEW CASE EVERY DAY",font=fc)
        d.rounded_rectangle([540-tw/2-40,1530-38,540+tw/2+40,1530+38],radius=38,fill=RED+(int(255*a),))
        d.text((540,1532),"A NEW CASE EVERY DAY",font=fc,fill=WHITE+(int(255*a),),anchor="mm")
    z=1.0+0.03*ease(t/DUR)+0.06*(1-ease(t/0.25)); cw,ch=W/z,H/z
    img=img.convert("RGB").transform((W,H),Image.EXTENT,((W-cw)/2,(H-ch)/2,(W+cw)/2,(H+ch)/2),Image.BICUBIC)
    return R.finish(img,f)
if OUT.endswith(".png"): frame(DUR,0).save(OUT); sys.exit()
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
   "-c:v","libx264","-preset","veryfast","-crf","24","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
for k in range(int(round(DUR*FPS))): p.stdin.write(frame(k/FPS,k).tobytes())
p.stdin.close(); p.wait()
