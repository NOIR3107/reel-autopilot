"""Everything drawn over the render in 2D: background crop and mood, weather, dust, glows, grade."""
PL={}
def noise2(h,w,seed,o=5):
    import cv2; r=np.random.default_rng(seed); a=np.zeros((h,w),np.float32); k=1.
    for i in range(o): n=3*2**i; a+=k*cv2.resize(r.random((n,n)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); k*=.55
    return (a-a.min())/(a.max()-a.min())
def moodplate(im,mood):
    import cv2; h,w=im.shape[:2]; f=im.astype(np.float32)/255; y=np.linspace(0,1,h)[:,None,None]
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); gr=cv2.GaussianBlur((((hsv[...,0]>26)&(hsv[...,0]<72)&(hsv[...,1]>45))*255).astype(np.uint8),(0,0),w/900).astype(np.float32)[...,None]/255*np.clip((y-.44)/.06,0,1); lum=f.mean(2,keepdims=True); skym=np.clip((.50-y)/.12,0,1)
    if mood=='morning': f=f*np.array([.90,.985,1.05],np.float32); f+=skym*np.clip(y/.5,0,1)**2*np.array([.01,.045,.08],np.float32)
    if mood=='sunset': f=f*(1-skym*.55)+skym*.55*(np.array([.62,.42,.42],np.float32)*(1-y/.5)+np.array([.38,.66,1.0],np.float32)*(y/.5))*np.clip(lum*1.5,0,1.15); f=f*np.array([.74,.86,1.03],np.float32); f=f*(1-gr*.55)+gr*.55*lum*np.array([.42,.92,1.35],np.float32)
    if mood=='snow': sn=np.clip(lum*1.5+.36,0,1)*np.array([1.03,1.0,.97],np.float32); f=f*(1-gr*.86)+gr*.86*sn; f=f*.6+.4*f.mean(2,keepdims=True); f=f*(1-skym*.55)+skym*.55*np.array([.86,.82,.78],np.float32)
    if mood=='night':
        f=(f*.45+lum*.55)*np.array([.66,.42,.29],np.float32)*1.45; sky_=np.clip((.47-y)/.10,0,1); f=f*(1-sky_*.55)+sky_*.55*(np.array([.30,.13,.07],np.float32)*(1-y/.5)+np.array([.52,.31,.20],np.float32)*(y/.5)); r=np.random.default_rng(2); st=np.zeros((h,w),np.float32)
        for i in range(260): x_,y_=int(r.uniform(0,w)),int(r.uniform(0,h*.36)); cv2.circle(st,(x_,y_),max(1,int(w/900*r.uniform(.6,1.7))),float(r.uniform(.3,1.)),-1,cv2.LINE_AA)
        f+=st[...,None]*sky_*.8; mx,my,mr=int(w*.70),int(h*.215),int(w*.062); g=np.zeros((h,w),np.float32); cv2.circle(g,(mx,my),mr,1.,-1,cv2.LINE_AA); tx=noise2(h//8,w//8,4); tx=cv2.resize(tx,(w,h)); hl=cv2.GaussianBlur(cv2.resize(g,(w//8,h//8)),(0,0),w/8*.09); hl=cv2.resize(hl,(w,h)); hl2=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(w//8,h//8)),(0,0),w/8*.03),(w,h)); f+=hl[...,None]*np.array([.75,.55,.42],np.float32)*.9+hl2[...,None]*np.array([.6,.5,.42],np.float32)*.5; f=f*(1-g[...,None])+g[...,None]*(np.array([.92,.96,.98],np.float32)*(.80+.26*tx[...,None]))
        for wx,wy,ww,wh in((.0095,.535,.022,.024),(.116,.535,.030,.024)):
            m=np.zeros((h,w),np.float32); cv2.rectangle(m,(int((wx-ww/2)*w),int((wy-wh/2)*h)),(int((wx+ww/2)*w),int((wy+wh/2)*h)),1.,-1); gl=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(w//4,h//4)),(0,0),w/4*.03),(w,h)); f=f*(1-m[...,None]*.9)+m[...,None]*np.array([.30,.68,1.0],np.float32)*.95+gl[...,None]*np.array([.12,.35,.6],np.float32)*1.6
    return (np.clip(f,0,1)*255).astype(np.uint8)
def getplate(name,mood):
    import cv2; k=(name,mood)
    if k not in PL:
        im=cv2.imread(f'{HERE}/plates/{name}.jpg'); PL[k]=moodplate(im,mood) if name=='meadow' else im
    return PL[k]
def finish(rgba,shot,t,wn,R_,W,H,f):
    import cv2; cx,cy,z=wn; k=W/1080; nm=CURSET; mood=CURMOOD if nm=='meadow' else 'day'; fx=R_.get('fx',[]); rng=np.random.default_rng
    if nm=='arena': nm='arena%d'%(int(t*7)%4)
    pl=getplate(nm,mood); h0,w0=pl.shape[:2]; s=W*z/w0; M=np.float32([[s,0,W/2-cx*w0*s],[0,s,H/2-cy*h0*s]]); shx=shy=0.
    for a,p in R_.get('shake',[]):
        u=t-a
        if 0<=u<.5: e=p*k*math.exp(-u*9); shx+=e*math.sin(u*70); shy+=e*math.cos(u*83)
    M[0,2]+=shx*.6; M[1,2]+=shy*.6; bg=cv2.warpAffine(pl,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); b=max(0,z-1.35)*5.5*k
    if mood!='night' and nm=='meadow' and b<1: # wind in the grass
        yy,xx=np.mgrid[0:H:8,0:W:8].astype(np.float32); am=np.clip((yy/H-.55)/.3,0,1)*2.2*k; dx=am*np.sin(xx*.012/k+yy*.02/k-t*3.4); bg=cv2.remap(bg,cv2.resize(xx+dx,(W,H)),cv2.resize(yy,(W,H)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if b>.6: r=int(b)|1; q=cv2.resize(bg,(W//2,H//2),interpolation=cv2.INTER_AREA); d=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r//2*2+1,)*2).astype(np.float32); q=cv2.filter2D(q,-1,d/d.sum()) if r>1 else q; bg=cv2.resize(cv2.GaussianBlur(q,(0,0),max(.5,b*.12)),(W,H))
    px=lambda P_: (lambda u: (((u[0]-cx)*z+.5)*W,((u[1]-cy)*z+.5)*H,z*H/(2*math.tan(D(FV)/2)*max(.3,u[2]))))(uv(P_))
    L_={}; bloom=R_.get('bloom',.35)
    back=np.zeros((H,W,3),np.float32); add=np.zeros((H//4,W//4,3),np.float32)
    A=rgba[...,3:].astype(np.float32)/255; sh=(rgba[...,:3].max(2,keepdims=True)<5)&(A<.985); A=np.where(sh,A*(.42 if mood=='night' else .8),A); im=bg.astype(np.float32)*(1-A)+rgba[...,:3].astype(np.float32)*np.where(A>0,1,0) if False else bg.astype(np.float32)*(1-A)+rgba[...,:3].astype(np.float32)*A
    if shx or shy: im=cv2.warpAffine(im,np.float32([[1,0,shx*.4],[0,1,shy*.4]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    ov=im
    def poly(p,c,a): lay=np.zeros((H,W),np.uint8); cv2.fillPoly(lay,[np.round(np.array(p)*8).astype(np.int32)],255,cv2.LINE_AA,3); return lay,c,a
    def blend(mask,c,a): nonlocal ov; m=mask.astype(np.float32)[...,None]/255*a; ov=ov*(1-m)+np.array(c,np.float32)*m
    def hexb(c): v=[int(c[i:i+2],16) for i in(1,3,5)]; return (v[2],v[1],v[0])
    def soft(x,y,r,c,a):
        x,y,r=x/4,y/4,max(1.,r/4); x0,x1,y0,y1=int(max(0,x-r)),int(min(W//4,x+r+1)),int(max(0,y-r)),int(min(H//4,y+r+1))
        if x1<=x0 or y1<=y0: return
        gy,gx=np.mgrid[y0:y1,x0:x1]; g=np.clip(1-np.hypot(gx-x,gy-y)/r,0,1)**2; add[y0:y1,x0:x1]+=g[...,None].astype(np.float32)*np.array(c,np.float32)*a
    def puff(x,y,r,a,c,sd):
        nonlocal ov; r=int(max(3,r)); X0,Y0=int(x-r),int(y-r); x0,x1,y0,y1=max(0,X0),min(W,X0+2*r),max(0,Y0),min(H,Y0+2*r)
        if x1<=x0 or y1<=y0 or a<=.01: return
        if 'pf' not in PL: PL['pf']=[np.clip(noise2(96,96,i)*1.5-.35,0,1)*np.clip(1-np.hypot(*(np.mgrid[-1:1:96j,-1:1:96j])),0,1)**.8 for i in range(5)]
        m=cv2.resize(PL['pf'][sd%5].astype(np.float32),(2*r,2*r))[y0-Y0:y1-Y0,x0-X0:x1-X0,None]*a; ov[y0:y1,x0:x1]=ov[y0:y1,x0:x1]*(1-m)+np.array(c,np.float32)*m
    for e in fx:
        n=e[0]
        if n=='dust':
            u=t-e[1]
            if 0<=u<1.5:
                x,y,pm=px(e[2]); 
                for i in range(e[4]): r=rng(int(e[1]*100)+i*7); an=r.uniform(0,6.28); v=r.uniform(.3,1.)*e[3]; ds=v*(1-math.exp(-u*4.5)); puff(x+math.cos(an)*ds*pm,y-abs(math.sin(an))*ds*pm*.45-u*.12*pm,(.13+.30*(1-math.exp(-u*3)))*e[3]*pm*r.uniform(.6,1.1),.75*(1-u/1.5)**1.4,(150,186,208) if CURSET=='arena' else (120,160,170),i)
        if n=='straw':
            u=t-e[1]
            if 0<=u<1.3:
                x,y,pm=px(e[2]); m=np.zeros((H,W),np.uint8)
                for i in range(e[3]): r=rng(int(e[1]*97)+i*11); vx,vz=r.normal(0,1.1),r.uniform(.6,2.8); X=x+vx*u*pm*.8; Y=y-(vz*u-4.9*u*u)*pm+0; an=r.uniform(0,6.28)+u*r.uniform(-9,9); l=r.uniform(.03,.075)*pm; cv2.line(m,(int((X-math.cos(an)*l)*8),int((Y-math.sin(an)*l)*8)),(int((X+math.cos(an)*l)*8),int((Y+math.sin(an)*l)*8)),255,max(1,int(.0045*pm)),cv2.LINE_AA,3)
                blend(m,(98,190,226),1-u/1.3*.6)
        if n in('petals','leaves','snow','confetti'):
            t0=e[1] if n=='confetti' else -9; cnt=e[2] if n=='confetti' else e[1]
            if t<t0: continue
            groups={}
            for i in range(cnt):
                r=rng(500+i); dep=r.uniform(.45,1.6); sp={'petals':.07,'leaves':.12,'snow':.16,'confetti':.17}[n]*dep; x=(r.uniform(-.2,1.2)+(.05 if n!='confetti' else .01)*t*dep+.03*math.sin(t*1.7+i)-cx*0)%1.2-.1; y=(r.uniform(0,1.15)+sp*(t+(3 if t0<0 else 0)-max(0,t0)))%1.15-.07 if t0<0 else -.1-r.uniform(0,.5)+sp*2.4*(t-t0)
                sz={'petals':10,'leaves':15,'snow':7,'confetti':11}[n]*k*dep; X,Y=x*W,y*H; an=t*r.uniform(-3,3)+i; sq=.35+.65*abs(math.sin(t*r.uniform(1.5,4)+i)); c={'petals':e[2] if n=='petals' else None,'leaves':['#c9762a','#d99a34','#a8481f'][i%3],'snow':'#ffffff','confetti':['#ffd45a','#5f8fe0','#e0525a','#ffffff'][i%4]}[n]
                pts=[(X+math.cos(an+q)*sz*(1 if j%2==0 else .55*sq),Y+math.sin(an+q)*sz*(1 if j%2==0 else .55*sq)) for j,q in enumerate((0,1.57,3.14,4.71))]; m=groups.setdefault(c,np.zeros((H,W),np.uint8)); (cv2.circle(m,(int(X*8),int(Y*8)),int(sz*.55*8),255,-1,cv2.LINE_AA,3) if n=='snow' else cv2.fillPoly(m,[np.round(np.array(pts)*8).astype(np.int32)],255,cv2.LINE_AA,3))
            for c,m in groups.items(): blend(cv2.GaussianBlur(m,(0,0),1.1*k),hexb(c),.88)
        if n=='rain':
            m=np.zeros((H,W),np.uint8)
            for i in range(e[1]): r=rng(900+i); dep=r.uniform(.5,1.7); y=(r.uniform(0,1)+t*2.3*dep)%1.2-.1; x=(r.uniform(-.1,1.1)-.05*y); l=.035*dep; cv2.line(m,(int(x*W*8),int(y*H*8)),(int((x-l*.10)*W*8),int((y+l)*H*8)),int(90+70*dep),max(1,int(1.5*dep*k)),cv2.LINE_AA,3)
            blend(m,(255,226,205),.50)
        if n=='drops':
            m=np.zeros((H,W),np.uint8)
            for i in range(70):
                r=rng(1300+i); per=r.uniform(.35,.6); q=t/per+r.random(); c_=int(q); u=q-c_; r2=rng(1300+i*131+c_); d=r2.uniform(3.4,9.0); a_=at(d,r2.uniform(-.28,.28)*d); x,y,pm=px((*a_,0.)); rr=.10*u*pm
                if rr>1: cv2.ellipse(m,(int(x),int(y)),(int(rr),max(1,int(rr*.28))),0,0,360,int(200*(1-u)),max(1,int(1.5*k)),cv2.LINE_AA)
            blend(m,(255,225,205),.6)
        if n in('flies','embers','motes'):
            for i in range(e[1]):
                r=rng(1700+i); dep=r.uniform(.5,1.6)
                if n=='flies': x=r.uniform(0,1)+.05*math.sin(t*r.uniform(.5,1.1)+i); y=r.uniform(.42,.95)+.03*math.sin(t*r.uniform(.6,1.3)+i*2); a=max(0,math.sin(t*r.uniform(1.4,2.8)+i*1.7)); c=(90,235,215); sz=9
                elif n=='embers': y=1.05-(r.uniform(0,1.1)+t*.16*dep)%1.1; x=r.uniform(0,1)+.03*math.sin(t*2+i); a=.8*y; c=(50,150,255); sz=6
                else: x=(r.uniform(0,1)+.012*t*dep+.01*math.sin(t+i))%1; y=(r.uniform(0,1)-.012*t)%1; a=.35+.3*math.sin(t*1.3+i); c=(150,205,240); sz=4.5
                soft(x*W,y*H,sz*3.2*k*dep,c,.9*a); a>.25 and n!='motes' and cv2.circle(ov,(int(x*W),int(y*H)),max(1,int(sz*.32*k*dep)),tuple(min(255,v*1.1+40) for v in c),-1,cv2.LINE_AA)
        if n=='sun': soft(W*.05,H*.06,W*1.1,(110,175,235),.13)
        if n=='ray': 
            for i in range(4): m=np.zeros((H//4,W//4),np.float32); x0=W//4*(.18+.21*i); cv2.fillPoly(m,[np.array([[x0,0],[x0+W*.02,0],[x0+W*.10+20,H//4],[x0-W*.03+20,H//4]],np.int32)],1.); m=cv2.GaussianBlur(m,(0,0),W/4*.025); add+=m[...,None]*np.array((130,190,235),np.float32)*(.13+.03*math.sin(t*1.1+i))*np.linspace(1,.25,H//4,dtype=np.float32)[:,None,None]
        if n=='flick': add+=np.array((30,75,130),np.float32)*(.09+.05*math.sin(t*11)+.04*math.sin(t*23+1))
        if n=='burst':
            u=t-e[1]
            if 0<=u<.32:
                x,y,pm=px(e[2]); soft(x,y,pm*1.7*e[3],(160,215,255),2.2*(1-u/.32)); m=np.zeros((H,W),np.uint8)
                for i in range(18): r=rng(i); an=i*.35+r.uniform(-.1,.1); l0=pm*(.15+u*3.2)*r.uniform(.6,1.1); l1=l0+pm*r.uniform(.2,.7)*(1-u/.32); cv2.line(m,(int(x+math.cos(an)*l0),int(y+math.sin(an)*l0)),(int(x+math.cos(an)*l1),int(y+math.sin(an)*l1)),255,max(1,int(5*k*(1-u/.32))),cv2.LINE_AA)
                blend(m,(190,235,255),1.); 
                if u<.05: ov=ov*.45+255*.55
        if n=='slash':
            u=t-e[1]+.05
            if 0<=u<.26:
                x,y,pm=px(e[2]); R0=pm*.95; m=np.zeros((H,W),np.uint8); a0=-2.4+min(1,u/.10)*2.6; pts=[(x-pm*.35+R0*math.cos(q),y+R0*.62*math.sin(q)) for q in np.linspace(a0-1.9*(1-u/.26),a0,24)]; pts+= [(x-pm*.35+R0*(.86-.10*math.sin(j/23*3.1))*math.cos(q),y+R0*.52*math.sin(q)) for j,q in enumerate(np.linspace(a0,a0-1.9*(1-u/.26),24))]; cv2.fillPoly(m,[np.array(pts,np.int32)],255,cv2.LINE_AA); blend(cv2.GaussianBlur(m,(0,0),2*k),(255,240,235),.85*(1-u/.26)); soft(x,y,pm*1.2,(255,190,200),1.1*(1-u/.26))
        if n=='splash':
            u=t-e[1]
            if 0<=u<.8:
                x,y,pm=px(e[2]); m=np.zeros((H,W),np.uint8)
                for i in range(e[3]*2): r=rng(60+i); vx,vz=r.normal(0,1.3),r.uniform(1.,3.4); X=x+vx*u*pm; Y=y-(vz*u-4.9*u*u)*pm; cv2.circle(m,(int(X*8),int(Y*8)),int(r.uniform(.012,.035)*pm*8*(1-u*.7)),255,-1,cv2.LINE_AA,3)
                blend(m,(120,190,235),.85)
        if n in('stars','hearts'):
            u=t-e[1]; dur=e[3] if len(e)>3 else 2.2
            if 0<=u<dur:
                x,y,pm=px(headpos(e[2],.8)); hp=e[2].b['H'].matrix_world.translation; x,y,pm=px((hp.x,hp.y,hp.z+.36)); a=min(1,u*6)*min(1,(dur-u)*4)
                for i in range(5 if n=='stars' else 4):
                    if n=='stars': q=t*5+i*1.257; X,Y=x+math.cos(q)*pm*.33,y+math.sin(q)*pm*.09; r_=pm*.055*(1+.25*math.sin(q)); pts=[(X+r_*(1 if j%2==0 else .42)*math.cos(j*.628-1.57),Y+r_*(1 if j%2==0 else .42)*math.sin(j*.628-1.57)) for j in range(10)]; c='#ffd84a'
                    else: v=(u*.45+i*.25)%1; X,Y=x+math.sin(i*2.4+u*2)*pm*.34,y+pm*(.15-.55*v); r_=pm*.05*math.sin(v*math.pi)+.1; pts=[(X+r_*1.1*16*math.sin(q)**3/16,Y-r_*(13*math.cos(q)-5*math.cos(2*q)-2*math.cos(3*q)-math.cos(4*q))/15) for q in np.linspace(0,6.28,26)]; c='#f0708c'
                    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.array(pts)*8).astype(np.int32)],255,cv2.LINE_AA,3); blend(m,hexb(c),a)
        if n=='eyes' and t>e[1]:
            hb_=e[2].b['H'].matrix_world; hd=e[2].dim[7]
            for sg in(-1,1): x,y,pm=px(hb_@Vector((sg*hd[0]*.40,-hd[1],-.07*hd[2]))); a=min(1,(t-e[1])*2.5); soft(x,y,pm*.15,(255,120,190),1.5*a); soft(x,y,pm*.05,(255,235,250),1.2*a)
        if n in('glow','glint','ribglow'):
            u=t-e[1]
            if u<0: continue
            o=e[2]; P_=o.matrix_world.translation if hasattr(o,'matrix_world') else o.b['handR'].matrix_world.translation; x,y,pm=px(P_)
            if n=='glint':
                if u<.9: a=math.sin(u/.9*math.pi); l=pm*.13*e[3]*a; [cv2.line(ov,(int(x-dx*l),int(y-dy*l-.02*pm)),(int(x+dx*l),int(y+dy*l-.02*pm)),(235,250,255),max(1,int(3*k)),cv2.LINE_AA) for dx,dy in((1,0),(0,1))]; soft(x,y,l*1.5+4,(170,220,255),.32*a)
            elif n=='glow': a=min(1,u*3)*(1 if e[4]>1.5 else max(0,1-u/1.6)); soft(x,y,pm*.62*e[4]**.5,hexb(e[3]),a*e[4]*(.85+.15*math.sin(t*9))); [soft(x+math.cos(i*2.4+t*1.3)*pm*.3*((u*.6+i*.13)%1)*1.6,y-pm*.7*((u*.5+i*.17)%1),pm*.04,hexb('#c9a0ff'),1.4*a*(1-((u*.5+i*.17)%1))) for i in range(10)]
            else: soft(x,y,pm*.20,(255,215,245),min(1,u*2)*1.3)
    lv=1.
    for e in fx:
        if e[0]=='dim': lv*=1-e[2]*(.75 if e[2]>=1 else 1)*min(1,max(0,(t-e[1])/.8)) if e[2]<1 else 1-min(1,max(0,(t-e[1])/1.4))
        if e[0]=='black' and t>=e[1]: lv=0.
    q=cv2.resize(ov,(W//4,H//4),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(np.clip(q-178,0,255),(0,0),9*k); g+=.6*cv2.GaussianBlur(np.clip(q-178,0,255),(0,0),26*k); 
    if lv<1: ov=ov*lv
    ov=ov+cv2.resize(g*bloom*1.25*max(lv,.4 if lv>0 else 0)+add*(1 if lv>0 else 0),(W,H),interpolation=cv2.INTER_LINEAR); yy,xx=np.ogrid[-1:1:H*1j,-1:1:W*1j]; v=1-.20*np.clip((xx**2*.7+yy**2*.8)-.35,0,2); ov=np.clip(ov*v[...,None],0,255)/255; ov=ov*.86+.14*ov*ov*(3-2*ov); n_=rng(f).normal(0,.008,(H//2,W//2)).astype(np.float32); ov+=cv2.resize(n_,(W,H))[...,None]*(lv>0); return (np.clip(ov,0,1)*255).astype(np.uint8)
