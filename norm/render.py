"""render.py sheet <out.png> t1 t2 ...   |   render.py frames <dir> <part> <parts> [fps] [scale] [until]"""
import sys,os,subprocess
from playwright.sync_api import sync_playwright as sp
mode,out,*a=sys.argv[1:]
sc=.34 if mode=='sheet' else float(a[3]) if len(a)>3 else 1
with sp() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files','--force-color-profile=srgb'])
    g=b.new_context(viewport={'width':1080,'height':1920},device_scale_factor=sc).new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e)))
    g.goto('file://'+os.path.abspath('film.html')); g.evaluate('()=>ready.then(()=>1)')
    if errs: sys.exit('PAGE '+errs[0])
    if mode=='sheet':
        os.makedirs('/tmp/sh',exist_ok=True); [os.remove('/tmp/sh/'+f) for f in os.listdir('/tmp/sh')]
        for i,t in enumerate(a): g.evaluate('t=>go(t)',float(t)); g.screenshot(path=f'/tmp/sh/{i:03d}.png')
        n=len(a); c=min(6,n); subprocess.run(['ffmpeg','-v','error','-y','-framerate','1','-i','/tmp/sh/%03d.png','-vf',f'tile={c}x{-(-n//c)}:padding=6','-frames:v','1',out],check=True)
    else:
        part,parts=int(a[0]),int(a[1]); fps=int(a[2]) if len(a)>2 else 30; d=g.evaluate('()=>TL.dur'); d=min(d,float(a[4])) if len(a)>4 else d; n=round(d*fps); os.makedirs(out,exist_ok=True)
        for i in range(n*part//parts,n*(part+1)//parts):
            f=f'{out}/{i:05d}.jpg'; g.evaluate('t=>go(t)',i/fps); g.screenshot(path=f,type='jpeg',quality=96)
    b.close()
    if errs: sys.exit('PAGE '+errs[0])
