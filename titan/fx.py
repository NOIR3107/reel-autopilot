"""Anime camera and effects on still art: moves, wind, aura, speed lines, impact frames. All frames are pure functions of time (BGR uint8, 1080x1920)."""
import cv2, numpy as np
W, H = 1080, 1920; R = np.random.default_rng; ss = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(min(1, max(0, (x - a) / (b - a)))); mix = lambda a, b, k: a + (b - a) * k
TEAL, RED, WHITE = (230, 225, 40), (40, 30, 255), (255, 255, 255)
def cam(im, z=1., x=.5, y=.5, a=0., dx=0, dy=0, border=cv2.BORDER_REFLECT):  # z=1 fills the frame, (x, y) = the point of the picture in the middle, kept inside the drawing
    h, w = im.shape[:2]; s = max(W / w, H / h) * z; x, y = [min(max(v, q), 1 - q) if q < .5 else .5 for v, q in ((x, W / 2 / s / w), (y, H / 2 / s / h))]; M = cv2.getRotationMatrix2D((x * w, y * h), a, s); M[0, 2] += W / 2 - x * w + dx; M[1, 2] += H / 2 - y * h + dy
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR if s > .8 else cv2.INTER_AREA, borderMode=border)
_n = R(4).random((3, 20, 44)).astype('f4'); _N = [cv2.resize(np.vstack([q, q[:2]]), (W // 4, H // 4 * 26 // 24 + 8), interpolation=cv2.INTER_CUBIC) for q in _n]
gx, gy = np.meshgrid(np.arange(W, dtype='f4'), np.arange(H, dtype='f4'))
def noise(t, k=0, sp=60, w=W, h=H):  # smooth drifting field 0..1, quarter size
    q = _N[k]; p = h // 4; o = int(t * sp) % (q.shape[0] - p) if q.shape[0] > p else 0; return np.roll(q, -int(t * sp), 0)[:p, :w // 4]
def wind(im, t, amp, top=1., sp=3.):  # cloth and hair flutter: amp in px, stronger towards the edges of the cut-out
    f = 2 * np.pi; dx = amp * (np.sin(gy * f / 330 + t * sp * f * .5) * .6 + np.sin(gy * f / 140 - t * sp * f * .8 + gx / 190) * .4); return cv2.remap(im, gx + dx.astype('f4'), gy + (amp * .5 * np.sin(gx * f / 260 + t * sp * 4)).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def add(a, b, k=1.): return cv2.addWeighted(a, 1, b, k, 0) if k else a
def over(bg, fg, m, k=1.):  # m uint8
    a = cv2.merge([m] * 3).astype('u2'); a = (a * k).astype('u2'); return ((fg.astype('u2') * a + bg.astype('u2') * (255 - a)) // 255).astype('u1')
def glow(im, th=200, s=18, k=.7): q = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = cv2.subtract(q, (th,) * 3 + (0,)); q = cv2.GaussianBlur(cv2.convertScaleAbs(q, alpha=255 / (256 - th)), (0, 0), s / 4); return add(im, cv2.resize(q, (W, H)), k)
def lines(im, seed, c=(540, 960), n=120, r0=430, col=WHITE, k=1., w=(3, 22)):  # radial speed lines, new ones every drawing
    r = R(seed); o = im.copy()
    for _ in range(n): a = r.random() * 6.283; q = r0 * (1 + .9 * r.random()); d = np.array([np.cos(a), np.sin(a)]); p = np.array([-d[1], d[0]]) * (w[0] + (w[1] - w[0]) * r.random() ** 2); s = np.array(c); cv2.fillPoly(o, [np.int32([s + d * q, s + d * 2300 + p * 3, s + d * 2300 - p * 3])], col, cv2.LINE_AA)
    return cv2.addWeighted(o, k, im, 1 - k, 0)
def streaks(im, t, ang=90, n=60, col=WHITE, k=.8, sp=5200, L=700):  # parallel speed lines
    o = im.copy(); r = R(9); d = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))]); p = np.array([-d[1], d[0]])
    for i in range(n): u = (r.random() + t * sp / 3400 * (.6 + .8 * r.random())) % 1; s = np.array([540, 960]) + p * (r.random() - .5) * 2400 + d * (u - .5) * 3400; cv2.line(o, *[tuple(np.int32(q)) for q in (s, s + d * L * (.4 + r.random()))], col, int(2 + 7 * r.random() ** 2), cv2.LINE_AA)
    return cv2.addWeighted(o, k, im, 1 - k, 0)
def ink(im, inv=False, tint=None):  # impact frame: pure black and white, like the one-frame flashes in anime
    q = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); q = cv2.GaussianBlur(q, (0, 0), 1.6); q = cv2.threshold(q, int(np.median(q) * .75 + 28), 255, cv2.THRESH_BINARY_INV if inv else cv2.THRESH_BINARY)[1]; q = cv2.merge([q] * 3); return q if tint is None else cv2.multiply(q, np.full_like(q, tint), scale=1 / 255)
def ring(im, c, r, w, col=WHITE, k=1., sq=1.):
    if r < 2 or k <= 0: return im
    o = im.copy(); cv2.ellipse(o, (tuple(map(float, c)), (2. * r, 2. * r * sq), 0.), col, max(1, int(w)), cv2.LINE_AA); return cv2.addWeighted(o, k, im, 1 - k, 0)
