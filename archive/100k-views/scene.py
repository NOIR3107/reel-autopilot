"""100,000 views, one little person each. python3 scene.py reel|story part nparts   or   snap reel 1.0,4.0"""
import sys, ctypes, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator as Pch
W, H, FPS, N, FOL = 1080, 1920, 30, 100000, 76
lib = ctypes.CDLL('./crowd.so'); fl = ctypes.c_float; lib.buf.restype = ctypes.POINTER(ctypes.c_ubyte)
lib.camera.argtypes = [fl] * 9; lib.ground.argtypes = [fl] * 4; lib.poolc.argtypes = [fl] * 2
FP = np.ctypeslib.ndpointer(np.float32, flags='C'); lib.people.argtypes = [ctypes.c_int, FP, fl]; lib.shadows.argtypes = [ctypes.c_int, FP, fl]; lib.tris.argtypes = [ctypes.c_int, FP]
SS = 2
def setss(s):
    global SS
    if s != setss.cur: SS = setss.cur = s; lib.init(W * s, H * s)
setss.cur = 0; setss(2)
rng = np.random.default_rng(5)
sm = lambda x: (lambda k: k * k * (3 - 2 * k))(np.clip(x, 0, 1))
def back(u): u = np.clip(u, 0, 1); return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
FOV = 40; TX = np.tan(np.radians(20)) * W / H; FOC = H / 2 / np.tan(np.radians(20))
# ---------------------------------------------------------------- formations
ii = np.arange(N); rr = .5 * np.sqrt(ii + .0); th = ii * 2.399963
disc = np.stack([rr * np.sin(th), rr * np.cos(th)], 1) + rng.uniform(-.2, .2, (N, 2)); disc[0] = 0
seed = rng.integers(0, 640, N).astype(np.float32); ph = rng.uniform(0, 6.283, N); yaw0 = rng.normal(0, .35, N); yaw0[0] = 0
kind = np.zeros(N, np.float32); kind[:FOL] = 8
# stadium: rows of an oval bowl, two tiers
FA, FB = 87., 76.; rows = []; left = N; j = 0
while left > 0:
    d = 5 + .8 * j + (3 if j >= 40 else 0); y = 1.6 + .42 * j + .004 * j * j + (4 if j >= 40 else 0)
    a, b = FA + d, FB + d; per = np.pi * (3 * (a + b) - np.sqrt((3 * a + b) * (a + 3 * b))); n = min(left, int(per * .94 / .55)); rows.append((d, y, n)); left -= n; j += 1
seat = np.zeros((N, 3)); k = 0
for d, y, n in rows:
    idx = np.arange(k, k + n); ang = np.mod(np.arctan2(disc[idx, 0], disc[idx, 1]), 2 * np.pi)
    if k == 0: ang[:FOL] = np.pi + np.linspace(-1e-4, 1e-4, FOL)          # the followers sit together, front row, far side
    o = idx[np.argsort(ang)]; f = (np.arange(n) + .5) / n; block = np.floor(f * 28) / 28; a_ = (block + (f - block) * .94) * 2 * np.pi
    seat[o] = np.stack([(FA + d) * np.sin(a_), np.full(n, y), (FB + d) * np.cos(a_)], 1); k += n
def stands(g):
    if g <= 0: return np.zeros((0, 12), np.float32)
    M = 112; a = np.linspace(0, 2 * np.pi, M + 1); out = []
    def ring(d0, y0, d1, y1, col):
        p = lambda d, y: np.stack([(FA + d) * np.sin(a), np.full(M + 1, y * g), (FB + d) * np.cos(a)], 1)
        A, B = p(d0, y0), p(d1, y1); c = np.tile(col, (M, 1))
        out.append(np.hstack([A[:-1], A[1:], B[:-1], c])); out.append(np.hstack([A[1:], B[1:], B[:-1], c]))
    lo, hi = (.30, .34, .62), (.42, .46, .74); py = 0; pd = rows[0][0] - .4
    for i, (d, y, _) in enumerate(rows): ring(d - .4, py, d - .4, y, hi if i % 40 == 0 else lo); nd = rows[i + 1][0] - .4 if i + 1 < len(rows) else d + 2; ring(d - .4, y, nd, y, lo); py = y
    D = rows[-1][0] + 2; ring(D, py, D, py + 1.5, hi); ring(D, py + 1.5, D + 1, py + 1.5, (.95, .94, .9)); ring(D + 1, py + 1.5, D + 1, 0, (.86, .86, .92)); return np.concatenate(out).astype(np.float32)
