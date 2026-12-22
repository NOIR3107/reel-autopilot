// Crowd renderer: every person is ray-traced from capsules + spheres inside its own screen box, z-buffered.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct {float x,y,z;} v3;
static inline v3 V(float x,float y,float z){v3 a={x,y,z};return a;}
static inline v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline v3 mul(v3 a,float k){return V(a.x*k,a.y*k,a.z*k);}
static inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline v3 nrm(v3 a){return mul(a,1.f/sqrtf(dot(a,a)));}
static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float mx(float a,float b){return a>b?a:b;}
static inline float mn(float a,float b){return a<b?a:b;}
static int W,H; static float *Z; static unsigned char *C,*S;
static v3 eye,R,U,F; static float foc,cx,cy; static v3 L; static v3 fogc; static float pcx=0,pcz=0;void poolc(float x,float z){pcx=x;pcz=z;} static float fogk;
void init(int w,int h){W=w;H=h;free(Z);free(C);free(S);Z=malloc(sizeof(float)*w*h);C=malloc(3*w*h);S=malloc(w*h);}
void camera(float ex,float ey,float ez,float tx,float ty,float tz,float fov,float shift,float fog){
  eye=V(ex,ey,ez);F=nrm(sub(V(tx,ty,tz),eye));v3 up=fabsf(F.y)>.999?V(0,0,-1):V(0,1,0);R=nrm(cross(F,up));U=cross(R,F);
  foc=H*.5f/tanf(fov*.5f*M_PI/180);cx=W*.5f;cy=H*.5f+shift*H;L=nrm(V(-.55f,.95f,.45f));fogc=V(.062f,.075f,.36f);fogk=fog;}
static inline v3 ray(float px,float py){return add(add(mul(R,(px-cx)/foc),mul(U,(cy-py)/foc)),F);} // depth along F = t
static inline void put(int i,v3 c,float d){float f=1-expf(-d*fogk);c.x+=(fogc.x-c.x)*f;c.y+=(fogc.y-c.y)*f;c.z+=(fogc.z-c.z)*f;
  unsigned char*q=C+3*i;q[0]=255*cl(c.x);q[1]=255*cl(c.y);q[2]=255*cl(c.z);}
