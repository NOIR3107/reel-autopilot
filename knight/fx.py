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
    M[0,2]+=shx*.6; M[1,2]+=shy*.6; pan=R_.get('pan',(0,0)); M[0,2]-=pan[0]*w0*s; M[1,2]-=pan[1]*h0*s; bg=cv2.warpAffine(pl,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101 if nm=='sky' else cv2.BORDER_REPLICATE); b=max(0,z-1.35)*5.5*k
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
    # ---- magic: lightning, cracks, shock rings, rising rocks (colours are B,G,R)
    VI,WH_=(255,92,150),(255,240,248); tk=int(t*18) # lightning changes shape 18 times a second
    def zig(p,q,r,rough=.20):
        P_=[np.array(p,float),np.array(q,float)]; d=np.hypot(*(P_[1]-P_[0]))*rough
        while d>5*k and len(P_)<260:
            Q=[P_[0]]
            for a_,b_ in zip(P_,P_[1:]): n_=np.array([-(b_-a_)[1],(b_-a_)[0]]); n_/=max(1e-6,np.hypot(*n_)); Q+=[(a_+b_)/2+n_*r.normal(0,d*.55),b_]
            P_=Q; d*=.54
        return np.array(P_)
    def light(paths,a,behind=False): # paths: (points, width in 1080 px); behind = the people cover it, its glow still wraps round them
        nonlocal ov,add
        if a<=.02: return
        c0=np.zeros((H,W),np.uint8); g0=np.zeros((H//4,W//4),np.uint8)
        for P_,w_ in paths: cv2.polylines(c0,[np.round(P_*8).astype(np.int32)],False,255,max(1,int(round(w_*k))),cv2.LINE_AA,3); cv2.polylines(g0,[np.round(P_*2).astype(np.int32)],False,255,max(1,int(round(w_*k*.9))),cv2.LINE_AA,3)
        g1=cv2.GaussianBlur(g0.astype(np.float32),(0,0),3.2*k)+1.5*cv2.GaussianBlur(g0.astype(np.float32),(0,0),11*k); add+=np.clip(g1/255,0,1.0)[...,None]*np.array(VI,np.float32)*.62*a; c0=cv2.GaussianBlur(c0,(0,0),max(.4,1.1*k)); blend((c0*(1-A[...,0])).astype(np.uint8) if behind else c0,WH_,min(1,a))
    def tree(p,q,w_,r,depth=2):
        P_=zig(p,q,r); O_=[(P_,w_)]
        if depth:
            for i in range(4 if depth==2 else 2): j=int(r.uniform(.12,.85)*(len(P_)-1)); v=(np.array(q,float)-np.array(p,float))*r.uniform(.14,.36); an=r.uniform(.35,.95)*r.choice([-1,1]); v=np.array([v[0]*math.cos(an)-v[1]*math.sin(an),v[0]*math.sin(an)+v[1]*math.cos(an)]); O_+=tree(P_[j],P_[j]+v,w_*.45,r,depth-1)
        return O_
    FC={0:((40,120,255),(30,95,255),(120,225,255)),1:((255,70,150),(255,80,150),(255,215,240))} # edge, glow, core
    RAMP={0:np.array([[10,14,70],[14,40,190],[18,95,250],[60,175,255],[170,240,255]],np.float32),1:np.array([[70,8,40],[190,26,90],[255,80,150],[255,150,205],[255,232,248]],np.float32)}
    def flame_px(x,y,h,w,col,seed,al,behind=False):
        nonlocal ov
        if h<4 or w<3 or al<.03 or x<-2*w or x>W+2*w: return
        if 'fn' not in PL: from scipy.ndimage import gaussian_filter as gf; q,q2=[gf(np.random.default_rng(a_).normal(size=(256,256)),b2,mode='wrap').astype(np.float32) for a_,b2 in((3,7),(4,3))]; PL['fn']=[(z_-z_.mean())/z_.std() for z_ in(q,q2)]
        N1,N2=PL['fn']; gh,gw=int(min(200,max(24,h/2.5))),int(min(140,max(16,w*2/2.5))); v,u=np.mgrid[0:gh,0:gw].astype(np.float32); v=1-(v+.5)/gh; u=((u+.5)/gw*2-1)*1.7
        S_=lambda N,su,sv,sp,o: cv2.remap(N,((u*su+seed*o)%256).astype(np.float32),((v*sv-t*sp+seed*o*1.7)%256).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        uu=u+S_(N1,16,34,64,37)*.40*v**.8+.10*np.sin(t*9+seed+v*5)*v; wd=.92*np.minimum(1,(v*5+.25))*(1-v)**.85+.02; d=1-np.abs(uu)/wd; I=d*1.15-.10+S_(N2,22,30,105,53)*.26*(.4+v)-v*.32; I=np.clip(I,0,1)*np.clip((1.62-np.abs(u))*6,0,1)*np.clip((1-v)*9,0,1)*np.clip(v*14,0,1)
        x0,y0=int(x-w*1.7),int(y-h); x1,y1=int(x+w*1.7)+1,int(y)+1; I=cv2.resize(I,(x1-x0,y1-y0),interpolation=cv2.INTER_LINEAR); a0,a1,b0,b1=max(0,x0),min(W,x1),max(0,y0),min(H,y1)
        if a1<=a0 or b1<=b0: return
        I=I[b0-y0:b1-y0,a0-x0:a1-x0]; m=np.clip(I*3.2,0,1)*al
        if behind: m=m*(1-A[b0:b1,a0:a1,0])
        q=np.clip(I*1.25,0,1)*3.999; n0=q.astype(int); f_=(q-n0)[...,None]; c_=RAMP[col][n0]*(1-f_)+RAMP[col][n0+1]*f_; reg=ov[b0:b1,a0:a1]; m=m[...,None]; ov[b0:b1,a0:a1]=np.maximum(reg*(1-.75*m),c_*m+reg*(1-m)*1.0)
        soft(x,y-h*.35,max(w*1.6,h*.62),FC[col][1],.20*al)
    def flame(P_,h,w,col,seed,al,behind=False): # a wide fire is several tongues
        x,y,pm=px(P_); n_=max(1,int(round(w/.34))); r=rng(8000+seed)
        for i in range(n_): q=(i+.5)/n_*2-1 if n_>1 else 0; flame_px(x+q*w*.42*pm+r.normal(0,.03)*pm,y+r.uniform(0,.05)*pm,h*pm*(1-.45*abs(q)**1.5)*r.uniform(.72,1.05)*(1+.10*math.sin(t*7+i*2+seed)),pm*(w*.5 if n_==1 else .30*(.8+.5*r.random())*(1+.25*(h>1.2))),col,seed*3+i,al,behind)
    def sparkle_(P_,u,i,col,sz): r=rng(7300+i); an=r.uniform(0,6.28); sp=r.uniform(.8,3.2)*sz; x,y,pm=px((P_[0]+math.cos(an)*sp*u,P_[1],P_[2]+math.sin(an)*sp*u*.8+.6*u-2.2*u*u)); soft(x,y,pm*.055*(1-u/.7)+1.5,FC[col][2],1.5*(1-u/.7))
    def tip(S_): return S_.matrix_world@Vector((0,0,2.0))
    for e in fx:
        n=e[0]
        if n=='storm': # low dark clouds in front of the moon, lit from inside now and then
            yy=np.linspace(0,1,H,dtype=np.float32)[:,None]; y_=((yy-.5)/z+cy); sk=np.clip((.50-y_)/.10,0,1)*(1-A[...,0]); 
            if 'cl' not in PL: PL['cl']=noise2(256,512,21); PL['cl']=(PL['cl']-PL['cl'].min())/np.ptp(PL['cl'])
            X_=(np.arange(W,dtype=np.float32)/W-.5)/z+cx+t*.05; X_=(1-np.abs(X_%2-1))*511; M1=np.repeat(X_[None],H,0); M2=np.repeat(np.clip(y_*430,0,255).astype(np.float32),W,1); c_=cv2.remap(PL['cl'],M1,M2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); fl=max([0]+[math.exp(-(t-q)*7)*(.6+.4*math.sin(t*70)) for q in e[1] if t>=q]); cc=(np.array((62,40,34),np.float32)*(.35+1.5*c_[...,None]**2)+np.array(VI,np.float32)*fl*(.25+1.1*c_[...,None])); ov=ov*(1-sk[...,None]*.99)+cc*sk[...,None]*.99; ov=ov*(1-.18*(1-A)); add+=np.array(VI,np.float32)*fl*.10
        if n=='fire' and e[7]<=t<e[8]: # ('fire', foot, height m, width m, 0 orange | 1 purple, seed, strength, from, to, behind the people?)
            flame(e[1],e[2],e[3],e[4],e[5],e[6]*min(1,(t-e[7])*6)*min(1,(e[8]-t)*5),len(e)>9 and e[9])
        if n=='blade' and e[2]<=t<e[3]: # a burning sword: ('blade', S, from, to, colour, size)
            q=min(1,(t-e[2])*4)*min(1,(e[3]-t)*4); p0,p1=e[1].matrix_world@Vector((0,0,.45)),tip(e[1])
            for i in range(7): c_=p0.lerp(p1,i/6); flame(tuple(c_-Vector((0,0,.10))),.44*e[5]*(1.15-.5*abs(i/6-.45)),.24*e[5],e[4],40+i,.9*q,False)
            m_=p0.lerp(p1,.6); x,y,pm=px(m_); soft(x,y,pm*.9*e[5],FC[e[4]][1],.38*q)
        if n=='ball': # ('ball', from, to, leaves, lands, colour, size): a fireball with a tail
            u=(t-e[3])/(e[4]-e[3])
            if 0<=u<1.12:
                for i in range(9):
                    v=min(1,u)-i*.045
                    if v<0: continue
                    c_=Vector(e[1]).lerp(Vector(e[2]),v)+Vector((0,0,.35*math.sin(v*math.pi))); x,y,pm=px(c_); w_=e[6]*(1-i*.085)*(1 if u<1 else max(0,1-(u-1)*8)); flame(tuple(c_-Vector((0,0,.22*w_))),.75*w_,.46*w_,e[5],60+i,.95*(1-i*.08),False); i==0 and soft(x,y,pm*.9*w_,FC[e[5]][1],1.1)
            if u>=1 and t-e[4]<.7: k_=t-e[4]; x,y,pm=px(e[2]); soft(x,y,pm*(1.2+1.5*k_)*e[6],FC[e[5]][1],1.2*(1-k_/.7)**2); [sparkle_(e[2],k_,i,e[5],e[6]) for i in range(16)]
        if n=='suck' and e[1]<=t<e[4]: # every flame is pulled into the ribbon: ('suck', from, S, sources, to)
            u=(t-e[1])/(e[4]-e[1]); g_=e[2].matrix_world@Vector((0,0,.55))
            for i in range(54):
                r=rng(7100+i); w_=(u*1.35-r.random()*.45)/.8
                if not 0<w_<1: continue
                o_=Vector(e[3][i%len(e[3])])+Vector((r.normal(0,.35),r.normal(0,.2),r.uniform(.1,1.2))); v=w_**2.2; c_=o_.lerp(g_,v); an=w_*7+i; c_+=Vector((math.cos(an),0,math.sin(an)))*.55*(1-v)*v*2; x,y,pm=px(c_); mixc=tuple(a_*(1-v)+b2*v for a_,b2 in zip(FC[0][1],FC[1][1])); soft(x,y,pm*(.20*(1-v)+.05),mixc,1.0); flame(tuple(c_),.34*(1-.6*v),.20*(1-.5*v),1 if v>.45 else 0,80+i,.8,False)
            x,y,pm=px(g_); soft(x,y,pm*(.5+1.2*u),FC[1][1],1.1*u)
        if n=='cut' and 0<=t-e[1]<.42: # crescent of fire thrown off the blade: ('cut', t0, from, to, size, colour, tilt)
            u=(t-e[1])/.42; c_=Vector(e[2]).lerp(Vector(e[3]),1-(1-u)**2); x,y,pm=px(c_); R_a=pm*e[4]*(.7+.6*u); al=(1-u)**.8; r=rng(tk+int(e[1]*50)); P_=[]
            for g_ in np.linspace(-1.25,1.25,26): P_.append((x+math.cos(g_+e[6])*R_a,y+math.sin(g_+e[6])*R_a*.95))
            P_=np.array(P_); ln=np.linspace(0,1,26); th=np.sin(ln*math.pi)
            for q_,w_ in((0,26),(.05,12),(-.06,7)): light([(np.round((P_-(x,y))*(1+q_)+(x,y)+r.normal(0,1.5*k,P_.shape),2)[j:j+3],w_*th[j+1]+.6) for j in range(0,24,2)],al)
            [flame_px(P_[j][0],P_[j][1]+pm*.10,pm*.55*e[4]*th[j],pm*.34*e[4]*th[j],e[5],90+j,al,False) for j in range(3,24,3)]
        if n=='letters': # burning letters drifting up: ('letters', centre, count, spread)
            for i in range(e[2]):
                r=rng(7600+i); v=(t*r.uniform(.10,.2)+r.random())%1; c_=(e[1][0]+r.normal(0,1)*e[3]+.25*math.sin(t*1.7+i),e[1][1]+r.normal(0,.5),e[1][2]+v*2.6); x,y,pm=px(c_); s_=pm*.16; th=t*r.uniform(-1.6,1.6)+i; sq=.35+.65*abs(math.cos(t*r.uniform(1,2.2)+i)); dv=(1-v)
                po=[(x+s_*(a_*math.cos(th)-b2*sq*math.sin(th)),y+s_*(a_*math.sin(th)+b2*sq*math.cos(th))) for a_,b2 in((-1,-.7),(1,-.7),(1,.7),(-1,.7))]; lay,_,_=poly(po,0,0); blend(lay,(120+60*dv,170+50*dv,205+40*dv),.95*min(1,dv*3)*min(1,v*8)); soft(po[1][0],po[1][1],s_*1.5,FC[0][1],.8*min(1,dv*3)); flame_px(po[1][0],po[1][1],s_*1.8,s_*.9,0,120+i,.8*min(1,dv*3)*min(1,v*8),False)
        if n=='skybolts': # e[1] = strikes a second, all over the sky, behind him
            for i in range(int(t*e[1])-1,int(t*e[1])+1):
                r=rng(5200+i); u=t-i/e[1]-r.uniform(0,.15)
                if i>=0 and 0<=u<.24: x0=r.uniform(-.1,1.1)*W; I=(1-u/.24)*(.6+.4*(tk%2)); light(tree((x0,r.uniform(-.1,.15)*H),(x0+r.normal(0,.35)*W,r.uniform(.45,1.05)*H),r.uniform(3,8),rng(tk+i*77)),I,True); add+=np.array(VI,np.float32)*.05*I
        if n=='converge' and e[1]<=t<e[4]: # bolts from every side into the raised sword
            q=min(1,(t-e[1])*3)*min(1,(e[4]-t)*5); x,y,pm=px(tip(e[2])); r=rng(tk*13+3)
            for i in range(e[3]): an=-math.pi/2+(i/(e[3]-1)-.5)*4.2+r.normal(0,.06); light(tree((x+math.cos(an)*1.25*H,y+math.sin(an)*1.0*H),(x,y),r.uniform(4,10),r),q*(.45+.55*((tk+i)%3>0)),i%2==0)
            soft(x,y,pm*1.5,(255,190,215),1.0*q)
        if n=='halo' and t>e[1]: # rings of lightning turning round him
            q=min(1,(t-e[1])*2); cp=e[2].b['T'].matrix_world.translation+Vector((0,0,.35)); r=rng(tk*7+1)
            for j in range(e[4]):
                R_=e[3]*(1+.22*j); ti=(0,.20,-.20)[j%3]; dz=Vector((0,0,(0,.62,-.62)[j%3])); a0=t*(2.6-.9*j)*(-1)**j; pt=[]
                for g_ in np.linspace(0,6.2832,60): v=Vector((math.cos(g_+a0)*R_,math.sin(g_+a0)*R_,0)); v=Matrix.Rotation(.24,3,'X')@Matrix.Rotation(ti,3,'Y')@v; pt.append((cp+dz+v)*(1+r.normal(0,.0009)))
                Q=[px(p_) for p_ in pt]; dc=uv(cp)[2]
                fr=[uv(p_)[2]<=dc for p_ in pt]
                for front in(False,True): light([(np.array([Q[g_][:2],Q[g_+1][:2]]),4.5 if front else 3) for g_ in range(59) if fr[g_]==front and (g_//4+tk*3+j)%9>0],q*.9,not front)
        if n=='trail': # the bolt he leaves behind him: e[2](t) = where he was
            ps=[e[2](t-j*.025) for j in range(int(e[3]/.025)) if t-j*.025>=e[1]]
            if len(ps)>2:
                Q=np.array([px(p_)[:2] for p_ in ps]); r=rng(tk); pm=px(ps[0])[2]
                for g_,w_ in((.03,9),(.10,4),(.16,3)): q=Q+r.normal(0,g_*pm,Q.shape)*np.linspace(.15,1,len(Q))[:,None]; light([(q[j:j+3],w_*(1-j/len(q))+.8) for j in range(0,len(q)-2,2)],1.,True)
                [soft(q[0],q[1],pm*.55*(1-j/len(Q)),VI,.22) for j,q in enumerate(Q[::2])]
        if n=='rush': # clouds tearing past: e[1],e[2] = speed in pictures a second, e[3] = strength
            for j,(zz,al,bk) in enumerate(((1.0,.75,1),(1.9,.55,0),(3.4,.30,0))):
                if 'near' not in PL: PL['near']=cv2.imread(HERE+'/plates/clouds.jpg')[:1700]
                q=PL['near']; w1=W*1.25*zz; s_=w1/q.shape[1]; sp=.55+.6*j; m_=np.float32([[s_,0,-(t+j*.9)*e[1]*W*sp-j*317],[0,s_,-(t+j*.9)*e[2]*H*sp-j*211]]); c_=cv2.warpAffine(q,m_,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
                bl=max(1,int(abs(e[2])*H*sp/FPS*.6)),max(1,int(abs(e[1])*W*sp/FPS*.6)); c_=cv2.blur(c_,(bl[1],bl[0])) if j or max(bl)>3 else c_; a_=np.clip(c_.max(2).astype(np.float32)/150-.08,0,1)*al*e[3]*((1-A[...,0]) if bk else 1); ov=ov*(1-a_[...,None])+(c_.astype(np.float32)*1.25+np.array((26,14,18),np.float32))*a_[...,None]
        if n=='lines' and e[1]<=t<e[2]: # speed lines, e[3] = direction in degrees
            q=min(1,(t-e[1])*6)*min(1,(e[2]-t)*6); d_=np.array((math.cos(D(e[3])),math.sin(D(e[3])))); n_=np.array((-d_[1],d_[0])); c0=np.zeros((H,W),np.uint8)
            for i in range(46): r=rng(6100+i); v=(t*r.uniform(2.6,4.5)+r.random())%1; c_=np.array((W/2,H/2))+n_*r.uniform(-.75,.75)*H+d_*(v-.5)*2.4*H; l=r.uniform(.10,.30)*H; cv2.line(c0,tuple(int(z_*8) for z_ in c_),tuple(int(z_*8) for z_ in c_+d_*l),int(r.uniform(60,200)),max(1,int(r.uniform(1,3.4)*k)),cv2.LINE_AA,3)
            blend((c0*(1-.8*A[...,0])).astype(np.uint8),(255,225,235),.55*q)
        if n=='aura' and t>e[1]: # light pouring off the body
            u=min(1,(t-e[1])*2.5)*e[3]; b_=e[2].b
            for q,R_a in(('T',1.0),('H',.8),('shR',.7),('shL',.7),('hiR',.6),('hiL',.6)): x,y,pm=px(b_[q].matrix_world.translation); soft(x,y,pm*R_a,VI,.30*u*(.85+.15*math.sin(t*17+R_a*9)))
            for i in range(16): r=rng(2600+i); v=(t*r.uniform(.7,1.3)+r.random())%1; q=('shR','shL','handR','handL','H','kneeR')[i%5]; x,y,pm=px(b_[q].matrix_world.translation); soft(x+r.normal(0,.22)*pm+math.sin(t*5+i)*.06*pm,y-v*1.5*pm,pm*.22*(1-v)+2,VI,.55*u*(1-v))
        if n=='bolt':
            u=t-e[1]
            if 0<=u<e[3]:
                tg=e[2] if not hasattr(e[2],'matrix_world') else tip(e[2]); x,y,pm=px(tg); r=rng(tk*31+int(e[1]*100)); I=(1 if u<.12 else .55+.45*(tk%2))*(1-(u/e[3])**3); x0=x+(e[4] if len(e)>4 else .1)*W+r.normal(0,.02)*W; light(tree((x0,-.04*H),(x,y),10*(1-.6*u/e[3]),r)+(tree((x0+.12*W,-.04*H),(x,y),5,r,1) if u<.3 else []),I); soft(x,y,pm*1.3,(255,190,215),.9*I)
        if n=='arcs' and t>e[1]:
            b_=e[2].b; am=e[4]*min(1,(t-e[1])*5); N0=[px(b_[q].matrix_world.translation) for q in('handR','elR','shR','H','shL','elL','handL','hiR','knR','hiL','knL')]; pm=N0[2][2]; r=rng(tk*17+5); G_=[]
            for _ in range(int(5*am+1)): i,j=r.integers(0,len(N0),2); a_=np.array(N0[i][:2])+r.normal(0,.16,2)*pm; b2=np.array(N0[j][:2])+r.normal(0,.22,2)*pm; b2=a_+(b2-a_)*min(1,.95*pm/max(1,np.hypot(*(b2-a_)))); G_+=tree(a_,b2,4.2,r,1)
            if e[3]: s0,s1=px(e[3].matrix_world.translation),px(tip(e[3])); [G_.extend(tree(s0[:2],np.array(s1[:2])+r.normal(0,.10,2)*pm,4.5,r,1)) for _ in range(2)]; soft(s1[0],s1[1],pm*.45,VI,.55*am); soft((s0[0]+s1[0])/2,(s0[1]+s1[1])/2,pm*.55,VI,.45*am)
            light(G_,min(1,.75*am+.25*(tk%2)))
        if n=='cracks':
            u=t-e[1]
            if u>=0:
                G_=[]; R_=e[3]*(1-math.exp(-u*7)); 
                for i in range(9):
                    r=rng(3000+i); an=i*.698+r.uniform(-.28,.28); l=R_*r.uniform(.45,1.); X0,Y0=e[2][0],e[2][1]; Q=[px((X0,Y0,.02))[:2]]; F_=[]
                    for j in range(18):
                        an_=an+r.normal(0,.62); X0+=math.cos(an_)*l/18; Y0+=math.sin(an_)*l/18; Q.append(px((X0,Y0,.02))[:2])
                        if j in(5,10): a2=an+r.choice([-1,1])*r.uniform(.6,1.1); x_,y2=X0,Y0; q2=[Q[-1]]; [(q2.append(px((x_:=x_+math.cos(a2+(g3:=r.normal(0,.5)))*l/22,y2:=y2+math.sin(a2+g3)*l/22,.02))[:2])) for _ in range(6)]; F_.append((np.array(q2),2.6))
                    G_+=[(np.array(Q),5.5*(1-.5*(i%3)/2))]+F_
                light(G_,max(.0,min(1,1.25-u*.42)))
        if n=='shock':
            u=t-e[1]
            if 0<=u<.8:
                rr=e[3]*(1-math.exp(-u*5)); Q=[px((e[2][0]+math.cos(q)*rr,e[2][1]+math.sin(q)*rr,.05))[:2] for q in np.linspace(0,6.2832,72)]; r=rng(tk); light([(np.array(Q)+r.normal(0,3*k,(72,2)),9*(1-u/.8)+1)],(1-u/.8)**1.2)
                for i in range(26): q=i/26*6.2832; x,y,pm=px((e[2][0]+math.cos(q)*rr*.94,e[2][1]+math.sin(q)*rr*.94,.05)); puff(x,y-.18*pm,pm*(.28+.5*u),.55*(1-u/.8),(175,140,150),i)
        if n=='rocks':
            u=t-e[1]
            if u>=0:
                for i in range(e[4]):
                    r=rng(3300+i); an=r.uniform(0,6.28); d_=r.uniform(.35,1.)*e[3]; st_=r.uniform(0,.7); w_=u-st_
                    if w_<0: continue
                    fall=max(0,t-e[5]) if len(e)>5 else 0; z_=r.uniform(.5,1.1)*(1-math.exp(-w_*1.3))*1.7+.05*math.sin(t*3+i); z_=z_+fall*r.uniform(1.5,4.5)-4.9*fall*fall; dd=d_*(1+fall*r.uniform(.8,2.2))
                    if z_<-.05: continue
                    x,y,pm=px((e[2][0]+math.cos(an)*dd,e[2][1]+math.sin(an)*dd,z_)); s_=pm*r.uniform(.02,.085); th=t*r.uniform(-3,3)+i; po=[(x+s_*r.uniform(.45,1.25)*math.cos(th+j*.9),y+s_*r.uniform(.45,1.1)*math.sin(th+j*.9)) for j in range(7)]; lay,_,_=poly(po,0,0); blend(lay,(40,32,34),1.); lay,_,_=poly([(a_*.55+x*.45-s_*.18,b2*.55+y*.45-s_*.2) for a_,b2 in po],0,0); blend(lay,(86,62,70),.9); soft(x,y,s_*2.6,VI,.12)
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
        if n=='scrib': # a face nobody can remember: pencil scribbles over it, redrawn 9 times a second. ('scrib',point,size)
            x,y,pm=px(e[1]); m=np.zeros((H,W),np.uint8); r=rng(int(t*9)+700); q=np.linspace(0,34,260); R=pm*e[2]*(.45+.55*np.abs(np.sin(q*.37+r.uniform(0,6)))); m=cv2.polylines(m,[np.stack([(x+R*np.cos(q*1.9+r.uniform(0,6))*.92)*8,(y+R*np.sin(q*2.3+r.uniform(0,6))*1.15)*8],1).astype(np.int32)],False,255,max(1,int(5*k)),cv2.LINE_AA,3); blend(m,(225,225,235),.85)
        if n=='burst':
            u=t-e[1]
            if 0<=u<.32:
                x,y,pm=px(e[2]); soft(x,y,pm*1.7*e[3],(160,215,255),2.2*(1-u/.32)); m=np.zeros((H,W),np.uint8)
                for i in range(18): r=rng(i); an=i*.35+r.uniform(-.1,.1); l0=pm*(.15+u*3.2)*r.uniform(.6,1.1); l1=l0+pm*r.uniform(.2,.7)*(1-u/.32); cv2.line(m,(int(x+math.cos(an)*l0),int(y+math.sin(an)*l0)),(int(x+math.cos(an)*l1),int(y+math.sin(an)*l1)),255,max(1,int(5*k*(1-u/.32))),cv2.LINE_AA)
                blend(m,(190,235,255),1.); 
                if u<.05 and e[3]>.5: ov=ov*.45+255*.55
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
    for e in fx: # camera hits: white flash, zoom blur, split colours
        u=t-e[1] if e[0] in('flash','zoomb','split') else -1
        if u<0: continue
        if e[0]=='flash' and u<.16: q=e[2]*(1-u/.16)**1.4; ov=ov*(1-q)+np.array((255,225,240),np.float32)*q
        if e[0]=='zoomb' and u<.34:
            q=e[3]*(1-u/.34)**2; x,y,_=px(e[2]); S_=ov.copy()
            for i in range(1,7): g_=1+q*i/6; S_+=cv2.warpAffine(ov,np.float32([[g_,0,x*(1-g_)],[0,g_,y*(1-g_)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
            ov=S_/7
        if e[0]=='split' and u<.4: d=e[2]*k*(1-u/.4); ov=np.dstack([cv2.warpAffine(ov[...,0],np.float32([[1,0,d],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE),ov[...,1],cv2.warpAffine(ov[...,2],np.float32([[1,0,-d],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE)])
    lv=1.
    for e in fx:
        if e[0]=='dim': lv*=1-e[2]*(.75 if e[2]>=1 else 1)*min(1,max(0,(t-e[1])/.8)) if e[2]<1 else 1-min(1,max(0,(t-e[1])/1.4))
        if e[0]=='black' and t>=e[1]: lv=0.
    q=cv2.resize(ov,(W//4,H//4),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(np.clip(q-178,0,255),(0,0),9*k); g+=.6*cv2.GaussianBlur(np.clip(q-178,0,255),(0,0),26*k); 
    if lv<1: ov=ov*lv
    ov=ov+cv2.resize(g*bloom*1.25*max(lv,.4 if lv>0 else 0)+add*(1 if lv>0 else 0),(W,H),interpolation=cv2.INTER_LINEAR); yy,xx=np.ogrid[-1:1:H*1j,-1:1:W*1j]; v=1-.20*np.clip((xx**2*.7+yy**2*.8)-.35,0,2); ov=np.clip(ov*v[...,None],0,255)/255; ov=ov*.86+.14*ov*ov*(3-2*ov); n_=rng(f).normal(0,.008,(H//2,W//2)).astype(np.float32); ov+=cv2.resize(n_,(W,H))[...,None]*(lv>0); return (np.clip(ov,0,1)*255).astype(np.uint8)
