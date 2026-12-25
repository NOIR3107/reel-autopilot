#!/usr/bin/env python3
"""Birthday race with real votes (src/reels/Birthday2.jsx): captions on the words, voice + music + effects.
python3 tools/birthday2_make.py <folder with picks.json and 0.wav..9.wav> <props.json> <sound.wav>   (needs grandma/ sound tools and the workspace)"""
import json, os, sys, numpy as np, soundfile as sf, librosa
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = os.environ.get('GRANDMA', '/home/claude/ng')
src_dir, props, wav = map(os.path.abspath, sys.argv[1:4]); sys.path[:0] = [G, '/home/claude/voices']; os.chdir(G)
import cut; from slide import words
ns = {}; src = open('mix.py').read(); exec(src[:src.index('# cues:')], ns)
SR = ns['SR']; X, whoosh, pop, thud, spark, cheer, drive, boing, ding = (ns[k] for k in ('X', 'whoosh', 'pop', 'thud', 'spark', 'cheer', 'drive', 'boing', 'ding'))
P = json.load(open(f'{src_dir}/picks.json')); votes = json.load(open(f'{R}/data/birthday-counts.json'))['counts']; top, zero, back = 11, 14, 18
GAP = [.14, .10, .14, .12, .14, .10, .62, .30, .55, 0]
CAPS = ['Car 11 just got | a *ROCKET!', 'Because *you voted! | *Eleven got the most.', '*94 of you. | *One vote each!', '*Five, *six and *26 | are right behind!', 'But *nobody | picked *fourteen. | So fourteen gets... | *square *wheels.', 'And someone *begged us | to bring back *18.', '*Eighteen is *BACK!', 'Oh... | never mind.', 'And *eleven *WINS it!', 'Want that *rocket? | Comment your *birthday. | *One vote each!']
SPOKEN = {'11': 'eleven', '94': 'Ninety-four', '26': 'twenty-six', '18': 'eighteen.', '18.': 'eighteen.'}
T, caps, vo, t, at_ = [], [], [], .06, []
for i, text in enumerate(CAPS):
    q = P[str(i)]; W = words(q['text'], q['words'], q['sec']); T.append(round(t, 3)); at_.append([t + a for _, a in W]); ws = iter(W); cards = []
    for card in text.split('|'):
        cur = []
        for tok in card.split(): w, a = next(ws); show = tok.lstrip('*'); assert cut.norm(SPOKEN.get(show, show)) == cut.norm(w), (tok, w); cur.append(dict(w=show, t=round(t + a, 3), hi=tok[0] == '*'))
        cards.append(cur)
    for a, c in enumerate(cards): caps.append(dict(t=0 if not caps else round(c[0]['t'] - .04, 3), e=round(cards[a + 1][0]['t'] - .04, 3) if a + 1 < len(cards) else round(t + q['sec'] + min(.3, GAP[i]), 3), w=c))
    y, _ = sf.read(f'{src_dir}/{i}.wav'); y = cut.polish(y.astype(np.float32)); y = y / np.sqrt((y[np.abs(y) > .01] ** 2).mean()) * .13; vo.append((t, y)); t += q['sec'] + GAP[i]
