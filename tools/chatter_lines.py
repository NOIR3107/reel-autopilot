"""Expressive voiceover with Chatterbox. Runs in GitHub Actions (chatterbox.yml), where the model downloads.
python tools/chatter_lines.py lines.json out_dir ref.wav [exaggeration] [takes]  -> out_dir/NN_T.wav (line NN, take T)"""
import json, os, sys
import torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS
lines, out, ref = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
ex = float(sys.argv[4]) if len(sys.argv) > 4 else .7
takes = int(sys.argv[5]) if len(sys.argv) > 5 else 3
os.makedirs(out, exist_ok=True)
m = ChatterboxTTS.from_pretrained(device='cpu')
for i, text in enumerate(lines):
    for k in range(takes):
        torch.manual_seed(100 * k + i)
        w = m.generate(text, audio_prompt_path=ref, exaggeration=ex + .12 * (k - 1), cfg_weight=.4, temperature=.8)
        ta.save(f'{out}/{i:02d}_{k}.wav', w, m.sr); print(i, k, round(w.shape[-1] / m.sr, 2), flush=True)
