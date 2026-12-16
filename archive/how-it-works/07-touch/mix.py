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
DUR = 44.16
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
def bubbles(sec, g=0.12):
    out = np.zeros(int(SR * sec))
    for i in range(int(sec * 9)):
        at = int(rng.random() * (len(out) - SR // 8)); p = pop(300 + rng.random() * 500, 700 + rng.random() * 700, g)
        out[at:at + len(p)] += p
    return out
ping = lambda f=1760, g=0.2: np.sin(2 * np.pi * f * t(0.25)) * np.exp(-t(0.25) * 18) * g
for c in (3.92, 5.68, 10.08, 13.28, 19.68, 26.96, 30.24, 34.32, 40.16):
    m.place(whoosh(0.6), c - 0.35, 0.5)
m.place(tick(True), 0.45, 1.5); m.place(ping(1320, 0.2), 0.5)                  # finger tap works
m.place(tick(False), 2.85, 1.5)                                                # nail: dull tap, nothing
m.place(riser(1.6), 3.95, 0.3)                                                 # layers lift apart
m.place(roar(4.4, 4000, 9000, 0.04), 5.7)                                      # faint electric hum
for k in range(6): m.place(ping(2093 + k * 40, 0.08), 10.4 + k * 0.12)        # charge comes on
m.place(pop(400, 900, 0.3), 16.3); m.place(roar(3.0, 3000, 8000, 0.05), 17.4)  # touch + charge flows
for k in range(28): m.place(tick(k % 2 == 0), 19.8 + k * 0.23, 0.6)           # scanning
m.place(ping(2637, 0.25), 25.8)                                                # found it
m.place(pop(600, 1200, 0.35), 28.5)                                            # crossing
m.place(tick(True), 30.9, 1.3); m.place(tick(True), 31.0, 1.3); m.place(whoosh(0.8), 31.6, 0.5)  # pinch
m.place(thud(), 35.9, 0.4)                                                     # glove, nothing
m.place(pop(600, 1200, 0.3), 40.16, 1)                                         # FOLLOW
m.place(whoosh(1.5), 41.2, 0.6); m.place(roar(1.6, 200, 1500, 0.2), 41.4)      # flush
m.L *= 0.3; m.R *= 0.3  # bed + SFX sit well under the voice
m.place(vo, 0, 1.0)
m.write('mix.wav', fade=0.6)
print('wrote mix.wav', m.n / SR)
