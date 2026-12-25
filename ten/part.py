"""part.py <hook> <part 0|1> <parts>: renders one half of an opening and packs it into renders/<hook>_<part>.mp4 (one picture per listed frame)"""
import subprocess,sys,os,json
FR=list(range(0,109))+list(range(111,220,3))
if __name__=='__main__':
    h,i,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);k=-(-len(FR)//n);f=FR[i*k:(i+1)*k];d=f'fr_{h}_{i}'
    subprocess.run([sys.executable,'-W','ignore','ten/hooks.py',h,'810x1440','32',d]+[str(x/30) for x in f],check=True);assert len(os.listdir(d))==len(f)
    open('l.txt','w').writelines(f"file '{d}/{x:04d}.jpg'\nduration 0.04\n" for x in f);subprocess.run(f'ffmpeg -v error -y -f concat -i l.txt -vsync passthrough -r 25 -c:v libx264 -crf 13 -preset slow -pix_fmt yuv420p renders/{h}_{i}.mp4',shell=True,check=True)
