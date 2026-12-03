#!/usr/bin/env bash
# Final delivery step for every reel:
#  1. Fit the reel into the Facebook Reels safe frame: scale to 82% (886x1574) on a near-black 1080x1920
#     canvas at x=97, y=176, so the top label clears the status bar/icons and the captions sit well above
#     the page name, caption text and side buttons (owner feedback 3 Dec 2026).
#  2. Show the thumbnail full-screen for the first 3 frames (0.1 s at 30 fps) so Facebook uses it as the
#     cover, then hard-cut into the reel. (Buffer cannot attach a cover image to a Facebook Reel.)
# Audio is copied untouched; length is unchanged.
# Usage: bake_thumb.sh in.mp4 thumb.jpg out.mp4 [thumb seconds, default 0.1]
set -euo pipefail
D="${4:-0.1}"
ffmpeg -loglevel error -y -i "$1" -loop 1 -t 1 -framerate 30 -i "$2" \
  -filter_complex "[0:v]scale=886:1574:flags=lanczos,pad=1080:1920:97:176:color=0x09090c,setsar=1[r];[1:v]scale=1080:1920,setsar=1[t];[r][t]overlay=0:0:enable='lt(t,$D)',format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -preset veryfast -crf 21 -profile:v high -pix_fmt yuv420p -c:a copy -movflags +faststart "$3"
