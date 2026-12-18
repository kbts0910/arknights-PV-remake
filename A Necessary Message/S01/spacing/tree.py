from getdata import *
import json
tt=[56,59,62,65,68,71]+[n for n in times if n<=218]+[221,224,227,231]
def foot(n):
 k=max(t for t in tt if t<=n)
 d=k-152
 return (round(1715-2.512*d+.00142*d*d,3),round(247+.296*d,3),round(1-.00055*d,6))
coords={n:foot(n) for n in tt}
(D/'tree.json').write_text(json.dumps(coords,indent=2))
if __name__=='__main__':
 rows=[]
 for n in times:
  if n<93 or n>218:continue
  x,y,s=foot(n); im=np.load(D/f'{n}.npy')[0]
  a=[]
  for dy in range(-18,0):
   yt=round(y+dy)
   valid=np.where(im[yt]<159)[0]+1340
   valid=valid[np.abs(valid-(x-.42*dy-4))<20]
   if len(valid)>5:a.append(np.median(valid))
  rows.append([n,x,y,np.median(a) if a else 0])
 print(np.round(rows,1))
