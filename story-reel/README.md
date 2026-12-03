# Impacting You — story-reel toolkit

Builds the daily "case file" reel (1080×1920, 30 fps) around the owner's recorded voice.
Used by the `impacting-you-story-reels` skill.

## Files
- `transcribe.py` — word timestamps from the recording (faster-whisper `small.en`). Writes `words.json`.
- `build_tl.py` — scene boundaries, sentence starts and caption fixes → `timeline.json`. Edit its `fix`, `ORDER`, `first` and `sents` per case.
- `render.py` — draws every scene. `python3 render.py still <scene> <t> out.png` for a test frame; `python3 render.py scenes 0 2 4 …` to render scene files into `scenes/`.
- `audio.py` — voice + music bed (11 dB under) + sound effects → `mix.wav`.
- `brand/` — Facebook cover, YouTube banner, page copy.
- `examples/case01/` — Case #1 (The Tylenol Murders): timeline, words, subtitles, cover, post copy, and the public-domain letter scan used in the reel.

## Run
All scripts read and write the working folder set by `REEL_DIR` (default: current directory).

```bash
export REEL_DIR=$PWD            # holds in/voice.m4a, docs/, timeline.json …
python3 transcribe.py           # → words.json (needs in/voice16.wav)
python3 build_tl.py             # → timeline.json
python3 render.py scenes 0 2 4 6 8 & python3 render.py scenes 1 3 5 7 9 & wait
python3 audio.py                # needs voice_clean.wav
# concat scenes in ORDER, add mix.wav, loudnorm -14 LUFS, CRF 25 (see the skill)
```

Needs ffmpeg, Pillow, numpy, soundfile, faster-whisper, and the Poppins, LM Mono and DejaVu fonts.
Each case's scene visuals in `render.py` are written for that story: keep the design system, change the scenes.

## Case #2 — D.B. Cooper (examples/case02_db_cooper)
Built from the owner's own recording: cut.py splits the take into script lines at the quietest point between words; build.py tightens pauses over 0.4 s and assembles the timeline. Minor slips are fixed by trimming the owner's own audio (never synthetic voice). Polish lessons: every scene needs a detailed prop (no placeholder shapes); show on screen any action the narration promises; no dip-to-black between cuts (punch-in instead); rain only in storm scenes, background ducked under the voice. Scripts use absolute paths from the build machine — adjust BASE/paths before reuse.

## Thumbnail (every reel, from 1 Dec 2026)
Each reel gets a suspense thumbnail that is baked into its first 3 frames (0.1 s) (Facebook takes the cover from the opening frame; Buffer can't attach a cover image to a Facebook Reel).
1. Background: Hugging Face Z-Image Turbo, `864x1536 ( 9:16 )`, a cinematic dark film-noir scene of the case's key object or place (no faces, no text, no logos, no real victims or suspects).
2. `python3 make_thumb.py spec.json bg.webp impacting_you_caseNN_thumb.jpg` — kicker "IMPACTING YOU · CASE #N", white + red two-line title, red stamp on a dark plate, typewriter hook. Every claim on it must match the sourced script. Examples: `examples/thumbnails.json`.
3. `./bake_thumb.sh reel.mp4 impacting_you_caseNN_thumb.jpg impacting_you_caseNN.mp4` — fits the reel into the Facebook safe frame (82%, centred at x 97, y 176 so the top label clears the status bar and captions clear Facebook's text and buttons), then shows the thumbnail full-screen for 3 frames. Same length, audio untouched.
   Thumbnail text stays inside x 70–1010, y 350–1520 (the feed shows only the centre 4:5).
4. Push both the MP4 and `posts/impacting_you_caseNN_thumb.jpg`; schedule with video `metadata.thumbnailOffset: 0`.
