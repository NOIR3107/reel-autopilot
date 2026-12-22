import sys, re, json, difflib, numpy as np, librosa; sys.path.insert(0, '.')
import cut
for e in map(int, sys.argv[1:]):                                                 # can a listener still make out every line under the music?
    y, _ = librosa.load(f'final{e}.wav', sr=16000); tl = json.load(open(f'tl{e}.json')); b = 0; bad = []; n = 0
    for s in tl['shots']:
        for l in s['L']: n += 1; h, _ = cut.hear(y[int(max(0, (b + l['t0'] - .15)) * 16000):int((b + l['t1'] + .2) * 16000)]); r = difflib.SequenceMatcher(None, ''.join(cut.norm(l['text'])), ''.join(cut.norm(h))).ratio(); r < .85 and bad.append((s['id'], l['text'], h, round(r, 2)))
        b += s['dur']
    print(e, f'{n - len(bad)}/{n} lines clear in the full mix', bad)
