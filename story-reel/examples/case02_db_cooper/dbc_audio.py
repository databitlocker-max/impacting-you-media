import json, subprocess, numpy as np, soundfile as sf
SR = 48000; FPS = 30
J = json.load(open("/home/claude/dbc/timeline.json")); TL = {int(k): v for k, v in J["scenes"].items()}
ST = {k: v["start"] for k, v in TL.items()}
TOTAL = sum(v["nf"] for v in TL.values()) / FPS; N = int(TOTAL * SR)
rs = np.random.RandomState(3)
def lp(x, k): return np.convolve(x, np.ones(k) / k, mode="same")
mix = np.zeros(N, np.float32)
def add(at, x, g=1.0):
    s = int(at * SR)
    if s >= N or s + len(x) <= 0: return
    e = min(N, s + len(x)); mix[s:e] += (x[:e - s] * g).astype(np.float32)
S = lambda i, k: TL[i]["sents"][k]

subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/home/claude/dbc/voice_raw.wav", "-af",
                "highpass=f=75,equalizer=f=170:t=q:w=1:g=1.5,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=120:makeup=3,aecho=0.8:0.6:24|41:0.05|0.03,alimiter=limit=0.95",
                "/home/claude/dbc/voice_fx.wav"], check=True)
v, _ = sf.read("/home/claude/dbc/voice_fx.wav", dtype="float32")
VOICE = np.zeros(N, np.float32); VOICE[:min(N, len(v))] = v[:N]

t = np.arange(N) / SR
nz = rs.normal(0, 1, N).astype(np.float32)
dark = lp(lp(nz, 400), 400); dark /= np.abs(dark).max() + 1e-6
hiss = nz - lp(nz, 6); hiss /= np.abs(hiss).max() + 1e-6
drone = 0.05*np.sin(2*np.pi*46*t) + 0.035*np.sin(2*np.pi*46.7*t) + 0.07*dark
soft = lp(nz, 5) - lp(nz, 60); soft /= np.abs(soft).max() + 1e-6   # darker, gentler rain (no harsh hiss)
rmask = np.zeros(N, np.float32)
for k in (0, 5, 10):
    a, b = int(ST[k]*SR), int((ST[k] + TL[k]["nf"]/FPS)*SR); rmask[a:b] = 1
rmask = lp(lp(rmask, int(0.4*SR)), int(0.4*SR))
rainbed = soft * 0.025 * rmask * (0.8 + 0.2*np.sin(2*np.pi*0.11*t))
mix += (drone * (0.6 + 0.4*np.clip(t/TOTAL, 0, 1)) + rainbed).astype(np.float32)

def boom(at, g=0.9, L=2.6):
    n = int(L*SR); x = np.arange(n)/SR
    b = np.sin(2*np.pi*np.cumsum(55*np.exp(-x*1.2) + 24)/SR) * np.exp(-x*1.6)
    add(at, (b + lp(rs.normal(0, 1, n), 60)*np.exp(-x*3.5)*4) * g)
def thunder(at, g=1.0, L=3.5):
    n = int(L*SR); x = np.arange(n)/SR
    crack = (rs.normal(0, 1, n) - lp(rs.normal(0, 1, n), 3)) * np.exp(-x*9) * 0.8
    roll = lp(rs.normal(0, 1, n), 120) * 6 * np.exp(-x*0.9) * (0.6 + 0.4*np.sin(2*np.pi*3*x))
    add(at, (crack + roll) * g)
def stamp(at, g=0.9):
    n = int(0.6*SR); x = np.arange(n)/SR
    add(at, (np.sin(2*np.pi*(90*np.exp(-x*20)+50)*x)*np.exp(-x*10) + lp(rs.normal(0, 1, n), 3)*np.exp(-x*40)*0.8) * g)
def click(at, g=0.11):
    n = int(0.03*SR); x = np.arange(n)/SR
    add(at, (rs.normal(0, 1, n)*np.exp(-x*300) + 0.5*np.sin(2*np.pi*2400*x)*np.exp(-x*200)) * g)
def typing(at, n, cps):
    for k in range(n): click(at + k/cps + rs.uniform(-0.008, 0.008))
def whoosh(at, g=0.22, L=0.45):
    n = int(L*SR); x = np.arange(n)/SR; add(at - L*0.6, lp(rs.normal(0, 1, n), 12)*np.sin(np.pi*x/L)**2*g)
def rustle(at, g=0.22, L=0.45):
    n = int(L*SR); x = np.arange(n)/SR; w = rs.normal(0, 1, n); w = w - lp(w, 4)
    add(at, w*np.sin(np.pi*x/L)**2*(0.6 + 0.4*np.sin(2*np.pi*23*x))*g)
def riser(end, L=1.6, g=0.3):
    n = int(L*SR); x = np.arange(n)/SR; w = lp(rs.normal(0, 1, n), 3) - lp(rs.normal(0, 1, n), 30)
    add(end - L, (w*0.7 + np.sin(2*np.pi*np.cumsum(200 + 600*(x/L)**2)/SR)*0.3)*(x/L)**2.2*g)
