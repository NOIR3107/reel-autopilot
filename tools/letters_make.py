#!/usr/bin/env python3
"""Letter race (src/reels/Letters.jsx): captions on the words, voice + music + effects.
python3 tools/letters_make.py <folder with picks.json and 0.wav..9.wav> <props.json> <sound.wav>   (needs grandma/ sound tools and the workspace)"""
import json, os, sys, numpy as np, soundfile as sf, librosa
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = os.environ.get('GRANDMA', '/home/claude/ng')
src_dir, props, wav = map(os.path.abspath, sys.argv[1:4]); sys.path[:0] = [G, '/home/claude/voices']; os.chdir(G)
import cut; from slide import words
ns = {}; src = open('mix.py').read(); exec(src[:src.index('# cues:')], ns)
SR = ns['SR']; X, whoosh, pop, thud, spark, cheer, drive, boing, ding = (ns[k] for k in ('X', 'whoosh', 'pop', 'thud', 'spark', 'cheer', 'drive', 'boing', 'ding'))
def M(k, g, d=None, rate=1.): # recorded monster sounds (CC0)
    y, _ = librosa.load(f'{R}/voice/letters-sfx/{k}.mp3', sr=int(SR / rate)); y = y / np.abs(y).max() * g; y = y[:int(d * SR)] if d else y; n = min(len(y), int(.05 * SR)); y[-n:] *= np.linspace(1, 0, n); return y
P = json.load(open(f'{src_dir}/picks.json')); B = .36
GAP = [.10, .12, .12, .14, .10, .16, .10, .42, .12, 0]
CAPS = ['Car M just got | *EATEN!', 'If your *name starts | with *M... | I am so *sorry.', 'Every car is the | *first *letter of a name. | Find *yours!', 'And *that *thing eats | whoever comes *last!', "Right now, | that's *K. | *Go, *K, *go!", 'K got *away!',
        "Wait. | So who's *last now?", 'Oh no. | Not *Q!', 'Next race, it hunts | a letter *nobody | voted for.', "So *comment *your | *letter. | *Save it! | Or you'll end | up like..."]
CAPS[0] = 'Car M just got *EATEN!'
T, caps, vo, t, at_ = [], [], [], .04, []
for i, text in enumerate(CAPS):
    q = P[str(i)]; W = words(q['text'], q['words'], q['sec']); T.append(round(t, 3)); at_.append([t + a for _, a in W]); ws = iter(W); cards = []
    for card in text.split('|'):
        cur = []
        for tok in card.split(): w, a = next(ws); show = tok.lstrip('*'); assert cut.norm(show) == cut.norm(w), (tok, w); cur.append(dict(w=show, t=round(t + a, 3), hi=tok[0] == '*'))
        cards.append(cur)
    for a, c in enumerate(cards): caps.append(dict(t=0 if not caps else round(c[0]['t'] - .04, 3), e=round(cards[a + 1][0]['t'] - .04, 3) if a + 1 < len(cards) else round(t + q['sec'] + min(.3, GAP[i]), 3), w=c))
    y, _ = sf.read(f'{src_dir}/{i}.wav'); y = cut.polish(y.astype(np.float32)); y = y / np.sqrt((y[np.abs(y) > .01] ** 2).mean()) * .13; vo.append((t, y)); t += q['sec'] + GAP[i]
