"""Cloud wrapper for blender.yml: frame number = background number. python scene.py <width> <samples> <out folder> <a-b>"""
import sys, os, subprocess, cv2
w, s, out, ab = sys.argv[1:5]; a, b = map(int, ab.split('-')); os.makedirs(out, exist_ok=True); here = os.path.dirname(os.path.abspath(__file__))
for i in range(a, b):
    subprocess.run([sys.executable, here + '/field.py', w, s, '/tmp/p.png', ['wide', 'face', 'toe', 'high'][i]], check=True); cv2.imwrite(f'{out}/{i:04d}.jpg', cv2.imread('/tmp/p.png'), [1, 95]); print('FRAME', i, flush=True)
