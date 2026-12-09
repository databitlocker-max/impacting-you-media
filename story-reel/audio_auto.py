"""Generic mixer for beats.py reels: case13 SFX kit + cues.json (+ optional amb.json [[fn, scene_from, scene_to, gain]])."""
import json, re, subprocess, numpy as np, soundfile as sf
SR = 48000; FPS = 30; B = __import__("os").environ.get("CASE_DIR", "/home/claude/pt")
J = json.load(open(B + "/timeline.json")); TL = {int(k): v for k, v in J["scenes"].items()}
ST = {k: v["start"] for k, v in TL.items()}
TOTAL = sum(v["nf"] for v in TL.values()) / FPS; N = int(TOTAL * SR)
rs = np.random.RandomState(3)
def lp(x, k): return np.convolve(x, np.ones(k) / k, mode="same")
mix = np.zeros(N, np.float32)
def add(at, x, g=1.0):
    s = int(at * SR)
    if s >= N or s + len(x) <= 0: return
    if s < 0: x = x[-s:]; s = 0
    e = min(N, s + len(x)); mix[s:e] += (x[:e - s] * g).astype(np.float32)
S = lambda i, k: TL[i]["sents"][k]
def wt(i, word, nth=0):
    n = 0
    for w in TL[i]["words"]:
        if w and re.sub(r"\W", "", w[0]).lower() == word:
            if n == nth: return ST[i] + w[1]
            n += 1
    return ST[i]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", B + "/voice_raw.wav", "-af",
                "highpass=f=75,equalizer=f=170:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=120:makeup=3,aecho=0.8:0.6:24|41:0.05|0.03,alimiter=limit=0.95",
                B + "/voice_fx.wav"], check=True)
v, _ = sf.read(B + "/voice_fx.wav", dtype="float32"); VOICE = np.zeros(N, np.float32); VOICE[:min(N, len(v))] = v[:N]
t = np.arange(N) / SR; nz = rs.normal(0, 1, N).astype(np.float32)
dark = lp(lp(nz, 400), 400); dark /= np.abs(dark).max() + 1e-6
drone = 0.05*np.sin(2*np.pi*49*t) + 0.035*np.sin(2*np.pi*49.6*t) + 0.06*dark
soft = lp(nz, 5) - lp(nz, 60); soft /= np.abs(soft).max() + 1e-6
rmask = np.zeros(N, np.float32)
for k in ():
    a, b = int(ST[k]*SR), int((ST[k] + TL[k]["nf"]/FPS)*SR); rmask[a:b] = 1
rmask = lp(lp(rmask, int(0.4*SR)), int(0.4*SR))
mix += (drone * (0.6 + 0.4*np.clip(t/TOTAL, 0, 1)) + soft*0.02*rmask).astype(np.float32)
def boom(at, g=0.9, L=2.4):
    n = int(L*SR); x = np.arange(n)/SR
    add(at, (np.sin(2*np.pi*np.cumsum(55*np.exp(-x*1.2) + 24)/SR)*np.exp(-x*1.6) + lp(rs.normal(0, 1, n), 60)*np.exp(-x*3.5)*4)*g)
def stamp(at, g=0.9):
    n = int(0.6*SR); x = np.arange(n)/SR
    add(at, (np.sin(2*np.pi*(90*np.exp(-x*20)+50)*x)*np.exp(-x*10) + lp(rs.normal(0, 1, n), 3)*np.exp(-x*40)*0.8)*g)
def click(at, g=0.11):
    n = int(0.03*SR); x = np.arange(n)/SR; add(at, (rs.normal(0, 1, n)*np.exp(-x*300) + 0.5*np.sin(2*np.pi*2400*x)*np.exp(-x*200))*g)
def typing(at, n, cps):
    for k in range(n): click(at + k/cps + rs.uniform(-0.008, 0.008))
def whoosh(at, g=0.22, L=0.45):
    n = int(L*SR); x = np.arange(n)/SR; add(at - L*0.6, lp(rs.normal(0, 1, n), 12)*np.sin(np.pi*x/L)**2*g)