for a, b in zip(caps, caps[1:]): a['e'] = min(a['e'], b['t'])
for c in caps[:2]: c.update(size=112)
wd = lambda i, w: at_[i][[''.join(cut.norm(x)) for x in P[str(i)]['text'].split()].index(w)]
Q = dict(square=round(wd(4, 'square') - .05, 3), wins=round(wd(8, 'wins') + .1, 3), bump=round(wd(9, 'comment') - .1, 3), three=[round(at_[3][k], 3) for k in (0, 1, 3)])
dur = round((t + .5) * 30) / 30; n = int(dur * SR); v = np.zeros(n); boom = T[7] - .42; B = .36
for a, y in vo: k = int(a * SR); v[k:k + len(y)] += y[:n - k]
json.dump(dict(T=T, W=Q, dur=dur, caps=caps, audio='birthday2-sound.wav', votes=votes, top=top, zero=zero, back=back, plea=['BRING BACK', '18 PLEASE!!']), open(props, 'w'), indent=1)
mu, _ = librosa.load(f'{R}/voice/birthday-music/arcade.mp3', sr=SR, mono=False, duration=dur + 1); mu = mu[:, :n] / np.sqrt((mu ** 2).mean()) * .1; tt = np.arange(n) / SR
mu = mu * np.interp(tt, [0, .34, .5, T[4] + .3, T[4] + .5, Q['square'] - .1, Q['square'], boom - .05, boom + .05, T[8] - .3, T[8]], [.7, .7, 1.1, 1, .2, .2, 1, 1, .05, .05, 1.15])
fx = np.zeros(n)
def at(s, y, g=1.): a = int(s * SR); y = y[-a:] if a < 0 else y; a = max(0, a); fx[a:a + len(y)] += y[:max(0, n - a)] * g
e = drive(dur, .15); fx[:len(e)] += e[:n]
for s, y in [(0, X('tss', .5, .5)), (B - .02, X('crash', .8)), (B, thud(1.8)), (B, X('sub', 1.)), (B, whoosh(1., 1.3)), (B + .05, X('rev4', .9)), (B + .1, X('skid3', .6, 1.2)), (B + .3, X('skid5', .4)), (T[2] - .25, whoosh(.5, .8)), (T[2] + .1, cheer(1.8, .2)), (T[3] - .25, whoosh(.45, .6)), (T[3], X('rev2', .5)),
             (T[4] - .2, whoosh(.3, .5)), (T[4] + .3, X('fail', .35)), (T[4] + .5, X('scratch', .3, .6)), (Q['square'], thud(1.2)), (Q['square'], boing(.5)), (T[5] - .25, whoosh(.35, .5)), (T[5] + .1, pop(.7)), (T[5] + .15, ding(1318, .2)), (T[6] - .15, whoosh(.6, .7)), (T[6] - .05, X('rev5', .9)), (T[6] + .2, cheer(1.1, .28)),
             (boom, X('crash', 1.)), (boom, thud(1.9)), (boom, X('sub', 1.)), (boom + .08, X('crumple', .7)), (boom + .35, X('glass', .5)), (T[7] + .5, X('fail', .3)), (T[8] - .3, whoosh(.5, .7)), (T[8] - .1, X('rev3', .7)), (Q['wins'], X('cymbal', .5, 1.4)), (Q['wins'], cheer(2.6, .4)), (Q['wins'] + .1, spark(.3)), (T[9], whoosh(.4, .6)), (dur - .7, X('tss', .5, .7))]: at(s, y)
for i in range(votes[str(top)]): at(T[1] + .12 + i * .17, pop(.55)); at(T[1] + .12 + i * .17, ding(784 * 2 ** (i / 7), .1))
for i in range(30): at(T[2] + .3 + i * .03, pop(.14))
for s in Q['three']: at(s, pop(.5)); at(s, ding(1047, .12))
for i in range(int((T[5] - Q['square']) / .285)): at(Q['square'] + .12 + i * .285, thud(.45)); at(Q['square'] + .12 + i * .285, boing(.12))
for i in range(8): at(Q['bump'] + i * .22, pop(.5)); at(Q['bump'] + .05 + i * .22, whoosh(.3, .25))
en = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same'); k = int(.16 * SR); talk = np.convolve((en > .012).astype(float), np.ones(k) / k, 'same')
mu = mu * (.95 - .55 * talk); fx = np.tanh(fx / .5) * .5 * (1 - .52 * talk * (np.abs(tt - B - .3) > .35)); V = v * 1.75; mix = mu + fx * .62 + V
db = lambda a: 20 * np.log10(np.sqrt((V[en > .012] ** 2).mean()) / np.sqrt((a[..., en > .012] ** 2).mean())); print(f'{dur:.1f}s, voice over music {db(mu):.1f} dB, over music+effects {db(mu + fx * .62):.1f} dB'); print('T', T, 'W', Q)
sf.write(wav, (mix / np.abs(mix).max() * .97).T, SR)
