import json, sys, numpy as np, soundfile as sf, os
W = json.load(open(sys.argv[1])); src = sys.argv[2]; outdir = sys.argv[3]; anchors = list(map(int, sys.argv[4].split(",")))
a, SR = sf.read(src, dtype="float32"); os.makedirs(outdir, exist_ok=True)
hop = int(0.01*SR); rms = np.sqrt(np.convolve(a**2, np.ones(hop*3)/(hop*3), mode="same"))
def cutpt(k):
    lo = W[k-1][2] - 0.05; hi = W[k][1] + 0.12
    i0, i1 = int(lo*SR), int(hi*SR)
    if i1 <= i0: return int(W[k][1]*SR)
    return i0 + int(np.argmin(rms[i0:i1]))
cuts = [0] + [cutpt(k) for k in anchors[1:]] + [len(a)]
for n in range(len(anchors)):
    seg = a[cuts[n]:cuts[n+1]]
    f = np.ones(len(seg), np.float32); r = int(0.012*SR); f[:r] = np.linspace(0, 1, r); f[-r:] = np.linspace(1, 0, r)
    sf.write(f"{outdir}/s{n:02d}.wav", seg*f, SR); print(n, round(cuts[n]/SR, 2), round(cuts[n+1]/SR, 2))
