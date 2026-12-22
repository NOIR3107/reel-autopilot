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
# cues: shot -> [(time, sound)], w(line, word[, nth]) is when a word is said, D the shot length
CUE = {1: dict(
 chase=lambda w, D: [(0, engine(D, .2)), (.25, skid(1.0)), (.5, siren(D - .5, .10)), (w(0, 'six'), sting(.3))],
 bullet=lambda w, D: [(0, engine(1.1, .16)), (.55, zipdn(.4)), (1.0, whoosh(.5)), (w(0, 'looked') + .1, boing(.25)), (w(0, 'looked') + .4, spark()), (w(0, 'looked') + 1.0, heart(.5)), (w(0, 'looked') + 1.7, heart(.4))],
 runs=lambda w, D: [(w(0, 'ran') - .15, boing()), (w(0, 'ran'), steps(15, .085)), (w(0, 'ran') + .5, whoosh(.6))],
 five=lambda w, D: [(.38, thud(.7)), (.1, steps(7, .13, .2)), (w(0, 'five'), pop()), (w(0, 'five') + .3, ding(1568, .2))],
 dad=lambda w, D: [(.3, steam(.7, .15)), (1.4, steam(.7, .13)), (w(0, 'calls'), cell()), (w(0, 'calls') + 1.1, cell()), (w(1, "it's") - .3, gasp()), (w(1, "it's") + .7, zipup(.2))],
 knit=lambda w, D: [(x, tick(.3)) for x in np.arange(.2, w(1, 'Nobody'), .23)] + [(w(1, 'Nobody') - .2, zipup(.2)), (w(1, 'Nobody') + .3, sting(.25)), (w(1, 'Nobody') + .5, pop())],
 bingo=lambda w, D: [(w(0, 'vote') + .1, pop(.35)), (w(0, 'vote') + .32, pop(.4)), (w(0, 'vote') + .54, pop(.45)), (w(1, 'Tuesday'), scratch(.5)), (w(1, 'Tuesday') + .1, thud(.7)), (w(1, 'Tuesdays') + .15, zipdn(.35)), (w(1, 'Tuesdays') + 1.0, thud(.5))],
 ticket=lambda w, D: [(.5, whoosh(.25, .3)), (w(1, 'she'), pen(.5, .3)), (w(1, 'she') + .5, pen(.4, .3)), (w(1, 'gave') - .2, stampv(.5)), (w(1, 'gave') + .1, whoosh(.25, .3)), (w(2, 'himself') + .45, clink(.3)), (w(2, 'himself') + .55, ding(2093, .13)), (w(2, 'crying'), zipdn(.2))],
 ring=lambda w, D: [(0, siren(w(2, 'so'), .09)), (w(1, 'just'), pop(.3)), (w(2, 'so') + .2, thud(.8)), (w(2, 'opens') - .1, clink(.2))],
 tin=lambda w, D: [(.1, clink(.35)), (w(0, 'my'), spark(.14))] + [(w(0, 'my') + .7 + i * .28, whoosh(.3, .15)) for i in range(4)],
 school=lambda w, D: [(.1, steps(8, .12, .22)), (w(1, 'so'), siren(1.6, .12)), (w(1, 'so') + .3, skid(.6, .2)), (w(2, 'see'), pop()), (w(2, 'normal'), ding(1568, .22))],
 phone=lambda w, D: [(.02, phone()), (.82, phone(.3)), (w(0, 'boss') - .42, clink(.3)), (w(0, 'boss') - .35, sting(.25)), (w(1, 'follow'), ding(1318, .2))]),
2: dict(
 bridge=lambda w, D: [(0, engine(D, .2)), (.1, skid(.8, .2)), (w(0, 'bridge') - .5, wood(.4)), (w(0, 'bridge'), sting(.35)), (w(0, 'bridge') + .1, wood(.5)), (w(0, 'stole'), steps(9, .11, .2))],
 normal=lambda w, D: CUE[1]['five'](w, D),
 bank=lambda w, D: [(x, clink(.10)) for x in np.arange(.4, 3, .5)] + [(w(1, 'bingo'), bellring(.6, .3)), (w(1, 'bingo') + .02, cheer(.6, .2)), (w(1, 'bingo') + .75, shutter(.6)), (w(1, 'bingo') + 1.1, thud(1.)), (w(1, 'bingo') + 1.16, gasp())],
 member=lambda w, D: [(.2, steps(7, .14, .22)), (w(0, 'can'), sting(.22)), (w(1, 'what'), pop(.45)), (w(1, 'got') + .1, stampv(.9)), (w(1, 'got') + .15, cheer(1.1, .25))],
 mayor=lambda w, D: [(w(0, 'invited') - .1, sting(.22))] + [(w(0, 'invited') + .3 + i * .11, clink(.10)) for i in range(9)] + [(w(1, 'now') - .1, whoosh()), (w(1, 'now'), steps(9, .13, .22)), (w(1, 'now') + 1.6, pop(.4))],
 cover=lambda w, D: [(.2, steps(8, .13, .25)), (1.4, pop(.3)), (w(1, 'they') - .05, sting(.22)), (w(1, 'gave') + .1, stampv(.6)), (w(2, 'he') - .35, cheer(1.0, .16)), (w(2, 'he') + .5, boing(.35)), (w(2, 'cried'), zipdn(.2))],
 river=lambda w, D: [(0, wind(D, .05)), (w(1, 'the') - .1, whoosh()), (w(1, 'the') + .15, wood(.5)), (w(1, 'years'), buzz(.7, .25))],
 thursday=lambda w, D: [(.05, whoosh(.4)), (.5, thud(1.2)), (.55, wood(.7)), (w(0, 'thursday') + .7, ding(1318, .2))],
 finch=lambda w, D: [(0, wind(D, .04)), (w(0, 'sees') + .5, spark(.14)), (w(0, 'sees') + 1.2, spark(.10))],
 see=lambda w, D: [(.1, pop(.2)), (w(0, 'normal') + .45, ding(1568, .22))],
 dex=lambda w, D: [(.05, engine(1.1, .28)), (.5, skid(.6, .3)), (1.0, steps(4, .14, .3)), (w(0, 'mine') + .6, heart(.6)), (w(0, 'mine') + 1.0, sting(.35)), (w(1, 'uh') - .25, zipup(.25)), (w(1, 'follow'), ding(1318, .2))]),
3: dict(
 threat=lambda w, D: [(w(1, "he's") - .3, zipup(.3)), (w(1, 'sorry'), pop(.35)), (w(1, 'know'), sting(.25))],
 normal=lambda w, D: CUE[1]['five'](w, D),
 list=lambda w, D: [(w(0, 'writes') - .15, whoosh(.3, .3)), (w(0, 'writes') + .1, pen(.7, .32)), (w(0, 'writes') + .85, pen(.4, .36)), (w(0, 'writes') + 1.3, pen(.5, .3))],
 cookie=lambda w, D: [(w(0, 'gave') + .3, pop(.35)), (w(0, 'gave') + .9, munch(.6, .4)), (w(1, 'spicy') + .1, zipup(.3)), (w(1, 'one', 1) - .1, sting(.3)), (D - .62, steam(.62, .6)), (D - .6, boing(.3))],
 arm=lambda w, D: [(x, wood(.12)) for x in np.arange(.9, w(1, 'the') + .3, .33)] + [(w(1, 'gave') - .02, wood(1.1)), (w(1, 'gave') + .06, thud(1.1)), (w(1, 'gave') + .2, gasp())],
 forty=lambda w, D: [(w(0, 'brought') - .1 + i * .06, pop(.16)) for i in range(12)] + [(w(0, 'brought') + .1, cheer(1.2, .3)), (w(0, 'phone') - .2, whoosh(.3, .4)), (w(0, 'phone') + .1, cell(.22))],
 call=lambda w, D: [(w(0, 'grandmas'), scratch(.5)), (w(1, 'all') - .35, sting(.3))] + [(w(1, 'all') - .45 + i * .03, pop(.14)) for i in range(12)] + [(w(1, 'forty') + .5, gasp(g=.5)), (w(1, 'forty') + .7, steps(6, .10, .3))],
 alone=lambda w, D: [(0, wind(D, .16)), (.4, crickets(1.4))],
 sweater=lambda w, D: [(.02, steps(4, .14, .2)), (w(0, 'now') + .35, pop(.4)), (w(0, 'now') + .5, spark(.16))],
 see=lambda w, D: [(0, engine(D, .11)), (w(0, 'normal'), ding(1568, .22))],
 letter=lambda w, D: [(w(0, 'parent') - .1, sting(.35)), (w(1, 'the') - .1, whoosh(.3, .3)), (w(1, 'shaking'), scratch(.12)), (w(1, 'follow'), ding(1318, .2))]),
4: dict(
 arrive=lambda w, D: [(.2 + i * .28, thud(.35)) for i in range(int((w(1, 'everybody') - .4) / .28))] + [(w(1, 'everybody') - .1, whoosh())] + [(w(1, 'everybody') + x, pop(.35)) for x in (.02, .16, .3, .42)],
 normal=lambda w, D: CUE[1]['five'](w, D),
 bell=lambda w, D: [(w(0, 'walked') - .25, wood(.5)), (w(0, 'walked') + .1, bellring(1.5, .3)), (w(1, 'just') - .1, boing(.25)), (w(1, 'nervous'), bellring(.35, .14))],
 chairs=lambda w, D: [(w(0, 'principal') + .3, wood(.35)), (w(0, 'teachers') + .02, wood(.35)), (w(0, 'teachers') + .16, wood(.35))] + [(D - 1.25 + i * .09, boing(.3)) for i in range(3)],
 sign=lambda w, D: [(w(0, 'signed') - .2, pen(.7, .36)), (w(1, 'they') - .1, whoosh(.3, .3)), (w(1, 'they') + .1, spark(.2))],
 grade=lambda w, D: [(w(0, 'said') + .2 + i * .42, tick(.6)) for i in range(int((w(1, 'the') - w(0, 'said')) / .42))] + [(w(1, 'into') - .3, zipup(.3)), (w(1, 'into') + .35, spark(.24)), (w(1, 'into') + .5, gasp())],
 no=lambda w, D: [(w(0, 'change') + .1, sting(.2))],
 back=lambda w, D: [(w(0, 'he', 1), spark(.10))],
 night=lambda w, D: [(0, crickets(1.4, .03)), (3, crickets(1.4, .03)), (6, crickets(1.4, .025))] + [(x, pen(.3, .10)) for x in np.arange(.3, w(1, 'she'), .8)],
 see=lambda w, D: [(.25, cheer(1.1, .24)), (w(0, 'she') + .05, pop(.35)), (w(0, 'normal'), ding(1568, .22))],
 drop=lambda w, D: [(.02, phone(.5)), (w(0, 'boss') - .4, clink(.3)), (w(0, 'boss') + 1.3, heart(.6)), (w(1, 'grandma'), zipdn(.4)), (w(1, 'grandma') + 1.45, crash(.8)), (w(1, 'she') + .02, gasp()), (w(1, 'follow'), ding(1318, .2))]),
5: dict(
 table=lambda w, D: [(x, tick(.2)) for x in np.arange(.2, w(1, "somebody's") - .3, .09)] + [(w(1, "somebody's") + i * .833, thud(.9)) for i in range(int((D - w(1, "somebody's")) / .833))] + [(w(1, 'mom'), sting(.4))],
 normal=lambda w, D: CUE[1]['five'](w, D),
 door=lambda w, D: [(w(0, 'door') + .02, wood(.8)), (w(0, 'door') + .1, whoosh(.5, .5)), (w(0, 'door') + .7, sting(.3))] + [(w(0, 'everybody') + i * .16, wood(.7)) for i in range(3)] + [(w(0, 'everybody') + .4, gasp())],
 word=lambda w, D: [(w(0, 'whispered') - .2, scratch(.2)), (w(0, 'whispered') + .1, buzz(.35, .3)), (w(1, 'in') + .5, wood(.8)), (w(1, 'in') + .6, sting(.4)), (w(1, 'she') - .1, whoosh())],
 fridge=lambda w, D: [(1.1, whoosh(.3, .4)), (1.4, buzz(D * .3, .06)), (w(1, 'light') - .35, tick(.6)), (w(1, 'light') - .2, tick(.6)), (w(1, 'light') + .1, zipdn(.35)), (w(1, 'light') + .3, crickets(1., .05))],
 shoes=lambda w, D: [(.3, pop(.25)), (w(0, 'shoes') - .3, zipdn(.25)), (w(0, 'shoes') + .3, sting(.25))] + [(x, scratch(.22)) for x in np.arange(w(1, "he's"), D - .5, .55)] + [(w(1, "he's") + .5, spark(.12))],
 thin=lambda w, D: [(x, heart(.45)) for x in np.arange(1.2, w(1, 'you') - .6, .95)],
 busy=lambda w, D: [], hug=lambda w, D: [(.9, spark(.06))],
 see=lambda w, D: [(.05, pop(.25)), (w(0, 'normal'), ding(1568, .22))],
 photo=lambda w, D: [(w(0, 'photo') + .4, whoosh(.3, .3)), (w(0, 'wait'), sting(.3)), (w(1, 'is'), scratch(.4)), (w(1, 'officer') + .05, sting(.5)), (w(1, 'follow'), ding(1318, .2))]),
6: dict(
 arrest=lambda w, D: [(0, siren(1.8, .10)), (w(0, 'arrested'), sting(.4))] + [(w(1, 'it') + x, clink(.2)) for x in np.arange(.2, 2.2, .27)] + [(w(1, 'help') + .9, clink(.45)), (w(1, 'help') + 1.0, clink(.4)), (w(1, 'help') + 1.3, zipdn(.2))],
 normal=lambda w, D: CUE[1]['five'](w, D),
 tin=lambda w, D: [(.2, wood(.9)), (.42, wood(.8)), (w(0, 'opened') + .2, clink(.35)), (w(0, 'ate') + .05, munch(2.2, .4)), (D - .7, wood(.8))],
 witness=lambda w, D: [(w(0, 'nobody') + x, pop(.3)) for x in (-.1, -.02, .06, .14, .22, .3)] + [(w(1, 'one') - .1, whoosh()), (w(1, 'one'), steps(6, .14, .25)), (w(1, 'life'), sting(.22))],
 jury=lambda w, D: [(w(0, 'bingo') - .15, pop(.4)), (w(0, 'bingo') - .05, pop(.4)), (w(0, 'bingo') + .05, pop(.45)), (w(0, 'club') + .3, sting(.35)), (w(0, 'club') + .62, bellring(.5, .22))],
 bullet=lambda w, D: [(.5, wood(.5)), (.9, steps(14, .1, .28)), (w(0, 'saw') - .1, scratch(.4)), (w(0, 'saw') + .15, boing(.4)), (w(0, 'left') - .15, steps(9, .075, .4)), (w(0, 'left') + .1, whoosh(.5, .5))],
 stand=lambda w, D: [(.1, wood(.5)), (w(0, 'why'), heart(.35)), (D - .9, heart(.35))],
 boy=lambda w, D: [(.3, wood(.25)), (w(0, 'cookie') + .3, spark(.10)), (w(1, 'i') - .15, whoosh(.3, .15))],
 knock=lambda w, D: [(w(0, 'knocked') + .75, spark(.10))],
 dinner=lambda w, D: [(x, clink(.10)) for x in np.arange(.2, w(0, 'garden') - .9, .62)] + [(w(0, 'garden') - .8, whoosh(.3, .3)), (w(0, 'garden'), clink(.4)), (w(0, 'garden') + .2, spark(.14)), (w(1, 'see') - .1, whoosh(.3, .3)), (w(1, 'normal'), ding(1568, .22))],
 boss=lambda w, D: [(.02, phone()), (.82, phone(.5)), (w(0, 'boss') - .4, clink(.3)), (w(0, 'boss') + .9, zipup(.25)), (w(0, 'boss') + .95, sting(.3)), (w(1, 'speaking') + .55, sting(.55)), (w(1, 'speaking') + 1.2, ding(1318, .22))])}
