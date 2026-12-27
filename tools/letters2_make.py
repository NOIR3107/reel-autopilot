#!/usr/bin/env python3
"""Letter race 2 (src/reels/Letters2.jsx). python3 tools/letters2_make.py <voice picks folder> <props.json> <sound.wav>"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src, props, wav = map(os.path.abspath, sys.argv[1:4])
from battle_kit import *
D = json.load(open(f'{R}/data/letter-counts.json')); votes = D['counts']; top, eaten, nxt = 'A', 'UXQW', 'MPY'; up = sorted(votes, key=lambda l: votes[l])
assert set(up[:4]) == set(eaten) and votes[up[3]] < votes[up[4]] and set(up[4:7]) == set(nxt) and {votes[l] for l in nxt} == {6} and votes[up[7]] > 6 and votes[top] == max(votes.values()) == 49 and D['votes'] == sum(votes.values()) == 430  # what the voice says
r = Reel(src, ['*Four letters | just got | *EATEN!', 'They had the | *fewest *votes!', '*430~4 of you | *voted!', 'Now it wants | *M, *P and *Y. | *Six *votes each!', 'But *A got | *49!~2 | So A goes | *GIANT!', 'And A | *turns *around...', 'Right in the | *TEETH!', 'It *spat them | *all *out!', 'Uh oh. | Now it\'s | *ANGRY.', 'Next race, only | *followers\' | votes *count!',
             'So *follow *first, | then comment | your *letter! | Or you\'ll end up like...'], [.12, .3, .2, .16, .6, .62, .45, .55, .5, .2, 0], y=1440, size=98); T, at, wd = r.T, r.at, r.wd
[c.update(y=1500, size=112) for c in r.caps[:3]]; [c.update(y=1640) for c in r.caps[3:5]]
[c.update(y=1690) for c in r.caps if T[6] - .1 < c['t'] < T[6] + .1]
W = dict(hits=[.22, .66, 1.1, 1.54], giant=round(wd(4, 'giant') + .36, 3), hit=round(T[6] - .14, 3), spat=round(wd(7, 'spat') + .27, 3), follow=round(T[10] + .12, 3), bump=round(wd(10, 'comment') + .05, 3)); H = W['hits']; end = r.dur
json.dump(dict(T=T, W=W, dur=end, caps=r.caps, audio='letters2-sound.wav', votes=votes, eaten=[*eaten], next=[*nxt], top=top), open(props, 'w'), indent=1)
e = drive(end, .13); r.fx[:len(e)] += e[:r.n]
for i, h in enumerate(H): at(h - .22, whoosh(.2, .5)); at(h - .16, M('squish-1' if i % 2 else 'squish-2', .5, None, 1.3)); at(h, thud(1.8 if i == 0 else 1.3)); at(h, M('wood_chop-1', .9, .4)); at(h + .02, M(f'eat-{i % 3 + 1}', .7, .4)); at(h + .03, X('crumple', .6)); at(h, X('sub', .9 if i == 0 else .4))
for i in range(5): at(H[3] + .55 + i * .45, thud(.6)); at(H[3] + .55 + i * .45, boing(.09))
for i in range(4): at(T[1] + .1 + i * .28, pop(.5))
for i in range(22): at(T[2] + .2 + i * .05, pop(.14)); at(T[2] + .2 + i * .05, ding(523 * 2 ** (i / 22), .05))
s = T[3] + .85
while s < T[4] - .15: at(s - .16, whoosh(.2, .5)); at(s, M('wood_chop-1', .5, .25)); at(s, M('twig_snap-1', .35)); s += .52
for i in range(3): at(T[3] + .5 + i * .16, pop(.5))
for i in range(12): at(T[4] + .1 + i * (W['giant'] - .45 - T[4]) / 12, ding(523 * 2 ** (i / 12), .11))
for s, y in [(T[2] - .3, whoosh(.5, .7)), (T[2] + .3, cheer(1.8, .22)), (T[3] - .3, whoosh(.5, .7)), (T[3] + .1, M('roar-1', 1., 2.)), (T[4] - .2, whoosh(.5, .7)), (W['giant'] - .2, whoosh(.2, .4)), (W['giant'], thud(2.)), (W['giant'], X('sub', 1.1)), (W['giant'], boing(.7)), (W['giant'], X('cymbal', .5, 1.4)), (W['giant'] + .15, cheer(1.8, .4)), (W['giant'] + .1, X('rev4', .7)),
             (T[5], X('skid3', .7, 1.)), (T[5] + .6, X('rev3', .8)), (W['hit'] - .62, X('rev4', 1.)), (W['hit'] - .6, whoosh(.62, 1.5)), (W['hit'], X('crash', 1.2)), (W['hit'], thud(2.4)), (W['hit'], X('sub', 1.4)), (W['hit'], M('ground_slam-2', 1.3)), (W['hit'] + .03, X('glass', .9)), (W['hit'] + .06, M('twig_snap-1', 1.)), (W['hit'] + .5, X('clang', .3)), (W['hit'] + .55, M('roar-4', .6, 1.2, .8)), (W['hit'] + .9, cheer(1.6, .4)),
             (W['spat'] - .3, M('zombie-2', .5, .4, .8)), (W['spat'], M('frog-2', 1.2, None, .62)), (W['spat'], M('squish-1', .9)), (W['spat'] + .05, X('cork', .6)), (T[7] + .1, X('skid3', .3, .6)), (T[8] - .1, X('scratch', .35, .6)), (T[8] + .5, M('roar-1', 1.3, 2.2, .8)), (T[8] + .55, X('sub', .8)), (T[9] - .3, whoosh(.5, .8)), (T[9] + .3, thud(1.5)), (T[9] + .3, X('clang', .3)), (W['follow'] + .42, pop(.9)), (W['follow'] + .44, ding(1318, .25)), (W['follow'] + .52, ding(1760, .22)), (end - .75, M('roar-5', .6, .7))]: at(s, y)
for i in range(4): at(W['spat'] + i * .1, whoosh(.35, .5)); at(W['spat'] + i * .1 + .72, thud(.6)); at(W['spat'] + i * .1 + .72, M('squish-2', .4))
for i in range(7): at(W['bump'] + i * .2, pop(.5)); at(W['bump'] + i * .2 + .04, whoosh(.3, .25))
r.mix(wav, [(0, .5), (H[3], .5), (H[3] + .3, .55), (T[2] - .3, .55), (T[2], 1.1), (T[3] - .1, 1.), (T[3], .35), (T[4] - .2, .35), (T[4], .8), (W['giant'], 1.3), (T[5] - .1, 1.2), (T[5], .4), (W['hit'] - .1, .1), (W['hit'] + .5, .15), (T[7], .6), (W['spat'] + .2, 1.1), (T[8] - .2, 1.), (T[8] - .05, .08), (T[9] - .2, .15), (T[9], .8), (T[10], 1.1), (end - .4, .9), (end, .5)], [*H, W['hit'], W['spat'], T[8] + .9]); print(W, end)
