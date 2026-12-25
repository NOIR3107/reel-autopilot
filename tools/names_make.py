#!/usr/bin/env python3
"""Name length race (src/reels/Names.jsx). python3 tools/names_make.py <voice picks folder> <props.json> <sound.wav>"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src, props, wav = map(os.path.abspath, sys.argv[1:4])
from battle_kit import *
r = Reel(src, ['Alexander just *tripped over his own name!', '*Nine letters. | That\'s a lot | of *shoes.', 'The *longer your name, | the *longer your | caterpillar. | Count *yours!', 'Mia has *three letters, | so Mia is *fast!', 'But way too *short | for that *gap. | Bye, *Mia!', '*Wait. | Isabella has | *eight letters. | She *is the *bridge!', 'And *everybody runs | right *over her. | Sorry, *Isabella!', '*Oliver *wins it!',
             'Next race, the | *name *length with | the *most *votes | gets *roller *skates.', 'So count your *letters, | and comment | the *number! | *Careful, because...'], [.10, .14, .12, .12, .16, .14, .14, .55, .12, 0]); T, at, wd, B = r.T, r.at, r.wd, .36
r.caps[0].update(size=96, y=270)
W = dict(fast=wd(3, 'fast'), bye=wd(4, 'bye') - .1, bridge=wd(5, 'bridge') + .02, up=wd(6, 'sorry') + .1, win=wd(7, 'wins'), skates=wd(8, 'roller'), bump=wd(9, 'comment'))
votes = [round(T[8] + .35 + i * (W['skates'] - T[8] - .7) / 13, 3) for i in range(14)]
json.dump(dict(votes=votes, T=T, W=W, dur=r.dur, caps=r.caps, audio='names-sound.wav', said=[[0, '4'], [4, '5!!'], [1, '7 🙏'], [5, '8 😭']]), open(props, 'w'), indent=1)
tap = lambda a, b, g=.13, v=9.: [at(a + k / v, X('type', g, .06)) for k in range(int((b - a) * v))]
tap(0, B, .2, 18); tap(T[2], W['bye'] - .5); tap(T[6] - .1, r.dur, .13); tap(T[5] + .1, W['bridge'], .16, 14)
at(B, thud(1.8)); at(B, X('sub', 1.)); at(B - .02, M('ground_slam-1', 1.1)); at(B, X('bonk', .9)); at(B + .1, X('fall', .4, 1.)); [at(B + .12 + i * .1, M(['wood_chop-1', 'ground_slam-2'][i % 2], .5, .2)) or at(B + .12 + i * .1, boing(.12)) for i in range(9)]
for s, y in [(T[1] + .2, X('bird', .35)), (T[1] + 1.6, X('squeak', .4)), (T[2] - .7, whoosh(.5, .6)), (T[3] - .1, whoosh(.4, .5)), (T[3] + .5, whoosh(.9, .7)), (W['fast'] - .3, X('swish', .7)), (W['fast'], ding(1318, .2)), (W['bye'] - .9, X('skid1', .5, .8)), (W['bye'] - .35, X('squeak', .4)), (W['bye'], X('fall', .7, .9)), (W['bye'] + .75, M('squish-2', .7)), (W['bye'] + .75, thud(1.)), (W['bye'] + .75, X('tss', .5, .7)),
             (T[5] - .05, X('scratch', .4, .6)), (W['bridge'] - .5, X('spring', .5)), (W['bridge'], thud(1.7)), (W['bridge'], X('sub', .8)), (W['bridge'], M('ground_slam-1', 1.)), (W['bridge'] + .1, cheer(1.2, .3)), (T[6] + .4, X('creak', .4, .9)), (W['up'], X('harp', .3, 1.2)), (T[7] - .2, whoosh(.5, .7)), (W['win'], X('popper', .7)), (W['win'], cheer(2.4, .42)), (W['win'], X('cymbal', .5, 1.4)), (W['skates'], pop(.7)), (W['skates'], ding(1568, .25)), (W['skates'] + .1, X('roll', .5, 1.6)), (W['skates'] + .1, whoosh(.8, .7)), (T[9] - .1, whoosh(.4, .5)), (r.dur - .35, X('squeak', .3))]: at(s, y)
for i in range(7): at(T[2] + 1.6 + i * .16, pop(.45)); at(T[2] + 1.6 + i * .16, ding(523 * 2 ** (i / 7), .1))
for i in range(9): at(T[6] + .5 + i * .19, M(['squish-1', 'squish-2'][i % 2], .45)); at(T[6] + .5 + i * .19, boing(.13))
[(at(q, pop(.4)), at(q, ding(523 * 2 ** (i / 12), .08))) for i, q in enumerate(votes)]
for i in range(4): at(W['bump'] + i * .24, pop(.5))
r.mix(wav, [(0, .12), (B - .02, .12), (B, 1), (B + .4, .45), (T[2] - .3, .45), (T[2], 1.1), (W['bye'] - .5, 1.1), (W['bye'] - .4, .15), (T[5] + .3, .15), (T[5] + .5, .8), (W['bridge'], 1.1), (T[7] - .1, 1.1), (T[7], 1.3), (r.dur, 1)], [B, W['bridge'], W['win']]); print(W)
