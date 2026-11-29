# Voice clone (fallback when the owner can't record)

Local, CPU-only Chatterbox TTS cloned from a 12 s clean clip of the owner's voice. The clip is NOT in this repo (keep voice samples private).

Setup: Python 3.11 venv, `pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu chatterbox-tts "setuptools<81"` (setuptools<81 keeps the Perth watermark working — leave it on).

1. Write the script as lines in `caseNN_lines.py` (scene, tts_text, caption_text, pause). Spell numbers as words in tts_text; captions use digits.
2. `python clone_tts.py lines.tsv` → out/sNN.wav (about 9× realtime on CPU). `SEED=n` env var picks a different take.
3. Build step transcribes every line with faster-whisper and flags missing words. Flags that are only digits vs words are fine. Real misreads: regenerate with a new SEED, or rephrase (e.g. "bourbon" → "bourbon and soda"), then update the caption text to match.
4. Always tell the owner the narration is an AI clone of their voice and offer to swap in a real recording; note it in the YouTube description.
