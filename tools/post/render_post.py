#!/usr/bin/env python3
"""Impacting You — locked post template renderer (v1.4: facts numbered in yellow circles, Lora in "Why it matters").

Usage:  python3 render_post.py story.json out.png [--hero banner.png] [--logo logo.png]
"""
import base64, html, json, pathlib, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE / "assets"
CHROME = "google-chrome"

GLOBE = ('<svg viewBox="0 0 24 24" style="width:34px;height:34px;stroke:#0A0A0A;fill:none;stroke-width:2.2;'
         'stroke-linecap:round;stroke-linejoin:round;flex:none"><circle cx="12" cy="12" r="9"/>'
         '<path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>')
PIN = ('<svg viewBox="0 0 24 24" style="width:26px;height:26px;vertical-align:-3px;margin-right:6px;stroke:#FFC400;'
       'fill:none;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round"><path d="M12 21s-7-6.2-7-11a7 7 0 0 1 '
       '14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>')

FALLBACK_BANNER = """<svg viewBox="0 0 1080 600" width="1080" height="430" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
 <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A1026"/><stop offset="1" stop-color="#2A1A2E"/></linearGradient>
 <radialGradient id="glow" cx="0.62" cy="0.55" r="0.45"><stop offset="0" stop-color="#FF7A1A" stop-opacity=".6"/><stop offset="1" stop-color="#FF7A1A" stop-opacity="0"/></radialGradient></defs>
 <rect width="1080" height="600" fill="url(#sky)"/><rect width="1080" height="600" fill="url(#glow)"/>
 <g fill="#fff" opacity=".45"><circle cx="120" cy="190" r="1.6"/><circle cx="260" cy="150" r="1.2"/><circle cx="420" cy="210" r="1.4"/><circle cx="900" cy="170" r="1.3"/><circle cx="980" cy="240" r="1.1"/><circle cx="780" cy="140" r="1.2"/><circle cx="560" cy="120" r="1.2"/></g>
</svg>"""

QA_JS = r"""
<script>
window.addEventListener('load', () => document.fonts.ready.then(() => {
  const r = [], R = el => el.getBoundingClientRect();
  const lines = el => Math.round(R(el).height / parseFloat(getComputedStyle(el).lineHeight));
  document.querySelectorAll('.fact .ft').forEach((el, i) => {
    const n = lines(el); r.push([n === 1 ? 'PASS' : 'FAIL', `fact ${i+1} lines=${n} (must be 1)`]); });
  const hd = document.querySelector('.hd'), mark = document.querySelector('.mark');
  r.push([R(hd).width <= 940 && R(mark).right <= 1010 ? 'PASS' : 'FAIL', `headline fits width (mark right=${Math.round(R(mark).right)})`]);
  const white = document.querySelector('.hd .w');
  r.push([R(white).height < 1.6 * parseFloat(getComputedStyle(hd).fontSize) ? 'PASS' : 'FAIL', 'headline white part is one line']);
  r.push([R(mark).height < 1.6 * parseFloat(getComputedStyle(hd).fontSize) ? 'PASS' : 'FAIL', 'headline yellow strip is one line']);
  const nt = document.querySelector('.note .t'); r.push([lines(nt) === 1 ? 'PASS' : 'FAIL', `note text lines=${lines(nt)} (must be 1)`]);
  const gap = R(document.querySelector('.why')).top - R(document.querySelector('.note')).bottom;
  r.push([gap >= 12 ? 'PASS' : 'FAIL', `gap note->why = ${Math.round(gap)}px (>=12)`]);
  r.push([gap <= 60 ? 'PASS' : 'WARN', `no large empty space between note and why (${Math.round(gap)}px <= 60)`]);
  document.querySelectorAll('.why .t .ln').forEach((el, i) => { const n = lines(el);
    r.push([n === 1 ? 'PASS' : 'FAIL', `why line ${i+1} lines=${n} (must be 1)`]); });
  const foot = document.querySelector('.foot span'); r.push([R(foot).right < 660 ? 'PASS' : 'FAIL', 'sources line does not collide with tagline']);
  const pre = document.createElement('pre'); pre.id = 'qa'; pre.style.display = 'none';
  pre.textContent = JSON.stringify(r); document.body.appendChild(pre);
}));
</script>"""


