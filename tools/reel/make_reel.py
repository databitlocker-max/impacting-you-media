#!/usr/bin/env python3
"""Impacting You reel renderer (format of reel #028).
Usage: make_reel.py reel.json outdir            -> renders s1.mp4..sN.mp4 + events.json
       make_reel.py reel.json outdir preview    -> JPEG stills at each scene's "preview" times
Images ("img") are resolved next to reel.json, or in an img/ folder beside it."""
import base64, json, pathlib, subprocess, sys, html, re
from playwright.sync_api import sync_playwright

SPEC = json.loads(pathlib.Path(sys.argv[1]).read_text())
OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
HERE = pathlib.Path(__file__).parent
SPECDIR = pathlib.Path(sys.argv[1]).resolve().parent
FPS = 30
W_STEP = 0.16   # seconds between words
def _find_logo():
    for c in [HERE.parent / "post" / "assets" / "logo.jpg", pathlib.Path.home() / "impacting_you" / "assets" / "logo.jpg"]:
        if c.exists():
            return c
    b64 = pathlib.Path.home() / "impacting_you" / "assets" / "logo.b64.txt"
    if b64.exists():
        c = HERE / "logo.jpg"; c.write_bytes(base64.b64decode(b64.read_text())); return c
    sys.exit("logo not found: put it at tools/post/assets/logo.jpg")
LOGO = "data:image/jpeg;base64," + base64.b64encode(_find_logo().read_bytes()).decode()
TOTAL = sum(s["dur"] for s in SPEC["scenes"])

def img_uri(name):
    p = (SPECDIR / name) if (SPECDIR / name).exists() else (SPECDIR / "img" / name)
    mime = "image/png" if p.suffix == ".png" else "image/jpeg" if p.suffix in (".jpg", ".jpeg") else "image/webp"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0A0A0A}
