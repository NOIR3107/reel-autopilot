"""Pick the best take of every line, tighten pauses, time every word, write tl<ep>.json and vo<ep>.wav.  cut.py [ep ...]"""
import sys, json, re, difflib, os, numpy as np, librosa, soundfile as sf
import va
from mos import mos
from scripts import EP
D = '/home/claude/reel-autopilot/voice/'; SR = 48000; N2 = {'74': 'seventy four', '1974': 'nineteen seventy four', '102': 'a hundred and two', '20': 'twenty', '40': 'forty', '5': 'five', '4': 'four', '3': 'three', '2': 'two', '1': 'one', '6': 'six', '8': 'eight', 'mr': 'mister', 'mom': 'mom', 'math': 'maths', 'okay': 'ok'}
def norm(s): s = re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('-', ' ').replace("’", "'")); return ' '.join(N2.get(w, w) for w in s.split()).split()
def hear(y16):
    s = va.r.create_stream(); s.accept_waveform(16000, np.concatenate([np.zeros(4000, np.float32), y16, np.zeros(6000, np.float32)])); va.r.decode_stream(s); r = s.result; W = []
    for t, a in zip(r.tokens, r.timestamps):
        if t.startswith(' ') or not W: W.append([t.strip(), max(0, a - .25)])
        else: W[-1][0] += t
    return r.text, W
