#!/usr/bin/env python3
"""Sound for src/reels/Factorial.jsx from its simulated events (node exports them from factorialSim.mjs).
Countdown ticks, a steady pulse once the balls drop, a click per bounce (thinned so thousands of balls become a rattle,
louder the more balls there are), a shatter per broken floor, a rising "multiply" chime, and a win hit.
python3 tools/factorial_sound.py events.json out.wav"""
import sys, json
from synth import *

ev = json.load(open(sys.argv[1]))
m = Mix(ev['seconds'])
drop, end = ev['drop'], ev['end']
for k in range(3):
    m.place(tick(k == 2), drop - 3 + k, 0.6)
m.place(whoosh(0.5), drop - 0.3, 0.5)
beat = 60 / 120
i = 0
while drop + i * beat < end + 0.5:
    m.place(kick(), drop + i * beat, 0.5)
    m.place(hat(), drop + i * beat + beat / 2, 0.2)
    i += 1

def click(hz):
    tt = t(0.05)
    return np.sin(2 * np.pi * hz * tt) * np.exp(-tt * 90)

for si, side in enumerate(ev['sides']):
    pan = -0.6 if si == 0 else 0.6
    hz = 1800 if si == 0 else 1400
    last = -1
    for e in side['events']:
        if e['type'] == 'hit' and e['t'] - last >= 0.03:  # thin dense bounces into a rattle
            m.place(click(hz * (0.9 + 0.2 * ((e['t'] * 37) % 1))), e['t'], 0.16, pan=pan)
            last = e['t']
        elif e['type'] == 'break':
            crash = filt(rng.standard_normal(int(SR * 0.6)), 'highpass', 2200) * np.exp(-t(0.6) * 8)
            m.place(crash, e['t'], 0.5, pan=pan)
            m.place(thud(), e['t'], 0.7, pan=pan * 0.5)
        elif e['type'] == 'multiply':
            for k, st in enumerate([0, 4, 7, 12]):
                m.place(note(523.25 * 2 ** (st / 12) * (1 if si == 0 else 0.84), 0.25, 0.0), e['t'] + k * 0.05, 0.12, pan=pan)
        elif e['type'] == 'win':
            m.place(impact(), e['t'], 0.9)
m.place(riser(1.0), end + 0.1, 0.3)
m.place(impact(), end + 1.1, 0.6)
m.write(sys.argv[2], fade=0.8)
print('wrote', sys.argv[2])
