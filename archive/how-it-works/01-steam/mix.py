# Soundtrack for the steam engine explainer: voice + calm documentary bed + SFX -> mix.wav (48 kHz stereo)
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
sys.path.insert(0, '/root/reel-autopilot/tools')
from synth import SR, t, filt, sweep, whoosh, thud, pop, riser, impact, note, tick, Mix, rng

sr, vo = wavfile.read('../audio/vo.wav')
vo = vo.astype(np.float64) / 32768
assert sr == 24000
vo = resample_poly(vo, 2, 1)  # 24k -> 48k (placing 24k samples in a 48k mix doubles the speed)
DUR = 44.9
m = Mix(DUR)

# ---- voice envelope for ducking
env = np.abs(vo); k = int(SR * 0.25)
env = np.convolve(env, np.ones(k) / k, 'same'); env = np.minimum(1, env / (np.percentile(env, 90) + 1e-9))
env = np.pad(env, (0, max(0, m.n - len(env))))[:m.n]

# ---- music: slow A minor pads + soft plucked arpeggio, 80 bpm
bed = Mix(DUR)
chords = [[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62]]  # Am F C G (midi)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
bar = 3.0
for i in range(int(DUR / bar) + 1):
    ch = chords[i % 4]
    for n_ in ch:
        p = filt(note(hz(n_), bar + 0.6, 0.004), 'lowpass', 900)
        a = np.minimum(1, t(bar + 0.6) / 0.8) * np.minimum(1, (bar + 0.6 - t(bar + 0.6)) / 0.8)
        bed.place(p * a * 0.10, i * bar, 1, pan=(n_ % 3 - 1) * 0.3)
    bed.place(np.sin(2 * np.pi * hz(ch[0] - 24) * t(bar)) * np.minimum(1, t(bar) / 0.3) * np.exp(-t(bar) * 0.6) * 0.22, i * bar)
    for j in range(8):  # eighth-note pluck arpeggio
        n_ = ch[[0, 1, 2, 1, 0, 2, 1, 2][j]] + 12
        tt = t(0.6); pl = np.sin(2 * np.pi * hz(n_) * tt) * np.exp(-tt * 7) + 0.3 * np.sin(4 * np.pi * hz(n_) * tt) * np.exp(-tt * 12)
        bed.place(pl * 0.07, i * bar + j * bar / 8, 1, pan=0.4 if j % 2 else -0.4)
duck = 1 - 0.55 * env
m.L += bed.L * duck; m.R += bed.R * duck

# ---- SFX
def noise(sec): return rng.standard_normal(int(SR * sec))
def chuff(g=0.35):
    tt = t(0.32); return filt(noise(0.32), 'bandpass', [250, 2200]) * np.exp(-tt * 14) * g
def hiss(sec, g=0.12):
    tt = t(sec); return filt(noise(sec), 'highpass', 3500) * np.minimum(1, tt / 0.05) * np.minimum(1, (sec - tt) / 0.2) * g
def clank():
    tt = t(0.5); x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, a, d in ((620, 1, 9), (1710, .5, 14), (2950, .3, 20)))
    return x * 0.25 + thud() [:len(tt)] * 0.4
def whistle(sec=1.3):
    tt = t(sec); e = np.minimum(1, tt / 0.15) * np.minimum(1, (sec - tt) / 0.3)
    return (np.sin(2 * np.pi * 587 * tt) + 0.7 * np.sin(2 * np.pi * 740 * tt) + 0.5 * np.sin(2 * np.pi * 880 * tt) + filt(noise(sec), 'bandpass', [500, 1500]) * .6) * e * 0.12

for c in (6.16, 8.88, 14.16, 17.6, 31.68, 35.44, 40.64):
    m.place(whoosh(0.6), c - 0.35, 0.5)
m.place(impact(), 0.0, 0.35)
for i in range(16): m.place(chuff(0.18), 0.2 + i * 0.4, 1, pan=0.2)               # loco idling on the turntable
cr = filt(noise(2.72), 'bandpass', [800, 5000]) * (rng.random(int(SR * 2.72)) > 0.9985) * 1.0
m.place(filt(noise(2.72), 'lowpass', 500) * 0.10 + cr * 0.6, 6.16)               # fire crackle
for i in range(9): m.place(pop(500 + i * 80, 900 + i * 90, 0.12), 6.9 + i * 0.21, 1, pan=(i % 3 - 1) * .5)  # bubbles
m.place(impact(), 10.78, 0.45); m.place(whoosh(1.2), 10.7, 0.7); m.place(hiss(2.2, 0.10), 10.85)    # drop -> steam
m.place(riser(3.0), 14.4, 0.35); m.place(hiss(1.0, 0.16), 16.56)                   # pressure
m.place(hiss(1.8, 0.08), 18.0)                                                     # steam in
m.place(clank(), 21.68, 0.9)                                                       # valve flips
# a chuff on every piston stroke (same crank angle as the picture), engine starts 17.6
def theta(lt):
    if lt < 8.24: return 3 * math.pi
    w1, w2, a, L = math.pi / .4, math.pi / .9, 10, 1.5
    x = min(1, max(0, (lt - a) / L))
    S = 0 if lt < a else (lt - a - L) + L / 2 if lt > a + L else L * (x ** 3 - x ** 4 / 2)
    return 3 * math.pi + w1 * (lt - 8.24) - (w1 - w2) * S
m.place(chuff(.3), 17.6 + 4.0, 1); m.place(chuff(.3), 17.6 + 7.6, 1)              # the two slow strokes
prev = theta(8.24)
for f in range(int(8.24 * 30), int(14.08 * 30)):
    th = theta(f / 30)
    if math.floor(th / math.pi) != math.floor(prev / math.pi): m.place(chuff(0.3), 17.6 + f / 30, 1, pan=0.15)
    prev = th
for i in range(10): m.place(chuff(0.42), 31.68 + 0.2 + i * 0.38, 1)               # chimney chuffs
for i in range(18): m.place(chuff(0.25), 35.44 + i * 0.28, 1, pan=-0.1)          # running
m.place(whistle(), 37.0, 1)
m.place(pop(600, 1200, 0.3), 40.64, 1)                                             # FOLLOW pop
jt = t(3.6); m.place((sweep(120, 900, 3.6) * 0.2 + filt(noise(3.6), 'bandpass', [400, 3000]) * 0.3) * (jt / 3.6) ** 1.5, 41.0, 0.5)  # jet spool-up
m.L *= 0.3; m.R *= 0.3  # bed + SFX sit well under the voice
m.place(vo, 0, 1.0)
m.write('mix.wav', fade=0.6)
print('wrote mix.wav', m.n / SR)
