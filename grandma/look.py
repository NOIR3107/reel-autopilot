"""look.py <ep> [step]: contact sheet of a whole episode with the real timing"""
import json, sys, subprocess
e, st = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.2; tl = json.load(open(f'tl{e}.json')); sp = []; base = 0
for i, s in enumerate(tl['shots']):
    q = .35
    while q < s['dur']: sp.append(f'{i}:{q:.2f}'); q += st
subprocess.run(['rm', '-rf', f'st/L{e}']); r = subprocess.run(['node', 'render.mjs', f'tl{e}.json', '.4', f'st/L{e}', ','.join(sp)], capture_output=True, text=True); print(e, len(sp), [l for l in r.stdout.splitlines() if l.startswith(('E:', 'C:', 'FAIL'))][:6], r.stderr[-300:])
subprocess.run(['python3', 'post.py', f'tl{e}.json', f'st/L{e}', f'st/L{e}.jpg', '11'])
