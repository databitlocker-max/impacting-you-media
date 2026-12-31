#!/usr/bin/env bash
# Final delivery for a beats.py reel WITH the follow/subscribe end card (cases #28+).
# Owner rule 7 (Dec 21 2026): the end card must follow the last spoken line immediately, with no pause,
# so viewers don't swipe away. assemble.py keeps only 0.1 s after the closing question; the reel's
# 0.6 s loop tail is trimmed here; the end-card voice starts at 0 s (no delay).
# Usage (in the case work dir, after scenes + mix.wav): finalize.sh <case_no> <case_dir> [end-card bg.webp]
set -euo pipefail
N=$1; DIR=$2; BG=${3:-$DIR/art/house.webp}; P=$(cd "$(dirname "$0")/.." && pwd)/posts
ORDER=$(python3 -c "import json;print(' '.join(map(str,json.load(open('timeline.json'))['order'])))")
for s in $ORDER; do echo "file 'scenes/s$s.mp4'"; done > list.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i list.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 25 -maxrate 10M -bufsize 20M \
  -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart reel_raw.mp4
E=$(python3 -c "import soundfile as sf;print(round(sf.info('vo_end.wav').duration+1.1,2))")
ffmpeg -loglevel error -y -i vo_end.wav -af "apad,loudnorm=I=-15:TP=-1.5" -t $E -ar 48000 -ac 2 end_norm.wav
EC_BG=$BG python3 "$DIR/endcard.py" follow $E ec_both.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 reel_raw.mp4); T=$(python3 -c "print(round($D-0.6,3))")
ffmpeg -loglevel error -y -i reel_raw.mp4 -i ec_both.mp4 -i end_norm.wav -loop 1 -t 1 -framerate 30 -i thumbA.jpg -filter_complex \
"[0:v]trim=end=$T,setpts=PTS-STARTPTS,scale=886:1574:flags=lanczos,pad=1080:1920:97:176:color=0x09090c,setsar=1,fps=30,format=yuv420p[a];[0:a]atrim=end=$T,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[aa];\
[1:v]scale=886:1574:flags=lanczos,pad=1080:1920:97:176:color=0x09090c,setsar=1,fps=30,format=yuv420p[e];[2:a]aformat=channel_layouts=stereo[ea];\
[a][aa][e][ea]concat=n=2:v=1:a=1[v0][ao];[3:v]scale=1080:1920,setsar=1[t];[v0][t]overlay=0:0:enable='lt(t,${COVER:-0.1})',format=yuv420p[v]" \
-map "[v]" -map "[ao]" -c:v libx264 -preset veryfast -crf 23 -maxrate 6M -bufsize 12M -profile:v high -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
"$P/impacting_you_case${N}.mp4"
echo "FINAL $P/impacting_you_case${N}.mp4 $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$P/impacting_you_case${N}.mp4")s"
