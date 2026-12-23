#!/usr/bin/env python3
"""Sound for src/reels/Swarm.jsx: a light beat, a pop for every catch (pitched by team), a rising alarm while
the arena closes, and a fanfare for the winner. python3 tools/swarm_sound.py queue/<date>.json public/swarm-sound.wav"""
import json, sys
from synth import *

p = json.load(open(sys.argv[1]))['props']
HOLD, OUTRO = 30, 105  # same as Swarm.jsx
f = lambda fr: fr / 30
DUR = (p['end'] + HOLD + OUTRO) / 30
m = Mix(DUR)
beat = 60 / 112
for k in range(int(f(p['end']) / beat)):  # original loop, picks up when the zone starts closing at 12 s
    at = k * beat; v = 0.42 if at > 8 else 0.25
    m.place(kick(), at, v); m.place(hat(), at + beat / 2, v * 0.4)
    if k % 2: m.place(clap(), at, v * 0.6)
hit = f(p['events'][0][0]) if p['events'] else .7
m.place(riser(max(.3, hit)), 0, 0.5)  # the opening: a rise into the first hit
m.place(kick(), hit, 1.0); m.place(kick(), hit + .03, .8); m.place(clap(), hit, 0.7)
_b = t(.9); m.place(np.sin(2 * np.pi * (70 * _b - 22 * _b ** 2)) * np.exp(-_b * 5), hit, 0.75)
last = -9
for fr, team in p['events']:  # at most one pop every 2 frames so a big clash stays crisp
    if fr - last < 2: continue
    last = fr
    base = (600, 800, 1000)[team]
    m.place(pop(base, base * 2, 0.3), f(fr), 0.28, pan=(team - 1) * 0.5)
m.place(riser(24), 8, 0.18)  # the arena closing from 8 s to 32 s
end = f(p['end'] + HOLD)
for i, hz in enumerate((523.25, 659.25, 783.99, 1046.5)):
    m.place(note(hz, 0.18, 0.004) * np.exp(-t(0.18) * 6), end + i * 0.11, 0.24)
m.place(sum(note(h, 2.2, 0.004) for h in (523.25, 659.25, 783.99)) / 3 * np.exp(-t(2.2) * 1.4), end + 0.45, 0.35)
m.write(sys.argv[2])
print(f'wrote {sys.argv[2]}: {DUR:.1f}s, {len(p["events"])} catches')
