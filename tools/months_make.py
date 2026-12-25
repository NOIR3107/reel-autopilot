#!/usr/bin/env python3
"""Birth month battle (src/reels/Months.jsx). python3 tools/months_make.py <voice picks folder> <props.json> <sound.wav>"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src, props, wav = map(os.path.abspath, sys.argv[1:4])
from battle_kit import *
r = Reel(src, ['July just kicked December *OUT!', 'In *December! | How *rude.', 'Twelve birth *months, | one shrinking *ring. | Find *yours!', 'April and May *team *up, | and August goes *flying!', 'And *October? | October is just... | *hiding.', '*Three left! | July, March, | and *October!', '*July charges! | *March charges! | Oh, they hit | *each *other!', '*October *wins! | By doing *nothing!',
             'Next battle, the month | with the *most *votes | becomes a *giant.', 'Quick, comment | your *birth *month! | Because...'], [.10, .14, .12, .14, .12, .12, .16, .16, .10, 0]); T, at, wd, B = r.T, r.at, r.wd, .36
r.caps[0].update(size=100, y=300); [c.update(y=1400, size=104) for c in r.caps[1:3]]; o0 = T[4] + .55; step = (T[5] - .75 - o0) / 4
votes = [round(wd(8, 'month') + i * (wd(8, 'giant') - .45 - wd(8, 'month')) / 9, 3) for i in range(10)]; names = [wd(5, 'july'), wd(5, 'march'), wd(5, 'october')]
W = dict(names=names, fly=wd(3, 'flying') - .05, jul=wd(6, 'charges') - .2, mar=wd(6, 'charges', 1) - .2, hit=wd(6, 'hit') + .02, giant=wd(8, 'giant') - .1, out=[round(o0 + i * step, 3) for i in range(5)], bump=wd(9, 'comment'))
json.dump(dict(T=T, W=W, dur=r.dur, caps=r.caps, audio='months-sound.wav', votes=votes, said=[[2, 'March!!'], [9, 'Oct 🎂'], [6, 'JULY 🔥'], [11, 'dec 😭']]), open(props, 'w'), indent=1)
r.fx += .05 * np.convolve(np.random.default_rng(1).normal(size=r.n), np.ones(60) / 60, "same") * 1.6 # lava rumble
kick = lambda s, g=1.: [at(s - .02, M('ground_slam-1', 1.2 * g)), at(s, thud(1.8 * g)), at(s, X('sub', .9 * g)), at(s, X('slap', .8 * g)), at(s + .05, whoosh(.7, .9 * g)), at(s + .05, X('yelp', .4 * g))]
sizz = lambda s: [at(s, M('squish-1', .6)), at(s, X('tss', .6, .9)), at(s, thud(.7))]
kick(B, 1.1); sizz(B + .85); [at(s, y) for s, y in [(T[1] + .9, X('fail', .3)), (T[1] + .1, boing(.15)), (T[2] - .3, whoosh(.45, .6)), (T[3] - .2, whoosh(.4, .5)), (T[4] - .1, X('scratch', .4, .6)), (T[4] + .02, M('wood_chop-1', .5, .3)), (T[5], X('cymbal', .4, 1.3)), (T[6] - .1, whoosh(.4, .5)), (W['jul'], X('skid2', .35, .8)), (W['mar'], X('skid5', .35, .8)), (T[7] + .05, X('popper', .6)), (T[7] + .1, cheer(2.4, .4)), (T[7] + .1, X('cymbal', .4, 1.4)), (W['giant'], M('roar-4', .7, None, .8)), (W['giant'], boing(.5)), (W['giant'] + .4, thud(1.6)), (T[9] - .1, whoosh(.4, .5)), (r.dur - .45, X('swish', .3))]]
for q in (T[2] + 1.9, T[5] - .35): at(q - .6, X('creak', .4, .6)); at(q, X('crumple', .9)); at(q, X('crate', .7)); at(q + .05, X('sub', .8)); [at(q + .1 * k, thud(.6)) for k in range(5)]
sizz(T[2] + 1.9 + .7); kick(W['fly'], .9); sizz(W['fly'] + .8); [(kick(o, .4), at(o + .8, M('squish-1', .4))) for o in W['out']]; kick(W['hit'], 1.25); at(W['hit'], X('clang', .5)); sizz(W['hit'] + .8)
for i in range(12): at(T[2] + 1.95 + i / 9, ding(523 * 2 ** (i / 12), .08))
[(at(q + .3, pop(.5)), at(q + .3, ding(523 * 2 ** (i / 9), .1))) for i, q in enumerate(votes)]; [at(q - .15, whoosh(.25, .5)) for q in names]
for i in range(4): at(W['bump'] + i * .2, pop(.5))
at(T[9] + .25, M('ground_slam-2', .8)); [at(T[9] + .55 + i * .06, pop(.35)) for i in range(11)]
r.fx *= np.interp(r.tt, [1, 1.3], [1, .74])  # the commentator stays on top after the opening hit
r.mix(wav, [(0, .12), (B - .02, .12), (B, 1.1), (B + .5, .5), (T[2] - .3, .5), (T[2], 1.1), (T[4] - .1, 1.1), (T[4], .25), (T[5] - .4, .25), (T[5], 1), (T[6], 1), (T[6] + .1, .7), (W['hit'] - .05, .4), (W['hit'], .15), (T[7], .2), (T[7] + .1, 1.2), (r.dur, 1)], [B, W['fly'], W['hit'], T[5] - .35, *W['out']]); print(W)