def rustle(at, g=0.22, L=0.45):
    n = int(L*SR); x = np.arange(n)/SR; w = rs.normal(0, 1, n); w = w - lp(w, 4); add(at, w*np.sin(np.pi*x/L)**2*(0.6 + 0.4*np.sin(2*np.pi*23*x))*g)
def riser(end, L=1.6, g=0.3):
    n = int(L*SR); x = np.arange(n)/SR; w = lp(rs.normal(0, 1, n), 3) - lp(rs.normal(0, 1, n), 30)
    add(end - L, (w*0.7 + np.sin(2*np.pi*np.cumsum(200 + 600*(x/L)**2)/SR)*0.3)*(x/L)**2.2*g)
def buzzer(at, L=0.9, g=0.12):
    n = int(L*SR); x = np.arange(n)/SR; sq = np.sign(np.sin(2*np.pi*120*x)); add(at, lp(sq, 6)*np.minimum(1, x/0.02)*np.minimum(1, (L - x)/0.05)*g)
def creak(at, L=1.0, g=0.12):
    n = int(L*SR); x = np.arange(n)/SR; f = 180 + 120*np.sin(2*np.pi*1.3*x); add(at, np.sin(2*np.pi*np.cumsum(f)/SR)*(0.5 + 0.5*np.sin(2*np.pi*31*x))*np.sin(np.pi*x/L)*g)
def cuff(at, g=0.3):
    for k in range(5): click(at + k*0.035, g*(1 - k*0.15))
def scratch(at, L=0.9, g=0.16):
    n = int(L*SR); x = np.arange(n)/SR; w = rs.normal(0, 1, n); w = w - lp(w, 3); add(at, w*(0.5 + 0.5*np.sin(2*np.pi*11*x))*np.sin(np.pi*x/L)*g)
def tick(a, b, g=0.08):
    k = a
    while k < b: click(k, g); k += 0.5
def wv(i, word, nth=0):
    n = 0
    for w in TL[i]["words"]:
        if w and re.sub(r"\W", "", w[0]).lower() == word:
            if n == nth: return ST[i] + w[1]
            n += 1
    return None
def waves(a, b_, g=0.05):
    s0, e0 = int(a*SR), min(N, int(b_*SR)); x = np.arange(e0 - s0)/SR
    mix[s0:e0] += (lp(nz[s0:e0], 30)*3*(0.6 + 0.4*np.sin(2*np.pi*0.18*x))*g).astype(np.float32)
def clang(at, g=0.2):
    n = int(0.9*SR); x = np.arange(n)/SR; add(at, (np.sin(2*np.pi*310*x) + 0.6*np.sin(2*np.pi*523*x) + 0.4*np.sin(2*np.pi*847*x))*np.exp(-x*5)*g)
def hiss(at, L=1.0, g=0.08):
    n = int(L*SR); x = np.arange(n)/SR; w = rs.normal(0, 1, n) - lp(rs.normal(0, 1, n), 4); add(at, w*np.sin(np.pi*x/L)*g)
def beep(at, f=1200, L=0.12, g=0.08):
    n = int(L*SR); x = np.arange(n)/SR; add(at, np.sin(2*np.pi*f*x)*np.minimum(1, (L - x)/0.02)*g)
def rumble(a, b_, g=0.2):
    s0, e0 = int(a*SR), min(N, int(b_*SR)); x = np.arange(e0 - s0)/SR
    env = np.minimum(1, x/0.5)*np.minimum(1, (x[-1] - x)/0.8)
    mix[s0:e0] += (lp(nz[s0:e0], 80)*8*env*g).astype(np.float32)
def static(at, L=0.6, g=0.06):
    n = int(L*SR); x = np.arange(n)/SR; add(at, (rs.normal(0, 1, n) - lp(rs.normal(0, 1, n), 3))*np.sin(np.pi*x/L)*g)
