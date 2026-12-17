from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import sys, json
W,H=1080,1920; P="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
def F(s): return ImageFont.truetype(P,s)
def fit(t,w,s):
    while F(s).getbbox(t)[2]>w: s-=2
    return F(s)
Y=(255,214,10); R=(225,20,35); WH=(255,255,255)
def make(src,out,cx,cy,z,ty,ring,kicker,l1,l2,strip,sy=1370,arrow=True,c1=WH,c2=Y):
    im=Image.open(src).convert("RGB").resize((W,H),Image.LANCZOS)
    big=im.resize((int(W*z),int(H*z)),Image.LANCZOS)
    x0,y0=int(cx*z-540),int(cy*z-ty)
    base=Image.new("RGB",(W,H),(4,4,6)); base.paste(big,(-x0,-y0))
    base=ImageEnhance.Color(ImageEnhance.Contrast(base).enhance(1.15)).enhance(1.2)
    sh=Image.new("L",(W,H),0); d=ImageDraw.Draw(sh)
    for y in range(H):
        a=int(235*max(0,1-y/(ty-170))) if y<ty-170 else (int(215*min(1,(y-(sy+90))/300)) if y>sy+90 else 0)
        d.line([(0,y),(W,y)],fill=a)
    base=Image.composite(Image.new("RGB",(W,H),(4,4,6)),base,sh)
    if ring:
        g=Image.new("RGBA",(W,H),(0,0,0,0)); dg=ImageDraw.Draw(g); rx,ry=ring
        dg.ellipse([540-rx,ty-ry,540+rx,ty+ry],outline=Y+(255,),width=16)
        gl=g.filter(ImageFilter.GaussianBlur(14)); base.paste(gl,(0,0),gl); base.paste(g,(0,0),g)
        ax,ay=540+rx*0.62,ty-ry*0.78
    else: ax,ay=640,ty-150
    d=ImageDraw.Draw(base)
    if arrow:
        sx,sy0=ax+170,ay-max(60,min(125,ay-800))
        d.line([(sx+3,sy0-3),(ax+43,ay-35)],fill=(0,0,0),width=40); d.polygon([(ax,ay),(ax+48,ay-92),(ax+110,ay-14)],fill=(0,0,0))
        d.line([(sx,sy0),(ax+63,ay-51)],fill=Y,width=24); d.polygon([(ax+14,ay-12),(ax+54,ay-78),(ax+98,ay-24)],fill=Y)
    def text(y,t,f,col,sw=10): d.text((W/2,y),t,font=f,fill=col,anchor="mm",stroke_width=sw,stroke_fill=(0,0,0))
    text(400,kicker,F(40),(215,205,185),5); text(525,l1,fit(l1,920,170),c1); text(690,l2,fit(l2,920,150),c2)
    f=fit(strip,850,72); w=f.getbbox(strip)[2]
    d.rounded_rectangle([W/2-w/2-34,sy-62,W/2+w/2+34,sy+62],radius=18,fill=R); d.text((W/2,sy),strip,font=f,fill=WH,anchor="mm")
    base.save(out,quality=93)
for spec in json.load(open(sys.argv[1])): make(**spec)
