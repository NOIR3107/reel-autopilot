"""Storm sky plate (plates/sky.jpg) from a real CC0 cloud photo (Poly Haven)"""
import cv2,numpy as np,glob,math
s=open('fx.py').read(); exec(s[s.index('def noise2'):s.index('def moodplate')])
W,H=1440,2560
def make(name,az,sky_blue):
    e=cv2.imread(glob.glob(f'/home/claude/tex/polyhaven-hdris-*/{name}/{name}_2k.hdr')[0],-1); eh,ew=e.shape[:2]
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); f=.5*H/np.tan(np.radians(46)); x=(xx-W/2)/f; y=-(yy-H/2)/f; el=np.radians(30); Y=y*np.cos(el)+np.sin(el); Z=np.cos(el)-y*np.sin(el); a=np.arctan2(x,Z)+az
    u=(a/(2*np.pi)%1)*ew; v=(.5-np.arctan2(Y,np.hypot(x,Z))/np.pi)*eh; N=lambda sd: cv2.resize(noise2(H//2,W//2,sd),(W,H)); d1,d2=(N(3)-.5)*26,(N(4)-.5)*16
    L=np.maximum(cv2.remap(e,(u+d1).astype(np.float32),(v+d2).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP),0); sat=(L.max(2)-L.min(2))/(L.max(2)+1e-4); cl=np.clip(1.25-sat*2.2,0,1) if sky_blue else 1.; l=np.clip(L.mean(2)/np.percentile(L.mean(2),97),0,1.15)*cl; n=N(9); n=(n-n.min())/np.ptp(n); l=(l*(.55+.75*n))**1.35
    g=np.array([.20,.105,.075])*.25+l[...,None]*np.array([.62,.42,.40]); return (np.clip(g*(.62+.5*(yy/H))[...,None],0,1)*255).astype(np.uint8)
if __name__=='__main__':
    A=make('kloofendal_48d_partly_cloudy_puresky',2.2,True); B=make('overcast_soil_puresky',.6,False); cv2.imwrite('plates/sky.jpg',B,[1,95]); cv2.imwrite('plates/clouds.jpg',A,[1,95]); cv2.imwrite('m.jpg',np.hstack([cv2.resize(q,(450,800),interpolation=3) for q in(A,B)]))
