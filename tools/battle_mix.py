#!/usr/bin/env python3
"""Sound for the colour battle: no music; a beep each time a ball crashes into a block (rate-limited), a chime on stars,
a pop when bonus balls vanish, a riser into the final 10 seconds and a hit on the result.
python3 tools/battle_mix.py events.json public/battle.wav [seconds=45] [endcard=4]"""
import sys, json, numpy as np
sys.path.insert(0, 'tools')
from synth import Mix, SR, kick, clap, hat, tick, pop, riser, impact, note, filt

ev = json.load(open(sys.argv[1])); out = sys.argv[2]
secs = float(sys.argv[3]) if len(sys.argv) > 3 else 45; endc = float(sys.argv[4]) if len(sys.argv) > 4 else 4
dur = secs + endc; m = Mix(dur)
def beep(hz, sec=0.07):
    n = int(SR * sec); x = np.arange(n) / SR
    return (np.sign(np.sin(2 * np.pi * hz * x)) * 0.5 + np.sin(2 * np.pi * hz * x) * 0.5) * np.exp(-x * 38)
last = -1.0
for f, kind, team, n in ev:
    at = f / 30
    if kind == 'flip' and at - last > 0.045:
        # a beep each time a ball crashes into a block: Messi high, Ronaldo low, small random wobble
        hz = (880 if team == 0 else 587) * (1 + ((f * 37) % 7 - 3) * 0.01)
        m.place(beep(hz), at, 0.22, pan=-0.3 if team == 0 else 0.3); last = at
    elif kind == 'star':
        for k, hz in enumerate([784, 988, 1175, 1568]): m.place(note(hz, 0.18), at + k * 0.06, 0.12)
    elif kind == 'pop':
        m.place(pop(500, 900, 0.3), at, 0.25)
m.place(riser(2.0), secs - 12, 0.3)
m.place(impact(), secs, 0.6)
for k, hz in enumerate([523, 659, 784, 1047]): m.place(note(hz, 0.5), secs + 0.05 + k * 0.08, 0.14)
m.write(out)
print('wrote', out, dur)
