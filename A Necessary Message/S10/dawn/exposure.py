"""Register an ornamental plate to a time-varying moving lens.
All poses are zero-based film frames; the registration target is F3699."""
from .study import *
from scipy.ndimage import median_filter
HOLDS=[3687,3711,3736,3760,3785,3809,3834,3858,3883,3907]
def draw_no(n):return n-sum(n>=k for k in HOLDS)
def exposures(start=3685,end=3912):return [n for n in range(start,end) if n not in HOLDS]
def repeat(n):return n+int(n+1 in HOLDS)
def stencil(q):
 # Remove broad gradients before correlating the dark strokes.
 small=c.resize(q,(640,272),interpolation=c.INTER_AREA)
 b,g,r=c.split(small)
 v=c.addWeighted(g,.87,r,.13,0)
 roof=c.morphologyEx(v,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(25,25)))
 roof=c.GaussianBlur(roof,(0,0),1.4)
 w=c.addWeighted(q[:,:,1],.87,q[:,:,2],.13,0)
 roof=c.resize(roof,(1920,816),interpolation=c.INTER_CUBIC).astype('float32')
 diff=roof-w
 return unit((diff-3.)/np.maximum(41.,roof*.56))
def ink(n):
 a=frame(n)
 if n<3712:return unit((a[:,:,1].astype('float32')-8.5)/237.)
 return stencil(a)
def guess(n):
 p=draw_no(n)
 if n<3712:return 1.-(p-draw_no(3699))*.00213
 return .9764-(p-draw_no(3712))*.00046
CENTRE=np.array([962.,410.])
def start(n):
 s=guess(n)
 M=np.float32([[s,0,0],[0,s,0]])
 M[:,2]=CENTRE*(1.-s)
 return M
def search(A,im,M,ratio,mask=None,count=16,blur=3):
 # Map template coordinates to physical pixels.
 Y=c.resize(im,None,fx=ratio,fy=ratio,interpolation=c.INTER_AREA)
 B=c.resize(A,Y.shape[:2][::-1],interpolation=c.INTER_AREA)
 if mask is not None:mask=c.resize(mask,Y.shape[:2][::-1],interpolation=c.INTER_NEAREST)
 z=M.copy().astype('float32')
 z[:,2]=z[:,2]*ratio+(z[:,:2].sum(1)-1.)*(.5*(1.-ratio))
 try:score,p=c.findTransformECC(B,Y,z,c.MOTION_AFFINE,(c.TERM_CRITERIA_EPS|c.TERM_CRITERIA_COUNT,count,.000015),mask,blur)
 except c.error:return M,-1.
 p[:,2]=(p[:,2]-(p[:,:2].sum(1)-1.)*(.5*(1.-ratio)))/ratio
 return p,score
def place(q,m,scale=c.INTER_LINEAR):
 return c.warpAffine(q,m,(1920,816),flags=c.WARP_INVERSE_MAP|scale)
def camera(M):
 a,b=M[:,:2].T
 loc=M[:,:2]@CENTRE+M[:,2]
 angle=math.atan2(float(a[1]-b[0]),float(a[0]+b[1]))
 return np.r_[loc,np.linalg.norm(a),np.linalg.norm(b),math.degrees(angle),np.dot(a,b)]
def register():
 A=ink(3699)
 box=np.zeros((816,1920),'uint8')
 box[9:806,387:1533]=1
 rows=[]
 for n in exposures(3686,3912):
  if n==3706 or n%12==0:print('register',n,flush=True)
  s=ink(n);M=start(n)
  p,score=search(A,s,M,.29,box,13,5)
  p,score=search(A,s,p,.52,box,12,3)
  # Ascenders and descenders provide a sharp independent vertical baseline.
  stats=camera(p)
  rows.append([n,score,*stats,*p.ravel()])
 out=np.array(rows)
 np.savetxt(Q/'fits.csv',out,delimiter=',',fmt='%.7f',header='n,score,x,y,sx,sy,rotation,shear,aa,ab,ac,ba,bb,bc')
 print(out[::15,:8].round(4))
def montage():
 a=np.loadtxt(Q/'fits.csv',delimiter=',')
 for n in [3689,3692,3699,3706,3712,3737,3787,3821,3857,3890,3902]:
  M=a[a[:,0]==n,8:].reshape(2,3)
  r=place(ink(n),M)
  save(Q/f'isolated_{n}.jpg',u8(r[:,357:1562]*255.))
  v=place(frame(n),M)
  save(Q/f'print_{n}.jpg',v[:,357:1562])
if __name__=='__main__':
 if 'only' not in sys.argv:register()
 montage()
