"""Case 37: trim TTS lines, check with Whisper, build voice_raw.wav (scenes 0-15) + timeline.json, and vo_end.wav (closing line)."""
import json, re, numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
from voice_lines import LX
SR=48000; FPS=30
wm=WhisperModel("small.en",device="cpu",compute_type="int8")
def load(i):
    y,sr=sf.read(f"vo/s{i:02d}.wav",dtype="float32")
    if y.ndim>1: y=y.mean(1)
    y=librosa.resample(y,orig_sr=sr,target_sr=SR)
    e=np.convolve(np.abs(y),np.ones(480)/480,"same"); th=max(e)*0.04; idx=np.where(e>th)[0]
    y=y[max(0,idx[0]-1200):idx[-1]+2400]
    # owner rule (Dec 23 2026): no unnecessary pauses - shorten silences over 0.45 s to 0.35 s
    q=np.convolve(np.abs(y),np.ones(960)/960,"same")<max(e)*0.03; out=[]; k=0; n=len(y)
    while k<n:
        j=k
        while j<n and q[j]==q[k]: j+=1
        if q[k] and j-k>0.45*SR and k>0 and j<n: h=int(0.175*SR); out+= [y[k:k+h],y[j-h:j]]
        else: out.append(y[k:j])
        k=j
    return np.concatenate(out)
def words(y):
    segs,_=wm.transcribe(librosa.resample(y,orig_sr=SR,target_sr=16000),word_timestamps=True,initial_prompt="Air Florida Flight 90, Washington National Airport, engine anti-ice, Potomac River, Lenny Skutnik, Arland Williams, Impacting You")
    ws=[w for s in segs for w in s.words]; return ws
TL={}; voice=[]; t_abs=0.0; report=[]
for sc in range(16):
    t=0.12; sents=[]; wl=[]; chunk=[np.zeros(int(0.12*SR),np.float32)]
    for i,(s,spk,cap,pause,_,_) in enumerate(LX):
        if s!=sc: continue
        y=load(i); ws=words(y); heard=" ".join(w.word.strip() for w in ws); report.append((i,spk,heard))
        a0=ws[0].start if ws else 0.05; a1=ws[-1].end if ws else len(y)/SR
        cw=cap.split(); wts=[len(re.sub(r"\W","",w))+2 for w in cw]; tot=sum(wts); c=a0
        if len(ws)==len(cw): tm=[(w.start,w.end) for w in ws]
        else:
            tm=[]
            for w in wts: d=(a1-a0)*w/tot; tm.append((c,c+d)); c+=d
        for w,(b,e) in zip(cw,tm): wl.append([w,round(t+b,3),round(t+e,3)])
        wl.append(None); sents.append([cap,round(t+a0,3),round(t+a1,3)])
        chunk.append(y); t+=len(y)/SR
        if sc==15 and i==len(LX)-2: pause=0.1  # owner rule 7: end card follows the last line with no pause
        chunk.append(np.zeros(int(pause*SR),np.float32)); t+=pause
    if sc==15: t+=0.6; chunk.append(np.zeros(int(0.6*SR),np.float32))
    nf=int(round(t*FPS)); dur=nf/FPS; seg=np.concatenate(chunk)
    seg=np.pad(seg,(0,max(0,int(dur*SR)-len(seg))))[:int(dur*SR)]
    voice.append(seg); TL[str(sc)]=dict(dur=dur,nf=nf,start=round(t_abs,4),sents=sents,words=wl); t_abs+=dur
sf.write("voice_raw.wav",np.concatenate(voice),SR)
json.dump(dict(order=list(range(16)),scenes=TL),open("timeline.json","w"),indent=1)
y=load(len(LX)-1); ws=words(y); report.append((len(LX)-1,LX[-1][1]," ".join(w.word.strip() for w in ws))); sf.write("vo_end.wav",y,SR)
for i,a,b in report: print(i,"|",a,"\n   heard:",b)
print("total",round(t_abs,2))
