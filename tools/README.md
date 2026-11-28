# Impacting You: production tools

## Daily format rule (from #030, 28 Nov 2026)
- Two news items a day: **one image post + one Reel**.
- **Even news number → Reel. Odd news number → image post.** (#030 Reel, #031 image, #032 Reel, ...)
- Posting times, captions, Buffer flow and logging are the same for both formats.

## Image post (locked design v1.4)
`python3 tools/post/render_post.py story.json out.png --hero banner.webp`
Needs `assets/locked.css` + `assets/logo.jpg` (or `logo.b64.txt`) next to the script. All checks must PASS.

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
python3 tools/reel/make_reel.py reel.json out/ preview      # check stills first
python3 tools/reel/make_reel.py reel.json out/              # s1..s6.mp4 + events.json
python3 tools/reel/make_audio.py out/events.json tools/reel/music/impacting_you_suspense_theme.wav out/audio.wav
cd out && printf "file s%d.mp4\n" 1 2 3 4 5 6 > list.txt && ffmpeg -f concat -safe 0 -i list.txt -c copy silent.mp4
ffmpeg -i audio.wav -af "acompressor=threshold=-20dB:ratio=3:attack=5:release=150,loudnorm=I=-15:TP=-1:LRA=9" -ar 44100 audio_n.wav
ffmpeg -i silent.mp4 -i audio_n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart impacting_you_NNN_reel.mp4
```

## Music: one suspense theme for every Reel
`tools/reel/music/impacting_you_suspense_theme.wav` (64 s, 60 bpm, E minor). It has a low E/B drone, a heartbeat pulse, clock ticks, a soft E–F#–G#–B ostinato and gentle risers. It was modelled on reel #028's suspense bed. `make_audio.py` lays the word ticks and scene whooshes over it and fades the music out on the end card. Always use this file. Don't regenerate or swap it, so every Reel sounds the same. (`make_theme.py` can rebuild it exactly if the file is lost.)

Example: `tools/reel/examples/030/` (reel.json + scene images).
