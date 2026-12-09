#!/usr/bin/env bash
# Full build for a beats.py case: scenes -> cues -> audio mix -> encode -> thumbnail -> bake.
# Usage: make_case.sh <case_no> <examples/caseNN_dir> <thumbnail background name>
# Env: CASE_DIR (work dir with timeline.json + voice_raw.wav), ART_DIR, REEL_DIR, POSTS (output folder)
set -euo pipefail
N=$1; DIR=$(cd "$(dirname "$0")" && pwd)/examples/$2; BGN=$3; cd "$CASE_DIR"; mkdir -p scenes
ORDER=$(python3 -c "import json;print(' '.join(map(str,json.load(open('timeline.json'))['order'])))")
TODO=""; for s in $ORDER; do [ -f scenes/s$s.mp4 ] || TODO="$TODO $s"; done
[ -z "$TODO" ] || python3 "$DIR/render.py" scenes $TODO
python3 "$DIR/render.py" cues cues.json
python3 "$(dirname "$DIR")/../audio_auto.py"
for s in $ORDER; do echo "file 'scenes/s$s.mp4'"; done > list.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i list.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 25 -maxrate 10M -bufsize 20M \
  -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart reel_raw.mp4
python3 "$DIR/../../make_thumb.py" "$DIR/thumb_spec.json" "$ART_DIR/$BGN.webp" "$POSTS/impacting_you_case${N}_thumb.jpg"
bash "$DIR/../../bake_thumb.sh" reel_raw.mp4 "$POSTS/impacting_you_case${N}_thumb.jpg" "$POSTS/impacting_you_case${N}.mp4"
cp timeline.json "$DIR/timeline.json"
echo "BUILT case $N"
