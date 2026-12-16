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
DUR = 47.99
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
def gurgle(sec, g=0.25):
    out = np.zeros(int(SR * sec))
    for i in range(int(sec * 7)):
        at = int(rng.random() * (len(out) - SR // 6)); p = sweep(120 + rng.random() * 200, 300 + rng.random() * 300, 0.15) * np.exp(-t(0.15) * 18) * g
        out[at:at + len(p)] += p
    return out
for c in (2.88, 5.84, 7.6, 11.76, 15.6, 21.28, 26.4, 32.72, 38.8, 43.92):
    m.place(whoosh(0.6), c - 0.35, 0.5)
m.place(tick(False), 7.85, 1.6); m.place(thud(), 9.7, 0.3)                    # handle click, flapper lifts
m.place(roar(3.8, 150, 2500, 0.35), 11.8)                                      # water dumps
m.place(roar(5.6, 200, 1800, 0.18), 15.7)                                      # bowl rising, trap filling
m.place(roar(5.0, 80, 900, 0.45) + whoosh(1.5)[:0].sum() * 0, 21.4)            # siphon WHOOSH
m.place(whoosh(1.5), 21.4, 0.8)
m.place(gurgle(4.0), 28.0)                                                     # the gurgle
m.place(roar(5.8, 1500, 6000, 0.08), 33.6)                                     # tank refilling hiss
m.place(tick(True), 38.2, 1.2)                                                 # valve shuts
m.place(pop(600, 1200, 0.3), 43.92, 1)                                         # FOLLOW
m.place(tick(True), 45.3, 1.6); m.place(tick(False), 45.42, 1.4)               # key clicks in
m.L *= 0.3; m.R *= 0.3  # bed + SFX sit well under the voice
m.place(vo, 0, 1.0)
m.write('mix.wav', fade=0.6)
print('wrote mix.wav', m.n / SR)
