// "Eclipse": a waisted toggle in a rippled surface, lit by its own knob. params on stdin -> rgb24 on stdout
#include <stdio.h>
#include <math.h>
#include <string.h>
#define W 1080
#define H 1920
static float im[H][W][3],gl[H/4][W/4][3],tm[H/4][W/4][3],g1[H/4][W/4][3];static unsigned char ob[H][W][3];
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float mx(float a,float b,float t){return a+(b-a)*t;}
static inline float th(float d,float k,float n,float t){return t<.5f?mx(d,k,ss(0,.5f,t)):mx(k,n,ss(.5f,1,t));}
static inline float smin(float a,float b,float k){float h=cl(k-fabsf(a-b),0,k)/k;return fminf(a,b)-h*h*k*.25f;}
static inline float hs(float a,float b){float v=sinf(a*12.9898f+b*78.233f)*43758.5453f;return v-floorf(v);}
#define CX 540.f
#define CY 930.f
#define SP 226.f
#define RT 164.f
static inline float track(float x,float y){x=fabsf(x-CX);y-=CY;float a=hypotf(x-SP,y)-RT;float b=hypotf(cl(x-SP,0,1e9f),y)-139;return smin(a,b,60);}
static inline float rings(float x,float y){return hypotf(cl(fabsf(x-CX)-SP,0,1e9f),y-CY)-RT;}
static inline float cloud(float x,float y){ // three puffs on a flat base, about 200 wide
 float a=hypotf(x+46,y+2)-42,b=hypotf(x-10,y+26)-56,c=hypotf(x-62,y+4)-38,d=hypotf(cl(fabsf(x-6)-62,0,1e9f),y-18)-28;return smin(smin(a,b,26),smin(c,d,26),26);}
// rain: every cell drops one bead per cycle at a fresh random spot; its ring tilts the surface
static inline void rain(float x,float y,float t,float w,float*gx,float*gy,float*bead){
 for(int l=0;l<2;l++){float C=l?210:165,T=l?1.25f:.95f;int ix=(int)floorf(x/C),iy=(int)floorf(y/C);
  for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){float a=ix+i+l*57+.5f,b=iy+j+l*31+.5f,ph=t/T+hs(a,b),cy=floorf(ph),u=(ph-cy)*T;
   if(hs(a+cy*3.1f,b-cy*1.7f)>w*.46f)continue;
   float dx=x-(ix+i+hs(a+cy,b)) *C,dy=y-(iy+j+hs(a,b+cy))*C,d=sqrtf(dx*dx+dy*dy)+1e-3f;if(d>150)continue;
   float z=d-14-u*105,A=(l?.62f:.46f)*expf(-u*3.f)*ss(0,.05f,u)*expf(-z*z/170)*sinf(z*.30f);*gx+=A*dx/d;*gy+=A*dy/d;
   *bead+=ss(7,3,d)*ss(.13f,0,u);}}}
static void blur(int r){int w=W/4,h=H/4;float k=1.f/(2*r+1);
 for(int y=0;y<h;y++)for(int c=0;c<3;c++){float s=0;for(int i=-r;i<=r;i++)s+=gl[y][i<0?0:i][c];for(int x=0;x<w;x++){tm[y][x][c]=s*k;s+=gl[y][x+r+1<w?x+r+1:w-1][c]-gl[y][x-r>0?x-r:0][c];}}
 for(int x=0;x<w;x++)for(int c=0;c<3;c++){float s=0;for(int i=-r;i<=r;i++)s+=tm[i<0?0:i][x][c];for(int y=0;y<h;y++){gl[y][x][c]=s*k;s+=tm[y+r+1<h?y+r+1:h-1][x][c]-tm[y-r>0?y-r:0][x][c];}}}
