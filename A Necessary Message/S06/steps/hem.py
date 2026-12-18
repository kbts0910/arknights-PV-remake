"""Free end of a twisted silk ribbon. Tail exposure sheet in image space.
Each entry is tip x, low y and lateral turn. Material blue on its face, rust inside."""
from .patina import *
HEM=D/'hem'
HEM.mkdir(exist_ok=True)
TIMES=[
(2420,[(1134,18,-4),(1071,24,-4),(1025,31,-2),(1003,24,-5),(1000,16,-7),
 (1012,21,-8),(1030,30,-6),(1057,39,-4),(1087,40,-1),(1113,45,4),
 (1140,59,7),(1166,62,8),(1185,64,9),(1201,64,8),(1219,61,8),
 (1239,57,8),(1258,50,7),(1279,31,5),(1308,14,2)]),
(2439,[(1286,12,3),(1283,18,3),(1280,18,2),(1280,18,2),(1275,14,1),(1270,3,1)]),
(2457,[(1590,36,10),(1561,53,14),(1535,65,17),(1511,72,21),(1487,69,20),
 (1462,61,19),(1441,54,16),(1419,41,13),(1386,28,9),(1386,28,9),(1341,8,3)]),
(2472,[(1031,10,-4),(974,30,-8),(974,38,-9),(989,47,-7),(1015,56,-5),
 (1045,69,-2),(1074,79,1),(1108,87,4),(1141,90,5),(1173,91,6)])]
def curve(n,x,h,turn,j):
 r,s=56,122
 yy,xx=np.mgrid[-8:110,-r:r].astype('float32')
 V=(h-yy)
 fraction=unit(V/75.)
 w=interp(n,2420,9,2423,13,2428,10,2433,13,2438,9,2457,7,2460,9,2467,4,2473,13,2477,9,2481,12)
 width=w*(.86+.15*np.cos(V*.025))+.13*V*fraction
 slope=.19 if j in (0,3) else -.06
 if j==1:
  width=unit(V/18.)*4.
  slope=0
 cur=turn*fraction*(.61+.41*fraction)
 X=(xx+cur)/np.maximum(width,1.)
 structure=unit((1.-np.abs(X))*width+.4)*unit(V+1.+slope*xx)
 front=np.array([55.,42.,35.],np.float32)
 reverse=np.array([55.,48.,112.],np.float32)
 f=unit(1.14-fraction*1.33-.59*X-.18*np.cos(V*.071+X))
 sheen=unit(1.-abs(X+.76)*4.)*unit(1.24-fraction)
 c0=front+f[:,:,None]*(reverse-front)
 c0+=sheen[:,:,None]*np.array([9.,15.,29.])
 c0-=unit(X-.35)[:,:,None]*16.
 if j==1:c0[:]=[61.,44.,32.]
 a=np.dstack([c0*structure[:,:,None],structure]).astype('float32')
 radius=interp(n,2420,4.2,2423,1.96,2426,1.36,2430,2.21,2436,1.42,2439,1.1,
               2445,1.47,2458,3.71,2461,2.41,2467,2.93,2473,1.5,2477,1.07,2481,1.72)
 b=c.GaussianBlur(a,(0,0),radius+.53,sigmaY=radius)
 b[:,:,:3]/=np.maximum(1e-6,b[:,:,3:])
 b[:,:,3]*=255.
 b[b[:,:,3]<.8]=0
 return u8(b),x-r,-8
def build():
 s=Stack(HEM,2420,2481)
 for j,(start,times) in enumerate(TIMES):
  for n,(x,h,t) in enumerate(times,start):
   if step(n-1)==step(n):continue
   a,left,top=curve(n,x,h,t,j)
   # The end crosses in front of the cuff on the two return swings.
   s.still('Silk_End_%i'%n,a,57,n,n+int(step(n+1)==step(n)),x=left,y=top)
 s.dump()
if __name__=='__main__':build()
