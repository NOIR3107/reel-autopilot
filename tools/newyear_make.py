#!/usr/bin/env python3
"""Happy New Year reel (src/reels/NewYear.jsx). python3 tools/newyear_make.py <voice picks folder> <props.json> <sound.wav> <followers now>"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src, props, wav = map(os.path.abspath, sys.argv[1:4]); now = int(sys.argv[4]); assert now > 700  # the voice says "more than seven hundred"
from battle_kit import *
r = Reel(src, ['*Mom just ate *2026!~3', '*Happy *New *Year, | everybody!', 'Four days ago, | there were | *246~5 | of you.', 'Now there are | *more *than *700!~2', '*Thank *you!', 'So, who\'s racing | in *2027?~3 | *Comment | your *letter!'], [.45, .9, .2, .75, 1.3, 0], y=250, size=104, tail=1.1); T, at, wd, end = r.T, r.at, r.wd, r.dur; r3 = lambda x: round(float(x), 3)
W = dict(now=r3(wd(3, 'more')), bump=r3(wd(5, 'comment') + .05)); B = .3
json.dump(dict(T=T, W=W, dur=end, caps=r.caps, audio='newyear-sound.wav', before=246, now=now), open(props, 'w'), indent=1)
for s, y in [(0, M('roar-1', .8, .4, .8)), (0, whoosh(.3, 1.)), (B, thud(2.3)), (B, X('sub', 1.2)), (B, M('wood_chop-1', 1., .4)), (B + .05, M('eat-1', .9, .5, .75)), (B + .6, M('eat-2', .5, .4, .8)), (T[1] - .1, whoosh(.4, .9)), (T[1] - .12, X('popper', .8)), (T[1] - .12, thud(1.3)), (T[1] + 1.35, X('cymbal', .5, 1.4)), (T[1] + 1.35, cheer(1.6, .5)), *[(B + .35 + i * .35, M('eat-2', .4, .3, .8 + .05 * i)) for i in range(6)], (T[2] - .3, whoosh(.4, .6)), (W['now'], whoosh(.7, .8)), (W['now'] + .75, thud(1.3)), (W['now'] + .75, cheer(1.6, .45)), (T[4] - .25, whoosh(.5, .7)), (T[4] + .1, X('harp', .6, 1.6)), (T[5] - .2, whoosh(.4, .7)), (T[5], X('popper', .7)), (T[5] + .05, cheer(2., .35)), (end - 1.2, cheer(1.2, .4))]: at(s, y)
for i in range(12): at(T[1] + .1 + i * .055, pop(.15))
for i in range(4): at(T[1] + .75 + i * .09, boing(.2))
for i in range(10): at(T[2] + .05 + i * .07, pop(.3)); at(W['now'] - .1 + i * .08, pop(.35)); at(W['now'] - .1 + i * .08, ding(523 * 2 ** (i / 10), .1))
for i in range(40): # the same .42 s step as the fireworks
    q = T[1] + .1 + i * .42
    if not T[2] - .3 < q < T[4] + .1 and q < end - .3: at(q, thud(.5)); at(q + .03, spark(.07))
for i in range(5): at(W['bump'] + i * .17, pop(.5))
r.mix(wav, [(0, .4), (T[1] - .1, .5), (T[1], .8), (T[1] + 1.3, 1.3), (T[2] - .2, 1.1), (T[2], .6), (W['now'], .8), (W['now'] + .4, 1.1), (T[4], .8), (T[5], 1.2), (end - .4, 1.2), (end, .5)], [B, W['now'] + .75]); print(W, end)
