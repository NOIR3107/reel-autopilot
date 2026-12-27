"""Napoleon with the new opening: statues, "Number five", then the story. Reuses the finished pictures of ../napoleon; writes tl, place, caps, v/ and links the frames (python3 asm.py)."""
import json,os,shutil,sys
A='../napoleon/'; F=json.load(open('/home/claude/voices/five/picks.json')); O=json.load(open(A+'tl.json')); PL=json.load(open(A+'place.json')); C=json.load(open(A+'caps.json')); T=[];P=[];K=[];M=[]; f=0
S={s['id']:s for s in O}; order=['intro','five','wall']+[s['id'] for s in O if s['id'] not in('intro','five','wall')]
def line(i,at,parts): # parts: caption pieces as (first word, last word)
    shutil.copy(f'/home/claude/voices/five/{i}.wav',f'v/n{i}.wav'); P.append(dict(line=f'n{i}',at=round(at,3))); W=F[str(i)]['words']; t=F[str(i)]['text'].split()
    for n,(a,b) in enumerate(parts): K.append([round(at+W[a][1]-.03,2),round(at+(W[parts[n+1][0]][1]-.03 if n+1<len(parts) else F[str(i)]['sec']+.15),2),' '.join(t[a:b+1])])
for id in order:
    s=S[id]; n=48 if id=='five' else s['frames']; z=f/30; q=s['start']/30; T.append(dict(id=id,frames=n,cue=s['cue'],start=f)); M+=[s['start']+k for k in range(n)]
    if id=='intro': line(0,z+.12,[(0,2),(3,6)]); line(1,z+2.5,[(0,3)])
    elif id=='five': line(2,z+.05,[(0,1)])
    else:
        for l in PL:
            if q-1e-3<=l['at']<q+s['frames']/30-1e-3: shutil.copy(A+f"v/{l['line']}.wav",'v/'); P.append(dict(line=l['line'],at=round(l['at']-q+z,3)))
        K+=[[round(a-q+z,2),round(b-q+z,2),t] for a,b,t in C if q-.05<=a<q+s['frames']/30-.05]
    f+=n
assert len(P)==len(PL)-1+3 and len({p['line'] for p in P})==len(P)
json.dump(T,open('tl.json','w')); json.dump(P,open('place.json','w')); json.dump(sorted(K),open('caps.json','w')); miss=0
for i,k in enumerate(M):
    d,src=f'f/{i:04d}.jpg',os.path.abspath(A+f'f/{k:04d}.jpg')
    if os.path.lexists(d): os.unlink(d)
    if os.path.exists(src): os.symlink(src,d)
    else: miss+=1
print(f,'frames',f/30,'s, missing pictures',miss); print([(t['id'],t['start']) for t in T]); print([c[2] for c in sorted(K)])
