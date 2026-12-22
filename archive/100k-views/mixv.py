"""Final sound: Chatterbox voice cut into phrases on the picture, ACE-Step track A on the beat grid, effects. mixv.py -> reel_v.wav, story_v.wav"""
import numpy as np, librosa, subprocess, json
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt
SR = 48000; D = '/root/reel-autopilot/voice/k100-cb/'
def f0move(y, sr):                                                            # pitch movement on loud voiced speech only
    f, v, _ = librosa.pyin(y, fmin=75, fmax=380, sr=sr); r = librosa.feature.rms(y=y)[0][:len(f)]; k = v & (r > r.max() * .15); return np.percentile(12 * np.log2(f[k]), 92) - np.percentile(12 * np.log2(f[k]), 8) if k.sum() > 5 else 0
def phrases(y, sr):                                                           # split at pauses longer than .17 s
    iv = librosa.effects.split(y, top_db=32, frame_length=1024, hop_length=128); out = [list(iv[0])]
    for a, b in iv[1:]:
        if a - out[-1][1] < .17 * sr: out[-1][1] = b
        else: out.append([a, b])
    out = [(a, b) for a, b in out if b - a > .12 * sr and np.sqrt((y[a:b] ** 2).mean()) > .12 * np.abs(y).max() * .35]
    return [np.concatenate([y[max(0, a - int(.03 * sr)):min(len(y), b + int(.09 * sr))]]) for a, b in out]
# line: (take, phrase start times; None = straight after the previous one, end limit)
import sys
PICK = json.load(open('pick.json')) if len(sys.argv) < 2 else None
if PICK is None:
    for i in range(11):
        for k in range(3):
            y, sr = librosa.load(f'{D}{i:02d}_{k}.wav', sr=24000); p = phrases(y, sr); print(i, k, 'move %.1f' % f0move(y, sr), 'phrases', [round(len(x) / sr, 2) for x in p])
    raise SystemExit
def polish(x):
    x = sosfiltfilt(butter(2, 85, 'highpass', fs=SR, output='sos'), x); x = x + .35 * sosfiltfilt(butter(2, [2500, 6500], 'bandpass', fs=SR, output='sos'), x)
    e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; g = np.minimum(1, (e / np.percentile(e, 75)) ** -.35); x = x * np.maximum(g, .5); x /= np.sqrt((x[np.abs(x) > .02 * np.abs(x).max()] ** 2).mean()); n = int(.012 * SR); x[:n] *= np.linspace(0, 1, n); n = int(.05 * SR); x[-n:] *= np.linspace(1, 0, n); return x * .13
def voice(plan, dur):
    vo = np.zeros(int(dur * SR)); log = []
    for i, k, starts, tempo in plan:
        y, sr = librosa.load(f'{D}{i:02d}_{k}.wav', sr=24000); p = phrases(y, sr); cur = 0
        for n, x in enumerate(p):
            if tempo != 1: x = librosa.effects.time_stretch(x, rate=tempo)
            x = polish(librosa.resample(x, orig_sr=sr, target_sr=SR)); at = starts[n] if n < len(starts) and starts[n] is not None else cur + .10
            assert at >= cur - .12, (i, n, at, cur); a = int(at * SR); vo[a:a + len(x)] += x[:len(vo) - a]; cur = at + len(x) / SR; log.append((i, n, round(at, 2), round(cur, 2)))
    return vo, log
def track(segs, dur):                                                         # [(T0, T1, track time)] with short crossfades
    m, _ = librosa.load('m/a-futurebass.mp3', sr=SR, mono=False); out = np.zeros((2, int(dur * SR))); f = int(.02 * SR)
    for T0, T1, s in segs:
        a, n = int(T0 * SR), int((T1 - T0) * SR); x = m[:, int(s * SR):int(s * SR) + n + f].copy(); n2 = min(x.shape[1], out.shape[1] - a); x = x[:, :n2]
        if T0 > 0: x[:, :f] *= np.linspace(0, 1, f)
        if T1 < dur: x[:, -f:] *= np.linspace(1, 0, f)
        out[:, a:a + n2] += x
    return out
def curve(pts, n): return np.interp(np.arange(n) / SR, [p[0] for p in pts], [p[1] for p in pts])
def build(name, plan, segs, dry, level, dur):
    vo, log = voice(plan, dur); mu = track(segs, dur); n = mu.shape[1]; lp = sosfilt(butter(4, 650, 'lowpass', fs=SR, output='sos'), mu, axis=1); w = curve(dry, n); mu = (mu * w + lp * (1 - w) * 1.25) * curve(level, n)
    e = np.convolve(np.abs(vo), np.ones(int(.12 * SR)) / int(.12 * SR), 'same'); e = np.minimum(1, e / .05); k = int(.10 * SR); e = np.convolve(e, np.ones(k) / k, 'same'); duck = 1 - .60 * e
    _, fx = wavfile.read(f'sfx_{name}.wav'); fx = fx[:n].T.astype(float) / 32768; fx = np.pad(fx, ((0, 0), (0, n - fx.shape[1])))
    mix = mu * .64 * duck + fx * .42 * (1 - .35 * e) + vo * 1.55; v = np.sqrt((vo[e > .8] ** 2).mean()) * 1.55; bg = mix - vo * 1.55; print(name, 'voice over background %.1f dB' % (20 * np.log10(v / np.sqrt((bg[:, e > .8] ** 2).mean()))), log)
    pk = np.abs(mix).max(); mix = np.tanh(mix / pk * 1.35) * .85; f = int(.3 * SR); mix[:, -f:] *= np.linspace(1, 0, f); wavfile.write(f'{name}_v.wav', SR, (mix.T * 32767).astype(np.int16)); wavfile.write(f'{name}_vo.wav', SR, (np.clip(vo * 3, -1, 1) * 32767).astype(np.int16))
build('reel', PICK['reel'], [(0, 3, 1), (3, 25, 0), (25, 27, 6), (27, 31, 32), (31, 33.5, 38)], [(0, 1), (17.9, 1), (18.2, 0), (24, .1), (25.2, 1)], [(0, .8), (10.9, 1.), (11, 1), (18, 1), (18.2, .8), (25, .8), (27, 1.05), (33.5, 1)], 33.5)
build('story', PICK['story'], [(0, 3, 5), (3, 9, 8)], [(0, 1)], [(0, 1)], 9.)
