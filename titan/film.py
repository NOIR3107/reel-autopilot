"""Titan reel, first 10 seconds. python3 titan/film.py <art folder> <props.json> <out.mp4 | folder of stills> [t1 t2 ...]"""
import sys, os, json, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fx import *; from PIL import Image, ImageDraw, ImageFont
A, props, out, *ts = sys.argv[1:]; P = json.load(open(props)); T, C, DUR = P['T'], P['W'], P['dur']; FPS = 30
PICK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pick.json'))); _c = {}  # which drawing plays which part, and where its face is
def art(k):
    if k not in _c: f = f"{A}/{PICK[k]['f']}"; m = f + '-mask.png'; _c[k] = (cv2.imread(f + '.jpg'), cv2.GaussianBlur(cv2.imread(m, 0), (0, 0), 1.5) if os.path.exists(m) else None)
    im, m = _c[k]
    if m is not None and not .13 < m.mean() / 255 < .9: _c[k] = (im, None)  # the cut-out failed: use the whole drawing
    return _c[k]
F = lambda k: PICK[k]['at']  # the point to look at, 0..1
def layered(k, t, z, a=0., dx=0, dy=0, par=.90, amp=7, at=None, flames=None, up=520, back=None, size=150):  # cut-out over its own blurred background, moving at two speeds
    im, m = art(k); x, y = at or F(k); fg = wind(cam(im, z, x, y, a, dx, dy), int(t * 12) / 12, amp)
    if m is None:
        if flames: g0 = np.zeros((H, W), 'u1'); g0[1720:] = 120; fg = aura(fg, t, g0, flames, size, .75, up)
        return fg, np.zeros((H, W), 'u1')
    ma = wind(cam(m, z, x, y, a, dx, dy, cv2.BORDER_CONSTANT), int(t * 12) / 12, amp); bg = cam(im, max(1, z * par), mix(.5, x, .8), mix(.5, y, .8), a, dx * .4, dy * .4) if back is None else back; bg = cv2.resize(cv2.GaussianBlur(cv2.resize(bg, (W // 3, H // 3), interpolation=cv2.INTER_AREA), (0, 0), 3.5), (W, H)); bg = cv2.addWeighted(bg, .82, bg, 0, 0)
    if flames: bg = aura(bg, t, ma, flames, size, up=up)
    return over(bg, fg, ma), ma
def eyes(im, k, t, z, col, on=1., s=26):  # light flares on the eyes; PICK[k].eyes in 0..1 of the drawing, same camera as cam(im, z, at)
    h, w = art(k)[0].shape[:2]; q = max(W / w, H / h) * z; cx, cy = [min(max(v, u), 1 - u) if u < .5 else .5 for v, u in ((F(k)[0], W / 2 / q / w), (F(k)[1], H / 2 / q / h))]; o = np.zeros((H // 2, W // 2, 3), 'u1')
    for ex, ey in PICK[k].get('eyes', []): X, Y = int((W / 2 + (ex - cx) * w * q) / 2), int((H / 2 + (ey - cy) * h * q) / 2); cv2.circle(o, (X, Y), int(s * z * .5), col, -1); cv2.ellipse(o, (X, Y), (int(s * 9 * z * on), max(1, int(3 * z))), 0, 0, 360, col, -1)
    return add(im, cv2.resize(cv2.GaussianBlur(o, (0, 0), 7), (W, H)), .9 * on)
FN = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat-Italic[wght].ttf'
def font(s): f = ImageFont.truetype(FN, s); f.set_variation_by_axes([900]); return f
def text(im, t):
    for c in P['caps']:
        if not c['t'] <= t < c['e']: continue
        evil = c is P['caps'][0] or c['t'] >= T[3] - .1; big = len(c['w']) == 1; s = 210 if big else 118; f = font(s); d = ImageDraw.Draw(Image.new('L', (4, 4))); sp = 34; ws = [d.textlength(w['w'], f) for w in c['w']]; tot = sum(ws) + sp * (len(ws) - 1); k = min(1, 960 / tot); e = t - c['t']; k = min(k * (1 + .5 * (1 - ss(e, 0, .12))) if big else k, 1040 / tot)
        L = Image.new('RGBA', (1300, 420)); d = ImageDraw.Draw(L); x = 650 - tot / 2
        for w, wd in zip(c['w'], ws): on = t >= w['t'] - .02; col = ((255, 58, 40) if evil else (70, 240, 235)) if on and (w.get('hi') or big) else (255, 255, 255); d.text((x, 210), w['w'], font=f, fill=col + (255,), anchor='lm', stroke_width=16, stroke_fill=(10, 6, 14, 255)); x += wd + sp
        L = np.array(L); j = (R(int(t * 30)).random(2) - .5) * (26 if big and e < .5 else 5); M = cv2.getRotationMatrix2D((650, 210), 3 if big else 1.5, k); M[0, 2] += 540 - 650 + j[0]; M[1, 2] += 1490 - 210 + j[1]; L = cv2.warpAffine(L, M, (W, H)); im = over(im, L[:, :, 2::-1].copy(), L[:, :, 3])
    return im
def shake(t, *hits): d = np.zeros(2); [d.__iadd__((R(int(t * 30) + int(h * 99)).random(2) - .5) * 2 * a * max(0, 1 - (t - h) / n) ** 2) for h, a, n in hits if h <= t < h + n]; return d
def punch(t, t0, n=3, tint=None):  # frames after a hit: 0,1 black-white flashes
    i = int(round((t - t0) * 30)); return i if 0 <= i < n else -1
B, CA, RI, AR, PA = C['hit'], C['catch'], C['rise'], C['army'], C['path']
def frame(t):
    dx, dy = shake(t, (B, 80, .6), (CA, 90, .7), (RI, 40, .5), (AR, 30, .4), (PA, 95, 1.4)) + np.array([6 * np.sin(t * 2.1), 7 * np.sin(t * 2.9 + 1)]); s12 = int(t * 12)
    if t < B:  # the fist
        k = t / B; im = cam(art('fist')[0], .96 + 1.5 * k ** 2.4, *F('fist'), -5 * k, dx, dy); im = lines(im, int(t * 30), (540, 900), 150, 520 - 260 * k, k=.75, w=(4, 26)); im = shift(im, int(14 * k))
    elif t < 1.16:  # KNEEL
        e = t - B; i = punch(t, B)
        if i >= 0: im = ink(cam(art('fist')[0], 2.2, *F('fist'), -6, dx, dy), i % 2 == 0); im = lines(im, i, n=90, r0=300, col=(0, 0, 0) if i % 2 else WHITE)
        else: z = 1.02 + .16 * e + .5 * np.exp(-e * 9); im, m = layered('face', t, z, 1.5 * np.sin(t * 7), dx, dy, amp=4, flames=RED, up=700); im = eyes(im, 'face', t, z, (40, 60, 255), .7 + .3 * np.sin(t * 40)); im = rubble(im, e, (540, 1500), 5, 34, 1900, 1900, size=95, rim=(50, 60, 230), spread=2.8, ang=-1.57); im = lines(im, s12, (540, 850), 70, 760, k=.35 * max(0, 1 - e)); im = embers(im, t, big=1.4); im = shift(im, int(16 * max(0, 1 - e * 2.6)))
    elif t < CA - .30:  # how small he is
        e = t - 1.16; z = 1.32 - .30 * ss(e, 0, .9); im = cam(art('small')[0], z, *F('small'), 0, dx, dy); q = art('titan')[0]; im = embers(im, t, 120, big=1.3); im = streaks(im, t, 90, 26, (30, 30, 210), .35, 6500, 900)
    elif t < CA:  # the second fist
        k = (t - CA + .30) / .30
        if k < .45: z = 1.15 + .3 * k; im = cam(art('eyes')[0], z, *F('eyes'), 2, dx, dy); im = eyes(im, 'eyes', t, z, TEAL, .4); im = streaks(im, t, 8, 60, WHITE, .5)
        else: q = (k - .45) / .55; im = cam(cv2.flip(art('fist')[0], 1), 1.05 + 1.7 * q ** 2, 1 - F('fist')[0], F('fist')[1], 9, dx, dy); im = lines(im, int(t * 30), (540, 900), 160, 480 - 240 * q, k=.85, w=(4, 28))
    elif t < T[2] - .12:  # caught
        e = t - CA; i = punch(t, CA, 4)
        if i >= 0: im = ink(cam(art('catch')[0], 1.35, *F('catch'), 4, dx, dy), i % 2 == 1, None if i % 2 else (255, 255, 120)); im = lines(im, 50 + i, (540, 700), 110, 260, (0, 0, 0) if i % 2 == 0 else WHITE)
        else:
            z = 1.08 + .10 * e + .4 * np.exp(-e * 8); im, m = layered('catch', t, z, -1.5, dx, dy, amp=9, flames=TEAL, up=900); c = PICK['catch'].get('palm', [540, 560])
            for g in range(3): u = e - .1 - g * .17; im = ring(im, c, 1500 * (1 - np.exp(-3 * u)) if u > 0 else 0, 46 * np.exp(-3 * u), (255, 250, 190), .85 * max(0, 1 - u * 1.3), .82) if u > 0 else im
            im = bolts(im, t, c, 90, 900, 8, w=6); im = rubble(im, e, (540, 1750), 8, 30, 1500, 1200, size=70, rim=TEAL, spread=2.6, ang=-1.57); im = lines(im, s12, tuple(c), 80, 700, k=.4 * max(.2, 1 - e)); im = shift(im, int(18 * max(0, 1 - e * 3)))
    elif t < RI:  # everyone who follows me
        e = t - T[2] + .12
        if t < T[2] + .62: z = 1.05 + .12 * e; im, m = layered('hero', t, z, -1, dx + 40 - 60 * e, dy, amp=10, flames=TEAL, up=640); im = eyes(im, 'hero', t, z, TEAL, .35 + .15 * np.sin(t * 30)); im = bolts(im, t, (540, 1100), 260, 980, 5, w=5); im = embers(im, t, 70, (255, 240, 90), 420, big=1.2)
        else: u = t - T[2] - .62; z = 1.05 + .5 * u; im = cam(art('eyes')[0], z, *F('eyes'), -2 + 2 * u, dx, dy); im = eyes(im, 'eyes', t, z, TEAL, ss(u, 0, .5)); im = lines(im, s12, (540, 800), 90, 640, (255, 250, 170), .55 * ss(u, 0, .5)); im = bolts(im, t, (540, 760), 300, 1000, 4, w=5); im = flash(im, ss(u, .48, .62) * .9, (255, 250, 190))
    elif t < T[3] - .10:  # the army
        e = t - RI; z = 1.42 - .38 * ss(e, 0, 1.1); im, m = layered('army', t, z, 0, dx, dy, amp=6, flames=TEAL, up=900); kn, km = art('knight'); G = im.copy()
        for j in range(8):  # rows of them stepping up out of the light
            u = e - .12 - .09 * j; side = -1 if j % 2 else 1; far = j // 2
            if u <= 0: continue
            rise = 1 - np.exp(-7 * u); zz = .30 + .13 * (3 - far) ; xx = 540 + side * (560 - 95 * far) ; yy = 1990 - 210 * far + 900 * (1 - rise); h = int(H * zz * 1.15); w = h * kn.shape[1] // kn.shape[0]; q = cv2.resize(kn, (w, h), interpolation=cv2.INTER_AREA); n = cv2.resize(km, (w, h), interpolation=cv2.INTER_AREA) if km is not None else cv2.convertScaleAbs(cv2.GaussianBlur(cv2.cvtColor(q, cv2.COLOR_BGR2GRAY), (0, 0), 2), alpha=2.4, beta=-105); fx_, fy_ = np.linspace(0, 1, w), np.linspace(0, 1, h); n = (n * np.outer(np.clip((1 - fy_) * 4, 0, 1) * np.clip(fy_ * 6, 0, 1), np.clip(np.minimum(fx_, 1 - fx_) * 6, 0, 1))).astype('u1'); q = cv2.flip(q, 1) if side < 0 else q; n = cv2.flip(n, 1) if side < 0 else n; M = np.float32([[1, 0, xx - w / 2], [0, 1, yy - h]]); n = cv2.warpAffine(n, M, (W, H)); im = over(im, add(cv2.warpAffine(q, M, (W, H)), np.full_like(im, (60, 50, 0)), 1.), n, .92)
        im = embers(im, t, 110, (255, 240, 90), 900, big=1.4); im = bolts(im, t, (540, 1050), 300, 1100, 5, w=6); im = lines(im, s12, (540, 900), 90, 640, (255, 255, 200), .45 * np.exp(-2 * e)); im = flash(im, .95 * (1 - ss(e, 0, .22)), (255, 250, 200))
        if 0 <= t - AR < .07: im = ink(im, tint=(255, 255, 140))
    elif t < PA:  # 198 people?
        e = t - T[3] + .10; sp = T[3] + 1.5; z = 1.02 + .07 * e; im, m = layered('face2', t, z, -2 + 1.2 * e, dx, dy + 20 * np.sin(t * 2.4), amp=5, flames=RED, up=560); im = eyes(im, 'face2', t, z, (40, 60, 255), .5 + .25 * np.sin(t * 9)); im = embers(im, t, 120, big=1.3)
        if t > sp:  # the screen splits: him against you
            k = ss(t, sp, sp + .16); z = 1.2 + .1 * (t - sp); b = cam(art('eyes')[0], z, *F('eyes'), 0, (1 - k) * 900 + dx, 300 + dy); b = eyes(b, 'eyes', t, z, TEAL, 0); b = bolts(b, t, (540, 1200), 250, 900, 3, w=5); m = np.zeros((H, W), 'u1'); y0 = int(mix(1920, 1130, k)); cv2.fillPoly(m, [np.int32([[0, y0], [W, y0 - 230], [W, H], [0, H]])], 255, cv2.LINE_AA); im = over(im, b, m); cv2.line(im, (0, y0), (W, y0 - 230), WHITE, 16, cv2.LINE_AA)
        im = flash(im, .5 * (1 - ss(e, 0, .12)), (40, 30, 200))
    else:  # PATHETIC!
        e = t - PA; i = punch(t, PA, 4)
        if i >= 0: im = ink(cam(art('laugh')[0], 1.3, *F('laugh'), 3, dx, dy), i % 2 == 1, (60, 60, 255) if i % 2 == 0 else None)
        else: z = 1.05 + .22 * e + .35 * np.exp(-e * 8); im, m = layered('laugh', t, z, 2 * np.sin(t * 9), dx, dy, amp=9, flames=RED, up=1000, size=190); im = eyes(im, 'laugh', t, z, (40, 60, 255), .8 + .2 * np.sin(t * 50)); c = (540, 1000); im = lines(im, s12, c, 110, 640, (60, 120, 255), .55); im = rubble(im, e, c, 12, 26, 1700, 500, col=((20, 60, 255), (60, 150, 255), (120, 210, 255)), size=26); im = embers(im, t, 170, up=900, big=1.7); im = shift(im, int(14 * max(0, 1 - e * 2)))
        im = flash(im, ss(t, DUR - .10, DUR) * .0)
    return text(grade(glow(im), int(t * 30)), t)
if ts:
    os.makedirs(out, exist_ok=True)
    for t in ts: cv2.imwrite(f'{out}/{t}.jpg', cv2.resize(frame(float(t)), (432, 768), interpolation=cv2.INTER_AREA))
else:
    n = round(DUR * FPS); half = os.environ.get('PART'); lo, hi = (0, n) if half is None else (int(half) * n // 2, (int(half) + 1) * n // 2)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-maxrate', '24M', '-bufsize', '40M', '-g', '30', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
    for i in range(lo, hi): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); sys.exit(p.wait())
