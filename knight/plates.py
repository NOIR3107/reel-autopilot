"""python plates.py <width> <samples> <out folder> <a-b> : still backgrounds a..b-1 of PLATES, as 0000.jpg"""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); TEX=os.environ.get('TEX','/home/claude/tex')
for f in('lib.py','cast.py','sets.py'): exec(open(os.path.join(HERE,f)).read())
if __name__=='__main__':
    W,S,O,ab=sys.argv[1:5]; a,b=map(int,ab.split('-')); os.makedirs(O,exist_ok=True)
    for i in range(a,b): t=time.time(); plate(PLATES[i],int(W),int(S),f'{O}/{i:04d}.jpg'); print('FRAME',i,PLATES[i],round(time.time()-t),flush=True)