def tighten(y, sr, cap=.30):                                                  # long silences inside a line become short ones
    iv = librosa.effects.split(y, top_db=36, frame_length=1024, hop_length=128); iv = [[max(0, a - int(.02 * sr)), min(len(y), b + int(.05 * sr))] for a, b in iv]; m = [iv[0]]
    for a, b in iv[1:]:
        if a - m[-1][1] < .04 * sr: m[-1][1] = b
        else: m.append([a, b])
    m = [x for x in m if np.abs(y[x[0]:x[1]]).max() > .05 * np.abs(y).max()]; out = []
    for i, (a, b) in enumerate(m):
        if i: g = min(a - m[i - 1][1], int(cap * sr)); out.append(np.zeros(g, np.float32))
        x = y[a:b].copy(); n = min(len(x) // 2, int(.008 * sr)); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); out.append(x)
    return np.concatenate(out)
CACHE = json.load(open('takes.json')) if os.path.exists('takes.json') else {}
def best(folder, i, text, who):
    key = f'{folder}/{i}'; lim = dict(M=(90, 320), N=(90, 420), G=(90, 450), B=(50, 300), D=(70, 300), O=(60, 260))[who]
    if key not in CACHE:
        c = []
        for k in range(3):
            y, _ = librosa.load(f'{D}{folder}/{i:02d}_{k}.wav', sr=24000); y = tighten(y, 24000); y16 = librosa.resample(y, orig_sr=24000, target_sr=16000); h, _ = hear(y16); a, b = norm(text), norm(h); ok = difflib.SequenceMatcher(None, ''.join(a), ''.join(b)).ratio(); f0, v, _ = librosa.pyin(y16, fmin=lim[0], fmax=lim[1], sr=16000); r = librosa.feature.rms(y=y16)[0][:len(f0)]; q = v & (r > r.max() * .15); mv = float(np.percentile(12 * np.log2(f0[q]), 92) - np.percentile(12 * np.log2(f0[q]), 8)) if q.sum() > 6 else 0; med = float(np.median(f0[q])) if q.sum() > 6 else 0
            c.append(dict(k=k, ok=round(ok, 3), move=round(mv, 1), hz=round(med), sec=round(len(y) / 24000, 2), heard=h, mos=mos(y, 24000)[1], rate=round(len(text.split()) / (len(y) / 24000), 2)))
        CACHE[key] = c
    c = CACHE[key]; hz = 130 if who == 'M' else 0
    return max(c, key=lambda t: t['ok'] * 40 + t['mos'] * 6 + min(t['move'], 12) * .15 - (abs(np.log2(max(60, t['hz']) / hz)) * 5 if hz else 0) - max(0, 2.2 - t['rate']) * 4)
def line(folder, i, text, who, tempo):
    t = best(folder, i, text, who); y, _ = librosa.load(f'{D}{folder}/{i:02d}_{t["k"]}.wav', sr=24000); y = tighten(y, 24000)
    if tempo != 1: y = librosa.effects.time_stretch(y, rate=tempo, n_fft=1024)
    h, W = hear(librosa.resample(y, orig_sr=24000, target_sr=16000)); ws = text.split(); key = lambda s: re.sub(r"[^a-z0-9]", '', s.lower()); A = [key(w) for w in ws]; B = [key(w) for w, _ in W]; at = [None] * len(ws)
    for a, b, n in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for q in range(n): at[a + q] = W[b + q][1]
    dur = len(y) / 24000; at[0] = 0. if at[0] is None else min(at[0], .12); pts = [q for q in range(len(ws)) if at[q] is not None] + [len(ws)]; T = [*at, dur]
    for a, b in zip(pts, pts[1:]):
        w = np.cumsum([0] + [len(A[q]) + 2 for q in range(a, b)])
        for q in range(a + 1, b): T[q] = T[a] + (T[b] - T[a]) * w[q - a] / w[-1]
    return y, [dict(w=w, t=float(a)) for w, a in zip(ws, T)], t
def polish(y):
    from scipy.signal import butter, sosfiltfilt
    x = librosa.resample(y.astype(np.float64), orig_sr=24000, target_sr=SR); x = sosfiltfilt(butter(2, 75, 'highpass', fs=SR, output='sos'), x); x = x + .18 * sosfiltfilt(butter(1, [2500, 6500], 'bandpass', fs=SR, output='sos'), x)
    k = int(.25 * SR); w = np.hanning(k); w /= w.sum(); e = np.sqrt(np.maximum(np.convolve(x ** 2, w, 'same'), 1e-9)); x = x * np.clip((e / np.percentile(e, 70)) ** -.35, .7, 1.6); return (x / np.sqrt((x[np.abs(x) > .02 * np.abs(x).max()] ** 2).mean()) * .13).astype(np.float32)
CH = {}; [CH.setdefault(w, []).append((e, x)) for e, (_, S) in EP.items() for _, L, _ in S for w, x, _ in L if w != 'M']
CF = dict(N='ng-cN2', B='ng-cB', D='ng-cD', G='ng-cG', O='ng-cO')
def run(e):
    title, S = EP[e]; M = [x for _, L, _ in S for w, x, _ in L if w == 'M']; h = (len(M) + 1) // 2; mi = 0; shots, VO, base = [], [], 0; low = []
    for sid, L, hold in S:
        c = 0.; ls = []; pcs = []
        for w, x, g in L:
            if w == 'M': f, i = (f'ng-{e}a', mi) if mi < h else (f'ng-{e}b', mi - h); mi += 1
            else: f, i = CF[w], [q[1] for q in CH[w]].index(x)
            y, W, t = line(f, i, x, w, 1.); c += g; ls.append(dict(who=w, text=x, t0=round(c, 3), t1=round(c + len(y) / 24000, 3), words=[dict(w=q['w'], t=round(c + q['t'], 3)) for q in W])); pcs.append((c, w, polish(y))); c += len(y) / 24000
            if t['ok'] < .93: low.append((sid, w, x, t))
        n = round((c + hold) * 30); dur = n / 30; amp = {}
        for a, w, y in pcs: E = np.array([np.sqrt((y[int(q * SR / 50):int(q * SR / 50) + 1600] ** 2).mean()) if q * SR / 50 < len(y) else 0 for q in range(int(len(y) / SR * 50) + 1)]); E = np.clip((E / .17 - .12) * 1.15, 0, 1); A = amp.setdefault(w, [0.] * (int(dur * 50) + 3)); s0 = int(a * 50); [A.__setitem__(s0 + q, round(float(v), 2)) for q, v in enumerate(E) if s0 + q < len(A)]
        shots.append(dict(id=sid, dur=dur, frames=n, L=ls, amp=amp)); VO += [(base + a, w, y) for a, w, y in pcs]; base += dur
    v = np.zeros(int(base * SR) + SR, np.float32)
    for a, w, y in VO:
        if w == 'B': from scipy.signal import butter, sosfilt; y = np.tanh(sosfilt(butter(4, [420, 3000], 'bandpass', fs=SR, output='sos'), y) * 2.5) * .22
        s = int(a * SR); v[s:s + len(y)] += y
    sf.write(f'vo{e}.wav', v[:int(base * SR)], SR); json.dump(dict(ep=e, title=title, shots=shots), open(f'tl{e}.json', 'w')); json.dump(CACHE, open('takes.json', 'w')); print(e, title, f'{base:.1f}s', sum(s['frames'] for s in shots), 'frames'); [print('   check', q[0], q[1], repr(q[2]), '->', repr(q[3]['heard']), q[3]['ok']) for q in low]
if __name__ == '__main__':
    for e in map(int, sys.argv[1:] or EP): run(e)
