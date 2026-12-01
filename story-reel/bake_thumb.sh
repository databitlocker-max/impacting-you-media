#!/usr/bin/env bash
# Bake the thumbnail into the first 3 frames (0.1 s at 30 fps) of a reel so Facebook uses it as the cover,
# then hard-cut straight into the reel so viewers barely notice it.
# (Buffer cannot attach a custom cover image to a Facebook Reel.) Audio is copied untouched.
# Usage: bake_thumb.sh in.mp4 thumb.jpg out.mp4 [seconds, default 0.1]
set -euo pipefail
D="${4:-0.1}"
ffmpeg -loglevel error -y -i "$1" -loop 1 -t 1 -framerate 30 -i "$2" \
  -filter_complex "[1:v]scale=1080:1920[t];[0:v][t]overlay=0:0:enable='lt(t,$D)',format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -preset veryfast -crf 21 -profile:v high -pix_fmt yuv420p -c:a copy -movflags +faststart "$3"
