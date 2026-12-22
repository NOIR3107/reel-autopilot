"""Soundtrack, 120 BPM, cues in reel seconds. python3 sound.py reel|story"""
import sys, numpy as np; sys.path.insert(0, '/root/reel-autopilot/tools')
from synth import *
S = sys.argv[1]; D = 33.5; hz = lambda n: 440 * 2 ** ((n - 69) / 12); r = np.random.default_rng(3)
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x * d)
def noise(s): return r.standard_normal(int(SR * s))
def saw(f, sec, k=5): x = t(sec); return sum(2 * np.mod(f * (1 + .006 * (i - k // 2)) * x + r.random(), 1) - 1 for i in range(k)) / k
def stab(ns, sec, cut=2600, g=.2): y = sum(saw(hz(n), sec) for n in ns); return filt(y, 'lowpass', cut) * env(int(SR * sec), .004, 3.2) * g
def bass(n, sec, g=.42): x = t(sec); return np.tanh(1.8 * (np.sin(2 * np.pi * hz(n) * x) + .3 * np.sin(4 * np.pi * hz(n) * x))) * np.minimum(1, x / .005) * np.minimum(1, (sec - x) / .03) * g
def bell(n, g=.2): x = t(1.1); f = hz(n); return (np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * 2 * f * x) * np.exp(-x * 5) + .25 * np.sin(2 * np.pi * 3.01 * f * x) * np.exp(-x * 9)) * np.exp(-x * 4.5) * g
def blip(f, g=.2): x = t(.09); return np.sin(2 * np.pi * np.cumsum(f * (1 + .6 * x / .09)) / SR) * np.exp(-x * 38) * g
def boom(g=.9): x = t(1.6); return (np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-x * 22)) / SR) * np.exp(-x * 2.6) + filt(noise(1.6), 'lowpass', 1800) * np.exp(-x * 9) * .5) * g
def rise(sec, g=.3): x = t(sec); n = noise(sec); lo = filt(n, 'highpass', 900); hi = filt(n, 'highpass', 4500); k = (x / sec); tone = np.sin(2 * np.pi * np.cumsum(180 * 2 ** (k * 2.4)) / SR); return ((lo * (1 - k) + hi * k) * .5 + tone * .25) * k ** 2 * g
def cheer(sec, a=.35, g=.5):                                                    # many little voices going "aaah" + clapping air
    x = t(sec); y = np.zeros(len(x))
    for _ in range(70): f = r.uniform(170, 520) * (1 + .12 * np.sin(np.pi * np.clip((x - r.uniform(0, .5)) / 1.4, 0, 1)) + .012 * np.sin(2 * np.pi * r.uniform(4, 7) * x)); y += (2 * np.mod(np.cumsum(f) / SR + r.random(), 1) - 1) * (.5 + .5 * np.sin(2 * np.pi * r.uniform(.3, 1.2) * x + r.uniform(0, 6)))
    y = filt(y / 9, 'bandpass', [600, 1500]) + .5 * filt(y / 9, 'bandpass', [2300, 3200]) + .55 * filt(noise(sec), 'bandpass', [900, 5000]) * .5; return y * np.minimum(1, x / a) * np.minimum(1, (sec - x) / (sec * .5)) * g
class M2(Mix): pass
m = M2(D); beat = .5; CH = [[57, 60, 64, 69], [53, 57, 60, 65], [60, 64, 67, 72], [55, 59, 62, 67]]; BS = [33, 29, 36, 31]
dk = np.ones(m.n)                                                               # sidechain
def kk(at, g=.8):
    m.place(kick() * g, at); i = int(at * SR); x = np.arange(int(.28 * SR)) / .28 / SR; j = min(m.n, i + len(x)); dk[i:j] = np.minimum(dk[i:j], (.25 + .75 * x ** 1.2)[:j - i])
