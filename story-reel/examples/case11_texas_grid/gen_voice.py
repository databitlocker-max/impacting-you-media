import sys, os, time, torch, torchaudio
sys.path.insert(0, "/tmp/claude-0/-home-claude-impacting-you-media/0c95a358-cbdb-551c-af1b-c4c0b0450ae8/scratchpad/tx"); from lines import L
from chatterbox.tts import ChatterboxTTS
m = ChatterboxTTS.from_pretrained(device="cpu")
off = int(os.environ.get("SEEDOFF", "0"))
for i in [int(x) for x in sys.argv[1].split(",")]:
    t = time.time(); torch.manual_seed(42 + i + off)
    w = m.generate(L[i][1], audio_prompt_path="/tmp/claude-0/-home-claude-impacting-you-media/0c95a358-cbdb-551c-af1b-c4c0b0450ae8/scratchpad/voice/ref.wav", exaggeration=0.6, cfg_weight=0.5, temperature=0.7)
    torchaudio.save(f"/tmp/claude-0/-home-claude-impacting-you-media/0c95a358-cbdb-551c-af1b-c4c0b0450ae8/scratchpad/tx/out/s{i:02d}.wav", w, m.sr); print(i, round(time.time() - t, 1), flush=True)
