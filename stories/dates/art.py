"""Every date of the year as a tear-off calendar page (python3 art.py -> art/pages.png, 21 x 18 cells of 256 x 300)."""
import os; from PIL import Image,ImageDraw,ImageFont; import numpy as np
os.makedirs('art',exist_ok=True); F=lambda s:ImageFont.truetype('font.ttf',s); INK=(26,22,30)
M=[('JAN',31,'#1f6fe0'),('FEB',29,'#e8336d'),('MAR',31,'#17a05a'),('APR',30,'#f2a900'),('MAY',31,'#ff6a13'),('JUN',30,'#0fb2c4'),('JUL',31,'#d81220'),('AUG',31,'#9a5b1e'),('SEP',30,'#6d3fd0'),('OCT',31,'#e2571c'),('NOV',30,'#4a5568'),('DEC',31,'#0c7d3a')]
W,H,NX,NY=256,300,21,18; A=Image.new('RGB',(W*NX,H*NY),(252,250,244)); d=ImageDraw.Draw(A); i=0
for m,n,c in M:
    for q in range(1,n+1):
        x,y=(i%NX)*W,(i//NX)*H; d.rectangle([x,y,x+W-1,y+96],fill=c); d.rectangle([x,y+92,x+W-1,y+97],fill=INK); d.text((x+W/2,y+184),str(q),font=F(172),fill=INK,anchor='mm',stroke_width=5,stroke_fill=INK); d.text((x+W/2,y+274),m,font=F(44),fill=c,anchor='mm',stroke_width=2,stroke_fill=c); i+=1
assert i==366; a=np.asarray(A).astype(np.int16); a=a+np.random.default_rng(1).normal(0,2.5,a.shape[:2]+(1,)).astype(np.int16); Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save('art/pages.png')
# the shredder's label
im=Image.new('RGB',(900,220),(246,196,20)); d=ImageDraw.Draw(im); [d.polygon([(k,0),(k+60,0),(k-60,220),(k-120,220)],fill=(24,22,26)) for k in range(0,1100,120)]; d.rectangle([110,34,790,186],fill=(250,248,240)); d.text((450,108),'NO MERCY 366',font=F(92),fill=(200,20,24),anchor='mm'); im.save('art/label.png')
im=Image.new('RGB',(1000,700),(255,226,84)); d=ImageDraw.Draw(im); d.rectangle([0,0,1000,60],fill=(247,214,66))
for t,y,s,c in(('1. FOLLOW',190,150,INK),('2. COMMENT',370,138,INK),('YOUR DATE',550,150,(206,18,30))): d.text((500,y),t,font=F(s),fill=c,anchor='mm')
im.save('art/note.jpg',quality=94)
