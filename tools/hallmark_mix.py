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
CH = [(261.63, 329.63, 392.0, 493.88), (220.0, 261.63, 329.63, 392.0), (174.61, 220.0, 261.63, 349.23), (196.0, 246.94, 293.66, 392.0)]
bar = 60 / 104 * 4
for k in range(int(DUR / bar) + 1):
    ch = CH[k % 4]
    if k * bar < L[3]: continue
    m.place(sum(note(h, bar, 0.08) for h in ch) / 4 * np.exp(-t(bar) * 0.9), k * bar, 0.16)  # pad
    for b in range(8):  # light pluck arpeggio
        m.place(note(ch[(b * 3) % 4] * 2, 0.25, 0.003) * np.exp(-t(0.25) * 10), k * bar + b * bar / 8, 0.05)
    if L[3] + 6.0 < k * bar < DUR - 2:
        for b in range(4): m.place(kick(), k * bar + b * bar / 4, 0.16)
for s in L[4:]: m.place(whoosh(0.5), max(0, s - 0.25), 0.18)
for s in L[:3]: m.place(impact(), s, 0.5)  # the three WAIT! slams
for k in range(12): m.place(tick(False), L[5] + 1.2 + k * 0.12, 0.05)  # star counter
for k in range(16): m.place(tick(False), L[12] + 0.3 + k * 0.2, 0.05)
for i in range(8): m.place(pop(900 + i * 60, 1600 + i * 80, 0.2), L[10] + 1.0 + i * 0.42, 0.14)  # checks
for at in (L[8] + 3.1, L[8] + 4.4, L[13] + 2.95): m.place(pop(500, 900, 0.2), at, 0.22)  # taps
m.place(vo, 0.0, 1.0)
m.write(sys.argv[3])
print('wrote', sys.argv[3], f'{DUR:.1f}s')
