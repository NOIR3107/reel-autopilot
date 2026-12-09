#!/usr/bin/env python3
"""Sound for src/reels/Merge.jsx: a soft arpeggio bed, a tick for each ball out of the chute, a pop for each merge
(higher form = higher, fuller note), and a big chord at the final form. python3 tools/merge_sound.py sim.json out.wav"""
import json, sys
from synth import *

S = json.load(open(sys.argv[1]))
f = lambda fr: fr / 30
DUR = S['frames'] / 30
m = Mix(DUR)
CHORDS = [(261.63, 329.63, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]
step, end = 60 / 100 / 2, f(S['final']) if S['final'] >= 0 else DUR
for k in range(int(end / step)):
    ch = CHORDS[(k // 8) % 4]
    m.place(note(ch[k % 3] * 2, 0.3, 0.004) * np.exp(-t(0.3) * 9), k * step, 0.12)
    if k % 4 == 0: m.place(note(ch[0] / 2, 0.6, 0.01) * np.exp(-t(0.6) * 4), k * step, 0.16)
last = -9
for s in S['spawns']:
    if s - last >= 3: m.place(tick(False), f(s), 0.05); last = s
SCALE = [523.25, 587.33, 659.25, 698.46, 783.99, 880.0, 987.77, 1046.5, 1174.66]
for fr, tier in S['events']:
    hz = SCALE[min(tier, 8)]
    m.place(pop(hz * 0.8, hz * 1.6, 0.25 + tier * 0.03), f(fr), 0.16 + tier * 0.03)
    if tier >= 5: m.place(note(hz, 0.5, 0.005) * np.exp(-t(0.5) * 5), f(fr), 0.12 + tier * 0.02)
if S['final'] >= 0:
    at = f(S['final'])
    m.place(riser(2.5), max(0, at - 2.5), 0.2)
    m.place(sum(note(h, 3.0, 0.004) for h in (523.25, 659.25, 783.99, 1046.5)) / 4 * np.exp(-t(3.0) * 1.0), at, 0.45)
m.write(sys.argv[2])
print(f'wrote {sys.argv[2]}: {DUR:.1f}s, {len(S["events"])} merges')
