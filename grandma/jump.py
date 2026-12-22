"""One-frame glitches: a frame unlike both neighbours while the neighbours match each other."""
import sys, json, cv2, numpy as np
for e in sys.argv[1:]:
    tl = json.load(open(f'tl{e}.json')); c = cv2.VideoCapture(f'out/ep{e}.mp4'); F = []
    while True:
        ok, f = c.read()
        if not ok: break
        F.append(cv2.resize(f, (108, 192), interpolation=cv2.INTER_AREA).astype(np.int16))
    F = np.array(F); d1 = np.abs(F[1:] - F[:-1]).mean((1, 2, 3)); d2 = np.abs(F[2:] - F[:-2]).mean((1, 2, 3)); b = np.cumsum([0] + [s['frames'] for s in tl['shots']]); g = [(i + 1) for i in range(len(d2)) if min(d1[i], d1[i + 1]) > 5 and d2[i] < .5 * min(d1[i], d1[i + 1])]
    still = [s['id'] for s, a, z in zip(tl['shots'], b, b[1:]) if np.median(d1[a + 5:z - 6]) < .35]; dark = [i for i in range(len(F)) if F[i].mean() < 18]
    print(e, len(F), 'frames; glitches:', [(next(s['id'] for s, a, z in zip(tl['shots'], b, b[1:]) if a <= i < z), i) for i in g][:20], '; frozen shots:', still, '; black frames:', len(dark))