def engine(a, b, g=0.25):
    s, e = int(a*SR), min(N, int(b*SR)); x = np.arange(e - s)/SR
    env = np.minimum(1, x/0.8)*np.minimum(1, (x[-1] - x)/0.8)
    mix[s:e] += ((lp(nz[s:e], 40)*3 + 0.3*np.sin(2*np.pi*110*x))*env*g).astype(np.float32)
def crackle(a, b, g=0.15):
    k = a
    while k < b: click(k, g*rs.uniform(0.4, 1.2)); k += rs.uniform(0.03, 0.18)

order = J["order"]
for k in order[1:]: whoosh(ST[k])
boom(0.0, 0.7); engine(0, ST[1], 0.1); typing(ST[0] + 0.2, 26, 22)
rustle(ST[0] + S(0, 1)[1], 0.25)
rustle(ST[1] + S(1, 0)[1] + 1.2, 0.22)
hit = ST[1] + S(1, 2)[1] + (S(1, 2)[2] - S(1, 2)[1]) * 0.72; riser(hit, 1.2, 0.25); stamp(hit, 1.0); boom(hit, 0.5)
stamp(ST[2] + 0.4, 0.35)
a = ST[3] + S(3, 0)[1] + 0.9
for k in range(24): click(a + k*0.065, 0.07)
engine(ST[4], ST[5], 0.18)
jump = ST[5] + S(5, 1)[1] + (S(5, 1)[2] - S(5, 1)[1]) * 0.85
engine(ST[5], jump + 0.5, 0.12); riser(jump, 1.6, 0.3); thunder(jump, 0.55)
rustle(ST[6] + 0.1, 0.3)
typing(ST[7] + 0.2, 12, 16)
stamp(ST[9] + S(9, 0)[1] + 0.9, 0.8); rustle(ST[9] + S(9, 0)[1] + 0.3, 0.25)
stamp(ST[10] + S(10, 1)[1], 0.9); thunder(ST[10] + S(10, 1)[1] + 0.2, 0.2)

def wtime(i, word):
    for w in TL[i]["words"]:
        if w and __import__("re").sub(r"\W", "", w[0]).lower() == word: return ST[i] + w[1]
    return ST[i]
def clink(at, g=0.25):
    n = int(0.5*SR); x = np.arange(n)/SR
    add(at, (np.sin(2*np.pi*3100*x) + 0.6*np.sin(2*np.pi*4700*x) + 0.3*np.sin(2*np.pi*6900*x)) * np.exp(-x*9) * g)
def fwump(at, g=0.5):
    n = int(0.7*SR); x = np.arange(n)/SR
    add(at, lp(rs.normal(0, 1, n), 25) * np.exp(-x*6) * (1 - np.exp(-x*80)) * 3 * g)
def scratch(at, L=0.35, g=0.18):
    n = int(L*SR); x = np.arange(n)/SR; w = rs.normal(0, 1, n); w = w - lp(w, 3)
    add(at, w * (0.5 + 0.5*np.sin(2*np.pi*14*x)) * np.sin(np.pi*x/L) * g)
crackle(wtime(7, 'campfire') - 0.2, ST[8] - 0.2, 0.1)
rustle(ST[1] + 0.05, 0.25)
clink(wtime(1, "bourbon") + 0.15)
rustle(ST[2] + 0.05, 0.2)
for k in range(10): click(ST[3] + TL[3]["sents"][0][1] + 0.9 + k*0.16, 0.16)
fwump(ST[5] + TL[5]["sents"][1][1] + (TL[5]["sents"][1][2] - TL[5]["sents"][1][1])*0.85 + 0.9, 0.6)
whoosh(ST[6] + 0.25, 0.3)
rustle(ST[7] + TL[7]["sents"][1][1], 0.28); stamp(ST[7] + TL[7]["sents"][2][1], 0.7)
typing(wtime(8, "called") - 0.1, 10, 14)
scratch(wtime(8, "reporter") + 0.4); click(wtime(8, "reporter") + 0.9, 0.2)
fade = np.minimum(1, t/1.2) * np.minimum(1, (TOTAL - t)/1.0)
mix *= fade.astype(np.float32)**0.3
act = np.abs(lp(VOICE, 2400)) > 0.004
mix *= (np.sqrt(np.mean(VOICE[act]**2)) * 10**(-17/20)) / np.sqrt(np.mean(mix[act]**2))
env = lp(lp(act.astype(np.float32), int(0.15*SR)), int(0.15*SR))
mix *= (1 - 0.45*env).astype(np.float32)   # duck background under the voice
mix = mix + VOICE; mix /= max(1.0, np.abs(mix).max()/0.97)
sf.write("/home/claude/dbc/mix.wav", mix, SR); print("total", TOTAL)
