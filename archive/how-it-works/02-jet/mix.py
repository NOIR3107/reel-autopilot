# Soundtrack for the steam engine explainer: voice + calm documentary bed + SFX -> mix.wav (48 kHz stereo)
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
sys.path.insert(0, '/root/reel-autopilot/tools')
from synth import SR, t, filt, sweep, whoosh, thud, pop, riser, impact, note, tick, Mix, rng

sr, vo = wavfile.read('audio/vo.wav')
vo = vo.astype(np.float64) / 32768
assert sr == 24000
vo = resample_poly(vo, 2, 1)  # 24k -> 48k (placing 24k samples in a 48k mix doubles the speed)
DUR = 42.64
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

# # ---- SFX
def noise(sec): return rng.standard_normal(int(SR * sec))
def roar(sec, lo=80, hi=900, g=0.25):
    tt = t(sec); return filt(noise(sec), 'bandpass', [lo, hi]) * np.minimum(1, tt / 0.4) * np.minimum(1, (sec - tt) / 0.4) * g
def whine(sec, f0, f1, g=0.05):
    tt = t(sec); return sweep(f0, f1, sec) * np.minimum(1, tt / 0.3) * np.minimum(1, (sec - tt) / 0.3) * g
for c in (4.48, 6.32, 8.88, 15.6, 18.16, 21.04, 28.0, 32.16, 38.48):
    m.place(whoosh(0.6), c - 0.35, 0.5)
m.place(roar(6.3, 60, 700, 0.3), 0.0)                       # airliner overhead
m.place(roar(2.6, 200, 2500, 0.25) + whine(2.6, 300, 900, 0.06), 6.32)   # fan spins up, air rushing in
m.place(whine(6.7, 1200, 3200, 0.05) + roar(6.7, 400, 3000, 0.12), 8.88)  # compressor whine rising
m.place(impact(), 16.8, 0.5); m.place(roar(2.0, 60, 600, 0.35), 16.9)    # ignition
m.place(roar(2.9, 60, 1200, 0.4), 18.16)                     # exhaust blast
m.place(whine(5.2, 2200, 2600, 0.04) + roar(5.2, 100, 900, 0.18), 21.04)  # turbine spinning
for at, fx, g in ((26.24, whoosh(0.4), 0.8), (26.56, pop(300, 900, 0.5), 1), (27.04, impact(), 0.6), (27.44, whoosh(0.6), 0.9)):
    m.place(fx, at, g)                                       # suck / squeeze / bang / blow
m.place(roar(4.2, 60, 900, 0.3), 28.0)                      # flyby
m.place(whoosh(1.4), 33.6, 0.6)
m.place(pop(600, 1200, 0.3), 38.48, 1)                       # FOLLOW
m.place(roar(4.0, 50, 120, 0.15), 38.6)                      # fridge hum
m.place(tick(True), 38.9, 1.5)                                # door click
m.L *= 0.3; m.R *= 0.3  # bed + SFX sit well under the voice
m.place(vo, 0, 1.0)
m.write('mix.wav', fade=0.6)
print('wrote mix.wav', m.n / SR)
