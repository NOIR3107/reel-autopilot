"""Focus blur, warm grade, glow, grain, captions. post.py <tl.json> <dir> <out.mp4|sheet.jpg>"""
import sys, json, glob, os, re, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
for w in (700, 800):
    if not os.path.exists(f'b{w}.ttf'): f = TTFont(f'site/fonts/baloo-2-latin-{w}-normal.woff2'); f.flavor = None; f.save(f'b{w}.ttf')
F = lambda s, w=800: ImageFont.truetype(f'b{w}.ttf', s)
W, H = 1080, 1920
def chunks(tl):                                                               # 1-3 word captions: (shot, t0, t1, text)
    out = []
    for i, s in enumerate(tl['shots']):
        c = []
        for l in s['L']:
            q, g = l['words'], []
            for n, w in enumerate(q):
                g.append(w); end = n + 1 == len(q); t = w['w']
                if end or t[-1] in '.!?,' or len(g) == 3 or sum(len(x['w']) + 1 for x in g) + len(q[n + 1]['w']) > 17:
                    c.append([i, g[0]['t'], l['t1'] + .15 if end else q[n + 1]['t'], ' '.join(x['w'] for x in g).rstrip(',.').replace('...', '')]); g = []
        for a, b in zip(c, c[1:]): a[2] = b[1] if b[1] - a[2] < .35 else a[2] + .1
        if c: c[-1][2] = min(s['dur'], c[-1][2] + .35)
        out += c
    return out
def sprite(s):                                                                # caption drawn once, blended many times
    f = F(76); w = f.getlength(s); f = F(int(76 * min(1, 900 / w))); w = f.getlength(s); X, Y = int(w) + 130, 170; l = Image.new('RGBA', (X, Y)); d = ImageDraw.Draw(l); d.rounded_rectangle([27, 34, X - 27, Y - 34], 42, fill=(22, 14, 20, 178)); l = l.filter(ImageFilter.GaussianBlur(5)); ImageDraw.Draw(l).text((X / 2, Y / 2 + 5), s, font=f, fill=(255, 252, 243), anchor='mm', stroke_width=3, stroke_fill=(22, 14, 20)); return np.asarray(l)
def card(a, b):
    l = Image.new('RGBA', (W, 330)); d = ImageDraw.Draw(l); d.text((540, 120), a, font=F(122), fill=(20, 10, 16, 210), anchor='mm', stroke_width=14, stroke_fill=(20, 10, 16, 210)); l = l.filter(ImageFilter.GaussianBlur(6)); d = ImageDraw.Draw(l); d.text((540, 116), a, font=F(122), fill=(255, 205, 74), anchor='mm', stroke_width=7, stroke_fill=(27, 16, 19)); d.text((540, 226), b, font=F(60), fill=(255, 252, 243), anchor='mm', stroke_width=6, stroke_fill=(27, 16, 19)); return np.asarray(l)
def put(a, sp, cx, cy, k=1., al=1.):
    if k != 1: sp = cv2.resize(sp, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    h, w = sp.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2); x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h); s = sp[y0 - y:y1 - y, x0 - x:x1 - x]; q = s[..., 3:4].astype(np.float32) / 255 * al; r = a[y0:y1, x0:x1]; r[:] = (r * (1 - q) + s[..., 2::-1] * q).astype(np.uint8)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); VIG = 1 - .40 * np.clip(((X - 540) / 760) ** 2 + ((Y - 940) / 1230) ** 2 - .25, 0, 1) ** 1.1; VIG3 = np.repeat((VIG * 255).astype(np.uint8)[..., None], 3, 2)
