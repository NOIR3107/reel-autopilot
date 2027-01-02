#!/usr/bin/env python3
"""Owlicopter (src/reels/Owl.jsx). python3 tools/owl_make.py <voice picks folder> <props.json> <sound.wav>"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src, props, wav = map(os.path.abspath, sys.argv[1:4])
from battle_kit import *
r = Reel(src, ['If an *owl ate | a *helicopter, | could it *spin | its head *all | the *way *around?', "Owls *can't move | their *eyes. | So they turn | their *whole *head | instead.", 'It goes | *270~4 | *degrees. | Then it *stops.', 'But after one | *helicopter...', '*Owlicopter!', 'What should it | *eat *next? | *Follow, | and *comment!'], [.3, .3, .55, .75, 1., 0], y=250, size=104, tail=1.); T, at, wd, end = r.T, r.at, r.wd, r.dur; r3 = lambda x: round(float(x), 3)
W = dict(spin=r3(wd(0, 'could') - .1), all=r3(wd(0, 'all')), eyes=r3(wd(1, 'eyes')), turn=r3(wd(1, 'turn')), stop=r3(wd(2, 'stops')), eat=r3(wd(5, 'eat'))); BITE, LIFT, RUM, FACT, DEG, SKY = .4, T[4] - .5, T[3] - .1, T[1] - .1, T[2] - .06, T[5] - .1
json.dump(dict(T=T, W=W, dur=end, caps=[c for c in r.caps if c['w'][0]['w'] != 'Owlicopter!'], audio='owl-sound.wav'), open(props, 'w'), indent=1)
rg = np.random.default_rng(3)
def chop(d, g, r0=11., r1=None, low=180): # rotor: one soft thump of air per blade
    n = int(d * SR); rate = np.linspace(r0, r1 or r0, n); ph = np.cumsum(rate) / SR; u = ph % 1; env = np.exp(-u * 7) + .12; nz = np.convolve(rg.standard_normal(n), np.ones(SR // (low * 8)) / (SR // (low * 8)), 'same'); nz /= np.abs(nz).max(); y = (nz * .8 + .6 * np.sin(2 * np.pi * np.cumsum(np.full(n, 62.)) / SR)) * env; f = min(n // 4, int(.08 * SR)); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y * g
def hoot(g, n=2, f=390): # "hoo-hoo"
    out = []
    for i in range(n): d = .2 if i < n - 1 else .42; t = np.arange(int(d * SR)) / SR; e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** .6; p = 2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(np.pi * t / d))) / SR; out += [(np.sin(p) + .22 * np.sin(2 * p) + .05 * rg.standard_normal(len(t))) * e * g, np.zeros(int(.07 * SR))]
    return np.concatenate(out)
def muffle(y, k=60): return np.convolve(y, np.ones(k) / k, 'same')
for s, y in [(0, chop(.5, .5)), (0, whoosh(.35, .9)), (BITE, thud(2.)), (BITE, X('sub', 1.)), (BITE, M('wood_chop-1', 1., .4)), (BITE + .04, M('eat-1', .9, .5, .8)), (BITE + .1, chop(W['spin'] - BITE - .1, .28, 15, 9)), (BITE + .4, M('eat-2', .5, .4, .9)), (W['spin'] - .02, M('squish-1', .7, .4)), (W['spin'] + .05, boing(.45)), (W['spin'] + .2, muffle(chop(FACT - W['spin'] - .2, .35, 8))), (W['spin'] + .4, pop(.5)), (W['all'] - .15, whoosh(.5, .9)), (W['all'] + .1, whoosh(.5, .7)), (FACT + .12, pop(.6)), (W['eyes'] - .1, pop(.6)), (W['eyes'] + .1, M('twig_snap-1', .5, .3)), (W['turn'] - .2, whoosh(.45, .8)), (W['turn'] + .6, whoosh(.5, .9)), (DEG - .35, whoosh(.35, .6)),
    (W['stop'], thud(1.7)), (W['stop'], M('twig_snap-1', .9, .4)), (W['stop'] + .04, spark(.3)), (W['stop'] + .12, boing(.4)), (RUM - .25, whoosh(.3, .7)), (RUM, muffle(chop(LIFT - RUM, .9, 5, 15), 30)), (RUM + .15, M('eat-3', .5, .5, .7)), (LIFT - .4, whoosh(.42, 1.1)), (LIFT, thud(2.2)), (LIFT, X('popper', .9)), (LIFT, chop(.55, .5, 15)), (LIFT + .45, chop(1.1, .1, 15)), (T[4] + 1.0, chop(end - T[4] - 1.0, .4, 15)), (T[4] + 1.0, X('cymbal', .5, 1.2)), (T[4] + 1.0, hoot(.35, 3, 470)), (T[4] + .95, cheer(1.3, .45)), (SKY, whoosh(.5, .8)), (end - .95, hoot(.3, 2, 430))]: at(s, y)
k = np.arange(DEG + .12, W['stop'], .085)
for i, q in enumerate(k): at(q, ding(440 * 2 ** (i / len(k)), .1)); at(q, pop(.16)) # the dial ticks up
for i in range(4): at(W['eat'] - .1 + i * .13, pop(.6)); at(W['eat'] - .1 + i * .13, ding(523 * 2 ** (i / 6), .14))
r.mix(wav, [(0, .5), (FACT, .5), (FACT + .2, .75), (DEG, .8), (W['stop'] - .05, .8), (W['stop'], .15), (RUM, .15), (LIFT, .15), (T[4] + .9, .15), (T[4] + 1., 1.25), (SKY, 1.), (end - .3, 1.), (end, .6)], [BITE, W['stop'], LIFT]); print(W, end)