def bolt(im, a, b, seed, col=TEAL, w=5, j=.22, dep=6):
    r = R(seed); p = [np.array(a, 'f8'), np.array(b, 'f8')]
    for _ in range(dep):
        q = [p[0]]
        for u, v in zip(p, p[1:]): L = np.linalg.norm(v - u); q += [(u + v) / 2 + (r.random(2) - .5) * L * j * 2, v]
        p = q
    pts = [np.int32(p)]; cv2.polylines(im, pts, False, col, w * 3, cv2.LINE_AA); cv2.polylines(im, pts, False, WHITE, w, cv2.LINE_AA); return im
def bolts(im, t, c, r0, r1, n=6, col=TEAL, w=4, fps=15):
    s = int(t * fps); r = R(s * 7 + 3); o = im.copy()
    for i in range(n): a = r.random() * 6.283; e = a + (r.random() - .5) * .9; o = bolt(o, (c[0] + np.cos(a) * r0, c[1] + np.sin(a) * r0), (c[0] + np.cos(e) * r1 * (.6 + .5 * r.random()), c[1] + np.sin(e) * r1 * (.6 + .5 * r.random())), s * 31 + i, col, int(w * (.6 + .8 * r.random())))
    return o
def embers(im, t, n=90, col=(60, 130, 255), up=260, seed=2, big=1., k=1.):
    r = R(seed); o = np.zeros((H, W, 3), 'u1')
    for i in range(n): q = r.random(6); u = (q[0] + t * (.35 + .9 * q[1]) * up / 2000) % 1; x = (q[2] * 1200 - 60 + 60 * np.sin(t * 3 * q[3] + q[4] * 6)); y = 1960 - u * 2100; s = (1.5 + 7 * q[5] ** 3) * big; cv2.ellipse(o, (int(x), int(y)), (max(1, int(s)), max(1, int(s * 1.7))), 20 * np.sin(t * 5 + i), 0, 360, col, -1, cv2.LINE_AA)
    return add(add(im, o, k), cv2.resize(cv2.GaussianBlur(cv2.resize(o, (W // 4, H // 4)), (0, 0), 4), (W, H)), k * 1.6)
def aura(im, t, m, col=TEAL, size=150, k=1., up=520):  # hand-drawn style flames licking up around a cut-out (m = its mask on screen)
    q = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype('f4') / 255; d = cv2.GaussianBlur(q, (0, 0), size / 9); up1 = np.zeros_like(d)
    for i, g in enumerate((0, 14, 30, 50, 72)): up1 = np.maximum(up1, np.roll(d, -int(g * size / 150), 0) * (1 - i * .15))
    t = int(t * 15) / 15; n1 = noise(t, 0, up / 4) * .6 + np.roll(noise(t, 1, up / 2.4), 37, 1) * .4; n1 = np.roll(n1, 0); f = up1 * 1.5 + (n1 - .5) * 1.5 * (.35 + (1 - q)); o = np.zeros((H // 4, W // 4, 3), 'f4')
    for th, c in ((.62, .28), (.82, .62), (1.05, 1.)): o = np.where((f > th)[..., None], np.array(col, 'f4') * c + (255 * (c > .9) * .55), o)
    o = cv2.resize(np.clip(o, 0, 255).astype('u1'), (W, H), interpolation=cv2.INTER_CUBIC); return add(add(im, o, k), cv2.resize(cv2.GaussianBlur(cv2.resize(o, (W // 8, H // 8)), (0, 0), 7), (W, H)), .7 * k)
def rubble(im, t, c, seed=5, n=40, v=1500, g=1500, col=((38, 32, 34), (70, 60, 62), (120, 96, 100)), size=60, rim=None, spread=6.283, ang=0.):
    r = R(seed)
    for i in range(n):
        q = r.random(8); a = ang + (q[0] - .5) * spread; vv = v * (.35 + q[1]); x = c[0] + np.cos(a) * vv * t; y = c[1] + np.sin(a) * vv * t + g * t * t; s = size * (.2 + q[2] ** 2) * (1 + 1.5 * t * q[3]); th = np.sort(r.random(6)) * 6.283 + t * 9 * (q[4] - .5); pt = np.int32(np.c_[x + np.cos(th) * s, y + np.sin(th) * s * .8]); cv2.fillPoly(im, [pt], col[i % 3], cv2.LINE_AA); cv2.polylines(im, [pt], True, rim if rim and i % 2 else (14, 10, 12), 3, cv2.LINE_AA)
    return im
def shift(im, d):  # colour split on hits
    if not d: return im
    b, g, r = cv2.split(im); return cv2.merge([np.roll(b, d, 1), g, np.roll(r, -d, 1)])
def flash(im, k, col=WHITE): return im if k <= 0 else cv2.addWeighted(im, 1 - k, np.full_like(im, col), k, 0)
_v = cv2.resize(np.clip(((np.hypot((gx[::8, ::8] - 540) / 760, (gy[::8, ::8] - 930) / 1150) - .62) * .95), 0, .62), (W, H)); _v = cv2.merge([((1 - _v) * 255).astype('u1')] * 3)
def grade(im, f): g = _G[f % 4]; return cv2.add(cv2.subtract(cv2.multiply(im, _v, scale=1 / 255), 4), g)
_G = [cv2.merge([cv2.resize(R(i).integers(0, 10, (H // 2, W // 2), 'u1'), (W, H))] * 3) for i in range(4)]
