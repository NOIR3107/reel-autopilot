"""Voice + music + effects for an episode.  mix.py <ep> -> mix<ep>.wav"""
import sys, json, re, os, numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt, sosfiltfilt
SR = 48000; rg = np.random.default_rng(5); P = 2 * np.pi
t = lambda s: np.arange(int(SR * s)) / SR
nz = lambda s: rg.standard_normal(int(SR * s))
def flt(x, k, f, o=2): return sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
def swp(f): return np.sin(P * np.cumsum(f) / SR)
def mov(x, f0, f1, q=.35):                                                    # noise through a moving band
    n = len(x); out = np.zeros(n); H = 1024; w = np.hanning(2 * H)
    for i in range(0, n - 2 * H, H): c = f0 * (f1 / f0) ** (i / n); out[i:i + 2 * H] += sosfilt(butter(2, [c * (1 - q), min(c * (1 + q), 22000)], 'bandpass', fs=SR, output='sos'), x[i:i + 2 * H] * w)
    return out
S = {}
def whoosh(s=.34, g=.5): x = t(s); return mov(nz(s), 500, 3200) * np.sin(np.pi * x / s) ** 2 * g
def pop(g=.5): x = t(.09); return swp(420 + 900 * x / .09) * np.exp(-x * 38) * g
def boing(g=.4): x = t(.55); return swp(170 + 120 * np.exp(-x * 5) + 45 * np.sin(P * 17 * x) * np.exp(-x * 4)) * np.exp(-x * 5.5) * g
def thud(g=.8): x = t(.5); return (swp(48 + 90 * np.exp(-x * 30)) * np.exp(-x * 8) + flt(nz(.5), 'lowpass', 900) * np.exp(-x * 26) * .5) * g
def ding(f=1318, g=.3): x = t(1.2); return sum(a * np.sin(P * f * m * x) * np.exp(-x * d) for m, a, d in ((1, 1, 4), (2.76, .5, 7), (5.4, .25, 12))) * g
def tick(g=.25): x = t(.03); return flt(nz(.03), 'bandpass', [1800, 5000]) * np.exp(-x * 160) * g * 2
def bellring(s=1.1, g=.3): x = t(s); a = np.sin(P * 1180 * x) + .6 * np.sin(P * 1890 * x) + .4 * np.sin(P * 3150 * x); k = (np.mod(x * 19, 1)); return a * np.exp(-k * 3) * np.minimum(1, (s - x) / .15) * g * .5
def phone(s=.62, g=.3): x = t(s); a = np.sin(P * 1050 * x) + np.sin(P * 1330 * x) + .3 * np.sin(P * 3300 * x); return a * np.exp(-np.mod(x * 22, 1) * 2.5) * np.minimum(1, x / .01) * np.minimum(1, (s - x) / .06) * g * .4
def cell(g=.2): x = t(.6); f = np.where(np.mod(x, .15) < .075, 988, 1319); return np.sign(np.sin(P * np.cumsum(f) / SR)) * .4 * np.minimum(1, (.6 - x) / .04) * g
def siren(s, g=.12): x = t(s); f = 720 + 300 * np.sin(P * .62 * x - 1.2); y = flt(np.tanh(2 * swp(f)), 'lowpass', 2600); return y * np.minimum(1, x / .2) * np.minimum(1, (s - x) / .3) * g
def skid(s=.7, g=.28): x = t(s); f = 880 + 160 * np.sin(P * 7 * x) - 260 * x / s; return (np.tanh(3 * swp(f)) * .35 + mov(nz(s), 2400, 1500, .2) * 1.2) * np.sin(np.pi * np.minimum(1, x / s)) ** .7 * g
def engine(s, g=.16): x = t(s); f = 62 + 22 * np.minimum(1, x) + 5 * np.sin(P * 3 * x); y = np.tanh(3 * (np.mod(np.cumsum(f) / SR, 1) - .5) + np.sin(P * np.cumsum(f * .5) / SR)); return flt(y, 'lowpass', 520) * np.minimum(1, x / .15) * np.minimum(1, (s - x) / .3) * g
def steps(n, dt=.09, g=.35, f=210): out = np.zeros(int(SR * (n * dt + .1))); [out.__setitem__(slice(int(i * dt * SR), int(i * dt * SR) + len(q)), out[int(i * dt * SR):int(i * dt * SR) + len(q)] + q) for i in range(n) for q in [swp((f * (1 + .25 * (i % 2))) * np.exp(-t(.06) * 9)) * np.exp(-t(.06) * 55) * g]]; return out
def zipup(g=.3): x = t(.28); return swp(300 * (5 ** (x / .28))) * np.sin(np.pi * x / .28) * g
def zipdn(g=.3): x = t(.45); return swp(1100 * (.18 ** (x / .45))) * np.sin(np.pi * x / .45) ** .6 * g
def spark(g=.18): out = np.zeros(int(SR * .9)); [out.__setitem__(slice(a, a + len(q)), out[a:a + len(q)] + q) for i, n in enumerate((2093, 2637, 3136, 4186)) for a in [int(i * .055 * SR)] for q in [np.sin(P * n * t(.6)) * np.exp(-t(.6) * 8) * g]]; return out
def crash(g=.55): x = t(.9); y = flt(nz(.9), 'highpass', 2500) * np.exp(-x * 9) * .6; [y.__setitem__(slice(a, None), y[a:] + (np.sin(P * f * t(.9)) * np.exp(-t(.9) * 14))[:len(y) - a] * .3) for f in rg.uniform(2200, 7800, 14) for a in [int(rg.uniform(0, .28) * SR)]]; return y * g
def wood(g=.8): x = t(.35); return (flt(nz(.35), 'bandpass', [180, 1500]) * np.exp(-x * 24) * 1.4 + swp(150 * np.exp(-x * 6)) * np.exp(-x * 14)) * g
def scratch(g=.25): x = t(.5); return mov(nz(.5), 1600, 3000, .3) * np.abs(np.sin(P * 5 * x)) * g
def pen(s=.5, g=.16): x = t(s); return flt(nz(s), 'bandpass', [2500, 7000]) * np.abs(np.sin(P * 6.5 * x)) ** 2 * g
def steam(s=.9, g=.3): x = t(s); return (flt(nz(s), 'highpass', 3000) * .5 + swp(1700 + 500 * x) * .25) * np.minimum(1, x / .05) * np.minimum(1, (s - x) / .3) * g
def stampv(g=.9): return np.pad(thud(g), (0, 1)) + 0
def heart(g=.5): out = np.zeros(int(SR * .6)); a = thud(g)[:int(.25 * SR)]; out[:len(a)] += a; b = int(.24 * SR); out[b:b + len(a)] += a * .7; return out
def crickets(s=1.4, g=.05): x = t(s); return np.sin(P * 4300 * x) * (np.mod(x * 2.1, 1) < .4) * np.abs(np.sin(P * 27 * x)) * g
def wind(s, g=.12): x = t(s); return flt(nz(s), 'bandpass', [250, 900]) * (.6 + .4 * np.sin(P * .5 * x)) * np.minimum(1, x / .4) * np.minimum(1, (s - x) / .5) * g
def gasp(n=8, g=.3): x = t(.4); y = mov(nz(.4), 900, 2400, .35) * np.sin(np.pi * x / .4) ** .8; return y * g
def cheer(s=1.3, g=.28): x = t(s); y = sum(np.tanh(2 * swp(f * (1 + .02 * np.sin(P * rg.uniform(4, 7) * x + rg.uniform(0, 6))) * np.ones_like(x))) for f in rg.uniform(260, 620, 16)) / 16; y = flt(y, 'bandpass', [500, 2600]) + flt(nz(s), 'bandpass', [900, 4000]) * .3; return y * np.minimum(1, x / .12) * np.minimum(1, (s - x) / .5) * g * 2
def sting(g=.4): x = t(.9); return sum(np.tanh(2.2 * np.sin(P * f * x) + .4 * np.sin(P * 2 * f * x)) for f in (146.8, 174.6, 207.7)) / 3 * np.exp(-x * 4.5) * g
def shutter(g=.5): x = t(.4); return flt(nz(.4), 'bandpass', [400, 3000]) * (np.mod(x * 42, 1) < .4) * (.4 + x) * g
def glass(g=.3): return crash(g)
def clink(g=.25): x = t(.5); return (np.sin(P * 2900 * x) + .6 * np.sin(P * 4700 * x)) * np.exp(-x * 13) * g
def munch(s=1., g=.4): x = t(s); return flt(nz(s), 'bandpass', [700, 3600]) * np.exp(-np.mod(x * 4.3, 1) * 7) * g
def buzz(s=.8, g=.2): x = t(s); return np.sign(np.sin(P * 110 * x)) * .3 * np.exp(-x * 3) * g
BANK = {}
def X(k, g=.3, d=None, rate=1., a=0., loop=0):
    if k not in BANK: y, _ = librosa.load(f'sfx/{k}.ogg', sr=SR); e = np.sqrt(np.convolve(y ** 2, np.ones(2400) / 2400, 'same')); BANK[k] = y / max(np.percentile(e, 90), .4 * np.abs(y).max() / 3)
    y = BANK[k][int(a * SR):]
    if rate != 1: y = np.interp(np.arange(0, len(y) - 1, rate), np.arange(len(y)), y)
    if loop: f = int(.04 * SR); o = y; m = o[f:-f]; w = np.linspace(0, 1, f); seg = np.r_[o[-f:] * (1 - w) + o[:f] * w, m]; y = np.tile(seg, int(d * SR / len(seg)) + 2)
    y = y[:int(d * SR)] if d else y; y = y.copy(); n = min(len(y) // 3, int(.06 * SR)); y[-n:] *= np.linspace(1, 0, n); m = int(.004 * SR); y[:m] *= np.linspace(0, 1, m); return y * g * .5
def drive(s, g=.22, up=0): y = X('engine', g, s, .9, loop=1); return y * np.minimum(1, np.arange(len(y)) / (.1 * SR)) * (1 if not up else np.linspace(.6, 1.2, len(y)))
def cops(s, g=.13): y = X('yelp', g, s, 1., .33, loop=1); return y * np.minimum(1, np.arange(len(y)) / (.3 * SR)) * np.minimum(1, np.arange(len(y))[::-1] / (.3 * SR))
# cues: shot -> [(time, sound)], w(line, word[, nth]) is when a word is said, D the shot length
CUE = {1: dict(
 chase=lambda w, D: [(0, drive(D, .30)), (0, X('rev3', .4)), (.05, X('skid2', .75, 1.9)), (.10, X('screech', .35)), (.55, X('skid4', .40)), (.9, X('skid5', .45)), (w(0, 'grandma') + .42, X('skid9', .5)), (.5, cops(D - .5, .20)), (D - .55, X('skid3', .55, .6)), (w(0, 'six'), sting(.3))],
 bullet=lambda w, D: [(0, drive(1.2, .3)), (0, cops(1.1, .12)), (0, X('gun', .85)), (.12, X('rico', .45)), (.42, X('screech', .5)), (.48, X('rewind', .4, rate=.6)), (.5, whoosh(.5)), (w(0, 'looked') + .1, boing(.25)), (w(0, 'looked') + .4, spark()), (w(0, 'looked') + 1.0, heart(.5)), (w(0, 'looked') + 1.7, heart(.4))],
 runs=lambda w, D: [(w(0, 'ran') - .15, boing()), (w(0, 'ran'), steps(15, .085)), (w(0, 'ran') + .5, whoosh(.6)), (w(0, 'ran') + .05, X('spring', .35)), (0, cops(D, .08))],
 five=lambda w, D: [(.38, thud(.7)), (.1, steps(7, .13, .2)), (w(0, 'five'), X('snap', .35)), (w(0, 'five') + .3, X('bell', .22)), (.38, X('bonk', .35)), (D - .3, whoosh(.3, .3))],
 dad=lambda w, D: [(.3, steam(.7, .15)), (1.4, steam(.7, .13)), (w(0, 'calls'), cell()), (w(0, 'calls') + 1.1, cell()), (w(1, "it's") - .3, gasp()), (w(1, "it's") + .7, zipup(.2)), (w(1, 'call') + .5, X('fail', .22, .9))],
 knit=lambda w, D: [(x, tick(.3)) for x in np.arange(.2, w(1, 'Nobody'), .23)] + [(w(1, 'Nobody') - .2, zipup(.2)), (w(1, 'Nobody') + .3, sting(.25)), (w(1, 'Nobody') + .5, pop())],
 bingo=lambda w, D: [(w(0, 'vote') + .1, pop(.35)), (w(0, 'vote') + .32, pop(.4)), (w(0, 'vote') + .54, pop(.45)), (w(1, 'Tuesday') + .02, X('rip', .3)), (w(0, 'vote') + .3, X('hammer', .2)), (w(1, 'Tuesdays') + 1.0, X('tss', .30)), (w(1, 'Tuesday') + .1, thud(.7)), (w(1, 'Tuesdays') + .15, zipdn(.35)), (w(1, 'Tuesdays') + 1.0, thud(.5))],
 ticket=lambda w, D: [(.5, whoosh(.25, .3)), (w(1, 'she'), pen(.5, .3)), (w(1, 'she') + .5, pen(.4, .3)), (w(1, 'gave') - .2, stampv(.5)), (w(1, 'gave') + .1, whoosh(.25, .3)), (w(2, 'himself') + .42, X('cash', .32, 1.2)), (w(2, 'crying') + .45, X('fail', .30, 1.2)), (.4, X('paper', .3)), (w(1, 'gave') + .05, X('paper', .25)), (w(1, 'gave') - .22, X('type', .22))],
 ring=lambda w, D: [(0, X('skid7', .55, 1.5)), (.15, X('skid1', .4)), (0, cops(w(2, 'so'), .15)), (w(1, 'just'), pop(.3)), (w(2, 'so') - .35, X('light', .5)), (w(2, 'so') - .2, X('heli', .16, D - w(2, 'so'), loop=1)), (w(2, 'so') + .2, thud(.8)), (w(2, 'opens') - .1, clink(.2))],
 tin=lambda w, D: [(.1, clink(.35)), (w(0, 'my') - .1, X('harp', .16)), (w(0, 'every') + .1, X('paper', .15))] + [(w(0, 'my') + .7 + i * .28, whoosh(.3, .15)) for i in range(4)],
 school=lambda w, D: [(.1, steps(8, .12, .22)), (w(1, 'so'), cops(1.9, .18)), (w(1, 'so') + .15, X('skid5', .6, 1.2)), (w(1, 'sirens') + .5, X('horn', .22)), (w(2, 'see'), pop()), (w(2, 'normal'), ding(1568, .22))],
 phone=lambda w, D: [(.02, phone()), (.82, phone(.3)), (w(0, 'boss') - .42, clink(.3)), (w(0, 'boss') - .35, sting(.25)), (w(1, 'follow'), ding(1318, .2))]),
2: dict(
 bridge=lambda w, D: [(0, drive(D, .30)), (0, X('rev4', .4)), (.05, X('skid3', .7, 1.4)), (w(0, 'bridge') - .7, X('grate', .30, 1.6)), (w(0, 'bridge') - .1, X('skid1', .45)), (w(0, 'stole') + .5, X('horn', .22)), (w(0, 'bridge') - .5, wood(.4)), (w(0, 'bridge'), sting(.35)), (w(0, 'bridge') + .1, wood(.5)), (w(0, 'stole'), steps(9, .11, .2))],
 normal=lambda w, D: CUE[1]['five'](w, D),
 bank=lambda w, D: [(x, clink(.10)) for x in np.arange(.4, 3, .5)] + [(w(1, 'bingo'), bellring(.6, .3)), (w(1, 'bingo') + .02, cheer(.6, .2)), (w(1, 'bingo') + .75, shutter(.6)), (w(1, 'bingo') + 1.08, X('clang', .5)), (w(1, 'bingo') + 1.1, thud(1.)), (w(1, 'bingo') + 1.16, gasp())],
 member=lambda w, D: [(.2, steps(7, .14, .22)), (w(0, 'can'), sting(.22)), (w(1, 'what'), pop(.45)), (w(1, 'got') + .1, stampv(.7)), (w(1, 'got') + .12, X('popper', .45)), (w(1, 'got') + .3, X('clap', .30, 1.4))],
 mayor=lambda w, D: [(w(0, 'invited') - .1, sting(.22))] + [(w(0, 'invited') + .3 + i * .11, clink(.10)) for i in range(9)] + [(w(1, 'now') - .1, whoosh()), (w(1, 'now'), steps(9, .13, .22)), (w(1, 'now') + 1.6, pop(.4)), (w(1, 'library') + .3, X('tss', .26))],
 cover=lambda w, D: [(.2, steps(8, .13, .25)), (1.4, pop(.3)), (w(1, 'they') - .05, sting(.22)), (w(1, 'gave') + .1, X('bonk', .5)), (w(1, 'they') - .1, X('scratch', .35)), (w(2, 'he') - .35, X('clap', .22, 1.5)), (w(2, 'he') - .3, X('popper', .3)), (w(2, 'he') + .5, boing(.35)), (w(2, 'cried') + .35, X('fail', .26, 1.1))],
 river=lambda w, D: [(0, wind(D, .05)), (w(1, 'the') - .1, whoosh()), (w(1, 'the') + .15, wood(.5)), (w(1, 'years') + .1, X('buzzer', .22, .9)), (.3, X('bird', .12)), (2.2, X('bird', .10))],
 thursday=lambda w, D: [(.05, whoosh(.4)), (.5, thud(1.2)), (.48, X('crash', .5)), (.55, wood(.7)), (w(0, 'thursday') + .6, X('hammer', .28)), (w(0, 'thursday') + .7, ding(1318, .2))],
 finch=lambda w, D: [(0, wind(D, .04)), (w(0, 'sees') + .5, spark(.14)), (w(0, 'sees') + 1.2, spark(.10))],
 see=lambda w, D: [(.1, pop(.2)), (w(0, 'normal') + .45, ding(1568, .22))],
 dex=lambda w, D: [(0, X('rev5', .6)), (.35, X('skid5', .8, 1.0)), (.4, X('screech2', .35)), (0, drive(1.3, .3)), (1.35, X('horn', .2)), (1.0, steps(4, .14, .3)), (w(0, 'mine') + .6, heart(.6)), (w(0, 'mine') + 1.0, sting(.35)), (w(1, 'uh') - .25, zipup(.25)), (w(1, 'follow'), ding(1318, .2))]),
3: dict(
 threat=lambda w, D: [(0, X('skid3', .85, 1.0)), (.05, X('screech', .5)), (.44, thud(1.0)), (.46, X('bonk', .4)), (w(1, "he's") - .3, zipup(.3)), (w(1, 'sorry'), pop(.35)), (w(1, "he's") - .35, X('scratch', .4)), (w(1, 'know'), sting(.25))],
 normal=lambda w, D: CUE[1]['five'](w, D),
 list=lambda w, D: [(w(0, 'writes') - .15, X('page', .35)), (w(0, 'writes') + .1, pen(.7, .32)), (w(0, 'writes') + .85, pen(.4, .36)), (w(0, 'writes') + 1.3, pen(.5, .3))],
 cookie=lambda w, D: [(w(0, 'gave') + .3, pop(.35)), (w(0, 'gave') + .9, X('eat', .4)), (w(0, 'gave') + 1.2, X('eat2', .35)), (w(1, 'spicy') + .1, zipup(.3)), (w(1, 'one', 1) - .1, sting(.3)), (D - .62, steam(.62, .6)), (D - .6, boing(.3))],
 arm=lambda w, D: [(x, wood(.12)) for x in np.arange(.9, w(1, 'the') + .3, .33)] + [(.8, X('roll', .13, w(1, 'gave') - .85)), (w(1, 'gave') - .02, X('crate', .7)), (w(1, 'first') + .25, X('cymbal', .25)), (w(1, 'gave') - .02, wood(1.0)), (w(1, 'gave') + .06, thud(1.1)), (w(1, 'gave') + .2, gasp())],
 forty=lambda w, D: [(w(0, 'brought') - .1 + i * .06, pop(.16)) for i in range(12)] + [(w(0, 'brought') + .1, cheer(1.0, .22)), (w(0, 'brought') - .1, X('braam', .28, 1.4)), (w(0, 'phone') - .2, whoosh(.3, .4)), (w(0, 'phone') + .1, cell(.22))],
 call=lambda w, D: [(w(0, 'grandmas') + .45, X('scratch', .5)), (w(1, 'all') - .35, sting(.3))] + [(w(1, 'all') - .45 + i * .03, pop(.14)) for i in range(12)] + [(w(1, 'forty') + .5, gasp(g=.5)), (w(1, 'forty') + .7, steps(6, .10, .3))],
 alone=lambda w, D: [(0, wind(D, .16)), (.4, crickets(1.4))],
 sweater=lambda w, D: [(.02, steps(4, .14, .2)), (w(0, 'now') + .35, pop(.4)), (w(0, 'now') + .5, spark(.16))],
 see=lambda w, D: [(0, X('start', .3)), (.2, drive(D - .2, .16)), (w(0, 'car') + .35, X('horn', .22)), (w(0, 'normal'), ding(1568, .22))],
 letter=lambda w, D: [(w(0, 'parent') - .1, sting(.35)), (.2, X('paper', .25)), (w(1, 'the') - .1, X('paper', .3)), (w(1, 'shaking') + .3, X('crumple', .2, .7)), (w(1, 'shaking'), scratch(.12)), (w(1, 'follow'), ding(1318, .2))]),
4: dict(
 arrive=lambda w, D: [(.12, X('creak', .5)), (.42, X('crash', .8)), (.44, thud(1.0)), (.15, steps(12, .09, .4)), (.1, X('yelp', .15, .8))] + [(.2 + i * .28, thud(.35)) for i in range(int((w(1, 'everybody') - .4) / .28))] + [(w(1, 'everybody') - .1, X('scratch', .4)), (.3, X('bird', .10))] + [(w(1, 'everybody') + x, pop(.35)) for x in (.02, .16, .3, .42)],
 normal=lambda w, D: CUE[1]['five'](w, D),
 bell=lambda w, D: [(w(0, 'walked') - .4, X('creak', .4)), (w(0, 'walked') - .25, wood(.4)), (w(0, 'walked') + .15, X('braam', .22, 1.2)), (w(0, 'walked') + .1, bellring(1.5, .3)), (w(1, 'just') - .1, boing(.25)), (w(1, 'nervous'), bellring(.35, .14))],
 chairs=lambda w, D: [(w(0, 'principal') + .3, wood(.35)), (w(0, 'teachers') + .02, wood(.35)), (w(0, 'teachers') + .16, wood(.35))] + [(D - 1.25 + i * .09, boing(.3)) for i in range(3)],
 sign=lambda w, D: [(w(0, 'signed') - .2, pen(.7, .36)), (w(1, 'they') - .1, whoosh(.3, .3)), (w(1, 'they') + .1, spark(.2)), (w(1, 'they') + .5, X('camera', .35)), (w(1, 'they') + .85, X('camera', .3))],
 grade=lambda w, D: [(w(0, 'said') + .2 + i * .42, tick(.6)) for i in range(int((w(1, 'the') - w(0, 'said')) / .42))] + [(w(1, 'the') - .1, X('roll', .13, w(1, 'into') - w(1, 'the') + .2)), (w(1, 'into') + .3, X('cymbal', .25)), (w(1, 'into') + .35, spark(.24)), (w(1, 'into') + .5, gasp())],
 no=lambda w, D: [(w(0, 'no') - .25, X('scratch', .4))],
 back=lambda w, D: [(w(0, 'he', 1), spark(.10))],
 night=lambda w, D: [(0, crickets(1.4, .03)), (3, crickets(1.4, .03)), (6, crickets(1.4, .025))] + [(x, pen(.3, .10)) for x in np.arange(.3, w(1, 'she'), .8)],
 see=lambda w, D: [(.1, X('popper', .4)), (.25, X('clap', .24, 1.6)), (w(0, 'she') + .05, pop(.35)), (w(0, 'normal'), ding(1568, .22))],
 drop=lambda w, D: [(.02, phone(.5)), (w(0, 'boss') - .4, clink(.3)), (w(0, 'boss') + 1.3, heart(.6)), (w(1, 'grandma'), zipdn(.4)), (w(1, 'grandma') + 1.43, X('glass', .7)), (w(1, 'grandma') + 1.45, X('pot', .5)), (w(1, 'she') + .02, gasp()), (w(1, 'follow'), ding(1318, .2))]),
5: dict(
 table=lambda w, D: [(.22, thud(1.3)), (.22, X('sub', .7)), (.82, thud(1.3)), (.82, X('sub', .7)), (1.16, X('glass', .7)), (1.47, thud(1.3)), (1.47, X('sub', .7)), (2.27, thud(1.2)), (3.07, thud(1.2)), (.3, clink(.3)), (.9, clink(.3))] + [(x, tick(.2)) for x in np.arange(.2, w(1, "somebody's") - .3, .09)] + [(w(1, "somebody's") + i * .833, thud(.9)) for i in range(int((D - w(1, "somebody's")) / .833))] + [(w(1, 'mom'), X('sting', .35, 1.6))],
 normal=lambda w, D: CUE[1]['five'](w, D),
 door=lambda w, D: [(w(0, 'door') + .02, X('doorheavy', .5, 1.4)), (w(0, 'door') + .3, X('braam', .4)), (w(0, 'door') + .02, wood(.6)), (w(0, 'door') + .1, whoosh(.5, .5)), (w(0, 'door') + .7, sting(.3))] + [(w(0, 'everybody') + i * .16, wood(.7)) for i in range(3)] + [(w(0, 'everybody') + .4, gasp())],
 word=lambda w, D: [(w(0, 'whispered') - .35, X('rewind', .3)), (w(0, 'whispered') + .1, X('buzzer', .16, .35)), (w(1, 'in') + .5, X('doorheavy', .5, 1.)), (w(1, 'in') + .6, sting(.4)), (w(1, 'she') - .1, whoosh())],
 fridge=lambda w, D: [(1.1, X('dooropen', .3, .7)), (1.4, buzz(D * .3, .06)), (w(1, 'light') - .35, tick(.6)), (w(1, 'light') - .2, tick(.6)), (w(1, 'light') + .1, X('light', .6)), (w(1, 'light') + .14, X('fall', .28)), (w(1, 'light') + .3, crickets(1., .05))],
 shoes=lambda w, D: [(.3, pop(.25)), (w(0, 'shoes') - .3, X('fall', .2, rate=1.4)), (D - .7, X('squeak', .25, .7)), (w(0, 'shoes') + .3, sting(.25))] + [(x, scratch(.22)) for x in np.arange(w(1, "he's"), D - .5, .55)] + [(w(1, "he's") + .5, spark(.12))],
 thin=lambda w, D: [(x, heart(.45)) for x in np.arange(1.2, w(1, 'you') - .6, .95)],
 busy=lambda w, D: [], hug=lambda w, D: [(.9, spark(.06))],
 see=lambda w, D: [(.05, pop(.25)), (w(0, 'normal'), ding(1568, .22))],
 photo=lambda w, D: [(w(0, 'photo') + .4, X('paper', .3)), (w(0, 'wait') + .25, X('scratch', .5)), (w(1, 'is'), whoosh(.3, .2)), (w(1, 'officer') + .05, sting(.5)), (w(1, 'follow'), ding(1318, .2))]),
6: dict(
 arrest=lambda w, D: [(0, X('skid3', .9, 1.2)), (.12, X('skid7', .7, .8)), (.02, whoosh(.34, .5)), (.36, thud(1.4)), (.36, X('sub', .6)), (.54, thud(.9)),  (.1, X('screech', .3)), (0, cops(2.2, .17)), (w(0, 'arrested') + .35, sting(.4)), (w(1, 'it') - .1, X('chains', .3))] + [(w(1, 'it') + x, clink(.2)) for x in np.arange(.2, 2.2, .27)] + [(w(1, 'help') + .85, X('ratchet', .5)), (w(1, 'help') + 1.0, X('lock', .5)), (w(1, 'help') + 1.3, zipdn(.2))],
 normal=lambda w, D: CUE[1]['five'](w, D),
 tin=lambda w, D: [(.2, wood(.9)), (.42, wood(.8)), (w(0, 'opened') + .2, clink(.35)), (w(0, 'ate') + .05, X('eat', .35)), (w(0, 'ate') + .4, X('eat2', .32)), (w(0, 'ate') + .8, X('eat', .3)), (D - .7, wood(.8)), (D - .45, wood(.7))],
 witness=lambda w, D: [(w(0, 'nobody') + x, pop(.3)) for x in (-.1, -.02, .06, .14, .22, .3)] + [(w(1, 'one') - .1, whoosh()), (w(1, 'one'), steps(6, .14, .25)), (w(1, 'life'), sting(.22))],
 jury=lambda w, D: [(w(0, 'bingo') - .15, pop(.4)), (w(0, 'bingo') - .05, pop(.4)), (w(0, 'bingo') + .05, pop(.45)), (w(0, 'club') + .3, sting(.35)), (w(0, 'club') + .65, X('braam', .3, 1.2))],
 bullet=lambda w, D: [(.4, X('creak', .35)), (.9, steps(14, .1, .28)), (w(0, 'saw') - .25, X('scratch', .4)), (w(0, 'saw') + .15, X('spring', .4)), (w(0, 'left') - .15, steps(9, .075, .4)), (w(0, 'left') + .1, X('swish', .4)), (w(0, 'left') + .45, X('skid6', .4))],
 stand=lambda w, D: [(.1, wood(.5)), (w(0, 'why'), heart(.35)), (D - .9, heart(.35))],
 boy=lambda w, D: [(.3, wood(.25)), (w(0, 'cookie') + .3, spark(.10)), (w(1, 'i') - .15, whoosh(.3, .15))],
 knock=lambda w, D: [(w(0, 'knocked') + .75, spark(.10))],
 dinner=lambda w, D: [(x, clink(.10)) for x in np.arange(.2, w(0, 'garden') - .9, .62)] + [(w(0, 'garden') - .8, whoosh(.3, .3)), (w(0, 'garden') - .05, X('lock', .5)), (w(0, 'garden') + .15, X('chains', .25, .6)), (w(0, 'garden') + .2, spark(.14)), (w(1, 'see') - .1, whoosh(.3, .3)), (w(1, 'normal'), ding(1568, .22))],
 boss=lambda w, D: [(.02, phone()), (.82, phone(.5)), (w(0, 'boss') - .4, clink(.3)), (w(0, 'boss') + .9, zipup(.25)), (w(0, 'boss') + .95, sting(.3)), (w(1, 'speaking') + .55, X('braam', .45)), (w(1, 'speaking') + .5, sting(.4)), (w(0, 'boss') + .95, X('wink', .2)), (w(1, 'speaking') + 1.2, ding(1318, .22))])}
# music: shot -> track; None = near silence so the line lands. Anything not named keeps the episode's theme.
TH = {1: 'theme-sneaky', 2: 'theme-funk', 3: 'theme-funk', 4: 'theme-sneaky', 5: 'theme-sneaky', 6: 'theme-funk'}
MU = {1: dict(chase='chase', bullet='chase', runs='chase', tin='heart', school='heart', phone='theme'), 2: dict(bridge='chase', river='heart', thursday=None, finch='heart'), 3: dict(call=None, alone='heart', sweater='heart'), 4: dict(no=None, back='heart', night='heart'), 5: dict(thin=None, busy='heart', hug='heart'), 6: dict(stand='heart', boy='heart', knock='heart')}
LV = {'heart': .85, 'chase': .75}
def run(e):
    tl = json.load(open(f'tl{e}.json')); vo, _ = sf.read(f'vo{e}.wav'); n = len(vo); fx = np.zeros((2, n)); base = 0; seg = []; nfx = 0; key = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
    for s in tl['shots']:
        def w(l, q, k=0):
            c = [x['t'] for x in s['L'][l]['words'] if key(x['w']) == key(q)]; assert len(c) > k, (e, s['id'], l, q); return c[k]
        for at, y in ([(0, whoosh(.3, .28))] if s is not tl['shots'][0] else []) + CUE[e][s['id']](w, s['dur']):
            nfx += 1; a = int((base + at) * SR); a0 = max(0, a); y = y[a0 - a:][:max(0, n - a0)]; pan = rg.uniform(-.15, .15); fx[0, a0:a0 + len(y)] += y * (1 - pan); fx[1, a0:a0 + len(y)] += y * (1 + pan)
        seg.append([base, base + s['dur'], MU[e].get(s['id'], 'theme')]); base += s['dur']
    mu = np.zeros((2, n)); pos = {}; f = int(.12 * SR); i = 0
    while i < len(seg):
        j = i
        while j + 1 < len(seg) and seg[j + 1][2] == seg[i][2]: j += 1
        a, b, k = seg[i][0], seg[j][1], seg[i][2]; i = j + 1
        if not k: continue
        name = TH[e] if k == 'theme' else k; x = TRK.setdefault(name, None)
        if x is None: x, _ = librosa.load(f'm/{name}.mp3', sr=SR, mono=False); x = librosa.effects.trim(x, top_db=22)[0]; x = x / np.sqrt((x ** 2).mean()) * .11; TRK[name] = x
        A, N = int(a * SR), min(int((b - a) * SR) + f, n - int(a * SR)); p0 = pos.get(name, 0); p = (p0 + np.arange(N)) % x.shape[1]; y = x[:, p].copy(); y[:, :f] *= np.linspace(0, 1, f); y[:, -f:] *= np.linspace(1, 0, f); mu[:, A:A + N] += y * LV.get(k, 1); pos[name] = int(p[-1])
    en = np.convolve(np.abs(vo), np.ones(int(.10 * SR)) / int(.10 * SR), 'same'); talk = (en > .012).astype(float); h = int(.45 * SR); talk = np.convolve(np.pad(talk, (h // 2, h - h // 2 - 1)), np.ones(h), 'valid')[:n] > 0; k = int(.18 * SR); talk = np.convolve(talk.astype(float), np.ones(k) / k, 'same')
    bp = sosfiltfilt(butter(2, [700, 4500], 'bandpass', fs=SR, output='sos'), mu, axis=1); mu = (mu - .55 * talk * bp) * (.62 - .36 * talk); en = np.minimum(1, en / .04); en = np.convolve(en, np.ones(k) / k, 'same'); fx = np.tanh(fx / .5) * .5 * (1 - .66 * en)
    V = vo * 1.7; bg = mu + fx * .95; mix = bg + V; m = en > .8; db = lambda z: 20 * np.log10(np.sqrt((V[m] ** 2).mean()) / np.sqrt((z[:, m] ** 2).mean())); g = int(.25 * SR); mix[:, -g:] *= np.linspace(1, 0, g); mix /= np.abs(mix).max() * 1.02; sf.write(f'mix{e}.wav', mix.T, SR); print(e, f'{n / SR:.1f}s  voice over music {db(mu):.1f} dB, over music+effects {db(bg):.1f} dB; {nfx} effects')
TRK = {}
if __name__ == '__main__': [run(e) for e in map(int, sys.argv[1:])]