for a, b in zip(caps, caps[1:]): a['e'] = min(a['e'], b['t'])
for c in caps: c.update(y=1440, size=92)  # on the monster's plain back, above Instagram's own buttons
caps[0].update(size=116, y=330); caps[0]['w'][-1]['t'] = 0.0
wd = lambda i, w: at_[i][[''.join(cut.norm(x)) for x in P[str(i)]['text'].split()].index(w)]
bump = wd(9, 'comment') + .05; dur = round((t + .12) * 30) / 30
W = dict(eat=round(T[8] - .34, 3), burp=round(wd(9, 'or') - .1, 3), bump=[round(bump + i * .2, 3) for i in range(7)], who=[ord(c) - 65 for c in 'ASJRDTL'])
json.dump(dict(T=T, W=W, dur=dur, caps=caps, audio='letters-sound.wav', prey='MKQ', tags=[[c, '?'] for c in 'XZUVYWIOE'], said=['A', 'S 🙏', 'J!!', 'R', 'D', 'save T 😭', 'L']), open(props, 'w'), indent=1)
n = int(dur * SR); v = np.zeros(n); tt = np.arange(n) / SR; boost = T[5] + .02
for a, y in vo: k = int(a * SR); v[k:k + len(y)] += y[:n - k]
mu, _ = librosa.load(f'{R}/voice/birthday-music/arcade.mp3', sr=SR, mono=False, duration=dur + 1); mu = mu[:, :n] / np.sqrt((mu ** 2).mean()) * .1
mu = mu * np.interp(tt, [0, B - .02, B, B + .5, T[2] - .3, T[2], T[6] - .1, T[6] + .1, W['eat'] + .5, W['eat'] + .8, W['burp'] - .1, W['burp'], dur], [.12, .12, 1.1, .45, .45, 1.1, 1.1, .12, .12, .9, 1, .5, .5])
fx = np.zeros(n)
def at(s, y, g=1.): a = int(s * SR); y = y[-a:] if a < 0 else y; a = max(0, a); fx[a:a + len(y)] += y[:max(0, n - a)] * g
e = drive(dur, .13); fx[:len(e)] += e[:n] * np.interp(tt[:len(e)], [0, B - .02, B], [.25, .25, 1])
bite = lambda s, g=1.: [at(s - .05, M('wood_chop-1', .9 * g, .4)), at(s, thud(1.9 * g)), at(s, X('sub', 1. * g)), at(s + .03, M('eat-1', .8 * g)), at(s + .06, X('crumple', .8 * g)), at(s + .3, X('glass', .35 * g))]
bite(B); bite(W['eat'], 1.1); [at(BB + .55 + i * .45, thud(.7)) or at(BB + .55 + i * .45, boing(.1)) for BB, k in ((B + .4, 6), (W['eat'] + .2, 3)) for i in range(k)]; at(B + 1.25, pop(.6)); at(W['eat'] + 1.05, pop(.6))
for i in range(4): at(B + .55 + i * .285, M(['eat-2', 'eat-3'][i % 2], .35, .3)); at(W['eat'] + .5 + i * .285, M(['eat-3', 'eat-2'][i % 2], .35, .3))
for s, y in [(T[1] + 1.9, X('fail', .25)), (T[2] - .3, whoosh(.5, .7)), (T[3] - .2, whoosh(.45, .6)), (T[3] + .05, M('roar-1', 1.1, 2.0)), (T[4] - .1, X('screech', .35)), (boost, X('rev4', .9)), (boost, whoosh(.7, 1.)), (boost + .16, M('wood_chop-1', .7, .3)), (boost + .35, cheer(1.3, .3)), (boost + .4, ding(1318, .2)),
             (T[6] - .05, X('scratch', .4, .6)), (T[7] - .5, M('roar-4', .5)), (T[7] - .35, M('zombie-2', .45, 1.2, .8)), (T[8] + 1.2, whoosh(.5, .6)), (T[8] + .35, M('zombie-3', .3)), (T[9] - .05, whoosh(.3, .4)), (W['burp'] - .02, M('frog-2', 1.2, None, .62)), (W['burp'], pop(.6)), (W['burp'] + .05, X('cork', .5)), (W['burp'] + .3, whoosh(.5, .5)), (dur - .5, M('roar-5', .5, .5))]: at(s, y)
q = T[4] + .75
while q < T[5] - .3: at(q - .03, M('wood_chop-1', .55, .25)); at(q, M('twig_snap-1', .4)); at(q, thud(.6)); q += .62
for i in range(26): at(T[2] + .2 + i / 12, ding(523 * 2 ** (i / 26), .05))
for i in range(9): at(T[8] + 1.35 + i * .13, pop(.3))
for s in W['bump']: at(s, pop(.5)); at(s + .04, whoosh(.3, .25))
for i in range(int((T[7] - .45 - T[6] - .1) / .24)): at(T[6] + .1 + i * .24, pop(.45))
en = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same'); k = int(.16 * SR); talk = np.convolve((en > .012).astype(float), np.ones(k) / k, 'same')
free = np.minimum(np.abs(tt - B - .15), np.abs(tt - W['eat'] - .15)) < .3  # the bites stay loud
mu = mu * (.95 - .55 * talk); fx = np.tanh(fx / .5) * .5 * (1 - .52 * talk * ~free); V = v * 1.75; mix = mu + fx * .62 + V
db = lambda a: 20 * np.log10(np.sqrt((V[en > .012] ** 2).mean()) / np.sqrt((a[..., en > .012] ** 2).mean())); print(f'{dur:.1f}s, voice over music {db(mu):.1f} dB, over music+effects {db(mu + fx * .62):.1f} dB'); print('T', T, 'W', W)
sf.write(wav, (mix / np.abs(mix).max() * .97).T, SR)
