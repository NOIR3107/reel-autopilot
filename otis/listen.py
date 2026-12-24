import sys; sys.path.insert(0,'/home/claude/sfx2'); import os; os.chdir('/home/claude/sfx2')
from tagall import tag
import librosa,json; H='/home/claude/otis/'; TL=json.load(open(H+'tl2.json')); f=sys.argv[1]
y,_=librosa.load(f,sr=16000); O=262/30
for n,a,b in [('hook cut',0,1.5),('fall',1.5,4.2),('catch+cheer',4.2,7)]+[(s['id'],O+s['start']/30,O+(s['start']+s['frames'])/30) for s in TL]: print(f'{n:12s}',[t for t in tag(y[int(a*16000):int(b*16000)]) if t[1]>.05])
