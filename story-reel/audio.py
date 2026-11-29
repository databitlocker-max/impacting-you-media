import json, subprocess, numpy as np, soundfile as sf
import os
BASE = os.environ.get("REEL_DIR", os.getcwd())  # working folder: timeline.json, words.json, voice_clean.wav, docs/, scenes/
SR = 48000; FPS = 30
_J = json.load(open(BASE + "/timeline.json"))
TL = {int(k): v for k, v in _J["scenes"].items()}
STd = {k: v["start"] for k, v in TL.items()}
TOTAL = sum(v["nf"] for v in TL.values())/FPS; N = int(TOTAL*SR)
rs = np.random.RandomState(7)
mix = np.zeros(N, np.float32)
def add(at, x, g=1.0):
    s = int(at*SR)
    if s >= N or s + len(x) <= 0: return
    e = min(N, s+len(x)); mix[s:e] += (x[:e-s]*g).astype(np.float32)
def env(n, a=0.005, r=0.1):
    t = np.arange(n)/SR; return np.minimum(1, t/a)*np.exp(-t/r)
def lp(x, k): return np.convolve(x, np.ones(k)/k, mode="same")
v, sr = sf.read(BASE + "/voice_clean.wav")
if v.ndim > 1: v = v.mean(1)
VOICE = np.zeros(N, np.float32); VOICE[:min(N, len(v))] = v[:N].astype(np.float32)
t = np.arange(N)/SR
# drone bed: low detuned tones + dark noise, swelling with tension
noise = rs.normal(0, 1, N).astype(np.float32); dark = lp(lp(noise, 400), 400); dark /= np.abs(dark).max()+1e-6
swell = 0.5 + 0.5*np.clip(t/TOTAL, 0, 1)
drone = (0.05*np.sin(2*np.pi*49*t) + 0.04*np.sin(2*np.pi*49.6*t) + 0.025*np.sin(2*np.pi*98.3*t) + 0.08*dark)*(0.75+0.25*np.sin(2*np.pi*0.07*t))*swell
fade = np.minimum(1, t/1.5)*np.minimum(1, (TOTAL-t)/1.2)
mix += (drone*fade*0.9).astype(np.float32)

def thump(g=0.8):
    n = int(0.25*SR); x = np.arange(n)/SR
    return np.sin(2*np.pi*(55*np.exp(-x*8)+38)*x)*np.exp(-x*14)*g
def heartbeat(a, b, bpm=74, g=0.55):
    p = 60/bpm; k = a
    while k < b: add(k, thump(g)); add(k+0.22, thump(g*0.7)); k += p
def beep(at, f=1000, dur=0.09, g=0.08):
    n = int(dur*SR); x = np.arange(n)/SR; add(at, np.sin(2*np.pi*f*x)*np.minimum(1, x/0.004)*np.minimum(1, (dur-x)/0.01), g)
def flatline(at, dur, g=0.07): beep(at, 1000, dur, g)
def stamp(at, g=0.9):
    n = int(0.6*SR); x = np.arange(n)/SR
    body = np.sin(2*np.pi*(90*np.exp(-x*20)+50)*x)*np.exp(-x*10)
    crack = lp(rs.normal(0, 1, n), 3)*np.exp(-x*40)*0.8
    add(at, (body+crack)*g)
def boom(at, g=0.9, L=2.5):
    n = int(L*SR); x = np.arange(n)/SR
    b = np.sin(2*np.pi*np.cumsum(60*np.exp(-x*1.3)+26)/SR)*np.exp(-x*1.8)
    nz = lp(rs.normal(0, 1, n), 80)*np.exp(-x*4)*4
    add(at, (b+nz)*g)
def click(at, g=0.12):
    n = int(0.03*SR); x = np.arange(n)/SR
    add(at, (rs.normal(0, 1, n)*np.exp(-x*300) + 0.5*np.sin(2*np.pi*2400*x)*np.exp(-x*200))*g)
def typing(at, nchar, cps):
    for k in range(nchar): click(at + k/cps + rs.uniform(-0.008, 0.008), 0.1 + 0.05*rs.rand())
def whoosh(at, g=0.25, L=0.45):
    n = int(L*SR); x = np.arange(n)/SR
    w = lp(rs.normal(0, 1, n), 12)*np.sin(np.pi*x/L)**2
    add(at - L*0.6, w*g)
def pin(at):
    n = int(0.15*SR); x = np.arange(n)/SR; add(at, np.sin(2*np.pi*660*x)*np.exp(-x*30)*0.12 + np.sin(2*np.pi*120*x)*np.exp(-x*25)*0.4)

S = lambda i, k: TL[i]["sents"][k]
class _ST(dict):
    pass
