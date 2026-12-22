"""Camera focus blur, warm grade, glow, grain, captions. python3 post.py 1,2,..."""
import sys, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
import os
for w in (700, 800):
    if not os.path.exists(f'b{w}.ttf'): f = TTFont(f'site/fonts/baloo-2-latin-{w}-normal.woff2'); f.flavor = None; f.save(f'b{w}.ttf')
F = lambda s, w=800: ImageFont.truetype(f'b{w}.ttf', s)
CAP = {1: "That's my grandma.", 2: 'She looked at it.', 3: 'It ran away.', 4: 'I have five proofs.', 5: "It's a phone call.", 6: 'Nobody takes them off.', 7: 'They voted out Tuesday.', 8: 'He paid it. Crying.', 9: 'She opens it.', 10: 'My drawings.', 11: 'See? Normal.', 12: '"...Boss?"'}
CARD = {12: ('NORMAL?', '0 / 5')}
def text(im, xy, s, f, fill, stroke=0, sf=None): ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=sf)
def run(n, caps=True):
    a = cv2.imread(f'raw/{n}.png').astype(np.float32); d = cv2.imread(f'raw/{n}d.png').astype(np.float32); m = json.load(open(f'raw/{n}.json')); H, W = a.shape[:2]; k = W / 1080
    z = np.maximum((d[..., 2] + d[..., 1] / 255) / 255 * 25, .3); coc = np.clip((np.abs(1 / z - 1 / m['focus']) - .022) * 85 * m.get('dof', 1), 0, 9) * k; coc = cv2.GaussianBlur(coc, (0, 0), 1.5 * k)
    out = a.copy(); w = np.clip(coc / (1.2 * k), .02, 1)[..., None]
    for s in (2, 4, 6.5, 9): b = cv2.GaussianBlur(a * w, (0, 0), s * k); q = cv2.GaussianBlur(w[..., 0], (0, 0), s * k)[..., None]; t = np.clip((coc - (s - 2) * k) / (2 * k), 0, 1)[..., None]; out = out * (1 - t) + b / q * t
    if m.get('mb'): K = 61; ker = np.zeros((K, K), np.float32); cv2.line(ker, (0, 36), (60, 24), 1, 2); b = cv2.filter2D(out, -1, ker / ker.sum()); t = np.clip((coc - 2.2 * k) / (2.5 * k), 0, .85)[..., None]; out = out * (1 - t) + b * t
    a = cv2.resize(out, (1080, 1920), interpolation=cv2.INTER_AREA)
    g = cv2.GaussianBlur(np.maximum(a - 185, 0), (0, 0), 22); a = 255 - (255 - a) * (1 - np.clip(g / 255 * .8, 0, 1)); L = a @ np.array([.114, .587, .299], np.float32)
    t = (L / 255)[..., None]; a = a * (1 - .10) + .10 * (np.array([66, 44, 56], np.float32) * (1 - t) + np.array([170, 222, 255], np.float32) * t); a = (a - 122) * 1.02 + 128
    if m['sepia']: L = a @ np.array([.114, .587, .299], np.float32); t = np.clip(L / 255, 0, 1)[..., None]; a = np.array([38, 52, 66], np.float32) * (1 - t) + np.array([190, 226, 243], np.float32) * t
    Y, X = np.mgrid[0:1920, 0:1080].astype(np.float32); v = ((X - 540) / 760) ** 2 + ((Y - 940) / 1230) ** 2; a *= (1 - .42 * np.clip(v - .25, 0, 1) ** 1.1)[..., None]
    r = np.random.default_rng(n); gr = cv2.GaussianBlur(r.normal(0, 1, (1920, 1080)).astype(np.float32), (0, 0), .8); a += (gr * 5.5)[..., None]
    if m['sepia']:
        for _ in range(5): x = int(r.uniform(0, 1080)); a[:, x:x + 2] += 22
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[..., ::-1])
    if caps and n in CAP:
        def pill(s, y, f): 
            nonlocal im; w = f.getlength(s); l = Image.new('RGBA', im.size); ImageDraw.Draw(l).rounded_rectangle([540 - w / 2 - 38, y - 52, 540 + w / 2 + 38, y + 50], 40, fill=(22, 14, 20, 175)); im = Image.alpha_composite(im.convert('RGBA'), l.filter(ImageFilter.GaussianBlur(5))).convert('RGB'); text(im, (540, y + 4), s, f, (255, 252, 243), 3, (22, 14, 20))
        pill(CAP[n], 1462, F(72))
        if n in CARD:
            A, B = CARD[n]; l = Image.new('RGBA', im.size); text(l, (540, 330), A, F(122), (20, 10, 16, 200), 12, (20, 10, 16, 200)); text(l, (540, 430), B, F(56), (20, 10, 16, 200), 10, (20, 10, 16, 200)); im = Image.alpha_composite(im.convert('RGBA'), l.filter(ImageFilter.GaussianBlur(6))).convert('RGB'); text(im, (540, 326), A, F(122), (255, 205, 74), 7, (27, 16, 19)); text(im, (540, 428), B, F(56), (255, 252, 243), 5, (27, 16, 19))
    return im
if __name__ == '__main__':
    ims = []
    for n in map(int, sys.argv[1].split(',')): os.makedirs('out', exist_ok=True); im = run(n); im.save(f'out/frame-{n:02d}.png'); ims.append(np.asarray(im.resize((405, 720), Image.LANCZOS))[..., ::-1])
    while len(ims) % 6: ims.append(np.zeros((720, 405, 3), np.uint8))
    cv2.imwrite('t.jpg', cv2.resize(np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]), None, fx=.82, fy=.82, interpolation=cv2.INTER_AREA))
