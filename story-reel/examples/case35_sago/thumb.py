"""Case 35 thumbnail, Lockerbie-A style."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H=1080,1920; P="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"; HERE=os.path.dirname(os.path.abspath(__file__))
F=lambda s: ImageFont.truetype(P,s)
def fit(t,w,s):
    while F(s).getbbox(t)[2]>w: s-=2
    return F(s)
Y=(255,214,10); RD=(225,20,35); WH=(255,255,255)
src=Image.open(HERE+"/art/bell.webp").convert("RGB").resize((W,H),Image.LANCZOS)
# place the bell fully inside the ring; blurred copy fills the frame, feathered edge hides the join
z=1.0; sm=src.resize((int(W*z),int(H*z)),Image.LANCZOS); ox,oy=540-int(571*z),1085-int(1192*z)
base=ImageEnhance.Brightness(src.resize((W*2,H*2)).crop((0,H*2-H,W,H*2)).filter(ImageFilter.GaussianBlur(26))).enhance(0.75)
fm=Image.new("L",sm.size,0); ImageDraw.Draw(fm).rectangle([90,90,sm.width-90,sm.height-90],fill=255); fm=fm.filter(ImageFilter.GaussianBlur(45))
base.paste(sm,(ox,oy),fm)
gw=Image.new("RGB",(W,H),(0,0,0)); ImageDraw.Draw(gw).ellipse([400,760,680,960],fill=(40,34,24)); gw=gw.filter(ImageFilter.GaussianBlur(70))
from PIL import ImageChops
base=ImageChops.screen(base,gw)
sh=Image.new("L",(W,H),0); d=ImageDraw.Draw(sh)
for y in range(H): d.line([(0,y),(W,y)],fill=int(min(225,max(0,215*(1-y/900)) if y<900 else max(0,240*(y-1280)/330))))
im=Image.composite(Image.new("RGB",(W,H),(4,4,6)),base,sh)
g=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(g); d.ellipse([300,815,780,1345],outline=Y+(255,),width=16)
gl=g.filter(ImageFilter.GaussianBlur(14)); im.paste(gl,(0,0),gl); im.paste(g,(0,0),g); d=ImageDraw.Draw(im)
d.line([(965,790),(830,890)],fill=(0,0,0),width=40); d.polygon([(772,940),(820,845),(886,927)],fill=(0,0,0))
d.line([(962,793),(842,881)],fill=Y,width=24); d.polygon([(788,927),(828,861),(872,915)],fill=Y)
def text(y,t,f,c,sw=10): d.text((W/2,y),t,font=f,fill=c,anchor="mm",stroke_width=sw,stroke_fill=(0,0,0))
text(400,"SAGO MINE · WEST VIRGINIA",F(40),(215,205,185),5); text(525,"12 ALIVE.",fit("12 ALIVE.",920,170),WH); text(700,"IT WASN'T TRUE.",fit("IT WASN'T TRUE.",920,150),Y)
t="FAMILIES WAITED HOURS FOR THE TRUTH"; f=fit(t,840,72); w=f.getbbox(t)[2]
d.rounded_rectangle([W/2-w/2-34,1378,W/2+w/2+34,1502],radius=18,fill=RD); d.text((W/2,1440),t,font=f,fill=WH,anchor="mm")
im.save("thumbA.jpg",quality=93)
