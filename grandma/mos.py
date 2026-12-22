import numpy as np, librosa, warnings; warnings.filterwarnings('ignore')
from speechmos import dnsmos
def mos(y, sr):
    y = librosa.resample(y.astype(np.float64), orig_sr=sr, target_sr=16000) if sr != 16000 else y; y = y / max(1e-6, np.abs(y).max()) * .7
    while len(y) < 16000 * 9.1: y = np.r_[y, np.zeros(4800), y]
    r = dnsmos.run(y.astype(np.float32), 16000); return round(float(r['sig_mos']), 2), round(float(r['ovrl_mos']), 2), round(float(r['p808_mos']), 2)
