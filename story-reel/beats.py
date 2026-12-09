"""Declarative scene engine for Impacting You reels (cases #16+), built on reel_base.py.

A case file defines SPEC = {scene_no: dict(bg="name", items=[...])} and calls beats.run(...).
Backgrounds are cinematic illustrations in ART_DIR/<name>.webp (no people), shown with a slow drift,
graded dark so overlays and captions read. Items (all appear at a trigger, optional 'until'):
  ("bg", name, trig)                         switch background (0.4 s crossfade)
  ("kick", text, trig, y=330, col=PAPER)     typewriter line (mono)
  ("big", text, trig, y, col=WHITE, size=96) bold pop-in line
  ("label", text, trig, y, col=AMBER, size=38)
  ("num", text, trig, y, col=RED, size=180)  big glowing number
  ("card", image, trig, y, until=None)       slides in from the right
  ("clip", image, trig, y, until=None)       newspaper clipping (slides in/out)
  ("stamp", image, trig, x, y, rot=-8, sc=1) slams with a shake
  ("img", image, trig, x, y, sc=1, until=None)
  ("flash", trig) ("red", trig, until) ("dim", trig, alpha)
  ("cta", text, trig) ("src", text)
Triggers: "word" / "word#2" (nth) / "s1" (sentence 1 start) / "e1" (sentence 1 end) / float seconds.
`python3 render.py cues out.json` writes the absolute SFX cue list used by audio_auto.py.
"""
import json, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import reel_base as B
from reel_base import W, H, F, ease, eob, paste_rot, typed, RED, AMBER, PAPER, WHITE, GREEN, ICE, R, TL, ST, DUR

ART = os.environ.get("ART_DIR", "")
_bgc = {}
def art(name, tint=(0, 0, 0)):
    if name in _bgc: return _bgc[name]
    p = os.path.join(ART, name + ".webp")
    if os.path.exists(p):
        im = Image.open(p).convert("RGB")
    else:
        im = B.sky((20, 22, 30), (8, 8, 10)).convert("RGB")
    sw, sh = int(W*1.12), int(H*1.12)
    sc = max(sw/im.width, sh/im.height); im = im.resize((int(im.width*sc + 1), int(im.height*sc + 1)), Image.LANCZOS)
    x, y = (im.width - sw)//2, (im.height - sh)//2; im = im.crop((x, y, x + sw, y + sh))
    a = np.asarray(im, np.float32)
    lum = a.mean(2, keepdims=True); a = lum + (a - lum)*0.8                # slight desaturation
    a = a*np.array([0.95, 0.98, 1.06]) + np.array(tint)                      # cool noir grade
    yy = np.linspace(0, 1, sh)[:, None, None]
    shade = 0.62 - 0.30*np.clip((0.22 - yy)/0.22, 0, 1) - 0.42*np.clip((yy - 0.70)/0.30, 0, 1)
    a = np.clip(a*shade, 0, 255)
    _bgc[name] = Image.fromarray(a.astype(np.uint8)).convert("RGBA"); return _bgc[name]
def bg_frame(name, i, t, k):
    src = art(name); q = t/max(1, DUR[i]); dx = (k % 2*2 - 1)*0.5
    x = (src.width - W)/2 + dx*(src.width - W)*(q - 0.5); y = (src.height - H)/2 - 0.3*(src.height - H)*(q - 0.5)
    return src.crop((int(x), int(y), int(x) + W, int(y) + H))

def T(i, trig):
    if trig is None: return None
    if isinstance(trig, (int, float)): return float(trig)
    m = re.fullmatch(r"([se])(\d+)", trig)
    if m:
        s = TL[i]["sents"][int(m.group(2))]; return s[1] if m.group(1) == "s" else s[2]
    w, _, n = trig.partition("#")
    v = B.wt(i, w.lower(), int(n) - 1 if n else 0)
    if v is None: print(f"[beats] scene {i}: word '{trig}' not found", file=sys.stderr)
    return v
def _pop(d, xy, s, f, col, q, stroke=8):
    if q <= 0: return
    ff = F(f.size*(0.6 + 0.4*eob(q)), "p")
    d.text(xy, s, font=ff, fill=col + (int(255*min(1, q*2)),), anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))
def fitf(d, s, size, maxw=960, kind="p"):
    f = F(size, kind)
    while d.textlength(s, font=f) > maxw and f.size > 30: f = F(f.size - 4, kind)
    return f