# letters made of people
FONT = {w: f'package/files/libre-franklin-latin-{w}-normal.ttf' for w in (600, 800, 900)}
F_ = {}
def font(w, s): return F_.setdefault((w, s), ImageFont.truetype(FONT[w], s))
def letters():
    im = Image.new('L', (2000, 1300)); d = ImageDraw.Draw(im); f = font(900, 560)
    for i, w in enumerate(('THANK', 'YOU')): d.text((1000, 330 + i * 520), w, font=f, fill=255, anchor='mm')
    m = np.asarray(im) > 128; ys, xs = np.nonzero(m); cxm, cym = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2; n = N - FOL
    def grid(p):
        gy = np.arange(0, 1300, p * .866); gx = np.arange(0, 2000, p); X, Y = np.meshgrid(gx, gy); X = X + (np.arange(len(gy)) % 2)[:, None] * p / 2; X, Y = X.ravel(), Y.ravel(); q = m[np.clip(Y.astype(int), 0, 1299), np.clip(X.astype(int), 0, 1999)] & (X < 2000); return X[q], Y[q]
    a, b = 1., 6.
    for _ in range(30):
        c = (a + b) / 2
        if len(grid(c)[0]) > n: a = c
        else: b = c
    X, Y = grid(a); q = np.sort(np.random.default_rng(1).permutation(len(X))[:n]); s = .78 / a                       # .78 m between people
    return np.stack([(X[q] - cxm) * s, (Y[q] - cym) * s], 1) + rng.uniform(-.1, .1, (n, 2)), (xs.max() - xs.min()) * s, (ys.max() - ys.min()) * s
def zx(p, bins=70): z = np.argsort(np.argsort(p[:, 1])) * bins // len(p); return np.lexsort((p[:, 0], z))
LT, LW, LH = letters(); word = np.zeros((N, 2)); word[FOL:][zx(disc[FOL:])] = LT[zx(LT)]
ZF = LH / 2 + 34; w = [5, 7, 8, 9, 11, 12, 12, 12]; q = []
for r, n in enumerate(w): q += [((c - (n - 1) / 2) * .95, ZF - r * 1.0) for c in range(n)]
word[:FOL] = q; SPOT = (0., ZF + 1.9)
# ---------------------------------------------------------------- crowd growth
TS = [0, 3, 5, 7, 9]; CT = [1, FOL, 1000, 10000, N]; born = np.zeros(N)
for k in range(1, 5):
    a, b = CT[k - 1], CT[k]; s = np.sqrt(np.arange(a, b)); born[a:b] = TS[k] + .1 + (.7 if k < 4 else 1.7) * (s - s[0]) / (s[-1] - s[0]) + rng.uniform(0, .08, b - a)
born[0] = -9
fit = lambda r, m=1.12: r / TX * m
keys = [(0, 6.6), (2.8, 6.1), (3.7, fit(4.4, 1.25)), (4.9, fit(4.4, 1.35)), (5.8, fit(15.8, 1.1)), (6.9, fit(15.8, 1.2)), (7.8, fit(50, 1.05)), (8.9, fit(50, 1.14)), (10.9, fit(158, 1.12)), (14, fit(158, 1.18)), (15.6, fit(158, 1.06)), (18.1, fit(158, .86))]
DIST = Pch([k[0] for k in keys], np.log([k[1] for k in keys]))
ELEV = Pch([0, 2.8, 3.7, 5.8, 7.8, 10.9, 14, 15.6, 18.1], [7, 7, 24, 30, 34, 44, 47, 38, 30]); AZ = Pch([0, 3, 14, 18.1], [-.10, .02, .42, .85])
def frame(e, tgt, shift, fog): lib.camera(*map(float, e), *map(float, tgt), FOV, shift, fog)
def orbit(D, el, az, tgt, shift, fog):
    el = np.radians(el); e = np.array(tgt) + D * np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)]); frame(e, tgt, shift, fog); return e
