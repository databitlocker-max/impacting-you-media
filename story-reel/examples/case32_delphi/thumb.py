"""Case 32 thumbnail, Lockerbie-A style."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H=1080,1920; P="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"; HERE=os.path.dirname(os.path.abspath(__file__))
F=lambda s: ImageFont.truetype(P,s)
def fit(t,w,s):
    while F(s).getbbox(t)[2]>w: s-=2
    return F(s)
Y=(255,214,10); RD=(225,20,35); WH=(255,255,255)
src=Image.open(HERE+"/art/phone.webp").convert("RGB").resize((W,H),Image.LANCZOS)
b=ImageEnhance.Color(ImageEnhance.Contrast(src.crop((0,200,W,H)).resize((W,1720)))  .enhance(1.1)).enhance(1.15)
base=Image.new("RGB",(W,H)); base.paste(src,(0,-210)); base.paste(src.crop((0,H-210,W,H)).filter(ImageFilter.GaussianBlur(20)),(0,H-210))
sh=Image.new("L",(W,H),0); d=ImageDraw.Draw(sh)
for y in range(H): d.line([(0,y),(W,y)],fill=int(min(225,max(0,215*(1-y/900)) if y<900 else max(0,240*(y-1280)/330))))
im=Image.composite(Image.new("RGB",(W,H),(4,4,6)),base,sh)
g=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(g); d.ellipse([200,900,840,1310],outline=Y+(255,),width=16)
gl=g.filter(ImageFilter.GaussianBlur(14)); im.paste(gl,(0,0),gl); im.paste(g,(0,0),g); d=ImageDraw.Draw(im)
d.line([(935,795),(810,895)],fill=(0,0,0),width=40); d.polygon([(752,945),(800,850),(866,932)],fill=(0,0,0))
d.line([(932,798),(822,886)],fill=Y,width=24); d.polygon([(768,932),(808,866),(852,920)],fill=Y)
def text(y,t,f,c,sw=10): d.text((W/2,y),t,font=f,fill=c,anchor="mm",stroke_width=sw,stroke_fill=(0,0,0))
text(400,"DELPHI, INDIANA",F(40),(215,205,185),5); text(525,"130 YEARS.",fit("130 YEARS.",920,170),WH); text(700,"OVERTURNED.",fit("OVERTURNED.",920,150),Y)
t="WHAT THE JURY NEVER SHOULD HAVE HEARD"; f=fit(t,840,72); w=f.getbbox(t)[2]
d.rounded_rectangle([W/2-w/2-34,1378,W/2+w/2+34,1502],radius=18,fill=RD); d.text((W/2,1440),t,font=f,fill=WH,anchor="mm")
im.save("thumbA.jpg",quality=93)
