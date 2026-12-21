import sys, json, time, torch
import transformers.utils as _tu
for _n,_v in [("FLAX_WEIGHTS_NAME","flax_model.msgpack"),("FLAX_WEIGHTS_INDEX_NAME","flax_model.msgpack.index.json")]:
    hasattr(_tu,_n) or setattr(_tu,_n,_v)
from diffusers.pipelines.stable_diffusion.pipeline_stable_diffusion import StableDiffusionPipeline as AutoPipelineForText2Image
torch.set_num_threads(2)
p = AutoPipelineForText2Image.from_pretrained("stabilityai/sd-turbo", variant="fp16", torch_dtype=torch.bfloat16, safety_checker=None, requires_safety_checker=False)
p.enable_attention_slicing(); p.enable_vae_slicing()
p.set_progress_bar_config(disable=True)
jobs = json.load(open(sys.argv[1]))
for name, prompt, seeds in jobs:
    for s in seeds:
        t = time.time()
        im = p(prompt, num_inference_steps=2, guidance_scale=0.0, width=512, height=896, generator=torch.Generator().manual_seed(s)).images[0]
        im.save(f"gen/{name}_{s}.png"); print(name, s, round(time.time()-t, 1), flush=True)