def pack(x, y, z, yaw, sc, arm, sd, kd): return np.ascontiguousarray(np.stack(np.broadcast_arrays(x, y, z, yaw, sc, arm, sd, kd), 1).astype(np.float32))
def grab():
    a = np.ctypeslib.as_array(lib.buf(), (H * SS, W * SS, 3)); return a.copy() if SS == 1 else cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
CAM = {}
def project(p):
    e, tgt, sh = CAM['e'], CAM['t'], CAM['s']; F = tgt - e; F = F / np.linalg.norm(F); R = np.cross(F, [0, 1, 0]); R /= np.linalg.norm(R); U = np.cross(R, F); q = np.asarray(p, float) - e; d = q @ F; return W / 2 + q @ R / d * FOC, H / 2 + sh * H - q @ U / d * FOC
def crowd(T):                                                                 # shots 1-6: growth, the sea, the stadium
    D = float(np.exp(DIST(T))); az = float(AZ(T)); el = float(ELEV(T)); st = sm((T - 14.0) / 1.0); sh = .045 + .025 * sm((T - 2.8) / .9) - .035 * st
    ty = .95 * (1 - sm((T - 2.8) / 1)) + 12 * st; tgt = np.array([0, ty, 0.]); e = orbit(D, el, az, tgt, sh, .00012 if D > 100 else .0016); CAM.update(e=e, t=tgt, s=sh)
    u = (T - born) / .34; sc = np.where(u > 0, np.maximum(back(u), 0), 0); hop = np.abs(np.sin(T * 5.2 + ph)); x, z = disc.T; y = .05 * hop + 2.2 * (1 - np.clip(u, 0, 1)) ** 2
    cele = sm((T - 10.8) / .5) * (1 - sm((T - 13.8) / .3)) + sm((T - 15.6) / .4); y = y + cele * .35 * hop; yaw = az + yaw0; arm = np.where((ii % 5 == 0) & (T > 10.8), 1 + T, 0.)
    if T < 3.2: arm = np.where(ii == 0, sm((T - .3) / .3) * (1 + (T if T > .6 else 0)), arm)
    if T > 14:
        k = sm((T - 14 - .35 * rr / rr[-1] - .1 * ph / 6.28) / 1.05); a0 = np.arctan2(-seat[:, 0], -seat[:, 2]); x = x + (seat[:, 0] - x) * k; z = z + (seat[:, 2] - z) * k; y = y + seat[:, 1] * k + 26 * np.sin(np.pi * k) * (1 + .4 * np.sin(ph)); yaw = np.where(k > .5, a0, yaw)
    lib.ground(max(6., D * .30), float(st), FA, FB)
    P = pack(x, y, z, yaw, sc, arm, seed, kind); P = P[sc > 0]
    tr = stands(st)
    if len(tr): lib.tris(len(tr), tr)
    else: lib.shadows(len(P), P, 1.)
    lib.people(len(P), P, float(np.clip((D - 20) / 60, 0, 1))); return grab()