SPEC = {}
def scene(i, t, f):
    sp = SPEC[i]; items = sp.get("items", []); amp = 0
    bgs = [(0.0, sp.get("bg"))] + [(T(i, it[2]) or 0, it[1]) for it in items if it[0] == "bg"]
    cur = [b for b in bgs if b[0] <= t]; img = bg_frame(cur[-1][1], i, t, i).copy() if cur[-1][1] else B.sky((14, 13, 15), (14, 13, 15))
    if len(cur) > 1 and t - cur[-1][0] < 0.4:
        img = Image.blend(bg_frame(cur[-2][1], i, t, i), img, ease((t - cur[-1][0])/0.4))
    d = ImageDraw.Draw(img, "RGBA")
    for it in items:
        k = it[0]
        if k == "bg" or k == "src": continue
        t0 = T(i, it[2]) if len(it) > 2 else 0
        if t0 is None or t < t0 - (0.25 if k in ("card", "clip") else 0): continue
        dt = t - t0
        if k == "kick":
            y = it[3] if len(it) > 3 else 330; col = it[4] if len(it) > 4 else PAPER
            typed(d, (W/2, y), it[1], dt, 28, fitf(d, it[1], 42, 980, "t"), col, "mm")
        elif k == "big":
            y = it[3]; col = it[4] if len(it) > 4 else WHITE; size = it[5] if len(it) > 5 else 96
            _pop(d, (W/2, y), it[1], fitf(d, it[1], size), col, dt/0.35)
        elif k == "label":
            y = it[3]; col = it[4] if len(it) > 4 else AMBER; size = it[5] if len(it) > 5 else 38
            B.label(d, (W/2, y), it[1], int(255*ease(dt/0.3)), col, size)
        elif k == "num":
            y = it[3]; col = it[4] if len(it) > 4 else RED; size = it[5] if len(it) > 5 else 180
            if dt < 0.5: B.glow(img, W/2, y, size*1.3, col, 80*(1 - dt/0.5)); d = ImageDraw.Draw(img, "RGBA")
            _pop(d, (W/2, y), it[1], fitf(d, it[1], size), col, dt/0.3, 10)
        elif k in ("card", "img"):
            until = T(i, it[4]) if k == "card" and len(it) > 4 else (T(i, it[6]) if k == "img" and len(it) > 6 else None)
            if until is not None and t > until + 0.3: continue
            if k == "card": x, y, sc = W/2, it[3], 1.0
            else: x, y, sc = it[3], it[4], (it[5] if len(it) > 5 else 1.0)
            q = ease((t - t0 + 0.25)/0.45) if k == "card" else ease(dt/0.4)
            out = ease((t - until)/0.3) if until is not None and t > until else 0
            if k == "card": paste_rot(img, it[1], x + 900*(1 - q) - 900*out, y, -2 + 1.5*(1 - q), sc)
            else: paste_rot(img, it[1], x, y + 40*(1 - q), 0, sc*(0.92 + 0.08*q), q*(1 - out))
            d = ImageDraw.Draw(img, "RGBA")
        elif k == "clip":
            until = T(i, it[4]) if len(it) > 4 and it[4] is not None else DUR[i] + 1
            B.clip_anim(img, it[1], t, t0 - 0.25, until - t0 + 0.25, it[3], 0.82); d = ImageDraw.Draw(img, "RGBA")
        elif k == "stamp":
            x, y = it[3], it[4]; rot = it[5] if len(it) > 5 else -8; sc = it[6] if len(it) > 6 else 1.0
            R.stamp_slam(img, it[1], x, y, dt, rot, sc); d = ImageDraw.Draw(img, "RGBA"); amp = max(amp, 13*max(0, 1 - dt/0.5))
        elif k == "flash":
            B.flash(img, t, t0, 0.3, 190); d = ImageDraw.Draw(img, "RGBA"); amp = max(amp, 8*max(0, 1 - dt/0.4))
        elif k == "red":
            until = T(i, it[3]) if len(it) > 3 else None
            if until is None or t < until:
                img.alpha_composite(Image.new("RGBA", img.size, (200, 0, 0, int(28 + 22*math.sin(t*7)))))
                d = ImageDraw.Draw(img, "RGBA")
        elif k == "dim":
            img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(it[3]*ease(dt/0.4))))); d = ImageDraw.Draw(img, "RGBA")
        elif k == "cta":
            B.cta(d, t, t0, it[1], it[3] if len(it) > 3 else 860)
    for it in items:
        if it[0] == "src": B.sources(d, it[1])
    return img, amp

def cues():
    out = []
    for i in B.ORDER:
        sp = SPEC.get(i, {})
        if i != B.ORDER[0]: out.append(["whoosh", ST[i]])
        for it in sp.get("items", []):
            k = it[0]
            if k in ("src",): continue
            t0 = T(i, it[2]) if len(it) > 2 else 0
            if t0 is None: continue
            out.append([k, round(ST[i] + t0, 3), len(it[1]) if k == "kick" else 0])
    return out

def run(case_no, key, redw, spec, counter):
    SPEC.update(spec); B.setup(case_no, key, redw)
    if len(sys.argv) > 2 and sys.argv[1] == "cues":
        json.dump(cues(), open(sys.argv[2], "w")); return
    B.main(scene, counter)