rg = np.random.default_rng(3); GR = [np.repeat(np.clip(128 + cv2.GaussianBlur(rg.normal(0, 1, (H + 64, W + 64)).astype(np.float32), (0, 0), .8) * 4, 0, 255).astype(np.uint8)[..., None], 3, 2) for _ in range(3)]
t = np.arange(256) / 255; LUT = np.zeros((1, 256, 3), np.uint8)
for c, (lo, hi) in enumerate(((66, 170), (44, 222), (56, 255))): v = np.arange(256) * .90 + .10 * (lo * (1 - t) + hi * t); LUT[0, :, c] = np.clip((v - 122) * 1.03 + 129, 0, 255)
def grade(a, d, m, n):
    h, w = a.shape[:2]; k = w / 1080; q = cv2.resize(d, (w // 2, h // 2), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255; coc = np.clip((np.abs(q - 1 / m['focus']) - .022) * 85 * m['dof'], 0, 9) * k; coc = cv2.GaussianBlur(coc, (0, 0), 1.3 * k)
    hf = cv2.resize(a, (w // 2, h // 2), interpolation=cv2.INTER_AREA); out = a
    for s in (2.2, 5, 9):                                                     # blur layers at half size, never letting sharp things bleed outwards
        wt = np.clip(coc / (s * .6 * k), .03, 1); num = cv2.GaussianBlur(hf.astype(np.float32) * wt[..., None], (0, 0), s * k / 2); b = np.clip(num / cv2.GaussianBlur(wt, (0, 0), s * k / 2)[..., None], 0, 255).astype(np.uint8); g = (np.clip((coc - s * .45 * k) / (s * .45 * k), 0, 1) * 255).astype(np.uint8); b = cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR); g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR); g3 = cv2.merge([g, g, g]); out = cv2.add(cv2.multiply(out, 255 - g3, scale=1 / 255), cv2.multiply(b, g3, scale=1 / 255))
    a = out if w == W else cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC)
    if w < W: a = cv2.addWeighted(a, 1.35, cv2.GaussianBlur(a, (0, 0), 1.6), -.35, 0)
    if m['mb'] > .03: K = int(4 + 190 * m['mb']) | 1; a = cv2.blur(a, (K, 1)); a = cv2.blur(a, (K // 2 | 1, 1))
    s = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA); g = cv2.resize(cv2.GaussianBlur(cv2.subtract(s, (185, 185, 185, 0)), (0, 0), 6), (W, H)); a = cv2.add(a, cv2.multiply(255 - a, g, scale=.8 / 255)); a = cv2.LUT(a, LUT)
    if m['sepia']: L = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255; a = cv2.addWeighted((np.array([38, 52, 66], np.float32) * (1 - L) + np.array([186, 226, 246], np.float32) * L).astype(np.uint8), .82, a, .18, 0)
    a = cv2.multiply(a, VIG3, scale=1 / 255); o = (n * 37) % 64; p = (n * 23) % 64; return cv2.subtract(cv2.add(a, GR[n % 3][o:o + H, p:p + W]), (128, 128, 128, 0)) if False else np.clip(a.astype(np.int16) + GR[n % 3][o:o + H, p:p + W] - 128, 0, 255).astype(np.uint8)
def frame(f, C, tl, cache, n):
    m = json.load(open(f + '.json')); a = grade(cv2.imread(f + '.jpg'), cv2.imread(f + 'd.jpg', 0), m, n); T = m['T']
    for i, t0, t1, s in C:
        if i == m['i'] and t0 - .03 <= T < t1: k = min(1, (T - t0 + .06) / .1); put(a, cache.setdefault(s, sprite(s)) if s not in cache else cache[s], 540, 1462, .82 + .18 * k); break
    sh = tl['shots'][m['i']]; e = tl['ep']
    if m['i'] == 1 and T < 1.5: k = min(1, T / .16); put(a, cache.setdefault('#t', card(tl['title'].upper(), f'NORMAL GRANDMA  ·  EPISODE {e}')), 540, 360, (.7 + .3 * k) * (min(1, 940 / F(122).getlength(tl['title'].upper()))), min(1, (1.5 - T) / .15))
    if m['i'] == len(tl['shots']) - 1:
        l = sh['L'][-1]; t = next((w['t'] for w in l['words'] if w['w'] == 'Follow'), l['t1'] + 1.0)
        if T > t: k = min(1, (T - t) / .16); put(a, cache.setdefault('#n', card('NORMAL?', '0 / 5' if e < 6 else 'THE END')), 540, 360, .7 + .3 * k)
    return a
if __name__ == '__main__':
    cv2.setNumThreads(2); tl = json.load(open(sys.argv[1])); fs = sorted((f[:-5] for f in glob.glob(sys.argv[2] + '/*.json')), key=lambda f: (json.load(open(f + '.json'))['i'], json.load(open(f + '.json'))['T'])); C = chunks(tl); cache = {}
    if sys.argv[3].endswith('.mp4'):
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', '60', sys.argv[3]], stdin=subprocess.PIPE)
        for n, f in enumerate(fs): p.stdin.write(frame(f, C, tl, cache, int(os.path.basename(f))).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    ims = [cv2.resize(frame(f, C, tl, cache, n), (324, 576), interpolation=cv2.INTER_AREA) for n, f in enumerate(fs)]; c = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    while len(ims) % c: ims.append(np.zeros((576, 324, 3), np.uint8))
    cv2.imwrite(sys.argv[3], np.vstack([np.hstack(ims[i:i + c]) for i in range(0, len(ims), c)]), [1, 88])
