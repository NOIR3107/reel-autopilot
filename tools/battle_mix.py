#!/usr/bin/env python3
"""Sound for the colour battle: an upbeat loop, a soft tick for flips (rate-limited), a chime on stars,
a pop when bonus balls vanish, a riser into the final 10 seconds and a hit on the result.
python3 tools/battle_mix.py events.json public/battle.wav [seconds=45] [endcard=4]"""
import sys, json, numpy as np
sys.path.insert(0, 'tools')
from synth import Mix, SR, kick, clap, hat, tick, pop, riser, impact, note, filt

ev = json.load(open(sys.argv[1])); out = sys.argv[2]
secs = float(sys.argv[3]) if len(sys.argv) > 3 else 45; endc = float(sys.argv[4]) if len(sys.argv) > 4 else 4
dur = secs + endc; m = Mix(dur)
bpm = 128; beat = 60 / bpm
chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
for i in range(int(secs / beat)):
    at = i * beat
    m.place(kick(), at, 0.35 if i % 4 in (0, 2) else 0.0)
    m.place(hat(), at + beat / 2, 0.12)
    if i % 4 == 2: m.place(clap(), at, 0.18)
    if i % 2 == 0:
        for f in chords[(i // 8) % 4]: m.place(filt(note(f, beat * 0.9), 'lowpass', 2400), at, 0.05)
last = -1.0
for f, kind, team, n in ev:
    at = f / 30
    if kind == 'flip' and at - last > 0.07:
        m.place(tick(team != 1), at, 0.06); last = at
    elif kind == 'star':
        for k, hz in enumerate([784, 988, 1175, 1568]): m.place(note(hz, 0.18), at + k * 0.06, 0.12)
    elif kind == 'pop':
        m.place(pop(500, 900, 0.3), at, 0.25)
m.place(riser(2.0), secs - 12, 0.3)
m.place(impact(), secs, 0.6)
for k, hz in enumerate([523, 659, 784, 1047]): m.place(note(hz, 0.5), secs + 0.05 + k * 0.08, 0.14)
m.write(out)
print('wrote', out, dur)
