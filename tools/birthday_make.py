#!/usr/bin/env python3
"""Birthday race (src/reels/Birthday.jsx): picks the clearest voice takes, times captions to the words, mixes voice + music + effects.
python3 tools/birthday_make.py <props.json> <sound.wav>   (needs the Grandma sound tools in grandma/, run in the workspace)"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf, librosa
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = os.environ.get('GRANDMA', f'{R}/grandma')
props, wav = map(os.path.abspath, sys.argv[1:3]); os.chdir(G); sys.path.insert(0, G)
import cut
cut.CACHE.clear(); cut.D = f'{R}/voice/'
ns = {}; src = open('mix.py').read(); exec(src[:src.index('# cues:')], ns)  # the effect sounds only
SR = ns['SR']; X, whoosh, pop, thud, spark, cheer, drive, boing, ding = (ns[k] for k in ('X', 'whoosh', 'pop', 'thud', 'spark', 'cheer', 'drive', 'boing', 'ding'))
LINES = json.load(open(f'{R}/voice/birthday-lines.json'))
GAP = [.10, .12, .10, .12, .10, .12, .22, .12, .10, 0]  # silence after each line
# captions: '|' starts a new card, '*' marks a highlighted word
CAPS = ['Car 18 just *BLEW *UP!', 'Born on the *18th? | I am so, so *sorry.', 'Every car is a *birthday! | *31 dates, one race. | *Find *yours!', '*Nine takes the lead! | But *22 is right | behind him!', 'Oh *no! | *27 hits the *oil!', 'And look at *four! | Dead *last... to *third!',
        "But here's the thing. | The *fastest car | doesn't *win this.", '*You do! | Comment your *birthday, | and your car gets | a *boost in the | next race.', 'Even *18 can | come *back!', 'So... which | *birthday wins?']
SPOKEN = {'18': 'eighteen', '18th?': 'eighteenth?', '31': 'Thirty-one', '22': 'twenty-two', '27': 'Twenty-seven'}
T, caps, vo, t = [], [], [], .06
for i, text in enumerate(LINES):
    y, W, take = cut.line('birthday', i, text, 'N', 1); print(i, take['k'], take['ok'], f"{take['sec']}s", f"{take['mos']:.2f}", take['heard'])
    T.append(round(t, 3)); ws = iter(W); cards = []
    for card in CAPS[i].split('|'):
        cur = []
        for tok in card.split():
            w = next(ws); show = tok.lstrip('*'); said = SPOKEN.get(show, show); assert cut.norm(said) == cut.norm(w['w']), (tok, w['w'])
            cur.append(dict(w=show, t=round(t + w['t'], 3), hi=tok[0] == '*'))
        cards.append(cur)
    for a, c in enumerate(cards): caps.append(dict(t=0 if not caps else round(c[0]['t'] - .04, 3), e=round(cards[a + 1][0]['t'] - .04, 3) if a + 1 < len(cards) else round(t + len(y) / 24000 + GAP[i], 3), w=c))
    vo.append((t, cut.polish(y))); t += len(y) / 24000 + GAP[i]
caps[0].update(y=400, size=112); dur = round((t + .35) * 30) / 30; n = int(dur * SR); v = np.zeros(n)
for a, y in vo: k = int(a * SR); v[k:k + len(y)] += y[:n - k]
json.dump(dict(T=T, dur=dur, caps=caps, audio='birthday-sound.wav'), open(props, 'w'), indent=1)
mu, _ = librosa.load(f'{R}/voice/birthday-music/arcade.mp3', sr=SR, mono=False, duration=dur + 1); mu = mu[:, :n] / np.sqrt((mu ** 2).mean()) * .1
tt = np.arange(n) / SR; quiet = np.interp(tt, [0, .36, .5, T[2] - .4, T[2], T[6] - .1, T[6] + .2, T[7] - .1, T[7], dur], [1, 1, .16, .16, 1, 1, .3, .3, 1.05, 1.05]); mu = mu * quiet  # near silence at the wreck and in slow motion
fx = np.zeros(n)
def at(s, y, g=1.): a = int(s * SR); y = y[-a:] if a < 0 else y; a = max(0, a); fx[a:a + len(y)] += y[:max(0, n - a)] * g
e = drive(dur, .17); fx[:len(e)] += e[:n] * np.interp(tt[:len(e)], [0, .4, .9, T[2] - .4, T[2], dur], [1, 1, .15, .15, 1, 1])
B = .36
for s, y in [(0, X('tss', .4, .5)), (B, X('crash', 1.)), (B, thud(1.7)), (B, X('sub', .9)), (B + .1, X('crumple', .7)), (B + .15, X('skid3', .6, 1.2)), (B + .5, X('glass', .4)), (T[1] + .2, X('fail', .22)), (T[1] + .5, boing(.2)), (T[2] - 1.25, thud(1.2)), (T[2] - 1.25, X('crash', .5, .8)), (T[2] - 1.1, boing(.3)), (T[2] - .3, whoosh(.5, .8)), (T[2] - .05, X('rev3', .5)), (T[2], cheer(2.2, .2)),
             (T[3] - .3, whoosh(.45, .6)), (T[3] + .1, X('rev2', .5)), (T[3] + .1, ding(1318, .2)), (T[3] + 1.1, ding(1047, .18)), (T[4] - .1, whoosh(.3, .5)), (T[4] + .15, X('skid2', .8, 1.7)), (T[4] + .2, X('screech', .5)), (T[4] + .5, X('skid5', .5)), (T[4] + .6, X('yelp', .2, .5)),
             (T[5] - .2, whoosh(.4, .6)), (T[5] + .3, X('rev5', .8)), (T[5] + .5, whoosh(.8, .6)), (T[5] + 1.3, whoosh(.5, .5)), (T[5] + 2.6, spark(.3)), (T[6] - .1, X('scratch', .45, .7)), (T[7], X('cymbal', .4, 1.4)), (T[7] + .1, X('rev3', .5)),
             (T[8] - .1, whoosh(.5, .7)), (T[8], X('rev4', .8)), (T[8] + .3, cheer(1.9, .3)), (T[8] + 1.6, spark(.25)), (T[9], X('braam', .25, 1.2)), (dur - .5, X('tss', .4, .5))]: at(s, y)
for i in range(8): at(T[7] + 1 + i * .36, pop(.5)); at(T[7] + 1.05 + i * .36, whoosh(.3, .28))
en = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same'); k = int(.16 * SR); talk = np.convolve((en > .012).astype(float), np.ones(k) / k, 'same')
mu = mu * (.95 - .52 * talk); fx = np.tanh(fx / .5) * .5 * (1 - .5 * talk * (np.abs(tt - B - .4) > .5)); V = v * 1.75; mix = mu + fx * .62 + V
db = lambda a: 20 * np.log10(np.sqrt((V[en > .012] ** 2).mean()) / np.sqrt((a[..., en > .012] ** 2).mean())); print(f'{dur:.1f}s, voice over music {db(mu):.1f} dB, over music+effects {db(mu + fx * .62):.1f} dB')
sf.write(wav, (mix / np.abs(mix).max() * .97).T, SR); print('T', T)