b = Mix(D)                                                                       # musical bus, ducked by the kick
def music(a, z, lvl, st=0):
    for q in range(int((z - a) / beat + .01)):
        at = a + q * beat; c = int((at - st) // 2) % 4; ins = (at - st) % 2
        if lvl >= 1: kk(at, .55 + .1 * lvl)
        if lvl >= 2 and q % 2: m.place(clap() * .8, at)
        if lvl >= 2: m.place(hat(True) * .5, at + .25)
        if lvl >= 3: [m.place(hat() * .5, at + k * .125, pan=.2 * (-1) ** k) for k in range(4)]
        if lvl >= 2: b.place(bass(BS[c] + (12 if q % 4 == 3 else 0), .22), at + .25); b.place(bass(BS[c], .2, .3), at)
        for k in ([0, .25] if q % 4 in (0, 3) else [.25]):
            if lvl >= 3: b.place(stab([n + 12 * (i == 0) for i, n in enumerate(CH[c])], .42, 4200, .17), at + k, pan=.12)
            elif lvl >= 1: b.place(stab(CH[c][:3], .3, 1000 + 500 * lvl, .15), at + k)
        for k in (0, .25): b.place(bell(CH[c][int(q * 2 + k * 4) % 4] + 12, .05 + .02 * lvl), at + k, pan=-.25 if k else .25)
def swarm(a, sec, n, g):
    for u in np.sort(r.random(min(n, 420))) : m.place(blip(500 * 2 ** (u * 1.6 + r.uniform(-.15, .15)), g), a + u * sec, pan=r.uniform(-.7, .7))
if S == 'reel':
    for q, n in enumerate([69, 72, 76, 72, 69, 72]): b.place(bell(n, .16), q * .5)
    m.place(pop(500, 1000, .5), .45); m.place(pop(700, 1300, .35), .9); m.place(rise(1.0, .22), 2.0)
    for a, n, g in ((3, 60, .16), (5, 180, .10), (7, 300, .07)): m.place(boom(.5 + (a - 3) * .07), a); swarm(a + .1, .8, n, g); m.place(whoosh(.8) * .7, a - .1)
    music(3, 5, 1, 3); music(5, 7, 2, 3); music(7, 9, 2, 3); m.place(rise(1.9, .55), 8.95); swarm(9.1, 1.7, 420, .07)
    for k in range(14): m.place(clap() * (.25 + .04 * k), 9 + 1.75 * (1 - (1 - k / 14) ** 1.6))
    m.place(boom(1.1), 11.0); m.place(cheer(3.2, .15, .5), 11.0); music(11, 14, 3, 11); m.place(pop(600, 1400, .6), 11.6)
    m.place(whoosh(1.4) * 1.3, 13.9); m.place(rise(1.0, .3), 14.0); m.place(boom(.9), 15.0); music(15, 18, 3, 15); m.place(cheer(3.6, .6, .55), 14.6); m.place(pop(700, 1500, .5), 16.3)
    x = t(3.7); T = 18 + x; k = np.interp(T, [18, 18.7, 19.3, 20.8, 21.3, 21.7], [0, .05, .4, 1, .6, 0]); n = noise(3.7); w = sum(filt(n, 'bandpass', [c, c * 2.2]) * np.clip(1 - abs(k - z) * 3, 0, 1) for c, z in ((250, .1), (700, .4), (1500, .7), (2600, 1.)))
    m.place(w * k * .55 + np.sin(2 * np.pi * np.cumsum(70 + 330 * k) / SR) * k * .16, 18)
    for q in range(8): at = 18 + q * .5; kk(at, .45) if q < 7 else None; b.place(bell(CH[1][q % 4] + 12, .09), at)
    at = 19.; 
    while at < 21.5: m.place(tick(True) * .5, at); at += .16 - .11 * min(1, (at - 19) / 1.6)
    m.place(thud() * 1.1, 21.7); m.place(bell(84, .2), 21.0)
    for q, at in enumerate([22.05, 22.5, 23., 23.35, 23.5, 23.62, 23.7]): m.place(pop(520 + 60 * q, 980 + 90 * q, .55), at); m.place(tick(q % 2 == 0), at)
    at = 23.75
    while at < 25.1: m.place(tick(int(at * 40) % 2 == 0) * .8, at); m.place(blip(700 + 700 * (at - 23.75), .06), at); at += .04
    m.place(rise(1.4, .4), 23.75); m.place(bell(76, .3), 25.12); m.place(bell(81, .3), 25.24); m.place(pop(600, 1200, .5), 25.45)
    m.place(whoosh(1.2) * 1.2, 26.0); swarm(26.1, 1.1, 380, .06); m.place(rise(1.3, .3), 26.0); m.place(boom(1.1), 27.3); m.place(cheer(3.6, .2, .6), 27.3); music(27.5, 31.5, 3, 27.5); m.place(whoosh(1.5) * 1.3, 29.3)
    m.place(pop(500, 1100, .5), 30.4); m.place(pop(700, 1600, .7), 30.8); m.place(boom(.7), 31.5); b.place(stab([57, 60, 64, 69, 72, 76], 2., 3000, .16), 31.5)
    for q, n in enumerate([81, 84, 88]): m.place(bell(n, .2), 31.5 + q * .125)
    end = D
else:
    m.place(rise(1.1, .3), 0); swarm(1.05, 1.6, 420, .07); music(0, 2, 2, 0); m.place(boom(1.), 3.); music(3, 4.5, 3, 3); m.place(cheer(2., .15, .5), 3.); m.place(whoosh(1.2) * 1.2, 4.4); swarm(4.5, 1.1, 380, .06); m.place(boom(1.), 5.6); m.place(cheer(3.2, .2, .55), 5.6); music(5.5, 8, 3, 5.5); b.place(stab([57, 60, 64, 69, 72], 1., 3000, .16), 8.); m.place(bell(81, .2), 8.); end = 9.
m.L += b.L * dk; m.R += b.R * dk; m.L = m.L[:int(end * SR)]; m.R = m.R[:int(end * SR)]; m.n = len(m.L)
pk = max(abs(m.L).max(), abs(m.R).max()); m.L = np.tanh(m.L / pk * 1.9) * .8; m.R = np.tanh(m.R / pk * 1.9) * .8
from scipy.io import wavfile
y = np.stack([m.L, m.R], 1); f_ = int(.35 * SR); y[-f_:] *= np.linspace(1, 0, f_)[:, None]; wavfile.write(f'{S}.wav', SR, (y * 32767).astype(np.int16)); print(S, y.shape, [round(float(np.sqrt((y[i:i + SR * 2] ** 2).mean())), 3) for i in range(0, len(y), SR * 2)])
