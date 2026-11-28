# Impacting You: production tools

## Daily format rule (from #030, 28 Nov 2026)
- Two news items a day: **one image post + one Reel**.
- **Even news number → Reel. Odd news number → image post.** (#030 Reel, #031 image, #032 Reel, ...)
- Posting times, captions, Buffer flow and logging are the same for both formats.

## Image post (locked design v1.4)
`python3 tools/post/render_post.py story.json out.png --hero banner.webp`
Uses `tools/post/assets/locked.css` and `tools/post/assets/logo.jpg` (the official logo, cut from a published post). If the project's newer `locked.css` / `logo.b64.txt` can be read, copy them over these first. All checks must PASS.

## Reel (format of reel #028)
1080×1920, 30 fps, about 35–40 s. Scenes:
1. **hook**: big yellow stat (1–3 chars), chip "Place · DD Mon", headline + "3 things to know."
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

Example: `tools/reel/examples/030/` (reel.json + scene images).