// ground: ultramarine floor with a light pool; field>0 draws the oval
void ground(float pool,float field,float fa,float fb){
  memset(S,0,W*H);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;v3 d=ray(x+.5f,y+.5f);Z[i]=1e9;
    if(d.y>-1e-5f){float k=cl(.5f+ (d.y/sqrtf(dot(d,d)))*2.2f);unsigned char*q=C+3*i;v3 c=V(.062f-.03f*k,.075f-.035f*k,.36f-.20f*k);q[0]=255*c.x;q[1]=255*c.y;q[2]=255*c.z;continue;}
    float t=-eye.y/d.y;Z[i]=t;float X=eye.x+d.x*t,Zz=eye.z+d.z*t;float r=sqrtf((X-pcx)*(X-pcx)+(Zz-pcz)*(Zz-pcz))/pool;
    float g=.42f+.58f*expf(-r*r*.9f);v3 c=V(.17f*g,.235f*g,.92f*g);
    float fw=t/foc*1.4f/ mx(.05f,-d.y/sqrtf(dot(d,d))); float G=pool<30?1.f:10.f; // faint floor grid for scale
    float gx=fabsf(X/G-roundf(X/G))*G,gz=fabsf(Zz/G-roundf(Zz/G))*G,lw=G*.006f;float ln=mx(cl((lw+fw-gx)/fw),cl((lw+fw-gz)/fw))*cl(lw*3/fw);
    c=add(c,mul(V(.10f,.12f,.12f),ln*.5f*g));
    if(field>0){float e=sqrtf(X*X/(fa*fa)+Zz*Zz/(fb*fb));if(e<1.06f){int st=((int)floorf((X+500)/9.f))&1;v3 gr=st?V(.13f,.47f,.24f):V(.16f,.54f,.28f);
        float rp=fabsf(e-.90f)*fb;if(rp<.35f+fw)gr=V(.9f,.92f,.88f);if(fabsf(X)<1.6f+fw&&fabsf(Zz)<11)gr=V(.80f,.70f,.50f);
        if(e>1.f)gr=V(.10f,.12f,.30f);float k=field;c=add(mul(c,1-k),mul(gr,k));}}
    put(i,c,t);}
}
static inline int proj(v3 p,float*sx,float*sy,float*d){v3 q=sub(p,eye);*d=dot(q,F);if(*d<.05f)return 0;*sx=cx+dot(q,R)/ *d*foc;*sy=cy-dot(q,U)/ *d*foc;return 1;}
void shadows(int n,const float*P,float str){ // P: x y z yaw scale arm seed kind
  float lx=-L.x/L.y,lz=-L.z/L.y;
  for(int k=0;k<n;k++){const float*p=P+8*k;float s=p[4];if(s<.05f||p[1]>3)continue;float sx,sy,d;if(!proj(V(p[0],0,p[2]),&sx,&sy,&d))continue;
    float px=s*foc/d;if(px<5)continue;float ln=1.45f*s;float ax=p[0]+lx*p[1],az=p[2]+lz*p[1];
    float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;int ok=1;for(int c=0;c<4;c++){float X=(c&1)?mx(ax,ax+lx*ln)+.35f*s:mn(ax,ax+lx*ln)-.35f*s,Zc=(c&2)?mx(az,az+lz*ln)+.35f*s:mn(az,az+lz*ln)-.35f*s;float a,b,e;if(!proj(V(X,0,Zc),&a,&b,&e)){ok=0;break;}x0=mn(x0,a);x1=mx(x1,a);y0=mn(y0,b);y1=mx(y1,b);}
    if(!ok)continue;int ix0=mx(0,x0),ix1=mn(W-1,x1),iy0=mx(0,y0),iy1=mn(H-1,y1);float vv=lx*lx+lz*lz;float lift=1/(1+p[1]*.8f);
    for(int y=iy0;y<=iy1;y++)for(int x=ix0;x<=ix1;x++){v3 r=ray(x+.5f,y+.5f);if(r.y>-1e-5f)continue;float t=-eye.y/r.y;float X=eye.x+r.x*t-ax,Zz=eye.z+r.z*t-az;
      float h=cl((X*lx+Zz*lz)/(vv*ln))*ln;if(h<0)h=0;float dx=X-lx*h,dz=Zz-lz*h,q=sqrtf(dx*dx+dz*dz)/s;float w=.20f+.03f*h;float a=cl((w-q)/(.05f+.10f*h/ln)+.3f)*lift*str;int v=a*255;int i=y*W+x;if(v>S[i])S[i]=v;}}
  for(int i=0;i<W*H;i++)if(S[i]){float k=1-S[i]/255.f*.62f;C[3*i]*=k;C[3*i+1]*=k;C[3*i+2]*=1-(1-k)*.85f;}
}
static inline float sph(v3 o,v3 d,float dd,v3 c,float r,v3*n){v3 q=sub(o,c);float b=dot(q,d),e=dot(q,q)-r*r,h=b*b-dd*e;if(h<0)return 1e9;float t=(-b-sqrtf(h))/dd;if(t<0)return 1e9;*n=mul(add(q,mul(d,t)),1/r);return t;}
static inline float cap(v3 o,v3 d,float dd,v3 a,v3 b,float r,v3*n){ // capsule
  v3 ba=sub(b,a),oa=sub(o,a);float baba=dot(ba,ba),bard=dot(ba,d),baoa=dot(ba,oa),rdoa=dot(d,oa),oaoa=dot(oa,oa);
  float A=baba*dd-bard*bard,B=baba*rdoa-baoa*bard,Cc=baba*oaoa-baoa*baoa-r*r*baba,h=B*B-A*Cc;if(h<0)return 1e9;
  float t=(-B-sqrtf(h))/A,y=baoa+t*bard;if(y>0&&y<baba){if(t<0)return 1e9;v3 p=add(oa,mul(d,t));*n=mul(sub(p,mul(ba,y/baba)),1/r);return t;}
  return sph(o,d,dd,y<=0?a:b,r,n);}
