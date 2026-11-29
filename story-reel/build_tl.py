import json
import os
BASE = os.environ.get("REEL_DIR", os.getcwd())  # working folder: timeline.json, words.json, voice_clean.wav, docs/, scenes/
W = json.load(open(BASE + '/words.json'))
OFF = 2.55; FPS = 30
fix = {10:"7", 21:"29th.", 23:"12-year-old", 24:"", 25:"", 27:"wakes", 35:"Extra-Strength", 36:"", 37:"",
       63:"a", 71:"sister-in-law", 72:"", 73:"", 70:"and", 77:"grieve.", 93:"survives.", 99:"suburbs,",
       135:"bottles", 136:"get", 147:"million...", 153:"man", 198:"killer?", 199:"Never"}
txt = [fix.get(i, w['w']) for i, w in enumerate(W)]
ORDER = [0,1,2,3,4,5,6,7,8,10,9]
first = {0:4, 1:20, 2:45, 3:66, 4:90, 5:94, 6:115, 7:133, 8:152, 10:170, 9:185}
sents = {0:[4,12], 1:[20,22,39,42], 2:[45,58], 3:[66,78,81], 4:[90], 5:[94,104,109], 6:[115,128],
         7:[133,140,145], 8:[152,162], 10:[170,178], 9:[185,197,199,201]}
starts = [OFF if k == 0 else W[first[s]]['s'] - 0.12 for k, s in enumerate(ORDER)]
end_all = W[-1]['e'] + 1.7
bounds = [round((t-OFF)*FPS) for t in starts] + [round((end_all-OFF)*FPS)]
TL = {}
for k, s in enumerate(ORDER):
    f0, f1 = bounds[k], bounds[k+1]; t0 = f0/FPS + OFF
    lastw = (first[ORDER[k+1]] if k+1 < len(ORDER) else len(W)) - 1
    sl = sents[s] + [lastw+1]
    S, words = [], []
    for j in range(len(sents[s])):
        a, b = sl[j], sl[j+1]-1
        cap = " ".join(t for t in txt[a:b+1] if t)
        S.append([cap, round(W[a]['s']-t0, 3), round(W[b]['e']-t0, 3)])
        for q in range(a, b+1):
            if txt[q]:
                e = W[q]['e']
                if q+1 <= b and txt[q+1] == "": e = W[q+1]['e'] if txt[q+2:q+3] != [""] else W[q+2]['e']
                words.append([txt[q], round(W[q]['s']-t0, 3), round(e-t0, 3)])
        words.append(None)
    TL[s] = dict(dur=(f1-f0)/FPS, nf=f1-f0, start=f0/FPS, sents=S, words=words)
json.dump(dict(order=ORDER, off=OFF, scenes={str(k): v for k, v in TL.items()}), open(BASE + '/timeline.json', 'w'), indent=1)
for s in ORDER: print(s, round(TL[s]['start'],2), round(TL[s]['dur'],2), [x[0][:28] for x in TL[s]['sents']])
print("total", bounds[-1]/FPS)
