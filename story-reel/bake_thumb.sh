#!/usr/bin/env bash
# Bake the thumbnail into the first 0.8 s of a reel so Facebook uses it as the cover.
# (Buffer cannot attach a custom cover image to a Facebook Reel.) Audio is copied untouched.
# Usage: bake_thumb.sh in.mp4 thumb.jpg out.mp4
set -euo pipefail
ffmpeg -loglevel error -y -i "$1" -loop 1 -t 1 -framerate 30 -i "$2" \
  -filter_complex "[1:v]scale=1080:1920,format=yuva420p,fade=t=out:st=0.6:d=0.2:alpha=1[t];[0:v][t]overlay=0:0:enable='lt(t,0.8)',format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -preset veryfast -crf 21 -profile:v high -pix_fmt yuv420p -c:a copy -movflags +faststart "$3"