# music: shot -> track; None = near silence so the line lands. Anything not named keeps the episode's theme.
TH = {1: 'theme-sneaky', 2: 'theme-funk', 3: 'theme-funk', 4: 'theme-sneaky', 5: 'theme-sneaky', 6: 'theme-funk'}
MU = {1: dict(chase='chase', bullet='chase', runs='chase', tin='heart', school='heart', phone='theme'), 2: dict(bridge='chase', river='heart', thursday=None, finch='heart'), 3: dict(call=None, alone='heart', sweater='heart'), 4: dict(no=None, back='heart', night='heart'), 5: dict(thin=None, busy='heart', hug='heart'), 6: dict(stand='heart', boy='heart', knock='heart')}
LV = {'heart': .85, 'chase': .75}
def run(e):
    tl = json.load(open(f'tl{e}.json')); vo, _ = sf.read(f'vo{e}.wav'); n = len(vo); fx = np.zeros((2, n)); base = 0; seg = []; key = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
    for s in tl['shots']:
        def w(l, q, k=0):
            c = [x['t'] for x in s['L'][l]['words'] if key(x['w']) == key(q)]; assert len(c) > k, (e, s['id'], l, q); return c[k]
        for at, y in ([(0, whoosh(.3, .28))] if s is not tl['shots'][0] else []) + CUE[e][s['id']](w, s['dur']):
            a = int((base + at) * SR); a0 = max(0, a); y = y[a0 - a:][:n - a0]; pan = rg.uniform(-.15, .15); fx[0, a0:a0 + len(y)] += y * (1 - pan); fx[1, a0:a0 + len(y)] += y * (1 + pan)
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
    en = np.convolve(np.abs(vo), np.ones(int(.10 * SR)) / int(.10 * SR), 'same'); en = np.minimum(1, en / .04); k = int(.14 * SR); en = np.convolve(en, np.ones(k) / k, 'same'); mu *= 1 - .55 * en; fx *= 1 - .5 * en
    V = vo * 1.5; mix = mu * .88 + fx * .72 + V; bg = mix - V; m = en > .8; r = 20 * np.log10(np.sqrt((V[m] ** 2).mean()) / np.sqrt((bg[:, m] ** 2).mean())); mix = np.tanh(mix / np.abs(mix).max() * 1.6) * .84; g = int(.25 * SR); mix[:, -g:] *= np.linspace(1, 0, g); sf.write(f'mix{e}.wav', mix.T, SR); print(e, f'{n / SR:.1f}s voice over background {r:.1f} dB')
TRK = {}
if __name__ == '__main__': [run(e) for e in map(int, sys.argv[1:])]
