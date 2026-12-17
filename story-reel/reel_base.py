"""Shared engine for Impacting You case-file reels (cases #13+).

A case script does:
    import reel_base as B
    B.setup(case_no=13, key=r"...", redw=r"...")
    def scene(i, t, f): ...  -> returns (RGBA image, shake amplitude)
    def counter(img, i, t): ...  (top-right chip)
    B.main(scene, counter)
Env: CASE_DIR (timeline.json, scenes/), REEL_DIR (Case #1 toolkit folder for story-reel/render.py).
"""
import json, math, os, re, subprocess, sys, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
_argv = sys.argv[:]; sys.argv = ["x", "none"]
_s = importlib.util.spec_from_file_location("R", os.environ.get("TOOLKIT", os.path.join(os.environ.get("REEL_DIR", "/home/claude/ty2"), "render.py")))
R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R)
sys.argv = _argv
W, H, FPS = 1080, 1920, 30
F, ease, eob, paste_rot, typed = R.F, R.ease, R.eob, R.paste_rot, R.typed
RED, AMBER, PAPER, INK, WHITE, GREY = R.RED, R.AMBER, R.PAPER, R.INK, R.WHITE, R.GREY
GREEN = (80, 230, 130); ICE = (170, 210, 240); BLUE = (90, 150, 230)
BASE = os.environ.get("CASE_DIR", os.getcwd())
J = json.load(open(BASE + "/timeline.json")); TL = {int(k): v for k, v in J["scenes"].items()}; ORDER = J["order"]
DUR = {k: v["dur"] for k, v in TL.items()}; NF = {k: v["nf"] for k, v in TL.items()}; ST = {k: v["start"] for k, v in TL.items()}
CASE = 0; KEY = re.compile("x^"); REDW = re.compile("x^")
def setup(case_no, key, redw):
    global CASE, KEY, REDW
    CASE = case_no; KEY = re.compile(key, re.I); REDW = re.compile(redw, re.I)
def wt(i, word, nth=0):
    n = 0
    for w in TL[i]["words"]:
        if w and re.sub(r"\W", "", w[0]).lower() == word:
            if n == nth: return w[1]
            n += 1
    return None
def sent(i, k): return TL[i]["sents"][k]
# ---------- drawing helpers ----------
def sky(top, bot):
    y = np.linspace(0, 1, H)[:, None]
    return Image.fromarray(((np.array(top)*(1 - y)[..., None] + np.array(bot)*y[..., None])*np.ones((1, W, 1))).astype(np.uint8)).convert("RGBA")
def text_c(d, xy, s, f, fill, stroke=6): d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))
def label(d, xy, s, a=255, col=PAPER, size=30):
    if a <= 0: return
    b = d.textbbox((0, 0), s, font=F(size, "t")); w = b[2] - b[0]
    d.rounded_rectangle([xy[0] - w/2 - 22, xy[1] - 28, xy[0] + w/2 + 22, xy[1] + 28], radius=28, fill=(0, 0, 0, int(200*a/255)))
    d.text(xy, s, font=F(size, "t"), fill=col + (int(a),), anchor="mm")
