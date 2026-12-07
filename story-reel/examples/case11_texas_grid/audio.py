import json, re, subprocess, numpy as np, soundfile as sf
SR = 48000; FPS = 30; B = __import__("os").environ.get("CASE_DIR", "/home/claude/tx")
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
for k in J["order"][1:]: whoosh(ST[k])
boom(0.0, 0.25); tk = wv(0, "nobody"); (stamp(tk, 0.45), boom(tk, 0.2)) if tk else None
wind(0, ST[1], 0.03); wind(ST[1], ST[2], 0.06)
typing(ST[1] + 0.1, 30, 24)
for k in range(4): powerdown(ST[1] + S(1, 1)[1] + 0.8 + k*0.9, 0.1)
th = wv(2, "third"); powerdown(th, 0.14) if th else None
tb = wv(2, "blackouts"); stamp(tb, 0.4) if tb else None
for k in range(int(TL[3]["dur"]/0.8)):
    if ST[3] + k*0.8 > ST[3] + S(3, 1)[1] - 0.2: beep(ST[3] + k*0.8, 1000, 0.1, 0.06)
tc = wv(4, "collapse"); (stamp(tc, 0.45), boom(tc, 0.25)) if tc else None
tbw = wv(5, "below"); (riser(tbw + 0.2, 1.4, 0.18), buzzer(tbw, 0.6, 0.06)) if tbw else None
clock_start = wv(5, "clock") or ST[6]; clock_end = wv(7, "climb") or ST[8]
k = clock_start
while k < clock_end: click(k, 0.13); k += 0.5
tcut = wv(6, "cut")
if tcut:
    for j in range(5): powerdown(tcut + j*0.6, 0.08)
tm = wv(6, "millions"); stamp(tm, 0.35) if tm else None
beep(clock_end + 0.3, 1400, 0.25, 0.08); te = ST[7] + S(7, 1)[1]; boom(te, 0.15, 2.0)
rustle(ST[8] + 0.05, 0.25); rustle(ST[8] + 1.0, 0.25)
wind(ST[9], TOTAL, 0.05); td = wv(9, "died"); (stamp(td - 0.6, 0.45),) if td else None
rustle((td or ST[10]) + 0.2, 0.25)
to = wv(10, "out"); powerdown(to, 0.12) if to else None
fade = np.minimum(1, t/1.2) * np.minimum(1, (TOTAL - t)/1.0); mix *= fade.astype(np.float32)**0.3
act = np.abs(lp(VOICE, 2400)) > 0.004
mix *= (np.sqrt(np.mean(VOICE[act]**2)) * 10**(-16/20)) / np.sqrt(np.mean(mix[act]**2))
env = lp(lp(act.astype(np.float32), int(0.15*SR)), int(0.15*SR)); mix *= (1 - 0.45*env).astype(np.float32)
mix = mix + VOICE; mix /= max(1.0, np.abs(mix).max()/0.97)
sf.write(B + "/mix.wav", mix, SR)
bed = mix - VOICE
for k in J["order"]:
    a, b = int(ST[k]*SR), int((ST[k] + TL[k]["dur"])*SR); print(k, round(20*np.log10(np.sqrt(np.mean(VOICE[a:b]**2))/np.sqrt(np.mean(bed[a:b]**2) + 1e-12)), 1), end="  ")
print("\ntotal", TOTAL)
