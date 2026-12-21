"""Drawn dossier props for Case #28 (Sodder children). All are recreations; no real photos of the family."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from beats import R, RED, AMBER, PAPER
F = R.F; INK = R.INK
FSERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FHAND = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"

def _paper(w, h, seed=1, col=PAPER, pad=30):
    im = Image.new("RGBA", (w + pad*2, h + pad*2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([pad + 10, pad + 14, pad + w + 8, pad + h + 12], fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).rectangle([pad, pad, pad + w, pad + h], fill=col)
    n = Image.fromarray((np.random.RandomState(seed).rand(h, w)*42).astype(np.uint8))
    tex = Image.merge("RGBA", [n, n, n, n.point(lambda v: v//3)])
    im.alpha_composite(tex, (pad, pad))
    return im, ImageDraw.Draw(im), pad

def _clip(d, x):
    d.rounded_rectangle([x, 4, x + 30, 76], radius=14, outline=(165, 165, 170), width=6)

def roster():
    """Family list: who got out, who is missing."""
    w, h = 860, 560; im, d, p = _paper(w, h, 11)
    d.rectangle([p, p, p + w, p + 72], fill=(214, 202, 172))
    d.text((p + 26, p + 36), "SODDER HOUSEHOLD · DEC 25, 1945", font=F(34, "t"), fill=INK, anchor="lm")
    _clip(d, p + w - 80)
    d.text((p + 40, p + 112), "GOT OUT", font=F(30, "t"), fill=(40, 120, 70), anchor="lm")
    d.text((p + 460, p + 112), "MISSING", font=F(30, "t"), fill=RED, anchor="lm")
    d.line([(p + 430, p + 92), (p + 430, p + h - 30)], fill=(150, 140, 120), width=3)
    out = ["GEORGE (FATHER)", "JENNIE (MOTHER)", "JOHN", "MARION", "GEORGE JR.", "SYLVIA, 3"]
    miss = [("MAURICE", "14"), ("MARTHA", "12"), ("LOUIS", "9"), ("JENNIE", "8"), ("BETTY", "5")]
    for k, s in enumerate(out): d.text((p + 40, p + 170 + k*62), s, font=F(32, "t"), fill=INK, anchor="lm")
    for k, (s, a) in enumerate(miss):
        y = p + 170 + k*72
        d.text((p + 460, y), s, font=F(38, "p"), fill=INK, anchor="lm")
        d.text((p + w - 40, y), "AGE " + a, font=F(30, "t"), fill=(120, 108, 92), anchor="rm")
    return im

def doc(title, rows, seed=5, w=860):
    """Typed report card without a photo."""
    h = 110 + 96*len(rows); im, d, p = _paper(w, h, seed)
    d.rectangle([p, p, p + w, p + 72], fill=(214, 202, 172))
    d.text((p + 26, p + 36), title, font=F(36, "t"), fill=INK, anchor="lm"); _clip(d, p + w - 80)
    y = p + 112
    for k, v, col in rows:
        d.text((p + 34, y), k, font=F(26, "t"), fill=(120, 108, 92), anchor="lm")
        d.text((p + 34, y + 40), v, font=F(40, "p"), fill=col or INK, anchor="lm"); y += 96
    return im

def threat():
    """The warning, as quoted by Smithsonian (profanity removed)."""
    w, h = 880, 470; im, d, p = _paper(w, h, 21, (236, 229, 210))
    d.text((p + 34, p + 46), "THE WARNING · MONTHS BEFORE THE FIRE", font=F(28, "t"), fill=(120, 108, 92), anchor="lm")
    fs = ImageFont.truetype(FSERIF, 50)
    for k, s in enumerate(["\u201c...your house is going", "up in smoke, and your", "children are going to", "be destroyed.\u201d"]):
        d.text((p + 34, p + 120 + k*72), s, font=fs, fill=(26, 22, 20), anchor="lm")
    d.text((p + w - 30, p + h - 30), "QUOTED IN SMITHSONIAN", font=F(22, "t"), fill=(130, 120, 105), anchor="rm")
    return im

def billboard():
    """Recreation of the family's roadside sign."""
    w, h = 960, 560
    im = Image.new("RGBA", (w + 40, h + 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in (230, 770):  # posts
        d.rectangle([x - 18, h, x + 18, h + 290], fill=(52, 40, 30)); d.rectangle([x - 18, h, x - 8, h + 290], fill=(70, 56, 42))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([30, 30, w + 26, h + 16], fill=(0, 0, 0, 190))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, w + 20, h], fill=(232, 224, 204), outline=(60, 48, 36), width=12)
    n = Image.fromarray((np.random.RandomState(8).rand(h - 32, w - 12)*55).astype(np.uint8))
    im.alpha_composite(Image.merge("RGBA", [n, n, n, n.point(lambda v: v//2)]), (26, 26)); d = ImageDraw.Draw(im)
    d.text((w/2 + 20, 92), "WHAT WAS THEIR FATE?", font=F(64, "p"), fill=(30, 26, 24), anchor="mm")
    sx = 20 + (w - 5*150)/2
    for k in range(5):  # five blank portrait frames
        x0 = sx + k*150 + 10; d.rectangle([x0, 150, x0 + 130, 320], fill=(196, 186, 166), outline=(90, 80, 66), width=4)
        sil = R.silhouette(110, 150, (118, 110, 100)); im.paste(sil, (int(x0 + 10), 162), sil)
    d = ImageDraw.Draw(im)
    d.text((w/2 + 20, 380), "KIDNAPPED?  MURDERED?", font=F(56, "p"), fill=RED, anchor="mm")
    d.text((w/2 + 20, 455), "OR ARE THEY STILL ALIVE?", font=F(56, "p"), fill=(30, 26, 24), anchor="mm")
    d.text((w/2 + 20, 520), "RECREATION", font=F(24, "t"), fill=(110, 100, 88), anchor="mm")
    return im

def envelope():
    """Envelope postmarked Kentucky with a photo half out (photo shows only a blank silhouette)."""
    w, h = 820, 480; im, d, p = _paper(w, h, 31, (226, 214, 188))
    d.polygon([(p, p), (p + w/2, p + h*0.52), (p + w, p)], outline=(160, 146, 120), fill=(218, 205, 178))
    d.ellipse([p + w - 250, p + 40, p + w - 60, p + 230], outline=(80, 70, 110), width=6)
    d.text((p + w - 155, p + 110), "KENTUCKY", font=F(26, "t"), fill=(80, 70, 110), anchor="mm")
    d.text((p + w - 155, p + 155), "LATE 1960s", font=F(22, "t"), fill=(80, 70, 110), anchor="mm")
    for k in range(4): d.arc([p + w - 420, p + 70 + k*30, p + w - 230, p + 130 + k*30], 200, 340, fill=(80, 70, 110), width=4)
    d.text((p + 60, p + h - 120), "MRS. JENNIE SODDER", font=ImageFont.truetype(FHAND, 40), fill=(40, 40, 70), anchor="lm")
    d.text((p + 60, p + h - 66), "FAYETTEVILLE, W. VA.", font=ImageFont.truetype(FHAND, 34), fill=(40, 40, 70), anchor="lm")
    return im

def photo_back():
    """Back of the photo: the name written on it."""
    w, h = 620, 420; im, d, p = _paper(w, h, 41, (238, 233, 220))
    d.rectangle([p + 14, p + 14, p + w - 14, p + h - 14], outline=(205, 198, 182), width=3)
    d.text((p + w/2, p + h/2 - 20), "Louis Sodder", font=ImageFont.truetype(FHAND, 78), fill=(36, 38, 80), anchor="mm")
    d.text((p + w/2, p + h - 50), "BACK OF THE PHOTO · RECREATION", font=F(22, "t"), fill=(130, 120, 105), anchor="mm")
    return im

def bones_report():
    return doc("SMITHSONIAN REPORT · 1949", [("FOUND", "4 VERTEBRAE", None), ("FROM", "ONE PERSON, AGE ~16-17", None),
                                             ("FIRE EXPOSURE", "NONE", RED)], seed=51)