def powerdown(at, g=0.12, L=1.1):
    n = int(L*SR); x = np.arange(n)/SR; f = 120*np.exp(-x*2.2) + 30
    add(at, np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*1.5)*g + np.sin(2*np.pi*np.cumsum(2*f)/SR)*np.exp(-x*2)*g*0.4)
def wind(a, b_, g=0.05):
    s0, e0 = int(a*SR), min(N, int(b_*SR)); x = np.arange(e0 - s0)/SR
    w = lp(nz[s0:e0], 40) - lp(nz[s0:e0], 400); env = (0.6 + 0.4*np.sin(2*np.pi*0.13*x))*np.minimum(1, x/0.6)*np.minimum(1, (x[-1] - x)/0.6)
    mix[s0:e0] += (w*6*env*g).astype(np.float32)
def wind(a, b_, g=0.05):
    s0, e0 = int(a*SR), min(N, int(b_*SR)); x = np.arange(e0 - s0)/SR
    w = lp(nz[s0:e0], 40) - lp(nz[s0:e0], 400); env = (0.6 + 0.4*np.sin(2*np.pi*0.13*x))*np.minimum(1, x/0.6)*np.minimum(1, (x[-1] - x)/0.6)
    mix[s0:e0] += (w*6*env*g).astype(np.float32)
def groan(a, b_, g=0.08):
    s0, e0 = int(a*SR), min(N, int(b_*SR)); x = np.arange(e0 - s0)/SR
    f = 55 + 18*np.sin(2*np.pi*0.2*x); env = np.minimum(1, x/0.8)*np.minimum(1, (x[-1] - x)/0.8)*(0.6 + 0.4*np.sin(2*np.pi*0.2*x))
    mix[s0:e0] += ((np.sin(2*np.pi*np.cumsum(f)/SR) + 0.4*np.sin(2*np.pi*np.cumsum(f*2.03)/SR))*env*g).astype(np.float32)
def crack(at, g=0.5):
    n = int(1.2*SR); x = np.arange(n)/SR; w = rs.normal(0, 1, n)
    add(at, (w*np.exp(-x*9) + lp(w, 20)*np.exp(-x*2.5)*3)*g)
def splash(at, g=0.25, L=1.8):
    n = int(L*SR); x = np.arange(n)/SR; w = rs.normal(0, 1, n) - lp(rs.normal(0, 1, n), 6)
    add(at, w*np.minimum(1, x/0.05)*np.exp(-x*2.2)*g + lp(rs.normal(0, 1, n), 40)*np.exp(-x*3)*g*3)
def siren(a, b_, g=0.05):
    s0, e0 = int(a*SR), min(N, int(b_*SR)); x = np.arange(e0 - s0)/SR
    f = 700 + 250*np.sin(2*np.pi*0.9*x); mix[s0:e0] += (np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*0.5*np.minimum(1, x/0.1)*np.minimum(1, (x[-1] - x)/0.2)*g).astype(np.float32)
def buzzbed(a, b_, g=0.05):
    s0, e0 = int(a*SR), min(N, int(b_*SR)); x = np.arange(e0 - s0)/SR
    mix[s0:e0] += ((np.sign(np.sin(2*np.pi*60*x))*0.4 + lp(nz[s0:e0], 2)*0.6)*np.minimum(1, x/0.05)*np.minimum(1, (x[-1] - x)/0.05)*g).astype(np.float32)
def staticb(a, b_, g=0.05):
    s0, e0 = int(a*SR), min(N, int(b_*SR)); mix[s0:e0] += ((nz[s0:e0] - lp(nz[s0:e0], 3))*g).astype(np.float32)
def engine(a, b_, g=0.05, fade_out=False):
    s0, e0 = int(a*SR), min(N, int(b_*SR)); x = np.arange(e0 - s0)/SR
    env = np.minimum(1, x/0.4)*(np.maximum(0, 1 - x/max(0.1, x[-1])) if fade_out else np.minimum(1, (x[-1] - x)/0.4))
    mix[s0:e0] += ((lp(nz[s0:e0], 30)*4 + 0.3*np.sin(2*np.pi*np.cumsum(180 + 40*env)/SR))*env*g).astype(np.float32)
