#!/usr/bin/env python3
"""Voiceover with OmniVoice (k2-fsa/OmniVoice, the default engine of VoiceStudio). Runs in GitHub Actions
(.github/workflows/voice.yml) because the model downloads from Hugging Face.
python3 tools/omnivoice_lines.py lines.json out_dir "male, middle-aged, low pitch, american accent" [speed]
Optional 5th/6th args: a reference wav and its transcript, so every line copies that one voice (stops the voice drifting line to line).
lines.json is a list of sentences; writes out_dir/line_NN.wav and out_dir/vo.wav (all lines, 0.25 s gaps)."""
import sys, os, json
import numpy as np, soundfile as sf, torch
from omnivoice import OmniVoice

lines_path, out, instruct = sys.argv[1:4]
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
ref_audio = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] else None
ref_text = sys.argv[6] if len(sys.argv) > 6 and sys.argv[6] else None
os.makedirs(out, exist_ok=True)
torch.set_num_threads(os.cpu_count() or 4)
model = OmniVoice.from_pretrained('k2-fsa/OmniVoice', device_map='cpu', dtype=torch.float32)
sr = model.sampling_rate
lines = json.load(open(lines_path))
lines = [l if isinstance(l, str) else l[1] for l in lines]  # accept ["text"] or [[t, "text"]]
takes = []
for i, text in enumerate(lines):
    kw = dict(ref_audio=ref_audio, ref_text=ref_text) if ref_audio else dict(instruct=instruct or None)
    audio = model.generate(text=text, language='English', speed=speed, num_step=32, **kw)[0]
    a = audio.detach().cpu().numpy() if hasattr(audio, 'detach') else np.asarray(audio)
    a = a.reshape(-1).astype(np.float32)
    sf.write(f'{out}/line_{i:02d}.wav', a, sr)
    takes.append(a)
    print(f'{i:02d} {len(a) / sr:5.2f}s  {text}', flush=True)
gap = np.zeros(int(sr * 0.25), np.float32)
vo = np.concatenate([np.concatenate([t, gap]) for t in takes])
sf.write(f'{out}/vo.wav', vo / max(1e-6, np.abs(vo).max()) * 0.95, sr)
print('wrote', out, round(len(vo) / sr, 2), 's')
