"""Write an .srt from a case timeline.json: python3 make_srt.py timeline.json out.srt"""
import json, sys
J = json.load(open(sys.argv[1]))
def ts(x):
    ms = int(round(x*1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
out = []; n = 1
for k in J["order"]:
    sc = J["scenes"][str(k)]
    for cap, a, b in sc["sents"]:
        out.append(f"{n}\n{ts(sc['start'] + a)} --> {ts(sc['start'] + b)}\n{cap.replace('...', '…')}\n"); n += 1
open(sys.argv[2], "w").write("\n".join(out))
