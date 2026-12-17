from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
W,H=1080,1920; P="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
def F(s): return ImageFont.truetype(P,s)
def fit(t,w,s):
    while F(s).getbbox(t)[2]>w: s-=2
    return F(s)
Y=(255,214,10); R=(225,20,35); WH=(255,255,255)
src=Image.open("art/chip.webp").convert("RGB").resize((W,H),Image.LANCZOS)
# zoom on the fragment and park it just below centre
cx,cy,z=580,870,1.45
big=src.resize((int(W*z),int(H*z)),Image.LANCZOS)
base=big.crop((int(cx*z-560),int(cy*z-1000),int(cx*z-560)+W,int(cy*z-1000)+H))
base=ImageEnhance.Color(ImageEnhance.Contrast(base).enhance(1.15)).enhance(1.25)
shade=Image.new("L",(W,H),0); d=ImageDraw.Draw(shade)
for y in range(H):
    a=int(225*max(0,1-y/820)) if y<820 else int(200*max(0,(y-1250)/450)) if y>1250 else 0
    d.line([(0,y),(W,y)],fill=min(230,a))
base=Image.composite(Image.new("RGB",(W,H),(4,4,6)),base,shade)
def ring(im):
    g=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(g)
    d.ellipse([385,830,735,1180],outline=Y+(255,),width=16)
    glow=g.filter(ImageFilter.GaussianBlur(14)); im.paste(glow,(0,0),glow); im.paste(g,(0,0),g)
    d=ImageDraw.Draw(im)
    d.line([(895,790),(755,905)],fill=(0,0,0),width=40); d.polygon([(712,940),(760,848),(822,926)],fill=(0,0,0))
    d.line([(892,793),(775,889)],fill=Y,width=24); d.polygon([(726,928),(766,862),(810,916)],fill=Y)
def text(d,y,t,f,col,sw=10): d.text((W/2,y),t,font=f,fill=col,anchor="mm",stroke_width=sw,stroke_fill=(0,0,0))
def bar(d,y,t,size):
    f=fit(t,850,size); w=f.getbbox(t)[2]
    d.rounded_rectangle([W/2-w/2-34,y-62,W/2+w/2+34,y+62],radius=18,fill=R)
    d.text((W/2,y),t,font=f,fill=WH,anchor="mm")
def make(out,l1,c1,l2,c2,strip):
    im=base.copy(); ring(im); d=ImageDraw.Draw(im)
    text(d,400,"LOCKERBIE · 1988",F(40),(215,205,185),5)
    text(d,525,l1,fit(l1,920,170),c1)
    text(d,690,l2,fit(l2,920,150),c2)
    bar(d,1370,strip,72)
    im.save(out,quality=93)
make("thumb_A.jpg","270 KILLED.",WH,"ONE TINY CLUE.",Y,"IT WAS HIDDEN IN A SHIRT")
make("thumb_B.jpg","WHAT IS",WH,"THIS?",Y,"IT HELPED SOLVE 270 MURDERS")
# side by side at phone-feed size (centre 4:5)
s=Image.new("RGB",(740,450),(30,30,30))
for i,n in enumerate(("A","B")): s.paste(Image.open(f"thumb_{n}.jpg").crop((0,285,1080,1635)).resize((360,450),Image.LANCZOS),(i*380,0))
s.save("thumb_check.jpg")