def wave_wash(a, b_, g=0.04):
    s0, e0 = int(a*SR), min(N, int(b_*SR)); x = np.arange(e0 - s0)/SR
    mix[s0:e0] += (lp(nz[s0:e0], 60)*5*(0.6 + 0.4*np.sin(2*np.pi*0.15*x))*np.minimum(1, x/0.5)*np.minimum(1, (x[-1] - x)/0.5)*g).astype(np.float32)

# ---------- automatic cues from the scene spec (beats.py) ----------
def heartbeat(a, b_, g=0.05, bpm=62):
    k = a
    while k < b_:
        for off, gg in ((0, 1.0), (0.22, 0.6)):
            n = int(0.18*SR); x = np.arange(n)/SR; add(k + off, np.sin(2*np.pi*48*x)*np.exp(-x*22)*g*gg)
        k += 60/bpm
CUES = json.load(open(B + "/cues.json"))
for c_ in CUES:
    kind, at, n = c_[0], c_[1], (c_[2] if len(c_) > 2 else 0)
    if kind == "whoosh": whoosh(at)
    elif kind == "kick": typing(at, min(n, 40), 28)
    elif kind == "big": boom(at, 0.10, 1.2)
    elif kind == "num": boom(at, 0.14, 1.6)
    elif kind in ("card", "clip"): rustle(at - 0.2, 0.22)
    elif kind == "img": whoosh(at + 0.25, 0.12)
    elif kind == "stamp": stamp(at, 0.38); boom(at, 0.12, 1.4)
    elif kind == "flash": boom(at, 0.22, 2.0); crack(at, 0.10)
    elif kind == "red": beep(at, 880, 0.15, 0.05); beep(at + 0.35, 880, 0.15, 0.05)
    elif kind == "cta": riser(at, 1.0, 0.08)
boom(0.0, 0.16)
import os as _os
if _os.path.exists(B + "/amb.json"):
    for fn, s0, s1, g in json.load(open(B + "/amb.json")):
        a = ST[s0]; b_ = ST[s1] + TL[s1]["dur"] if s1 in ST else TOTAL
        globals()[fn](a, b_, g)
fade = np.minimum(1, t/1.2) * np.minimum(1, (TOTAL - t)/1.0); mix *= fade.astype(np.float32)**0.3
act = np.abs(lp(VOICE, 2400)) > 0.004
mix *= (np.sqrt(np.mean(VOICE[act]**2)) * 10**(-16/20)) / np.sqrt(np.mean(mix[act]**2))
env = lp(lp(act.astype(np.float32), int(0.15*SR)), int(0.15*SR)); mix *= (1 - 0.45*env).astype(np.float32)
gcurve = np.ones(N, np.float32)
for k in J["order"]:
    a, b = int(ST[k]*SR), min(N, int((ST[k] + TL[k]["dur"])*SR))
    r = 20*np.log10(np.sqrt(np.mean(VOICE[a:b]**2))/np.sqrt(np.mean(mix[a:b]**2) + 1e-12))
    if r < 11: gcurve[a:b] = 10**((r - 11)/20)
gcurve = lp(gcurve, int(0.15*SR)); mix *= gcurve
mix = mix + VOICE; mix /= max(1.0, np.abs(mix).max()/0.97)
sf.write(B + "/mix.wav", mix, SR)
bed = mix - VOICE
for k in J["order"]:
    a, b = int(ST[k]*SR), int((ST[k] + TL[k]["dur"])*SR); print(k, round(20*np.log10(np.sqrt(np.mean(VOICE[a:b]**2))/np.sqrt(np.mean(bed[a:b]**2) + 1e-12)), 1), end="  ")
print("\ntotal", TOTAL)