body{font-family:Inter,sans-serif;color:#fff;position:relative}
.vig{position:absolute;inset:0;background:radial-gradient(ellipse 80% 60% at 40% 30%,#1c160a 0%,#0A0A0A 70%)}
.photo{position:absolute;left:0;top:0;width:1080px;height:1140px;overflow:hidden}
.photo img{width:100%;height:100%;object-fit:cover;animation:kb var(--d) linear both}
.photo:after{content:'';position:absolute;inset:0;background:linear-gradient(#0A0A0A99 0%,#0A0A0A00 16%,#0A0A0A00 55%,#0A0A0Ae0 88%,#0A0A0A 100%)}
@keyframes kb{from{transform:scale(1.0)}to{transform:scale(1.09)}}
.bar{position:absolute;left:0;top:0;height:7px;background:#FFC400}
.brand{position:absolute;top:110px;left:80px;right:120px;display:flex;align-items:center;justify-content:space-between}
.brand .l{display:flex;align-items:center;gap:16px}
.lg{width:66px;height:66px;border-radius:50%;background:url(LOGO) center/cover;border:3px solid #FFC400}
.bn{font-family:Anton;font-size:36px;letter-spacing:1.5px}
.pill{font-weight:900;font-size:26px;background:#FFC400;color:#0A0A0A;padding:8px 16px;border-radius:6px}
.big{position:absolute;left:70px;top:330px;font-weight:900;font-size:520px;line-height:1;color:#FFC400;letter-spacing:-12px;
     transform-origin:left center;animation:numin .7s cubic-bezier(.2,.8,.2,1) both}
@keyframes numin{from{opacity:0;transform:scale(1.12);filter:blur(14px)}to{opacity:1;transform:none;filter:none}}
.box{position:absolute;left:80px;right:120px;top:1100px}
.chip{display:inline-block;background:#FFC400;color:#0A0A0A;font-weight:800;font-size:31px;padding:6px 14px;border-radius:5px;animation:fade .35s ease-out both}
@keyframes fade{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.txt{font-weight:800;font-size:62px;line-height:1.28;margin-top:26px;letter-spacing:-.5px}
.w{display:inline-block;overflow:hidden;vertical-align:top;padding-right:.27em}
.w>span{display:inline-block;animation:up .26s cubic-bezier(.2,.8,.2,1) both}
@keyframes up{from{transform:translateY(105%);opacity:0}to{transform:none;opacity:1}}
.y{color:#FFC400}
.src{position:absolute;left:80px;top:1610px;font-size:24px;color:#8a8a8a;animation:fade .4s both}
.endlogo{position:absolute;left:80px;top:760px;width:150px;height:150px;border-radius:50%;background:url(LOGO) center/cover;border:4px solid #FFC400;animation:fade .5s both}
.follow{display:inline-block;margin-top:44px;background:#FFC400;color:#0A0A0A;border-radius:10px;padding:16px 26px;animation:fade .4s both}
.follow b{display:block;font-size:46px;font-weight:800}.follow span{display:block;font-size:28px;font-weight:600;margin-top:4px}
""".replace("LOGO", LOGO)

def words(text, start):
    out, times = [], []
    for i, tok in enumerate(text.split()):
        hl = tok.startswith("*")
        t = tok.strip("*")
        # keep trailing punctuation inside the highlight when marked like *word.*
        cls = ' class="y"' if hl else ""
        d = start + i * W_STEP
        times.append(d)
        out.append(f'<span class="w"><span{cls} style="animation-delay:{d:.2f}s">{html.escape(t)}</span></span>')
    return "".join(out), times

def scene_html(s, idx, offset):
    d = s["dur"]; parts = ['<div class="vig"></div>']; clicks = []
    k = s["kind"]
    if k == "image":
        parts.append(f'<div class="photo" style="--d:{d}s"><img src="{img_uri(s["img"])}" style="object-position:{s["pos"]}"></div>')
    if k in ("hook", "big"):
        fs = 520 if len(s["big"]) <= 2 else 400
        parts.append(f'<div class="big" style="font-size:{fs}px;top:{330 + (520-fs)//2}px">{html.escape(s["big"])}</div>')
    if k != "end":
        parts.append('<div class="brand"><div class="l"><div class="lg"></div><div class="bn">IMPACTING <span class="y">YOU</span></div></div>'
                     f'<div class="pill">NEWS #{SPEC["news_number"]:03d}</div></div>')
        tstart = 0.9 if k in ("hook", "big") else 0.45
        chip_d = 0.4 if k in ("hook", "big") else 0.15
        w, clicks = words(s["text"], tstart)
        parts.append(f'<div class="box"><div class="chip" style="animation-delay:{chip_d}s">{html.escape(s["chip"])}</div><div class="txt">{w}</div></div>')
        if k != "hook":
            parts.append(f'<div class="src" style="animation-delay:{tstart}s">{html.escape(SPEC["sources"])}</div>')
    else:
        w, clicks = words(s["text"], 0.5)
        pd = clicks[-1] + 0.4
        parts.append('<div class="endlogo"></div>')
        parts.append(f'<div class="box" style="top:1000px"><div class="txt" style="margin-top:0">{w}</div>'
                     f'<div class="follow" style="animation-delay:{pd:.2f}s"><b>Follow @impacting_you</b><span>World news. Simply explained. Daily.</span></div></div>')
    parts.append('<div class="bar" id="bar"></div>')
    return f"<!DOCTYPE html><html><head><meta charset=utf-8><style>{CSS}</style></head><body>{''.join(parts)}</body></html>", clicks

events = {"clicks": [], "scenes": []}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    offset = 0.0
    only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    for i, s in enumerate(SPEC["scenes"], 1):
        doc, clicks = scene_html(s, i, offset)
        events["clicks"] += [offset + c for c in clicks]
        events["scenes"].append(offset)
        if only and str(i) not in only and "preview" not in only:
            offset += s["dur"]; continue
        pg.set_content(doc); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        pg.evaluate("document.getAnimations().forEach(a=>a.pause())")
        def at(t):
            pg.evaluate(f"""()=>{{document.getAnimations().forEach(a=>a.currentTime={t*1000});
              document.getElementById('bar').style.width=({(offset)}+{t})/{TOTAL}*1080+'px';}}""")
        if only and "preview" in only:
            for t in s.get("preview", [s["dur"] - 0.2]):
                at(t); pg.screenshot(path=str(OUT / f"prev_{i}_{t}.jpg"), type="jpeg", quality=85)
            offset += s["dur"]; continue
        n = round(s["dur"] * FPS)
        tmp = OUT / f"tmp_s{i}.mp4"
        ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), str(tmp)],
                              stdin=subprocess.PIPE)
        for f in range(n):
            at(f / FPS)
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        if ff.wait() == 0:
            tmp.rename(OUT / f"s{i}.mp4")
        offset += s["dur"]
    b.close()
events["total"] = TOTAL
(OUT / "events.json").write_text(json.dumps(events))
print("done", TOTAL)
