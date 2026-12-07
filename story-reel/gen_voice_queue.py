import sys, os, time, torch, torchaudio, importlib.util
from chatterbox.tts import ChatterboxTTS
m = ChatterboxTTS.from_pretrained(device="cpu")
for job in sys.argv[1:]:
    d, idx, off = job.split(":"); off = int(off)
    sp = importlib.util.spec_from_file_location("L" + d, f"/tmp/claude-0/-home-claude-impacting-you-media/0c95a358-cbdb-551c-af1b-c4c0b0450ae8/scratchpad/{d}/lines.py"); mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
    ids = range(len(mod.LX)) if idx == "all" else [int(x) for x in idx.split(",")]
    for i in ids:
        t = time.time(); torch.manual_seed(7 + i + off); _, txt, _, _, ex, cfg = mod.LX[i]
        w = m.generate(txt, audio_prompt_path="/tmp/claude-0/-home-claude-impacting-you-media/0c95a358-cbdb-551c-af1b-c4c0b0450ae8/scratchpad/voice/ref.wav", exaggeration=ex, cfg_weight=cfg, temperature=0.75)
        torchaudio.save(f"/tmp/claude-0/-home-claude-impacting-you-media/0c95a358-cbdb-551c-af1b-c4c0b0450ae8/scratchpad/{d}/out/s{i:02d}.wav", w, m.sr); print(d, i, round(time.time() - t, 1), flush=True)