ST = STd
for i in range(1, len(TL)): whoosh(ST[i])
boom(0.0, 0.7)
typing(ST[0]+0.3, 14, 14)
# scene 1: heartbeat + monitor until "she's gone"
gone = ST[1] + S(1, 3)[1]
heartbeat(ST[1]+0.2, gone); k = ST[1]+0.2
while k < gone: beep(k+0.11); k += 60/74
stamp(gone, 1.0); flatline(gone+0.1, 1.2, 0.05)
typing(ST[1]+0.2, 20, 18)
# scene 2
flat = ST[2] + S(2, 1)[1] + 0.6
heartbeat(ST[2]+0.1, flat, 80, 0.5); k = ST[2]+0.1
while k < flat: beep(k+0.11); k += 60/80
flatline(flat, 1.6, 0.07); typing(ST[2]+S(2, 1)[1], 29, 26)
# scene 3
typing(ST[3]+S(3, 2)[1], 12, 16)
# scene 4: two stamps + flatline
stamp(ST[4]+0.25); stamp(ST[4]+0.85); flatline(ST[4]+0.3, 1.8, 0.04)
# scene 5: pins + typing
a0, b0 = S(5, 0)[1], S(5, 0)[2]; rate = (b0-a0)/(5*0.45+0.4)
for kk in range(5): pin(ST[5]+a0 + kk*0.45*rate)
typing(ST[5]+0.2, 16, 16); typing(ST[5]+S(5, 2)[1], 35, 30)
# scene 6: step reveals
for st in [S(6, 0)[1], S(6, 0)[1]+(S(6, 0)[2]-S(6, 0)[1])*0.5, S(6, 1)[1]]: stamp(ST[6]+st, 0.35); typing(ST[6]+st, 22, 30)
# scene 7: letter typing
L = S(7, 1)[1]
typing(ST[7]+L+0.4, 21, 26); typing(ST[7]+S(7, 2)[1], 15, 18); typing(ST[7]+S(7, 2)[1]+1.0, 17, 20); typing(ST[7]+S(7, 2)[1]+1.7, 17, 20)
# scene 8
stamp(ST[8]+S(8, 1)[1]+0.3, 0.6)
# scene 9: unsolved + boom on "never caught"
boom(ST[9]+S(9, 2)[1], 0.8); stamp(ST[9]+S(9, 2)[1], 1.0)
def riser(end, L=1.6, g=0.35):
    n = int(L*SR); x = np.arange(n)/SR
    nz = rs.normal(0, 1, n); w = (lp(nz, 3) - lp(nz, 30))
    tone = np.sin(2*np.pi*np.cumsum(200 + 600*(x/L)**2)/SR)*0.3
    add(end - L, (w*0.7 + tone)*(x/L)**2.2*g)
riser(ST[5] + S(5, 2)[1], 1.8, 0.3)
riser(ST[9] + S(9, 2)[1], 1.4, 0.35)
riser(ST[1] + S(1, 3)[1], 1.2, 0.22)
S10 = TL[10]["sents"][1][1] - 0.3
k = STd[10] + S10; step = 0; endw = STd[10] + TL[10]["dur"] - 0.3
while k < endw:
    p = (k - STd[10] - S10)/(endw - STd[10] - S10)
    n = int(0.12*SR); x = np.arange(n)/SR
    add(k, (lp(rs.normal(0, 1, n), 8)*np.exp(-x*45) + 0.6*np.sin(2*np.pi*90*x)*np.exp(-x*35))*0.35*(1-0.85*p))
    k += 0.43; step += 1
def rustle(at, g=0.22, L=0.45):
    n = int(L*SR); x = np.arange(n)/SR
    nz = rs.normal(0, 1, n); band = nz - lp(nz, 4)
    add(at, band*(np.sin(np.pi*x/L)**2)*(0.6 + 0.4*np.sin(2*np.pi*23*x))*g)
s6 = TL[6]["sents"][0]; rustle(STd[6] + s6[1] + (s6[2]-s6[1])*0.62)
rustle(STd[7] + TL[7]["sents"][1][1], 0.28)
rustle(STd[9] + TL[9]["sents"][0][1] + 0.6)
mix *= fade.astype(np.float32)**0.3
act = np.abs(lp(VOICE, 2400)) > 0.004
vr = np.sqrt(np.mean(VOICE[act]**2)); br = np.sqrt(np.mean(mix[act]**2))
mix *= (vr*10**(-11/20))/br
print("voice dB", 20*np.log10(vr), "bed dB after", 20*np.log10(np.sqrt(np.mean(mix[act]**2))))
mix = mix + VOICE
mix /= max(1.0, np.abs(mix).max()/0.97)
sf.write(BASE + "/mix.wav", mix, SR)
print("total", TOTAL)
