"""part.py <hook> <part> <parts> [WxH spp]: renders one part of an opening and packs it into renders/<hook>_<part>.mp4 (one picture per listed frame)"""
import subprocess,sys,os
FR=list(range(0,109))+list(range(111,220,3))
def part(i,n):k=-(-len(FR)//n);return FR[i*k:(i+1)*k]
def pack(d,out):subprocess.run(['ffmpeg','-v','error','-y','-framerate','25','-pattern_type','glob','-i',f'{d}/*.jpg','-c:v','libx264','-crf','13','-preset','slow','-pix_fmt','yuv420p',out],check=True)
if __name__=='__main__':
    h,i,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);size,spp=(sys.argv[4:6]+['810x1440','24'][len(sys.argv[4:6]):]);f=part(i,n);d=f'fr_{h}_{i}';os.makedirs('renders',exist_ok=True)
    subprocess.run([sys.executable,'-W','ignore','ten/hooks3.py' if h in('press','drip','spark','coins','race','ice','roof2','truck','tree') else 'ten/hooks2.py' if h in('walls',) else 'ten/hooks.py',h,size,spp,d]+[str(x/30) for x in f],check=True);assert len(os.listdir(d))==len(f);pack(d,f'renders/{h}_{i}.mp4')
