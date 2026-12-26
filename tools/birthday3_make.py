#!/usr/bin/env python3
"""Birthday race 3 (src/reels/Birthday3.jsx). python3 tools/birthday3_make.py <voice picks folder> <props.json> <sound.wav>"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src, props, wav = map(os.path.abspath, sys.argv[1:4])
from battle_kit import *
votes = json.load(open(f'{R}/data/birthday-counts.json'))['counts']; top, zero, second = 14, 24, 11
assert votes[str(zero)] == 0 and votes[str(top)] == max(votes.values()) and votes[str(top)] - votes[str(second)] == 1 and sum(votes.values()) == 148  # what the voice says
r = Reel(src, ['Car 24~1 just got *FLATTENED!', 'You gave it *zero votes. | *ZERO!', '*148~3 of you | voted. | *One vote each!', 'Remember *14?~1 | Last race, | *nobody | picked it.', '*12~1 *votes! | *Fourteen gets | the *rocket!', 'And *11~1 lost | by *one vote. | *ONE!', 'Uh oh. | What is *that?', '*New *rule! | Next race, | only *followers\' | votes count!', '*Fourteen | *WINS it!',
             'So *follow *first, | then comment | your *birthday! | Or you\'ll end up like...'], [.10, .16, .12, .12, .14, .14, .14, .14, .55, 0], y=1440, size=96); T, at, wd, B = r.T, r.at, r.wd, .36
[c.update(size=112) for c in r.caps[:3]]
W = dict(rocket=wd(4, 'rocket') - .1, land=round(T[7] - .12, 3), wins=round(wd(8, 'wins') + .08, 3), over=round(wd(1, 'zero', 1) - .75, 3), follow=round(T[9] + .12, 3), bump=round(wd(9, 'comment') + .35, 3), pop=round(r.dur - 1.0, 3))
json.dump(dict(T=T, W=W, dur=r.dur, caps=r.caps, audio='birthday3-sound.wav', votes=votes, top=top, zero=zero, second=second), open(props, 'w'), indent=1)
e = drive(r.dur, .13); r.fx[:len(e)] += e[:r.n] * np.interp(r.tt[:len(e)], [0, B - .02, B], [.3, .3, 1])
at(0, X('fall', .5, .36)); at(B, thud(2.)); at(B, X('sub', 1.1)); at(B - .02, M('ground_slam-1', 1.3)); at(B, X('clang', .7)); at(B + .02, X('crumple', .9)); at(B + .1, X('glass', .4)); at(B + .3, X('squeak', .3))
for i in range(6): at(B + .7 + i * .4, X('swish', .22))
for s, y in [(T[1] + .1, X('fail', .35)), (T[2] - .25, whoosh(.5, .7)), (T[2] + .1, cheer(1.8, .2)), (T[3] - .2, X('scratch', .35, .6)), (T[3] + .1, X('harp', .2, 1.4)), (T[4] - .05, whoosh(.4, .7)), (T[4], X('cymbal', .4, 1.2)), (W['rocket'], X('crash', .7)), (W['rocket'], thud(1.6)), (W['rocket'], X('sub', .9)), (W['rocket'], whoosh(1., 1.2)), (W['rocket'] + .05, X('rev4', .9)), (W['rocket'] + .1, X('skid3', .5, 1.2)), (W['rocket'] + .2, cheer(1.6, .3)),
             (T[5] - .15, whoosh(.4, .5)), (T[5] + .9, X('fail', .3)), (T[6] - .15, X('scratch', .4, .6)), (T[6], whoosh(.6, .5)), (W['land'] - .3, whoosh(.35, 1.)), (W['land'], M('ground_slam-1', 1.2)), (W['land'], thud(1.9)), (W['land'], X('sub', 1.)), (W['land'], X('clang', .6)), (T[8] - .45, whoosh(.5, .8)), (T[8] - .1, X('rev3', .7)), (W['wins'], X('cymbal', .5, 1.4)), (W['wins'], cheer(2.6, .4)), (W['wins'] + .1, X('popper', .6)),
             (W['follow'] + .42, pop(.9)), (W['follow'] + .44, ding(1318, .25)), (W['follow'] + .52, ding(1760, .22)), (W['pop'], boing(.6)), (W['pop'], pop(.9)), (r.dur - .3, X('fall', .35, .3))]: at(s, y)
at(W['over'], thud(1.3)); at(W['over'], X('squeak', .5)); at(W['over'] + .08, thud(1.)); at(W['over'], M('squish-1', .7)); at(W['over'] - .4, X('rev2', .4))
for i in range(30): at(T[2] + .3 + i * .04, pop(.14))
for i in range(int((W['rocket'] - .35 - T[3]) / .285)): at(T[3] + i * .285, thud(.4)); at(T[3] + i * .285, boing(.09))
for i in range(12): at(T[4] + .05 + i * .085, pop(.45)); at(T[4] + .05 + i * .085, ding(659 * 2 ** (i / 9), .09))
for i in range(5): at(T[7] + .45 + i * .16, ding(1568, .12))
for q in (T[7] + 1.35, T[7] + 1.9): at(q, M('wood_chop-1', .7, .3)); at(q, boing(.35)); at(q, X('slap', .6))
for i in range(8): at(W['bump'] + i * .2, pop(.4))
r.fx *= np.interp(r.tt, [1, 1.3], [1, .78])
r.mix(wav, [(0, .12), (B - .02, .12), (B, 1), (B + .4, .5), (T[2] - .3, .5), (T[2], 1.1), (T[3] - .2, 1.1), (T[3], .22), (T[4] - .1, .22), (T[4], 1.2), (T[6] - .15, 1.1), (T[6], .08), (W['land'] - .05, .08), (W['land'] + .1, .9), (T[8] - .3, .9), (T[8], 1.2), (r.dur - .4, 1), (r.dur, .2)], [B, W['over'], W['rocket'], W['land'], W['wins']]); print(W)
