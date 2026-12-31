import sys, time, torch, torchaudio, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voice_lines import LX
from chatterbox.tts import ChatterboxTTS
torch.set_num_threads(2)
m = ChatterboxTTS.from_pretrained(device="cpu"); os.makedirs("vo", exist_ok=True)
for i in map(int, sys.argv[1].split(",")):
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    t = time.time(); torch.manual_seed(seed + i); _, txt, _, _, ex, cfg = LX[i]
    w = m.generate(txt, audio_prompt_path="/home/claude/voice/ref.wav", exaggeration=ex, cfg_weight=cfg, temperature=0.75)
    torchaudio.save(f"vo/s{i:02d}.wav", w, m.sr); print(i, round(time.time()-t,1), flush=True)
