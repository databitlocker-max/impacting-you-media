"""Case 37 thumbnail, Lockerbie-A style."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H=1080,1920; P="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"; HERE=os.path.dirname(os.path.abspath(__file__))
F=lambda s: ImageFont.truetype(P,s)
def fit(t,w,s):
    while F(s).getbbox(t)[2]>w: s-=2
    return F(s)
Y=(255,214,10); RD=(225,20,35); WH=(255,255,255)
src=Image.open(HERE+"/art/ring.webp").convert("RGB").resize((W,H),Image.LANCZOS)
# the life ring (centre ~ (532,848), radius ~270 of 1080x1920) sits inside the highlight circle
z=0.80; sm=src.resize((int(W*z),int(H*z)),Image.LANCZOS); ox,oy=540-int(532*z),1065-int(848*z)
base=ImageEnhance.Brightness(src.resize((W*2,H*2)).crop((W//2,0,W//2+W,H)).filter(ImageFilter.GaussianBlur(40))).enhance(0.6)
fm=Image.new("L",sm.size,0); ImageDraw.Draw(fm).rectangle([70,70,sm.width-70,sm.height-70],fill=255); fm=fm.filter(ImageFilter.GaussianBlur(35))
base.paste(sm,(ox,oy),fm); base=ImageEnhance.Contrast(base).enhance(1.12)
sh=Image.new("L",(W,H),0); d=ImageDraw.Draw(sh)
for y in range(H): d.line([(0,y),(W,y)],fill=int(min(235,max(0,240*(1-y/960)) if y<960 else max(0,240*(y-1280)/330))))
im=Image.composite(Image.new("RGB",(W,H),(4,4,6)),base,sh)
g=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(g); d.ellipse([285,810,795,1320],outline=Y+(255,),width=16)
gl=g.filter(ImageFilter.GaussianBlur(14)); im.paste(gl,(0,0),gl); im.paste(g,(0,0),g); d=ImageDraw.Draw(im)
d.line([(935,795),(800,895)],fill=(0,0,0),width=40); d.polygon([(742,945),(790,850),(856,932)],fill=(0,0,0))
d.line([(932,798),(812,886)],fill=Y,width=24); d.polygon([(758,932),(798,866),(842,920)],fill=Y)
def text(y,t,f,c,sw=10): d.text((W/2,y),t,font=f,fill=c,anchor="mm",stroke_width=sw,stroke_fill=(0,0,0))
text(400,"WASHINGTON, D.C. · JAN 13, 1982",F(40),(215,205,185),5); text(525,"HE HAD THE ROPE.",fit("HE HAD THE ROPE.",920,170),WH); text(690,"HE GAVE IT AWAY.",fit("HE GAVE IT AWAY.",920,170),Y)
t="WHO WAS THE 6TH MAN?"; f=fit(t,840,72); w=f.getbbox(t)[2]
d.rounded_rectangle([W/2-w/2-34,1378,W/2+w/2+34,1502],radius=18,fill=RD); d.text((W/2,1440),t,font=f,fill=WH,anchor="mm")
im.save("thumbA.jpg",quality=93)
