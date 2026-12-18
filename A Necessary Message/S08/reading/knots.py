"""Measure typographic registration independently of the vertical oil-paint move."""
from study import *
W={
 # first, last, sample frame and local template, search rectangle
 'every':(3062,3143,3062,(284,89,196,66),(8,0,546,177)),
 'scar':(3067,3143,3138,(366,13,230,64),(240,0,759,306)),
 'memory':(3083,3143,3110,(195,342,292,81),(85,203,656,564)),
 'a':(3075,3143,3110,(104,355,49,70),(59,181,212,575)),
 'barb0':(3062,3143,3062,(319,642,114,111),(14,349,729,815)),
 'barb1':(3144,3282,3144,(268,420,95,107),(158,109,503,647)),
 'but':(3144,3282,3144,(419,279,121,72),(42,81,551,442)),
 'she':(3147,3282,3201,(330,217,119,69),(208,86,567,371)),
 'knows':(3151,3282,3201,(482,218,251,69),(409,91,1007,380)),
 'what':(3164,3282,3201,(334,450,186,70),(215,293,663,610)),
 'done':(3175,3282,3201,(595,452,518,76),(475,268,1360,612))}
def ink(im):
 g=im[:,:,1].astype('float32')
 return 1.-unit((g-25.)/45.)
def align(a,b,row,scale=1.):
 x,y,w,h=row[3];l,t,r,s=row[4]
 f=b[t:s,l:r];p=a[y:y+h,x:x+w]
 if scale!=1.:
  p=fit(p,scale)
  h,w=p.shape
 dot=c.matchTemplate(f,p,c.TM_CCORR)
 ss=c.integral(f*f,sdepth=c.CV_64F)
 norm=ss[h:,w:]+ss[:-h,:-w]-ss[h:,:-w]-ss[:-h,w:]
 z=dot/np.sqrt(np.maximum(norm,12.)*np.maximum(1.,(p*p).sum()))
 i,j=np.unravel_index(np.argmax(z),z.shape)
 def peak(v):
  a,b,d=v
  return .5*(a-d)/(a-2*b+d) if abs(a-2*b+d)>.00001 else 0.
 dx=peak(z[i,j-1:j+2]) if j>0 and j<z.shape[1]-1 else 0.
 dy=peak(z[i-1:i+2,j]) if i>0 and i<z.shape[0]-1 else 0.
 return [z[i,j],l+j+dx,t+i+dy]
def measure():
 refs={n:ink(a) for n,a in frames([v[2] for v in W.values()])}
 rows=[]
 for n,b in frames(range(FIRST,LAST+1)):
  row=[n]
  sample=ink(b)
  for k,s in W.items():
   v=[0.,-1.,-1.,1.]
   if s[0]<=n<=s[1]:
    test=[1.]
    if k=='scar' and n<3096:test=np.arange(.985,1.654,.017)
    v=max([align(refs[s[2]],sample,s,scale)+[scale] for scale in test])
   row.extend(v)
  rows.append(row)
  if n%16==0:print(n,flush=True)
 np.savetxt(R/'knots.csv',rows,delimiter=',',fmt='%.6f',header=','.join(['n']+[k+'_'+v for k in W for v in ['fit','x','y','s']]),comments='')
if __name__=='__main__':measure()
