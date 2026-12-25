import re,glob,os
X='/home/claude/sfx2/'; F=[f.lower() for f in glob.glob(X+'rob/**/*.*',recursive=True)+glob.glob(X+'ef/**/*.*',recursive=True)+glob.glob('/home/claude/ng/sfx/*.ogg')+glob.glob('/home/claude/bridge/sfx/*.mp3')]
s=open('mix.py').read()
for k in sorted(set(re.findall(r"[^F(]\(?'([A-Za-z0-9][\w-]{4,})'",s))):
    if k in('fold','holds','again','pants','theme-sneaky'): continue
    n=sum(k.lower() in f for f in F); n or print('missing',k)
