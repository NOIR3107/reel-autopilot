#!/usr/bin/env python3
"""Audio for src/reels/HallmarkReel.jsx: the voice over a soft, bright launch-film bed (warm chords, light beat),
a whoosh on each new line, ticks for the counters and pops for taps and checks.
python3 tools/hallmark_mix.py voice.wav series/hallmark/timing.json public/hallmark.wav"""
import json, sys
import soundfile as sf
from synth import *

T = json.load(open(sys.argv[2])); L = T['lines']; DUR = T['dur']
m = Mix(DUR)
vo, sr = sf.read(sys.argv[1]); vo = vo.mean(1) if vo.ndim > 1 else vo
if sr != SR:  # the voice is 24 kHz; placing it raw in the 48 kHz mix played it at double speed (Dec 12 2026)
    from math import gcd
    from scipy.signal import resample_poly
    g = gcd(SR, sr); vo = resample_poly(vo, SR // g, sr // g)
# upbeat tech bed, 120 BPM: four-on-the-floor kick, offbeat open hats, claps on 2 and 4, a driving saw bass on
# eighths, a bright pluck arpeggio and a wide supersaw chord stab each bar. It starts on the line after the WAITs.
BPM = 120; beat = 60 / BPM; bar = beat * 4
CH = [(220.0, 277.18, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]  # A F C G
bed = Mix(DUR)
start = L[3]
for k in range(int((DUR - start) / bar) + 1):
    t0, ch = start + k * bar, CH[k % 4]
    if t0 > DUR - 1: break
    for b_ in range(4):
        bed.place(kick(), t0 + b_ * beat, 0.5)
        bed.place(hat(True), t0 + b_ * beat + beat / 2, 0.16)
        if b_ % 2: bed.place(clap(), t0 + b_ * beat, 0.28)
    for e in range(8):
        bass = filt(note(ch[0] / 2, beat / 2 * 0.9, 0.004), 'low', 600) * np.exp(-t(beat / 2 * 0.9) * 5)
        bed.place(bass, t0 + e * beat / 2, 0.22)
        pl = note(ch[(e * 2) % 3] * 4, 0.18, 0.003) * np.exp(-t(0.18) * 16)
        bed.place(filt(pl, 'low', 5000), t0 + e * beat / 2, 0.06)
    stab = sum(note(h * 2, beat * 1.5, 0.012) for h in ch) / 3 * np.exp(-t(beat * 1.5) * 2.2)
    bed.place(filt(stab, 'low', 3500), t0, 0.12)
bed.place(riser(L[3]), 0, 0.1)
# duck the music under the voice so every word stays clear
env = np.zeros(bed.n); n = min(bed.n, len(vo)); env[:n] = np.abs(vo[:n])  # vo is already at SR here
w = int(SR * 0.15); env = np.convolve(env, np.ones(w) / w, 'same'); env = np.clip(env / (np.percentile(env[env > 0], 90) + 1e-9), 0, 1)
m.L += bed.L * (1 - 0.45 * env); m.R += bed.R * (1 - 0.45 * env)
for s in L[4:]: m.place(whoosh(0.5), max(0, s - 0.25), 0.18)
for s in L[:3]: m.place(impact(), s, 0.5)  # the three WAIT! slams
for k in range(12): m.place(tick(False), L[5] + 1.2 + k * 0.12, 0.05)  # star counter
for k in range(16): m.place(tick(False), L[12] + 0.3 + k * 0.2, 0.05)
for i in range(8): m.place(pop(900 + i * 60, 1600 + i * 80, 0.2), L[10] + 1.0 + i * 0.42, 0.14)  # checks
for at in (L[8] + 3.1, L[8] + 4.4, L[13] + 2.95): m.place(pop(500, 900, 0.2), at, 0.22)  # taps
m.place(vo, 0.0, 1.0)
m.write(sys.argv[3])
print('wrote', sys.argv[3], f'{DUR:.1f}s')
