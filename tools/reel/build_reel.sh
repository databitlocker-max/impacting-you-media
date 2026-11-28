#!/bin/bash
# One-command Reel build: preview stills -> full render -> house music -> final MP4 + cover.
# Usage: tools/reel/build_reel.sh path/to/reel.json OUTDIR NNN
#   (set PREVIEW_ONLY=1 to stop after the preview stills)
set -euo pipefail
SPEC=$1; OUT=$2; NNN=$3
TOOLS=$(cd "$(dirname "$0")" && pwd)
THEME="$TOOLS/music/impacting_you_suspense_theme.wav"
[ -f "$THEME" ] || (cd "$TOOLS" && python3 make_theme.py)   # rebuilds the identical theme if missing
mkdir -p "$OUT"
python3 "$TOOLS/make_reel.py" "$SPEC" "$OUT" preview
[ "${PREVIEW_ONLY:-0}" = 1 ] && { echo "preview stills in $OUT"; exit 0; }
python3 "$TOOLS/make_reel.py" "$SPEC" "$OUT"
N=$(python3 -c "import json,sys;print(len(json.load(open(sys.argv[1]))['scenes']))" "$SPEC")
( cd "$OUT"
  : > list.txt; for i in $(seq 1 $N); do echo "file s$i.mp4" >> list.txt; done
  ffmpeg -loglevel error -y -f concat -safe 0 -i list.txt -c copy silent.mp4
  python3 "$TOOLS/make_audio.py" events.json "$THEME" audio.wav
  ffmpeg -loglevel error -y -i audio.wav -af "acompressor=threshold=-20dB:ratio=3:attack=5:release=150,loudnorm=I=-15:TP=-1:LRA=9" -ar 44100 audio_n.wav
  ffmpeg -loglevel error -y -i silent.mp4 -i audio_n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart tmp_final.mp4
  mv tmp_final.mp4 "impacting_you_${NNN}_reel.mp4"
  ffmpeg -loglevel error -y -ss 4 -i "impacting_you_${NNN}_reel.mp4" -frames:v 1 -q:v 2 "impacting_you_${NNN}_reel_cover.jpg"
  rm -f chk_*.png
  for t in $(python3 -c "import json;e=json.load(open('events.json'));s=e['scenes']+[e['total']];print(' '.join(f'{b-0.3:.2f}' for b in s[1:]))"); do
    ffmpeg -loglevel error -y -ss $t -i "impacting_you_${NNN}_reel.mp4" -frames:v 1 -vf scale=360:640 "chk_$t.png"; done
  python3 - <<'PY'
from PIL import Image; import glob
fs=sorted(glob.glob('chk_*.png'),key=lambda f:float(f[4:-4])); m=Image.new('RGB',(360*len(fs),640))
[m.paste(Image.open(f),(i*360,0)) for i,f in enumerate(fs)]; m.save('final_check.png')
PY
  ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "impacting_you_${NNN}_reel.mp4" )
echo "DONE $OUT/impacting_you_${NNN}_reel.mp4  (look at $OUT/final_check.png)"
