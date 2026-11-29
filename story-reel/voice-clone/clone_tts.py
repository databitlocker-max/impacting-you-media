import sys, time, torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS
torch.set_num_threads(2)
t0 = time.time()
m = ChatterboxTTS.from_pretrained(device="cpu")
print("loaded", round(time.time()-t0, 1), "s", flush=True)
ref = "/home/claude/clone/ref_12s.wav"
jobs = [l.split("\t", 1) for l in open(sys.argv[1]).read().strip().split("\n")]
for name, text in jobs:
    t1 = time.time()
    torch.manual_seed(int(__import__("os").environ.get("SEED", "1971")))
    wav = m.generate(text, audio_prompt_path=ref, exaggeration=0.55, cfg_weight=0.45, temperature=0.7)
    ta.save(f"/home/claude/clone/out/{name}.wav", wav, m.sr)
    print(name, round(wav.shape[-1]/m.sr, 2), "s audio in", round(time.time()-t1, 1), "s", flush=True)
