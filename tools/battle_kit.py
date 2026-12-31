"""Shared by the comment-driven reels (months_make.py, names_make.py): captions on the words, voice, music, effect sounds, the final mix. Runs in the workspace (needs grandma/ sound tools)."""
import json, os, sys, numpy as np, soundfile as sf, librosa
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = os.environ.get('GRANDMA', '/home/claude/ng'); sys.path[:0] = [G, '/home/claude/voices']
HERE = os.getcwd(); os.chdir(G); import cut; from slide import words
_ns = {}; _s = open('mix.py').read(); exec(_s[:_s.index('# cues:')], _ns); os.chdir(HERE)
SR = _ns['SR']; X_, whoosh, pop, thud, spark, cheer, drive, boing, ding = (_ns[k] for k in ('X', 'whoosh', 'pop', 'thud', 'spark', 'cheer', 'drive', 'boing', 'ding'))
_drive = drive
def drive(*a, **k): os.chdir(G); y = _drive(*a, **k); os.chdir(HERE); return y
def X(*a, **k): os.chdir(G); y = X_(*a, **k); os.chdir(HERE); return y
def M(k, g, d=None, rate=1.): # recorded sounds (CC0) in voice/letters-sfx
    y, _ = librosa.load(f'{R}/voice/letters-sfx/{k}.mp3', sr=int(SR / rate)); y = y / np.abs(y).max() * g; y = y[:int(d * SR)] if d else y; n = min(len(y), int(.05 * SR)); y[-n:] *= np.linspace(1, 0, n); return y
class Reel:
    def __init__(s, src, caps, gap, y=330, size=92, tail=.12, start=.04):
        s.P = json.load(open(f'{src}/picks.json')); s.T, s.caps, s.vo, s.at_ = [], [], [], []; t = start
        for i, text in enumerate(caps):
            q = s.P[str(i)]; W = words(q['text'], q['words'], q['sec']); s.T.append(round(t, 3)); s.at_.append([t + a for _, a in W]); ws = iter(W); cards = []
            for card in text.split('|'): # '|' starts a new card, '*' marks a highlighted word
                cur = []
                for tok in card.split(): # '148~3' shows 148 while three words are spoken
                    show, _, many = tok.lstrip('*').partition('~'); w, a = next(ws); assert many or cut.norm(show) == cut.norm(w), (tok, w); [next(ws) for _ in range(int(many or 1) - 1)]; cur.append(dict(w=show, t=round(t + a, 3), hi=tok[0] == '*'))
                cards.append(cur)
            for a, c in enumerate(cards): s.caps.append(dict(t=0 if not s.caps else round(c[0]['t'] - .04, 3), e=round(cards[a + 1][0]['t'] - .04, 3) if a + 1 < len(cards) else round(t + q['sec'] + min(.3, gap[i]), 3), w=c, y=y, size=size))
            v, _ = sf.read(f'{src}/{i}.wav'); v = cut.polish(v.astype(np.float32)); v = v / np.sqrt((v[np.abs(v) > .01] ** 2).mean()) * .13; s.vo.append((t, v)); t += q['sec'] + gap[i]
        for a, b in zip(s.caps, s.caps[1:]): a['e'] = min(a['e'], b['t'])
        for w in s.caps[0]['w']: w['t'] = 0.
        s.dur = round((t + tail) * 30) / 30; s.n = int(s.dur * SR); s.tt = np.arange(s.n) / SR; s.fx = np.zeros(s.n)
    def wd(s, i, w, nth=0): k = [''.join(cut.norm(x)) for x in s.P[str(i)]['text'].split()]; return round(s.at_[i][[j for j, x in enumerate(k) if x == w][nth]], 3)
    def at(s, t, y, g=1.): a = int(t * SR); y = y[-a:] if a < 0 else y; a = max(0, a); s.fx[a:a + len(y)] += y[:max(0, s.n - a)] * g
    def mix(s, wav, music, loud, track='birthday-music/arcade.mp3', again=None): # again: where the 60 s track starts over, in a quiet moment. music: [[second, level]...]; loud: moments whose effects stay loud under the voice
        n = s.n; v = np.zeros(n)
        for a, y in s.vo: k = int(a * SR); v[k:k + len(y)] += y[:n - k]
        mu, _ = librosa.load(f'{R}/voice/{track}', sr=SR, mono=False, duration=s.dur + 1); mu = mu if again is None else np.concatenate([mu[:, :int(again * SR)], mu], 1); mu = mu[:, :n] / np.sqrt((mu ** 2).mean()) * .1 * np.interp(s.tt, *zip(*music))
        en = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same'); k = int(.16 * SR); talk = np.convolve((en > .012).astype(float), np.ones(k) / k, 'same'); free = np.min([np.abs(s.tt - q - .15) for q in loud], 0) < .3
        mu = mu * (.95 - .55 * talk); fx = np.tanh(s.fx / .5) * .5 * (1 - .52 * talk * ~free); V = v * 1.75; m = mu + fx * .62 + V
        db = lambda a: 20 * np.log10(np.sqrt((V[en > .012] ** 2).mean()) / np.sqrt((a[..., en > .012] ** 2).mean())); print(f'{s.dur:.1f}s, voice over music {db(mu):.1f} dB, over music+effects {db(mu + fx * .62):.1f} dB'); print('T', s.T)
        sf.write(wav, (m / np.abs(m).max() * .97).T, SR)