int main(){float t,n,v,u[6],wt,cs,cn;
 while(scanf("%f %f %f %f %f %f %f %f %f %f %f %f",&t,&n,&v,u,u+1,u+2,u+3,u+4,u+5,&wt,&cs,&cn)==12){
  float q=cl(n,0,1),kx=CX+SP*(2*n-1),b=sinf((float)M_PI*q);b*=b;float r=(126-21*b)*(1-.075f*v),e=(float)M_PI*(126*126-r*r)/(4*r);
  // surface light top / bottom, side light, knob light
  float At[3]={th(.17f,.20f,.010f,q),th(.40f,.13f,.013f,q),th(.72f,.40f,.040f,q)},Ab[3]={th(1.02f,.56f,.018f,q),th(.50f,.17f,.015f,q),th(.36f,.27f,.050f,q)};
  float K[3]={th(.50f,.24f,.012f,q),th(.48f,.15f,.016f,q),th(.46f,.21f,.034f,q)};
  float P[3]={th(1.5f,1.9f,.26f,q),th(.62f,.72f,.36f,q),th(.12f,.36f,.80f,q)};
  for(int c=0;c<3;c++){float g=(At[0]+At[1]+At[2])/3*(c==2?1.55f:c==1?1.02f:.62f),h=(Ab[0]+Ab[1]+Ab[2])/3*(c==2?1.38f:c==1?1.02f:.74f);float w=wt*.92f,dm=mx(1,mx(.66f,.95f,q),wt);
   At[c]=mx(At[c],g,w)*dm;Ab[c]=mx(Ab[c],h,w)*dm;K[c]*=1-.45f*wt;P[c]*=1-mx(.42f,.12f,q)*wt;}
  float ccx=CX+SP*(2*cn-1)+40,ccy=CY+50+sinf(t*1.9f)*3*wt+(1-cl(cs,0,1))*34;
  float cvx=mx(2.25f,.44f,ss(.12f,.92f,q)),cvy=mx(-.5f,-.30f,ss(.12f,.92f,q));   // the disc that eclipses the sun
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   float d=track(x,y),gx=(track(x+1,y)-track(x-1,y))*.5f,gy=(track(x,y+1)-track(x,y-1))*.5f;
   float sl=0,al=.82f,ao=1;if(d>44){float m=ss(44,130,d),R0=rings(x,y);gx=mx(gx,(rings(x+1,y)-rings(x-1,y))*.5f,m);gy=mx(gy,(rings(x,y+1)-rings(x,y-1))*.5f,m);d=mx(d,R0,m);}
   if(d>0){float A=4.2f*expf(-d/170)*ss(30,110,d);const float k=2*(float)M_PI/92;
    sl=-A*k*sinf(k*(d-26));
    for(int i=0;i<6;i++)if(u[i]>=0&&u[i]<3.2f){float z=d-u[i]*560;float a=(i<4?13:7)*expf(-u[i]*1.35f)*ss(0,.12f,u[i])*expf(-z*z/9000);sl-=a*.045f*sinf(z*.045f);}
    float rr=cl(1-d/30,0,1);sl=sl*(1-rr)+1.05f*rr*rr-.32f*ss(4,18,d)*ss(44,22,d);       // rounded lip
   }else{float w=cl(1+d/34,0,1);sl=1.25f*w*w*w;al=.74f;ao=.80f+.20f*ss(0,-70,d);}
   float rgx=0,rgy=0,bead=0;if(wt>.01f)rain(x,y,t,wt,&rgx,&rgy,&bead);
   float nx=-sl*gx-rgx,ny=-sl*gy-rgy,nz=1/sqrtf(1+nx*nx+ny*ny);nx*=nz;ny*=nz;
   float key=cl(-.44f*nx-.62f*ny+.65f*nz,0,1);
   if(d<0)key*=1-.75f*ss(26,-26,-track(x-26,y-38));                                      // lip shadows the channel
   // knob distance, its light and its contact shadow
   float px=x-kx,py=y-CY,qx=cl(fabsf(px)-e,0,1e9f),kd=hypotf(qx,py)-r;
   float sx=px-10,sy=py-26,sd=hypotf(cl(fabsf(sx)-e,0,1e9f),sy)-r;if(d<0)key*=1-.45f*ss(34,-20,sd)*(1-q);
   float lx=mx(0,-r*.55f,q),ly=mx(0,r*.35f,q),dx=lx-px,dy=ly-py,dz=78,dd=sqrtf(dx*dx+dy*dy+dz*dz);
   float nl=cl((nx*dx+ny*dy+nz*dz)/dd*.92f+.08f,0,1),at=1/(1+dd*dd/(230.f*230.f)),in=d<0?1.9f:2.5f;
   float gy2=y/(float)H;gy2=gy2*gy2*(3-2*gy2);
   for(int c=0;c<3;c++){float A=mx(At[c],Ab[c],gy2);im[y][x][c]=al*(A*ao*(.62f+.38f*nz)*(1+.9f*(-ny*.6f-nx*.4f)*wt)+K[c]*key+P[c]*nl*at*in)+bead*(A*.5f+P[c]*at*.8f);}
   if(kd<1.5f){float cov=cl(.5f-kd,0,1);
    float X=(px-e)/r,Y=py/r,dep=-kd/r,w=cl(1-dep/.62f,0,1);
    float mx1=(qx>0?copysignf(qx,px):0)/r,my1=py/r,ml=hypotf(mx1,my1)+1e-4f;float s=w*w*.95f,Nx=mx1/ml*s,Ny=my1/ml*s,Nz=1/sqrtf(1+Nx*Nx+Ny*Ny);Nx*=Nz;Ny*=Nz;
    float cr=hypotf(X-cvx,Y-cvy)-1.0f;float lum=ss(-.022f,.022f,cr);                     // 1 where still lit
    float df=cl(-.44f*Nx-.62f*Ny+.65f*Nz,0,1),hi=powf(cl(-.30f*Nx-.45f*Ny+.841f*Nz,0,1),70)*.10f,fr=powf(1-Nz,2.2f);
    float g=cl(.5f+.55f*Y+.15f*X,0,1);
    float sun[3]={2.1f,mx(.98f,.52f,g),mx(.36f,.13f,g)},moon[3]={1.02f,1.10f,1.32f};float mq=ss(.45f,.9f,q);
    float lip=expf(-cr*cr*160)*(cr<0)*.10f;
    float dk[3]={th(.42f,.20f,.020f,q),th(.40f,.12f,.024f,q),th(.52f,.26f,.062f,q)};
    for(int c=0;c<3;c++){float l=mx(sun[c],moon[c],mq)*(.80f+.24f*df)*(1-.20f*fr),o=dk[c]*(.45f+.75f*df)+P[c]*lip+fr*(K[c]*.5f+.012f);
     im[y][x][c]=mx(im[y][x][c],mx(o,l,lum)+hi*mx(1,.35f,q),cov);}}
   if(cs>.01f&&fabsf(x-ccx)<230&&fabsf(y-ccy)<190){float ux=(x-ccx)/cs,uy=(y-ccy)/cs,vis=ss(0,.35f,cs);
    float sh=cloud(ux-12,uy-30),k=1-.34f*ss(26,-30,sh)*vis;for(int c=0;c<3;c++)im[y][x][c]*=k;   // its shadow
    float cd=cloud(ux,uy);
    if(cd<1){float cov=cl(.5f-cd*cs,0,1)*vis,ex=(cloud(ux+1,uy)-cloud(ux-1,uy))*.5f,ey=(cloud(ux,uy+1)-cloud(ux,uy-1))*.5f,w=cl(1+cd/46,0,1);w=w*w*1.05f;
     float Nx=ex*w,Ny=ey*w,Nz=1/sqrtf(1+Nx*Nx+Ny*Ny);Nx*=Nz;Ny*=Nz;float df=cl(-.40f*Nx-.62f*Ny+.68f*Nz,0,1),back=cl(-.6f*Nx-.8f*Ny,0,1)*ss(150,40,hypotf(x-kx,y-CY)),dn=cl(uy/70,0,1);
     for(int c=0;c<3;c++){float o=(At[c]*.5f+Ab[c]*.35f)*(1-.22f*dn)+K[c]*(1.55f+1.1f*wt*(1-q))*df+P[c]*(.14f+.85f*back)*mx(.5f,1.f,q)+(c==2?.030f:.022f)*q;im[y][x][c]=mx(im[y][x][c],o,cov);}}}
  }
  for(int y=0;y<H/4;y++)for(int x=0;x<W/4;x++)for(int c=0;c<3;c++){float s=0;for(int j=0;j<4;j++)for(int i=0;i<4;i++){float z=im[y*4+j][x*4+i][c]-.92f;if(z>0)s+=z>1?1:z;}gl[y][x][c]=s/16;}
  blur(4);blur(5);memcpy(g1,gl,sizeof gl);blur(18);blur(22);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float gx=cl((x+.5f)/4-.5f,0,W/4-1.001f),gy=cl((y+.5f)/4-.5f,0,H/4-1.001f);int X=gx,Y=gy;gx-=X;gy-=Y;
   float gr=(hs(x+t*91,y-t*37)+hs(x-t*53,y+t*71)-1)*.013f,vg=1-.16f*((x-540)*(x-540)/291600.f+(y-960)*(y-960)/921600.f)*.5f;
   for(int c=0;c<3;c++){
    #define B2(G) ((G[Y][X][c]*(1-gx)+G[Y][X+1][c]*gx)*(1-gy)+(G[Y+1][X][c]*(1-gx)+G[Y+1][X+1][c]*gx)*gy)
    float z=(im[y][x][c]+B2(g1)*.35f+B2(gl)*.9f)*vg*.80f;z=z*(2.51f*z+.03f)/(z*(2.43f*z+.59f)+.14f);z=powf(cl(z,0,1),1/2.2f);
    ob[y][x][c]=(unsigned char)cl((z+gr)*255+.5f,0,255);}}
  fwrite(ob,1,sizeof ob,stdout);}
 return 0;}
