import json
from faster_whisper import WhisperModel
import os
BASE = os.environ.get("REEL_DIR", os.getcwd())  # working folder: timeline.json, words.json, voice_clean.wav, docs/, scenes/
m = WhisperModel("small.en", device="cpu", compute_type="int8")
import soundfile as sf
audio, _ = sf.read(BASE + "/in/voice16.wav", dtype="float32")
segs, info = m.transcribe(audio, word_timestamps=True, beam_size=5, vad_filter=False,
    initial_prompt="The Tylenol murders. Chicago, 1982. Extra-Strength Tylenol. Cyanide. Extortion.")
words = []
for s in segs:
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}")
    for w in s.words: words.append(dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3), p=round(w.probability, 3)))
json.dump(words, open(BASE + "/words.json", "w"), indent=0)
