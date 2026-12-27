#!/usr/bin/env python3
"""Sound of the titan reel's first 10 s. python3 titan/sound.py <voice picks folder> <props.json> <sound.wav>"""
import json, os, sys; R0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R0 + '/tools'); src, props, wav = map(os.path.abspath, sys.argv[1:4])
from battle_kit import *
P = json.load(open(f'{src}/picks.json'))
r = Reel(src, ['*KNEEL!', '*No.', 'Everyone who | *follows me... | joins my *ARMY!', '*198~3 people? | *PATHETIC!'], [.62, .62, .34, 0], y=1500, size=112, tail=.8, start=.5); T, at, B = r.T, r.at, .34
W = dict(hit=B, catch=round(T[1] - .16, 3), rise=round(r.at_[2][4] - .05, 3), path=round(r.at_[3][-1] - .02, 3), army=round(r.at_[2][-1], 3)); end = r.dur
r.caps[0]['t'] = r.caps[0]['w'][0]['t'] = T[0] - .02
json.dump(dict(T=T, W=W, dur=end, caps=r.caps), open(props, 'w'), indent=1); print(json.dumps(W), T, end)
def deep(t, g): at(t, thud(2.2 * g)); at(t, X('sub', 1.2 * g)); at(t, M('ground_slam-1', 1.1 * g)); at(t, X('crash', .7 * g))
for t, y in [(0, whoosh(.36, 1.6)), (0, X('fall', .4, .34)), (B + .02, X('crumple', .9)), (B + .06, M('ground_slam-2', .9)), (B + .1, X('glass', .4)), (T[0] - .05, X('braam', .8)), (T[0] + .7, M('roar-4', .5, 1., .7)),
             (W['catch'] - .42, whoosh(.44, 1.8)), (W['catch'], X('clang', .9)), (W['catch'], X('cymbal', .7)), (W['catch'] + .04, X('tss', .6, 1.)), (T[2] - .2, whoosh(.3, .7)), (W['rise'] - .3, whoosh(.5, 1.2)), (W['rise'], X('braam', .7)), (W['army'], X('cymbal', .6)),
             *[(W['rise'] + .1 + i * .07, X('clang', .16 + .1 * (i % 3), .3)) for i in range(12)], (T[3] - .2, whoosh(.3, .8)), (T[3], M('roar-3', .22, 1.4, .6)), (W['path'], X('braam', 1.)), (W['path'] + .02, M('roar-1', .6, 1.2, .75))]: at(t, y)
deep(B, 1.); deep(W['catch'], .9); deep(W['rise'], .6); deep(W['path'], 1.)
r.mix(wav, [(0, .2), (B - .02, .2), (B, 1.3), (W['catch'] - .4, 1.2), (W['catch'] - .1, .05), (W['catch'] + .02, .05), (W['catch'] + .2, .6), (T[2], .5), (W['rise'] - .02, .5), (W['rise'], 1.5), (T[3] - .1, 1.4), (T[3], .5), (W['path'] - .05, .4), (W['path'], 1.5), (end, 1.4)], [B, W['catch'], W['rise'], W['path']], **({'track': 'titan-music/battle.mp3'} if os.path.exists(f'{R}/voice/titan-music/battle.mp3') else {}))
