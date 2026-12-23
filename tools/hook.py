#!/usr/bin/env python3
"""Hook test: will the first 5 seconds stop someone scrolling? 90+ passes.

python3 tools/hook.py video.mp4 --judge '{"event":2,"event_at":1.6,"question":2,"context":0,"lone":0,"words_at":0}' [--json]

The score is a forecast of Instagram's own skip rate (share who leave within 3 s), fitted on 55 of Neel's reels in 27 opening
styles (Dec 23 2026: average miss 6 points on styles it had not seen, 24 of 27 sorted right). 90 = a forecast of 28% or less,
as good as his best battles; 17% (bullet vs armour) is the best so far, explainers were 46-81%.
What you answer by looking at the opening (be strict, a stranger is judging):
  event     by 3 s: 2 = something big hits, breaks, crashes or changes; 1 = things move or shift; 0 = nothing really happens
  event_at  second of that event. Checked against the picture and the sound: no jump there, no credit for a 2.
  question  2 = you must keep watching to learn how it ends; 1 = mildly curious; 0 = the answer is already given
  context   1 = only makes sense if you know the account, the series or a number ("Day 6", "100,000 views")
  lone      1 = one object sitting on an empty stage
  words_at  second the first readable words appear (many people watch on mute); 9 = none
"""
import argparse, json, subprocess, sys
import numpy as np
W, H, FPS, SR = 216, 384, 10, 16000
MAP = ([0, 15, 28, 35, 45, 60, 81, 100], [100, 100, 90, 75, 50, 25, 0, 0])  # forecast skip % -> score

def read(path):
    v = subprocess.run(['ffmpeg', '-v', 'error', '-t', '5.2', '-i', path, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-t', '5.2', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    g = np.frombuffer(v, np.uint8).reshape(-1, H, W).astype(np.float32)
    if len(g) < 30: sys.exit(f'{path}: could not read 3 seconds of video')
    return g, a

def measure(path):
    g, a = read(path)
    d = np.abs(np.diff(g, axis=0)); moved = (d > 12).mean((1, 2)); amount = d.mean((1, 2))
    run = best = 0
    for m in moved[:50]:
        run = run + 1 if m < .004 else 0; best = max(best, run)
    n = SR // 20; k = len(a) // n
    lv = 20 * np.log10(np.sqrt((a[:k * n].reshape(-1, n) ** 2).mean(1)) + 1e-5) if k else np.full(100, -100.)
    return {'g': g, 'amount': amount, 'lv': lv, 'contrast': float(g[0].std()), 'start_motion': float(moved[:10].mean()), 'still': best / FPS,
            'sound_at': float(np.argmax(lv > -40) / 20) if (lv > -40).any() else 9., 'late': float(amount[30:50].max())}

def jump(m, at):
    """Is there a visible or audible hit within 0.4 s of the claimed moment?"""
    i = int(at * FPS); pic = m['amount'][max(0, i - 4):i + 5]; base = np.median(m['amount'][:50]) + .5
    j = int(at * 20); snd = np.diff(m['lv'])[max(0, j - 8):j + 9]
    return bool((len(pic) and pic.max() > 1.6 * base) or (len(snd) and snd.max() > 7))

def score(path, j):
    m = measure(path); fixes = []
    event = j['event']
    if event == 2 and not (j.get('event_at', 9) <= 3 and jump(m, j['event_at'])):
        event = 1; fixes.append(f"no visible or audible hit found at {j.get('event_at')} s: make the event bigger, or sooner than 3 s")
    skip = 23.5 + 2.5 * (2 - j['question']) + 9.4 * (2 - event) + 19.1 * j['context'] + 16.8 * j['lone']
    if event < 2: fixes.append('make something big happen before 3 s (hit, crash, break, reveal)')
    if j['question'] < 2: fixes.append('leave the outcome open: do not give the answer in the first line')
    if j['context']: fixes.append('a stranger must get it: drop day counts, account numbers and inside references')
    if j['lone']: fixes.append('do not open on one object on an empty stage: put it in danger or in a scene')
    s = float(np.interp(skip, *MAP))
    # basics: these do not predict skips on their own here, so each only costs a little
    for ok, why in ((m['contrast'] > 22, 'first frame is flat or nearly blank'), (m['start_motion'] > .01, 'nothing moves in the first second'),
                    (m['still'] < .8, f"the picture freezes for {m['still']:.1f} s"), (m['sound_at'] <= .3, f"sound starts late ({m['sound_at']:.1f} s)"),
                    (j.get('words_at', 9) <= .7, 'no readable words in the first 0.7 s, so it says nothing on mute'),
                    (m['late'] > 2.5, 'nothing new between 3 and 5 s')):
        if not ok: s -= 5; fixes.append(why)
    return {'score': round(max(0, s)), 'forecast_skip': round(skip), 'pass': round(max(0, s)) >= 90, 'fixes': fixes,
            'measured': {k: round(v, 2) for k, v in m.items() if isinstance(v, float)}}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('video'); ap.add_argument('--judge', required=True); ap.add_argument('--json', action='store_true'); o = ap.parse_args()
    r = score(o.video, json.loads(o.judge))
    print(json.dumps(r) if o.json else f"{r['score']}/100 {'PASS' if r['pass'] else 'FAIL'}  (forecast: {r['forecast_skip']}% leave within 3 s)\n" + '\n'.join('- ' + f for f in r['fixes']))
    sys.exit(0 if r['pass'] else 1)
