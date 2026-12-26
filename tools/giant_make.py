#!/usr/bin/env python3
"""Followers vs the giant (src/reels/Giant.jsx). python3 tools/giant_make.py <voice picks folder> <props.json> <sound.wav>"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src, props, wav = map(os.path.abspath, sys.argv[1:4])
from battle_kit import *
N, HP = 138, 1000; assert json.load(open(f'{R}/data/followers.json'))[-1]['count'] >= N  # what the voice says; count again for every episode
r = Reel(src, ['A giant just *SQUASHED all my followers!', '*One follower, | *one soldier. | That\'s *138~3 of you!', 'He has *1000~2 | *health. | You do *one | damage each.', '*CHARGE!', 'They hit | his *toe! | They hit | the *other toe!', 'And the giant is... | *giggling.', 'Oh no. | He\'s gonna *sneeze.', 'Bless you.',
             'We need *1000~2 soldiers | to *beat him.', 'So *follow, | and join the | *next *fight! | Quick, because...'], [.12, .14, .14, .10, .14, .14, .95, .28, .14, 0], y=1480, size=96); T, at, wd, B = r.T, r.at, r.wd, .36
r.caps[0].update(size=100, y=1420)
W = dict(again=round(B + 1.2, 3), one=wd(2, 'you'), toe2=round(wd(4, 'they', 1) + .05, 3), choo=round(T[7] - .78, 3), ghosts=round(T[8] + .95, 3), follow=round(wd(9, 'follow') - .1, 3))
json.dump(dict(T=T, W=W, dur=r.dur, caps=r.caps, audio='giant-sound.wav', n=N, hp=HP), open(props, 'w'), indent=1); end = T[9] + 1.9; rng = np.random.default_rng(5)
crowd = lambda s, d, g: at(s, cheer(d, g))
def tramp(a, b, g): [at(a + k * .045, thud(g * (.6 + .4 * rng.random()))) for k in range(int((b - a) / .045))]
at(0, X('fall', .5, .36)); at(B, thud(2.2)); at(B, X('sub', 1.2)); at(B - .02, M('ground_slam-1', 1.4)); at(B, M('squish-1', 1.)); at(B + .03, X('crumple', .8)); at(B + .1, M('ground_slam-2', .8)); A = B + 1.2; at(A - .3, whoosh(.32, .9)); at(A, thud(2.)); at(A, X('sub', 1.1)); at(A - .02, M('ground_slam-2', 1.3)); at(A + .03, X('crumple', .7)); at(A + .1, X('squeak', .4)); at(T[1] + .05, thud(1.3)); at(A + .5, M('roar-4', .4, None, .7)); at(W['one'] - .2, whoosh(.35, .6)); at(W['one'] + .15, pop(.8))
step = (T[2] - T[1] - .95) / N
for i in range(0, N, 3): at(T[1] + .3 + i * step, pop(.28 + .12 * rng.random()))
for s, y in [(T[2] - .05, whoosh(.9, .7)), (T[2] + .5, X('sub', .7)), (T[2] + .5, M('roar-1', .55, 1.6, .75)), (T[3], X('cymbal', .5, 1.2)), (T[4] + .3, X('bonk', .9)), (T[4] + .3, thud(1.)), (W['toe2'] + .3, X('bonk', .9)), (W['toe2'] + .3, thud(1.)), (T[4] - .15, whoosh(.3, .5)), (W['toe2'] - .15, whoosh(.3, .5)), (T[5] - .15, whoosh(.45, .6)),
             (T[6] - .05, X('scratch', .4, .6)), (W['choo'] - 1.1, whoosh(1.15, 1.3)), (W['choo'], X('crash', 1.)), (W['choo'], thud(2.1)), (W['choo'], X('sub', 1.2)), (W['choo'], M('roar-2', 1., 1.)), (W['choo'], X('tss', .9, 1.)), (W['choo'] + .02, whoosh(1.1, 1.4)), (W['choo'] + .3, X('slap', .8)), (W['choo'] + .36, X('slap', .7)), (W['choo'] + .42, X('slap', .7)), (W['choo'] + .3, M('squish-2', .8)),
             (T[8] - .05, X('harp', .3, 1.3)), (W['ghosts'], X('cymbal', .3, 1.2)), (T[9] - .15, whoosh(.4, .5)), (W['follow'] + .42, pop(.9)), (W['follow'] + .44, ding(1318, .25)), (W['follow'] + .52, ding(1760, .22)), (W['follow'] + .5, cheer(1.1, .3)), (end, M('roar-4', .5, None, .8)), (r.dur - .32, X('fall', .4, .32))]: at(s, y)
tramp(T[3] + .1, T[4] + .3, .5); crowd(T[3] - .05, 2., .5); crowd(T[2] - .8, 1., .25)
for i in range(30): at(T[4] + .3 + i * (T[5] - T[4] - .6) / 30, M('wood_chop-1', .3 + .15 * rng.random(), .2) if i % 2 else pop(.3))
for i in range(int((T[6] - T[5]) / .19)): at(T[5] + .1 + i * .19, M('frog-1' if i % 2 else 'zombie-1', .28, .17, 1.5))
for i in range(12): at(T[8] + .75 + i * .06, thud(.3))
for i in range(24): at(W['ghosts'] + i * .045, ding(523 * 2 ** (i / 14), .05))
r.fx *= np.interp(r.tt, [1, 1.3, W['choo'] - .1, W['choo'], W['choo'] + .7, W['choo'] + .9], [1, .75, .75, 1, 1, .75])
r.mix(wav, [(0, .12), (B - .02, .12), (B, .9), (B + .5, .35), (T[1], .5), (T[2] - .1, 1), (T[2], .5), (T[3], .5), (T[3] + .05, 1.3), (T[5] - .1, 1.2), (T[5], .3), (T[6] - .1, .3), (T[6], .05), (W['choo'], .02), (T[8] - .1, .02), (T[8] + .1, 1.1), (end, 1.1), (r.dur, .2)], [B, B + 1.2, W['choo'], T[4] + .3, W['toe2'] + .3]); print(W)