def uri(path):
    p = pathlib.Path(path)
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/webp"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def rich(t):
    t = html.escape(t, quote=False)
    return t.replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")


def build(story, hero=None, logo=None):
    logo_path = pathlib.Path(logo) if logo else ASSETS / "logo.jpg"
    if not logo_path.exists() and (ASSETS / "logo.b64.txt").exists():
        logo_path = ASSETS / "logo.jpg"
        logo_path.write_bytes(base64.b64decode((ASSETS / "logo.b64.txt").read_text()))
    logo_uri = uri(logo_path) if logo_path.exists() else "data:,"
    if logo_uri == "data:,":
        print("WARN  logo not found — put the logo at assets/logo.jpg (or assets/logo.b64.txt)")
    css = (ASSETS / "locked.css").read_text().replace("LOGO_URI", logo_uri)
    if hero:
        banner = f'<img src="{uri(hero)}" style="width:1080px;height:430px;object-fit:cover;display:block">'
    else:
        banner = FALLBACK_BANNER
    assert len(story["facts"]) == 4, "exactly 4 facts"
    assert len(story["why"]) == 2, "exactly 2 'why it matters' lines"
    facts = "\n".join(f'    <div class="fact"><span class="fn">{i}</span><span class="ft">{rich(f)}</span></div>'
                      for i, f in enumerate(story["facts"], 1))
    why = "<br>".join(f'<span class="ln">{rich(w)}</span>' for w in story["why"])
    body = f"""
<div class="hero">{banner}</div><div class="accent"></div>
<div class="brand"><div class="l"><div class="logo"></div><div><div class="bn">IMPACTING <span class="y">YOU</span></div><div class="bh">@impacting_you</div></div></div><div class="num">NEWS #{int(story['news_number']):03d}</div></div>
<div class="main">
  <div class="kick">{PIN}{html.escape(story['location'])} · {html.escape(story['date'])}</div>
  <div class="hd" style="font-size:96px;margin-top:8px"><span class="w">{html.escape(story['headline_white'])}</span><br><span class="mark">{html.escape(story['headline_yellow'])}</span></div>
  <div class="sh">What happened?</div>
  <div style="margin-top:0px">
{facts}
  </div>
  <div class="note"><div class="k">Note: {html.escape(story['note_title'])}</div><div class="t">{rich(story['note_text'])}</div></div>
</div>
<div class="why"><div class="k">{GLOBE}<span>Why it matters</span></div><div class="t">{why}</div></div>
<div class="foot"><span>Sources: {' · '.join(html.escape(s) for s in story['sources'])}</span><span>World news. <b style="color:#FFC400">Simply explained.</b></span></div>
"""
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}{QA_JS}</body></html>"


def chrome(args):
    return subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                           "--window-size=1080,1350", *args], capture_output=True, text=True)


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    story = json.loads(pathlib.Path(a[0]).read_text())
    out = pathlib.Path(a[1]).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    hero = a[a.index("--hero") + 1] if "--hero" in a else None
    logo = a[a.index("--logo") + 1] if "--logo" in a else None
    tmp = pathlib.Path(tempfile.mkdtemp()) / "post.html"
    tmp.write_text(build(story, hero, logo))
    chrome([f"--screenshot={out}", tmp.as_uri()])
    dom = chrome(["--virtual-time-budget=3000", "--dump-dom", tmp.as_uri()]).stdout
    m = re.search(r'<pre id="qa"[^>]*>(.*?)</pre>', dom, re.S)
    results = json.loads(html.unescape(m.group(1))) if m else [["FAIL", "QA script did not run"]]
    for status, msg in results:
        print(f"{status:4}  {msg}")
    fails = [r for r in results if r[0] == "FAIL"]
    print(f"\nRendered {out}\n{'ALL CHECKS PASSED' if not fails else str(len(fails)) + ' CHECK(S) FAILED — shorten the text, do not change the design'}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
