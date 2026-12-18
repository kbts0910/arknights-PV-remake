"""Full-resolution screen-space audit of the final pair from frame 0..525."""
from pathlib import Path
import numpy as np, cv2 as c,sys,json
D=Path(__file__).resolve().parents[1]
p=D/'review'
sys.path[:0]=[str(D),str(D/'spacing')]
from measure import measure,times
from adjust4 import motion
from PIL import Image,ImageDraw,ImageFont
c.setNumThreads(2)
slots=[D.parent/'A Necessary Message.mp4',D.parent/'Watch/Remake.mp4']
poses=json.loads((D/'frost/travel/contacts.json').read_text())
def stats(vals):
 return np.round(np.array(vals).mean(axis=0),4)
def sheet(frames):
 font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
 for key,start in enumerate([0,5,10,15,20,25]):
  selection=list(frames.items())[start:start+5]
  if not selection:continue
  parts=[]
  for n,imgs in selection:
   it=Image.new('RGB',(1600,48),(26,29,31))
   d=ImageDraw.Draw(it)
   for x,t,s in [(16,'原片','#aac8d5'),(816,'复刻','#f0bb89')]:
    d.text((x,7),f'{t}     F{n:04}      {n/25:.2f} s',font=font,fill=s)
   parts.extend((np.array(it)[:,:,::-1],imgs))
  c.imwrite(str(p/('focus_%d.jpg'%(key+1))),np.vstack(parts),[c.IMWRITE_JPEG_QUALITY,96])
def main():
 videos=[c.VideoCapture(str(s)) for s in slots]
 assert all(v.isOpened() for v in videos)
 g=[];blade=[];feet=[];sheets={};sky=[]
 keys=[81,96,106,142,193,224,234,277,309,331,346,349,352,359,362,365,375,424,434,446,450,469,475,477,487,490,493,499,500,502]
 for n in range(526):
  for v in videos:assert v.grab()
  if n<75:continue
  pair=[v.retrieve()[1] for v in videos]
  if n in keys:sheets[n]=c.resize(np.hstack(pair),(1600,450),interpolation=c.INTER_AREA)
  if n in times and n<=218:
   views=[c.cvtColor(t[256:604,1340:],c.COLOR_BGR2GRAY) for t in pair]
   if n<100:views=[c.convertScaleAbs(u,alpha=43/(n-57)) for u in views]
   if n>=93:
    A,B=[measure(t,n) for t in views]
    g.append([n,A[3]-A[0],B[3]-B[0],A[0],B[0],A[3],B[3]])
   if 81<=n<=152:
    x,y=motion(n)
    y=round(y);x=round(x-1340)
    Y,X=np.mgrid[:348,:580];Y-=y;X-=x
    center=abs(X+.41*Y)<5.5
    cross=(abs(Y-.4*X)<4)&(abs(X)>4)&(abs(X)<10)
    values=[]
    for v in views:
     trough=np.min(np.where(center,v,255),axis=1)
     values.extend([np.mean(trough[y+4:y+51]<185),np.mean(trough[y-22:y-4]<185),np.mean(v[cross]<193)])
    blade.append([n,*values])
  if 224<=n<352:
   pose=next(p for p in poses if p['n']<=n<p['end'])
   x0,y0=pose['offset'];x=x0+127;y=256+y0+28
   row=[]
   for t in pair:
    b=t[y+163:y+212,x-29:x+64,1]
    assert b.shape==(49,93)
    row.extend([(b<125).mean()*100,(b<65).mean()*100,np.mean(np.abs(np.diff(b.astype('float32'),axis=1)))])
   feet.append([n,*row])
  if 446<=n<526:
   patches=[q[256:516,1370:1840,1].astype('float32') for q in pair]
   val=[(q<205).mean()*100 for q in patches]
   dv=[c.absdiff(t,prev[i]).mean() for i,t in enumerate(patches)] if n>446 else [0,0]
   sky.append([n,*val,*dv])
   prev=patches
 for v in videos:v.release()
 g,blade,feet,sky=map(np.asarray,[g,blade,feet,sky])
 for name,axis,q in [('distance','gap0,gap9,figure0,figure9,tree0,tree9',g),('steel','edge0,grip0,guard0,edge9,grip9,guard9',blade),('heel','ink0,deep0,line0,ink9,deep9,line9',feet),('sky','cover0,cover9,diff0,diff9',sky)]:
  np.savetxt(p/(name+'_final.csv'),q,fmt='%.5f',delimiter=',',header='frame,'+axis,comments='')
 for a,b in ((93,118),(118,152),(152,219),(93,219)):
  m=g[(g[:,0]>=a)&(g[:,0]<b)]
  print('Trunk gap',a,b-1,len(m),np.nanmedian(m[:,1:3],axis=0).round(2),'bias',round(float(np.nanmedian(m[:,2]-m[:,1])),2),'abs',round(float(np.nanmean(abs(m[:,2]-m[:,1]))),2))
 print('Blade, grip and guard',len(blade),stats(blade[:,1:]))
 for a,b in [(250,300),(300,350)]:print('Heels',a,b-1,stats(feet[(feet[:,0]>=a)&(feet[:,0]<b),1:]))
 print('Coverage',stats(sky[(sky[:,0]>=450)&(sky[:,0]<500),1:3]))
 print('F499/500/501/502',sky[(sky[:,0]>=499)&(sky[:,0]<=502)].round(4))
 sheet(sheets)
if __name__=='__main__':main()
