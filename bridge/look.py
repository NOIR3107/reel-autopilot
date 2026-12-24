import cv2,glob,sys,json,numpy as np
D,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); a=0; rows=[]
for x in json.load(open('tl.json')):
    if len(sys.argv)<5 or x['id'] in sys.argv[4:]:
        T=[]
        for i in range(a,a+x['frames']):
            im=cv2.imread(f'{D}/{i:04d}.jpg') if __import__('os').path.exists(f'{D}/{i:04d}.jpg') else None
            if im is not None: im=cv2.resize(im,(216,384)); cv2.putText(im,f"{x['id']} {(i-a)/30:.2f}",(4,16),0,.45,(0,0,255),2); T.append(im)
        if len(T)>cols: T=[T[k] for k in np.linspace(0,len(T)-1,cols).round().astype(int)]
        T+=[np.zeros((384,216,3),np.uint8)]*(cols-len(T)); rows.append(np.hstack(T))
    a+=x['frames']
cv2.imwrite(out,np.vstack(rows))