def hsh(i): return ((np.asarray(i, np.int64) * 2654435761) % 4294967296 // 65536 % 640).astype(np.float32)
RUN = Pch([18, 18.7, 19.3, 20.0, 20.8, 21.3, 21.7, 22.1], [0, 1.2, 60, 9000, 41000, 48800, 49985, 50000])   # metres along the queue
HI = Pch([22, 22.5, 23, 23.35, 23.6, 24.0, 24.6, 25.1, 25.4, 26.1], [0, 1, 2, 3, 5, 40, 60000, 99900, 99999, 99999])  # people greeted
def blur(fn, T, speed):
    n = 1 if speed < .02 else 14 if fn is line_ or speed < 1 else 24
    if n == 1: setss(2); return fn(T)
    setss(1); acc = np.zeros((H, W, 3), np.float32)
    for s in range(n): cv2.accumulate(fn(T + (s + .5) / n * .75 / FPS), acc)
    setss(2); return (acc / n).astype(np.uint8)
def line_(T):
    s = float(RUN(T)); base = np.floor(s); f = s - base; m = np.arange(-6, 9000); idx = base * 2 + m; ok = (idx >= 0) & (idx < N); m, idx = m[ok], idx[ok]
    tgt = np.array([.35, 1.05, -(f + 9)]); e = np.array([2.1, 1.95, -f + 2.2]); frame(e, tgt, .06, .0009)
    lib.ground(60., 0, FA, FB); P = pack(.05 * np.sin(idx * 7.), .04 * np.abs(np.sin(T * 5 + idx)), -.5 * m, 0. + .25 * np.sin(idx * 3.), 1., np.where(idx % 9 == 4, 1 + T, 0.), hsh(idx), np.where(idx < FOL, 8., 0.))
    lib.shadows(min(len(P), 1500), P[:1500].copy(), 1.); lib.people(len(P), P, .35); return grab()
def hi_(T):
    s = float(HI(T)); c = np.floor(s); f = s - c; m = np.arange(-4, 5); idx = c + m; ok = (idx >= 0) & (idx < N); m, idx = m[ok], idx[ok]
    e = np.array([0, 1.25, 4.9]); frame(e, np.array([0, 1.02, 0]), .11, .002); lib.ground(5., 0, FA, FB); near = np.clip(1.15 - np.abs(m - f) * 1.6, 0, 1)
    P = pack((m - f) * 1.15, .10 * near * np.abs(np.sin(T * 9)), 0., 0., 1., np.where(near > 0, near * (1 if near.max() < .9 else 1) + np.where(near >= 1, T, 0), 0.), hsh(idx + 11), np.where(idx < FOL, 8., 0.))
    lib.shadows(len(P), P, 1.); lib.people(len(P), P, 0.); return grab()
def word_(T, swoop=1):                                                                 # T = seconds into the shot; swoop at 3.4
    k = sm((T - .05 - .35 * ph / 6.28) / 1.15); x = disc[:, 0] * .9 * (1 - k) + word[:, 0] * k; z = disc[:, 1] * .9 * (1 - k) + word[:, 1] * k; sw = swoop * sm((T - 3.3) / 1.5); hop = np.abs(np.sin(T * 5.2 + ph))
    y = 9 * np.sin(np.pi * k) + (.5 * hop if T > 1.3 else 0) + .05 * hop; D = np.exp(np.log(fit(LW / 2, 1.17) * (1 - .012 * T)) * (1 - sw) + np.log(28.) * sw); el = 74 * (1 - sw) + 15 * sw
    tgt = np.array([0, 1.0 * sw, 6 * (1 - sw) + (ZF - .6) * sw]); sh = .04 + .08 * sw; e = orbit(D, el, .0, tgt, sh, .00012 + .0005 * sw); CAM.update(e=e, t=tgt, s=sh)
    lib.poolc(0., float((ZF - 3) * sw)); lib.ground(float(max(16, D * .32)), 0, FA, FB); lib.poolc(0., 0.); arm = np.where(ii % 3 == 0, 1 + T, 0.); P = pack(x, y, z, yaw0 * .7, 1., arm, seed, kind); lib.shadows(FOL if D > 150 else N, P, 1.); lib.people(N, P, .15); return grab()
# ---------------------------------------------------------------- type
INK, PAPER, LIME = (11, 12, 26), (255, 255, 252), (200, 255, 31)
def layer(parts):                                                             # [(text, weight, size, y, colour, scale, alpha)]
    im = Image.new('RGBA', (W, H)); 
    for t, wt, size, y, col, sc, al in parts:
        if al <= 0 or not t: continue
        f = font(wt, max(8, int(round(size * sc)))); sh = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
        for dx, dy, a in ((0, 5, 90), (0, 2, 70)): 
            s_ = Image.new('RGBA', (W, H)); ImageDraw.Draw(s_).text((W / 2 + dx, y + dy), t, font=f, fill=(8, 10, 50, int(a * al)), anchor='mm'); im = Image.alpha_composite(im, s_)
        s_ = Image.new('RGBA', (W, H)); ImageDraw.Draw(s_).text((W / 2, y), t, font=f, fill=(*col, int(255 * al)), anchor='mm'); im = Image.alpha_composite(im, s_)
    return np.asarray(im)
def comp(img, lay):
    ys = np.flatnonzero(lay[..., 3].any(1))
    if len(ys): a, b = ys[0], ys[-1] + 1; al = lay[a:b, :, 3:4].astype(np.float32) / 255; img[a:b] = (img[a:b] * (1 - al) + lay[a:b, :, :3] * al).astype(np.uint8)
    return img
def pop(t): return (.7 + .3 * float(back(t / .22))) if t < .22 else 1.
def L(t, wt, size, y, T, a, b=1e9, col=PAPER): return (t, wt, size, y, col, pop(T - a), float(np.clip((T - a) / .1, 0, 1) * np.clip((b - T) / .12, 0, 1)))
def callout(img, p, text, al, box):
    x, y = p; o = img.copy(); cv2.circle(o, (int(x), int(y)), 34, LIME, 5, cv2.LINE_AA); cv2.line(o, (int(x), int(y) + 36), (int(x), box - 58), LIME, 5, cv2.LINE_AA); img = cv2.addWeighted(o, al, img, 1 - al, 0); f = font(800, 50); w = f.getlength(text) + 64
    im = Image.fromarray(img); s = Image.new('RGBA', (W, H)); X = np.clip(x, 60 + w / 2, W - 60 - w / 2); d = ImageDraw.Draw(s); d.rectangle([X - w / 2, box - 56, X + w / 2, box + 44], fill=(*LIME, int(255 * al))); d.text((X, box - 6), text, font=f, fill=(*INK, int(255 * al)), anchor='mm'); return comp(img, np.asarray(s))
def ring(img, al, T):
    a = np.linspace(0, 2 * np.pi, 60); k = 1 + .05 * np.sin(T * 7); pts = np.array([project((SPOT[0] + .5 * k * np.cos(q), 0, SPOT[1] + .5 * k * np.sin(q))) for q in a]); o = img.copy(); cv2.fillPoly(o, [np.int32(pts * 16)], (90, 130, 40), cv2.LINE_AA, 4); img = cv2.addWeighted(o, .35 * al, img, 1 - .35 * al, 0); o = img.copy(); cv2.polylines(o, [np.int32(pts * 16)], True, LIME, 6, cv2.LINE_AA, 4); return cv2.addWeighted(o, al, img, 1 - al, 0)
def cnt(T): return max(1, int((born <= T - .02).sum()))
def reel(T):
    if T < 18:
        img = crowd(T); n = cnt(T); p = []
        if T < 3: p = [L('100,000 views.', 900, 122, 330, T, -1, 2.95), L('How big is that, really?', 600, 64, 445, T, -1, 2.95), L('1 person = 1 view', 800, 58, 1490, T, .9, 2.95, LIME)]
        elif T < 14:
            k = int(np.searchsorted(TS, T, 'right') - 1); a = TS[k]; sub = ['', 'all of my followers', 'a whole school', 'a packed arena', 'my views in 30 days'][k]; e = [0, 5, 7, 9, 14][k]
            p = [(f'{n:,}', 900, 210 if k < 4 else 212, 330, LIME if k == 1 else PAPER, pop(T - a), 1.), L(sub, 600, 66, 488, T, a + (.35 if k < 4 else 1.9), e)]
            if T > 11.6: img = callout(img, project((0, 1, 0)), 'my 76 followers', float(np.clip((T - 11.6) / .15, 0, 1) * np.clip((13.95 - T) / .1, 0, 1)), 1400)
        else: p = [L('That fills the MCG.', 900, 104, 320, T, 15.0, 17.95), L("Australia's biggest stadium", 600, 58, 420, T, 15.3, 17.95), L('100,024 places. 24 left over.', 800, 58, 1490, T, 16.3, 17.95, LIME)]
        return comp(img, layer(p))
    if T < 22:
        img = blur(line_, T, abs(float(RUN(T + 1 / 30) - RUN(T)))); s = float(RUN(T)) / 1000
        return comp(img, layer([L('In one line?', 600, 64, 238, T, 18.05), (f'{s:.1f} km' if s < 49.99 else '50 km', 900, 200, 375, PAPER, 1., 1.), L('longer than a marathon', 800, 60, 505, T, 20.95, 99, LIME)]))
    if T < 26:
        img = blur(hi_, T, abs(float(HI(T + 1 / 30) - HI(T))) * .35); s = int(round(float(HI(T)))) + 1; hh, mm = s // 3600, s % 3600 // 60
        return comp(img, layer([L('Say hi to each one for 1 second?', 600, 60, 238, T, 22.05), (f'{hh} h {mm:02d} min' if s >= 60 else f'{s} sec', 900, 168, 370, PAPER, 1., 1.), L('without sleeping', 800, 60, 485, T, 25.15, 99, LIME)]))
    u = T - 26; img = word_(u); p = [L('To every single one:', 600, 66, 330, u, .3, 3.3)]
    if u > 4.5: a = float(np.clip((u - 4.5) / .2, 0, 1)); img = ring(img, a, T); p += [L('76 followers.', 600, 70, 300, u, 4.4), L('Be number 77.', 900, 134, 410, u, 4.8, 99, LIME)]
    return comp(img, layer(p))
def story(T):
    if T < 4.4: img = crowd(7.9 + T * .95); return comp(img, layer([L('102,300 views', 900, 120, 380, T, .15), L('in the last 30 days', 600, 66, 490, T, .5), L('1 person = 1 view', 800, 58, 1480, T, 1.6, 9, LIME)]))
    u = T - 4.4; img = word_(u, 0); return comp(img, layer([L('102,300 views in 30 days', 800, 70, 380, u, .3)]))
DUR = {'reel': 33.5, 'story': 9.0}
if __name__ == '__main__':
    if sys.argv[1] == 'snap':
        fn = globals()[sys.argv[2]]; ims = [fn(float(t)) for t in sys.argv[3].split(',')]
        for t, im in zip(sys.argv[3].split(','), ims): cv2.imwrite(f'snap_{sys.argv[2]}_{t}.jpg', im[..., ::-1])
        cv2.imwrite('sheet.jpg', np.vstack([np.hstack([cv2.resize(x, (405, 720), interpolation=cv2.INTER_AREA) for x in ims[i:i + 5]] + [np.zeros((720, 405, 3), np.uint8)] * max(0, 5 - len(ims[i:i + 5]))) for i in range(0, len(ims), 5)])[..., ::-1])
    else:
        name, part, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fn = globals()[name]; tot = int(DUR[name] * FPS); a, b = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (tot * part // parts, tot * (part + 1) // parts); out = f'{name}_{part}.mp4'
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', 'tmp_' + out], stdin=subprocess.PIPE)
        for n in range(a, b):
            ff.stdin.write(fn(n / FPS).tobytes())
            if n % 15 == 0: print(n, b, flush=True)
        ff.stdin.close(); assert ff.wait() == 0; subprocess.run(['mv', 'tmp_' + out, out]); print('done', flush=True)