def glow(img, x, y, r, col, a):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - r, y - r, x + r, y + r], fill=col + (int(a),)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r*0.45)))
def digits(d, xy, s, size, col, glow_img=None):
    if glow_img is not None: glow(glow_img, xy[0], xy[1], size*1.4, col, 70)
    d.text(xy, s, font=F(size, "p"), fill=col, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
def flash(img, t, at, L=0.3, a=200, col=(255, 250, 240)):
    if at is not None and at <= t < at + L: img.alpha_composite(Image.new("RGBA", img.size, col + (int(a*(1 - (t - at)/L)),)))
def clip_anim(img, clip, t, t0, dur, cy, sc=1.0, ang=-2):
    if t < t0 or t > t0 + dur: return
    a = ease((t - t0)/0.35); b = ease((t0 + dur - t)/0.3)
    paste_rot(img, clip, W/2 + (1 - a)*900 - (1 - b)*900, cy, ang + 1.5*(1 - a), sc)
def slide_in(img, src, t, t0, cx, cy, ang=-2, sc=1.0, frm=1):
    if t < t0: return
    q = ease((t - t0)/0.45); paste_rot(img, src, cx + frm*900*(1 - q), cy, ang, sc)
def cta(d, t, at, text, w=780):
    if at is None or t < at - 0.3: return
    q2 = eob((t - at + 0.3)/0.4); bob = 8*math.sin(t*6)
    d.rounded_rectangle([W/2 - w/2, 300 + bob, W/2 + w/2, 400 + bob], radius=50, fill=AMBER + (int(255*min(1, q2)),))
    d.text((W/2, 350 + bob), text, font=F(int(42*max(0.1, q2)), "p"), fill=(0, 0, 0), anchor="mm")
def sources(d, s): d.text((W/2, 1850), s, font=F(22, "m"), fill=(150, 150, 150), anchor="mm")
def shake(t, amp): return (amp*math.sin(t*71)*math.cos(t*13), amp*math.cos(t*61)*math.sin(t*7 + 1))
def crt(img, box, inner=None, a=255):
    """Old TV / monitor frame; inner(img_crop_size)->RGBA image drawn into the screen."""
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([x0 - 40, y0 - 40, x1 + 40, y1 + 40], radius=40, fill=(42, 38, 34, a), outline=(80, 72, 64, a), width=6)
    sw, sh = int(x1 - x0), int(y1 - y0)
    scr = inner(sw, sh) if inner else Image.new("RGBA", (sw, sh), (10, 14, 12, 255))
    m = Image.new("L", (sw, sh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, sw, sh], radius=30, fill=a)
    arr = np.asarray(scr.convert("RGB"), np.float32); arr[::4] *= 0.75  # scanlines
    img.paste(Image.fromarray(arr.astype(np.uint8)), (int(x0), int(y0)), m)
def static_noise(w, h, f, k=1.0):
    rs = np.random.RandomState(f % 97); a = (rs.rand(h // 4, w // 4)*255*k).astype(np.uint8)
    return Image.fromarray(a).resize((w, h), Image.NEAREST).convert("RGBA")
# ---------- captions / chrome ----------
def _groups(i):
    gs, cur = [], []
    for w in TL[i]["words"]:
        if w is None:
            if cur: gs.append(cur); cur = []
            continue
        cur.append(tuple(w))
        if len(cur) >= 3 or re.search(r"[.,?!:]\"?$", w[0]): gs.append(cur); cur = []
    if cur: gs.append(cur)
    return gs
GROUPS = {i: _groups(i) for i in TL}
def caption(img, i, t, y=1600):
    d = ImageDraw.Draw(img, "RGBA"); g = None
    for gg in GROUPS[i]:
        if gg[0][1] - 0.05 <= t <= gg[-1][2] + 0.3: g = gg
    if g is None: return
    f = F(88); sp = d.textlength(" ", font=f)*2.1
    tw = sum(d.textlength(w, font=f) for w, _, _ in g) + sp*(len(g) - 1)
    if tw > 1000: f = F(88*1000/tw); sp = d.textlength(" ", font=f)*2.1; tw = sum(d.textlength(w, font=f) for w, _, _ in g) + sp*(len(g) - 1)
    x = W/2 - tw/2
    for w, a, b in g:
        on = t >= a - 0.03; col = (RED if REDW.search(w) else AMBER) if KEY.search(w) else WHITE
        if not on: col = (255, 255, 255, 90)
        wl = d.textlength(w, font=f); sc = 1 + 0.05*max(0, 1 - (t - a)/0.14) if on and t - a < 0.14 else 1
        d.text((x + wl/2, y), w, font=F(f.size*sc), fill=col, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0)); x += wl + sp
def chip(img):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([50, 80, 600, 140], radius=30, fill=(0, 0, 0, 170), outline=(90, 84, 74), width=2)
    d.ellipse([72, 99, 94, 121], fill=RED); d.text((110, 110), "IMPACTING YOU", font=F(30, "p"), fill=AMBER, anchor="lm")
    d.text((362, 110), f"·  CASE #{CASE}", font=F(30, "t"), fill=PAPER, anchor="lm")
def counter_chip(img, name, value, hot=False):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([610, 80, 1030, 140], radius=30, fill=(0, 0, 0, 170), outline=RED if hot else (90, 84, 74), width=2)
    d.text((636, 110), name, font=F(26, "t"), fill=PAPER, anchor="lm")
    d.text((1005, 110), value, font=F(34, "t"), fill=RED if hot else PAPER, anchor="rm")
# ---------- frame pipeline ----------
_SCENE = None; _COUNTER = None; LOOP0 = None
def frame(i, t, f):
    global LOOP0
    img, amp = _SCENE(i, t, f); dur = DUR[i]
    img = img.convert("RGB")
    if amp > 0.5:
        sx, sy = shake(t, amp); img = img.transform(img.size, Image.AFFINE, (1, 0, sx, 0, 1, sy), Image.BICUBIC)
    z = 1.0 + 0.05*ease(t/dur)
    if i != ORDER[0]: z += 0.06*(1 - ease(t/0.25))
    cw, ch = W/z, H/z
    img = img.transform((W, H), Image.EXTENT, ((W - cw)/2, (H - ch)/2, (W + cw)/2, (H + ch)/2), Image.BICUBIC)
    img = R.finish(img, f).convert("RGBA"); chip(img); _COUNTER(img, i, t); caption(img, i, t)
    img = img.convert("RGB")
    if i == ORDER[-1] and t > dur - 0.6 and not os.environ.get("NO_LOOP"):
        if LOOP0 is None: LOOP0 = frame(ORDER[0], 0.0, 0)
        img = Image.blend(img, LOOP0, ease((t - (dur - 0.6))/0.6))
    return img
def render(i):
    out = BASE + f"/scenes/s{i}.mp4"; tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(NF[i]): p.stdin.write(frame(i, k/FPS, k).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, out)
def main(scene, counter):
    global _SCENE, _COUNTER
    _SCENE, _COUNTER = scene, counter
    if len(sys.argv) > 1 and sys.argv[1] == "still": frame(int(sys.argv[2]), float(sys.argv[3]), 0).save(sys.argv[4])
    elif len(sys.argv) > 1 and sys.argv[1] == "scenes":
        for i in map(int, sys.argv[2:]): render(i)