static const v3 SH[]={{.95f,.94f,.90f},{.98f,.50f,.42f},{1.f,.56f,.16f},{.60f,.74f,1.f},{.97f,.66f,.76f},{.96f,.92f,.98f},{.98f,.42f,.40f},{.74f,.88f,1.f},{.78f,1.f,.12f}}; // last = lime
static const v3 SK[]={{.98f,.80f,.66f},{.90f,.68f,.50f},{.72f,.49f,.34f},{.58f,.39f,.28f}};
static const v3 HR[]={{.13f,.09f,.08f},{.25f,.15f,.10f},{.08f,.07f,.10f},{.62f,.42f,.22f},{.45f,.20f,.12f}};
static const v3 TR[]={{.13f,.15f,.34f},{.17f,.17f,.24f},{.28f,.30f,.44f},{.10f,.11f,.22f}};
typedef struct{float d;int k;}ord;static int cmp(const void*a,const void*b){float x=((ord*)a)->d,y=((ord*)b)->d;return x<y?-1:x>y;}
static ord*O=0;static int On=0;
void people(int n,const float*P,float crowd){
  if(On<n){O=realloc(O,n*sizeof(ord));On=n;}int m=0;
  for(int k=0;k<n;k++){const float*p=P+8*k;if(p[4]<.03f)continue;v3 q=sub(V(p[0],p[1]+.85f*p[4],p[2]),eye);float d=dot(q,F);if(d<.35f)continue;float sx=cx+dot(q,R)/d*foc,sy=cy-dot(q,U)/d*foc,r=1.25f*p[4]*foc/d;if(sx+r<0||sx-r>W||sy+r<0||sy-r>H)continue;O[m].d=d;O[m++].k=k;}
  qsort(O,m,sizeof(ord),cmp);
  for(int j=0;j<m;j++){const float*p=P+8*O[j].k;float s=p[4],yaw=p[3],arm=p[5];unsigned sd=(unsigned)p[6];int kind=(int)p[7];float d=O[j].d,px=s*foc/d*1.75f;
    v3 shirt=SH[kind==8?8:sd%8],skin=SK[(sd/8)%4],hair=HR[(sd/32)%5],tr=TR[(sd/160)%4];
    float far_=cl((75-px)/55);if(kind!=8){shirt=add(mul(shirt,1+.10f*far_),V(.05f*far_,.05f*far_,.05f*far_));skin=add(mul(skin,1-.6f*far_),mul(shirt,.6f*far_));tr=add(mul(tr,1-.55f*far_),mul(shirt,.55f*far_));}else{skin=add(mul(skin,1-.9f*far_),mul(shirt,.9f*far_));tr=add(mul(tr,1-.8f*far_),mul(shirt,.8f*far_));}
    float tiny=cl((22-px)/12);if(kind!=8){v3 av=V(.93f,.86f,.90f);shirt=add(mul(shirt,1-.45f*tiny),mul(av,.45f*tiny));tr=add(mul(tr,1-.45f*tiny),mul(av,.45f*tiny));}
    float gain=1+.28f*far_+(kind==8?.5f*tiny:0);float ca=cosf(yaw),sa=sinf(yaw);v3 q=mul(sub(eye,V(p[0],p[1],p[2])),1/s);v3 o=V(q.x*ca-q.z*sa,q.y,q.x*sa+q.z*ca);
    v3 c0=sub(V(p[0],p[1],p[2]),eye);float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;float rr=px<40?.30f:(arm>.05f?.62f:.42f),top=arm>.05f?2.2f:1.86f;int ok=1;
    for(int c=0;c<8;c++){v3 w=add(c0,mul(V((c&1)?rr:-rr,(c&2)?top:-.02f,(c&4)?rr:-rr),s));float dd=dot(w,F);if(dd<.05f){ok=0;break;}float a=cx+dot(w,R)/dd*foc,b=cy-dot(w,U)/dd*foc;x0=mn(x0,a);x1=mx(x1,a);y0=mn(y0,b);y1=mx(y1,b);}
    if(!ok)continue;int ix0=mx(0,x0),ix1=mn(W-1,x1),iy0=mx(0,y0),iy1=mn(H-1,y1);
    int hi=px>=40;float sw=p[6]*.37f;
    v3 shL=V(-.225f,1.24f,0),shR=V(.225f,1.24f,0),elL=V(-.30f,.98f,.03f),haL=V(-.30f,.74f,.09f);
    float wv=.22f*sinf(sw+arm*20.f);float up=cl(arm);v3 elR=V(.30f+.10f*up,.98f+.40f*up,.03f+.03f*up),haR=V(.30f+(.12f+wv)*up,.74f+.98f*up,.09f);
    v3 lc=V(L.x*ca-L.z*sa,L.y,L.x*sa+L.z*ca);
    for(int y=iy0;y<=iy1;y++)for(int x=ix0;x<=ix1;x++){int i=y*W+x;if(Z[i]<d-.9f*s)continue;v3 r=ray(x+.5f,y+.5f);v3 e=V((r.x*ca-r.z*sa)/s,r.y/s,(r.x*sa+r.z*ca)/s);float ee=dot(e,e);
      float t=1e9,u;v3 nn,N={0,1,0};v3 col=shirt;
#define T(X,cc) u=X;if(u<t){t=u;N=nn;col=cc;}
      T(sph(o,e,ee,V(0,1.55f,0),.205f,&nn),skin)
      if(hi){T(cap(o,e,ee,V(0,.90f,0),V(0,1.16f,0),.205f,&nn),shirt)
        T(cap(o,e,ee,V(-.095f,.78f,0),V(-.10f,.10f,0),.09f,&nn),tr) T(cap(o,e,ee,V(.095f,.78f,0),V(.10f,.10f,0),.09f,&nn),tr)
        T(cap(o,e,ee,shL,elL,.065f,&nn),shirt) T(cap(o,e,ee,elL,haL,.052f,&nn),skin) T(cap(o,e,ee,shR,elR,.065f,&nn),shirt) T(cap(o,e,ee,elR,haR,.052f,&nn),skin)
        T(cap(o,e,ee,V(-.10f,.05f,.0f),V(-.10f,.05f,.11f),.062f,&nn),SH[0]) T(cap(o,e,ee,V(.10f,.05f,.0f),V(.10f,.05f,.11f),.062f,&nn),SH[0])
        T(sph(o,e,ee,V(0,1.60f,-.042f),.214f,&nn),hair)
      }else{T(cap(o,e,ee,V(0,.88f,0),V(0,1.20f,0),.22f,&nn),shirt) T(cap(o,e,ee,V(0,.16f,0),V(0,.72f,0),.15f,&nn),tr) if(px>=16)T(sph(o,e,ee,V(0,1.60f,-.042f),.214f,&nn),hair)}
      if(t>=1e8||t>=Z[i])continue;
      v3 h=add(o,mul(e,t));
      if(px>150&&h.z>.10f&&h.y>1.36f&&h.y<1.74f&&col.x==skin.x){float ex=fabsf(h.x)-.072f,ey=h.y-1.555f;if(ex*ex+ey*ey*.5f<.00062f)col=V(.07f,.06f,.10f);
        float my=h.y-(1.448f+h.x*h.x*3.2f);if(fabsf(h.x)<.07f&&fabsf(my)<.0095f)col=V(.45f,.14f,.15f);}
      float df=mx(0,dot(N,lc)),sky=.5f+.5f*N.y;float ao=crowd>0?1-crowd*(.62f-.30f*far_)*cl(1.15f-h.y*.85f):1;
      v3 vd=mul(e,-1/sqrtf(ee));float rim=1-mx(0,dot(vd,N));rim=rim*rim*rim*.22f;
      v3 li=V((.98f*df+.30f*sky+.10f)*ao,(.94f*df+.32f*sky+.11f)*ao,(.86f*df+.44f*sky+.20f)*ao);
      v3 c=V(col.x*li.x*gain+rim*.6f*ao,col.y*li.y*gain+rim*.7f*ao,col.z*li.z*gain+rim*ao);
      Z[i]=t;put(i,c,t);}
  }
}
// flat-shaded triangles for the stands: 9 floats + rgb
void tris(int n,const float*T){
  for(int k=0;k<n;k++){const float*q=T+12*k;float X[3],Y[3],D[3];int ok=1;v3 p[3];for(int c=0;c<3;c++){p[c]=V(q[3*c],q[3*c+1],q[3*c+2]);if(!proj(p[c],X+c,Y+c,D+c))ok=0;}if(!ok)continue;
    float ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]);if(fabsf(ar)<1e-4f)continue;v3 N=nrm(cross(sub(p[1],p[0]),sub(p[2],p[0])));if(dot(N,sub(eye,p[0]))<0)N=mul(N,-1);
    float l=.45f+.6f*mx(0,dot(N,L));v3 c=V(q[9]*l,q[10]*l,q[11]*l);
    int x0=mx(0,mn(X[0],mn(X[1],X[2]))),x1=mn(W-1,mx(X[0],mx(X[1],X[2]))+1),y0=mx(0,mn(Y[0],mn(Y[1],Y[2]))),y1=mn(H-1,mx(Y[0],mx(Y[1],Y[2]))+1);
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float a=x+.5f,b=y+.5f;float w0=((X[1]-a)*(Y[2]-b)-(X[2]-a)*(Y[1]-b))/ar,w1=((X[2]-a)*(Y[0]-b)-(X[0]-a)*(Y[2]-b))/ar,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;
      float z=1/(w0/D[0]+w1/D[1]+w2/D[2]);int i=y*W+x;if(z<Z[i]){Z[i]=z;put(i,c,z);}}}
}
unsigned char*buf(){return C;}
