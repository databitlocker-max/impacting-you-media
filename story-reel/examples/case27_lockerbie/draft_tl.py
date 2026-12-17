"""Placeholder timing (about 2.6 words/s) until the owner's recording arrives."""
import json, os, re
from lines import L
FPS=30; TL={}; t_abs=0.0
for sc in sorted({l[0] for l in L}):
    t=0.12; sents=[]; words=[]
    for s,cap,pause in L:
        if s!=sc: continue
        a=t
        for w in cap.split():
            d=0.16+0.055*len(re.sub(r"\W","",w))+(0.55 if w in("270","35","845","103") else 0.9 if w in("31,000","1988.") else 0)
            words.append([w,round(t,3),round(t+d,3)]); t+=d
            if w[-1] in ".,:": t+=0.18
        words.append(None); sents.append([cap,round(a,3),round(t,3)]); t+=pause
    nf=int(round((t+(0.4 if sc==max(l[0] for l in L) else 0))*FPS))
    TL[str(sc)]=dict(dur=nf/FPS,nf=nf,start=t_abs,sents=sents,words=words); t_abs+=nf/FPS
json.dump(dict(order=[int(k) for k in TL],scenes=TL),open("timeline.json","w"),indent=1)
print(round(t_abs,1),"s")
