# Impacting You: production tools

## Daily format rule (from 30 Nov 2026, owner decision 29 Nov)
- Two news items a day, and **both are Reels** (#032 and #033 were the first all-Reel day).
- No static image posts unless the owner asks for one. The old "even = Reel, odd = image" rule is retired.
- Posting slots: first Reel 12:00 PM ET = 10:30 PM IST; second Reel 6:00 PM ET = 4:30 AM IST (next day).
- Buffer: Impacting You Facebook page only (`6b086ab28541f09ecbb2ce50`), `metadata.facebook = {type: "reel"}`, video asset from the raw.githubusercontent.com URL with `thumbnailOffset: 4000`.

## Image post (retired, only if the owner asks)
`python3 tools/post/render_post.py story.json out.png --hero banner.webp`
Uses `tools/post/assets/locked.css` and `tools/post/assets/logo.jpg`. All checks must PASS.

## Reel (format of reel #028)
1080×1920, 30 fps, about 35–40 s. Scenes:
1. **hook**: big yellow stat (1–3 chars so it fits, e.g. `10`, `90+`, `1K+`; give the exact number in the text), chip "Place · DD Mon", headline + "3 things to know."
2. **1 of 3 · What happened**: photo scene
3. **2 of 3 · ...**: photo scene or a **big** number scene
4. **3 of 3 · ...**: photo scene or a big number scene
5. **Why it matters**: photo scene
6. **end**: logo, "*Send* this to someone who ...", Follow @impacting_you pill

Text is typed word by word (`*word*` = yellow). There is a yellow progress bar on top, the brand row, NEWS #NNN, and sources on the fact scenes.
Photos: Hugging Face Z-Image Turbo, 1152x896, symbolic, no text, faces, flags or logos.

```
PREVIEW_ONLY=1 tools/reel/build_reel.sh reel.json out/ NNN   # 1) check the preview stills
tools/reel/build_reel.sh reel.json out/ NNN                  # 2) full build -> out/impacting_you_NNN_reel.mp4 + _reel_cover.jpg
```
Then look at `out/final_check.png` (6 frames from the final MP4). The script runs make_reel.py → concat → make_audio.py (house theme) → loudnorm → mux → cover.

## Music: one suspense theme for every Reel
`tools/reel/music/impacting_you_suspense_theme.wav` (64 s, 60 bpm, E minor). It has a low E/B drone, a heartbeat pulse, clock ticks, a soft E–F#–G#–B ostinato and gentle risers. It was modelled on reel #028's suspense bed. `make_audio.py` lays the word ticks and scene whooshes over it and fades the music out on the end card. Always use this file. Don't regenerate or swap it, so every Reel sounds the same. (`make_theme.py` can rebuild it exactly if the file is lost.)

Examples: `tools/reel/examples/030/`, `032/` (Ukraine drones, `1K+` hook) and `033/` (Afghan school blast), each with reel.json + scene images.
