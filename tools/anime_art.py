"""Anime key art on a cloud machine without a graphics card. python tools/anime_art.py <prompts.json> <out folder> <machine> <machines>
prompts.json: {"look": "...", "size": [w, h], "art": [{"name", "prompt", "seeds": [..], "cut": true}]}. Animagine XL 4.0 (Open RAIL++): 8 quick steps with SDXL-Lightning (smudgy, 5 min), or "steps": 24 with "cfg" and "not" (clean, 30 min); lines sharpened with Real-ESRGAN anime, cut-outs with isnet-anime."""
import sys, json, os, gc, time, torch, numpy as np; from PIL import Image
P = json.load(open(sys.argv[1])); out, me, of = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True)
jobs = [(a, s) for k in range(max(len(a['seeds']) for a in P['art'])) for a in P['art'] for s in a['seeds'][k:k + 1]][me::of]  # one seed of everything first
if not jobs: sys.exit()
from diffusers import StableDiffusionXLPipeline, EulerDiscreteScheduler, EulerAncestralDiscreteScheduler
M = 'cagliostrolab/animagine-xl-4.0'; W, H = P['size']; t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:.0f}s', *a, flush=True)
pipe = StableDiffusionXLPipeline.from_pretrained(M, torch_dtype=torch.float32)
[m.float() for m in (pipe.text_encoder, pipe.text_encoder_2, pipe.unet, pipe.vae)]  # one layer stays half precision otherwise
with torch.no_grad(): emb = [pipe.encode_prompt(a['prompt'] + ', ' + P['look'], negative_prompt=P.get('not'), do_classifier_free_guidance='steps' in P, device='cpu') for a, _ in jobs]
pipe.text_encoder = pipe.text_encoder_2 = None; gc.collect(); say('words read')
slow = 'steps' in P
if not slow: pipe.load_lora_weights('ByteDance/SDXL-Lightning', weight_name='sdxl_lightning_8step_lora.safetensors'); pipe.fuse_lora(); pipe.unload_lora_weights(); gc.collect()
pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config) if slow else EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing='trailing', prediction_type='epsilon'); pipe.vae.enable_tiling(); say('model ready')
from spandrel import ModelLoader; up = ModelLoader().load_from_file('/tmp/anime6b.pth').eval()
def sharp(im):  # 4x in tiles, then down to 1.9x
    x = torch.from_numpy(np.asarray(im)).permute(2, 0, 1)[None].float() / 255; o = torch.zeros(1, 3, H * 4, W * 4); T, B = 256, 16
    for y in range(0, H, T):
        for z in range(0, W, T):
            y0, y1, z0, z1 = max(0, y - B), min(H, y + T + B), max(0, z - B), min(W, z + T + B); q = up(x[:, :, y0:y1, z0:z1]); o[:, :, y * 4:min(H, y + T) * 4, z * 4:min(W, z + T) * 4] = q[:, :, (y - y0) * 4:(y - y0) * 4 + (min(H, y + T) - y) * 4, (z - z0) * 4:(z - z0) * 4 + (min(W, z + T) - z) * 4]
    return Image.fromarray((o[0].clamp(0, 1).permute(1, 2, 0).numpy() * 255).astype('uint8')).resize((int(W * 1.9) // 2 * 2, int(H * 1.9) // 2 * 2), Image.LANCZOS)
for (a, s), (e, ne, pe, npe) in zip(jobs, emb):
    with torch.no_grad(): im = pipe(prompt_embeds=e, negative_prompt_embeds=ne, pooled_prompt_embeds=pe, negative_pooled_prompt_embeds=npe, width=W, height=H, num_inference_steps=P.get('steps', 8), guidance_scale=P.get('cfg', 0), generator=torch.Generator().manual_seed(s)).images[0]; say('drawn', a['name'], s); im = sharp(im)
    im.save(f"{out}/{a['name']}-{s}.jpg", quality=95); say('sharp')
    if a.get('cut'): from rembg import remove, new_session; remove(im, session=new_session('isnet-anime'), only_mask=True).save(f"{out}/{a['name']}-{s}-mask.png")
