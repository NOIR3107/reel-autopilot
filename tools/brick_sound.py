#!/usr/bin/env python3
"""Sound for src/reels/Brick.jsx: a click for broken bricks (thinned out when hundreds break at once), a thump on
paddle hits, a clink off the blocker, whooshes in and out, an impact for the smash, a chime for each power-up
and a finish chord. python3 tools/brick_sound.py sim.json out.wav"""
import json, sys
from synth import *

S = json.load(open(sys.argv[1]))
f = lambda fr: fr / 30
m = Mix(S['frames'] / 30)
NOTES = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]
per = {}
for fr, kind in S['events']:
    if kind == 0:
        n = per.get(fr, 0); per[fr] = n + 1
        if n < 2: m.place(pop(1400 + (fr * 37 % 600), 2200, 0.12), f(fr) + n * 0.012, 0.09)
    elif kind == 1: m.place(thud(), f(fr), 0.28)
    elif kind == 3: m.place(note(2093.0, 0.12, 0.002) * np.exp(-t(0.12) * 30), f(fr), 0.22)  # clink off the blocker
    elif kind in (4, 5): m.place(whoosh(0.6), f(fr), 0.35)
    elif kind == 6: m.place(impact(), f(fr), 0.6)
    else:
        hz = NOTES[fr % len(NOTES)]
        m.place(note(hz, 0.35, 0.004) * np.exp(-t(0.35) * 7), f(fr), 0.2)
        m.place(note(hz * 1.5, 0.35, 0.004) * np.exp(-t(0.35) * 7), f(fr) + 0.06, 0.15)
if S['end'] >= 0:
    m.place(sum(note(h, 2.4, 0.004) for h in (523.25, 659.25, 783.99, 1046.5)) / 4 * np.exp(-t(2.4) * 1.3), f(S['end']), 0.42)
m.write(sys.argv[2])
print(f"wrote {sys.argv[2]}: {S['frames'] / 30:.1f}s")
