"""Original instrumental tracks with ACE-Step 1.5 (MIT licence, commercial use OK). Runs in GitHub Actions (music.yml).
python tools/ace_music.py prompts.json out_dir   prompts.json: [{"name","prompt","lyrics","bpm","key","sec","seed"}]"""
import json, os, sys, subprocess, time
import torch, soundfile as sf
from diffusers import AceStepPipeline
jobs, out = json.load(open(sys.argv[1])), sys.argv[2]
os.makedirs(out, exist_ok=True)
pipe = AceStepPipeline.from_pretrained('ACE-Step/acestep-v15-xl-turbo-diffusers', torch_dtype=torch.bfloat16, low_cpu_mem_usage=True)
pipe.vae.to(torch.float32) if '--vae32' in sys.argv else None
for j in jobs:
    t = time.time()
    a = pipe(prompt=j['prompt'], lyrics=j.get('lyrics', '[instrumental]'), audio_duration=float(j['sec']), bpm=j['bpm'], keyscale=j['key'], timesignature='4',
             num_inference_steps=8, generator=torch.Generator().manual_seed(j['seed'])).audios[0]
    sf.write('tmp.wav', a.T.cpu().float().numpy(), pipe.sample_rate)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'tmp.wav', '-b:a', '256k', f"{out}/{j['name']}.mp3"], check=True); print(j['name'], round(time.time() - t), 's', flush=True)
