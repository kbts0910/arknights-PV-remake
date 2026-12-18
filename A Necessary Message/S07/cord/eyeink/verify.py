"""Compare the previous and augmented full-aperture composites to the reference."""
from inspect_ink import *
import csv
A=(1075,510,1285,603)
def mae(x,y):
 d=c.absdiff(x,y)
 return round(sum(c.mean(d)[:3])/3,4)
def overlap(x,y):
 a=x[:,:,2]<96
 b=y[:,:,2]<96
 return round((a&b).sum()/max(1,(a|b).sum()),4)
def label(txt,x):
 row=c.copyMakeBorder(x,32,0,0,0,c.BORDER_CONSTANT,value=(30,30,32))
 c.putText(row,txt,(12,23),0,.60,(235,235,239),1,c.LINE_AA)
 return row
def test():
 augmented=Scene([BASE,D/'layers.json'],0,1080)
 assert len(augmented.layers)==len(original.layers)+12
 rows=[]
 rev=[]
 prev=None
 for n,src in grab(range(2853,2861),False):
  old=original.render(n)
  new=augmented.render(n)
  views=[src,old,new]
  s,p,q=[crop(im,A) for im in views]
  diff=c.absdiff(old,new)
  nchange=np.any(crop(diff,A)>0,2).sum()
  diff[A[1]:A[3],A[0]:A[2]]=0
  assert np.max(diff)==0,n
  if not 2855<=n<=2858:assert nchange==0
  if n in (2855,2856,2857,2858):
   rev.append(np.hstack([label(str(n)+'  '+title,c.resize(a,None,fx=3,fy=3,interpolation=c.INTER_CUBIC))for title,a in zip(['Reference','Before','New strokes'],[s,p,q])]))
   if n!=2857:
    panels=[label('F%d   '%n+t,im)for t,im in zip(['Reference','New strokes'],[src,new])]
    save(D/f'proof_{n}.jpg',np.vstack(panels))
  item=dict(F=n,mae_full_before=mae(src,old),mae_full_after=mae(src,new),mae_local_before=mae(s,p),mae_local_after=mae(s,q),iou_before=overlap(s,p),iou_after=overlap(s,q),changed_pixels=nchange)
  for tid,a in enumerate([s,p,q]):
   typ=['ref','before','after'][tid]
   item['r70_'+typ]=int((a[:,:,2]<70).sum())
   item['r96_'+typ]=int((a[:,:,2]<96).sum())
   item['dtime_'+typ]='' if prev is None else mae(prev[tid],a)
  print(item,flush=True)
  rows.append(item)
  prev=[im.copy() for im in [s,p,q]]
 save(D/'review.jpg',np.vstack(rev))
 with (D/'verification.csv').open('w',newline='',encoding='utf-8-sig') as f:
  writer=csv.DictWriter(f,fieldnames=rows[0].keys())
  writer.writeheader();writer.writerows(rows)
 for k in ['mae_local','mae_full','iou']:
  print(k,np.mean([[o[k+'_before'],o[k+'_after']] for o in rows if 2855<=o['F']<=2858],0))
if __name__=='__main__':test()
