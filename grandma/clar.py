import sys, json, numpy as np, soundfile as sf, warnings; warnings.filterwarnings('ignore'); from mos import mos
def lines(wav, tl):
    y, sr = sf.read(wav); y = y if y.ndim == 1 else y.mean(1); b = 0; o = []
    for s in tl['shots']:
        for l in s['L']: o.append((s['id'], l['who'], *mos(y[int((b + l['t0']) * sr):int((b + l['t1']) * sr)], sr)))
        b += s['dur']
    return o
if __name__ == '__main__':
    o = lines(sys.argv[1], json.load(open(sys.argv[2]))); m = np.array([q[2:] for q in o if q[1] == 'M']); print(sys.argv[1], 'Max clarity', m.mean(0).round(2), 'worst lines', sorted((q[2], q[0]) for q in o)[:4], 'others', [(q[1], q[2]) for q in o if q[1] != 'M'])
