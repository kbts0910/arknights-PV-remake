"""Calibrate moving typeset and pen columns independently of the pan."""
from rig import *
BLOCKS={
 'the':(1110,0,1344,287),
 'battle':(886,312,1137,594),
 'es':(880,644,1120,928),
 'mark':(1270,302,1436,445),
 'tail':(731,259,888,589),
 'orbit':(750,0,957,178),
 'rage':(51,108,293,742)}
def ridge(img,white):
 z=U(gray(img))
 b=fade(z,192.,243.) if white else fade(z,72.,31.)
 s=blur(b,.81);t=blur(b,4.)
 return clip(s-t+.085)*2.
def locate(a,b,rect,rx=90,ry=55):
 # Search a signed, high-pass print profile to avoid smooth dark areas.
 l,t,r,k=rect
 l=max(l,rx);t=max(t,ry)
 templ=a[t:k,l:r]
 z=cv.matchTemplate(b[t-ry:k+ry,l-rx:r+rx],templ,cv.TM_CCOEFF_NORMED)
 _,v,_,(x,y)=cv.minMaxLoc(z)
 def offset(line,i):
  if i<1 or i>=len(line)-1:return 0.
  q,w,e=line[i-1:i+2]
  return .5*(e-q)/max(.00001,2*w-q-e)
 return [x-rx+offset(z[y],x),y-ry+offset(z[:,x],y),v]
def reference():
 v=frame(4353)
 return [ridge(v,False),ridge(v,True)]
def run():
 t=reference();rows=[]
 for n,v in grab(samples(range(4328,4385))):
  p=[ridge(v,False),ridge(v,True)]
  row=[n]
  for tag,rect in BLOCKS.items():
   i=int(tag in ('rage','mark'))
   row.extend(locate(t[i],p[i],rect))
  rows.append(row)
  if n%10==0:print(n,flush=True)
 header='n,'+','.join(s+'_'+c for s in BLOCKS for c in ('x','y','cred'))
 np.savetxt(str(QA/'inkmotion.csv'),rows,delimiter=',',fmt='%.5f',header=header)
def report():
 for row in np.loadtxt(str(QA/'inkmotion.csv'),delimiter=','):
  n=int(row[0])
  if n<4335 or n%4==0 or n>=4374:print(n,' '.join(('%4.1f/%4.1f'%(x,y)) if c>.1 else '       .' for x,y,c in row[1:].reshape(-1,3)))
if __name__=='__main__':
 if len(sys.argv)==1:run()
 report()
