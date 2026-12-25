import json, subprocess, sys
sys.path.insert(0, "/home/claude/impacting-you-media/story-reel/examples/case33_dupont_plaza")
from voice_lines import LX
import soundfile as sf
J = json.load(open("timeline.json"))["scenes"]
cues = []
for k in sorted(J, key=int):
    sc = J[k]
    for cap, a, b in sc["sents"]: cues.append((sc["start"] + a, sc["start"] + b, cap))
D = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","reel_raw.mp4"])) - 0.6
cues.append((D + 0.3, D + 0.3 + sf.info("vo_end.wav").duration, LX[-1][2]))
def ts(t): h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s%1)*1000))%1000:03d}"
with open(sys.argv[1], "w") as f:
    for n, (a, b, c) in enumerate(cues, 1): f.write(f"{n}\n{ts(a)} --> {ts(b)}\n{c}\n\n")
print(len(cues))
