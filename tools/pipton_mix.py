#!/usr/bin/env python3
"""Heroes for Hire: build an episode's timing json (from the aligned voice) and its audio mix.
python3 tools/hfh_mix.py <ep> -> series/pipton/<ep>-timing.json, public/pipton-<ep>.wav
Needs voice/pipton-<ep>/vo.wav and series/pipton/<ep>-words.json (align.py output) and series/pipton/<ep>-sfx.json."""
import sys, json, re
from synth import *
from scipy.io import wavfile
ep = sys.argv[1]
R = '/root/reel-autopilot/'
words = json.load(open(f'{R}series/pipton/{ep}-words.json'))
nlines = len(json.load(open(f'{R}series/pipton/{ep}-lines.json')))
sr, vo = wavfile.read(f'{R}voice/pipton-{ep}/vo.wav'); vo = vo.astype(float); vo /= np.abs(vo).max()
if vo.ndim > 1: vo = vo.mean(1)
vdur = len(vo) / sr
starts = [None] * nlines
for w in words:
    if starts[w['line']] is None: starts[w['line']] = round(w['s'], 2)
for i in range(nlines):
    if starts[i] is None: starts[i] = starts[i - 1] + 1
dur = round(vdur + 2.6, 2)
caps = [[re.sub(r"[^A-Za-z0-9'$,]", '', w['w']).strip(',').upper(), round(w['s'], 2)] for w in words]
json.dump({'lines': starts, 'words': caps, 'dur': dur}, open(f'{R}series/pipton/{ep}-timing.json', 'w'))
m = Mix(dur)
tt = t(dur)
import os
bgm_path = f'{R}series/pipton/{ep}-bgm.wav' if os.path.exists(f'{R}series/pipton/{ep}-bgm.wav') else f'{R}series/pipton/bgm.wav'
if os.path.exists(bgm_path):  # Neel's own music track, looped with a 2 s crossfade
    bsr, b = wavfile.read(bgm_path); b = b.astype(float); b /= np.abs(b).max()
    if b.ndim == 1: b = np.stack([b, b], 1)
    b = np.stack([np.interp(np.arange(int(len(b) * SR / bsr)) * bsr / SR, np.arange(len(b)), b[:, c]) for c in (0, 1)], 1)
    xf = int(2 * SR); ramp = np.linspace(0, 1, xf)[:, None]; out = b.copy()
    while len(out) < m.n:
        out = np.concatenate([out[:-xf], out[-xf:] * (1 - ramp) + b[:xf] * ramp, b[xf:]])
    out = out[:m.n] * np.minimum(1, tt / 1.0)[:, None] * np.minimum(1, (dur - tt) / 2.0)[:, None] * 0.42
    m.L += out[:, 0]; m.R += out[:, 1]
else:
    # dark bed: low pad (A minor), slow pulse, swelling at the end
    for k, f0 in enumerate([130.81, 164.81, 196.0]):
        m.place(filt(note(f0, dur, 0.004), 'lowpass', 500) * np.minimum(1, tt / 2) * np.minimum(1, (dur - tt) / 1.5), 0, 0.16)
    for i in range(int(dur / 0.5)):
        m.place(pop(700, 1100, 0.08), 0.5 + i * 0.5, 0.08)
for s0 in starts[1:]:
    m.place(whoosh(0.35), max(0, s0 - 0.2), 0.12)
for name, at, g in json.load(open(f'{R}series/pipton/{ep}-sfx.json')):
    i = int(name.split('@')[1]) if '@' in name else None
    a = (starts[i] if i is not None else 0) + at
    kind = name.split('@')[0]
    snd = {'impact': impact(), 'thud': thud(), 'riser': riser(1.2), 'pop': pop(500, 1400, 0.4), 'tick': tick(True), 'whoosh': whoosh(0.6),
           'crack': filt(rng.standard_normal(int(SR * 0.9)), 'bandpass', [300, 4000]) * np.exp(-t(0.9) * 5),
           'splash': filt(rng.standard_normal(int(SR * 1.2)), 'lowpass', 2500) * np.exp(-t(1.2) * 3),
           'tap': np.sin(2 * np.pi * 1800 * t(0.06)) * np.exp(-t(0.06) * 70),
           'shimmer': sum(np.sin(2 * np.pi * f * t(1.5)) for f in (1318, 1760, 2093)) / 3 * np.exp(-t(1.5) * 2)}[kind]
    m.place(snd, a, g)
v = np.interp(np.arange(int(vdur * SR)) * sr / SR, np.arange(len(vo)), vo)
voice = np.zeros(m.n); voice[:len(v)] = v[:m.n] * 0.95
env = np.convolve((np.abs(voice) > 0.03).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
duck = 1 - 0.55 * np.clip(env * 3, 0, 1)
m.L = m.L * duck + voice; m.R = m.R * duck + voice
m.write(f'{R}public/pipton-{ep}.wav', fade=1.2)
print('ok', dur, starts[:5])
