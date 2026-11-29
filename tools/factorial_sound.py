#!/usr/bin/env python3
"""Sound for src/reels/Factorial.jsx from its simulated events (node exports them; see the reel's SIM).
Countdown ticks, a driving pulse once the balls drop, a rising pluck per hit (left ball panned left, right ball right),
a heavier thud the bigger the damage, a shatter when a floor breaks, and a win hit.
python3 tools/factorial_sound.py events.json out.wav"""
import sys, json, math
from synth import *

ev = json.load(open(sys.argv[1]))
m = Mix(ev['seconds'])
drop = ev['drop']
for k in range(3):
    m.place(tick(k == 2), drop - 3 + k, 0.6)
m.place(whoosh(0.5), drop - 0.3, 0.5)
end = max(s['done'] for s in ev['sides'])
beat = 60 / 128
i = 0
while drop + i * beat < end + 0.3:
    at = drop + i * beat
    m.place(kick(), at, 0.55)
    m.place(hat(), at + beat / 2, 0.25)
    i += 1

def pluck(hz, sec=0.35):
    tt = t(sec)
    return (np.sin(2 * np.pi * hz * tt) + 0.3 * np.sin(4 * np.pi * hz * tt)) * np.exp(-tt * 12)

scale = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26]
for si, s in enumerate(ev['sides']):
    pan = -0.55 if si == 0 else 0.55
    base = 392.0 if si == 0 else 329.63
    hits = [e for e in s['events'] if e['type'] == 'hit']
    for k, e in enumerate(hits):
        m.place(pluck(base * 2 ** (scale[min(k, 11)] / 12)), e['t'], 0.4, pan=pan)
        m.place(thud(), e['t'], min(0.9, 0.2 + 0.1 * math.log10(e['dmg'] + 1)), pan=pan * 0.6)
    for e in s['events']:
        if e['type'] == 'break':
            crash = filt(rng.standard_normal(int(SR * 0.5)), 'highpass', 2500) * np.exp(-t(0.5) * 9)
            m.place(crash, e['t'], 0.45, pan=pan)
            m.place(pop(300, 900, 0.3), e['t'], 0.4, pan=pan)
    m.place(impact(), s['done'], 0.8 if s['done'] == min(x['done'] for x in ev['sides']) else 0.4, pan=pan * 0.5)
m.place(riser(1.0), end + 0.2, 0.3)
m.place(impact(), end + 1.2, 0.6)
m.write(sys.argv[2], fade=0.8)
print('wrote', sys.argv[2])
