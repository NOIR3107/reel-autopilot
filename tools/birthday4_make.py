#!/usr/bin/env python3
"""Birthday race 4 (src/reels/Birthday4.jsx). python3 tools/birthday4_make.py <voice picks folder> <props.json> <sound.wav>"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src, props, wav = map(os.path.abspath, sys.argv[1:4])
from battle_kit import *
votes = json.load(open(f'{R}/data/birthday-counts.json'))['counts']; top, win, zeros, tied = 1, 19, [9, 2, 17, 25, 10, 27, 22], [6, 7, 13, 14, 23]
assert sorted(zeros) == [int(k) for k, v in votes.items() if not v] and tied == [int(k) for k, v in votes.items() if v == 3] and votes[str(top)] == max(votes.values()) == 4  # what the voice says
r = Reel(src, ['*Seven cars | just got | *FLATTENED!', '*Nobody voted | for them. | *Nobody!', 'This time, | only *followers\' | votes *counted!', '*Five cars *tied | with *three votes!', 'But car *1~1 | got *FOUR! | *One gets the | *rocket!', 'Uh oh. | It\'s *coming *back!', '*One *smashes it! | But he | *can\'t *stop!', '*19~1 | sneaks past... | and *WINS *it!', '*Nobody saw | that *coming!',
             'So *follow *first, | then comment | your *birthday! | Or you\'ll end up like...'], [.14, .14, .14, .16, .22, .45, .18, .5, .22, 0], y=1440, size=96); T, at, wd = r.T, r.at, r.wd
[c.update(size=112, y=1590) for c in r.caps[:3]]
hits = [round(.22 + .27 * i, 3) for i in range(7)]; W = dict(hits=hits, rocket=round(wd(4, 'rocket') - .1, 3), smash=round(wd(6, 'smashes') + .12, 3), off=round(r.at_[6][5] - .05, 3), wins=round(wd(7, 'wins') + .05, 3), follow=round(T[9] + .12, 3), bump=round(wd(9, 'comment') + .05, 3), pop=round(r.dur - 1.0, 3))
json.dump(dict(T=T, W=W, dur=r.dur, caps=r.caps, audio='birthday4-sound.wav', votes=votes, top=top, win=win, zeros=zeros, tied=tied), open(props, 'w'), indent=1); end = r.dur
e = drive(end, .13); r.fx[:len(e)] += e[:r.n]
rumble = lambda d, g: np.convolve(np.random.default_rng(3).standard_normal(int(d * SR)), np.ones(220) / 220, 'same') * g * (1 + .5 * np.sin(np.arange(int(d * SR)) / SR * 2 * np.pi * 13))
at(0, rumble(hits[-1] + .8, 2.6) * np.linspace(1, .5, int((hits[-1] + .8) * SR))); at(T[5] - .1, rumble(W['smash'] - T[5] + .1, 2.6) * np.linspace(.2, 1, int((W['smash'] - T[5] + .1) * SR))); at(end - .8, rumble(.8, 2.2) * np.linspace(0, 1, int(.8 * SR)))
for i, h in enumerate(hits): at(h, thud(1.7 if i == 0 else 1.2)); at(h, M('squish-1' if i % 2 else 'squish-2', .8, None, 1 + .05 * i)); at(h, X('crumple', .55)); at(h, M('ground_slam-1', .9 if i == 0 else .45)); at(h + .02, X('squeak', .22))
for s, y in [(T[5] - .2, whoosh(.5, .6)), (T[5] + .1, X('horn', .6)), (T[1], X('fail', .3)), (T[2] - .25, whoosh(.5, .7)), (T[2] + .2, cheer(1.8, .2)), (T[3] - .15, whoosh(.35, .6)), (T[4] - .15, whoosh(.4, .7)), (W['rocket'], X('crash', .7)), (W['rocket'], thud(1.6)), (W['rocket'], X('sub', .9)), (W['rocket'], whoosh(1., 1.2)), (W['rocket'] + .05, X('rev4', .9)), (W['rocket'] + .2, cheer(1.6, .3)),
             (W['smash'] - .7, whoosh(.72, 1.4)), (W['smash'], X('crash', 1.1)), (W['smash'], thud(2.3)), (W['smash'], X('sub', 1.3)), (W['smash'], M('ground_slam-2', 1.2)), (W['smash'] + .05, X('glass', .5)), (W['smash'] + .08, X('clang', .8)), (W['smash'] + .4, X('clang', .3)), (W['off'], X('skid3', .7, 1.2)), (W['off'] + .1, X('fall', .5, 1.4)), (W['off'] + .1, X('yelp', .5)), (T[7] - .1, whoosh(.5, .6)), (T[7] + .1, X('rev3', .7)), (W['wins'], X('cymbal', .5, 1.4)), (W['wins'], cheer(2.8, .45)), (W['wins'] + .1, X('popper', .6)),
             (W['follow'] + .42, pop(.9)), (W['follow'] + .44, ding(1318, .25)), (W['follow'] + .52, ding(1760, .22)), (W['pop'], boing(.6)), (W['pop'], pop(.9)), (end - .5, X('horn', .35))]: at(s, y)
for i in range(7): at(T[1] - .05 + i * .1, pop(.4))
for i in range(24): at(T[2] + .3 + i * .045, pop(.14))
for i in range(5): at(T[3] + .1 + i * .09, ding(659 * 2 ** (i / 6), .13))
for i in range(4): at(T[4] + .1 + i * .2, pop(.6)); at(T[4] + .1 + i * .2, ding(784 * 2 ** (i / 6), .14))
for i in range(8): at(W['bump'] + i * .2, pop(.4))
r.fx *= np.interp(r.tt, [0, hits[-1], hits[-1] + .5], [.9, .9, .78])
r.mix(wav, [(0, .6), (T[1], .5), (T[2] - .3, .5), (T[2], 1.1), (T[4] - .1, 1.1), (T[4], 1.2), (T[5] - .1, 1.1), (T[5], .25), (W['smash'] - .05, .1), (W['smash'] + .3, .15), (W['off'], .4), (T[7], .5), (W['wins'], 1.3), (end - .4, 1), (end, .5)], [hits[0], W['rocket'], W['smash'], W['off'] + .3, W['wins']]); print(W, end)
