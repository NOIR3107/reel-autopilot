"""Captions and title cards: (start, end, [(text, colour)], kind)"""
import json,os,difflib
HERE=os.path.dirname(os.path.abspath(__file__)); TL=json.load(open(HERE+'/'+os.environ.get('TLF','tl.json'))); COL={'gr':'#ff8a6a','tm':'#8fd3ff','sa':'#ff8a6a','n':'#ffd866','kr':'#a6e07a','ra':'#a6e07a','rf':'#a6e07a','kw':'#ffb3d1','wa':'#ffb3d1','ki':'#ffb25a','t1':'#ffb25a','t2':'#ffb25a'}; WH='#ffffff'
c=lambda a:''.join(x for x in a.lower() if x.isalnum())
KEY='ninety-nine knights girl question straw fighting everyone winning almost done knight marry dummy win trained morning winter watch up make sir rook finest sword die vael war kind go crown rain medal name big murdered somebody promise princess prince killed stood killer note missed hundred list years drinks paid move avenge belly swung hit round horse five back used know forgets disgusting meadow day lost slower turn tie how lucky letters every month never answered got wooden sword fire guess ribbon woke paid burn dark face awake'.split()
def caps():
    O=[]
    for k,l in TL['lines'].items():
        if k==TL.get('say','n12'): continue # said over the follow screen, which carries its own words
        ws=l['text'].replace('—',' ').split(); A=[c(w) for w in ws]; Bw=[]
        for w,t in l['words']:
            Bw.append((c(w),t))
        at=[None]*len(ws)
        for a,b,n in difflib.SequenceMatcher(None,A,[w for w,_ in Bw],autojunk=False).get_matching_blocks():
            for i in range(n): at[a+i]=Bw[b+i][1]
        e=l['t']+l['sec']; at[0]=at[0] if at[0] is not None else l['t']
        for i in range(len(ws)):
            if at[i] is None: j=next((q for q in range(i,len(ws)) if at[q] is not None),None); p=at[i-1]; at[i]=p+((at[j] if j is not None else e)-p)/((j if j is not None else len(ws))-i+1)
        g=[]; col=COL[k.rstrip('0123456789')[:2] if k[0]!='t' else k[:2]] 
        def out():
            if g: O.append([g[0][1],None,[(w,col if c(w) in [c(x) for x in KEY] else WH) for w,_ in g],k])
        for i,(w,t) in enumerate(zip(ws,at)):
            if g and (len(g)==3 or len(' '.join(x for x,_ in g))+len(w)>15 or g[-1][0][-1] in '.?!,' or t-g[-1][1]>.75): out(); g=[]
            g.append((w,t))
        out(); 
    O.sort(key=lambda x:x[0])
    M=[]
    for g in O: # no lonely last words
        if M and M[-1][3]==g[3] and len(g[2])==1 and M[-1][2][-1][0][-1] not in '.?!,' and len(' '.join(w for w,_ in M[-1][2]+g[2]))<=20: M[-1][2]+=g[2]
        else: M.append(g)
    O=M
    for a,b in zip(O,O[1:]+[None]): e=TL['lines'][a[3]]; e=e['t']+e['sec']+.28; a[1]=min(e,b[0]) if b else e
    s={x['id']:(x['f0']/TL['fps'],x['f1']/TL['fps']) for x in TL['shots']}
    if 'titles' in TL: return O,[tuple(x) for x in TL['titles']]
    T=[(s['meet0'][0]+.05,s['meet0'][0]+1.75,'ELEVEN YEARS EARLIER'),(s['tavern1'][0]+.05,s['tavern1'][0]+1.7,'FIVE YEARS LATER')]
    return O,T
if __name__=='__main__':
    for a,b,p,k in caps()[0]: print('%.2f-%.2f %s | %s'%(a,b,k,' '.join(w for w,_ in p)))
