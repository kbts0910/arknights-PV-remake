"""Check all 250 exposures against the local plate at full HD.
The original and the new render are compared as complete independent views.
"""
from study import *
from Studio.edit import image
import time
DATES=[5375,5376,5377,5384,5406,5421,5436,5458,5479,5499,5504,5513,5516,5539,5558,5574,5586,5597,5611,5624]
SAMPLES={5375,5377,5406,5436,5479,5516,5558,5586,5624}
def label(im,n,side):
 canvas=c.copyMakeBorder(im,29,0,0,0,c.BORDER_CONSTANT,value=(27,26,24))
 line=f'F{n}     {n/25:.2f} s       {side}'
 ink=(227,222,207) if side=='REFERENCE' else (174,205,239)
 c.putText(canvas,line,(10,20),0,.5,ink,1,c.LINE_AA)
 return canvas
def pair(ref,out,n):
 a=label(fit(ref,.3125),n,'REFERENCE')
 b=label(fit(out,.3125),n,'REMAKE')
 return np.hstack([a,b])
def drawstats(n,ref,out,diff,gate,previous):
 t,b=gate[n] if n>5376 else (256,816)
 roi=diff[t:b]
 areas=[roi,diff[450:704,1240:1772],diff[641:789,920:1040],diff[790:873,979:1156],diff[730:902,:917],diff[185:704,1077:1919]]
 values=[float(p.mean()) for p in areas]
 motion=[0.,0.,0.,0.,0.,0.,0.,0.,0.]
 if previous is not None:
  rr,oo=previous
  r=c.absdiff(ref,rr);q=c.absdiff(out,oo)
  delta=c.absdiff(r,q)
  regions=[np.s_[t:b],np.s_[790:873,979:1156],np.s_[430:694,1220:1768]]
  motion=[float(a[region].mean()) for region in regions for a in (r,q,delta)]
 # Count values at or below the threshold in one pass over the green
 # primary and two chromatic channels. Black bars are excluded.
 levels=np.zeros(256,'float64')
 for i in (0,1,2):levels+=c.calcHist([roi],[i],None,[256],[0,256]).reshape(-1)
 percent=np.searchsorted(np.cumsum(levels),np.array([.95,.99,.999])*levels.sum()).tolist()
 l,u,_,hi=c.minMaxLoc(np.max(diff,2))
 return [n,t,b,diff.mean(),*values,*motion,*percent,u,*hi]
HEAD='n,top,bottom,full,active,sun,tree,ribbon,field,lens,delta_ref,delta_out,delta_error,ribbon_delta_ref,ribbon_delta_out,ribbon_delta_error,sun_delta_ref,sun_delta_out,sun_delta_error,p95,p99,p999,peak,peak_x,peak_y'
def review(survey=True):
 lut=np.loadtxt(D/'gate.csv',delimiter=',')
 gate={int(row[0]):tuple(int(i) for i in row[1:3]) for row in lut}
 ids=range(FIRST,LAST+1) if survey else DATES
 start=time.monotonic()
 samples=[];tiles=[];previous=None
 for n,ref in frames(ids):
  out=image(n)
  assert ref.shape==out.shape==(1080,1920,3)
  diff=c.absdiff(ref,out)
  line=drawstats(n,ref,out,diff,gate,previous)
  samples.append(line)
  if n in DATES:
   print(n,'full',round(line[3],3),'active',round(line[4],3),'temporal',round(line[12],3),'P95/99',line[-6:-4],'peak',line[-3:],'time',round(time.monotonic()-start,1),flush=True)
   tiles.append(pair(ref,out,n))
   if n in SAMPLES:
    save(R/f'Full_{n}.jpg',np.vstack([label(ref,n,'REFERENCE'),label(out,n,'REMAKE')]))
   if len(tiles)==4:
    save(R/('Comparison_'+str(n)+'.jpg'),np.vstack(tiles));tiles=[]
  previous=(ref,out) if survey else None
 if not survey:return
 data=np.float64(samples)
 assert len(data)==LAST-FIRST+1 and (np.diff(data[:,0])==1).all()
 np.savetxt(R/'quality.csv',data,header=HEAD,delimiter=',',fmt='%.6f')
 keys=HEAD.split(',')
 rec={}
 for name in ('full','active','sun','tree','ribbon','field','lens','delta_error','ribbon_delta_error','sun_delta_error','peak'):
  q=data[:,keys.index(name)]
  idx=(data[:,0]>=5378)&(data[:,0]<=5589)
  rec[name]=dict(mean=round(q.mean(),6),max=round(q.max(),6),peak_frame=int(data[np.argmax(q),0]),visible_mean=round(q[idx].mean(),6))
  print(name,rec[name],flush=True)
 row=dict(start=FIRST,last=LAST,frames=len(samples),width=1920,height=1080,visible=[5378,5589],result=rec)
 (R/'quality.json').write_text(json.dumps(row,indent=2),encoding='utf8')
 print('Checked',len(data),'frames in',round(time.monotonic()-start,1),'seconds',flush=True)
if __name__=='__main__':review('quick' not in sys.argv)
