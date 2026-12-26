#!/usr/bin/env python3
"""Followers vs the giant, big version (src/reels/Giant2.jsx). python3 tools/giant2_make.py <voice picks folder> <props.json> <sound.wav>"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src, props, wav = map(os.path.abspath, sys.argv[1:4])
from battle_kit import *
N, HP = 138, 1000; assert json.load(open(f'{R}/data/followers.json'))[-1]['count'] >= N  # what the voice says; count again for every episode
P = json.load(open(f'{src}/picks.json')); step_in = '| *step | in *something?' if 'something' in P['1']['text'] else None
r = Reel(src, ['A giant just *SQUASHED | all my *followers!', 'Ugh! | Did I *step | in *something?' if step_in else 'Eww! | *What did I | *step in?', '*One follower, | *one soldier. | That\'s *138~3 of you!', 'He has *1000~2 | *health. | You do *one | damage each.', 'For *glory! | For the *toe! | *CHAAARGE!', 'Hee *hee hee! | Oh, *stop it! | That *tickles!', 'Oh no. | He\'s gonna *sneeze.',
              'Ah... ah... | *AAACHOOO!', '*Worth *iiiiit!', 'Oh. | *Pardon me.', 'We need *1000~2 soldiers | to *beat him.', 'So *follow, | and join the | *next *fight! | Quick, because...'], [.10, .10, .08, .10, .55, .06, .12, .42, .42, .12, .10, 0], y=1500, size=100); T, at, wd, B = r.T, r.at, r.wd, .36
one = wd(3, 'you'); sn = r.at_[7]; choo = round(sn[2] + .22, 3)
W = dict(again=round(wd(0, 'all') + .02, 3), one=one, poke=round(one + .75, 3), toe=round(wd(4, 'for', 1) - .03, 3), charge=round(r.at_[4][-1] - .06, 3), stop=round(wd(5, 'oh') - .05, 3), choo=choo, fly=round(T[8] - .3, 3), splat=round(T[9] - .52, 3), ghosts=round(T[10] + .75, 3), follow=round(wd(11, 'follow') - .1, 3))
json.dump(dict(T=T, W=W, dur=r.dur, caps=r.caps, audio='giant-sound.wav', n=N, hp=HP), open(props, 'w'), indent=1); rng = np.random.default_rng(5); print(json.dumps(W))
def tramp(a, b, g0, g1): [at(a + k * .045, thud((g0 + (g1 - g0) * k * .045 / (b - a)) * (.6 + .4 * rng.random()))) for k in range(int((b - a) / .045))]
def scream(t, g, d=1.): at(t, cheer(d, g))
def many(rows): [at(s, y) for s, y in rows]
up = (T[3] - T[2] - 1.1) / N; end = r.dur
many([(0, X('fall', .5, .36)), (B, thud(2.2)), (B, X('sub', 1.2)), (B - .02, M('ground_slam-1', 1.4)), (B, M('squish-1', .9)), (B + .03, X('crumple', .8)), (B + .08, M('ground_slam-2', .8)), (B + .15, X('tss', .3, .8)), (W['again'] - .42, whoosh(.42, 1.)), (W['again'], thud(2.)), (W['again'], X('sub', 1.1)), (W['again'] - .02, M('ground_slam-2', 1.3)), (W['again'], M('squish-2', .9)), (W['again'] + .04, X('crumple', .7)), # the two stomps
      (T[1] - .2, whoosh(.35, .7)), (T[1] - .02, M('squish-2', .7)), *[(T[1] + .8 + j * .19, M('squish-1' if j % 2 else 'frog-1', .35, .16, 1.35 + .06 * j)) for j in range(7)], *[(T[1] + .86 + j * .19, pop(.45)) for j in range(7)], # peeling off his sole
      (T[2] - .15, whoosh(.3, .6)), *[(T[2] + .08 + i * up, pop(.22 + .1 * rng.random())) for i in range(0, N, 3)], (T[3] - .75, ding(1318, .2)), (T[3] - .67, ding(1760, .2)), # up they get
      (T[3] - .1, whoosh(.4, .8)), (T[3] + .02, thud(1.4)), (T[3] + .1, M('roar-4', .5, None, .7)), (T[3] + .36, X('sub', .7)), (W['one'] - .22, whoosh(.3, .7)), (W['poke'] - .1, whoosh(.14, .5)), (W['poke'], M('squish-2', .8)), (W['poke'], X('slap', .9)), (W['poke'] + .02, X('squeak', .5)), # one fish, one damage
      (T[4] - .16, whoosh(.3, .6)), (T[4] - .04, X('cymbal', .25, .8)), (W['charge'] - .12, whoosh(.3, .9)), (W['charge'], X('cymbal', .5, 1.2)), (W['charge'] + .02, M('roar-1', .35, 1.2, 1.5)),
      (T[5] - .14, whoosh(.25, .8)), (T[5] - .06, X('bonk', .8)), (T[5] - .06, thud(1.)), (W['stop'] - .12, whoosh(.25, .6)), *[(T[5] + .1 + i * .085, M('wood_chop-1', .13 + .07 * rng.random(), .18) if i % 3 == 0 else M('squish-1', .1, .12, 1.4) if i % 3 == 1 else pop(.14)) for i in range(int((T[6] - T[5] - .3) / .085))], *[(W['stop'] + i * .29, thud(.32)) for i in range(int((T[6] - W['stop']) / .29))],
      (T[6] - .1, X('scratch', .4, .6)), (T[7] - .1, whoosh(.9, .9)), (choo - 1., whoosh(1.02, 1.5)), (choo - .45, boing(.35)),
      (choo, X('crash', 1.)), (choo, thud(2.2)), (choo, X('sub', 1.3)), (choo, M('roar-2', .8, 1.)), (choo, X('tss', 1., 1.1)), (choo + .02, whoosh(1.2, 1.5)), (choo + .06, M('ground_slam-1', .9)), # the sneeze
      (W['fly'], whoosh(1.3, .9)), (W['fly'] + .1, X('fall', .3, 1.1)), (W['splat'], M('squish-2', 1.1)), (W['splat'], X('slap', 1.)), (W['splat'], X('crash', .5, .5)), (W['splat'], thud(1.4)), (W['splat'] + .3, X('squeak', .5)),
      (T[9] - .14, whoosh(.3, .5)), (T[9] + .3, X('fall', .2, .4)), (T[9] + .69, X('bonk', .8)), (T[10] - .1, whoosh(.5, .6)), *[(W['ghosts'] + i * .04, ding(523 * 2 ** (i / 14), .05)) for i in range(28)], (W['ghosts'], X('cymbal', .25, 1.2)),
      (T[11] - .12, whoosh(.35, .6)), (W['follow'] + .42, pop(.9)), (W['follow'] + .44, ding(1318, .25)), (W['follow'] + .52, ding(1760, .22)), (end - .55, whoosh(.5, .8)), (end - .5, M('roar-4', .5, None, .8)), (end - .3, X('fall', .35, .3))])
tramp(W['charge'], T[5], .25, .9); scream(W['charge'], .55, 1.5); scream(T[3] - .9, .35, 1.); scream(B + .1, .35, 1.1); scream(W['again'] + .1, .3, .9); scream(choo + .25, .3, 1.2); scream(W['follow'] + .5, .4, 1.2)
r.fx *= np.interp(r.tt, [1, 1.3, choo - .1, choo, choo + .7, choo + .9], [1, .8, .8, 1, 1, .8])
r.mix(wav, [(0, .1), (B - .02, .1), (B, .9), (B + .6, .4), (T[1] - .1, .4), (T[1], .3), (T[2] - .1, .3), (T[2], .95), (T[3] - .1, .95), (T[3], .5), (T[4] - .1, .5), (T[4], .25), (W['charge'] - .05, .25), (W['charge'], 1.4), (T[5], .7), (T[6] - .15, .7), (T[6], .22), (T[7], .1), (choo - .05, .02), (W['splat'], .05), (T[9], .15), (T[10] - .1, .15), (T[10], 1.1), (end - .5, 1.1), (end, .2)], [B, W['again'], W['poke'], choo + .12, W['splat']])
