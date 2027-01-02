#!/usr/bin/env python3
"""Wizard school race (src/reels/Wizards.jsx). python3 tools/wizards_make.py <voice picks folder> <props.json> <sound.wav>"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src, props, wav = map(os.path.abspath, sys.argv[1:4])
from battle_kit import *
r = Reel(src, ["Born in | *July, *August | or *September? | You're a | *toaster *now!", 'Your *birth *month | is your *wizard!', '*January to | *March, | *ice *wizard! | *April to | *June, | *plant *wizard! | *October to | *December, | *shadow *wizard!', 'Plant wizard | fires a | *spell! | It hits the | *teacher. | He’s a | *chicken now.'.replace('’', "'"), 'The chicken is | *angry! | Goodbye, | *shadow *wizard!', 'But wait. | The *toaster | is *ready.', '*Toast *everywhere! | The *toaster *wins!', '*Follow, | and comment | your *birth *month! | *Most *votes | casts the | *next *spell!'], [.15, .12, .2, .2, .6, .7, .5, 0], y=250, size=104, tail=.9)
T, at, wd, end = r.T, r.at, r.wd, r.dur; r3 = lambda x: round(float(x), 3)
W = dict(toaster=r3(wd(0, 'toaster')), plant=r3(wd(2, 'plant')), shadow=r3(wd(2, 'shadow')), fires=r3(wd(3, 'fires')), hits=r3(wd(3, 'hits')), chicken=r3(wd(3, 'chicken')), goodbye=r3(wd(4, 'goodbye')), kick=r3(wd(4, 'wizard') + .4), wins=r3(wd(6, 'wins')), follow=r3(wd(7, 'follow')), comment=r3(wd(7, 'comment')))
json.dump(dict(T=T, W=W, dur=end, caps=r.caps, audio='wizards-sound.wav'), open(props, 'w'), indent=1); rg = np.random.default_rng(6)
ZAP, TEACH, KICK, GLOW, FIRE, WIN, CTA = .3, W['hits'] + .28, W['kick'], T[5], T[6] - .3, W['wins'] - .1, T[7] - .1
def zap(g, d=.45): n = int(d * SR); t = np.arange(n) / SR; f = np.interp(t, [0, d], [1900, 260]) * (1 + .25 * np.sign(np.sin(2 * np.pi * 47 * t))); return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 7) * g
def chime(g, up=1): return sum(np.pad(ding(f, g), (int(i * .05 * SR), 0))[:int(.9 * SR)] if len(ding(f, g)) + int(i * .05 * SR) >= int(.9 * SR) else np.pad(ding(f, g), (int(i * .05 * SR), int(.9 * SR) - len(ding(f, g)) - int(i * .05 * SR))) for i, f in enumerate([1047, 1319, 1568, 2093][::up]))
def cluck(g, n=4): # short rising squawks
    out = []
    for i in range(n): d = .09 if i < n - 1 else .26; t = np.arange(int(d * SR)) / SR; f = np.interp(t, [0, d * .5, d], [620, 1050 if i < n - 1 else 1350, 700]); p = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(k * p) / k for k in range(1, 7)) + .25 * rg.standard_normal(len(t)); out += [np.tanh(y) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5 * g, np.zeros(int(.05 * SR))]
    return np.concatenate(out)
def hum(g, d): n = int(d * SR); t = np.arange(n) / SR; f = np.linspace(90, 340, n); return np.tanh(1.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.linspace(.15, 1, n) * g
for s, y in [(.12, zap(.7)), (ZAP, thud(2.)), (ZAP, X('sub', 1.)), (ZAP + .02, M('ground_slam-1', .8, .5)), (ZAP + .1, chime(.25)), (ZAP + .5, boing(.3)), (W['toaster'] - .15, whoosh(.3, .7)), (ZAP + 1.9, ding(1568, .3)), (T[1] - .15, whoosh(.4, .8)), (T[1], chime(.2)), (T[2] - .1, whoosh(.35, .7)), (W['plant'] - .35, whoosh(.35, .7)), (W['shadow'] - .5, whoosh(.3, .45)), (T[3] - .08, whoosh(.35, .5)),
    (TEACH - .1, zap(.6)), (TEACH, thud(1.7)), (TEACH + .03, chime(.25)), (TEACH + .05, M('ground_slam-1', .5, .4)), (W['chicken'] + .5, cluck(.4)), (T[4] - .1, M('roar-1', .6, .5, 1.2)), (T[4] + .3, cluck(.3, 6)), (KICK - .28, whoosh(.3, .9)), (KICK, thud(2.3)), (KICK, X('sub', .9)), (KICK, M('wood_chop-1', 1., .4)), (KICK + .1, whoosh(.9, .8)), (GLOW, hum(.35, FIRE - GLOW)), (GLOW + .5, ding(1568, .5)),
    (FIRE, thud(2.6)), (FIRE, X('sub', 1.2)), (FIRE, X('popper', 1.)), (FIRE, whoosh(WIN - FIRE, 1.1)), (FIRE + .25, M('squish-1', .7, .3)), (FIRE + .36, M('squish-1', .7, .3, 1.15)), (WIN + .4, cheer(1.8, .5)), (WIN + .4, chime(.35)), (WIN + .35, X('cymbal', .5, 1.2)), (CTA, whoosh(.4, .7)), (W['follow'] - .08, thud(1.)), (W['comment'] - .08, pop(.7)), (end - 1.1, cheer(1.1, .4))]: at(s, y)
for q in np.arange(FIRE + .05, WIN, .07): at(q, pop(.35)) # toast after toast
for i in range(4): at(W['comment'] + .2 + i * .2, pop(.45))
r.mix(wav, [(0, .5), (ZAP, .9), (T[3], .95), (KICK, 1.), (GLOW - .1, .9), (GLOW, .12), (FIRE, .12), (FIRE + .05, 1.25), (CTA, .95), (end - .3, 1.05), (end, .5)], [ZAP, KICK, FIRE]); print(W, end)
