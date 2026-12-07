"""Assemble the cloned narration, check every line against the script, and build timeline.json."""
import json, re, sys, numpy as np, soundfile as sf
sys.path.insert(0, __import__("os").environ["LINES_DIR"])
from lines import L
from faster_whisper import WhisperModel

SR = 48000; FPS = 30; LEAD = 0.12
def load(i):
    a, sr = sf.read(f"{__import__('os').environ.get('SRC', '/home/claude/clone/out')}/s{i:02d}.wav", dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
    e = np.abs(a); idx = np.where(e > e.max() * 0.03)[0]
    s0 = max(0, idx[0] - int(0.03 * SR)); s1 = min(len(a), idx[-1] + int(0.08 * SR))
    a = a[s0:s1]
    # tighten long internal pauses (>0.4 s) to 0.3 s, with short crossfades
    hop = int(0.01*SR); r = np.sqrt(np.convolve(a**2, np.ones(hop*3)/(hop*3), mode="same"))
    quiet = r < max(r.max()*0.04, 1e-4); out = []; i = 0; n = len(a)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) > 0.4*SR:
                keep = int(0.15*SR); out.append(a[i:i+keep]); out.append(a[j-keep:j]); i = j; continue
            out.append(a[i:j]); i = j
        else:
            j = i
            while j < n and not quiet[j]: j += 1
            out.append(a[i:j]); i = j
    return np.concatenate(out)

model = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()
scenes = sorted(set(s for s, _, _, _ in L))
TL, report, voice = {}, [], []
t_abs = 0.0
for sc in scenes:
    t = LEAD; parts = [np.zeros(int(LEAD * SR), np.float32)]; sents, words = [], []
    for i, (s, tts, cap, pause) in enumerate(L):
        if s != sc: continue
        a = load(i); d = len(a) / SR
        a16 = np.interp(np.arange(int(len(a) * 16000 / SR)) * SR / 16000, np.arange(len(a)), a).astype(np.float32)
        segs, _ = model.transcribe(a16, word_timestamps=True, beam_size=5)
        ws = [w for sg in segs for w in sg.words]
        heard = " ".join(w.word.strip() for w in ws)
        # misread check: compare spoken words with the script (numbers written as words in the script)
        exp, got = norm(tts), norm(heard)
        miss = [w for w in exp if w not in got]
        report.append((i, sc, round(d, 2), tts, heard, miss))
        # caption words: script caption words spread over the real spoken span, weighted by whisper word timings
        cw = cap.split()
        if ws:
            st, en = ws[0].start, ws[-1].end
            n = len(cw); spans = np.linspace(st, en, n + 1)
            # snap caption word starts to the nearest whisper word start for tighter sync
            starts = [w.start for w in ws]
            for k, w in enumerate(cw):
                a0 = min(starts, key=lambda x: abs(x - spans[k])) if k else st
                b0 = spans[k + 1]
                words.append([w, round(t + a0, 3), round(t + max(b0, a0 + 0.08), 3)])
        sents.append([cap, round(t, 3), round(t + d, 3)])
        words.append(None)
        parts.append(a); t += d
        pause = pause * float(__import__("os").environ.get("PSCALE", "1")); parts.append(np.zeros(int(pause * SR), np.float32)); t += pause
    seg = np.concatenate(parts); voice.append(seg)
    nf = int(round(len(seg) / SR * FPS))
    if sc == scenes[-1]: nf += int(0.4 * FPS)
    TL[str(sc)] = dict(dur=nf / FPS, nf=nf, start=t_abs, sents=sents, words=words)
    t_abs += nf / FPS
# pad each scene's audio to its frame-rounded length so audio and video stay in sync
out = []
for sc, seg in zip(scenes, voice):
    n = int(round(TL[str(sc)]["nf"] / FPS * SR)); seg = np.concatenate([seg, np.zeros(max(0, n - len(seg)), np.float32)])[:n]
    out.append(seg)
sf.write("" + __import__("os").environ["CASE_DIR"] + "/voice_raw.wav", np.concatenate(out), SR)
json.dump(dict(order=scenes, scenes=TL), open("" + __import__("os").environ["CASE_DIR"] + "/timeline.json", "w"), indent=1)
print("total", round(t_abs, 2), "s")
for i, sc, d, tts, heard, miss in report:
    flag = "OK " if not miss else "CHECK"
    print(f"{flag} s{i:02d} [{d}s] heard: {heard}" + (f"   <-- missing: {miss}" if miss else ""))
